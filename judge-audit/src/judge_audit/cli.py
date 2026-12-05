"""Command line: ``python -m judge_audit <command> ...``.

Every cluster job is one of these commands. Each command is resumable: it skips what is already
on disk, and long ones stop cleanly before ``--time-budget-h`` with exit code 75 ("not finished,
submit me again").

    info             configuration, paths, what exists
    selftest         the whole pipeline on toy models, in a temporary directory (no download)
    download         datasets, models, AutoJudge's published files (needs internet: login node)
    smoke            real models on a few problems: speed, memory, exact rule == target alone
    convert-release  AutoJudge's published file -> a store, with all signals
    verify-release   recompute hidden states of published mismatches with our code and compare
    mine             label search on a shard of problems
    merge            assemble the shards of a search into a store
    agreement        compare the labels of two stores
    train-head       logistic-regression judge on a store (+ held-out scores for every mismatch)
    import-head      convert a third-party sklearn judge (JuDi's AutoJudge head, SelfJudge)
    rank             Q4: every signal against the labels (table, figures)
    decode           speculative decoding with one or several rules, logging every answer
    summarize        Q1/Q2/Q5: flips, cost per answer, length inflation (table, main figure)
"""

from __future__ import annotations

import argparse
import logging
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from . import __version__
from .config import Paths, load_config, pair_config, release_entry, task_config
from .io_utils import Deadline, JsonlShard, ensure_dir, git_revision, read_json, read_jsonl, setup_logging, shard_indices, write_json

logger = logging.getLogger("judge_audit")

EXIT_UNFINISHED = 75  # "temporary failure": the job stopped at its time budget; resubmit it
# Share of mismatches whose stored token must be the top token of the stored hidden state. The
# release was searched in one precision and its hidden states recomputed in another pass, and
# mismatches are near-ties more often than ordinary positions: 96-98% is what the real file gives.
RELEASE_ARGMAX_FLOOR = 0.95

SIGNAL_LABELS = {
    "kl_pq": "KL(target || draft)  [JuDi]",
    "kl_qp": "KL(draft || target)",
    "js": "Jensen-Shannon divergence",
    "tv": "total variation distance",
    "ent_p": "target entropy (low = risky)",
    "ent_p_norm": "target entropy, normalised  [FLy, paper]",
    "ent_p_top3": "target entropy, top 3  [FLy, code]",
    "ent_q": "draft entropy (low = risky)",
    "p_max": "target confidence, max p  [JuDi gate]",
    "p_draft_tok": "target probability of the draft token (low = risky)  [top-k]",
    "q_draft_tok": "draft confidence in its token",
    "q_target_tok": "draft probability of the target token (low = risky)",
    "rank_draft": "rank of the draft token for the target  [top-k]",
    "logp_margin": "log-probability margin, target vs draft token",
    "logit_margin": "logit margin, target vs draft token",
    "random": "random score",
}


# --------------------------------------------------------------------------------------
# Shared helpers
# --------------------------------------------------------------------------------------


def _pair(cfg: Dict[str, Any], name: str, dtype: Optional[str] = None, models: bool = True):
    """A model pair. ``toy`` needs no download. ``models=False`` loads the tokenizer only."""
    if name == "toy":
        from .toy import toy_pair

        pair = toy_pair(seed=0, disagree=0.3, order=2)
        pair.target.prompt_len = 3
        return pair
    pc = pair_config(cfg, name)
    if not models:
        import os

        from transformers import AutoTokenizer

        from .lm import ModelPair

        offline = os.environ.get("HF_HUB_OFFLINE", "0") == "1"
        tokenizer = AutoTokenizer.from_pretrained(pc["target"], local_files_only=offline)
        return ModelPair(name=name, tokenizer=tokenizer, draft=None, target=None, family=pc["family"], dtype=pc["dtype"],
                         target_repetition_penalty=float(pc.get("target_repetition_penalty", 1.0)))
    from .lm import load_pair

    return load_pair(name, pc["draft"], pc["target"], pc["family"], dtype=dtype or pc["dtype"],
                     draft_dtype=None if dtype else pc.get("draft_dtype"),
                     target_repetition_penalty=float(pc.get("target_repetition_penalty", 1.0)))


def _task(cfg: Dict[str, Any], name: str, shots: Optional[int] = None, answer_mode: Optional[str] = None):
    if name == "toy":
        from .toy import ToyTask

        return ToyTask()
    from .tasks import make_task

    options = task_config(cfg, name)
    if shots is not None:
        options["shots"] = shots
    if answer_mode is not None:
        options["answer_mode"] = answer_mode
    return make_task(name, **options)


def _problems(cfg: Dict[str, Any], paths: Paths, task: Any, split: str, pair: Any, limit: Optional[int] = None):
    if task.name == "toy":
        from .toy import toy_problems

        return toy_problems(pair, n=limit or 60)
    from .tasks import load_problems

    return load_problems(paths.data, task.name, split, limit)


def _task_tag(task: Any) -> str:
    return f"{task.name}-{task.shots}shot"


def _text(pair: Any, ids: Sequence[int]) -> str:
    return pair.tokenizer.decode(list(ids), skip_special_tokens=True)


def _search_name(args: argparse.Namespace, task: Any, bonus: bool, gamma: int) -> str:
    if args.name:
        return args.name
    kind = "aj" if args.autojudge_compat else f"g{gamma}{'b' if bonus else 'n'}"
    return f"search-{args.pair}-{_task_tag(task)}-{args.split}-{kind}"


def _budget(args: argparse.Namespace) -> Deadline:
    hours = getattr(args, "time_budget_h", None)
    return Deadline(hours * 3600 if hours is not None else None)


# --------------------------------------------------------------------------------------
# info / download
# --------------------------------------------------------------------------------------


