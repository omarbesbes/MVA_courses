"""The decoding loop and the label search, checked on toy models against reference
implementations that use no cache and follow the definitions literally."""

import numpy as np
import pytest
import torch

from judge_audit.answers import answer_spec
from judge_audit.decoding import count_rounds, greedy_generate, speculative_decode
from judge_audit.rules import ExactRule, OracleLabelRule, TopKRule
from judge_audit.search import SearchConfig, label_search, label_table, naive_label_search
from judge_audit.toy import EOS, toy_pair, toy_prompt

MAX_NEW = 40
SPEC = answer_spec("gsm8k", "lm_eval")


def make(problem_id, disagree=0.25, seed=0, order=2):
    pair = toy_pair(seed=seed, disagree=disagree, order=order)
    prompt = toy_prompt(problem_id)
    pair.target.prompt_len = len(prompt)
    return pair, prompt


def next_token(lm):
    return lambda seq: int(np.argmax(lm.next_logits(seq)))


@pytest.mark.parametrize("pid", range(6))
def test_greedy_matches_reference(pid):
    pair, prompt = make(pid)
    assert greedy_generate(pair.target, prompt, MAX_NEW) == pair.target.greedy(prompt, MAX_NEW)
    assert greedy_generate(pair.draft, prompt, MAX_NEW) == pair.draft.greedy(prompt, MAX_NEW)


def test_toy_generations_end_and_contain_an_answer():
    answers = set()
    for pid in range(20):
        pair, prompt = make(pid)
        y = pair.target.greedy(prompt, MAX_NEW)
        assert y[-1] == EOS and len(y) < MAX_NEW
        answers.add(SPEC.extract(pair.tokenizer.decode(y)))
    assert "[invalid]" not in answers
    assert len(answers) > 3  # answers depend on the problem


@pytest.mark.parametrize("gamma", [1, 2, 5, 16])
@pytest.mark.parametrize("bonus", [True, False])
def test_exact_rule_reproduces_the_target(gamma, bonus):
    for pid in range(12):
        pair, prompt = make(pid)
        y = pair.target.greedy(prompt, MAX_NEW)
        res = speculative_decode(pair.draft, pair.target, prompt, ExactRule(), gamma=gamma, max_new_tokens=MAX_NEW, bonus=bonus)
        assert res.tokens == y
        assert res.n_relaxed == 0
        # the number of rounds is what the bookkeeping predicts from the mismatches along y
        draft_next = next_token(pair.draft)
        rejected = [draft_next(prompt + y[:r]) != y[r] for r in range(len(y))]
        assert res.target_passes == count_rounds(rejected, gamma, bonus)
        assert res.target_passes <= len(y)


def test_identical_draft_is_never_rejected():
    pair, prompt = make(0, disagree=0.0)
    y = pair.target.greedy(prompt, MAX_NEW)
    res = speculative_decode(pair.draft, pair.target, prompt, ExactRule(), gamma=4, max_new_tokens=MAX_NEW)
    assert res.tokens == y and res.mismatches == []
    assert res.target_passes == count_rounds([False] * len(y), 4, True)


def test_accept_everything_gives_the_draft_answer_without_bonus():
    for pid in range(8):
        pair, prompt = make(pid, disagree=0.4)
        rule = TopKRule(k=pair.target.vocab_size)  # every token is in the target's top-V
        res = speculative_decode(pair.draft, pair.target, prompt, rule, gamma=3, max_new_tokens=MAX_NEW, bonus=False)
        assert res.tokens == pair.draft.greedy(prompt, MAX_NEW)
        assert res.n_rejected == 0


def test_max_new_tokens_is_respected():
    pair, prompt = make(1)
    for gamma in (1, 3, 16):
        res = speculative_decode(pair.draft, pair.target, prompt, ExactRule(), gamma=gamma, max_new_tokens=7)
        assert res.tokens == pair.target.greedy(prompt, 7)
        assert len(res.tokens) == 7 and res.stop == "max_new_tokens"


