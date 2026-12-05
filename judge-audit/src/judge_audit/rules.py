"""Acceptance rules ("judges").

All rules share one template (slide "One template for all judges"):

    keep_i = c_i  OR  J_i

where ``c_i`` is the exact rule's verdict (the drafted token is the target's choice) and ``J_i``
the judge's verdict ("this mismatch is harmless"). A rule here only implements ``J``. The
decoding loop (``decoding.py``) applies the OR and keeps the block up to the first ``keep_i = 0``.

Each rule was written against the authors' released code, cited in its docstring. Where the code
and the paper disagree, the code is the default and the paper's variant is an option.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Mapping, Optional, Tuple

import torch

from .signals import compute_signals


@dataclass
class BlockContext:
    """What a judge can look at after one target pass over a drafted block of ``n`` tokens."""

    draft_tokens: torch.Tensor  # [n] proposed tokens
    target_choice: torch.Tensor  # [n] target's argmax at each drafted position
    exact: torch.Tensor  # [n] bool, draft_tokens == target_choice
    p_logits: torch.Tensor  # [n, V] target logits for each drafted position
    q_logits: torch.Tensor  # [n, V] draft logits for each drafted position
    start_rel: int  # index in the response of the first drafted position
    draft_hidden: Optional[torch.Tensor] = None  # [n, Hd] draft's last hidden state after READING each drafted token
    target_hidden: Optional[torch.Tensor] = None  # [n, Ht] same for the target
    problem_id: Any = None
    _signals: Optional[Dict[str, torch.Tensor]] = field(default=None, repr=False)

    @property
    def n(self) -> int:
        return int(self.draft_tokens.shape[0])

    def signals(self) -> Dict[str, torch.Tensor]:
        if self._signals is None:
            self._signals = compute_signals(self.p_logits, self.q_logits, self.draft_tokens, self.target_choice)
        return self._signals


class Rule:
    """Base class: the exact rule (the judge never rescues anything)."""

    kind = "exact"
    needs_hidden = False

    def __init__(self, **params: Any):
        self.params: Dict[str, Any] = dict(params)

    def start_problem(self, problem_id: Any) -> None:
        """Called once before each problem (used by rules that read per-problem labels)."""

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        return torch.zeros(ctx.n, dtype=torch.bool, device=ctx.exact.device)

    def risk(self, ctx: BlockContext) -> Optional[torch.Tensor]:
        """The number the rule thresholds, oriented so that larger means "reject". Logged for
        every relaxed or rejected mismatch; None when the rule has no such number."""
        return None

    @property
    def tag(self) -> str:
        """Short name used in file names and tables, e.g. ``judi_tau0.3``."""
        if not self.params:
            return self.kind
        shown = {k: v for k, v in self.params.items() if k not in ("head", "labels") and v is not None}
        parts = "_".join(f"{k}{v:g}" if isinstance(v, (int, float)) else f"{k}{v}" for k, v in sorted(shown.items()))
        return f"{self.kind}_{parts}" if parts else self.kind

    def describe(self) -> Dict[str, Any]:
        return {"kind": self.kind, **{k: v for k, v in self.params.items() if k not in ("head", "labels")}}


class ExactRule(Rule):
    kind = "exact"


class TopKRule(Rule):
    """Accept a drafted token that is among the target's ``k`` most likely tokens.

    AutoJudge's baseline (``run_spec_dec_top_k`` in eval/generation_utils.py)."""

    kind = "topk"

    def __init__(self, k: int = 2):
        super().__init__(k=int(k))

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        return ctx.signals()["rank_draft"] < self.params["k"]

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return ctx.signals()["rank_draft"]


def _entropy(ctx: BlockContext, kind: str) -> torch.Tensor:
    if kind == "top3":
        return ctx.signals()["ent_p_top3"]
    if kind == "norm":
        return ctx.signals()["ent_p_norm"]
    raise ValueError(f"entropy kind must be 'top3' or 'norm', got {kind!r}")


