"""AutoJudge's label search, written on top of the cached model interface.

For one problem (Algorithm 1 of Garipov et al., ``src/find_important_tokens.py`` in their code):

1. the target writes its own answer ``y``;
2. scan left to right for the first position where the draft's choice differs from the current
   sequence (a mismatch);
3. put the draft's token there, let the target finish, and compare the final answer with the
   target's own: same answer -> the mismatch is HARMLESS and the new sequence replaces the
   current one; different answer -> the mismatch is IMPORTANT and the sequence is kept;
4. continue after that position until the end.

The final sequence is the text a perfect judge would have let through: every harmless mismatch
accepted, no important one. So the same run gives three things:

* labels for the tested mismatches (the reference for "which signal knows", Q4),
* features at each tested mismatch (signals, hidden states) for training and ranking judges,
* the oracle's cost (Q5): its number of rounds under the decoding loop's conventions, and the
  exact rule's number of rounds on the target's own answer, both obtained by bookkeeping.

Block conventions
-----------------
With ``bonus=True`` the scan follows the decoding loop of ``decoding.py``: after ``gamma`` kept
tokens the next position is the target's bonus token, so it is never a mismatch and is not
tested. Labels mined this way are the ones :class:`rules.OracleLabelRule` needs to replay the
oracle in the loop with the same ``gamma``.

With ``bonus=False`` every mismatch is tested, whatever ``gamma``: this is AutoJudge's original
search and the setting to use when comparing labels with their published ones.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import torch

from .answers import AnswerSpec
from .decoding import count_rounds, greedy_generate
from .lm import CachedLM
from .signals import compute_signals

HIDDEN_KEYS = ("dd", "dt", "prev_d", "prev_t")


@dataclass
class SearchConfig:
    gamma: int = 16
    bonus: bool = True
    max_new_tokens: int = 2048
    # AutoJudge's script ends the whole search as soon as the draft proposes an end-of-sequence
    # token, even when that proposal is rejected. Off by default (later mismatches are still tested).
    stop_after_eos_proposal: bool = False
    keep_hidden: bool = True

    @staticmethod
    def autojudge_compatible(max_new_tokens: int = 2048) -> "SearchConfig":
        return SearchConfig(gamma=16, bonus=False, max_new_tokens=max_new_tokens, stop_after_eos_proposal=True)


def _decode(tokenizer: Any, ids: Sequence[int]) -> str:
    return tokenizer.decode(list(ids), skip_special_tokens=True)


class _DraftView:
    """The draft's choices along the current sequence, from position ``base`` on.

    Row ``k - base`` of ``logits`` is the draft's distribution for position ``k``; the same row
    of ``hidden`` is the draft's hidden state after reading the token at position ``k - 1``."""

    def __init__(self, draft: CachedLM):
        self.draft = draft
        self.base = 0
        self.logits: Optional[torch.Tensor] = None
        self.hidden: Optional[torch.Tensor] = None
        self.pred: List[int] = []

    def compute(self, seq: Sequence[int], base: int) -> None:
        """One parallel draft pass over ``seq[base - 1 : -1]``."""
        self.base = base
        if base >= len(seq):
            self.logits, self.hidden, self.pred = None, None, []
            return
        self.draft.sync(seq[: base - 1])
        out = self.draft.extend(seq[base - 1 : -1])
        self.logits, self.hidden = out.logits, out.hidden
        self.pred = [int(t) for t in out.logits.argmax(dim=-1).tolist()]

    def extend_after_swap(self, seq: Sequence[int], k: int, first: Any) -> None:
        """After a swap accepted at ``k``: ``first`` is the draft's output after reading the
        swapped token (already in the draft's cache); compute the rest of the new sequence."""
        self.base = k + 1
        logits, hidden = [first.logits], [first.hidden]
        if len(seq) > k + 2:
            out = self.draft.extend(seq[k + 1 : -1])
            logits.append(out.logits)
            hidden.append(out.hidden)
        self.logits = torch.cat(logits, dim=0)
        self.hidden = torch.cat(hidden, dim=0)
        self.pred = [int(t) for t in self.logits.argmax(dim=-1).tolist()]
        if self.base >= len(seq):
            self.logits, self.hidden, self.pred = None, None, []

    def at(self, k: int) -> int:
        return self.pred[k - self.base]


