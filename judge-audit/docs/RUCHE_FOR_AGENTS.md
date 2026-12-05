# Using the Ruche cluster: a guide for an AI agent

Ruche is the Slurm cluster of the Mésocentre Paris-Saclay. This guide is what an agent needs in order to run
work there for a user. It was written after a week of real use (November 2026). Each fact is marked:

- **[seen]** observed on the cluster during that week;
- **[doc]** taken from the Ruche documentation at the time, not tested: check before relying on it;
- **[unknown]** not established.

Limits and module names change. When something here disagrees with what the cluster says, the cluster is right.

## 1. How you work with the cluster

**You probably cannot reach Ruche yourself.** In the setup this guide comes from, the agent ran elsewhere, and the
user typed commands on a login node and sent the output back. Plan for that:

- Give commands the user can paste, one per code block, in the order to run them.
- Wrap anything with more than two steps in a script in the repository, so the user runs one line.
- Get results back through git: a script that copies logs into the repository, commits and pushes (section 9).
- Say what the user should see if it worked, and which output to send you if it did not.
- A user who is away cannot rescue a job. Make jobs recover by themselves (sections 5 and 7).

**Never ask for, store or use the user's password or SSH key.** If one appears in the conversation, do not use it.

Connection, for the user: `ssh <login>@ruche.mesocentre.universite-paris-saclay.fr` **[doc]**. There are several
login nodes (`ruche01`, `ruche02`) **[seen]**; they share the same files.

## 2. Files and environment

| Thing | Value |
|---|---|
| Work directory | `$WORKDIR` = `/gpfs/workdir/<login>`, a shared GPFS file system seen by every node **[seen]** |
| Quota of `$WORKDIR` | 500 GB and 400,000 files **[doc]** |
| Python | `module load anaconda3/2023.09-0/none-none` gives Python 3.11 **[seen]** |
| Internet | login nodes reach PyPI and GitHub **[seen]**; compute nodes **[unknown]**: download on a login node |
| git-lfs | works on the login nodes **[seen]** |

Rules that follow:

- **Put the repository and the Python environments under `$WORKDIR`**, not in the home directory.
- **Create environments once, on a login node**, with a script (`python -m venv "$WORKDIR/my-env"`, then `pip`).
  Write the environment's path to a file the job scripts read, so no path is hard-coded.
- **Watch the file count.** Many small files reach the 400,000 limit long before 500 GB. Delete intermediate files
  as you go.
- **Do not compute on a login node.** A few seconds of set-up or a build is fine; anything longer is a job.
- **Write files in two steps** (`name.tmp`, then rename) when another job reads them. On GPFS a reader can
  otherwise see half a file.

## 3. Partitions and limits

| Partition | Time limit | Per-user limit | Notes |
|---|---|---|---|
| `cpu_short` | 1 h | 1 job **[doc]** | quick tests |
| `cpu_med` | 4 h | 1,000 cores = 25 nodes **[doc]**; 24-25 nodes ran at once **[seen]** | the workhorse |
| `cpu_long` | 168 h | 160 cores = 4 nodes **[doc]** | no chaining needed, but few nodes |
| `cpu_prod` | 6 h | 2,000 cores **[doc]** | nights (20:00-08:00) and weekends only **[doc]**, never used |
| `gpu` | 24 h | 8 GPUs, 10 cores per GPU **[doc]** | V100 and V100S, 32 GB **[seen]** |
| `gpua100` | 24 h | 4 GPUs, 8 cores per GPU **[doc]** | A100 40 GB **[seen]** |
| `gpu_test` | 1 h | **[doc]** | V100, short tests |

- A CPU node has 40 cores **[seen]**. Jobs asking for 40 cores with 100 GB or 150 GB of memory ran **[seen]**.
- A GPU is requested with `--gres=gpu:1` **[seen]**.
- On `gpua100`, 8 cores with 32 GB or 64 GB was accepted **[seen]**.
- **Waiting times vary a lot.** At night, 24 nodes were obtained within an hour. On a busy evening, jobs waited
  with reason `(Priority)` or `(Resources)` and only one V100 was free at a time **[seen]**.
- Whether heavy use lowers the user's priority later is **[unknown]**. Do not hold resources that do nothing.

## 4. A job script that works

```bash
#!/bin/bash
#SBATCH --job-name=my-job
#SBATCH --output=work/slurm_logs/%x.o%j
#SBATCH --partition=cpu_med
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=40
#SBATCH --mem=100G
#SBATCH --export=NONE
module purge
module load anaconda3/2023.09-0/none-none
cd "${SLURM_SUBMIT_DIR}"
. "$(cat path/to/env_path)/bin/activate"
python -m my_package.my_module --workers $((SLURM_CPUS_PER_TASK - 2)) "$@"
```

