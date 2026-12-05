"""The linear judge: logistic regression on hidden states.

Training follows AutoJudge (``src/train_head_gsm8k.py``): standardise the features, fit
``sklearn.linear_model.LogisticRegression`` for each ``C`` of a logarithmic grid, keep the ``C``
with the best validation AUROC, then refit on all the data. Differences, on purpose:

* the split is by PROBLEM (theirs too: they shuffle problems, not mismatches) and seeded here;
* besides the final judge, :func:`out_of_fold_scores` gives every mismatch a score from a judge
  that never saw its problem, which is what a fair comparison with untrained signals needs;
* the trained judge is saved as plain arrays (``.npz``), never as a pickle.

The judge outputs P(important). A mismatch is accepted when that probability is BELOW the
threshold (``p_head < head_threshold`` in AutoJudge's decoding).

Third-party judges ship as sklearn pickles (JuDi's AutoJudge head, SelfJudge's heads).
Unpickling runs code chosen by the file, so :func:`load_sklearn_head` uses an unpickler that only
accepts the handful of numpy and sklearn classes such a file needs, and converts the result to
plain arrays.
"""

from __future__ import annotations

import io
import logging
import pickle
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .io_utils import atomic_save_npz

logger = logging.getLogger("judge_audit")

# AutoJudge's grid: 10^-7 ... 10^-0.5 in half-decades, then 1, 3, 10, 50, 100
C_GRID: List[float] = [float(c) for c in (10**0.5) ** -np.arange(1, 15)[::-1].astype(float)] + [1.0, 3.0, 10.0, 50.0, 100.0]
RECALL_TARGETS = (0.8, 0.9, 0.95, 0.99)


@dataclass
class LinearHead:
    name: str
    features: str  # 'DD-DT' | 'DT' | 'DD' | 'signals'
    mean: np.ndarray
    scale: np.ndarray
    coef: np.ndarray
    intercept: float
    thresholds: Dict[str, float] = field(default_factory=dict)  # e.g. {'recall_0.9': 0.07}
    meta: Dict[str, Any] = field(default_factory=dict)

    @property
    def n_features(self) -> int:
        return int(self.coef.shape[0])

    def decision(self, X: np.ndarray) -> np.ndarray:
        z = (np.asarray(X, dtype=np.float64) - self.mean) / self.scale
        return z @ self.coef + self.intercept

    def proba(self, X: np.ndarray) -> np.ndarray:
        """P(important) for each row."""
        return 1.0 / (1.0 + np.exp(-self.decision(X)))

    def proba_torch(self, draft_hidden: Any, target_hidden: Any) -> Any:
        """P(important) from the two hidden-state tensors of a drafted block."""
        import torch

        if self.features == "DD-DT":
            x = torch.cat([draft_hidden, target_hidden.to(draft_hidden.device)], dim=-1)
        elif self.features == "DT":
            x = target_hidden
        elif self.features == "DD":
            x = draft_hidden
        else:
            raise ValueError(f"a head on {self.features!r} features cannot be applied to hidden states")
        if x.shape[-1] != self.n_features:
            raise ValueError(f"head {self.name!r} expects {self.n_features} features, got {x.shape[-1]}")
        if not hasattr(self, "_torch") or self._torch[0].device != x.device:
            as_t = lambda a: torch.as_tensor(np.asarray(a, dtype=np.float64), device=x.device)  # noqa: E731
            self._torch = (as_t(self.mean), as_t(self.scale), as_t(self.coef))
        mean, scale, coef = self._torch
        z = ((x.double() - mean) / scale) @ coef + self.intercept
        return torch.sigmoid(z).float()

    def threshold(self, key: str) -> float:
        if key not in self.thresholds:
            raise KeyError(f"head {self.name!r} has no threshold {key!r}; available: {sorted(self.thresholds)}")
        return float(self.thresholds[key])

    def save(self, path: Path | str) -> None:
        import json

        atomic_save_npz(
            path,
            mean=np.asarray(self.mean, dtype=np.float64),
            scale=np.asarray(self.scale, dtype=np.float64),
            coef=np.asarray(self.coef, dtype=np.float64),
            intercept=np.asarray(self.intercept, dtype=np.float64),
            info=np.asarray(
                json.dumps({"name": self.name, "features": self.features, "thresholds": self.thresholds, "meta": self.meta})
            ),
        )

    @staticmethod
    def load(path: Path | str) -> "LinearHead":
        import json

        with np.load(path, allow_pickle=False) as data:
            info = json.loads(str(data["info"]))
            return LinearHead(
                name=info["name"],
                features=info["features"],
                mean=data["mean"],
                scale=data["scale"],
                coef=data["coef"],
                intercept=float(data["intercept"]),
                thresholds=info.get("thresholds", {}),
                meta=info.get("meta", {}),
            )


