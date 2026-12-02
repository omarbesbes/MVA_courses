"""Cached language-model wrapper.

Every algorithm in this package (greedy generation, speculative decoding, the label search)
talks to a model through three operations on ONE sequence:

``extend(tokens)``   feed tokens after what the model has already read; returns, for each fed
                     token, the next-token logits and the last hidden state at that position
``truncate(n)``      forget everything after the first ``n`` tokens
``sync(tokens)``     make the model's memory equal to ``tokens``, reusing the common prefix

The wrapper remembers which tokens it has read (``.tokens``), so the key/value cache can never
silently disagree with the sequence the algorithm believes it is working on.

Conventions
-----------
* Position ``i`` of ``StepOut.logits`` is the distribution of the token that FOLLOWS the i-th
  fed token.
* ``StepOut.hidden`` is the last-layer hidden state AFTER the final normalisation, i.e. what the
  output head is applied to (``base_model(...).last_hidden_state`` in transformers). This is the
  vector AutoJudge's classifier reads (``calc_hiddens.py`` in garipovroma/autojudge).
* Logits and hidden states are returned in float32 whatever the model's precision.
* A model can carry a repetition penalty (``HFLM.repetition_penalty``). The logits it returns
  are then the penalised ones, exactly as ``transformers``' ``generate`` would compute them, so
  "the target's choice" and "the target's distribution" stay one consistent object everywhere.
  Why this exists: ``generate(do_sample=False)`` silently applies the penalty written in a
  model's ``generation_config.json`` (1.05 for Qwen2.5-7B-Instruct). AutoJudge's search calls
  ``generate`` for the target, so its Qwen labels describe that penalised target. The default
  here is 1.0 (plain argmax); see ``target_repetition_penalty`` in the configuration.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Set

import torch

logger = logging.getLogger("judge_audit")


@dataclass
class StepOut:
    logits: torch.Tensor  # [n, vocab], float32
    hidden: torch.Tensor  # [n, hidden], float32


class CachedLM:
    """Interface. See the module docstring."""

    name: str = "lm"
    vocab_size: int = 0
    hidden_size: int = 0
    eos_ids: Set[int] = set()

    def __init__(self) -> None:
        self.tokens: List[int] = []
        self.n_forward_calls = 0  # number of extend() calls, for cost accounting
        self.n_forward_tokens = 0

    # -- to implement ------------------------------------------------------------------
    def _extend(self, tokens: List[int]) -> StepOut:
        raise NotImplementedError

    def _truncate(self, length: int) -> None:
        raise NotImplementedError

    # -- public ------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return len(self.tokens)

    def reset(self) -> None:
        self._truncate(0)
        self.tokens = []

    def extend(self, tokens: Sequence[int]) -> StepOut:
        tokens = [int(t) for t in tokens]
        if not tokens:
            raise ValueError("extend() needs at least one token")
        out = self._extend(tokens)
        self.tokens.extend(tokens)
        self.n_forward_calls += 1
        self.n_forward_tokens += len(tokens)
        return out

    def truncate(self, length: int) -> None:
        if length < 0 or length > len(self.tokens):
            raise ValueError(f"cannot truncate a cache of {len(self.tokens)} tokens to {length}")
        if length == len(self.tokens):
            return
        self._truncate(length)
        self.tokens = self.tokens[:length]

    def sync(self, tokens: Sequence[int]) -> Optional[StepOut]:
        """Make the cache hold exactly ``tokens``. Returns the outputs of the newly fed part
        (None when nothing had to be fed)."""
        tokens = [int(t) for t in tokens]
        common = 0
        limit = min(len(tokens), len(self.tokens))
        while common < limit and tokens[common] == self.tokens[common]:
            common += 1
        self.truncate(common)
        if common == len(tokens):
            return None
        return self.extend(tokens[common:])


# --------------------------------------------------------------------------------------
# Hugging Face implementation
# --------------------------------------------------------------------------------------


def _crop_cache(cache: Any, length: int) -> Any:
    """Keep the first ``length`` positions of a transformers key/value cache."""
    if cache is None:
        return None
    if length == 0:
        return None
    crop = getattr(cache, "crop", None)
    if callable(crop):
        crop(length)
        return cache
    if isinstance(cache, (tuple, list)):  # legacy format: one (key, value, ...) tuple per layer
        layers = []
        for layer in cache:
            values = list(layer)
            values[0] = values[0][..., :length, :]
            values[1] = values[1][..., :length, :]
            layers.append(tuple(values))
        return type(cache)(layers)
    raise TypeError(f"unsupported key/value cache type {type(cache)!r}")


class HFLM(CachedLM):
    """A transformers causal language model driven one sequence at a time."""

    def __init__(self, model: Any, name: str, eos_ids: Sequence[int], repetition_penalty: float = 1.0):
        super().__init__()
        if repetition_penalty <= 0:
            raise ValueError("repetition_penalty must be positive")
        self.repetition_penalty = float(repetition_penalty)
        self.model = model.eval()
        self.name = name
        self.base = model.base_model  # e.g. LlamaModel: returns last_hidden_state after the final norm
        self.head = model.get_output_embeddings()
        if self.head is None:
            raise ValueError(f"{name}: the model has no output embedding layer")
        self.device = next(model.parameters()).device
        self.dtype = next(model.parameters()).dtype
        self.vocab_size = int(self.head.weight.shape[0])
        self.hidden_size = int(self.head.weight.shape[1])
        self.eos_ids = {int(e) for e in eos_ids}
        self._cache: Any = None

    def limit_vocab(self, size: int) -> None:
        """Keep only the first ``size`` logits. Models of one family can have output heads of
        different sizes (Qwen2.5-0.5B has 151,936 rows, Qwen2.5-7B 152,064: the tokenizer is the
        same, the larger head is padded with rows no token uses). Distributions must be compared
        on the same support, so a pair is cut to the smaller head."""
        if size > int(self.head.weight.shape[0]):
            raise ValueError(f"{self.name}: cannot extend the vocabulary to {size}")
        self.vocab_size = int(size)

    @torch.inference_mode()
    def _extend(self, tokens: List[int]) -> StepOut:
        ids = torch.tensor([tokens], dtype=torch.long, device=self.device)
        out = self.base(input_ids=ids, past_key_values=self._cache, use_cache=True, return_dict=True)
        self._cache = out.past_key_values
        hidden = out.last_hidden_state[0]
        logits = self.head(hidden)[..., : self.vocab_size].float()
        if self.repetition_penalty != 1.0:
            logits = self._penalise(logits, tokens)
        return StepOut(logits=logits, hidden=hidden.float())

    def _penalise(self, logits: torch.Tensor, tokens: List[int]) -> torch.Tensor:
        """transformers' RepetitionPenaltyLogitsProcessor: the logit of every token already in the
        sequence (prompt included) is divided by the penalty if positive, multiplied if negative.
        Row ``i`` sees the tokens read so far plus ``tokens[: i + 1]``."""
        penalty = self.repetition_penalty
        logits = logits.clone()
        seen = torch.zeros(logits.shape[-1], dtype=torch.bool, device=logits.device)
        prefix = [t for t in self.tokens if t < self.vocab_size]
        if prefix:
            seen[torch.tensor(prefix, dtype=torch.long, device=logits.device)] = True
        for i, token in enumerate(tokens):
            if token < self.vocab_size:
                seen[token] = True
            values = logits[i, seen]
            logits[i, seen] = torch.where(values < 0, values * penalty, values / penalty)
        return logits

    def _truncate(self, length: int) -> None:
        self._cache = _crop_cache(self._cache, length)

    @torch.inference_mode()
    def unembed(self, hidden: torch.Tensor) -> torch.Tensor:
        """Logits of hidden states computed elsewhere (e.g. read from AutoJudge's release)."""
        return self.head(hidden.to(self.device, self.dtype))[..., : self.vocab_size].float()


_DTYPES = {"float32": torch.float32, "bfloat16": torch.bfloat16, "float16": torch.float16}


def resolve_dtype(name: str) -> torch.dtype:
    if name not in _DTYPES:
        raise ValueError(f"dtype must be one of {sorted(_DTYPES)}, got {name!r}")
    return _DTYPES[name]


def eos_token_ids(tokenizer: Any, model: Any) -> List[int]:
    """Every token that ends a response: the tokenizer's EOS plus the model's generation config."""
    ids: Set[int] = set()
    if getattr(tokenizer, "eos_token_id", None) is not None:
        ids.add(int(tokenizer.eos_token_id))
    gen = getattr(getattr(model, "generation_config", None), "eos_token_id", None)
    if isinstance(gen, int):
        ids.add(gen)
    elif isinstance(gen, (list, tuple)):
        ids.update(int(g) for g in gen)
    return sorted(ids)


def load_hf_model(model_id: str, dtype: str, device: str) -> Any:
    from transformers import AutoModelForCausalLM

    offline = os.environ.get("HF_HUB_OFFLINE", "0") == "1"
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=resolve_dtype(dtype),
        low_cpu_mem_usage=True,
        local_files_only=offline,
    )
    return model.to(device).eval()