All of the following were seen to work:

- **`--export=NONE`** gives the job a clean environment; `module` is still available inside it.
- **Arguments after the script name** are passed to the script, including ones that start with `--`.
- **Options on the `sbatch` command line override the `#SBATCH` lines** (`--partition`, `--time`, `--mem`,
  `--cpus-per-task`, `--job-name`, `--output`).
- **Several partitions at once**: `--partition=gpu,gpua100` starts the job wherever a slot is free first.
- **`sbatch`, `squeue` and `scancel` work from inside a running job.** A job can submit its own successor or
  cancel another job.
- **`--parsable`** makes `sbatch` print only the job id, for scripts that chain jobs.
- The node's name inside a job is `$SLURMD_NODENAME` (`node186`, `ruche-gpu04`).

Create the output directory (`mkdir -p work/slurm_logs`) before submitting: Slurm does not create it, and the job
then fails without a log.

## 5. Work longer than the time limit

`cpu_med` stops a job after 4 hours. For longer work:

1. **Make the program resumable.** Save state regularly (write to a temporary directory, then rename) and start
   from the saved state when it exists.
2. **Stop by yourself before the limit** where possible (for example after 3.9 hours), so the last save is clean.
   At the limit Slurm kills the job: the log ends with `CANCELLED ... DUE TO TIME LIMIT`.
3. **Chain jobs**: each one starts when the previous one ends.

```bash
jid=$(sbatch --parsable job.sbatch)
jid=$(sbatch --parsable --dependency=afterany:$jid job.sbatch)
jid=$(sbatch --parsable --dependency=afterany:$jid job.sbatch)
```

What to know about chains **[seen]**:

- Links that wait show `(Dependency)` in `squeue`. This is normal; tell the user so, or the long list alarms them.
- When a link becomes eligible it queues like any new job. On a busy cluster there can be a gap between links.
- A chain ends when its last link ends. **Extend it before that**, or whatever depends on it sits idle. This
  happened: game-playing jobs ended overnight and a GPU job waited 12 hours with nothing to do.
- Give every chain a job name that identifies it, so it can be listed and cancelled by name:
  `squeue -u $USER -n my-name`, `scancel -u $USER -n my-name`.
- **A job reads its Python code when it starts, not when it was submitted.** After `git pull`, the next link of
  every chain runs the new code. Test before pushing: a bug stops every chain at its next link. The `.sbatch`
  file itself is copied at submission, so queued jobs keep the old script.

## 6. Several jobs on one task

Jobs on different nodes can only talk through files under `$WORKDIR`. The pattern that worked:

- workers write result files into a shared directory (`.tmp`, then rename);
- a consumer claims a file by renaming it, so two consumers never take the same one;
- a `stop` file tells every job of the run to finish cleanly;
- workers pause when too many files are waiting, instead of filling the disk.

Before moving a role from one job to another (for example from a CPU job to a GPU job), let the new job prove it
works first, then cancel the old one from inside the new job. Never cancel first: the new job may wait hours for
its resource.

## 7. GPUs

**PyTorch build.** The V100 cards need the CUDA 12.6 build
(`pip install torch --index-url https://download.pytorch.org/whl/cu126`). Newer default builds have no code for
the V100 and fail with `no kernel image is available`. The 12.6 build also runs on the A100 **[seen]**.

**Some GPU nodes refuse every program.** The symptom is
`CUDA error: CUDA-capable device(s) is/are busy or unavailable`, while `nvidia-smi` shows the card idle (compute
mode Default, no process, 0 MiB). **[seen]** on `ruche-gpu13` (18 Nov 2026) and `ruche-gpu17` (20 Nov 2026).

- On `ruche-gpu17`, `nvidia-smi -q` reported `GPU Recovery Action : Reset`: a fault only an administrator clears.
- Retrying inside the job does not help: 24 attempts over 8 minutes all failed.
- A card nobody can use is always the free one, so new jobs keep landing on it.
- **What works: leave the node out and submit again**, `sbatch --exclude=ruche-gpu13,ruche-gpu17 ...`.

Build this into GPU jobs:

1. At the start, try to create a tensor on the GPU a few times over about a minute.
2. If it fails, append `$SLURMD_NODENAME` to a file of bad nodes shared by all runs, resubmit the same job with
   `--exclude=<those nodes>`, and exit. Cap the number of resubmissions.
