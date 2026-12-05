"""Unit tests of the pieces that need no model: answers, prompts, rules, signals, classifier,
ranking, metrics, file helpers."""

import hashlib
import json
import pickle

import numpy as np
import pytest
import torch

from judge_audit import answers as A
from judge_audit.classifier import LinearHead, load_sklearn_head, out_of_fold_scores, recall_thresholds, train_head
from judge_audit.io_utils import JsonlShard, read_jsonl, shard_indices
from judge_audit.metrics import label_agreement, run_metrics
from judge_audit.ranking import accept_at_recall, auprc, auroc, rank_signals
from judge_audit.rules import BlockContext, EntropyGateRule, FLyRule, JuDiRule, TopKRule, make_rule
from judge_audit.signals import RISK_SIGN, SIGNAL_NAMES, compute_signals
from judge_audit.tasks import GSM8K_SHOTS, gsm8k_chat_messages, llama_gsm8k_prompt, llama_math_prompt


# ---------------------------------------------------------------------------- answers
def test_gsm8k_extraction_follows_lm_eval():
    assert A.extract_gsm8k("So 3 * 4 = 12. The final answer is 12") == "12"
    assert A.extract_gsm8k("The final answer is $1,234.50.") == "$1,234.50."
    assert A.extract_gsm8k("The final answer is 5. Wait. The final answer is -7") == "-7"  # the last one
    assert A.extract_gsm8k("I do not know") == A.INVALID_GSM8K
    assert A.extract_gsm8k("The final answer is [answer]") == A.INVALID_GSM8K  # the prompt's own wording
    # real output of a small model: AutoJudge's (lm-eval's) regex is case-sensitive
    real = "9 eggs/day * $2/egg = $18/day\n\nTherefore, the final answer is $18."
    assert A.extract_gsm8k(real) == A.INVALID_GSM8K
    assert A.extract_gsm8k_lenient(real) == "$18."
    assert A.extract_gsm8k_lenient("The final answer is: **42**") == "42"
    assert A.extract_gsm8k_lenient("the final answer is [answer]") == A.INVALID_GSM8K
    lenient = A.answer_spec("gsm8k", "lenient")
    assert lenient.equiv(lenient.extract(real), "18") and lenient.name == "gsm8k/lenient"


def test_gsm8k_equivalence_modes():
    strict, numeric = A.answer_spec("gsm8k", "lm_eval"), A.answer_spec("gsm8k", "numeric")
    assert strict.equiv("$1,234.", "1234")
    assert not strict.equiv("18.00", "18")  # AutoJudge compares strings
    assert numeric.equiv("18.00", "18")
    assert not numeric.equiv("18", "19")
    assert strict.equiv(A.INVALID_GSM8K, A.INVALID_GSM8K)  # two unreadable answers count as the same
    assert A.gsm8k_gold("Natalia sold 48/2 = 24 clips.\n#### 72") == "72"


def test_math_extraction_and_normalisation():
    text = "Therefore, the final answer is: $\\boxed{\\dfrac{3}{4}}$. I hope it is correct."
    assert A.last_boxed_only_string(text) == "\\boxed{\\dfrac{3}{4}}"
    assert A.extract_math("so $x = \\boxed{100,000}$") == "100000"
    assert A.extract_math("\\boxed{5 \\text{ cm}}") == "5"
    assert A.extract_math("nested \\boxed{\\frac{a}{\\sqrt{b}}} end") == "\\frac{a}{\\sqrt{b}}"
    assert A.extract_math("first \\boxed{1} then \\boxed{2}") == "2"
    assert A.extract_math("no box here") == A.INVALID_MATH
    assert A.math_equiv("\\frac{1}{2}", "\\frac{1}{2}", use_sympy=False)
    assert not A.math_equiv(A.INVALID_MATH, "3")


def test_math_sympy_equivalence_when_available():
    if not A.sympy_latex_available():
        pytest.skip("sympy cannot parse LaTeX here (antlr4-python3-runtime==4.11 missing)")
    assert A.math_equiv("\\frac{1}{2}", "0.5")
    assert A.math_equiv("2\\sqrt{2}", "\\sqrt{8}")
    assert not A.math_equiv("\\frac{1}{2}", "\\frac{1}{3}")


# ---------------------------------------------------------------------------- prompts
def test_llama_prompts_are_the_verified_ones():
    """Fingerprints of prompts that were compared character by character with AutoJudge's
    prompts.py. If one changes, the published labels no longer apply to our decoding."""
    digest = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]  # noqa: E731
    assert digest(llama_gsm8k_prompt("Q?", 0)) == "149fd52a17defa19"
    assert digest(llama_gsm8k_prompt("Q?", 8)) == "ab3152278c8e7a19"
    assert digest(llama_math_prompt("Q?", "autojudge")) == "54aec88576457fa2"


