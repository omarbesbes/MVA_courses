"""File helpers: atomic writes, tolerant JSONL reading, resumable shards.

Everything a job writes goes through these helpers, because on the cluster's shared
file system a reader can see a half-written file, and a job can be killed at any time.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional

import numpy as np

logger = logging.getLogger("judge_audit")


def setup_logging(level: int = logging.INFO) -> None:
    """Log to stdout with timestamps (Slurm captures stdout in the job's output file)."""
    root = logging.getLogger()
    if root.handlers:
        return
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
    root.addHandler(handler)
    root.setLevel(level)


def ensure_dir(path: os.PathLike | str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _tmp_name(path: Path) -> Path:
    return path.with_name(f".{path.name}.tmp.{os.getpid()}")


def atomic_write_bytes(path: os.PathLike | str, data: bytes) -> None:
    """Write to a temporary file in the same directory, then rename over the target."""
    path = Path(path)
    ensure_dir(path.parent)
    tmp = _tmp_name(path)
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def atomic_write_text(path: os.PathLike | str, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def write_json(path: os.PathLike | str, obj: Any, indent: int = 2) -> None:
    atomic_write_text(path, json.dumps(to_jsonable(obj), indent=indent, ensure_ascii=False) + "\n")


def read_json(path: os.PathLike | str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def atomic_save_npy(path: os.PathLike | str, array: np.ndarray) -> None:
    path = Path(path)
    ensure_dir(path.parent)
    tmp = _tmp_name(path)
    with open(tmp, "wb") as f:
        np.save(f, array)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def atomic_save_npz(path: os.PathLike | str, **arrays: np.ndarray) -> None:
    path = Path(path)
    ensure_dir(path.parent)
    tmp = _tmp_name(path)
    with open(tmp, "wb") as f:
        np.savez(f, **arrays)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def to_jsonable(obj: Any) -> Any:
    """Convert numpy / torch scalars and arrays into plain Python so json can dump them."""
    if obj is None or isinstance(obj, (bool, int, str)):
        return obj
    if isinstance(obj, float):
        # json has no NaN / Infinity: store them as null so every reader can parse the file
        return obj if np.isfinite(obj) else None
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, np.generic):
        return to_jsonable(obj.item())
    if isinstance(obj, np.ndarray):
        return to_jsonable(obj.tolist())
    if isinstance(obj, Path):
        return str(obj)
    if hasattr(obj, "detach") and hasattr(obj, "cpu"):  # torch tensor, without importing torch here
        return to_jsonable(obj.detach().cpu().tolist())
    if hasattr(obj, "__dataclass_fields__"):
        return {k: to_jsonable(getattr(obj, k)) for k in obj.__dataclass_fields__}
    return str(obj)


def read_jsonl(path: os.PathLike | str) -> List[Dict[str, Any]]:
    """Read a JSONL file, ignoring a truncated last line (a job killed in the middle of a write)."""
    rows: List[Dict[str, Any]] = []
    path = Path(path)
    if not path.exists():
        return rows
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().split("\n")
    for n, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            if n >= len(lines) - 2:
                logger.warning("ignoring a truncated last line in %s", path)
            else:
                raise
    return rows


def iter_jsonl_dir(directory: os.PathLike | str, pattern: str = "*.jsonl") -> Iterator[Dict[str, Any]]:
    """Yield the rows of every shard of a directory, in file-name order."""
    for file in sorted(Path(directory).glob(pattern)):
        for row in read_jsonl(file):
            yield row


class JsonlShard:
    """Append-only JSONL file with resume support.

    One process owns one shard file. On start it reads the keys already present, repairs a
    truncated last line, and the caller skips those keys. Each record is written with a single
    ``write`` call followed by a flush, so a kill can damage at most the last line.
    """

    def __init__(self, path: os.PathLike | str, key: str = "id"):
        self.path = Path(path)
        self.key = key
        ensure_dir(self.path.parent)
        rows = read_jsonl(self.path)
        self.done = {row[key] for row in rows if key in row}
        if self.path.exists():
            # rewrite cleanly so a truncated tail never sits in the middle of the file
            text = "".join(json.dumps(to_jsonable(r), ensure_ascii=False) + "\n" for r in rows)
            atomic_write_text(self.path, text)
        self._f = open(self.path, "a", encoding="utf-8")

    def __contains__(self, key_value: Any) -> bool:
        return key_value in self.done

    def write(self, record: Dict[str, Any]) -> None:
        line = json.dumps(to_jsonable(record), ensure_ascii=False) + "\n"
        self._f.write(line)
        self._f.flush()
        os.fsync(self._f.fileno())
        if self.key in record:
            self.done.add(record[self.key])

    def close(self) -> None:
        self._f.close()

    def __enter__(self) -> "JsonlShard":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


def shard_indices(n: int, shard: int, num_shards: int) -> List[int]:
    """Indices of ``range(n)`` owned by one shard (round-robin, so shards have equal difficulty mix)."""
    if not 0 <= shard < num_shards:
        raise ValueError(f"shard {shard} outside [0, {num_shards})")
    return [i for i in range(n) if i % num_shards == shard]


def git_revision(cwd: Optional[os.PathLike | str] = None) -> str:
    """Short commit hash of the code that produced a result, or 'unknown'."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=cwd or Path(__file__).resolve().parent,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


class Deadline:
    """Lets a job stop by itself, cleanly, before Slurm's time limit kills it."""

    def __init__(self, seconds: Optional[float]):
        self.start = time.time()
        self.seconds = seconds

    def elapsed(self) -> float:
        return time.time() - self.start

    def expired(self) -> bool:
        return self.seconds is not None and self.elapsed() >= self.seconds


def chunked(items: Iterable[Any], size: int) -> Iterator[List[Any]]:
    batch: List[Any] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch
