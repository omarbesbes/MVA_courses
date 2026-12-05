# Handoff: running judge-audit on Ruche

For the agent (or person) who takes over on the cluster. The code was written and tested on a
machine with **no GPU, no access to Ruche and no access to the gated Llama models**. This file
separates what is known from what is not, and gives the order in which to find out.

Read `README.md` first (what the project is, conventions) and `docs/RUCHE_FOR_AGENTS.md` (how the
cluster behaves). Then follow section 2 step by step.

## 0. Working rules

- You probably cannot reach Ruche either. Give the user commands to paste, **one per code block**,
  say what they should see, and get results back with `bash slurm/ja.sh push` (it commits tables,
  figures, the job status and log tails to `results/ruche/` and pushes the current branch).
- Never ask for, store or use a password, an SSH key or a Hugging Face token. The user runs
  `huggingface-cli login` themselves on the login node.
- Do not get the Llama weights or tokenizer from an unofficial copy.
- Third-party files stay untrusted: published `.pt` files are loaded with `weights_only=True`;
  other repositories' pickles only through `classifier.load_sklearn_head`; nothing cloned by
  `download.sh` is executed.
- After a `git pull` on the cluster, queued jobs run the new Python code (tickets keep the old
  `sbatch` line). Run `python -m pytest tests` before pushing code.
- Work on the branch `claude/clever-clarke-5xo0n1` unless the user says otherwise.

## 1. What is verified, and how

**By the test suite** (`python -m pytest tests`, 64 tests, about 20 s, no download):

- the exact rule reproduces the target token for token (toy models; tiny random Llama and Qwen2
  transformers; several γ, with and without the bonus token);
- the cached model wrapper equals one full forward pass, also after `truncate` and `sync`;
- the label search equals a literal, slow reference implementation; replaying its labels through
  the common loop gives the search's final text and the search's cost;
- the reader of AutoJudge's published format, on files built with *their* recipe (full forward
  passes, four hidden blocks per mismatch) from our search output, including ids that restart in
  every shard, a penalised target, heads of different sizes;