def test_logged_mismatches_are_consistent():
    pair, prompt = make(3, disagree=0.4)
    res = speculative_decode(pair.draft, pair.target, prompt, TopKRule(k=3), gamma=5, max_new_tokens=MAX_NEW)
    assert res.mismatches, "this problem should have mismatches"
    for m in res.mismatches:
        assert m["draft_tok"] != m["target_tok"]
        assert (m["rank_draft"] < 3) == m["accepted"]
        written = res.tokens[m["pos"]]
        assert written == (m["draft_tok"] if m["accepted"] else m["target_tok"])
        assert m["kl_pq"] >= 0 and 0 <= m["p_draft_tok"] <= 1
    # tokens proposed = kept draft tokens + dropped ones; rounds partition the answer
    assert sum(r["n_acc"] + (r["end"] in ("reject", "bonus")) for r in res.rounds) == len(res.tokens)


@pytest.mark.parametrize("gamma,bonus", [(16, True), (4, True), (2, True), (16, False), (3, False)])
def test_search_matches_the_literal_definition(gamma, bonus):
    cfg = SearchConfig(gamma=gamma, bonus=bonus, max_new_tokens=MAX_NEW)
    n_labels = n_important = 0
    for pid in range(15):
        pair, prompt = make(pid, disagree=0.3)
        fast = label_search(pair.draft, pair.target, pair.tokenizer, prompt, SPEC, cfg, problem_id=pid)
        ref = naive_label_search(
            next_token(pair.draft), next_token(pair.target), pair.tokenizer.decode, prompt, SPEC, {EOS}, cfg
        )
        assert fast["target_tokens"] == ref["target_tokens"]
        assert fast["final_tokens"] == ref["final_tokens"]
        assert [(r["pos"], r["draft_tok"], r["important"]) for r in fast["records"]] == ref["labels"]
        assert fast["passes_oracle"] == ref["passes_oracle"]
        assert fast["passes_exact"] == ref["passes_exact"]
        assert fast["final_equiv"]  # the oracle keeps the target's answer by construction
        assert all(r["target_argmax_ok"] for r in fast["records"])
        assert fast["hidden"]["dd"].shape[0] == len(fast["records"])
        n_labels += len(fast["records"])
        n_important += fast["n_important"]
    assert 0 < n_important < n_labels  # the toy task has both kinds of mismatch


def test_without_bonus_the_labels_do_not_depend_on_gamma():
    for pid in range(10):
        pair, prompt = make(pid, disagree=0.3)
        runs = []
        for gamma in (1, 4, 16):
            cfg = SearchConfig(gamma=gamma, bonus=False, max_new_tokens=MAX_NEW)
            out = label_search(pair.draft, pair.target, pair.tokenizer, prompt, SPEC, cfg)
            runs.append([(r["pos"], r["draft_tok"], r["important"]) for r in out["records"]])
        assert runs[0] == runs[1] == runs[2]


@pytest.mark.parametrize("gamma,bonus", [(16, True), (4, True), (3, False)])
def test_oracle_rule_replays_the_search_in_the_loop(gamma, bonus):
    cfg = SearchConfig(gamma=gamma, bonus=bonus, max_new_tokens=MAX_NEW)
    for pid in range(15):
        pair, prompt = make(pid, disagree=0.3)
        searched = label_search(pair.draft, pair.target, pair.tokenizer, prompt, SPEC, cfg, problem_id=pid)
        rule = OracleLabelRule({pid: label_table(searched)})
        res = speculative_decode(
            pair.draft, pair.target, prompt, rule, gamma=gamma, max_new_tokens=MAX_NEW, bonus=bonus, problem_id=pid
        )
        assert res.tokens == searched["final_tokens"]
        assert res.target_passes == searched["passes_oracle"]
        assert rule.misses == 0
        # The exact rule never costs more than the target alone. The oracle has no such bound
        # against the exact rule: accepting a harmless token changes the rest of the text, which
        # can be longer and contain more important mismatches. It does keep the target's answer.
        assert searched["passes_exact"] <= searched["passes_target"]
        assert searched["passes_oracle"] <= len(searched["final_tokens"])
        assert SPEC.same(pair.tokenizer.decode(res.tokens), pair.tokenizer.decode(searched["target_tokens"]))