@torch.inference_mode()
def label_search(
    draft: CachedLM,
    target: CachedLM,
    tokenizer: Any,
    prompt: Sequence[int],
    spec: AnswerSpec,
    cfg: Optional[SearchConfig] = None,
    problem_id: Any = None,
) -> Dict[str, Any]:
    """Run the search on one prompt. Returns a JSON-friendly dict plus, under ``"hidden"``,
    float32 arrays with one row per tested mismatch (keys in :data:`HIDDEN_KEYS`)."""
    cfg = cfg or SearchConfig()
    t0 = time.time()
    eos = set(target.eos_ids)
    prompt = [int(t) for t in prompt]
    n_prompt = len(prompt)
    calls0 = (target.n_forward_calls, target.n_forward_tokens)

    # 1. the target alone, and the draft alone for reference
    y = greedy_generate(target, prompt, cfg.max_new_tokens, eos)
    target_answer = spec.extract(_decode(tokenizer, y))
    y_draft = greedy_generate(draft, prompt, cfg.max_new_tokens, eos)
    draft_answer = spec.extract(_decode(tokenizer, y_draft))

    seq: List[int] = prompt + y
    view = _DraftView(draft)
    view.compute(seq, n_prompt)

    # exact rule on the target's own answer: pure bookkeeping
    exact_rejected = [view.at(n_prompt + r) != y[r] for r in range(len(y))]
    passes_exact = count_rounds(exact_rejected, cfg.gamma, cfg.bonus)

    records: List[Dict[str, Any]] = []
    hidden: Dict[str, List[np.ndarray]] = {key: [] for key in HIDDEN_KEYS}
    rounds = 0
    round_start = n_prompt
    k = n_prompt
    stopped_early = False

    while k < len(seq):
        if k - round_start == cfg.gamma:  # the block is full and fully kept
            rounds += 1
            if cfg.bonus:
                k += 1  # the target writes this position itself: never a mismatch
                round_start = k
                continue
            round_start = k

        d, t = view.at(k), seq[k]
        if d == t:
            k += 1
            if t in eos:  # the draft proposed the end and it was accepted
                rounds += 1
                round_start = k
            continue

        # ---- mismatch at k: swap test --------------------------------------------------
        t_test = time.time()
        row = k - view.base
        q_logits = view.logits[row]
        prev_d = view.hidden[row]

        target.sync(seq[: k - 1])
        o1 = target.extend([seq[k - 1]])  # target's distribution at k
        p_logits = o1.logits[0]
        o2 = target.extend([d])  # the target reads the draft's token
        budget = cfg.max_new_tokens - (k + 1 - n_prompt)
        continuation: List[int] = []
        if d not in eos and budget > 0:
            logits = o2.logits[0]
            while True:
                nxt = int(logits.argmax())
                continuation.append(nxt)
                if nxt in eos or len(continuation) >= budget:
                    break
                logits = target.extend([nxt]).logits[0]
        alt = seq[:k] + [d] + continuation
        alt_answer = spec.extract(_decode(tokenizer, alt[n_prompt:]))
        important = not spec.equiv(alt_answer, target_answer)

        draft.sync(seq[:k])
        od = draft.extend([d])  # the draft reads its own token

        signals = compute_signals(
            p_logits.unsqueeze(0),
            q_logits.unsqueeze(0).to(p_logits.device),
            torch.tensor([d]),
            torch.tensor([t]),
        )
        record: Dict[str, Any] = {
            "pos": k - n_prompt,
            "block_pos": k - round_start,
            "round": rounds,
            "important": bool(important),
            "target_tok": int(t),
            "draft_tok": int(d),
            "alt_answer": alt_answer,
            "alt_len": len(alt) - n_prompt,
            # the target's choice at k should be the token of the sequence; a False here is
            # numerical noise between the generation pass and this one
            "target_argmax_ok": int(p_logits.argmax()) == int(t),
            "seconds": 0.0,
        }
        for name, values in signals.items():
            record[name] = float(values[0])
        if cfg.keep_hidden:
            hidden["dd"].append(od.hidden[0].float().cpu().numpy())
            hidden["dt"].append(o2.hidden[0].float().cpu().numpy())
            hidden["prev_d"].append(prev_d.float().cpu().numpy())
            hidden["prev_t"].append(o1.hidden[0].float().cpu().numpy())

        if not important:
            seq = alt
            view.extend_after_swap(seq, k, od)
            k += 1
            if d in eos:
                rounds += 1
                round_start = k
        else:
            rounds += 1  # rejection: the target's token (already in seq) is the correction
            k += 1
            round_start = k
            if cfg.stop_after_eos_proposal and d in eos:
                stopped_early = True
                record["seconds"] = time.time() - t_test
                records.append(record)
                break
        record["seconds"] = time.time() - t_test
        records.append(record)

    if k > round_start and not stopped_early:  # a last, unfinished block (token budget reached)
        rounds += 1

    final = seq[n_prompt:]
    final_answer = spec.extract(_decode(tokenizer, final))
    out: Dict[str, Any] = {
        "id": problem_id,
        "n_prompt": n_prompt,
        "target_tokens": y,
        "final_tokens": final,
        "draft_tokens": y_draft,
        "target_answer": target_answer,
        "final_answer": final_answer,
        "draft_answer": draft_answer,
        "final_equiv": bool(spec.equiv(final_answer, target_answer)),
        "draft_equiv": bool(spec.equiv(draft_answer, target_answer)),
        "passes_target": len(y),
        "passes_exact": passes_exact,
        "passes_oracle": None if stopped_early else rounds,
        "n_exact_mismatch": int(sum(exact_rejected)),
        "n_tested": len(records),
        "n_important": int(sum(r["important"] for r in records)),
        "stopped_early": stopped_early,
        "answer_spec": spec.name,
        "search": asdict(cfg),
        "target_forward_calls": target.n_forward_calls - calls0[0],
        "target_forward_tokens": target.n_forward_tokens - calls0[1],
        "seconds": time.time() - t0,
        "records": records,
    }
    if cfg.keep_hidden:
        out["hidden"] = {
            key: (np.stack(rows).astype(np.float32) if rows else np.zeros((0, 0), dtype=np.float32))
            for key, rows in hidden.items()
        }
    return out