- a penalised model makes the same choices as `transformers`' `generate(repetition_penalty=...)`;
- answer extraction and equivalence (GSM8K as in lm-eval, MATH with sympy), prompt fingerprints,
  every rule (FLy's window against an explicit loop), classifier training and thresholds, the
  restricted unpickler (refuses a pickle that would run code), ranking, metrics, resumable files.

**On real data, on CPU:**

| Fact | How it was checked |
|---|---|
| AutoJudge's Qwen file (`qwen-2.5-0.5B_qwen_2.5-7B_gsm8k_8shots.pt`, 12 GB) loads in safe mode; 7,473 records = GSM8K train **in order**; 169,155 mismatches, 15.3% important, 22.6 per problem | full file read |
| The field `id` is **not** a problem index (234 distinct values: it restarts in every shard of their search). The position in the list is the line of the train set. | prompts rebuilt by our code equal the stored tokens for 1,500 of 1,500 records |
| Our 8-shot Qwen GSM8K prompt is theirs, token for token | same check |
| Hidden vector layout: 4 blocks, draft then target on the sequence holding the draft's token, then both on the sequence holding the target's token; `prev_hiddens` = the same one position earlier | sizes (2 × (896 + 3584)) and the check below |
| **Their Qwen target was decoded with a repetition penalty of 1.05** (section 4) | stored target token = top token of the stored hidden state for 83.2% of mismatches without the penalty, 97.8% with it; the remaining 2.2% differ by a median of 0.05 logit |
| The judge trains and ranks on real hidden states | first 1,500 problems, 33,839 mismatches: section 5 |
| Qwen2.5-0.5B and 7B have output heads of 151,936 and 152,064 rows (same tokenizer) | handled by cutting both to the common size |
| The classifier files of JuDi (AutoJudge head for Llama 1B/8B on GSM8K, 6,144 features) and SelfJudge (Llama-8B and Qwen-7B heads, target hidden state only) import through the restricted reader | `import-head` on the files |
| A real pair decodes and is searched: Qwen2.5-0.5B → 1.5B, float32, CPU. Exact rule identical to the target on 3 of 3 GSM8K problems. Search of one problem: 12 mismatches tested, 8 important; passes of the target: 125 alone, 16 with the exact rule, 13 for the oracle | `smoke --n 3 --search 1` (slow machine, hence small numbers) |
| AutoJudge's answer rule is case-sensitive: that model wrote "Therefore, the final answer is $18." and the rule extracts nothing | same run; see section 7, question 3 |

**By a dry run with stand-ins for `sbatch`, `squeue`, `scancel`** (jobs really ran, concurrently,
on toy models): the whole `all toy` chain, phase 2 starting by itself after phase 1 and extending
the search without redoing a problem; a job landing on a node whose
GPU check fails is moved and the node excluded for later jobs; three jobs ending in the same
second submit their common successor once; a search that hits its time budget submits its next
link and gives up after `JA_MAX_LINKS`; a failed job blocks only what depends on it; `stop`,
`resume`, `retry`, `status`, `logs`, `push`.

**Not verified. Treat each as a hypothesis until its step in section 2 has passed:**

1. Anything on a GPU: memory of the float32 Llama pair on an A100 40 GB (about 34.5 GiB of
   weights are expected, leaving about 4 GiB), speed, cuDNN/TF32 behaviour.
2. The Llama pair in any form. Its tokenizer is gated, so the Llama prompts were written from
   AutoJudge's source code and checked only as text. Whether they equal the released sequences
   token for token is decided by `convert-release` (step 2.6).
3. AutoJudge's two Llama files (not downloaded here: 14.5 GB and 9.9 GB). Same format expected.
4. Whether the Llama release was computed in float32 or in bfloat16 (their default argument says
   float32, their example scripts pass `auto`). `verify-release` answers (step 2.6).
5. MATH-500 with real models: the prompt is ours (the paper has none for this dataset), and
   answer extraction (`\boxed{}`) has only seen synthetic text.
6. The real Slurm: partition names, limits, `--exclude` with node names of another partition,
   whether `module` is available as expected, whether compute nodes see the Hugging Face cache.
   `all toy` is there to find out cheaply (step 2.4).
7. The time estimates of section 3. They are arithmetic, not measurements.

## 2. Validation ladder

Do not skip steps: each one is cheap and tells you whether the next, more expensive one will work.
After each step run `bash slurm/ja.sh status`; for a failed job, `bash slurm/ja.sh logs <job>`.

### 2.1 Environment (login node, 10 minutes)

```bash
bash slurm/ja.sh setup
```

Must end with a line `python 3.11.x | torch 2.7.1+cu126 | transformers 4.53.1 | ...` and
`sympy can parse LaTeX: True`. If `False`, MATH answers are compared as strings only: fix the
`antlr4-python3-runtime` version (4.11.1) before mining MATH-500.

### 2.2 Downloads (login node; about 35 GB: the two Llama models and the 14.5 GB label file)

```bash
bash slurm/ja.sh download
```

Stops with instructions if the Llama models are not accessible. Ends with the output of
`python -m judge_audit info`. Add `qwen` for the Qwen pair and its labels, `8shot` for the
8-shot Llama labels. Three judges from other papers are imported at the end (`judi-autojudge`,
`selfjudge`, `selfjudge-auto`); if their repositories moved, those lines fail and can be ignored:
`course` only uses the third-party judges that are present.

### 2.3 Tests (one small CPU job, 5 minutes)

```bash
bash slurm/ja.sh test
```

`ja-test` must end with `64 passed`, `ja-selftest` with `SELFTEST PASSED`.

### 2.4 Rehearsal of the job chain on toy models (GPU jobs of a minute each)

```bash
bash slurm/ja.sh all toy
```

This submits the real chains of both phases (GPU search jobs, CPU merge, judge and ranking, then
the extension of the search, the decoding and the summary) on toy models. It tests what could
not be tested off the cluster: the `sbatch` lines, the partitions, the GPU check on real nodes,
jobs waiting for one another. Every job must reach `done`, phase 2 after phase 1. Read one GPU
log (`bash slurm/ja.sh logs mine-toy-toy-test-n30-s0`): it must show
`gpu_check: ok (<card>, <memory>)`. If a node appears under "GPU nodes left out", that is the
mechanism working, not an error.

### 2.5 Smoke test on the real pair (one A100, about 15 minutes)

```bash
bash slurm/ja.sh smoke
```

The last lines of the log must read `SMOKE llama gsm8k-0shot float32: exact rule identical to
the target alone on 5/5 problems; target correct on N, no answer extracted on M; memory {...}`.
Check, in `results/smoke-llama-*.json`:

- `exact_identical` is true for every problem. If not, look at `exact_first_difference`: a late
  first difference on one problem is numerical noise (cached versus block passes) and defines
  the noise floor of the audit; a difference at position 0 or on every problem is a bug.
- `memory.peak_gib` is under the card's `total_gib` with a margin of 1 GiB. If the job died with
  an out-of-memory error, set `draft_dtype: bfloat16` for the pair in `configs/default.yaml`
  (the target stays in float32), or run everything with `JA_DTYPE=bfloat16`. Either way say so
  in the report: precision changes the noise floor.
- `target_answers_correct` is most of the 5 (Llama-3.1-8B solves most of GSM8K) and
  `target_answers_not_extracted` is 0 or 1. If answers are often not extracted, read the
  responses (`text_target` in the same file) before going on: either the prompt is wrong, or the
  model writes its last sentence in a form the strict rule rejects (section 7, question 3).
  Labels mined where the target's own answer is often `[invalid]` are of little use.
- `target_tok_per_s`, and under `search`: `seconds` and `n_tested` for one problem. Multiply to
  correct the estimates of section 3 before submitting the big jobs.
- under `search`: `target_argmax_ok` true (inside the search, the tokens we swap are the ones the
  target would have chosen).

### 2.6 Phase 1: what the course project needs

```bash
bash slurm/ja.sh course
```

The work is split in two phases so that what the course needs is finished before anything heavy
that only serves the larger audit touches a GPU. Phase 1, in the order the GPUs see it:

| | What | Why the course needs it | GPUs |
|---|---|---|---|
| 1a | AutoJudge's published labels (GSM8K train): store, judge, check of hidden states, ranking of the signals | the paper's object reproduced, and the main table | CPU, one 10-minute GPU job |
| 1b | their search re-run by our code on 100 training problems, compared with their labels | proof that our search is theirs | 1 |
| 1c | our search on the first 300 problems of GSM8K test: judge, ranking, oracle cost | oracle cost on GSM8K with our decoding settings | 3 |
| 1d | our search on MATH-500: judge, ranking, transfer of the GSM8K judge, oracle cost | the dataset the paper does not use | 4 |

1b and 1c start at once and take about two hours. **1d, the long one, starts only when both have
succeeded**: two small real searches prove the code on the real models before 30 to 50 GPU-hours
are spent, and their results arrive early. `status` shows the jobs of 1d as `waiting` meanwhile.

Check in this order as results arrive (`bash slurm/ja.sh push` sends them):

1. `store-release-llama-gsm8k-0shot.json`, key `meta.checks`:
   `prompt_match_by_position` must equal the number of problems (7,473 expected). **If it is 0
   and `prompt_from_header` is 7,473, our Llama prompt is not token-identical to theirs.** The
   store is still correct (labels and hidden states do not depend on it), but our own searches
   would then use a slightly different prompt from the one the judge was trained on. Stop
   (`bash slurm/ja.sh stop`), fix `tasks.llama_gsm8k_prompt` (compare with the decoded
   `current_response` of one record), and start the searches again under new names.
   `meta.signal_check`: `target_argmax_match` and `draft_argmax_match` should be above 0.95, with
   logit gaps of a few hundredths where they differ. Much lower with gaps near 1: the target was
   decoded with a processor we do not model (section 4 tells how that was found for Qwen).
2. `head-aj-llama-gsm8k-0shot.json`: `auroc_out_of_fold`. On the Qwen file it is 0.79 on 1,500
   problems (section 5); the same order is expected. A value near 0.5 means features and labels
   are misaligned.
3. `rank-release-llama-gsm8k-0shot.md` and `.png`: the main table of the course project.
4. `agreement-llama-gsm8k-0shot-train-aj100.json`: share of mismatches on which our run of their
   search gives their label. This is the validation of the reimplementation.
5. `verify-release-llama-gsm8k-0shot-float32.json`: median relative error of our hidden states
   against theirs. Around 1e-3 or less: they used float32, as we do. Around 1e-2: they used
   bfloat16; run `bash slurm/ja.sh verify llama-gsm8k-0shot aj-llama-gsm8k-0shot bfloat16` to
   confirm. `head_probability_abs_diff` says how much the judge's output moves between their
   features and ours; a median below 0.01 means a judge trained on the release can be applied to
   hidden states computed by our loop.
6. `store-llama-gsm8k-0shot-test-n300.json`, then `store-llama-math500-test.json`: `complete`
   true, `target_argmax_ok` 1.0, `target_answers_not_extracted` small, `accuracy_target`
   plausible (GSM8K: around 0.8; MATH-500: around 0.5 for an 8B model; these are orders of
   magnitude from memory, not references), and the `oracle` block (cost of the target alone, of
   the exact rule, of the oracle). Figures: `costs-*.png`.
7. `rank-llama-gsm8k-0shot-test-n300.md`, `rank-llama-math500-test.md`: the judge trained on
   GSM8K train "applied as is" (transfer) next to the judge trained on the store itself
   "held-out".

### 2.7 Phase 2: heavy work for the larger audit

```bash
bash slurm/ja.sh extra
```

Can be typed right after `course`, or later, or both at once with `bash slurm/ja.sh all`. However
it is submitted, **no job of phase 2 is given to Slurm before every job of phase 1 has
succeeded** (they show as `waiting`); a failure in phase 1 therefore holds phase 2 back until
the failed job has been retried.

| | What | GPUs |
|---|---|---|
| 2a | our search extended to all 1,319 problems of GSM8K test (the 300 of phase 1 are not redone): store `llama-gsm8k-0shot-test`, judge, ranking | 4 |
| 2b | every rule decoded on GSM8K test: target alone, exact rule, the rules of `grids.main`, the judge at four recall levels, the oracle (22 settings); then `summary-*.md` and `.png` | 4 |
| 2c | the same on MATH-500, after 2b | 4 |

In the summaries, the exact rule's flip rate is the noise floor; anything a rule claims below it
is not a result.

## 3. What it costs (estimates to correct after step 2.5)

Assumptions: Llama-3.1-8B in float32 on an A100 generates 30 to 40 tokens per second one at a
time; a GSM8K answer has 150 to 200 tokens and about 20 mismatches (22.6 in the Qwen file); each
tested mismatch costs one continuation of the rest of the answer. None of this is measured on
the Llama pair: the smoke test gives the tokens per second and the seconds for one search.

| | Run | Arithmetic | GPU-hours | Wall time, GPUs free |
|---|---|---|---|---|
| 1a | published labels: convert, judge, ranking | CPU; scaled from runs timed on a fifth of the Qwen file | 0 | 1 to 1.5 h, alongside 1b and 1c |
| 1a | check of hidden states | 20 problems | 0.2 | 10 min |
| 1b | their search, 100 training problems | about 2,000 target tokens per problem | 2 to 3 | about 2 h on 1 GPU |
| 1c | our search, 300 GSM8K test problems | same | 5 to 7 | about 2 h on 3 GPUs |
| 1d | our search, MATH-500 (longer answers, more mismatches) | about 10,000 target tokens per problem | 30 to 50 | 8 to 13 h on 4 GPUs |
| | **phase 1** | | **37 to 60** | **10 to 15 h** |
| 2a | our search, the other 1,019 GSM8K test problems | as 1c | 17 to 22 | 4 to 6 h on 4 GPUs |
| 2b | decoding, GSM8K test (22 settings × 1,319) | about 4 s per decode | about 30 | about 8 h |
| 2c | decoding, MATH-500 (22 settings × 500) | about 10 s per decode | about 30 | about 8 h |
| | **phase 2** | | **75 to 85** | **about 20 h** |

Waiting in the queue comes on top and cannot be predicted. `gpua100` allows 4 GPUs per user: jobs
beyond that wait with a per-user reason in `squeue`, which is normal. The small searches of
phase 1 ask for 6 hours instead of 24 so that they start sooner; if they need more they continue
in a second job. To use V100 cards as well: `JA_GPU_PARTITION=gpu,gpua100 JA_DTYPE=float16` (the
float32 pair does not fit in 32 GB), but then every run of that store must use float16; the
commands refuse to mix precisions in one store.

Measured here: training the judge on 33,839 mismatches × 4,480 features with 6 values of C and
5 folds took 96 s on 4 cores; the ranking with 200 bootstrap samples, 17 s; converting 1,500
problems of the Qwen file and recomputing their signals, 8 minutes on 4 cores.

## 4. Repetition penalty: the one surprise in the published data

`transformers`' `generate(do_sample=False)` applies the `repetition_penalty` written in a model's
`generation_config.json`. Qwen2.5-7B-Instruct ships 1.05. AutoJudge's search generates the
target's text with `generate` and reads the draft's proposals as the plain argmax of a forward
pass. So in their Qwen data the "target" is Qwen-7B **with** penalty 1.05, and the draft is plain.

Consequences, all handled:

- Two pairs exist in the configuration. `qwen` decodes the target with the plain argmax (the
  definition used for every other pair). `qwen-rp` applies the penalty 1.05 to the target and is
  what the published Qwen labels describe; the release entry `qwen-gsm8k-8shot` points to it.
  Their outputs never mix (the pair name is part of every path).
- With a penalty, the logits returned by the model wrapper are the penalised ones, so the
  target's choice, its distribution and every signal stay consistent (`lm.HFLM._penalise`,
  tested against `generate`).
