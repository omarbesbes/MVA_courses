"""Deterministic toy models, for tests that run in seconds without any download.

A :class:`ToyLM` is an order-``k`` Markov "language model": the logits of the next token are a
fixed pseudo-random function of the last ``k`` tokens, plus a push towards EOS that grows with
the length of the sequence so that every generation ends. Being a pure function of the sequence,
it gives the same numbers whether tokens are fed one by one or in a block, which makes it a
reference for the cache logic of the real wrapper.

A draft is the same function, except on a pseudo-random fraction of contexts where it prefers
another token: that creates mismatches at a controlled rate.

:class:`ToyTokenizer` maps token ids to words so that answers can be extracted with the GSM8K
regex: token ``ANSWER_TOKEN`` decodes to "The final answer is", and the following token decodes
to a number.
"""

from __future__ import annotations

import hashlib
from typing import List, Optional, Sequence

import numpy as np
import torch

from .lm import CachedLM, ModelPair, StepOut

EOS = 0
ANSWER_TOKEN = 1


def _seed(*parts: int) -> int:
    digest = hashlib.sha256(",".join(str(p) for p in parts).encode()).digest()
    return int.from_bytes(digest[:8], "little")


class ToyLM(CachedLM):
    def __init__(
        self,
        vocab_size: int = 24,
        hidden_size: int = 8,
        order: int = 1,
        seed: int = 0,
        disagree: float = 0.0,
        base: Optional["ToyLM"] = None,
        eos_ramp_start: int = 20,
        eos_ramp: float = 1.5,
        answer_at: int = 14,
        name: str = "toy",
    ):
        super().__init__()
        self.name = name
        self.vocab_size = vocab_size
        self.hidden_size = hidden_size
        self.order = order
        self.seed = seed
        self.disagree = disagree
        self.base = base
        self.eos_ramp_start = eos_ramp_start
        self.eos_ramp = eos_ramp
        self.answer_at = answer_at
        self.eos_ids = {EOS}
        self.prompt_len = 0  # set by the task so that the EOS ramp counts response tokens only

    # the model as a pure function of the sequence -------------------------------------
    def _context(self, seq: Sequence[int]) -> tuple:
        return tuple(seq[-self.order :])

    def _own_logits(self, seq: Sequence[int]) -> np.ndarray:
        rng = np.random.default_rng(_seed(self.seed, *self._context(seq)))
        logits = rng.normal(size=self.vocab_size) * 2.0
        n_response = len(seq) - self.prompt_len
        logits[EOS] = -6.0 + self.eos_ramp * max(0, n_response - self.eos_ramp_start)
        # "The final answer is" appears once, around a fixed position of the response
        logits[ANSWER_TOKEN] = 8.0 if (n_response == self.answer_at and ANSWER_TOKEN not in seq[self.prompt_len :]) else -8.0
        return logits

    def next_logits(self, seq: Sequence[int]) -> np.ndarray:
        """Logits of the token that follows ``seq`` (no cache: the reference implementation)."""
        if self.base is None:
            return self._own_logits(seq)
        logits = self.base.next_logits(seq).copy()
        rng = np.random.default_rng(_seed(self.seed, 7919, *self._context(seq)))
        if rng.random() < self.disagree:
            # prefer another ordinary token on this context
            other = int(rng.integers(2, self.vocab_size))
            logits[other] = logits.max() + 1.0
        return logits

    def hidden_of(self, seq: Sequence[int]) -> np.ndarray:
        rng = np.random.default_rng(_seed(self.seed, 104729, *self._context(seq)))
        return rng.normal(size=self.hidden_size)

    def greedy(self, prompt: Sequence[int], max_new_tokens: int) -> List[int]:
        """Reference greedy generation, without the cache interface."""
        seq = list(prompt)
        for _ in range(max_new_tokens):
            nxt = int(np.argmax(self.next_logits(seq)))
            seq.append(nxt)
            if nxt == EOS:
                break
        return seq[len(prompt) :]

    # cache interface ------------------------------------------------------------------
    def _extend(self, tokens: List[int]) -> StepOut:
        seq = list(self.tokens)
        logits, hidden = [], []
        for t in tokens:
            seq.append(t)
            logits.append(self.next_logits(seq))
            hidden.append(self.hidden_of(seq))
        return StepOut(
            logits=torch.tensor(np.stack(logits), dtype=torch.float32),
            hidden=torch.tensor(np.stack(hidden), dtype=torch.float32),
        )

    def _truncate(self, length: int) -> None:
        return None


class ToyTokenizer:
    """Token ids <-> text, enough for answer extraction."""

    eos_token_id = EOS

    def __init__(self, vocab_size: int = 24):
        self.vocab_size = vocab_size

    def decode(self, ids: Sequence[int], skip_special_tokens: bool = True) -> str:
        words = []
        for t in ids:
            t = int(t)
            if t == EOS:
                if not skip_special_tokens:
                    words.append("<eos>")
            elif t == ANSWER_TOKEN:
                words.append("The final answer is")
            else:
                words.append(str(t))
        return " ".join(words)

    def convert_ids_to_tokens(self, ids: Sequence[int]) -> List[str]:
        return [self.decode([i], skip_special_tokens=False) for i in ids]


def toy_pair(
    seed: int = 0,
    disagree: float = 0.25,
    vocab_size: int = 24,
    order: int = 1,
    hidden_size: int = 8,
) -> ModelPair:
    target = ToyLM(vocab_size=vocab_size, hidden_size=hidden_size, order=order, seed=seed, name="toy-target")
    draft = ToyLM(
        vocab_size=vocab_size,
        hidden_size=max(2, hidden_size // 2),
        order=order,
        seed=seed + 1,
        disagree=disagree,
        base=target,
        name="toy-draft",
    )
    return ModelPair(name="toy", tokenizer=ToyTokenizer(vocab_size), draft=draft, target=target, family="toy")


def toy_prompt(problem_id: int, length: int = 3, vocab_size: int = 24) -> List[int]:
    rng = np.random.default_rng(_seed(4242, problem_id))
    return [int(t) for t in rng.integers(2, vocab_size, size=length)]


class ToyTask:
    """A task with the interface of :class:`tasks.Task`, on toy models (answers in GSM8K format)."""

    name = "toy"
    kind = "gsm8k"
    shots = 0
    max_new_tokens = 40
    answer_mode = "lm_eval"

    def spec(self, mode: Optional[str] = None):
        from .answers import answer_spec

        return answer_spec("gsm8k", mode or self.answer_mode)

    def prompt_ids(self, pair: ModelPair, problem) -> List[int]:
        return toy_prompt(problem.id)

    def correct(self, extracted: str, problem) -> bool:
        return self.spec().equiv(extracted, problem.gold)


def toy_problems(pair: ModelPair, n: int = 60) -> list:
    """Toy problems whose reference answer is the target's own answer about 70% of the time,
    so that both right and wrong target answers exist."""
    from .answers import extract_gsm8k
    from .tasks import Problem

    problems = []
    for pid in range(n):
        prompt = toy_prompt(pid)
        pair.target.prompt_len = len(prompt)
        own = extract_gsm8k(pair.tokenizer.decode(pair.target.greedy(prompt, ToyTask.max_new_tokens)))
        gold = own if _seed(99, pid) % 10 < 7 else "0"
        problems.append(Problem(id=pid, question=f"toy problem {pid}", gold=gold))
    return problems