3. Have every later GPU submission read that file.

Nodes that worked that week: `ruche-gpu02`, `04`, `07`, `09` (V100 and V100S) and `ruche-gpu15` (A100). The list
of bad nodes will have changed: treat the names above as an example, and print these lines at the start of every
GPU job so the log shows the state of the card:

```bash
echo "node ${SLURMD_NODENAME}, partition ${SLURM_JOB_PARTITION}, CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES}"
nvidia-smi --query-gpu=index,name,compute_mode,memory.used --format=csv,noheader
nvidia-smi -q | grep -i "recovery action"
```

**Other GPU points [seen]:**

- Take the GPU in the main process before starting worker processes, and hide it from the workers
  (`CUDA_VISIBLE_DEVICES=""` in their environment).
- A GPU job has few cores (8 or 10). Work that needs many cores belongs on CPU nodes, with the GPU job reading
  what they produce.
- Check that the GPU is actually busy. A GPU waiting for data most of the time is not worth holding.

## 8. Memory

- A process that exceeds the job's memory is killed. The log ends with
  `Detected N oom_kill events ... Some of the step tasks have been OOM Killed`.
- **A killed worker can hang the whole job.** A Python `multiprocessing.Pool` waits forever for a worker that was
  killed, and the job then sits idle until its time limit. This cost 2.5 hours once. Guard against it: a timeout
  per unit of work, workers renewed regularly (`maxtasksperchild`), and results written as you go.
- **Measure memory before choosing `--mem`.** Data loaded from pickle files can take ten times its size on disk
  (0.3 GB files became 3 GB each, one per worker process).
- Print the memory in use in the job's own log, so the next run can be sized from facts.

## 9. Watching and diagnosing

Commands for the user to run and paste back:

```bash
squeue -u $USER
```
```bash
squeue -u $USER -h -o "%j %T %M %P %R" | sort | uniq -c
```
```bash
sacct -u $USER -S 2026-11-17 -X -o JobID,JobName%22,Partition,NodeList,State,Elapsed
```
```bash
tail -20 work/slurm_logs/<job name>.o<job id>
```
```bash
scancel <job id>
```

- `sacct` shows on which node a finished job ran and how it ended. That is how the bad GPU nodes were found.
- In `squeue`, `R` is running and `PD` is waiting. The last column gives the reason: `(Priority)` and
  `(Resources)` mean the cluster is busy, `(Dependency)` means a chain link waiting for its predecessor, and
  `(QOSMaxJobsPerUserLimit)` means a per-user limit of the partition was reached.

**A results script saves a lot of back and forth.** One command that copies every run's log and the last lines of
recent job outputs into the repository, commits and pushes. Details that mattered:

- Keep large or fast-changing outputs in a directory ignored by git (`work/`), and copy only what is needed.
- If the repository is public, replace the user's login in the copied text.
- A file a running job rewrites can be read half-written: check its size, retry, or copy a frozen version.
- Use `git pull --rebase --autostash` before pushing: the agent pushes to the same branch.
- Large binary results go through git-lfs.

## 10. Before you hand a command to the user

- [ ] Does it need a `git pull` first? Say so.
- [ ] Did you run the script's logic locally, with stand-ins for `sbatch`, `squeue` and `scancel`?
- [ ] Does the code run on the cluster's Python (3.11), not only on yours?
- [ ] Is every job resumable, and does every chain have enough links for the night?
- [ ] If a job dies, does something else end up waiting for it forever?
- [ ] Is anything left running that no longer serves a purpose? Give the command to stop it.
- [ ] How many nodes and GPUs will be in use after this command? Stay under the limits of section 3.

## 11. Where the examples are

This repository contains scripts that did all of the above on Ruche, under `claude_exp/slurm/`:

| File | What it shows |
|---|---|
| `setup.sh`, `setup_gpu.sh` | creating the two Python environments on a login node |
| `dist_actor.sbatch`, `dist_learner_cpu.sbatch` | 40-core jobs of 4 hours that resume |
| `dist_learner.sbatch`, `gpu_diag.sh` | a GPU job that checks its card, leaves bad nodes out and resubmits itself |
| `dist_start.sh` | chains with `--dependency`, several partitions, extending chains, adding workers |
| `bench.sbatch` | a one-node job with many worker processes and the memory guards |
| `push_results.sh` | sending logs and chosen result files back through git |
| `phase1.sh` | one command per action for the user (start, stop, extend, status, where) |