- Loading a pair prints a warning when the model's shipped penalty differs from the one in use.
- The Llama models are expected to ship no repetition penalty (their `generation_config.json`
  holds sampling settings only), so the Llama data should be unaffected. This could not be
  checked here; the warning at load time and `signal_check` (step 2.6.1) will tell.

A decision for the user: for Qwen in the larger audit, either keep the plain target (`qwen`) and
mine labels yourselves, or adopt AutoJudge's setting (`qwen-rp`) and reuse their 7,473 problems of
labels. The first is cleaner to describe; the second is cheaper and comparable with their paper.

## 5. A first real result (Qwen, published labels)

From AutoJudge's Qwen file, first 1,500 GSM8K training problems, 33,839 labelled mismatches,
16.3% important; scores of the judge come from folds that did not see the problem; intervals are
bootstrap over problems. Full table and figures: `results/preliminary/`.

| Signal | AUROC | 95% interval | Harmless mismatches accepted at 90% recall |
|---|---|---|---|
| judge on hidden states (DD-DT, C = 1e-4) | 0.792 | 0.780 to 0.804 | 44.5% |
| every free signal combined by a logistic regression | 0.648 | 0.633 to 0.661 | 21.0% |
| KL(target ‖ draft) | 0.621 | 0.607 to 0.633 | 19.8% |
| target probability of the draft's token | 0.592 | 0.580 to 0.603 | 15.1% |
| target entropy, top 3 | 0.541 | 0.531 to 0.554 | 11.2% |
| target entropy | 0.521 | 0.508 to 0.534 | 6.4% |

