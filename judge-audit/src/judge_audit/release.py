"""Reader for AutoJudge's published search output (Hugging Face dataset ``mightyneighbor/AutoJudge``).

Each ``.pt`` file is a Python list with one dict per GSM8K problem. From their code
(``src/find_important_tokens.py`` and ``src/calc_hiddens.py`` in garipovroma/autojudge):

``id``                     NOT a problem index: their search ran in shards and each shard
                           numbered its problems from 0 (the Qwen file has 7,473 records and 234
                           distinct ids). The position in the list is the line index of the
                           problem in the GSM8K training file; the converter checks it.
``current_response``       LongTensor [1, T]: PROMPT + final sequence of the search
``changed_token_indices``  list of (position, important, target_token, draft_token); the
                           position is an index into ``current_response`` (prompt included)
``hiddens``                one float32 vector per mismatch, 4 blocks:
                           [draft model | target model] on the sequence holding the DRAFT's
                           token at the position, then the same two on the sequence holding the
                           TARGET's token. Each block is the model's last hidden state at the
                           mismatch position, after the final normalisation.
``prev_hiddens``           same layout, one position earlier (both halves are then identical)
``target_answer`` / ``draft_answer``  extracted answers, each as a one-element list

So ``hiddens[:Hd + Ht]`` is the classifier input "DD-DT", and applying each model's output head
to its block of ``prev_hiddens`` gives the two next-token distributions at the mismatch, hence
every signal, without running the models. :func:`check_unembedding` verifies that claim on the
data itself: the argmax must return the stored target and draft tokens.

This module converts a file into a :class:`store.MismatchStore`.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

import numpy as np
import torch

from .io_utils import ensure_dir
from .signals import SIGNAL_NAMES, compute_signals
from .store import MismatchStore

logger = logging.getLogger("judge_audit")

# model id -> hidden size, for splitting the blocks without loading the models
HIDDEN_SIZES = {
    "meta-llama/Llama-3.2-1B-Instruct": 2048,
    "meta-llama/Llama-3.2-3B-Instruct": 3072,
    "meta-llama/Llama-3.1-8B-Instruct": 4096,
    "meta-llama/Llama-3.1-70B-Instruct": 8192,
    "Qwen/Qwen2.5-0.5B-Instruct": 896,
    "Qwen/Qwen2.5-7B-Instruct": 3584,
    "Qwen/Qwen2.5-32B-Instruct": 5120,
}


def load_release_file(path: Path | str, allow_pickle: bool = False) -> List[Dict[str, Any]]:
    """Load one published ``.pt`` file.

    The file is opened memory-mapped and with ``weights_only=True``, which only rebuilds tensors
    and plain containers and cannot run code hidden in the file. If that refuses the file, the
    error is raised: pass ``allow_pickle=True`` only after deciding to trust the file."""
    path = str(path)
    try:
        data = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    except Exception as first:
        try:
            data = torch.load(path, map_location="cpu", weights_only=True)
        except Exception:
            if not allow_pickle:
                raise RuntimeError(
                    f"torch could not load {path} in safe mode ({type(first).__name__}: {first}). "
                    "Re-run with --allow-pickle only if you trust this file."
                ) from first
            data = torch.load(path, map_location="cpu", weights_only=False)
    if isinstance(data, dict) and "data" in data:  # an interrupted merge of their hidden-state script
        data = data["data"]
    return [d for d in data if isinstance(d, dict)]


def stored_precision(array: np.ndarray, rows: int = 2000) -> Dict[str, Any]:
    """In which precision were these float32 values computed? A value computed in bfloat16 and
    then cast to float32 has the 16 low bits of its float32 encoding at zero; one computed in
    float16 is exactly representable in float16. A genuine float32 computation gives such values
    by chance only (about 1 in 65,536 and 1 in 8,192). Exact, and needs no model."""
    sample = np.ascontiguousarray(np.asarray(array[:rows], dtype=np.float32))
    if sample.size == 0:
        return {"precision": "unknown", "rows": 0}
    share_bf16 = float(np.mean((sample.view(np.uint32) & 0xFFFF) == 0))
    with np.errstate(over="ignore"):
        share_fp16 = float(np.mean(sample.astype(np.float16).astype(np.float32) == sample))
    if share_bf16 > 0.99:
        precision = "bfloat16"
    elif share_fp16 > 0.99:
        precision = "float16"
    elif share_bf16 < 0.01 and share_fp16 < 0.01:
        precision = "float32"
    else:
        precision = "mixed"
    return {"precision": precision, "share_bfloat16_values": share_bf16, "share_float16_values": share_fp16,
            "rows": int(sample.shape[0])}


def find_subsequence_end(sequence: Sequence[int], pattern: Sequence[int]) -> Optional[int]:
    """Index just after the LAST occurrence of ``pattern`` in ``sequence`` (None if absent)."""
    n, m = len(sequence), len(pattern)
    for start in range(n - m, -1, -1):
        if list(sequence[start : start + m]) == list(pattern):
            return start + m
    return None


def _first(value: Any) -> Any:
    return value[0] if isinstance(value, (list, tuple)) and value else value


def convert_release(
    records: Iterable[Dict[str, Any]],
    out_dir: Path | str,
    draft_id: str,
    target_id: str,
    meta: Dict[str, Any],
    prompt_ids_fn: Optional[Callable[[int], List[int]]] = None,
    assistant_header: Optional[Sequence[int]] = None,
    limit: Optional[int] = None,
    dims: Optional[Sequence[int]] = None,
) -> MismatchStore:
    """Turn published records into a store.

    Which problem is a record? ``prompt_ids_fn(k)`` returns the prompt tokens of problem ``k`` of
    the dataset. A record at position ``j`` of the file is tried as problem ``j`` first, then as
    problem ``record["id"]``; the candidate whose prompt equals the beginning of the stored
    sequence wins and becomes the problem id. This check is what makes splits "by problem"
    trustworthy. If no candidate matches (or no function is given), the problem id is the
    position and the end of the prompt is the last occurrence of ``assistant_header``.

    ``dims`` = (draft hidden size, target hidden size) overrides the table of known models."""
    hd, ht = dims if dims is not None else (HIDDEN_SIZES[draft_id], HIDDEN_SIZES[target_id])
    keep_prompt_vocab = float(meta.get("target_repetition_penalty", 1.0)) != 1.0
    out_dir = ensure_dir(out_dir)
    records = list(records)
    if limit:
        records = records[:limit]
    kept = [(j, r) for j, r in enumerate(records) if "hiddens" in r and "changed_token_indices" in r]
    n_total = sum(len(r["changed_token_indices"]) for _, r in kept)
    logger.info("release: %d problems, %d with hidden states, %d mismatches", len(records), len(kept), n_total)

    arrays = {
        "dd": np.lib.format.open_memmap(out_dir / "hidden_dd.npy.tmp", mode="w+", dtype=np.float32, shape=(n_total, hd)),
        "dt": np.lib.format.open_memmap(out_dir / "hidden_dt.npy.tmp", mode="w+", dtype=np.float32, shape=(n_total, ht)),
        "prev_d": np.lib.format.open_memmap(out_dir / "hidden_prev_d.npy.tmp", mode="w+", dtype=np.float32, shape=(n_total, hd)),
        "prev_t": np.lib.format.open_memmap(out_dir / "hidden_prev_t.npy.tmp", mode="w+", dtype=np.float32, shape=(n_total, ht)),
    }
    problems: List[Dict[str, Any]] = []
    mismatches: List[Dict[str, Any]] = []
    checks = {"prompt_checked": 0, "prompt_match_by_position": 0, "prompt_match_by_id": 0, "prompt_from_header": 0}
    row = 0
    for j, rec in kept:
        seq = [int(t) for t in rec["current_response"].flatten().tolist()]
        release_id = int(rec["id"]) if "id" in rec else None
        pid, n_prompt = j, None
        if prompt_ids_fn is not None:
            checks["prompt_checked"] += 1
            candidates = [("position", j)] + ([("id", release_id)] if release_id is not None and release_id != j else [])
            for how, candidate in candidates:
                prompt = prompt_ids_fn(candidate)
                if prompt and seq[: len(prompt)] == prompt:
                    pid, n_prompt = candidate, len(prompt)
                    checks[f"prompt_match_by_{how}"] += 1
                    break
        prompt_verified = n_prompt is not None
        if n_prompt is None and assistant_header is not None:
            n_prompt = find_subsequence_end(seq, assistant_header)
            checks["prompt_from_header"] += int(n_prompt is not None)
        if n_prompt is None:
            raise ValueError(
                f"record {j}: cannot locate the end of the prompt (the rebuilt prompt does not match the stored "
                "sequence and no assistant header was found). Check the task's `shots` setting and the dataset file."
            )
        n_important = 0
        for (pos, important, target_tok, draft_tok), h, hp in zip(rec["changed_token_indices"], rec["hiddens"], rec["prev_hiddens"]):
            h = np.asarray(h, dtype=np.float32).reshape(-1)
            hp = np.asarray(hp, dtype=np.float32).reshape(-1)
            if h.shape[0] != 2 * (hd + ht) or hp.shape[0] != 2 * (hd + ht):
                raise ValueError(
                    f"record {j}: hidden vector of size {h.shape[0]}, expected {2 * (hd + ht)} = 2 x ({hd} + {ht}). "
                    "The file does not belong to this model pair."
                )
            arrays["dd"][row] = h[:hd]
            arrays["dt"][row] = h[hd : hd + ht]
            arrays["prev_d"][row] = hp[:hd]
            arrays["prev_t"][row] = hp[hd : hd + ht]
            mismatches.append(
                {
                    "id": pid,
                    "pos": int(pos) - n_prompt,
                    "important": bool(important),
                    "target_tok": int(target_tok),
                    "draft_tok": int(draft_tok),
                    "row": row,
                }
            )
            n_important += int(bool(important))
            row += 1
        problems.append(
            {
                "id": pid,
                "release_position": j,
                "release_id": release_id,
                "prompt_verified": prompt_verified,
                "n_prompt": n_prompt,
                "final_tokens": seq[n_prompt:],
                # distinct prompt tokens: what a repetition penalty needs to know about the prompt
                **({"prompt_vocab": sorted(set(seq[:n_prompt]))} if keep_prompt_vocab else {}),
                "target_answer": _first(rec.get("target_answer")),
                "draft_answer": _first(rec.get("draft_answer")),
                "n_tested": len(rec["changed_token_indices"]),
                "n_important": n_important,
            }
        )
    for key, array in arrays.items():
        array.flush()
        del array
        os.replace(out_dir / f"hidden_{key}.npy.tmp", out_dir / f"hidden_{key}.npy")

    from .io_utils import atomic_write_text, to_jsonable, write_json

    full_meta = dict(meta)
    full_meta.update(
        {
            "source": "autojudge_release",
            "draft": draft_id,
            "target": target_id,
            "n_problems": len(problems),
            "n_mismatches": n_total,
            "hidden": {"dd": [n_total, hd], "dt": [n_total, ht], "prev_d": [n_total, hd], "prev_t": [n_total, ht]},
            "checks": checks,
            # AutoJudge's search tests every mismatch (no bonus token) and compares strings
            "search": {"bonus": False, "gamma": None, "stop_after_eos_proposal": True, "max_new_tokens": 2048},
        }
    )
    atomic_write_text(out_dir / "problems.jsonl", "".join(json.dumps(to_jsonable(p)) + "\n" for p in problems))
    write_json(out_dir / "meta.json", full_meta)
    atomic_write_text(out_dir / "mismatches.jsonl", "".join(json.dumps(to_jsonable(m)) + "\n" for m in mismatches))
    ids = [p["id"] for p in problems]
    full_meta["checks"]["distinct_problem_ids"] = len(set(ids))
    if n_total:
        full_meta["checks"]["hidden_values"] = stored_precision(np.load(out_dir / "hidden_dt.npy", mmap_mode="r"))
    if len(set(ids)) != len(ids):
        raise ValueError(f"{len(ids) - len(set(ids))} records map to a problem already used: the id mapping is wrong")
    write_json(out_dir / "meta.json", full_meta)
    logger.info("release converted: %s", full_meta["checks"])
    return MismatchStore(out_dir)


# --------------------------------------------------------------------------------------
# Signals from the stored hidden states
# --------------------------------------------------------------------------------------


def load_unembedding(model_id: str) -> torch.Tensor:
    """The output-head matrix ``[V, H]`` of a model, read from its safetensors files without
    loading the rest of the weights (and, for a hub id, fetching only the file that holds it)."""
    from safetensors import safe_open

    if Path(model_id).is_dir():  # a local checkpoint directory

        def fetch(filename: str) -> Path:
            return Path(model_id) / filename

    else:
        from huggingface_hub import hf_hub_download

        offline = os.environ.get("HF_HUB_OFFLINE", "0") == "1"

        def fetch(filename: str) -> Path:
            return Path(hf_hub_download(model_id, filename, local_files_only=offline))

    config = json.loads(fetch("config.json").read_text())
    names = ["lm_head.weight"]
    if config.get("tie_word_embeddings", False):
        names += ["model.embed_tokens.weight", "transformer.wte.weight"]
    try:
        weight_map = json.loads(fetch("model.safetensors.index.json").read_text())["weight_map"]
        candidates = [(name, weight_map[name]) for name in names if name in weight_map]
    except Exception:  # a single-file checkpoint has no index
        candidates = [(name, "model.safetensors") for name in names]
    for name, filename in candidates:
        try:
            file = fetch(filename)
        except Exception:
            continue
        if not file.exists():
            continue
        with safe_open(str(file), framework="pt") as f:
            if name in f.keys():
                logger.info("output head of %s: %s from %s", model_id, name, file.name)
                return f.get_tensor(name).float()
    raise FileNotFoundError(f"no output-head tensor ({names}) found for {model_id}")


def _penalise_rows(logits: torch.Tensor, seen: List[List[int]], penalty: float) -> torch.Tensor:
    """Repetition penalty of transformers' ``generate`` on a batch of rows: row ``i`` has already
    seen the tokens ``seen[i]``."""
    out = logits.clone()
    for i, tokens in enumerate(seen):
        index = torch.tensor([t for t in tokens if t < out.shape[-1]], dtype=torch.long, device=out.device)
        values = out[i, index]
        out[i, index] = torch.where(values < 0, values * penalty, values / penalty)
    return out


@torch.inference_mode()
def signals_from_prev_hidden(
    store: MismatchStore,
    w_draft: torch.Tensor,
    w_target: torch.Tensor,
    device: Optional[str] = None,
    chunk: int = 128,
    target_repetition_penalty: float = 1.0,
) -> Dict[str, Any]:
    """Compute every signal for every mismatch of a store from its ``prev`` hidden states, add
    them as columns, and return the consistency check.

    The check: through the output heads, the stored hidden states must give back the stored
    tokens. With ``target_repetition_penalty`` != 1 the target's logits are penalised first, as
    ``generate`` did when the labels were mined (the store must then hold ``prompt_vocab``).
    The returned logit gaps (best token minus stored token, where they differ) tell noise
    (a few hundredths: near-ties decided differently by two precisions) from a wrong reading of
    the file (gaps of one or more)."""
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    # heads of one family can differ in size (padding rows): compare on the common vocabulary
    common = min(w_draft.shape[0], w_target.shape[0])
    w_draft = w_draft[:common].to(device)
    w_target = w_target[:common].to(device)
    prev_d, prev_t = store.hidden("prev_d"), store.hidden("prev_t")
    draft_tok = store.column("draft_tok", dtype=np.int64)
    target_tok = store.column("target_tok", dtype=np.int64)
    n = len(store)
    penalised = float(target_repetition_penalty) != 1.0
    if penalised:
        problems = {int(p["id"]): p for p in store.problems()}
        if any("prompt_vocab" not in p for p in problems.values()):
            raise ValueError("this store was converted without the prompt vocabulary; rebuild it with convert-release --force")
        rows = store.mismatches()

        def seen(row: int) -> List[int]:  # tokens the target had read before choosing this one
            m = rows[row]
            p = problems[int(m["id"])]
            return list(set(p["prompt_vocab"]).union(p["final_tokens"][: int(m["pos"])]))
    columns = {name: np.zeros(n, dtype=np.float64) for name in SIGNAL_NAMES}
    target_ok = np.zeros(n, dtype=bool)
    target_ok_raw = np.zeros(n, dtype=bool)
    draft_ok = np.zeros(n, dtype=bool)
    target_gap = np.zeros(n, dtype=np.float64)
    draft_gap = np.zeros(n, dtype=np.float64)
    for start in range(0, n, chunk):
        stop = min(n, start + chunk)
        hq = torch.from_numpy(np.array(prev_d[start:stop])).to(device)
        hp = torch.from_numpy(np.array(prev_t[start:stop])).to(device)
        q_logits = hq @ w_draft.T
        p_logits = hp @ w_target.T
        d = torch.from_numpy(draft_tok[start:stop]).to(device)
        t = torch.from_numpy(target_tok[start:stop]).to(device)
        target_ok_raw[start:stop] = (p_logits.argmax(-1) == t).cpu().numpy()
        if penalised:
            p_logits = _penalise_rows(p_logits, [seen(r) for r in range(start, stop)], float(target_repetition_penalty))
        target_ok[start:stop] = (p_logits.argmax(-1) == t).cpu().numpy()
        draft_ok[start:stop] = (q_logits.argmax(-1) == d).cpu().numpy()
        target_gap[start:stop] = (p_logits.max(-1).values - p_logits.gather(1, t[:, None])[:, 0]).double().cpu().numpy()
        draft_gap[start:stop] = (q_logits.max(-1).values - q_logits.gather(1, d[:, None])[:, 0]).double().cpu().numpy()
        for name, values in compute_signals(p_logits, q_logits, d, t).items():
            columns[name][start:stop] = values.double().cpu().numpy()
    store.add_columns({**columns, "target_argmax_ok": target_ok, "draft_argmax_ok": draft_ok})

    def gaps(gap: np.ndarray, ok: np.ndarray) -> Dict[str, float]:
        bad = gap[~ok]
        if not len(bad):
            return {}
        return {"median": float(np.median(bad)), "p90": float(np.quantile(bad, 0.9)), "max": float(bad.max())}

    check = {
        "n": int(n),
        "vocabulary": int(common),
        "target_repetition_penalty": float(target_repetition_penalty),
        "target_argmax_match": float(target_ok.mean()) if n else float("nan"),
        "draft_argmax_match": float(draft_ok.mean()) if n else float("nan"),
        "target_logit_gap_where_different": gaps(target_gap, target_ok),
        "draft_logit_gap_where_different": gaps(draft_gap, draft_ok),
    }
    if penalised:
        check["target_argmax_match_without_penalty"] = float(target_ok_raw.mean()) if n else float("nan")
    logger.info("signals from stored hidden states: %s", check)
    return check
