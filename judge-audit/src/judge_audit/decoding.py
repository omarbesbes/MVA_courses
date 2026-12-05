"""Greedy generation and the common speculative decoding loop.

One loop for every rule. A rule only supplies the judge ``J`` (see ``rules.py``); the loop does
the drafting, the single parallel target pass, the OR with the exact rule, and the logging.

Conventions (they define what "one target pass" means, so they are fixed here once)
----------------------------------------------------------------------------------
* Decoding is greedy (temperature 0).
* One ROUND = the draft proposes up to ``gamma`` tokens one after the other, then the target
  reads them all in ONE pass. The cost of an answer is its number of rounds (``target_passes``).
  The target alone needs one pass per token, so its cost is the length of its answer.
* The first response token is drafted like any other (the round starts right after the prompt).
* At the first position where ``keep`` is false, the target's own token is written and the rest
  of the block is dropped.
* ``bonus=True`` (default): when the whole block is kept, the target's pass also yields the token
  that follows the block, which is written for free. This is the usual convention (Leviathan et
  al.; JuDi's code). AutoJudge's evaluation script does not use the bonus token; set
  ``bonus=False`` to reproduce it.
* Drafting stops early when the draft proposes an end-of-sequence token.
* Generation stops at the first end-of-sequence token or after ``max_new_tokens`` tokens.

A drafted token kept only because of the judge (``c=0, J=1``) is a RELAXED token. Every relaxed
token and every rejected mismatch is logged with its signals; these are the "decided" mismatches.
Mismatches after the first rejection of a block are never decided, so they are not logged.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set

import torch

from .lm import CachedLM
from .rules import BlockContext, Rule


@torch.inference_mode()
def greedy_generate(lm: CachedLM, prompt: Sequence[int], max_new_tokens: int, eos_ids: Optional[Set[int]] = None) -> List[int]:
    """The model's own greedy continuation of ``prompt`` (EOS included when reached).

    Afterwards the model's cache holds the prompt and every generated token but the last."""
    eos = set(eos_ids) if eos_ids is not None else set(lm.eos_ids)
    out = lm.sync(list(prompt))
    if out is None:  # the cache already held exactly the prompt: recompute its last position
        lm.truncate(len(prompt) - 1)
        out = lm.extend([prompt[-1]])
    tokens: List[int] = []
    while len(tokens) < max_new_tokens:
        nxt = int(out.logits[-1].argmax())
        tokens.append(nxt)
        if nxt in eos or len(tokens) >= max_new_tokens:
            break
        out = lm.extend([nxt])
    return tokens


@dataclass
class DecodeResult:
    tokens: List[int]  # the response, without the prompt
    target_passes: int  # number of rounds
    draft_calls: int  # number of draft forward calls
    proposed: int  # number of drafted tokens
    rounds: List[Dict[str, Any]] = field(default_factory=list)
    mismatches: List[Dict[str, Any]] = field(default_factory=list)
    stop: str = ""
    seconds: float = 0.0

    @property
    def n_relaxed(self) -> int:
        return sum(1 for m in self.mismatches if m["accepted"])

    @property
    def n_rejected(self) -> int:
        return sum(1 for m in self.mismatches if not m["accepted"])