Limits of this number: one fifth of the file; the Qwen pair with the penalised target; signals
recomputed from stored hidden states through the output heads, where 2 to 3% of the stored
tokens are not the top token (near-ties, different precision between their two passes). The
cluster run on the full files replaces it.

## 6. Things that look like bugs and are not

- **The oracle can cost more than the exact rule on a problem.** Accepting a harmless token
  changes the rest of the text, which can get longer. On average it is cheaper.
- **A rule can need more passes than the exact rule** on a problem, for the same reason.
- **`rank` shows an AUROC below 0.5** for a signal: the orientation assumed by the method that
  uses it is the wrong one on this data. That is a finding, not a sign error.
- **A release store has fewer problems in the ranking than in the store**: problems without any
  mismatch have no row.
- **Labels of the two search modes differ.** `--autojudge-compat` tests every mismatch of the
  final sequence; the default mode skips the positions that a bonus token covers, because a
  speculative decoder with γ = 16 never proposes there. `agreement` compares what both tested.
- **`[stop requested]` or `lost` in `status` after `stop`**: cancelled jobs leave no result.
  `resume`, then `retry <job>`; searches and decodings continue where they stopped.

## 7. Open questions for the user

1. **0-shot or 8-shot GSM8K for Llama?** Both label files are published. The default is 0-shot
   (`course llama 8` runs the 8-shot variant under separate names).