def cmd_info(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    paths = Paths(cfg)
    print(f"judge-audit {__version__}  code revision {git_revision()}")
    print(f"config  {cfg['_path']}")
    print(f"home    {paths.home}")
    for sub in ("data", "release", "stores", "shards", "heads", "decode", "results"):
        directory = paths.sub(sub)
        entries = sorted(p.name for p in directory.iterdir()) if directory.exists() else []
        print(f"  {sub + '/':10s} {len(entries):3d} entries  {', '.join(entries[:8])}{' ...' if len(entries) > 8 else ''}")
    stores = paths.sub("stores")
    if stores.exists():
        from .store import MismatchStore

        for directory in sorted(stores.iterdir()):
            try:
                print("  store", MismatchStore(directory).summary())
            except Exception as exc:  # an incomplete store
                print(f"  store {directory.name}: not readable ({exc})")
    return 0


def _count_lines(path: Path) -> int:
    n = 0
    with open(path, "rb") as f:
        while True:
            block = f.read(1 << 20)
            if not block:
                return n
            n += block.count(b"\n")


def cmd_progress(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """How far every search and decoding run is. Reads small files only: safe on a login node."""
    paths = Paths(cfg)
    print(f"progress under {paths.home}")
    shards = paths.sub("shards")
    for directory in sorted(shards.iterdir()) if shards.exists() else []:
        run = read_json(directory / "run.json") if (directory / "run.json").exists() else {}
        done = sum(_count_lines(f) for f in directory.glob("part-s*.jsonl"))
        merged = (paths.store(directory.name) / "meta.json").exists()
        print(f"  search  {directory.name:40s} {done:6d} / {run.get('n_problems', '?')} problems{'   merged' if merged else ''}")
    stores = paths.sub("stores")
    for directory in sorted(stores.iterdir()) if stores.exists() else []:
        if (directory / "meta.json").exists():
            meta = read_json(directory / "meta.json")
            print(f"  store   {directory.name:40s} {meta.get('n_problems', '?')} problems, {meta.get('n_mismatches', '?')} labelled mismatches")
    heads = paths.sub("heads")
    names = sorted(f.stem for f in heads.glob("*.npz")) if heads.exists() else []
    if names:
        print(f"  judges  {', '.join(names)}")
    decode = paths.sub("decode")
    for base in sorted(decode.glob("*/*")) if decode.exists() else []:
        run = read_json(base / "run.json") if (base / "run.json").exists() else {}
        counts = {d.name: sum(_count_lines(f) for f in d.glob("part-*.jsonl")) for d in sorted(base.iterdir()) if d.is_dir()}
        total = run.get("n_problems")
        complete = sum(1 for c in counts.values() if total and c >= total)
        print(f"  decode  {base.parent.name}/{base.name}: {len(counts)} rule settings, {complete} complete, "
              f"{sum(counts.values())} / {len(counts) * total if total else '?'} answers")
        for tag, count in counts.items():
            if not total or count < total:
                print(f"            {tag:36s} {count} / {total or '?'}")
    results = paths.results
    n_results = len(list(results.iterdir())) if results.exists() else 0
    print(f"  results {n_results} files in {results}")
    return 0


def cmd_download(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """Run on a node with internet access (the login node)."""
    paths = Paths(cfg)
    what = set(args.what)
    if "all" in what:
        what = {"data", "models", "release"}
    if "data" in what:
        _download_data(cfg, paths)
    if "models" in what:
        from huggingface_hub import snapshot_download

        for name in args.pair:
            pc = pair_config(cfg, name)
            for model_id in (pc["draft"], pc["target"]):
                logger.info("downloading %s", model_id)
                snapshot_download(model_id, allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*"])
    if "release" in what:
        from huggingface_hub import hf_hub_download

        ensure_dir(paths.release)
        for key in args.release:
            entry = release_entry(cfg, key)
            logger.info("downloading %s (%s)", entry["file"], key)
            hf_hub_download(cfg["release"]["repo"], entry["file"], repo_type="dataset", local_dir=str(paths.release))
    return 0


def _download_data(cfg: Dict[str, Any], paths: Paths) -> None:
    import json
    import urllib.request

    from .io_utils import atomic_write_text
    from .tasks import data_file, normalise_gsm8k_rows, normalise_math_rows

    for name, spec in cfg["datasets"].items():
        for split in spec["splits"]:
            out = data_file(paths.data, name, split)
            if out.exists():
                logger.info("%s already present", out)
                continue
            rows: Optional[List[Dict[str, Any]]] = None
            try:
                import datasets

                ds = datasets.load_dataset(spec["hf"], spec.get("hf_config"), split=split)
                rows = [dict(r) for r in ds]
            except Exception as exc:
                logger.warning("Hugging Face dataset %s failed (%s)", spec["hf"], exc)
                url = spec.get("urls", {}).get(split)
                if url:
                    logger.info("falling back to %s", url)
                    with urllib.request.urlopen(url, timeout=120) as response:
                        rows = [json.loads(line) for line in response.read().decode("utf-8").splitlines() if line.strip()]
            if rows is None:
                raise RuntimeError(f"could not download {name}/{split}")
            rows = normalise_gsm8k_rows(rows) if name == "gsm8k" else normalise_math_rows(rows)
            atomic_write_text(out, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
            logger.info("wrote %d problems to %s", len(rows), out)


# --------------------------------------------------------------------------------------
# smoke
# --------------------------------------------------------------------------------------


def cmd_smoke(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """A few problems on the real pair. The exact rule must reproduce the target alone; the
    share of problems where it does not is the numerical noise floor on this GPU and precision."""
    import torch

    from .decoding import greedy_generate, speculative_decode
    from .lm import gpu_memory_report
    from .rules import ExactRule, make_rule
    from .search import SearchConfig, label_search

    paths = Paths(cfg)
    pair = _pair(cfg, args.pair, args.dtype)
    task = _task(cfg, args.task, args.shots)
    problems = _problems(cfg, paths, task, args.split, pair, limit=args.n)
    spec = task.spec()
    gamma, bonus = cfg["decoding"]["gamma"], cfg["decoding"]["bonus"]
    max_new = min(task.max_new_tokens, args.max_new_tokens) if args.max_new_tokens else task.max_new_tokens
    report: Dict[str, Any] = {"pair": args.pair, "task": _task_tag(task), "dtype": pair.dtype, "problems": []}
    identical = 0
    for problem in problems:
        prompt = task.prompt_ids(pair, problem)
        t0 = time.time()
        y = greedy_generate(pair.target, prompt, max_new)
        t_target = time.time() - t0
        res = speculative_decode(pair.draft, pair.target, prompt, ExactRule(), gamma=gamma, max_new_tokens=max_new, bonus=bonus)
        relaxed = speculative_decode(
            pair.draft, pair.target, prompt, make_rule("topk:k=4"), gamma=gamma, max_new_tokens=max_new, bonus=bonus
        )
        same = res.tokens == y
        identical += int(same)
        first_diff = next((i for i, (a, b) in enumerate(zip(res.tokens, y)) if a != b), None)
        row = {
            "id": problem.id,
            "prompt_tokens": len(prompt),
            "target_tokens": len(y),
            "target_seconds": round(t_target, 2),
            "target_tok_per_s": round(len(y) / max(t_target, 1e-9), 1),
            "exact_identical": same,
            "exact_first_difference": first_diff,
            "exact_passes": res.target_passes,
            "exact_seconds": round(res.seconds, 2),
            "exact_tok_per_s": round(len(res.tokens) / max(res.seconds, 1e-9), 1),
            "topk4_passes": relaxed.target_passes,
            "topk4_relaxed": relaxed.n_relaxed,
            "text_target": _text(pair, y),
            "answer_target": spec.extract(_text(pair, y)),
            "answer_topk4": spec.extract(_text(pair, relaxed.tokens)),
            "gold": problem.gold,
        }
        report["problems"].append(row)
        logger.info("%s", {k: v for k, v in row.items() if k != "text_target"})
    if args.search:
        scfg = SearchConfig(gamma=gamma, bonus=bonus, max_new_tokens=max_new)
        for problem in problems[: args.search]:
            out = label_search(pair.draft, pair.target, pair.tokenizer, task.prompt_ids(pair, problem), spec, scfg, problem.id)
            row = {k: out[k] for k in ("id", "n_tested", "n_important", "passes_target", "passes_exact", "passes_oracle", "final_equiv", "seconds")}
            row["target_argmax_ok"] = all(r["target_argmax_ok"] for r in out["records"])
            report.setdefault("search", []).append(row)
            logger.info("search %s", row)
    report["exact_identical"] = identical
    report["n"] = len(problems)
    report["target_answers_not_extracted"] = sum(1 for r in report["problems"] if r["answer_target"] == spec.invalid)
    report["target_answers_correct"] = sum(1 for r, p in zip(report["problems"], problems) if task.correct(r["answer_target"], p))
    report["memory"] = gpu_memory_report()
    report["torch"] = torch.__version__
    out_path = paths.results / f"smoke-{args.pair}-{_task_tag(task)}-{pair.dtype}.json"
    write_json(out_path, report)
    print(f"\nSMOKE {args.pair} {_task_tag(task)} {pair.dtype}: exact rule identical to the target alone on "
          f"{identical}/{len(problems)} problems; target correct on {report['target_answers_correct']}, "
          f"no answer extracted on {report['target_answers_not_extracted']}; memory {report['memory']}; report {out_path}")
    if identical < len(problems):
        print("Differences between the exact rule and the target alone are numerical noise (parallel vs "
              "token-by-token passes). They define the noise floor; float32 should make them rare.")
    return 0


# --------------------------------------------------------------------------------------
# AutoJudge's published files
# --------------------------------------------------------------------------------------


def cmd_convert_release(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .release import convert_release, load_release_file, load_unembedding, signals_from_prev_hidden
    from .store import MismatchStore
    from .tasks import load_problems

    paths = Paths(cfg)
    entry = release_entry(cfg, args.key)
    pc = pair_config(cfg, entry["pair"])
    name = args.name or f"release-{args.key}"
    out_dir = paths.store(name)
    if (out_dir / "mismatches.jsonl").exists() and not args.force:
        logger.info("store %s already exists (use --force to rebuild)", out_dir)
        store = MismatchStore(out_dir)
    else:
        source = Path(args.path) if args.path else paths.release / entry["file"]
        pair = _pair(cfg, entry["pair"], models=False)
        task = _task(cfg, entry["task"], shots=entry["shots"])
        problems = {p.id: p for p in load_problems(paths.data, entry["task"], entry["split"])}
        header = pair.tokenizer(pc["assistant_header_text"], add_special_tokens=False)["input_ids"]

        def prompt_ids(pid: int) -> List[int]:
            return task.prompt_ids(pair, problems[pid]) if pid in problems else []

        logger.info("loading %s", source)
        records = load_release_file(source, allow_pickle=args.allow_pickle)
        store = convert_release(
            records,
            out_dir,
            pc["draft"],
            pc["target"],
            meta={"release_key": args.key, "pair": entry["pair"], "task": entry["task"], "shots": entry["shots"], "split": entry["split"],
                  "file": entry["file"], "code": git_revision(),
                  "target_repetition_penalty": float(pc.get("target_repetition_penalty", 1.0))},
            prompt_ids_fn=prompt_ids,
            assistant_header=header,
            limit=args.limit,
        )
    if not args.no_signals and not store.has_column("kl_pq"):
        check = signals_from_prev_hidden(
            store, load_unembedding(pc["draft"]), load_unembedding(pc["target"]), device=args.device,
            target_repetition_penalty=float(store.meta().get("target_repetition_penalty", 1.0)),
        )
        meta = store.meta()
        meta["signal_check"] = check
        write_json(store.path / "meta.json", meta)
        if min(check["target_argmax_match"], check["draft_argmax_match"]) < RELEASE_ARGMAX_FLOOR:
            print("WARNING: the stored hidden states do not reproduce the stored tokens through the output heads "
                  f"({check}). The signals of this store cannot be trusted; see HANDOFF.md, 'release checks'.")
    summary = store.summary()
    summary["meta"] = store.meta()
    write_json(paths.results / f"store-{name}.json", summary)
    print(summary)
    return 0


def cmd_precision(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """Precision in which a store's hidden states were computed, from their bit patterns.
    Reads 2,000 rows: seconds, safe on a login node."""
    from .release import stored_precision
    from .store import MismatchStore

    store = MismatchStore(Paths(cfg).store(args.store))
    report = {key: stored_precision(store.hidden(key)) for key in ("dd", "dt", "prev_d", "prev_t")}
    for key, r in report.items():
        print(f"{key:7s} {r['precision']:9s}  values exact in bfloat16: {r['share_bfloat16_values']:.4f}   in float16: {r['share_float16_values']:.4f}")
    verdicts = {r["precision"] for r in report.values()}
    print(f"\nhidden states of {args.store}: {verdicts.pop() if len(verdicts) == 1 else 'mixed: ' + str(sorted(verdicts))}")
    write_json(Paths(cfg).results / f"precision-{args.store}.json", report)
    return 0


def cmd_verify_release(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """Do OUR hidden states match the published ones? Tells which precision the release used
    and whether a judge trained on the release can read hidden states computed by our loop."""
    import torch

    from .classifier import LinearHead
    from .store import MismatchStore
    from .tasks import load_problems

    paths = Paths(cfg)
    entry = release_entry(cfg, args.key)
    store = MismatchStore(paths.store(args.store or f"release-{args.key}"))
    pair = _pair(cfg, entry["pair"], args.dtype)
    task = _task(cfg, entry["task"], shots=entry["shots"])
    problems = {p.id: p for p in load_problems(paths.data, entry["task"], entry["split"])}
    head = LinearHead.load(paths.head(args.head)) if args.head else None
    by_problem: Dict[int, List[Dict[str, Any]]] = {}
    for m in store.mismatches():
        by_problem.setdefault(int(m["id"]), []).append(m)
    final = {int(p["id"]): p for p in store.problems()}
    arrays = {k: store.hidden(k) for k in ("dd", "dt", "prev_d", "prev_t")}
    stats: Dict[str, List[float]] = {f"{k}_{m}": [] for k in arrays for m in ("rel_err", "cos")}
    target_ok = draft_ok = n = 0
    proba_diff: List[float] = []
    prompt_ok = 0
    ids = [i for i in sorted(by_problem) if i in problems][: args.n]

    def compare(key: str, ours: torch.Tensor, row: int) -> None:
        ref = torch.from_numpy(np.asarray(arrays[key][row])).double()
        mine = ours.double().cpu()
        stats[f"{key}_rel_err"].append(float((mine - ref).norm() / ref.norm().clamp_min(1e-12)))
        stats[f"{key}_cos"].append(float(torch.nn.functional.cosine_similarity(mine, ref, dim=0)))

    for pid in ids:
        prompt = task.prompt_ids(pair, problems[pid])
        prompt_ok += int(len(prompt) == final[pid]["n_prompt"])
        seq = prompt + [int(t) for t in final[pid]["final_tokens"]]
        for m in by_problem[pid]:
            k = len(prompt) + int(m["pos"])
            pair.target.sync(seq[: k - 1])
            t1 = pair.target.extend([seq[k - 1]])
            t2 = pair.target.extend([int(m["draft_tok"])])
            pair.draft.sync(seq[: k - 1])
            d1 = pair.draft.extend([seq[k - 1]])
            d2 = pair.draft.extend([int(m["draft_tok"])])
            row = int(m["row"])
            compare("prev_t", t1.hidden[0], row)
            compare("dt", t2.hidden[0], row)
            compare("prev_d", d1.hidden[0], row)
            compare("dd", d2.hidden[0], row)
            target_ok += int(int(t1.logits[0].argmax()) == int(m["target_tok"]))
            draft_ok += int(int(d1.logits[0].argmax()) == int(m["draft_tok"]))
            n += 1
            if head is not None:
                ours = float(head.proba_torch(d2.hidden[:1], t2.hidden[:1])[0])
                theirs = float(head.proba(store.features(head.features, rows=np.array([row])))[0])
                proba_diff.append(abs(ours - theirs))
    report: Dict[str, Any] = {
        "key": args.key,
        "dtype": pair.dtype,
        "target_repetition_penalty": pair.target_repetition_penalty,
        "problems": len(ids),
        "prompt_length_match": prompt_ok,
        "mismatches": n,
        "target_argmax_match": target_ok / max(1, n),
        "draft_argmax_match": draft_ok / max(1, n),
    }
    for key, values in stats.items():
        if values:
            report[key] = {"median": float(np.median(values)), "p95": float(np.quantile(values, 0.95)), "max": float(np.max(values)), "min": float(np.min(values))}
    if proba_diff:
        report["head_probability_abs_diff"] = {"median": float(np.median(proba_diff)), "p95": float(np.quantile(proba_diff, 0.95)), "max": float(np.max(proba_diff))}
    out = paths.results / f"verify-release-{args.key}-{pair.dtype}.json"
    write_json(out, report)
    print(report)
    worst = max((report[f"{k}_rel_err"]["median"] for k in arrays if f"{k}_rel_err" in report), default=float("nan"))
    print(f"\nVERIFY {args.key} in {pair.dtype}: median relative error of hidden states up to {worst:.2e}; "
          f"stored target token = our target's choice for {report['target_argmax_match']:.1%} of mismatches. "
          f"The precision of the release is read from its bits: python -m judge_audit precision --store {store.path.name}. "
          f"Report: {out}")
    return 0


# --------------------------------------------------------------------------------------
# search
# --------------------------------------------------------------------------------------


def cmd_mine(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .search import SearchConfig, label_search
    from .store import SearchShardWriter

    paths = Paths(cfg)
    pair = _pair(cfg, args.pair, args.dtype)
    task = _task(cfg, args.task, args.shots, args.answer_mode)
    problems = _problems(cfg, paths, task, args.split, pair, limit=args.limit)
    gamma = args.gamma or cfg["decoding"]["gamma"]
    bonus = cfg["decoding"]["bonus"] if args.bonus is None else args.bonus
    max_new = args.max_new_tokens or task.max_new_tokens
    scfg = SearchConfig.autojudge_compatible(max_new) if args.autojudge_compat else SearchConfig(gamma=gamma, bonus=bonus, max_new_tokens=max_new)
    name = _search_name(args, task, scfg.bonus, scfg.gamma)
    shard_dir = ensure_dir(paths.shards(name))
    spec = task.spec()
    run = {
        "name": name, "pair": args.pair, "task": task.name, "shots": task.shots, "split": args.split,
        "dtype": pair.dtype, "answer_spec": spec.name, "limit": args.limit,
        "search": {"gamma": scfg.gamma, "bonus": scfg.bonus, "max_new_tokens": scfg.max_new_tokens,
                   "stop_after_eos_proposal": scfg.stop_after_eos_proposal},
        "n_problems": len(problems),
    }
    run_file = shard_dir / "run.json"
    if run_file.exists():
        previous = read_json(run_file)
        # A run started on the first N problems can be extended to more of them (the problems
        # already searched are skipped). Nothing else may change under one name.
        different = sorted(k for k in run if k not in ("limit", "n_problems") and previous.get(k) != run[k])
        if different:
            raise SystemExit(f"{shard_dir} holds a search run with other settings ({different}). Use another --name.")
        if run["n_problems"] > int(previous.get("n_problems") or 0):
            write_json(run_file, {**previous, "limit": run["limit"], "n_problems": run["n_problems"]})
    else:
        write_json(run_file, {**run, "code": git_revision()})

    writer = SearchShardWriter(shard_dir, args.shard, args.num_shards, flush_every=args.flush_every)
    deadline = _budget(args)
    todo = [problems[i] for i in shard_indices(len(problems), args.shard, args.num_shards) if problems[i].id not in writer]
    logger.info("search %s: shard %d/%d, %d problems to do", name, args.shard, args.num_shards, len(todo))
    t0, done = time.time(), 0
    for problem in todo:
        if deadline.expired():
            break
        result = label_search(pair.draft, pair.target, pair.tokenizer, task.prompt_ids(pair, problem), spec, scfg, problem.id)
        result["gold"] = problem.gold
        for which in ("target", "final", "draft"):
            result[f"{which}_correct"] = bool(task.correct(result[f"{which}_answer"], problem))
        writer.add(result)
        done += 1
        if done % 5 == 0 or done == len(todo):
            rate = (time.time() - t0) / done
            logger.info("%d/%d problems, %.1f s per problem, about %.1f h left", done, len(todo), rate, rate * (len(todo) - done) / 3600)
    writer.close()
    remaining = len(todo) - done
    print(f"search {name} shard {args.shard}/{args.num_shards}: {done} done, {remaining} remaining")
    return EXIT_UNFINISHED if remaining else 0


def cmd_merge(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .metrics import oracle_summary
    from .store import merge_shards

    paths = Paths(cfg)
    shard_dir = paths.shards(args.name)
    run = read_json(shard_dir / "run.json")
    out_name = args.store or args.name
    expected = run.get("n_problems")
    if args.limit is not None and expected is not None:
        expected = min(int(expected), args.limit)
    store = merge_shards(shard_dir, paths.store(out_name), meta={**run, "source": "search", "search_name": args.name,
                                                                 "first_problems": args.limit}, max_problems=args.limit)
    summary = store.summary()
    summary["oracle"] = oracle_summary(store.problems())
    summary["expected_problems"] = expected
    summary["complete"] = summary["n_problems"] == expected
    for key in ("target_correct", "final_correct", "draft_correct"):
        values = [p[key] for p in store.problems() if key in p]
        if values:
            summary[f"accuracy_{key.split('_')[0]}"] = float(np.mean(values))
    from .answers import INVALID_GSM8K, INVALID_MATH

    answers = [p.get("target_answer") for p in store.problems()]
    summary["target_answers_not_extracted"] = float(np.mean([a in (INVALID_GSM8K, INVALID_MATH, None) for a in answers])) if answers else float("nan")
    argmax_ok = store.column("target_argmax_ok", dtype=np.float64)
    summary["target_argmax_ok"] = float(np.nanmean(argmax_ok)) if len(argmax_ok) else float("nan")
    write_json(paths.results / f"store-{out_name}.json", summary)
    if summary["oracle"].get("n"):
        from .plots import plot_costs

        plot_costs(summary["oracle"], paths.results / f"costs-{out_name}",
                   subtitle=f"{run['pair']}, {run['task']}, {summary['oracle']['n']} problems, blocks of {run['search']['gamma']} drafted tokens")
    print(summary)
    if not summary["complete"]:
        print(f"WARNING: {summary['n_problems']} problems merged, {expected} expected: some shards are unfinished.")
    return 0


def cmd_agreement(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .metrics import label_agreement
    from .store import MismatchStore

    paths = Paths(cfg)
    a, b = MismatchStore(paths.store(args.a)), MismatchStore(paths.store(args.b))
    report = label_agreement(a.mismatches(), b.mismatches())
    report.update({"first": args.a, "second": args.b})
    write_json(paths.results / f"agreement-{args.a}--{args.b}.json", report)
    print(report)
    return 0


# --------------------------------------------------------------------------------------
# judges
# --------------------------------------------------------------------------------------


def cmd_train_head(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .classifier import out_of_fold_scores, train_head
    from .ranking import auroc
    from .store import MismatchStore

    paths = Paths(cfg)
    store = MismatchStore(paths.store(args.store))
    y, groups = store.labels(), store.groups()
    rows = None
    if args.max_rows and args.max_rows < len(y):
        rows = np.sort(np.random.default_rng(0).choice(len(y), size=args.max_rows, replace=False))
        y, groups = y[rows], groups[rows]
    logger.info("loading %s features of %d mismatches", args.features, len(y))
    X = store.features(args.features, rows=rows)
    grid = [float(c) for c in args.c_grid.split(",")] if args.c_grid else None
    head, report = train_head(X, y, groups, features=args.features, name=args.name, c_grid=grid,
                              val_fraction=args.val_fraction, seed=args.seed, max_iter=args.max_iter)
    head.meta.update({"store": args.store, "code": git_revision()})
    head.save(paths.head(args.name))
    if rows is None and args.folds > 1:
        oof = out_of_fold_scores(X, y, groups, C=report["best_C"], n_splits=args.folds, max_iter=args.max_iter)
        out = paths.scores(args.store, f"{args.name}.oof")
        ensure_dir(out.parent)
        from .io_utils import atomic_save_npy

        atomic_save_npy(out, oof)
        report["auroc_out_of_fold"] = auroc(y, oof)
        report["out_of_fold_scores"] = str(out)
    report.update({"head": str(paths.head(args.name)), "store": args.store, "features": args.features, "thresholds": head.thresholds})
    write_json(paths.results / f"head-{args.name}.json", report)
    print({k: report[k] for k in ("best_C", "auroc_val", "n_train", "n_val", "share_important", "thresholds") if k in report},
          "out-of-fold AUROC:", report.get("auroc_out_of_fold"))
    return 0


def cmd_import_head(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .classifier import load_sklearn_head
    from .release import HIDDEN_SIZES

    paths = Paths(cfg)
    pc = pair_config(cfg, args.pair)
    head = load_sklearn_head(args.path, name=args.name, features=args.features,
                             dims=(HIDDEN_SIZES[pc["draft"]], HIDDEN_SIZES[pc["target"]]))
    head.save(paths.head(args.name))
    print(f"imported {args.name}: {head.n_features} features ({head.features}), thresholds {head.thresholds} -> {paths.head(args.name)}")
    return 0


def _apply_head(store: Any, head: Any, chunk: int = 20000) -> np.ndarray:
    out = np.zeros(len(store), dtype=np.float64)
    for start in range(0, len(store), chunk):
        rows = np.arange(start, min(len(store), start + chunk))
        out[rows] = head.proba(store.features(head.features, rows=rows))
    return out


def cmd_rank(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .classifier import LinearHead, out_of_fold_scores
    from .plots import plot_roc, plot_signal_ranking
    from .ranking import format_table, rank_signals, roc_curve_points
    from .signals import RISK_SIGN, SIGNAL_NAMES
    from .store import MismatchStore

    paths = Paths(cfg)
    store = MismatchStore(paths.store(args.store))
    y, groups = store.labels(), store.groups()
    risks: Dict[str, np.ndarray] = {}
    labels = dict(SIGNAL_LABELS)
    trained: List[str] = []
    for name in SIGNAL_NAMES:
        if store.has_column(name):
            risks[name] = RISK_SIGN[name] * store.column(name)
    risks["random"] = np.random.default_rng(0).random(len(y))

    for name in filter(None, (args.oof or "").split(",")):
        key = f"{name}:held-out"
        risks[key] = np.load(paths.scores(args.store, f"{name}.oof"))
        labels[key] = f"{name} judge, trained here, held-out problems"
        trained.append(key)
    for name in filter(None, (args.apply or "").split(",")):
        head = LinearHead.load(paths.head(name))
        key = f"{name}:applied"
        risks[key] = _apply_head(store, head)
        labels[key] = f"{name} judge, trained elsewhere, applied as is"
        trained.append(key)

    # do the free signals, combined by a tiny trained model, reach the judge on hidden states?
    combo = [n for n in ("kl_pq", "kl_qp", "ent_p_norm", "ent_p_top3", "p_max", "logp_margin", "ent_q", "q_draft_tok") if n in risks]
    if len(combo) >= 2 and not args.no_combined:
        Xs = np.column_stack([store.column(n) for n in combo] + [np.log1p(store.column("rank_draft"))])
        if np.isfinite(Xs).all():
            risks["signals:combined"] = out_of_fold_scores(Xs, y, groups, C=1.0, n_splits=5, max_iter=1000)
            labels["signals:combined"] = "free signals combined by a logistic regression, held-out"
            trained.append("signals:combined")

    reference = trained[0] if trained else None
    rows = rank_signals(risks, y, groups, reference=reference, recall=args.recall, n_boot=args.n_boot)
    meta = store.meta()
    out = paths.results / f"rank-{args.store}"
    write_json(out.with_suffix(".json"), {"store": store.summary(), "meta": meta, "reference": reference, "recall": args.recall, "rows": rows})
    header = (
        f"# Which signal knows that a mismatch is harmful? Store `{args.store}`\n\n"
        f"{len(y)} labelled mismatches from {len(np.unique(groups))} problems, {y.mean():.1%} important.\n"
        f"Risk orientation: the one assumed by the method that uses the signal; AUROC below 0.5 means the "
        f"opposite orientation works better.\n\n"
    )
    from .io_utils import atomic_write_text

    atomic_write_text(out.with_suffix(".md"), header + format_table([{**r, "signal": labels.get(r["signal"], r["signal"])} for r in rows], args.recall))
    subtitle = f"{len(y):,} labelled mismatches, {len(np.unique(groups)):,} problems, {y.mean():.0%} harmful; intervals: bootstrap over problems"
    shown = [r for r in rows if r["signal"] != "random"]
    plot_signal_ranking(shown, out, trained=trained, labels=labels, recall=args.recall, subtitle=subtitle)
    top = [r["signal"] for r in rows if r["signal"] in trained][:3] + [n for n in ("kl_pq", "ent_p_top3", "p_draft_tok", "logp_margin") if n in risks]
    curves = {n: roc_curve_points(y[np.isfinite(risks[n])], risks[n][np.isfinite(risks[n])]) for n in top[:8]}
    plot_roc(curves, paths.results / f"roc-{args.store}", aurocs={r["signal"]: r["auroc"] for r in rows},
             labels={k: v.split("  [")[0].split(" (low")[0] for k, v in labels.items()})
    print(format_table([{**r, "signal": labels.get(r["signal"], r["signal"])} for r in rows], args.recall))
    return 0


# --------------------------------------------------------------------------------------
# decoding
# --------------------------------------------------------------------------------------


def _build_rules(args: argparse.Namespace, cfg: Dict[str, Any], paths: Paths) -> List[Any]:
    """(tag, rule or None) pairs; None stands for the target alone."""
    from .classifier import LinearHead
    from .rules import ClassifierRule, OracleLabelRule, make_rule
    from .store import MismatchStore

    out: List[Any] = []
    specs: List[str] = list(args.rule or [])
    if args.grid:
        specs += list(cfg["grids"][args.grid])
    for spec in specs:
        if spec == "target":
            out.append(("target", None))
        else:
            rule = make_rule(spec)
            out.append((rule.tag, rule))
    if args.head:
        head = LinearHead.load(paths.head(args.head))
        thresholds: List[float] = [float(t) for t in (args.thresholds or "").split(",") if t]
        thresholds += [head.threshold(k) for k in (args.threshold_keys or "").split(",") if k]
        if not thresholds:
            raise SystemExit("--head needs --thresholds and/or --threshold-keys (e.g. recall_0.9)")
        for thr in thresholds:
            rule = ClassifierRule(head, thr, conf=args.conf, name=args.head)
            out.append((f"{args.head}_thr{thr:.4g}" + (f"_conf{args.conf:g}" if args.conf is not None else ""), rule))
    if args.oracle_store:
        store = MismatchStore(paths.store(args.oracle_store))
        out.append((f"oracle_{args.oracle_store}", OracleLabelRule(store.label_tables())))
    if not out:
        raise SystemExit("nothing to decode: give --rule, --grid, --head or --oracle-store")
    return out


def cmd_decode(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .decoding import greedy_generate, speculative_decode

    paths = Paths(cfg)
    rules = _build_rules(args, cfg, paths)
    pair = _pair(cfg, args.pair, args.dtype)
    task = _task(cfg, args.task, args.shots, args.answer_mode)
    problems = _problems(cfg, paths, task, args.split, pair, limit=args.limit)
    spec = task.spec()
    gamma = args.gamma or cfg["decoding"]["gamma"]
    bonus = cfg["decoding"]["bonus"] if args.bonus is None else args.bonus
    max_new = args.max_new_tokens or task.max_new_tokens
    deadline = _budget(args)
    # every run of one (pair, task, split) directory must share the settings that change answers and costs
    base_dir = ensure_dir(paths.sub("decode", args.pair, f"{_task_tag(task)}-{args.split}"))
    settings = {"dtype": pair.dtype, "gamma": gamma, "bonus": bonus, "max_new_tokens": max_new, "answer_spec": spec.name}
    run_file = base_dir / "run.json"
    if run_file.exists():
        previous = read_json(run_file)
        different = {k: (previous.get(k), v) for k, v in settings.items() if previous.get(k) != v}
        if different:
            raise SystemExit(f"{base_dir} holds decoding logs made with other settings {different} (stored, requested). "
                             "Move that directory away, or use the same settings.")
        if len(problems) > int(previous.get("n_problems", 0)):
            write_json(run_file, {**previous, "n_problems": len(problems)})
    else:
        write_json(run_file, {**settings, "n_problems": len(problems), "pair": args.pair, "task": task.name,
                              "shots": task.shots, "split": args.split, "code": git_revision()})
    mine = [problems[i] for i in shard_indices(len(problems), args.shard, args.num_shards)]
    remaining_total = 0
    for tag, rule in rules:
        out_dir = paths.decode(args.pair, _task_tag(task), args.split, tag)
        shard = JsonlShard(out_dir / f"part-s{args.shard:03d}of{args.num_shards:03d}.jsonl")
        todo = [p for p in mine if p.id not in shard]
        logger.info("decode %s: %d problems to do (%d already done)", tag, len(todo), len(mine) - len(todo))
        done = 0
        for problem in todo:
            if deadline.expired():
                break
            prompt = task.prompt_ids(pair, problem)
            if rule is None:
                t0 = time.time()
                tokens = greedy_generate(pair.target, prompt, max_new)
                row: Dict[str, Any] = {"target_passes": len(tokens), "draft_calls": 0, "proposed": 0, "n_relaxed": 0,
                                       "n_rejected": 0, "rounds": [], "mismatches": [], "seconds": time.time() - t0,
                                       "stop": "eos" if tokens and tokens[-1] in pair.target.eos_ids else "max_new_tokens"}
            else:
                res = speculative_decode(pair.draft, pair.target, prompt, rule, gamma=gamma, max_new_tokens=max_new,
                                         bonus=bonus, problem_id=problem.id)
                tokens = res.tokens
                row = {"target_passes": res.target_passes, "draft_calls": res.draft_calls, "proposed": res.proposed,
                       "n_relaxed": res.n_relaxed, "n_rejected": res.n_rejected, "rounds": res.rounds,
                       "mismatches": res.mismatches, "seconds": res.seconds, "stop": res.stop}
            answer = spec.extract(_text(pair, tokens))
            row.update({"id": problem.id, "tag": tag, "rule": rule.describe() if rule is not None else {"kind": "target"},
                        "answer": answer, "correct": bool(task.correct(answer, problem)), "gold": problem.gold,
                        "n_tokens": len(tokens), "tokens": tokens, "gamma": gamma, "bonus": bonus, "dtype": pair.dtype})
            shard.write(row)
            done += 1
        shard.close()
        remaining_total += len(todo) - done
        if hasattr(rule, "misses") and (rule.misses or rule.hits):
            logger.info("oracle rule: %d labelled mismatches used, %d mismatches without a label (rejected)", rule.hits, rule.misses)
    print(f"decode shard {args.shard}/{args.num_shards}: {remaining_total} answers remaining over {len(rules)} rule settings")
    return EXIT_UNFINISHED if remaining_total else 0


def _rule_family(row: Dict[str, Any]) -> str:
    kind = row.get("rule", {}).get("kind", "other")
    return kind if kind in ("topk", "entropy", "fly", "judi", "margin", "exact", "target", "oracle") else (
        "selfjudge" if "self" in kind.lower() else "autojudge")


def cmd_summarize(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    from .io_utils import atomic_write_text
    from .metrics import bootstrap_run_metrics, oracle_summary, run_metrics
    from .plots import plot_fidelity_vs_cost
    from .store import MismatchStore

    paths = Paths(cfg)
    task = _task(cfg, args.task, args.shots)
    base_dir = paths.sub("decode", args.pair, f"{_task_tag(task)}-{args.split}")
    if not base_dir.exists():
        raise SystemExit(f"no decoding logs under {base_dir}")
    runs = {d.name: [r for f in sorted(d.glob("part-*.jsonl")) for r in read_jsonl(f)] for d in sorted(base_dir.iterdir()) if d.is_dir()}
    if "target" not in runs:
        raise SystemExit("the baseline is missing: decode with --rule target first")
    baseline = runs["target"]
    reference = runs.get("exact")
    equiv = task.spec(args.answer_mode).equiv
    rows: List[Dict[str, Any]] = []
    for tag, run in runs.items():
        if not run:
            continue
        m = run_metrics(run, baseline, equiv, reference_cost=reference)
        ci = bootstrap_run_metrics(run, baseline, equiv, reference_cost=reference, n_boot=args.n_boot)
        rows.append({"tag": tag, "family": _rule_family(run[0]), "rule": run[0].get("rule"), **m,
                     "flip_ci": ci["flip"], "saved_ci": ci["saved"], "accuracy_ci": ci["accuracy"],
                     "complete": m["n"] == len(baseline)})
    noise = next((r["flip"] for r in rows if r["tag"] == "exact"), None)
    oracle_point = None
    oracle_info = None
    for r in rows:
        if r["family"] == "oracle":
            oracle_point = {"saved": r["saved"], "flip": r["flip"]}
    if args.oracle_store:
        oracle_info = oracle_summary(MismatchStore(paths.store(args.oracle_store)).problems())
        if oracle_point is None and oracle_info.get("n"):
            oracle_point = {"saved": oracle_info["saved_oracle_vs_exact"], "flip": 1.0 - oracle_info["share_final_equivalent"]}
    curves: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        if r["family"] not in ("exact", "target", "oracle"):
            curves.setdefault(r["family"], []).append(r)
    name = f"summary-{args.pair}-{_task_tag(task)}-{args.split}"
    write_json(paths.results / f"{name}.json", {"rows": rows, "noise_floor": noise, "oracle": oracle_info, "equivalence": task.spec(args.answer_mode).name})
    lines = [
        f"# Answer-level audit: {args.pair}, {_task_tag(task)}, {args.split}\n",
        f"Baseline: the target alone ({len(baseline)} problems, accuracy {np.mean([b['correct'] for b in baseline]):.1%}). "
        f"Cost reference for 'saved': {'the exact rule' if reference else 'the target alone'}. Equivalence: {task.spec(args.answer_mode).name}.\n",
        "| run | n | flips | right->wrong | wrong->right | wrong->wrong | accuracy | passes/answer | saved | length x | tokens/pass | relaxed/answer |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda r: (r["family"], r["saved"])):
        lines.append(
            f"| {r['tag']} | {r['n']} | {r['flip']:.2%} | {r['right_to_wrong']:.2%} | {r['wrong_to_right']:.2%} | {r['wrong_to_wrong']:.2%} | "
            f"{r['accuracy']:.2%} | {r['cost']:.1f} | {r['saved']:.1%} | {r['length_inflation']:.3f} | {r['tokens_per_pass']:.2f} | {r['relaxed_per_answer']:.2f} |"
        )
    atomic_write_text(paths.results / f"{name}.md", "\n".join(lines) + "\n")
    if curves or oracle_point:
        plot_fidelity_vs_cost(curves, paths.results / name, noise_floor=noise, oracle=oracle_point,
                              subtitle=f"{args.pair}, {_task_tag(task)}, {len(baseline)} problems; bars: 95% bootstrap intervals")
    print("\n".join(lines))
    return 0


# --------------------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------------------


def cmd_selftest(args: argparse.Namespace, cfg: Dict[str, Any]) -> int:
    """The whole pipeline on toy models. Needs torch, numpy, scipy, scikit-learn, matplotlib."""
    keep = args.keep
    tmp = Path(keep) if keep else Path(tempfile.mkdtemp(prefix="judge-audit-selftest-"))
    cfg = dict(cfg)
    cfg["home"] = str(tmp)
    parser = build_parser()

    def run(*argv: str, expect: int = 0) -> None:
        ns = parser.parse_args(list(argv))
        code = ns.func(ns, cfg)
        if code != expect:
            raise SystemExit(f"selftest: `{' '.join(argv)}` returned {code}, expected {expect}")

    common = ["--pair", "toy", "--task", "toy", "--split", "test"]
    # the search, in two shards, the first one interrupted by its time budget then resumed
    run("mine", *common, "--shard", "0", "--num-shards", "2", "--name", "toy-search", "--flush-every", "4", "--time-budget-h", "0", expect=EXIT_UNFINISHED)
    run("mine", *common, "--shard", "0", "--num-shards", "2", "--name", "toy-search", "--flush-every", "4")
    run("mine", *common, "--shard", "1", "--num-shards", "2", "--name", "toy-search", "--flush-every", "7")
    run("merge", "--name", "toy-search")
    # a search started on the first problems, merged as its own store, then extended to all of them
    run("mine", *common, "--name", "toy-grow", "--limit", "25")
    run("merge", "--name", "toy-grow", "--store", "toy-grow-n25", "--limit", "25")
    run("mine", *common, "--name", "toy-grow", "--shard", "0", "--num-shards", "3")
    run("mine", *common, "--name", "toy-grow", "--shard", "1", "--num-shards", "3")
    run("mine", *common, "--name", "toy-grow", "--shard", "2", "--num-shards", "3")
    run("merge", "--name", "toy-grow", "--store", "toy-grow-n25", "--limit", "25")  # again: must still be the first 25
    run("merge", "--name", "toy-grow")
    run("mine", *common, "--name", "toy-aj", "--autojudge-compat", "--limit", "20")
    run("merge", "--name", "toy-aj")
    run("agreement", "--a", "toy-search", "--b", "toy-aj")
    run("train-head", "--store", "toy-search", "--features", "DD-DT", "--name", "toy-head", "--c-grid", "0.01,1", "--folds", "3")
    run("rank", "--store", "toy-search", "--oof", "toy-head", "--apply", "toy-head", "--n-boot", "20")
    run("decode", *common, "--rule", "target", "--rule", "exact", "--rule", "topk:k=2", "--rule", "topk:k=4", "--rule", "judi:tau=0.5",
        "--rule", "fly:theta=0.0,win_len=3", "--rule", "entropy:theta=0.3", "--head", "toy-head", "--thresholds", "0.3,0.6",
        "--oracle-store", "toy-search", "--shard", "0", "--num-shards", "1")
    run("summarize", *common, "--oracle-store", "toy-search", "--n-boot", "50")
    run("info")
    run("progress")

    # checks on what the pipeline wrote
    from .config import Paths
    from .store import MismatchStore

    paths = Paths(cfg)
    store = MismatchStore(paths.store("toy-search"))
    summary = read_json(paths.results / "summary-toy-toy-0shot-test.json")
    by_tag = {r["tag"]: r for r in summary["rows"]}
    problems = store.problems()
    assert len(problems) == 60 and store.summary()["n_mismatches"] > 50, store.summary()
    assert by_tag["exact"]["flip"] == 0.0, "the exact rule must reproduce the target on toy models"
    assert by_tag["oracle_toy-search"]["flip"] == 0.0, "the oracle keeps the target's answer by construction"
    oracle_cost = float(np.mean([p["passes_oracle"] for p in problems]))
    assert abs(by_tag["oracle_toy-search"]["cost"] - oracle_cost) < 1e-9, "replaying the oracle must cost what the search counted"
    exact_cost = float(np.mean([p["passes_exact"] for p in problems]))
    assert abs(by_tag["exact"]["cost"] - exact_cost) < 1e-9, "the exact rule's cost must match the search's bookkeeping"
    assert by_tag["topk_k4"]["relaxed_per_answer"] >= by_tag["topk_k2"]["relaxed_per_answer"]
    first, grown = MismatchStore(paths.store("toy-grow-n25")), MismatchStore(paths.store("toy-grow"))
    assert [p["id"] for p in first.problems()] == list(range(25)) and len(grown.problems()) == 60
    assert grown.labels().tolist() == store.labels().tolist(), "a search extended in steps must equal a search run at once"
    assert read_json(paths.results / "store-toy-grow-n25.json")["complete"] and read_json(paths.results / "store-toy-grow.json")["complete"]
    for file in ("rank-toy-search.md", "rank-toy-search.png", "roc-toy-search.png", "costs-toy-search.png",
                 "summary-toy-toy-0shot-test.png", "head-toy-head.json", "agreement-toy-search--toy-aj.json"):
        assert (paths.results / file).exists(), f"missing {file}"
    print(f"\nSELFTEST PASSED  (outputs in {tmp})")
    if not keep:
        import shutil

        shutil.rmtree(tmp, ignore_errors=True)
    return 0


# --------------------------------------------------------------------------------------
# argument parser
# --------------------------------------------------------------------------------------


def _add_run_options(p: argparse.ArgumentParser, shards: bool = True) -> None:
    p.add_argument("--pair", default="llama", help="model pair of the configuration, or 'toy'")
    p.add_argument("--task", default="gsm8k")
    p.add_argument("--split", default="test")
    p.add_argument("--shots", type=int, default=None, help="override the task's number of few-shot examples (0 or 8)")
    p.add_argument("--dtype", default=None, choices=["float32", "bfloat16", "float16"], help="override the pair's precision")
    p.add_argument("--limit", type=int, default=None, help="only the first N problems")
    p.add_argument("--max-new-tokens", type=int, default=None)
    p.add_argument("--answer-mode", default=None, help="gsm8k: lm_eval | numeric | lenient; math: sympy | string")
    if shards:
        p.add_argument("--shard", type=int, default=0)
        p.add_argument("--num-shards", type=int, default=1)
        p.add_argument("--time-budget-h", type=float, default=None, help="stop cleanly after this many hours (exit code 75)")
        p.add_argument("--gamma", type=int, default=None)
        bonus = p.add_mutually_exclusive_group()
        bonus.add_argument("--bonus", dest="bonus", action="store_true", default=None)
        bonus.add_argument("--no-bonus", dest="bonus", action="store_false")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="judge_audit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=None, help="YAML configuration (default: configs/default.yaml or $JA_CONFIG)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("info"); p.set_defaults(func=cmd_info)
    p = sub.add_parser("progress"); p.set_defaults(func=cmd_progress)
    p = sub.add_parser("precision"); p.add_argument("--store", required=True); p.set_defaults(func=cmd_precision)
    p = sub.add_parser("selftest"); p.add_argument("--keep", default=None, help="write the outputs here and keep them"); p.set_defaults(func=cmd_selftest)

    p = sub.add_parser("download")
    p.add_argument("--what", nargs="+", default=["all"], choices=["all", "data", "models", "release"])
    p.add_argument("--pair", nargs="+", default=["llama"])
    p.add_argument("--release", nargs="+", default=["llama-gsm8k-0shot"])
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("smoke")
    _add_run_options(p, shards=False)
    p.add_argument("--n", type=int, default=5)
    p.add_argument("--search", type=int, default=1, help="also run the label search on this many problems")
    p.set_defaults(func=cmd_smoke)

    p = sub.add_parser("convert-release")
    p.add_argument("--key", default="llama-gsm8k-0shot")
    p.add_argument("--path", default=None, help="the .pt file, if not under <home>/release")
    p.add_argument("--name", default=None)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--device", default=None)
    p.add_argument("--no-signals", action="store_true")
    p.add_argument("--allow-pickle", action="store_true", help="fall back to full unpickling if safe loading fails (trust the file first)")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_convert_release)

    p = sub.add_parser("verify-release")
    p.add_argument("--key", default="llama-gsm8k-0shot")
    p.add_argument("--store", default=None)
    p.add_argument("--n", type=int, default=20, help="number of problems")
    p.add_argument("--dtype", default=None, choices=["float32", "bfloat16", "float16"])
    p.add_argument("--head", default=None, help="also compare this judge's output on their features and ours")
    p.set_defaults(func=cmd_verify_release)

    p = sub.add_parser("mine")
    _add_run_options(p)
    p.add_argument("--name", default=None)
    p.add_argument("--autojudge-compat", action="store_true", help="AutoJudge's exact search: every mismatch tested, stop at an end-of-sequence proposal")
    p.add_argument("--flush-every", type=int, default=2,
                   help="write the results to disk every N problems; a job killed without warning loses at most N - 1 finished problems")
    p.set_defaults(func=cmd_mine)

    p = sub.add_parser("merge")
    p.add_argument("--name", required=True, help="the search run (shards/<name>)")
    p.add_argument("--store", default=None, help="name of the store to write (default: the name of the search)")
    p.add_argument("--limit", type=int, default=None, help="keep only the first N problems of the search")
    p.set_defaults(func=cmd_merge)
    p = sub.add_parser("agreement"); p.add_argument("--a", required=True); p.add_argument("--b", required=True); p.set_defaults(func=cmd_agreement)

    p = sub.add_parser("train-head")
    p.add_argument("--store", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--features", default="DD-DT", choices=["DD-DT", "DT", "DD"])
    p.add_argument("--c-grid", default=None, help="comma-separated values of C (default: AutoJudge's grid)")
    p.add_argument("--val-fraction", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=52)
    p.add_argument("--max-iter", type=int, default=100)
    p.add_argument("--folds", type=int, default=5, help="folds for the held-out scores (0 or 1 to skip)")
    p.add_argument("--max-rows", type=int, default=None, help="train on a random subset (quick tests)")
    p.set_defaults(func=cmd_train_head)

    p = sub.add_parser("import-head")
    p.add_argument("--path", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--pair", default="llama")
    p.add_argument("--features", default=None, choices=["DD-DT", "DT", "DD"])
    p.set_defaults(func=cmd_import_head)

    p = sub.add_parser("rank")
    p.add_argument("--store", required=True)
    p.add_argument("--oof", default="", help="judges trained on this store (held-out scores), comma-separated; the first is the reference")
    p.add_argument("--apply", default="", help="judges trained elsewhere, applied as they are, comma-separated")
    p.add_argument("--recall", type=float, default=0.9)
    p.add_argument("--n-boot", type=int, default=200)
    p.add_argument("--no-combined", action="store_true")
    p.set_defaults(func=cmd_rank)

    p = sub.add_parser("decode")
    _add_run_options(p)
    p.add_argument("--rule", action="append", help="'target', 'exact', 'topk:k=4', 'judi:tau=0.3', 'fly:theta=0.3,win_len=6', 'entropy:theta=0.3' (repeatable)")
    p.add_argument("--grid", default=None, help="a list of rules from the configuration's `grids`")
    p.add_argument("--head", default=None, help="a judge from <home>/heads")
    p.add_argument("--thresholds", default=None, help="comma-separated thresholds on P(important)")
    p.add_argument("--threshold-keys", default=None, help="named thresholds stored with the judge, e.g. recall_0.9,recall_0.95")
    p.add_argument("--conf", type=float, default=None, help="target-confidence gate for the judge (JuDi's port uses 0.9)")
    p.add_argument("--oracle-store", default=None, help="replay the oracle with the labels of this store")
    p.set_defaults(func=cmd_decode)

    p = sub.add_parser("summarize")
    _add_run_options(p, shards=False)
    p.add_argument("--oracle-store", default=None)
    p.add_argument("--n-boot", type=int, default=1000)
    p.set_defaults(func=cmd_summarize)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    setup_logging()
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    return int(args.func(args, cfg) or 0)


if __name__ == "__main__":
    sys.exit(main())
