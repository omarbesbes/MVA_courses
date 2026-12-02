"""On-disk format for labelled mismatches.

A STORE is a directory:

    meta.json           where the labels come from (pair, task, split, search settings, checks)
    problems.jsonl      one row per problem (answers, lengths, costs, token ids of the texts)
    mismatches.jsonl    one row per tested mismatch: problem id, position, the two tokens,
                        the label ``important`` and the scalar signals; ``row`` indexes the arrays
    hidden_dd.npy       [N, Hd] draft's hidden state after reading the draft's token
    hidden_dt.npy       [N, Ht] target's hidden state after reading the draft's token
    hidden_prev_d.npy   [N, Hd] draft's hidden state at the position before
    hidden_prev_t.npy   [N, Ht] target's hidden state at the position before

Both sources produce this format: our own search (``search.py``, written shard by shard by
:class:`SearchShardWriter` and assembled by :func:`merge_shards`) and AutoJudge's published
files (``release.py``). Everything downstream (classifier, ranking, oracle) reads stores only.

"DD", "DT" follow AutoJudge's naming: first letter = which token is read (Draft's), second =
which model reads it (Draft or Target). Their default classifier input is DD followed by DT.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from .io_utils import atomic_save_npy, atomic_save_npz, atomic_write_text, ensure_dir, read_json, read_jsonl, to_jsonable, write_json
from .search import HIDDEN_KEYS

logger = logging.getLogger("judge_audit")

FEATURE_SETS = {"DD-DT": ("dd", "dt"), "DT": ("dt",), "DD": ("dd",), "PREV": ("prev_d", "prev_t")}


def _dump_jsonl(path: Path, rows: Sequence[Dict[str, Any]]) -> None:
    import json

    atomic_write_text(path, "".join(json.dumps(to_jsonable(r), ensure_ascii=False) + "\n" for r in rows))


class MismatchStore:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        if not (self.path / "mismatches.jsonl").exists():
            raise FileNotFoundError(f"{self.path} is not a mismatch store (no mismatches.jsonl)")
        self._mismatches: Optional[List[Dict[str, Any]]] = None
        self._problems: Optional[List[Dict[str, Any]]] = None

    # -- writing -----------------------------------------------------------------------
    @staticmethod
    def create(
        path: Path | str,
        meta: Dict[str, Any],
        problems: Sequence[Dict[str, Any]],
        mismatches: Sequence[Dict[str, Any]],
        hidden: Dict[str, np.ndarray],
    ) -> "MismatchStore":
        path = ensure_dir(path)
        n = len(mismatches)
        for key, array in hidden.items():
            if key not in HIDDEN_KEYS:
                raise ValueError(f"unknown hidden key {key!r}")
            if array.shape[0] != n:
                raise ValueError(f"hidden[{key!r}] has {array.shape[0]} rows for {n} mismatches")
            atomic_save_npy(path / f"hidden_{key}.npy", np.ascontiguousarray(array, dtype=np.float32))
        rows = []
        for i, m in enumerate(mismatches):
            row = dict(m)
            row["row"] = i
            rows.append(row)
        _dump_jsonl(path / "problems.jsonl", problems)
        meta = dict(meta)
        meta.update({"n_problems": len(problems), "n_mismatches": n, "hidden": {k: list(v.shape) for k, v in hidden.items()}})
        write_json(path / "meta.json", meta)
        _dump_jsonl(path / "mismatches.jsonl", rows)  # written last: its presence marks a complete store
        return MismatchStore(path)

    # -- reading -----------------------------------------------------------------------
    def meta(self) -> Dict[str, Any]:
        return read_json(self.path / "meta.json")

    def problems(self) -> List[Dict[str, Any]]:
        if self._problems is None:
            self._problems = read_jsonl(self.path / "problems.jsonl")
        return self._problems

    def mismatches(self) -> List[Dict[str, Any]]:
        if self._mismatches is None:
            self._mismatches = read_jsonl(self.path / "mismatches.jsonl")
        return self._mismatches

    def __len__(self) -> int:
        return len(self.mismatches())

    def column(self, name: str, dtype: Any = np.float64) -> np.ndarray:
        values = [m.get(name) for m in self.mismatches()]
        if dtype in (np.float64, np.float32, float):
            return np.array([np.nan if v is None else v for v in values], dtype=dtype)
        return np.array(values, dtype=dtype)

    def has_column(self, name: str) -> bool:
        rows = self.mismatches()
        return bool(rows) and name in rows[0]

    def labels(self) -> np.ndarray:
        """1 = important (changing the token changes the final answer), 0 = harmless."""
        return self.column("important", dtype=np.int64)

    def groups(self) -> np.ndarray:
        """Problem id of each mismatch: the unit for train/test splits and for the bootstrap."""
        return self.column("id", dtype=np.int64)

    def has_hidden(self, key: str) -> bool:
        return (self.path / f"hidden_{key}.npy").exists()

    def hidden(self, key: str, mmap: bool = True) -> np.ndarray:
        return np.load(self.path / f"hidden_{key}.npy", mmap_mode="r" if mmap else None)

    def features(self, kind: str = "DD-DT", rows: Optional[np.ndarray] = None) -> np.ndarray:
        """Classifier input as one float32 array in memory (``rows`` selects a subset)."""
        if kind not in FEATURE_SETS:
            raise ValueError(f"feature set must be one of {sorted(FEATURE_SETS)}")
        parts = []
        for key in FEATURE_SETS[kind]:
            array = self.hidden(key)
            parts.append(np.asarray(array[rows] if rows is not None else array, dtype=np.float32))
        return parts[0] if len(parts) == 1 else np.concatenate(parts, axis=1)

    def label_tables(self) -> Dict[int, Dict[tuple, bool]]:
        """Per problem: ``{(position, drafted token): important}``, for the oracle rule."""
        tables: Dict[int, Dict[tuple, bool]] = {}
        for m in self.mismatches():
            tables.setdefault(int(m["id"]), {})[(int(m["pos"]), int(m["draft_tok"]))] = bool(m["important"])
        return tables

    def add_columns(self, columns: Dict[str, np.ndarray]) -> None:
        """Add or replace scalar columns of mismatches.jsonl (e.g. signals computed afterwards)."""
        rows = self.mismatches()
        for name, values in columns.items():
            if len(values) != len(rows):
                raise ValueError(f"column {name!r} has {len(values)} values for {len(rows)} mismatches")
            for row, value in zip(rows, values):
                row[name] = value.item() if isinstance(value, np.generic) else value
        _dump_jsonl(self.path / "mismatches.jsonl", rows)

    def summary(self) -> Dict[str, Any]:
        y = self.labels()
        problems = self.problems()
        out: Dict[str, Any] = {
            "path": str(self.path),
            "n_problems": len(problems),
            "n_mismatches": int(len(y)),
            "share_important": float(y.mean()) if len(y) else float("nan"),
            "mismatches_per_problem": float(len(y) / max(1, len(problems))),
        }
        for key in ("passes_target", "passes_exact", "passes_oracle"):
            values = [p[key] for p in problems if p.get(key) is not None]
            if values:
                out[f"mean_{key}"] = float(np.mean(values))
        return out


# --------------------------------------------------------------------------------------
# Shards written by the search job
# --------------------------------------------------------------------------------------

_PART = re.compile(r"part-s(\d+)of(\d+)-(\d+)\.jsonl$")


class SearchShardWriter:
    """Buffers search results and writes them as PARTS: ``part-sSSSofNNN-PPPPP.{npz,jsonl}``.

    The arrays are written first and the JSONL last, so a part exists iff its JSONL exists. A
    job killed at any time loses at most the problems still in the buffer; on restart the ids
    already written are skipped."""

    def __init__(self, directory: Path | str, shard: int, num_shards: int, flush_every: int = 2):
        self.dir = ensure_dir(directory)
        self.shard, self.num_shards, self.flush_every = shard, num_shards, flush_every
        self.done: set = set()
        self._next_part = 0
        own = f"part-s{shard:03d}of{num_shards:03d}-"
        # ids written by ANY shard count as done: a run restarted with another number of shards
        # then repeats nothing
        for file in sorted(self.dir.glob("part-s*.jsonl")):
            match = _PART.search(file.name)
            if match and file.name.startswith(own):
                self._next_part = max(self._next_part, int(match.group(3)) + 1)
            self.done.update(row["id"] for row in read_jsonl(file))
        self._buffer: List[Dict[str, Any]] = []

    def __contains__(self, problem_id: Any) -> bool:
        return problem_id in self.done

    def add(self, result: Dict[str, Any]) -> None:
        self._buffer.append(result)
        if len(self._buffer) >= self.flush_every:
            self.flush()

    def flush(self) -> None:
        if not self._buffer:
            return
        stem = f"part-s{self.shard:03d}of{self.num_shards:03d}-{self._next_part:05d}"
        arrays: Dict[str, np.ndarray] = {}
        for key in HIDDEN_KEYS:
            chunks = [r["hidden"][key] for r in self._buffer if "hidden" in r and r["hidden"][key].size]
            if chunks:
                arrays[key] = np.concatenate(chunks, axis=0)
        if arrays:
            atomic_save_npz(self.dir / f"{stem}.npz", **arrays)
        rows = [{k: v for k, v in r.items() if k != "hidden"} for r in self._buffer]
        _dump_jsonl(self.dir / f"{stem}.jsonl", rows)
        self.done.update(r["id"] for r in self._buffer)
        self._buffer = []
        self._next_part += 1

    def close(self) -> None:
        self.flush()


def merge_shards(shard_dir: Path | str, out_dir: Path | str, meta: Dict[str, Any], max_problems: Optional[int] = None) -> MismatchStore:
    """Assemble every part of a search run into one store (problems sorted by id).
    ``max_problems`` keeps the first N problems only (a search can be extended after such a merge)."""
    shard_dir = Path(shard_dir)
    parts = sorted(shard_dir.glob("part-s*.jsonl"))
    if not parts:
        raise FileNotFoundError(f"no search parts in {shard_dir}")
    entries = []  # (problem row, hidden arrays of that problem)
    seen: set = set()
    for part in parts:
        rows = read_jsonl(part)
        npz_path = part.with_suffix(".npz")
        arrays = dict(np.load(npz_path)) if npz_path.exists() else {}
        offset = 0
        for row in rows:
            n = len(row["records"])
            hidden = {k: v[offset : offset + n] for k, v in arrays.items()}
            offset += n
            if row["id"] in seen:
                logger.warning("problem %s appears in several parts; keeping the first", row["id"])
                continue
            seen.add(row["id"])
            entries.append((row, hidden))
        for key, value in arrays.items():
            if value.shape[0] != offset:
                raise ValueError(f"{npz_path}: {key} has {value.shape[0]} rows, the JSONL lists {offset} mismatches")
    entries.sort(key=lambda e: e[0]["id"])
    if max_problems is not None:
        entries = entries[:max_problems]

    problems, mismatches = [], []
    hidden_all: Dict[str, List[np.ndarray]] = {}
    for row, hidden in entries:
        records = row.pop("records")
        problems.append(row)
        for record in records:
            mismatches.append({"id": row["id"], **record})
        for key, value in hidden.items():
            hidden_all.setdefault(key, []).append(value)
    arrays_out = {k: np.concatenate(v, axis=0) for k, v in hidden_all.items()}
    meta = dict(meta)
    meta["source"] = meta.get("source", "search")
    return MismatchStore.create(out_dir, meta, problems, mismatches, arrays_out)