2. **Qwen target** with or without the repetition penalty (section 4).
3. **GSM8K answers**: the default is AutoJudge's rule (lm-eval's): the answer is what follows
   the exact words "The final answer is", and normalised strings are compared ("18" and "18.00"
   differ). Two things follow. A response ending with "the final answer is $18." in lower case
   has no answer under that rule (observed on a real model here); and an answer that goes from
   "no answer" to a number counts as a change. `--answer-mode numeric` compares values;
   `--answer-mode lenient` also accepts the lower-case form, a colon and bold. The published
   labels were made with the strict rule, so a store mined with another mode is a different
   labelling: decide once per store, and report which. `agreement` between two stores measures
   how many labels move. The share of responses without an extracted answer is in the smoke
   report and in every `store-*.json` of our own searches (`target_answers_not_extracted`).
4. **Label noise**: a label is one counterfactual run. Before reading small AUROC differences,
   look at `agreement-*.json` and at the share of labels that flip between precisions.

## 8. Not written yet (larger project)

- The swap-back test on relaxed tokens (question 3 of the slides). Decoding logs already hold
  every relaxed token with its position, both tokens and all signals (`mismatches` in
  `decode/.../part-*.jsonl`), and `search.label_search` has the continuation machinery.
- Tasks beyond GSM8K and MATH-500 (MBPP, CNN/DM): add a `Task` in `tasks.py` and an
  `AnswerSpec` in `answers.py`; nothing else depends on the task.