# --------------------------------------------------------------------------------------
# Training
# --------------------------------------------------------------------------------------


def _fit(X: np.ndarray, y: np.ndarray, C: float, max_iter: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler().fit(X)
    model = LogisticRegression(C=C, max_iter=max_iter).fit(scaler.transform(X), y)
    return scaler.mean_.astype(np.float64), scaler.scale_.astype(np.float64), model.coef_[0].astype(np.float64), float(model.intercept_[0])


def _auroc(y: np.ndarray, s: np.ndarray) -> float:
    from .ranking import auroc

    return auroc(y, s)


def group_split(groups: np.ndarray, val_fraction: float, seed: int) -> Tuple[np.ndarray, np.ndarray]:
    """Boolean masks (train, validation) that keep every problem on one side."""
    unique = np.unique(groups)
    rng = np.random.default_rng(seed)
    rng.shuffle(unique)
    n_val = max(1, int(round(len(unique) * val_fraction)))
    val = np.isin(groups, unique[:n_val])
    return ~val, val


def recall_thresholds(y: np.ndarray, proba: np.ndarray, targets: Sequence[float] = RECALL_TARGETS) -> Dict[str, float]:
    """Thresholds t such that rejecting when P >= t catches at least a share ``target`` of the
    important mismatches (measured on the scores given)."""
    out: Dict[str, float] = {}
    important = np.sort(proba[y == 1])
    if len(important) == 0:
        return out
    for target in targets:
        # the largest t with mean(important >= t) >= target
        k = int(np.floor((1.0 - target) * len(important)))
        out[f"recall_{target:g}"] = float(important[min(k, len(important) - 1)])
    return out


def train_head(
    X: np.ndarray,
    y: np.ndarray,
    groups: np.ndarray,
    features: str,
    name: str = "autojudge",
    c_grid: Optional[Sequence[float]] = None,
    val_fraction: float = 0.1,
    seed: int = 52,
    max_iter: int = 100,
    refit_on_all: bool = True,
) -> Tuple[LinearHead, Dict[str, Any]]:
    """Grid-search ``C`` on a validation split by problem, then (by default) refit on all rows."""
    c_grid = list(c_grid) if c_grid is not None else C_GRID
    train, val = group_split(groups, val_fraction, seed)
    if len(np.unique(y[train])) < 2 or len(np.unique(y[val])) < 2:
        raise ValueError("both classes must be present in the training and validation parts")
    report: Dict[str, Any] = {"grid": [], "n_train": int(train.sum()), "n_val": int(val.sum()), "share_important": float(y.mean())}
    best: Optional[Tuple[float, float, Tuple]] = None
    for C in c_grid:
        mean, scale, coef, intercept = _fit(X[train], y[train], C, max_iter)
        head = LinearHead(name, features, mean, scale, coef, intercept)
        auc_train, auc_val = _auroc(y[train], head.proba(X[train])), _auroc(y[val], head.proba(X[val]))
        report["grid"].append({"C": C, "auroc_train": auc_train, "auroc_val": auc_val})
        logger.info("C=%.3g  AUROC train %.4f  val %.4f", C, auc_train, auc_val)
        if best is None or auc_val > best[0]:
            best = (auc_val, C, (mean, scale, coef, intercept))
    assert best is not None
    auc_val, best_c, params = best
    head = LinearHead(name, features, *params)
    thresholds = recall_thresholds(y[val], head.proba(X[val]))
    report.update({"best_C": best_c, "auroc_val": auc_val, "thresholds_from": "validation split"})
    if refit_on_all:
        head = LinearHead(name, features, *_fit(X, y, best_c, max_iter))
    head.thresholds = thresholds
    head.meta = {"C": best_c, "auroc_val": auc_val, "n_rows": int(len(y)), "seed": seed, "refit_on_all": refit_on_all}
    return head, report


def out_of_fold_scores(
    X: np.ndarray, y: np.ndarray, groups: np.ndarray, C: float, n_splits: int = 5, seed: int = 0, max_iter: int = 100
) -> np.ndarray:
    """P(important) for every row, each from a judge trained on the other folds (folds by problem)."""
    unique = np.unique(groups)
    rng = np.random.default_rng(seed)
    rng.shuffle(unique)
    fold_of = {g: i % n_splits for i, g in enumerate(unique)}
    folds = np.array([fold_of[g] for g in groups])
    scores = np.full(len(y), np.nan, dtype=np.float64)
    for f in range(n_splits):
        test = folds == f
        if not test.any():
            continue
        if len(np.unique(y[~test])) < 2:
            raise ValueError("a training fold has a single class; use fewer folds or more data")
        mean, scale, coef, intercept = _fit(X[~test], y[~test], C, max_iter)
        scores[test] = LinearHead("fold", "", mean, scale, coef, intercept).proba(X[test])
    return scores


# --------------------------------------------------------------------------------------
# Third-party judges
# --------------------------------------------------------------------------------------

_ALLOWED_GLOBALS = {
    ("numpy.core.multiarray", "_reconstruct"),
    ("numpy._core.multiarray", "_reconstruct"),
    ("numpy.core.multiarray", "scalar"),
    ("numpy._core.multiarray", "scalar"),
    ("numpy.core.numeric", "_frombuffer"),
    ("numpy._core.numeric", "_frombuffer"),
    ("numpy", "ndarray"),
    ("numpy", "dtype"),
    ("sklearn.linear_model._logistic", "LogisticRegression"),
    ("sklearn.preprocessing._data", "StandardScaler"),
}


class _RestrictedUnpickler(pickle.Unpickler):
    def find_class(self, module: str, name: str) -> Any:
        if (module, name) in _ALLOWED_GLOBALS:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(
            f"refusing to load {module}.{name}: not on the allow-list for classifier files. "
            "Inspect the file (python -m pickletools) before extending the list in classifier.py."
        )


def load_sklearn_head(path: Path | str, name: str, features: Optional[str] = None, dims: Optional[Tuple[int, int]] = None) -> LinearHead:
    """Read a third-party ``{'model': LogisticRegression, 'scaler': StandardScaler, ...}`` pickle.

    ``dims`` = (draft hidden size, target hidden size) lets the feature set be inferred from the
    number of features when ``features`` is not given."""
    import warnings

    with open(path, "rb") as f:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # sklearn version mismatch warnings
            obj = _RestrictedUnpickler(io.BytesIO(f.read())).load()
    if not isinstance(obj, dict) or "model" not in obj or "scaler" not in obj:
        raise ValueError(f"{path}: expected a dict with 'model' and 'scaler', got {type(obj).__name__}")
    model, scaler = obj["model"], obj["scaler"]
    coef = np.asarray(model.coef_, dtype=np.float64).reshape(-1)
    classes = [int(c) for c in np.asarray(model.classes_).tolist()]
    if classes != [0, 1]:
        raise ValueError(f"{path}: classes {classes}, expected [0, 1] with 1 = important")
    n = coef.shape[0]
    if features is None:
        if dims is None:
            raise ValueError("give `features` or `dims` to tell which hidden states the head reads")
        hd, ht = dims
        features = {hd + ht: "DD-DT", ht: "DT", hd: "DD"}.get(n)
        if features is None:
            raise ValueError(f"{path}: {n} features match neither {hd}+{ht}, {ht} nor {hd}")
    thresholds = {}
    for key in ("youden_threshold", "min_recall_threshold"):
        if key in obj and np.isscalar(obj[key]):
            thresholds[key] = float(obj[key])
    return LinearHead(
        name=name,
        features=features,
        mean=np.asarray(scaler.mean_, dtype=np.float64)[:n],
        scale=np.asarray(scaler.scale_, dtype=np.float64)[:n],
        coef=coef,
        intercept=float(np.asarray(model.intercept_).reshape(-1)[0]),
        thresholds=thresholds,
        meta={"source": str(path), "C": float(model.C)},
    )
