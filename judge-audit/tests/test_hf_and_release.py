"""The Hugging Face wrapper on tiny randomly initialised models, and the reader of AutoJudge's
published format on a file built with THEIR recipe (plain full forward passes, four blocks per
mismatch) from OUR search output. No download needed."""

import numpy as np
import pytest
import torch

transformers = pytest.importorskip("transformers")

from judge_audit.answers import AnswerSpec  # noqa: E402
from judge_audit.decoding import greedy_generate, speculative_decode  # noqa: E402
from judge_audit.lm import HFLM  # noqa: E402
from judge_audit.release import convert_release, find_subsequence_end, load_release_file, load_unembedding, signals_from_prev_hidden  # noqa: E402
from judge_audit.rules import ExactRule, TopKRule  # noqa: E402
from judge_audit.search import SearchConfig, label_search  # noqa: E402

VOCAB = 61
EOS = 2


def tiny(kind="llama", hidden=32, seed=0, tie=False):
    torch.manual_seed(seed)
    common = dict(vocab_size=VOCAB, hidden_size=hidden, intermediate_size=2 * hidden, num_hidden_layers=2,
                  num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256,
                  bos_token_id=1, eos_token_id=EOS, tie_word_embeddings=tie)
    if kind == "llama":
        return transformers.LlamaForCausalLM(transformers.LlamaConfig(**common)).eval()
    return transformers.Qwen2ForCausalLM(transformers.Qwen2Config(**common)).eval()


class IdTokenizer:
    eos_token_id = EOS

    def decode(self, ids, skip_special_tokens=True):
        return " ".join(str(int(i)) for i in ids)


# an answer that a single swapped token can change: parity of the sum of the last four tokens
SPEC = AnswerSpec("parity", lambda text: str(sum(int(t) for t in text.split()[-4:]) % 2), lambda a, b: a == b, "[invalid]")


@pytest.fixture(scope="module")
def pair():
    target = HFLM(tiny(hidden=32, seed=0), "tiny-target", [EOS])
    draft = HFLM(tiny(hidden=16, seed=1), "tiny-draft", [EOS])
    return draft, target


def prompt_of(pid, n=6):
    return [1] + [int(t) for t in np.random.default_rng(pid).integers(3, VOCAB, size=n - 1)]


@pytest.mark.parametrize("kind", ["llama", "qwen"])
def test_cached_passes_equal_one_full_pass(kind):
    model = tiny(kind, seed=3)
    lm = HFLM(model, kind, [EOS])
    seq = prompt_of(7, n=23)
    with torch.inference_mode():
        base = model.base_model(input_ids=torch.tensor([seq])).last_hidden_state[0]
        full = model(input_ids=torch.tensor([seq])).logits[0]
    outs = [lm.extend(seq[:5]), lm.extend(seq[5:6]), lm.extend(seq[6:14]), lm.extend(seq[14:])]
    logits = torch.cat([o.logits for o in outs])
    hidden = torch.cat([o.hidden for o in outs])
    torch.testing.assert_close(logits, full, atol=2e-5, rtol=1e-4)
    torch.testing.assert_close(hidden, base, atol=2e-5, rtol=1e-4)  # last hidden state, after the final norm
    torch.testing.assert_close(lm.unembed(hidden), logits, atol=2e-5, rtol=1e-4)
    assert lm.tokens == seq and lm.vocab_size == VOCAB and lm.hidden_size == 32


def test_truncate_and_sync_keep_the_cache_consistent():
    model = tiny(seed=4)
    lm = HFLM(model, "m", [EOS])
    a, b = prompt_of(1, n=20), prompt_of(2, n=9)[1:]
    lm.extend(a)
    lm.truncate(10)
    out = lm.extend(b)
    with torch.inference_mode():
        ref = model(input_ids=torch.tensor([a[:10] + b])).logits[0, 10:]
    torch.testing.assert_close(out.logits, ref, atol=2e-5, rtol=1e-4)
    other = a[:7] + prompt_of(5, n=6)[1:]
    out = lm.sync(other)  # keeps the 7 common tokens, feeds the rest
    with torch.inference_mode():
        ref = model(input_ids=torch.tensor([other])).logits[0, 7:]
    torch.testing.assert_close(out.logits, ref, atol=2e-5, rtol=1e-4)
    assert lm.tokens == other and lm.sync(other) is None
    lm.reset()
    assert lm.length == 0
    torch.testing.assert_close(lm.extend(other).logits[7:], ref, atol=2e-5, rtol=1e-4)