def label_table(problem: Dict[str, Any]) -> Dict[Tuple[int, int], bool]:
    """``{(position in the response, drafted token): important}`` for one searched problem."""
    return {(int(r["pos"]), int(r["draft_tok"])): bool(r["important"]) for r in problem["records"]}


def naive_label_search(
    draft_next,
    target_next,
    decode,
    prompt: Sequence[int],
    spec: AnswerSpec,
    eos: set,
    cfg: Optional[SearchConfig] = None,
) -> Dict[str, Any]:
    """Reference implementation without caches or shortcuts, for tests.

    ``draft_next(seq)`` and ``target_next(seq)`` return the greedy next token after ``seq``.
    Follows the definition literally and is quadratic in the answer length."""
    cfg = cfg or SearchConfig()
    prompt = list(prompt)
    n_prompt = len(prompt)

    def complete(seq: List[int]) -> List[int]:
        seq = list(seq)
        while len(seq) - n_prompt < cfg.max_new_tokens and (len(seq) == n_prompt or seq[-1] not in eos):
            seq.append(target_next(seq))
        return seq

    seq = complete(prompt)
    y = seq[n_prompt:]
    target_answer = spec.extract(decode(y))
    labels: List[Tuple[int, int, bool]] = []
    rounds, round_start, k = 0, n_prompt, n_prompt
    while k < len(seq):
        if k - round_start == cfg.gamma:
            rounds += 1
            if cfg.bonus:
                k += 1
                round_start = k
                continue
            round_start = k
        d, t = draft_next(seq[:k]), seq[k]
        if d == t:
            k += 1
            if t in eos:
                rounds += 1
                round_start = k
            continue
        alt = complete(seq[:k] + [d]) if d not in eos else seq[:k] + [d]
        important = not spec.equiv(spec.extract(decode(alt[n_prompt:])), target_answer)
        labels.append((k - n_prompt, d, important))
        if not important:
            seq = alt
            k += 1
            if d in eos:
                rounds += 1
                round_start = k
        else:
            rounds += 1
            k += 1
            round_start = k
    if k > round_start:
        rounds += 1
    exact_rejected = [draft_next(prompt + y[:r]) != y[r] for r in range(len(y))]
    return {
        "target_tokens": y,
        "final_tokens": seq[n_prompt:],
        "labels": labels,
        "passes_oracle": rounds,
        "passes_exact": count_rounds(exact_rejected, cfg.gamma, cfg.bonus),
    }