@torch.inference_mode()
def speculative_decode(
    draft: CachedLM,
    target: CachedLM,
    prompt: Sequence[int],
    rule: Rule,
    gamma: int = 16,
    max_new_tokens: int = 2048,
    bonus: bool = True,
    eos_ids: Optional[Set[int]] = None,
    problem_id: Any = None,
    record_signals: bool = True,
) -> DecodeResult:
    """Greedy speculative decoding of one prompt with acceptance rule ``rule``."""
    if len(prompt) < 2:
        raise ValueError("the prompt must have at least two tokens")
    if gamma < 1:
        raise ValueError("gamma must be at least 1")
    t0 = time.time()
    eos = set(eos_ids) if eos_ids is not None else set(target.eos_ids)
    seq: List[int] = [int(t) for t in prompt]
    n_prompt = len(seq)

    # prime both caches with everything but the last prompt token (not counted as a pass)
    target.sync(seq[:-1])
    draft.sync(seq[:-1])
    rule.start_problem(problem_id)

    result = DecodeResult(tokens=[], target_passes=0, draft_calls=0, proposed=0)
    while True:
        n_new = len(seq) - n_prompt
        remaining = max_new_tokens - n_new
        if remaining <= 0:
            result.stop = "max_new_tokens"
            break
        g = min(gamma, remaining)

        # ---- draft: up to g tokens, one after the other ----------------------------------
        out = draft.sync(seq)
        if out is None:  # cannot happen while the invariant holds; recompute defensively
            draft.truncate(len(seq) - 1)
            out = draft.extend([seq[-1]])
        result.draft_calls += 1
        logits = out.logits[-1]
        drafts: List[int] = []
        q_rows: List[torch.Tensor] = []
        d_hidden: List[torch.Tensor] = []  # draft hidden state after reading drafts[i]
        for i in range(g):
            nxt = int(logits.argmax())
            q_rows.append(logits)
            drafts.append(nxt)
            if nxt in eos or i == g - 1:
                break
            step = draft.extend([nxt])
            result.draft_calls += 1
            d_hidden.append(step.hidden[0])
            logits = step.logits[0]
        n = len(drafts)
        if rule.needs_hidden:  # one more draft step, only to read the last drafted token
            step = draft.extend([drafts[-1]])
            result.draft_calls += 1
            d_hidden.append(step.hidden[0])

        # ---- verify: one target pass over the pending token and the block ----------------
        if target.length != len(seq) - 1:
            target.sync(seq[:-1])
        out_t = target.extend([seq[-1]] + drafts)
        result.target_passes += 1
        p_logits = out_t.logits[:n]
        bonus_logits = out_t.logits[n]
        device = p_logits.device
        d_tok = torch.tensor(drafts, dtype=torch.long, device=device)
        choice = p_logits.argmax(dim=-1)
        exact = choice == d_tok
        ctx = BlockContext(
            draft_tokens=d_tok,
            target_choice=choice,
            exact=exact,
            p_logits=p_logits,
            q_logits=torch.stack(q_rows).to(device),
            start_rel=n_new,
            draft_hidden=torch.stack(d_hidden).to(device) if rule.needs_hidden else None,
            target_hidden=out_t.hidden[1 : n + 1] if rule.needs_hidden else None,
            problem_id=problem_id,
        )
        exact_list = [bool(x) for x in exact.tolist()]
        if all(exact_list):
            judged_list = [False] * n
        else:
            judged_list = [bool(x) for x in rule.judge(ctx).tolist()]
        keep = [e or j for e, j in zip(exact_list, judged_list)]
        n_acc = next((i for i, k in enumerate(keep) if not k), n)

        if n_acc < n:
            new = drafts[:n_acc] + [int(choice[n_acc])]
            end = "reject"
        elif drafts[-1] in eos:
            new = list(drafts)
            end = "eos"
        elif bonus and remaining > n:
            new = drafts + [int(bonus_logits.argmax())]
            end = "bonus"
        else:
            new = list(drafts)
            end = "full"

        # ---- log the decided mismatches of this round ------------------------------------
        decided = [i for i in range(min(n_acc + 1, n)) if not exact_list[i]]
        if decided:
            signals = ctx.signals() if record_signals else {}
            risk = rule.risk(ctx)
            for i in decided:
                record: Dict[str, Any] = {
                    "pos": n_new + i,
                    "block_pos": i,
                    "round": len(result.rounds),
                    "draft_tok": drafts[i],
                    "target_tok": int(choice[i]),
                    "accepted": i < n_acc,
                    # tokens of this block kept after this one (g_i in the slides' appendix)
                    "unlocked": (n_acc - i - 1) if i < n_acc else 0,
                    "risk": float(risk[i]) if risk is not None else None,
                }
                for name, values in signals.items():
                    record[name] = float(values[i])
                result.mismatches.append(record)

        result.rounds.append({"start": n_new, "n": n, "n_acc": n_acc, "end": end})
        result.proposed += n
        seq.extend(new)

        # both caches must hold a prefix of the new sequence that excludes its last token
        target.truncate(min(target.length, len(seq) - 1))
        draft.truncate(min(draft.length, len(seq) - 1))

        if seq[-1] in eos:
            result.stop = "eos"
            break

    result.tokens = seq[n_prompt:]
    result.seconds = time.time() - t0
    return result


def count_rounds(rejected: Sequence[bool], gamma: int, bonus: bool = True) -> int:
    """Number of rounds needed to write a response, given, for each of its positions, whether
    the draft's proposal there is rejected.

    Pure bookkeeping, with the loop's conventions: a block is ``gamma`` positions; a rejection
    ends the round after the target's correction; a fully kept block is followed by a bonus
    position written by the target (whatever the draft would have proposed there)."""
    total = len(rejected)
    r = 0
    rounds = 0
    while r < total:
        rounds += 1
        end = min(r + gamma, total)
        j = next((i for i in range(r, end) if rejected[i]), None)
        if j is not None:
            r = j + 1
        elif end == total:
            r = total
        else:
            r = end + 1 if bonus else end
    return rounds
