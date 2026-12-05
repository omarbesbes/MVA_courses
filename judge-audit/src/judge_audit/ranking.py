"""Q4: which signal knows that a mismatch is harmful?

Reference: the search labels (1 = important). Each signal is turned into a RISK score, larger
meaning "more likely important". Reported for each signal, on the same mismatches:

``auroc``             area under the ROC curve: the probability that a random important mismatch
                      has a larger risk than a random harmless one (0.5 chance, 1 perfect)
``auroc_flipped``     True when the signal works better with the opposite orientation than the
                      one its method assumes (then ``auroc_best = 1 - auroc``)
``auprc``             area under the precision-recall curve (the important class is the minority)
``accept_at_recall``  share of HARMLESS mismatches accepted when the threshold is set so that a
                      share ``recall`` (default 0.9) of the important ones is rejected. This is
                      the operating point AutoJudge uses, and what turns into speed.
confidence intervals  bootstrap over problems (mismatches of one problem are not independent)
``delta_vs_reference`` paired bootstrap of the AUROC difference with a reference score
                      (the trained judge): "does training add anything to a free signal?"
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.stats import rankdata


def auroc(y: np.ndarray, score: np.ndarray) -> float:
    """Mann-Whitney AUROC with ties counted as one half. NaN when a class is missing."""
    y = np.asarray(y).astype(bool)
    n_pos, n_neg = int(y.sum()), int((~y).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = rankdata(score)
    return float((ranks[y].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def auprc(y: np.ndarray, score: np.ndarray) -> float:
    """Average precision of the important class."""
    y = np.asarray(y).astype(bool)
    if y.sum() == 0:
        return float("nan")
    order = np.argsort(-score, kind="stable")
    hits = y[order]
    precision = np.cumsum(hits) / np.arange(1, len(hits) + 1)
    return float(precision[hits].mean())


def accept_at_recall(y: np.ndarray, risk: np.ndarray, recall: float = 0.9) -> Tuple[float, float]:
    """(share of harmless mismatches accepted, threshold) when rejecting ``risk >= threshold``
    catches at least ``recall`` of the important mismatches."""
    y = np.asarray(y).astype(bool)
    important = np.sort(risk[y])
    if len(important) == 0 or (~y).sum() == 0:
        return float("nan"), float("nan")
    k = int(np.floor((1.0 - recall) * len(important)))
    threshold = important[min(k, len(important) - 1)]
    return float((risk[~y] < threshold).mean()), float(threshold)


def roc_curve_points(y: np.ndarray, risk: np.ndarray, n_points: int = 200) -> Dict[str, List[float]]:
    """A thinned ROC curve (false positive rate, true positive rate) for plotting."""
    y = np.asarray(y).astype(bool)
    order = np.argsort(-risk, kind="stable")
    tps = np.cumsum(y[order]) / max(1, y.sum())
    fps = np.cumsum(~y[order]) / max(1, (~y).sum())
    idx = np.unique(np.linspace(0, len(order) - 1, num=min(n_points, len(order))).astype(int))
    return {"fpr": [0.0] + fps[idx].tolist() + [1.0], "tpr": [0.0] + tps[idx].tolist() + [1.0]}


def _bootstrap_indices(groups: np.ndarray, n_boot: int, seed: int) -> List[np.ndarray]:
    unique, inverse = np.unique(groups, return_inverse=True)
    members = [np.flatnonzero(inverse == g) for g in range(len(unique))]
    rng = np.random.default_rng(seed)
    return [np.concatenate([members[g] for g in rng.integers(0, len(unique), size=len(unique))]) for _ in range(n_boot)]


def _ci(values: Sequence[float], level: float = 0.95) -> Tuple[float, float]:
    values = np.asarray([v for v in values if np.isfinite(v)])
    if len(values) == 0:
        return float("nan"), float("nan")
    lo, hi = np.quantile(values, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(lo), float(hi)


def rank_signals(
    risks: Dict[str, np.ndarray],
    y: np.ndarray,
    groups: np.ndarray,
    reference: Optional[str] = None,
    recall: float = 0.9,
    n_boot: int = 200,
    seed: int = 0,
) -> List[Dict[str, Any]]:
    """Score every risk column against the labels. Rows are sorted by decreasing AUROC.

    ``risks[name]`` must already be oriented (larger = more likely important). Rows with a
    non-finite value in a column are dropped for that column only (and counted)."""
    y = np.asarray(y).astype(int)
    samples = _bootstrap_indices(groups, n_boot, seed) if n_boot > 0 else []
    boot: Dict[str, List[float]] = {}
    rows: List[Dict[str, Any]] = []
    for name, risk in risks.items():
        risk = np.asarray(risk, dtype=np.float64)
        ok = np.isfinite(risk)
        a = auroc(y[ok], risk[ok])
        acc, thr = accept_at_recall(y[ok], risk[ok], recall)
        row: Dict[str, Any] = {
            "signal": name,
            "n": int(ok.sum()),
            "n_dropped": int((~ok).sum()),
            "auroc": a,
            "auroc_best": max(a, 1 - a) if np.isfinite(a) else a,
            "auroc_flipped": bool(np.isfinite(a) and a < 0.5),
            "auprc": auprc(y[ok], risk[ok]),
            f"accept_at_recall_{recall:g}": acc,
            "threshold": thr,
        }
        if samples:
            b_auc, b_acc = [], []
            for idx in samples:
                idx = idx[ok[idx]]
                b_auc.append(auroc(y[idx], risk[idx]))
                b_acc.append(accept_at_recall(y[idx], risk[idx], recall)[0])
            boot[name] = b_auc
            row["auroc_ci"] = list(_ci(b_auc))
            row[f"accept_at_recall_{recall:g}_ci"] = list(_ci(b_acc))
        rows.append(row)
    if reference is not None and reference in boot:
        ref = np.asarray(boot[reference])
        for row in rows:
            diff = np.asarray(boot[row["signal"]]) - ref
            row["delta_vs_reference"] = float(row["auroc"] - next(r["auroc"] for r in rows if r["signal"] == reference))
            row["delta_vs_reference_ci"] = list(_ci(diff))
    rows.sort(key=lambda r: -r["auroc"] if np.isfinite(r["auroc"]) else 1.0)
    return rows


def format_table(rows: Sequence[Dict[str, Any]], recall: float = 0.9) -> str:
    """Markdown table of a ranking."""
    key = f"accept_at_recall_{recall:g}"
    lines = [
        f"| signal | AUROC | 95% CI | accepted harmless at {recall:.0%} recall | AUPRC | n |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        ci = r.get("auroc_ci")
        ci_text = f"{ci[0]:.3f} to {ci[1]:.3f}" if ci else ""
        note = " (orientation reversed)" if r.get("auroc_flipped") else ""
        lines.append(
            f"| {r['signal']}{note} | {r['auroc']:.3f} | {ci_text} | {r[key]:.1%} | {r['auprc']:.3f} | {r['n']} |"
        )
    return "\n".join(lines) + "\n"