def test_prompt_structure():
    p0, p8 = llama_gsm8k_prompt("How many?", 0), llama_gsm8k_prompt("How many?", 8)
    assert p0.startswith("<|begin_of_text|>") and p0.endswith("<|start_header_id|>assistant<|end_header_id|>")
    assert p8.count("The final answer is") == 8 + 9  # 8 solved examples + 9 format reminders
    assert len(GSM8K_SHOTS) == 8
    messages = gsm8k_chat_messages("How many?", 8)
    assert len(messages) == 17 and messages[-1]["role"] == "user" and "How many?" in messages[-1]["content"]
    assert llama_math_prompt("x", "chat").startswith("<|begin_of_text|>")
    assert not llama_math_prompt("x", "autojudge").startswith("<|begin_of_text|>")


# ---------------------------------------------------------------------------- signals and rules
def _ctx(p_logits, q_logits, drafts):
    p_logits, q_logits = torch.tensor(p_logits, dtype=torch.float32), torch.tensor(q_logits, dtype=torch.float32)
    d = torch.tensor(drafts)
    choice = p_logits.argmax(-1)
    return BlockContext(d, choice, choice == d, p_logits, q_logits, start_rel=0)


def test_signals_against_hand_computation():
    p = np.array([0.5, 0.4, 0.1])
    q = np.array([0.3, 0.6, 0.1])
    s = compute_signals(torch.tensor(np.log(p))[None], torch.tensor(np.log(q))[None], torch.tensor([1]), torch.tensor([0]))
    assert float(s["kl_pq"]) == pytest.approx(0.5 * np.log(0.5 / 0.3) + 0.4 * np.log(0.4 / 0.6), abs=1e-6)
    assert float(s["tv"]) == pytest.approx(0.2, abs=1e-6)
    assert float(s["p_max"]) == pytest.approx(0.5) and float(s["p_draft_tok"]) == pytest.approx(0.4)
    assert float(s["rank_draft"]) == 1.0
    assert float(s["logp_margin"]) == pytest.approx(np.log(0.5 / 0.4), abs=1e-6)
    assert float(s["ent_p"]) == pytest.approx(-(p * np.log(p)).sum(), abs=1e-6)
    assert float(s["ent_p_norm"]) == pytest.approx(-(p * np.log(p)).sum() / np.log(3), abs=1e-6)
    assert set(s) == set(SIGNAL_NAMES) == set(RISK_SIGN)


def test_same_kl_can_mean_harmless_or_harmful():
    """The slide's example: two positions with identical distributions have identical signals,
    whatever the tokens mean."""
    p, q = np.log([[0.5, 0.4, 0.1]]), np.log([[0.3, 0.6, 0.1]])
    a = compute_signals(torch.tensor(p), torch.tensor(q), torch.tensor([1]), torch.tensor([0]))
    b = compute_signals(torch.tensor(p), torch.tensor(q), torch.tensor([1]), torch.tensor([0]))
    assert float(a["kl_pq"]) == float(b["kl_pq"]) == pytest.approx(0.0932, abs=1e-3)


def test_topk_and_judi_rules():
    p = np.log([[0.5, 0.4, 0.1], [0.95, 0.04, 0.01], [0.5, 0.4, 0.1]])
    q = np.log([[0.3, 0.6, 0.1], [0.1, 0.8, 0.1], [0.05, 0.05, 0.9]])
    ctx = _ctx(p, q, [1, 1, 2])
    assert ctx.exact.tolist() == [False, False, False]
    assert TopKRule(k=2).judge(ctx).tolist() == [True, True, False]
    kl = ctx.signals()["kl_pq"].tolist()
    assert JuDiRule(tau=kl[0] + 1e-3, conf=None).judge(ctx).tolist() == [True, False, False]
    # the confidence gate blocks position 1 even with a huge tau
    assert JuDiRule(tau=100.0, conf=0.9).judge(ctx).tolist() == [True, False, True]
    assert make_rule("judi:tau=0.25,conf=none").params == {"tau": 0.25, "conf": None}
    assert make_rule({"kind": "topk", "k": 4}).tag == "topk_k4"
    with pytest.raises(ValueError):
        make_rule("nonsense")