def test_search_signals_match_a_direct_computation():
    pair, prompt = make(2, disagree=0.3)
    out = label_search(pair.draft, pair.target, pair.tokenizer, prompt, SPEC, SearchConfig(max_new_tokens=MAX_NEW))
    assert out["records"]
    # rebuild the sequence as it was when the first mismatch was tested: the target's answer
    rec = out["records"][0]
    prefix = prompt + out["target_tokens"][: rec["pos"]]
    p = torch.log_softmax(torch.tensor(pair.target.next_logits(prefix)).double(), -1)
    q = torch.log_softmax(torch.tensor(pair.draft.next_logits(prefix)).double(), -1)
    kl = float((p.exp() * (p - q)).sum())
    assert rec["kl_pq"] == pytest.approx(kl, rel=1e-4, abs=1e-6)
    assert rec["p_draft_tok"] == pytest.approx(float(p[rec["draft_tok"]].exp()), rel=1e-4)
    assert rec["draft_tok"] == int(q.argmax()) and rec["target_tok"] == int(p.argmax())
    # hidden states: draft and target after reading the draft's token, and at the position before
    np.testing.assert_allclose(out["hidden"]["dt"][0], pair.target.hidden_of(prefix + [rec["draft_tok"]]), rtol=1e-5)
    np.testing.assert_allclose(out["hidden"]["dd"][0], pair.draft.hidden_of(prefix + [rec["draft_tok"]]), rtol=1e-5)
    np.testing.assert_allclose(out["hidden"]["prev_t"][0], pair.target.hidden_of(prefix), rtol=1e-5)
    np.testing.assert_allclose(out["hidden"]["prev_d"][0], pair.draft.hidden_of(prefix), rtol=1e-5)


def test_count_rounds_examples():
    assert count_rounds([False] * 10, 5, bonus=True) == 2  # 5 + bonus, then 4
    assert count_rounds([False] * 10, 5, bonus=False) == 2
    assert count_rounds([False] * 12, 5, bonus=True) == 2  # 5+1, 5+1
    assert count_rounds([False] * 13, 5, bonus=True) == 3
    assert count_rounds([True] * 4, 5) == 4  # every proposal rejected: one token per round
    assert count_rounds([False, True, False, False], 5) == 2
    assert count_rounds([], 5) == 0


def test_a_search_killed_without_warning_resumes_and_loses_only_its_buffer(tmp_path):
    """The checkpoint of the search job: results reach the disk every `flush_every` problems, a
    job that starts again skips them, and the merged store is the one an uninterrupted run gives."""
    from judge_audit.store import SearchShardWriter, merge_shards

    cfg = SearchConfig(gamma=4, bonus=True, max_new_tokens=MAX_NEW)

    def search(pid):
        pair, prompt = make(pid, disagree=0.3)
        return label_search(pair.draft, pair.target, pair.tokenizer, prompt, SPEC, cfg, problem_id=pid)

    reference = {pid: search(pid) for pid in range(7)}

    first = SearchShardWriter(tmp_path / "shards", shard=0, num_shards=1, flush_every=2)
    for pid in range(5):
        first.add(search(pid))
    # killed here: no close(). Problems 0-3 are on disk, problem 4 was still in memory.
    # The kill can also fall between the two files of a part: arrays written, list not yet.
    (tmp_path / "shards" / "part-s000of001-00002.npz").write_bytes(b"half-written")

    second = SearchShardWriter(tmp_path / "shards", shard=0, num_shards=1, flush_every=2)
    assert [pid in second for pid in range(7)] == [True] * 4 + [False] * 3
    for pid in range(7):
        if pid not in second:
            second.add(search(pid))
    second.close()

    # another shard count sees the same problems as done: a restart with more GPUs repeats nothing
    assert all(pid in SearchShardWriter(tmp_path / "shards", shard=1, num_shards=3) for pid in range(7))

    store = merge_shards(tmp_path / "shards", tmp_path / "store", meta={})
    assert [p["id"] for p in store.problems()] == list(range(7))
    records = [r for pid in range(7) for r in reference[pid]["records"]]
    assert [(m["id"], m["pos"], m["important"]) for m in store.mismatches()] == [
        (pid, r["pos"], r["important"]) for pid in range(7) for r in reference[pid]["records"]
    ]
    assert len(records) > 10
    for key in ("dd", "dt", "prev_d", "prev_t"):
        expected = np.concatenate([reference[pid]["hidden"][key] for pid in range(7) if len(reference[pid]["records"])])
        np.testing.assert_array_equal(np.asarray(store.hidden(key)), expected)