class EntropyGateRule(Rule):
    """Accept a mismatch when the target is uncertain: entropy >= ``theta``.

    This is FLy without its look-ahead window (``abla_no_window`` in fly/models/FLy.py).
    ``entropy='top3'`` is what the released code computes: minus the sum of p log p over the
    three most likely tokens, in nats, compared with 0.3. ``entropy='norm'`` is the paper's
    formula, H(p) / log|V|."""

    kind = "entropy"

    def __init__(self, theta: float = 0.3, entropy: str = "top3"):
        super().__init__(theta=float(theta), entropy=entropy)

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        return _entropy(ctx, self.params["entropy"]) >= self.params["theta"]

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return -_entropy(ctx, self.params["entropy"])


class FLyRule(Rule):
    """FLy (Li et al., ICLR 2026), acceptance test of fly/models/FLy.py.

    A mismatch at position ``w`` of the block is accepted when
      1. the next ``win_len - 1`` drafted tokens are exact matches (the target "re-aligns"),
      2. ``w`` is not among the last ``win_len`` positions of the block (no room to look ahead),
      3. the target's entropy at ``w`` is at least ``theta``.
    Blocks shorter than ``win_len`` accept nothing beyond exact matches.

    Note on ``win_len``: the code's window of 6 contains the mismatch itself, so it requires 5
    matching tokens after it; the paper's formula reads as 6. Default follows the code."""

    kind = "fly"

    def __init__(self, theta: float = 0.3, win_len: int = 6, entropy: str = "top3"):
        super().__init__(theta=float(theta), win_len=int(win_len), entropy=entropy)

    def window_ok(self, exact: torch.Tensor) -> torch.Tensor:
        n, w = int(exact.shape[0]), self.params["win_len"]
        ok = torch.zeros(n, dtype=torch.bool, device=exact.device)
        if n >= w:
            windows = exact.unfold(0, w, 1)  # [n - w + 1, w]
            pattern = torch.ones(w, dtype=torch.bool, device=exact.device)
            pattern[0] = False
            ok[: windows.shape[0]] = (windows == pattern).all(dim=-1)
            ok[n - w :] = False
        return ok

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        ok = self.window_ok(ctx.exact)
        if self.params["theta"] > 0:
            ok = ok & (_entropy(ctx, self.params["entropy"]) >= self.params["theta"])
        return ok

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return -_entropy(ctx, self.params["entropy"])


class JuDiRule(Rule):
    """JuDi (Sun et al., EMNLP 2026), code/src/code_judi/decoding/judi.py.

    Accept a mismatch when KL(p || q) < ``tau``, unless the target is confident
    (max p > ``conf``), in which case only exact matches pass."""

    kind = "judi"

    def __init__(self, tau: float = 0.3, conf: Optional[float] = 0.9):
        super().__init__(tau=float(tau), conf=conf)

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        s = ctx.signals()
        ok = s["kl_pq"] < self.params["tau"]
        if self.params["conf"] is not None:
            ok = ok & (s["p_max"] <= self.params["conf"])
        return ok

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return ctx.signals()["kl_pq"]


class MarginRule(Rule):
    """Accept a mismatch when the target barely prefers its own token:
    log p(target token) - log p(draft token) < ``delta``.

    Our own simple margin rule, kept as a reference point. It is NOT a reimplementation of MARS."""

    kind = "margin"

    def __init__(self, delta: float = 0.5):
        super().__init__(delta=float(delta))

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        return ctx.signals()["logp_margin"] < self.params["delta"]

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return ctx.signals()["logp_margin"]


