"""Configuration and the layout of the data directory.

Layout under ``home`` (``$JA_HOME``):

    data/      {task}_{split}.jsonl                 problems, prepared by `download`
    release/   AutoJudge's published .pt files
    third_party/  clones holding other papers' classifier files
    shards/    {name}/part-*.{jsonl,npz}             raw output of the search job
    stores/    {name}/                               labelled mismatches (see store.py)
    heads/     {name}.npz, {name}.report.json        trained or imported judges
    scores/    {store}/{score}.npy                   one risk score per mismatch of a store
    decode/    {pair}/{task}-{split}/{rule}/part-*.jsonl   decoding logs, one row per answer
    results/   tables and figures (small files; copied to the repository by push_results.sh)
    hf/        Hugging Face cache (HF_HOME)
"""

from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "configs" / "default.yaml"


def load_config(path: Optional[str | Path] = None) -> Dict[str, Any]:
    path = Path(path) if path else Path(os.environ.get("JA_CONFIG", DEFAULT_CONFIG))
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg["_path"] = str(path)
    return cfg


def home_dir(cfg: Dict[str, Any]) -> Path:
    if cfg.get("home"):
        return Path(cfg["home"]).expanduser()
    if os.environ.get("JA_HOME"):
        return Path(os.environ["JA_HOME"])
    if os.environ.get("WORKDIR"):
        return Path(os.environ["WORKDIR"]) / "judge-audit-data"
    return Path.cwd() / "work"


class Paths:
    def __init__(self, cfg: Dict[str, Any]):
        self.home = home_dir(cfg)

    def sub(self, *parts: str) -> Path:
        return self.home.joinpath(*parts)

    @property
    def data(self) -> Path:
        return self.sub("data")

    @property
    def release(self) -> Path:
        return self.sub("release")

    @property
    def results(self) -> Path:
        return self.sub("results")

    def shards(self, name: str) -> Path:
        return self.sub("shards", name)

    def store(self, name: str) -> Path:
        return self.sub("stores", name)

    def head(self, name: str) -> Path:
        return self.sub("heads", f"{name}.npz")

    def scores(self, store: str, score: str) -> Path:
        return self.sub("scores", store, f"{score}.npy")

    def decode(self, pair: str, task: str, split: str, tag: str) -> Path:
        return self.sub("decode", pair, f"{task}-{split}", tag)


def pair_config(cfg: Dict[str, Any], name: str) -> Dict[str, Any]:
    if name not in cfg["pairs"]:
        raise KeyError(f"unknown pair {name!r}; configured: {sorted(cfg['pairs'])}")
    return copy.deepcopy(cfg["pairs"][name])


def task_config(cfg: Dict[str, Any], name: str) -> Dict[str, Any]:
    if name not in cfg["tasks"]:
        raise KeyError(f"unknown task {name!r}; configured: {sorted(cfg['tasks'])}")
    return copy.deepcopy(cfg["tasks"][name])


def release_entry(cfg: Dict[str, Any], key: str) -> Dict[str, Any]:
    files = cfg["release"]["files"]
    if key not in files:
        raise KeyError(f"unknown release file {key!r}; configured: {sorted(files)}")
    return copy.deepcopy(files[key])
