"""Answer-level metrics of a decoding run (slides "Metric 1" and "Metric 2").

A RUN is one rule with one threshold on all the problems of a task. It is compared, problem by
problem, with the BASELINE: the target decoding alone.

Fidelity (Q1)
    A FLIP is a problem whose final answer differs from the target's own. Flips are split in
    three, because accuracy only sees a difference of two of them:
      right -> wrong          the run broke a correct answer
      wrong -> right          the run fixed a wrong answer
      wrong -> another wrong  invisible to accuracy; the answer is still not the target's
    (change in accuracy = wrong->right minus right->wrong).

Cost (Q2)
    C      mean number of target passes per answer (the honest speed measure)
    Lambda length inflation: total tokens written by the run / total tokens of the target alone
    tau    tokens per target pass, what papers report; tau = Lambda * (target length) / C
    saved  share of target passes saved with respect to a reference cost (the exact rule's, or
           the target alone's)

Uncertainty: bootstrap over problems; :func:`paired_difference` for two runs on the same problems.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence

import numpy as np


def index_by_id(rows: Sequence[Dict[str, Any]]) -> Dict[Any, Dict[str, Any]]:
    return {r["id"]: r for r in rows}


def run_metrics(
    run: Sequence[Dict[str, Any]],
    baseline: Sequence[Dict[str, Any]],
    equiv: Callable[[str, str], bool],
    reference_cost: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Metrics of ``run`` against ``baseline`` (the target alone) on their common problems.

    Rows need: ``id``, ``answer`` (extracted), ``correct`` (bool), ``n_tokens``, ``target_passes``.
    ``reference_cost``: rows of the run whose cost defines 0% saved (default: the baseline)."""
    base = index_by_id(baseline)
    ref = index_by_id(reference_cost) if reference_cost is not None else base
    ids = [r["id"] for r in run if r["id"] in base and r["id"] in ref]
    if not ids:
        raise ValueError("the run and the baseline share no problem")
    by_id = index_by_id(run)
    flips = r2w = w2r = w2w = correct = base_correct = 0
    tokens = base_tokens = passes = ref_passes = relaxed = 0
    for i in ids:
        r, b = by_id[i], base[i]
        same = equiv(r["answer"], b["answer"])
        flips += int(not same)
        if not same:
            if b["correct"] and not r["correct"]:
                r2w += 1
            elif not b["correct"] and r["correct"]:
                w2r += 1
            elif not b["correct"] and not r["correct"]:
                w2w += 1
            # right -> right with a different string cannot happen under the same equivalence,
            # except through formatting; it is counted in `flips` only
        correct += int(bool(r["correct"]))
        base_correct += int(bool(b["correct"]))
        tokens += r["n_tokens"]
        base_tokens += b["n_tokens"]
        passes += r["target_passes"]
        ref_passes += ref[i]["target_passes"]
        relaxed += r.get("n_relaxed", 0)
    n = len(ids)
    return {
        "n": n,
        "flip": flips / n,
        "right_to_wrong": r2w / n,
        "wrong_to_right": w2r / n,
        "wrong_to_wrong": w2w / n,
        "accuracy": correct / n,
        "accuracy_target": base_correct / n,
        "cost": passes / n,
        "cost_reference": ref_passes / n,
        "saved": 1.0 - passes / ref_passes if ref_passes else float("nan"),
        "length_inflation": tokens / base_tokens if base_tokens else float("nan"),
        "tokens_per_pass": tokens / passes if passes else float("nan"),
        "mean_tokens": tokens / n,
        "relaxed_per_answer": relaxed / n,
    }


def bootstrap_run_metrics(
    run: Sequence[Dict[str, Any]],
    baseline: Sequence[Dict[str, Any]],
    equiv: Callable[[str, str], bool],
    reference_cost: Optional[Sequence[Dict[str, Any]]] = None,
    keys: Sequence[str] = ("flip", "accuracy", "saved", "length_inflation", "cost"),
    n_boot: int = 1000,
    seed: int = 0,
) -> Dict[str, List[float]]:
    """95% bootstrap intervals (resampling problems) for the metrics in ``keys``."""
    base = index_by_id(baseline)
    ref = index_by_id(reference_cost) if reference_cost is not None else base
    rows = [r for r in run if r["id"] in base and r["id"] in ref]
    # per-problem quantities, so each resample is a few sums
    same = np.array([equiv(r["answer"], base[r["id"]]["answer"]) for r in rows])
    correct = np.array([bool(r["correct"]) for r in rows], dtype=float)
    tokens = np.array([r["n_tokens"] for r in rows], dtype=float)
    base_tokens = np.array([base[r["id"]]["n_tokens"] for r in rows], dtype=float)
    passes = np.array([r["target_passes"] for r in rows], dtype=float)
    ref_passes = np.array([ref[r["id"]]["target_passes"] for r in rows], dtype=float)
    rng = np.random.default_rng(seed)
    n = len(rows)
    draws: Dict[str, List[float]] = {k: [] for k in keys}
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        values = {
            "flip": float((~same[idx]).mean()),
            "accuracy": float(correct[idx].mean()),
            "saved": float(1.0 - passes[idx].sum() / ref_passes[idx].sum()),
            "length_inflation": float(tokens[idx].sum() / base_tokens[idx].sum()),
            "cost": float(passes[idx].mean()),
        }
        for k in keys:
            draws[k].append(values[k])
    return {k: [float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))] for k, v in draws.items()}


def paired_difference(
    values_a: Sequence[float], values_b: Sequence[float], n_boot: int = 2000, seed: int = 0
) -> Dict[str, float]:
    """Mean of (a - b) over the same problems, with a 95% paired-bootstrap interval."""
    a, b = np.asarray(values_a, dtype=float), np.asarray(values_b, dtype=float)
    if a.shape != b.shape:
        raise ValueError("paired samples must have the same length")
    diff = a - b
    rng = np.random.default_rng(seed)
    means = [diff[rng.integers(0, len(diff), size=len(diff))].mean() for _ in range(n_boot)]
    return {"mean": float(diff.mean()), "lo": float(np.quantile(means, 0.025)), "hi": float(np.quantile(means, 0.975))}


def oracle_summary(problems: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Costs read from a search store's problems: target alone, exact rule, oracle (Q5)."""
    rows = [p for p in problems if p.get("passes_oracle") is not None and p.get("passes_exact") is not None]
    if not rows:
        return {"n": 0}
    target = np.array([p["passes_target"] for p in rows], dtype=float)
    exact = np.array([p["passes_exact"] for p in rows], dtype=float)
    oracle = np.array([p["passes_oracle"] for p in rows], dtype=float)
    final_len = np.array([len(p["final_tokens"]) for p in rows], dtype=float)
    return {
        "n": len(rows),
        "cost_target": float(target.mean()),
        "cost_exact": float(exact.mean()),
        "cost_oracle": float(oracle.mean()),
        "saved_exact_vs_target": float(1 - exact.sum() / target.sum()),
        "saved_oracle_vs_target": float(1 - oracle.sum() / target.sum()),
        "saved_oracle_vs_exact": float(1 - oracle.sum() / exact.sum()),
        "length_inflation_oracle": float(final_len.sum() / target.sum()),
        "tokens_per_pass_exact": float(target.sum() / exact.sum()),
        "tokens_per_pass_oracle": float(final_len.sum() / oracle.sum()),
        "share_final_equivalent": float(np.mean([bool(p.get("final_equiv", True)) for p in rows])),
        "share_draft_equivalent": float(np.mean([bool(p.get("draft_equiv", False)) for p in rows])),
    }


def label_agreement(a: Sequence[Dict[str, Any]], b: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Compare two sets of labelled mismatches (rows with id, pos, draft_tok, important).

    Two searches of the same problem follow the same path until their first disagreement, so
    agreement is reported both on all mismatches found by both and on each problem's FIRST
    mismatch, which is always comparable."""
    def table(rows):
        out: Dict[Any, Dict[tuple, bool]] = {}
        for r in rows:
            out.setdefault(r["id"], {})[(int(r["pos"]), int(r["draft_tok"]))] = bool(r["important"])
        return out

    ta, tb = table(a), table(b)
    ids = sorted(set(ta) & set(tb))
    common = same = first_n = first_same = only_a = only_b = identical_problems = 0
    for i in ids:
        keys_a, keys_b = set(ta[i]), set(tb[i])
        both = keys_a & keys_b
        common += len(both)
        same += sum(ta[i][k] == tb[i][k] for k in both)
        only_a += len(keys_a - keys_b)
        only_b += len(keys_b - keys_a)
        identical_problems += int(ta[i] == tb[i])
        if keys_a and keys_b:
            fa, fb = min(keys_a), min(keys_b)
            if fa == fb:
                first_n += 1
                first_same += int(ta[i][fa] == tb[i][fb])
    return {
        "problems_compared": len(ids),
        "problems_identical": identical_problems,
        "mismatches_in_both": common,
        "label_agreement_in_both": same / common if common else float("nan"),
        "only_in_first": only_a,
        "only_in_second": only_b,
        "first_mismatch_compared": first_n,
        "first_mismatch_agreement": first_same / first_n if first_n else float("nan"),
    }