@dataclass
class ModelPair:
    name: str
    tokenizer: Any
    draft: CachedLM
    target: CachedLM
    family: str  # 'llama3' | 'qwen' | 'generic' : selects the prompt format
    dtype: str = "float32"
    target_repetition_penalty: float = 1.0

    @property
    def eos_ids(self) -> Set[int]:
        return set(self.target.eos_ids)


def load_pair(
    name: str,
    draft_id: str,
    target_id: str,
    family: str,
    dtype: str = "float32",
    device: Optional[str] = None,
    draft_dtype: Optional[str] = None,
    target_repetition_penalty: float = 1.0,
) -> ModelPair:
    """Load a draft/target pair on one device.

    ``target_repetition_penalty`` is applied to the target only (the draft always proposes its
    plain argmax, as in AutoJudge's search).

    With float32, TF32 matrix products are switched off, as AutoJudge does when it computes the
    hidden states its classifier is trained on: results then do not depend on the GPU's
    reduced-precision fast path.
    """
    from transformers import AutoTokenizer

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if dtype == "float32":
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
    offline = os.environ.get("HF_HUB_OFFLINE", "0") == "1"
    tokenizer = AutoTokenizer.from_pretrained(target_id, local_files_only=offline)
    logger.info("loading target %s (%s) on %s", target_id, dtype, device)
    target_model = load_hf_model(target_id, dtype, device)
    logger.info("loading draft %s (%s) on %s", draft_id, draft_dtype or dtype, device)
    draft_model = load_hf_model(draft_id, draft_dtype or dtype, device)
    target = HFLM(target_model, target_id, eos_token_ids(tokenizer, target_model), repetition_penalty=target_repetition_penalty)
    draft = HFLM(draft_model, draft_id, eos_token_ids(tokenizer, draft_model))
    shipped = float(getattr(target_model.generation_config, "repetition_penalty", None) or 1.0)
    if abs(shipped - target_repetition_penalty) > 1e-9:
        logger.warning(
            "%s ships generation_config.repetition_penalty=%s, which `generate` applies even to greedy decoding; "
            "this run decodes the target with %s. Results obtained with `generate` (AutoJudge's release for this "
            "model) describe the other setting: see HANDOFF.md, 'repetition penalty'.",
            target_id, shipped, target_repetition_penalty,
        )
    draft_tokenizer = AutoTokenizer.from_pretrained(draft_id, local_files_only=offline)
    probe = "The final answer is 12. \\boxed{3/4} été 你好\n\n"
    if len(draft_tokenizer) != len(tokenizer) or draft_tokenizer(probe)["input_ids"] != tokenizer(probe)["input_ids"]:
        raise ValueError(f"{draft_id} and {target_id} do not share a tokenizer: they cannot form a speculative pair")
    if draft.vocab_size != target.vocab_size:
        common = min(draft.vocab_size, target.vocab_size)
        if common < len(tokenizer):
            raise ValueError(f"output heads ({draft.vocab_size}, {target.vocab_size}) are smaller than the tokenizer ({len(tokenizer)})")
        logger.info("output heads have %d and %d rows; both cut to the first %d (the tokenizer has %d tokens)",
                    draft.vocab_size, target.vocab_size, common, len(tokenizer))
        draft.limit_vocab(common)
        target.limit_vocab(common)
    if device.startswith("cuda"):
        used = torch.cuda.memory_allocated() / 2**30
        total = torch.cuda.get_device_properties(0).total_memory / 2**30
        logger.info("GPU memory after loading both models: %.1f / %.1f GiB", used, total)
    return ModelPair(name=name, tokenizer=tokenizer, draft=draft, target=target, family=family, dtype=dtype,
                     target_repetition_penalty=float(target_repetition_penalty))


def gpu_memory_report() -> Dict[str, float]:
    if not torch.cuda.is_available():
        return {}
    return {
        "allocated_gib": torch.cuda.memory_allocated() / 2**30,
        "peak_gib": torch.cuda.max_memory_allocated() / 2**30,
        "total_gib": torch.cuda.get_device_properties(0).total_memory / 2**30,
    }