def _explicit_fly(exact, win_len):
    n = len(exact)
    ok = [False] * n
    if n >= win_len:
        for w in range(n - win_len + 1):
            ok[w] = (not exact[w]) and all(exact[w + 1 : w + win_len])
        for i in range(n - win_len, n):
            ok[i] = False
    return ok


def test_fly_window_matches_the_released_logic():
    rng = np.random.default_rng(0)
    rule = FLyRule(theta=0.0, win_len=6)
    for _ in range(200):
        n = int(rng.integers(1, 20))
        exact = (rng.random(n) < 0.8).tolist()
        assert rule.window_ok(torch.tensor(exact)).tolist() == _explicit_fly(exact, 6)
    # a mismatch followed by five matches, with room after the window, is accepted
    assert rule.window_ok(torch.tensor([False] + [True] * 6)).tolist() == [True] + [False] * 6
    # no room after the window: not accepted
    assert rule.window_ok(torch.tensor([False] + [True] * 5)).tolist() == [False] * 6


def test_entropy_gate_orientation():
    confident = np.log([[0.98, 0.01, 0.01]])
    unsure = np.log([[0.4, 0.35, 0.25]])
    q = np.log([[0.1, 0.8, 0.1]])
    assert EntropyGateRule(theta=0.3).judge(_ctx(confident, q, [1])).tolist() == [False]
    assert EntropyGateRule(theta=0.3).judge(_ctx(unsure, q, [1])).tolist() == [True]
    assert FLyRule(theta=0.3, win_len=2).judge(_ctx(np.repeat(confident, 3, 0), np.repeat(q, 3, 0), [1, 0, 0])).tolist() == [False] * 3


# ---------------------------------------------------------------------------- classifier
def _synthetic(n=600, d=12, seed=0):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=d)
    X = rng.normal(size=(n, d)).astype(np.float32)
    y = ((X @ w + 0.5 * rng.normal(size=n)) > 0).astype(int)
    groups = np.repeat(np.arange(n // 6), 6)
    return X, y, groups


def test_train_head_save_load_and_thresholds(tmp_path):
    X, y, groups = _synthetic()
    head, report = train_head(X, y, groups, features="DT", name="t", c_grid=[0.01, 1.0])
    assert report["auroc_val"] > 0.9 and report["best_C"] in (0.01, 1.0)
    head.save(tmp_path / "h.npz")
    again = LinearHead.load(tmp_path / "h.npz")
    np.testing.assert_allclose(again.proba(X), head.proba(X))
    assert again.thresholds == head.thresholds and "recall_0.9" in again.thresholds
    # torch path = numpy path
    xt = torch.tensor(X)
    np.testing.assert_allclose(again.proba_torch(xt[:, :0], xt).numpy(), head.proba(X), rtol=1e-5, atol=1e-6)
    # the recall threshold does what it says
    proba = head.proba(X)
    t = recall_thresholds(y, proba)["recall_0.9"]
    assert (proba[y == 1] >= t).mean() >= 0.9


def test_out_of_fold_scores_never_see_their_problem():
    X, y, groups = _synthetic(seed=1)
    oof = out_of_fold_scores(X, y, groups, C=1.0, n_splits=4)
    assert np.isfinite(oof).all() and auroc(y, oof) > 0.9
    # labels that are pure noise cannot be predicted out of fold
    noise = np.random.default_rng(3).integers(0, 2, size=len(y))
    assert abs(auroc(noise, out_of_fold_scores(X, noise, groups, C=1.0, n_splits=4)) - 0.5) < 0.1


def test_third_party_head_loader_accepts_sklearn_and_refuses_code(tmp_path):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    X, y, _ = _synthetic(d=10)
    scaler = StandardScaler().fit(X)
    model = LogisticRegression(C=0.5).fit(scaler.transform(X), y)
    good = tmp_path / "good.pkl"
    good.write_bytes(pickle.dumps({"model": model, "scaler": scaler, "youden_threshold": 0.4}))
    head = load_sklearn_head(good, name="x", dims=(4, 6))
    assert head.features == "DD-DT" and head.thresholds == {"youden_threshold": 0.4}
    np.testing.assert_allclose(head.proba(X), model.predict_proba(scaler.transform(X))[:, 1], rtol=1e-6)

    class Evil:
        def __reduce__(self):
            import os

            return (os.system, ("echo should-never-run",))

    bad = tmp_path / "bad.pkl"
    bad.write_bytes(pickle.dumps({"model": Evil(), "scaler": scaler}))
    with pytest.raises(pickle.UnpicklingError):
        load_sklearn_head(bad, name="x", dims=(4, 6))


# ---------------------------------------------------------------------------- ranking and metrics
def test_auroc_matches_sklearn():
    from sklearn.metrics import average_precision_score, roc_auc_score

    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, size=500)
    s = y + rng.normal(size=500)
    s[::7] = 0.5  # ties
    assert auroc(y, s) == pytest.approx(roc_auc_score(y, s), abs=1e-12)
    assert auprc(y, rng.permutation(s)) == pytest.approx(average_precision_score(y, rng.permutation(s)), abs=0.2)
    assert np.isnan(auroc(np.ones(5), np.arange(5)))


def test_accept_at_recall():
    y = np.array([1] * 10 + [0] * 10)
    risk = np.concatenate([np.arange(10, 20), np.arange(0, 10)]).astype(float)  # perfectly separated
    share, threshold = accept_at_recall(y, risk, recall=0.9)
    assert share == 1.0 and (risk[y == 1] >= threshold).mean() >= 0.9
    share, _ = accept_at_recall(y, np.zeros(20), recall=0.9)  # a constant score accepts nothing
    assert share == 0.0


def test_rank_signals_orders_and_reports_intervals():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, size=400)
    groups = np.repeat(np.arange(80), 5)
    risks = {"good": y + 0.3 * rng.normal(size=400), "weak": y + 3 * rng.normal(size=400), "inverted": -(y + 0.3 * rng.normal(size=400))}
    rows = rank_signals(risks, y, groups, reference="good", n_boot=50)
    assert [r["signal"] for r in rows] == ["good", "weak", "inverted"]
    assert rows[0]["auroc_ci"][0] <= rows[0]["auroc"] <= rows[0]["auroc_ci"][1]
    assert rows[2]["auroc_flipped"] and rows[2]["auroc_best"] > 0.9
    assert rows[1]["delta_vs_reference"] < 0 and rows[1]["delta_vs_reference_ci"][1] < 0