def test_exact_rule_reproduces_the_target_on_transformer_models(pair):
    draft, target = pair
    for pid in range(6):
        prompt = prompt_of(pid)
        y = greedy_generate(target, prompt, 30)
        for gamma, bonus in ((4, True), (16, True), (5, False)):
            res = speculative_decode(draft, target, prompt, ExactRule(), gamma=gamma, max_new_tokens=30, bonus=bonus)
            assert res.tokens == y
        relaxed = speculative_decode(draft, target, prompt, TopKRule(k=5), gamma=4, max_new_tokens=30)
        assert len(relaxed.tokens) == 30 or relaxed.tokens[-1] == EOS


@pytest.mark.parametrize("kind", ["llama", "qwen"])
def test_repetition_penalty_is_the_one_of_generate(kind):
    """AutoJudge's search calls `generate` for the target, which applies the repetition penalty of
    the model's generation_config (1.05 for Qwen2.5-7B). A penalised HFLM must make the same
    choices as `generate`, and different ones from the plain argmax."""
    model = tiny(kind, seed=6)
    plain, penalised = HFLM(model, "plain", [EOS]), HFLM(model, "penalised", [EOS], repetition_penalty=1.5)
    different = 0
    for pid in range(5):
        prompt = prompt_of(pid, n=12)
        with torch.inference_mode():
            ref = model.generate(torch.tensor([prompt]), do_sample=False, repetition_penalty=1.5, max_new_tokens=25,
                                 eos_token_id=EOS, pad_token_id=0)[0, len(prompt):].tolist()
        assert greedy_generate(penalised, prompt, 25) == ref
        different += int(greedy_generate(plain, prompt, 25) != ref)
        # the penalty also holds on blocks fed at once (row i has seen the block up to token i)
        sequence = prompt + ref
        penalised.reset()
        block = penalised.extend(sequence).logits.argmax(-1).tolist()
        assert block[len(prompt) - 1 : -1] == ref
    assert different > 0


def their_hidden_blocks(draft_model, target_model, sequence, pos, draft_tok, target_tok):
    """AutoJudge's calc_hiddens.py: two full passes of each model, on the sequence holding the
    draft's token and on the one holding the target's token; hidden states at pos and pos - 1."""
    blocks, prev = [], []
    for token in (draft_tok, target_tok):
        ids = list(sequence)
        ids[pos] = token
        with torch.inference_mode():
            hd = draft_model.model(input_ids=torch.tensor([ids])).last_hidden_state[0]
            ht = target_model.model(input_ids=torch.tensor([ids])).last_hidden_state[0]
        blocks += [hd[pos], ht[pos]]
        prev += [hd[pos - 1], ht[pos - 1]]
    return torch.cat(blocks).float(), torch.cat(prev).float()


@pytest.mark.parametrize("penalty", [1.0, 1.5])
def test_published_format_roundtrip(pair, tmp_path, penalty):
    draft, target = pair
    if penalty != 1.0:  # the published Qwen file: labels mined against a penalised target
        target = HFLM(target.model, "tiny-target", [EOS], repetition_penalty=penalty)
    tokenizer = IdTokenizer()
    cfg = SearchConfig.autojudge_compatible(max_new_tokens=24)
    records, searched = [], {}
    for pid in range(8):
        prompt = prompt_of(pid)
        out = label_search(draft, target, tokenizer, prompt, SPEC, cfg, problem_id=pid)
        searched[pid] = out
        sequence = prompt + out["final_tokens"]
        changed, hiddens, prev_hiddens = [], [], []
        for r in out["records"]:
            pos = len(prompt) + r["pos"]
            changed.append((pos, r["important"], r["target_tok"], r["draft_tok"]))
            h, hp = their_hidden_blocks(draft.model, target.model, sequence, pos, r["draft_tok"], r["target_tok"])
            hiddens.append(h)
            prev_hiddens.append(hp)
        # like the real files, "id" restarts in every shard of their search: it is not a problem index
        records.append({"id": pid % 3, "current_response": torch.tensor([sequence]), "changed_token_indices": changed,
                        "hiddens": hiddens, "prev_hiddens": prev_hiddens, "colored_tokens": None,
                        "target_answer": [out["target_answer"]], "draft_answer": [out["draft_answer"]]})
    n_total = sum(len(r["changed_token_indices"]) for r in records)
    labels = [c[1] for r in records for c in r["changed_token_indices"]]
    assert n_total > 20 and 0 < sum(labels) < n_total, "the tiny task should give both kinds of label"

    file = tmp_path / "release.pt"
    torch.save(records, file)
    loaded = load_release_file(file)
    store = convert_release(loaded, tmp_path / "store", "tiny-draft", "tiny-target", meta={"target_repetition_penalty": penalty},
                            dims=(16, 32), prompt_ids_fn=lambda pid: prompt_of(pid))
    meta = store.meta()
    assert meta["checks"]["prompt_match_by_position"] == 8 and meta["checks"]["distinct_problem_ids"] == 8
    assert [p["id"] for p in store.problems()] == list(range(8)) and len(store) == n_total
    ours = [r for pid in range(8) for r in searched[pid]["records"]]
    assert [m["pos"] for m in store.mismatches()] == [r["pos"] for r in ours]
    assert store.labels().tolist() == [int(r["important"]) for r in ours]

    # their hidden states (full passes) = ours (cached passes inside the search)
    for key in ("dd", "dt", "prev_d", "prev_t"):
        mine = np.concatenate([searched[pid]["hidden"][key] for pid in range(8) if len(searched[pid]["records"])])
        np.testing.assert_allclose(np.asarray(store.hidden(key)), mine, atol=5e-5, rtol=1e-3)
    assert store.features("DD-DT").shape == (n_total, 48)

    # signals recomputed from the stored "previous position" states = signals logged by the search
    check = signals_from_prev_hidden(store, draft.head.weight.detach().float(), target.head.weight.detach().float(), device="cpu", chunk=7,
                                     target_repetition_penalty=penalty)
    assert check["target_argmax_match"] == 1.0 and check["draft_argmax_match"] == 1.0
    if penalty != 1.0:  # read without the penalty, the stored target tokens look wrong: the symptom seen on the real file
        assert check["target_argmax_match_without_penalty"] < 1.0
    for name in ("kl_pq", "ent_p_top3", "p_draft_tok", "rank_draft", "logp_margin", "ent_p_norm"):
        np.testing.assert_allclose(store.column(name), [r[name] for r in ours], rtol=2e-3, atol=2e-4)


