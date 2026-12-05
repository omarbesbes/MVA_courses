"""Signals computed at a drafted position from the two next-token distributions.

``p`` is the target's distribution and ``q`` the draft's, both for the SAME position and the same
prefix. ``draft_tok`` is the token the draft proposes there, ``target_tok`` the target's choice
(``argmax p``). Every signal is a number per position; the table below says which method reads it.

==================  =====================================================  ==================
name                definition                                             used by
==================  =====================================================  ==================
kl_pq               KL(p || q) = sum p (log p - log q)                     JuDi
kl_qp               KL(q || p)
js                  Jensen-Shannon divergence                              Fuzzy SD
tv                  total variation distance, 0.5 sum |p - q|              exact sampling rule
ent_p               entropy of p (nats)
ent_p_norm          ent_p / log |V|                                        FLy (paper formula)
ent_p_top3          - sum over the 3 largest p of p log p                  FLy (released code)
ent_q               entropy of q (nats)
p_max               max p (target confidence)                              JuDi's 0.9 gate
p_draft_tok         p(draft_tok)                                           top-k, margin rules
q_draft_tok         q(draft_tok) = max q
q_target_tok        q(target_tok)
rank_draft          number of tokens with p larger than p(draft_tok)       top-k (rank < k)
logp_margin         log p(target_tok) - log p(draft_tok)  (>= 0)           margin rules
logit_margin        target logit of target_tok minus that of draft_tok
==================  =====================================================  ==================

"Risk" orientation: :data:`RISK_SIGN` gives, for each signal, +1 if a larger value should mean
"more likely harmful" according to the method that uses it, -1 otherwise. The ranking code uses
it only to report AUROC on a common scale; it also reports the better of the two orientations.
"""

from __future__ import annotations

import math
from typing import Dict

import torch

SIGNAL_NAMES = [
    "kl_pq",
    "kl_qp",
    "js",
    "tv",
    "ent_p",
    "ent_p_norm",
    "ent_p_top3",
    "ent_q",
    "p_max",
    "p_draft_tok",
    "q_draft_tok",
    "q_target_tok",
    "rank_draft",
    "logp_margin",
    "logit_margin",
]

# +1: larger value = more likely harmful (reject); -1: larger value = more likely harmless (accept)
RISK_SIGN: Dict[str, int] = {
    "kl_pq": +1,  # JuDi accepts when the KL is small
    "kl_qp": +1,
    "js": +1,
    "tv": +1,
    "ent_p": -1,  # FLy rejects when the target is confident (low entropy)
    "ent_p_norm": -1,
    "ent_p_top3": -1,
    "ent_q": -1,
    "p_max": +1,  # JuDi falls back to exact matching when the target is confident
    "p_draft_tok": -1,  # a draft token the target also finds likely is safer
    "q_draft_tok": +1,
    "q_target_tok": -1,
    "rank_draft": +1,  # top-k accepts small ranks
    "logp_margin": +1,
    "logit_margin": +1,
}


@torch.inference_mode()
def compute_signals(
    p_logits: torch.Tensor,
    q_logits: torch.Tensor,
    draft_tok: torch.Tensor,
    target_tok: torch.Tensor,
) -> Dict[str, torch.Tensor]:
    """All signals for ``n`` positions. ``p_logits`` and ``q_logits`` are ``[n, V]``; the token
    tensors are ``[n]``. Computation is done in float64 on the logits' device."""
    p_logits = p_logits.double()
    q_logits = q_logits.double()
    draft_tok = draft_tok.to(p_logits.device).long().view(-1, 1)
    target_tok = target_tok.to(p_logits.device).long().view(-1, 1)
    vocab = p_logits.shape[-1]

    logp = torch.log_softmax(p_logits, dim=-1)
    logq = torch.log_softmax(q_logits, dim=-1)
    p, q = logp.exp(), logq.exp()

    kl_pq = (p * (logp - logq)).sum(-1)
    kl_qp = (q * (logq - logp)).sum(-1)
    m = 0.5 * (p + q)
    logm = torch.log(m.clamp_min(1e-300))
    js = 0.5 * (p * (logp - logm)).sum(-1) + 0.5 * (q * (logq - logm)).sum(-1)
    tv = 0.5 * (p - q).abs().sum(-1)

    ent_p = -(p * logp).sum(-1)
    ent_q = -(q * logq).sum(-1)
    top3 = torch.topk(logp, k=min(3, vocab), dim=-1).values
    ent_p_top3 = -(top3.exp() * top3).sum(-1)

    logp_draft = logp.gather(-1, draft_tok).squeeze(-1)
    logp_target = logp.gather(-1, target_tok).squeeze(-1)
    rank_draft = (logp > logp_draft.unsqueeze(-1)).sum(-1).double()

    out = {
        "kl_pq": kl_pq.clamp_min(0.0),
        "kl_qp": kl_qp.clamp_min(0.0),
        "js": js.clamp_min(0.0),
        "tv": tv,
        "ent_p": ent_p,
        "ent_p_norm": ent_p / math.log(vocab),
        "ent_p_top3": ent_p_top3,
        "ent_q": ent_q,
        "p_max": logp.max(-1).values.exp(),
        "p_draft_tok": logp_draft.exp(),
        "q_draft_tok": logq.gather(-1, draft_tok).squeeze(-1).exp(),
        "q_target_tok": logq.gather(-1, target_tok).squeeze(-1).exp(),
        "rank_draft": rank_draft,
        "logp_margin": logp_target - logp_draft,
        "logit_margin": p_logits.gather(-1, target_tok).squeeze(-1) - p_logits.gather(-1, draft_tok).squeeze(-1),
    }
    return {k: v.float() for k, v in out.items()}


@torch.inference_mode()
def top_tokens(logits: torch.Tensor, k: int = 10) -> Dict[str, torch.Tensor]:
    """The ``k`` most likely tokens and their log-probabilities, for logging."""
    logp = torch.log_softmax(logits.double(), dim=-1)
    values, indices = torch.topk(logp, k=min(k, logits.shape[-1]), dim=-1)
    return {"ids": indices, "logp": values.float()}
