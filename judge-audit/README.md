# judge-audit

Code for two things that share one backbone:

- the **Deep Learning course project**: reimplement AutoJudge (Garipov et al., NeurIPS 2025) and go
  beyond it on a dataset the paper does not use (MATH-500);
- the **research project** it belongs to: *Do judges keep the target's answer? An answer-level
  audit of lossy speculative decoding.*

If you are an agent taking over on the Ruche cluster, read `HANDOFF.md` next. It says what has
been verified and what has not, in which order to run things, and what to look at after each step.

## The setting in five lines

A small *draft* model proposes γ tokens; the large *target* checks them in one pass. The exact rule
keeps a proposal only if it is the target's own choice, so the output is the target's. A *lossy*
rule (a "judge") also keeps some proposals that differ, to pay fewer target passes. AutoJudge
labels each differing token as *important* (swapping it in changes the final answer) or
*harmless*, by actually swapping it and letting the target finish, then trains a logistic
regression on hidden states to predict the label.

## What runs, in which order

Two phases. Phase 1 is what the course project needs. Phase 2 is heavy and serves the larger
audit; whenever it is submitted, it starts only when every job of phase 1 has succeeded.

**Phase 1** (`bash slurm/ja.sh course`), about 40 to 65 GPU-hours by estimate. Step 1a has run
for Llama on the DCE cluster (CPU): `results/dce/`, and `HANDOFF.md` section 5.

| | Step | Question | Output (in `results/`) |
|---|---|---|---|
| 1a | AutoJudge's published GSM8K labels: store, judge | Can we read their released search output and train their judge on it? | `store-release-*.json`, `head-aj-*.json` |
| 1a | Check | Do hidden states computed by our code match the released ones? | `verify-release-*.json` |
| 1a | Ranking | Which signal knows that a mismatch is harmful: KL, entropy, margins, rank, or the trained judge? (AUROC against the labels, intervals by bootstrap over problems) | `rank-release-*.md`, `.png`, `roc-*.png` |
| 1b | Their search re-run by our code on 100 training problems, in bfloat16 (as they ran it) and in float32 | Do we find their labels again? How many labels does precision alone move? | `agreement-*.json` |
| 1c | Our search on 300 GSM8K test problems | What would a judge that knows every label save? Passes of the target per answer: target alone, exact rule, oracle | `store-*-n300.json`, `costs-*.png`, `rank-*.md` |
| 1d | Our search on MATH-500, a dataset the paper does not use | The same ranking and oracle cost on new data; does the judge trained on GSM8K transfer? | `store-*math500*.json`, `rank-*math500*.md`, `costs-*.png` |

1b and 1c are small and run first; 1d, the long one, starts when they have succeeded.

**Phase 2** (`bash slurm/ja.sh extra`), about 75 to 85 GPU-hours by estimate:

| | Step | Output |
|---|---|---|
| 2a | Our search extended to all of GSM8K test (the 300 problems of phase 1 are not redone) | `store-*-test.json`, `rank-*-test.md` |
| 2b | Every rule and threshold decoded end to end on GSM8K test with one loop: answer flips against the target (right→wrong, wrong→right, wrong→wrong), cost per answer, length inflation | `summary-*.md`, `.png` |
| 2c | The same on MATH-500 | `summary-*.md`, `.png` |

`bash slurm/ja.sh all` submits both phases at once. `HANDOFF.md`, section 3, has the estimate
for each step and what it rests on.

## Layout

```
configs/default.yaml     model pairs, tasks, prompts, published files, rule grids
src/judge_audit/         the package (module map in __init__.py)
tests/                   65 tests: toy models, tiny random transformers, file formats
slurm/                   everything for the cluster; the entry point is slurm/ja.sh
docs/RUCHE_FOR_AGENTS.md how the Ruche cluster behaves (written from an earlier project)
HANDOFF.md               state of the work, validation ladder, run order, open questions
results/ruche/           results pushed back from the cluster (created by `ja.sh push`)
```

Everything large (models, datasets, stores, decoding logs) lives outside the repository, under
`$JA_HOME` (`$WORKDIR/judge-audit-data` on Ruche). `python -m judge_audit info` shows what is there.

## On Ruche

Clone under `$WORKDIR` (not the home directory). The repository holds other course folders;
a sparse checkout takes only this project:

```bash
cd $WORKDIR && git clone --filter=blob:none --sparse <repository url> MVA_courses
```

```bash
cd $WORKDIR/MVA_courses && git sparse-checkout set judge-audit && git checkout claude/clever-clarke-5xo0n1 && cd judge-audit
```

Then, from the `judge-audit` directory, on a login node:

```bash
bash slurm/ja.sh setup
```

```bash
bash slurm/ja.sh download
```

`download` stops with instructions if the Llama models are not accessible: they are gated, so
accept the licence on huggingface.co and run `huggingface-cli login` yourself on the login node.
Never put the token in a file, a script or a chat.

```bash
bash slurm/ja.sh test
```

```bash
bash slurm/ja.sh all toy
```

```bash
bash slurm/ja.sh smoke
```

```bash
bash slurm/ja.sh course
```

```bash
bash slurm/ja.sh extra
```

```bash
bash slurm/ja.sh status
```

```bash
bash slurm/ja.sh push
```