def test_run_metrics_counts_the_three_kinds_of_flip():
    equiv = A.gsm8k_equiv_strict
    base = [dict(id=i, answer="10", correct=(i < 6), n_tokens=100, target_passes=100) for i in range(10)]
    run = [dict(b) for b in base]
    for r in run:
        r.update(n_tokens=120, target_passes=12)
    run[0].update(answer="11", correct=False)  # right -> wrong
    run[7].update(answer="12", correct=True)  # wrong -> right
    run[8].update(answer="13", correct=False)  # wrong -> another wrong
    exact = [dict(b, target_passes=20) for b in base]
    m = run_metrics(run, base, equiv, reference_cost=exact)
    assert (m["flip"], m["right_to_wrong"], m["wrong_to_right"], m["wrong_to_wrong"]) == (0.3, 0.1, 0.1, 0.1)
    assert m["accuracy"] == m["accuracy_target"] == 0.6  # accuracy does not see the three flips
    assert m["saved"] == pytest.approx(0.4) and m["length_inflation"] == pytest.approx(1.2)
    assert m["tokens_per_pass"] == pytest.approx(10.0)


def test_label_agreement():
    a = [dict(id=0, pos=3, draft_tok=5, important=True), dict(id=0, pos=9, draft_tok=2, important=False), dict(id=1, pos=1, draft_tok=7, important=False)]
    b = [dict(id=0, pos=3, draft_tok=5, important=True), dict(id=0, pos=9, draft_tok=2, important=True), dict(id=1, pos=1, draft_tok=7, important=False)]
    r = label_agreement(a, b)
    assert r["mismatches_in_both"] == 3 and r["label_agreement_in_both"] == pytest.approx(2 / 3)
    assert r["first_mismatch_agreement"] == 1.0 and r["problems_identical"] == 1


# ---------------------------------------------------------------------------- files
def test_jsonl_shard_resumes_after_a_truncated_write(tmp_path):
    path = tmp_path / "s.jsonl"
    with JsonlShard(path) as shard:
        shard.write({"id": 1, "x": float("nan")})
        shard.write({"id": 2})
    with open(path, "a") as f:
        f.write('{"id": 3, "x": [1, 2')  # a job killed in the middle of a line
    shard = JsonlShard(path)
    assert shard.done == {1, 2} and 3 not in shard
    shard.write({"id": 3})
    shard.close()
    rows = read_jsonl(path)
    assert [r["id"] for r in rows] == [1, 2, 3] and rows[0]["x"] is None
    json.loads(path.read_text().splitlines()[0])  # strict JSON, no NaN


def test_shards_partition_the_problems():
    parts = [shard_indices(11, s, 4) for s in range(4)]
    assert sorted(i for p in parts for i in p) == list(range(11))