def test_precision_of_stored_hidden_states_is_read_from_their_bits():
    """AutoJudge's files hold float32 numbers computed in bfloat16 (their scripts load the models
    with torch_dtype=auto). The bit pattern tells, exactly, without a model."""
    from judge_audit.release import stored_precision

    x = torch.randn(300, 64) * 3
    assert stored_precision(x.numpy())["precision"] == "float32"
    assert stored_precision(x.bfloat16().float().numpy())["precision"] == "bfloat16"
    assert stored_precision(x.half().float().numpy())["precision"] == "float16"


def test_prompt_end_can_be_found_from_the_assistant_header(tmp_path):
    assert find_subsequence_end([5, 9, 8, 7, 1, 9, 8, 7, 3], [9, 8, 7]) == 8
    assert find_subsequence_end([1, 2, 3], [4]) is None
    record = {"id": 0, "current_response": torch.tensor([[5, 9, 8, 7, 11, 12, 13]]), "changed_token_indices": [(5, True, 12, 20)],
              "hiddens": [torch.zeros(2 * (16 + 32))], "prev_hiddens": [torch.zeros(2 * (16 + 32))]}
    store = convert_release([record], tmp_path / "s", "d", "t", meta={}, dims=(16, 32), assistant_header=[9, 8, 7])
    assert store.problems()[0]["n_prompt"] == 4 and store.mismatches()[0]["pos"] == 1
    with pytest.raises(ValueError):
        convert_release([dict(record, hiddens=[torch.zeros(10)])], tmp_path / "bad", "d", "t", meta={}, dims=(16, 32), assistant_header=[9, 8, 7])


@pytest.mark.parametrize("tie", [False, True])
def test_output_head_is_read_from_the_checkpoint_files(tmp_path, tie):
    pytest.importorskip("safetensors")
    model = tiny(seed=5, tie=tie)
    model.save_pretrained(tmp_path / "ckpt")
    w = load_unembedding(str(tmp_path / "ckpt"))
    torch.testing.assert_close(w, model.get_output_embeddings().weight.detach().float())


def test_heads_of_different_sizes_are_compared_on_the_common_vocabulary():
    """Qwen2.5-0.5B and Qwen2.5-7B: same tokenizer, output heads of 151,936 and 152,064 rows."""
    torch.manual_seed(0)
    small = transformers.LlamaForCausalLM(transformers.LlamaConfig(
        vocab_size=VOCAB, hidden_size=16, intermediate_size=32, num_hidden_layers=1, num_attention_heads=2,
        num_key_value_heads=1, max_position_embeddings=64)).eval()
    big = transformers.LlamaForCausalLM(transformers.LlamaConfig(
        vocab_size=VOCAB + 8, hidden_size=32, intermediate_size=64, num_hidden_layers=1, num_attention_heads=2,
        num_key_value_heads=1, max_position_embeddings=64)).eval()
    draft, target = HFLM(small, "small", [EOS]), HFLM(big, "big", [EOS])
    target.limit_vocab(VOCAB)
    prompt = prompt_of(3)
    assert target.extend(prompt).logits.shape == (len(prompt), VOCAB)
    target.reset()
    res = speculative_decode(draft, target, prompt, TopKRule(k=3), gamma=4, max_new_tokens=12)
    assert all(0 <= m["kl_pq"] < 50 and m["target_tok"] < VOCAB for m in res.mismatches)
    assert max(res.tokens) < VOCAB