`bash slurm/ja.sh help` lists every command and setting. `HANDOFF.md` says what each step must
print before you go to the next one.

How the jobs behave:

- Each job has a name and a *ticket* (`work/tickets/<name>.sh`) holding its full `sbatch` line.
- A job whose GPU refuses to work writes the node's name to `$JA_HOME/bad_gpu_nodes` and submits
  itself again elsewhere.
- `mine` and `decode` are checkpointed. The search writes its results every 2 problems, the
  decoding after every answer; a job that starts again skips what is on disk, so nothing is
  computed twice. Both stop cleanly one hour before the time limit and submit their own
  continuation. A job killed without warning (node failure, `scancel`) keeps what it saved and
  shows as `lost` in `status`: `bash slurm/ja.sh retry <job>` continues it.
- A job that depends on others is submitted when they have all succeeded; if one fails, what
  depends on it simply never starts (`status` shows it as waiting). This is also how phase 2
  waits for phase 1: `extra` can be typed at any time, even right after `course`.
- `status` shows every job and how far each search or decoding run is. `stop` cancels everything
  and prevents resubmission; `retry <job>` runs a failed or lost job again.

## On any machine, without a GPU

```bash
python -m venv .venv && . .venv/bin/activate && pip install torch==2.7.1 -r requirements.txt && export PYTHONPATH=src
```

```bash
python -m pytest tests
```

```bash
python -m judge_audit selftest
```

`selftest` runs the whole pipeline on deterministic toy models in about ten seconds and checks,
among other things, that the exact rule reproduces the target, that replaying the oracle costs
what the search counted, and that every table and figure is written. `--pair toy --task toy`
works with every command.

## Conventions (fixed in code, used everywhere)

- **One loop for every rule** (`decoding.py`). A rule only answers "keep this differing token?".
  `keep = (draft token == target's choice) or judge says yes`.
- **Cost** = number of target passes. The target alone costs one pass per token. One round of
  speculative decoding is one pass. `saved` is measured against the exact rule.
- **Bonus token**: after a block kept in full, the target's own next token is free
  (`decoding.bonus: true`). AutoJudge's script has no bonus token; `--autojudge-compat`
  reproduces their search exactly.
- **γ = 16** drafted tokens per round. Drafting stops at an end-of-sequence proposal.
- **The target's choice** is the argmax of its logits. A pair can carry a repetition penalty on
  the target (`target_repetition_penalty`); it is 1.0 except for the pair `qwen-rp`
  (see `HANDOFF.md`, "repetition penalty").
- **Search = oracle.** The label search walks the response once; the sequence it ends with is
  what a judge that knows every label would decode. Its cost comes from the same bookkeeping
  (`count_rounds`), and `OracleLabelRule` replays it through the common loop.
- **Labels are tied to their context**: a label says what happens when *this* token is swapped
  in *this* prefix and the target finishes. Change the prompt, the precision or γ and some labels
  change. Stores record all of it in `meta.json`, and commands refuse to mix settings.
- **Answers**: GSM8K answers are extracted and compared as AutoJudge does (lm-eval's rule: the
  exact words "The final answer is", strings compared). That rule is strict: "the final answer
  is $18." in lower case counts as no answer. `--answer-mode numeric` compares values;
  `--answer-mode lenient` also accepts the lower-case form. MATH answers are the last
  `\boxed{}`, compared with sympy.
- **Splits are by problem** everywhere (validation split, folds, bootstrap).
- **Precision**: float32 by default, with TF32 off, because near-ties between the two best
  tokens are exactly where mismatches happen.

## Signals ranked by `rank`

All computed at the position of the mismatch from the two distributions (target `p`, draft `q`):
`kl_pq`, `kl_qp`, `js`, `tv`, `ent_p`, `ent_p_norm`, `ent_p_top3`, `ent_q`, `p_max`,
`p_draft_tok` (probability the target gives to the draft's token), `q_draft_tok`,
`q_target_tok`, `rank_draft` (rank of the draft's token for the target), `logp_margin`,
`logit_margin`. Each is oriented as the method that uses it assumes (`signals.RISK_SIGN`), so an
AUROC below 0.5 means "the opposite orientation works better". Trained judges are added with
`--oof` (trained on this store: scores come from folds that did not see the problem) and
`--apply` (trained elsewhere, used as is).

## Rules available to `decode`

`target` (baseline), `exact`, `topk:k=4`, `entropy:theta=0.3`, `fly:theta=0.3,win_len=6`
(entropy gate plus a window of exact matches after the mismatch), `judi:tau=0.3` (KL below τ
unless the target is confident), `margin:delta=...`, a trained judge (`--head NAME --thresholds`
or `--threshold-keys recall_0.9`), and the oracle (`--oracle-store STORE`). FLy, JuDi and the
entropy gate follow their authors' code; file headers say where they differ from the papers.

## Third-party files

- AutoJudge's published search output (`mightyneighbor/AutoJudge` on Hugging Face) is read with
  `torch.load(weights_only=True)`: tensors and plain containers only.
- Classifier files shipped by the JuDi and SelfJudge repositories are pickles; they are read by
  a restricted unpickler that only rebuilds NumPy arrays and scikit-learn's linear model
  (`classifier.py`). Nothing from those repositories is executed.