class ClassifierRule(Rule):
    """A linear judge on hidden states: AutoJudge (Garipov et al., NeurIPS 2025) and SelfJudge.

    ``head`` is a :class:`judge_audit.classifier.LinearHead`. It outputs P(important); a mismatch
    is accepted when that probability is below ``threshold`` (``p_head < head_threshold`` in
    AutoJudge's eval/generation_utils.py). Features are the hidden states obtained after READING
    the drafted token: the draft model's ("DD"), the target's ("DT"), or both ("DD-DT").

    ``conf``: optional target-confidence gate, as in JuDi's port of AutoJudge (exact matching only
    when max p > conf). AutoJudge's own code has no gate, so the default is None."""

    kind = "classifier"
    needs_hidden = True

    def __init__(self, head: Any, threshold: float, conf: Optional[float] = None, name: Optional[str] = None):
        super().__init__(head=head, threshold=float(threshold), conf=conf)
        self.head = head
        self.kind = name or getattr(head, "name", None) or "classifier"

    def _proba(self, ctx: BlockContext) -> torch.Tensor:
        if ctx.draft_hidden is None or ctx.target_hidden is None:
            raise RuntimeError("the classifier rule needs hidden states; the loop must be run with them")
        return self.head.proba_torch(ctx.draft_hidden, ctx.target_hidden)

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        ok = self._proba(ctx) < self.params["threshold"]
        if self.params["conf"] is not None:
            ok = ok & (ctx.signals()["p_max"] <= self.params["conf"])
        return ok.to(ctx.exact.device)

    def risk(self, ctx: BlockContext) -> torch.Tensor:
        return self._proba(ctx).to(ctx.exact.device)


class OracleLabelRule(Rule):
    """Reads search labels instead of guessing them.

    ``labels[problem_id]`` maps ``(position in the response, drafted token)`` to True when that
    mismatch is important. A mismatch is accepted iff it is in the table and labelled harmless.
    A mismatch that is not in the table (the decoding left the search's path, e.g. through
    numerical noise) is rejected and counted in ``misses``.

    This only reproduces the search's path when the labels were mined with the same block size
    and bonus-token convention as the decoding run; ``search.label_search`` records both."""

    kind = "oracle"

    def __init__(self, labels: Mapping[Any, Mapping[Tuple[int, int], bool]]):
        super().__init__(labels=labels)
        self.labels = labels
        self.current: Mapping[Tuple[int, int], bool] = {}
        self.misses = 0
        self.hits = 0

    def start_problem(self, problem_id: Any) -> None:
        self.current = self.labels.get(problem_id, {})

    def judge(self, ctx: BlockContext) -> torch.Tensor:
        ok = torch.zeros(ctx.n, dtype=torch.bool, device=ctx.exact.device)
        for i in range(ctx.n):
            if bool(ctx.exact[i]):
                continue
            key = (ctx.start_rel + i, int(ctx.draft_tokens[i]))
            if key in self.current:
                self.hits += 1
                ok[i] = not self.current[key]
            else:
                self.misses += 1
            if not bool(ok[i]):
                break  # the block ends at the first rejected mismatch: later positions are never decided
        return ok


RULES = {
    "exact": ExactRule,
    "topk": TopKRule,
    "entropy": EntropyGateRule,
    "fly": FLyRule,
    "judi": JuDiRule,
    "margin": MarginRule,
}


def make_rule(spec: Mapping[str, Any] | str) -> Rule:
    """Build a rule from ``{"kind": "judi", "tau": 0.3}`` or from the string ``"judi:tau=0.3"``.

    Classifier and oracle rules need objects (a head, a label table) and are built by the caller."""
    if isinstance(spec, str):
        kind, _, rest = spec.partition(":")
        params: Dict[str, Any] = {}
        for item in filter(None, rest.split(",")):
            key, _, value = item.partition("=")
            params[key.strip()] = _parse_value(value.strip())
        spec = {"kind": kind.strip(), **params}
    spec = dict(spec)
    kind = spec.pop("kind")
    if kind not in RULES:
        raise ValueError(f"unknown rule {kind!r}; known: {sorted(RULES)} (classifier and oracle are built in code)")
    return RULES[kind](**spec)


def _parse_value(text: str) -> Any:
    if text.lower() in ("none", "null"):
        return None
    for cast in (int, float):
        try:
            return cast(text)
        except ValueError:
            continue
    return text