- MARS-style and other rules: add a class in `rules.py` and register it in `RULES`.
- Batched decoding. Everything runs one sequence at a time, on purpose: the cost model counts
  passes, and batching changes numerics.

## 9. Where things are

| What | Where |
|---|---|
| job status, tickets | `work/tickets/` (`<name>.sh`, `.jobid`, `.wait`, `.done`, `.failed`) |
| Slurm logs | `work/slurm_logs/<job name>.o<job id>` |
| bad GPU nodes | `$JA_HOME/bad_gpu_nodes` (delete the file to forget them) |
| stores (labelled mismatches + hidden states) | `$JA_HOME/stores/<name>/` |
| raw search parts | `$JA_HOME/shards/<name>/` (can be deleted once merged and checked) |
| judges | `$JA_HOME/heads/<name>.npz`, report in `results/head-<name>.json` |
| decoding logs | `$JA_HOME/decode/<pair>/<task>-<shots>shot-<split>/<rule>/part-*.jsonl` |
| tables and figures | `$JA_HOME/results/`, copied to `results/ruche/` by `push` |

File count: a search writes two files per two problems (about 1,300 for GSM8K test, 500 for
MATH-500; delete `shards/<name>/` once the store is merged and checked); decoding writes one file per rule and
shard. Nothing here approaches the 400,000-file quota. The Hugging Face cache and the label files
are the bulk of the disk use (about 50 GB for the Llama pair once everything has run, 85 GB with Qwen).
