#!/bin/bash
# The body of every job:   run_job.sh <gpu|cpu> <name> <attempt> <link> <command...>
#
#   name     the job's name; its ticket is work/tickets/<name>.sh (the full sbatch line)
#   attempt  how many times this job was moved away from a GPU node that refused to work
#   link     how many times it was resubmitted because its time ran out (the commands resume)
#   command  `pytest ...`  -> python -m pytest ...
#            anything else -> python -m judge_audit <command...>
#
# What it guarantees:
#   * a GPU node that cannot run CUDA is written to $JA_HOME/bad_gpu_nodes and the job is
#     submitted again elsewhere (at most JA_MAX_ATTEMPTS times);
#   * a command that stops at its time budget (exit code 75: `mine` and `decode`, which resume)
#     is submitted again (at most JA_MAX_LINKS times);
#   * on success work/tickets/<name>.done is written and the jobs waiting for it are submitted;
#   * on failure work/tickets/<name>.failed is written and nothing that depends on it starts.
set -uo pipefail
kind="$1"; name="$2"; attempt="$3"; link="$4"; shift 4
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
# shellcheck disable=SC1091
. slurm/env.sh || exit 1
. slurm/lib.sh
ja_activate || { echo "cannot activate the environment $JA_ENV (run: bash slurm/ja.sh setup)"; exit 1; }

echo "== job '$name' (attempt $attempt, link $link) id ${SLURM_JOB_ID:-none} on ${SLURMD_NODENAME:-$(hostname)}," \
     "partition ${SLURM_JOB_PARTITION:-none}, ${SLURM_CPUS_PER_TASK:-?} cores, $(date '+%F %T')"
echo "== code $(git rev-parse --short HEAD 2>/dev/null || echo unknown), command: $*"

if ja_stop_requested "$name"; then
    echo "== a stop file exists (bash slurm/ja.sh stop): not running. Remove it with: bash slurm/ja.sh resume"
    exit 0
fi

resubmit() {  # resubmit <attempt> <link>
    if ja_stop_requested "$name"; then
        echo "== stop requested: not resubmitting"
        return 0
    fi
    bash "$JA_TICKETS/$name.sh" "$1" "$2"
}

if [ "$kind" = gpu ]; then
    echo "== CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
    nvidia-smi --query-gpu=index,name,compute_mode,memory.used,memory.total --format=csv,noheader 2>&1 || true
    nvidia-smi -q 2>/dev/null | grep -i "recovery action" || true
    if [ -n "${JA_GPU_CHECK_CMD:-}" ]; then   # only for dry runs of these scripts away from the cluster
        $JA_GPU_CHECK_CMD; gpu_rc=$?
    else
        python slurm/gpu_check.py; gpu_rc=$?
    fi
    if [ "$gpu_rc" = 2 ]; then
        echo "the Python environment is broken (torch cannot be imported)" > "$JA_TICKETS/$name.failed"
        exit 1
    elif [ "$gpu_rc" != 0 ]; then
        node="${SLURMD_NODENAME:-unknown}"
        echo "== the GPU of $node cannot be used: adding it to $JA_HOME/bad_gpu_nodes"
        mkdir -p "$JA_HOME"
        echo "$node" >> "$JA_HOME/bad_gpu_nodes"
        if [ "$attempt" -lt "${JA_MAX_ATTEMPTS:-4}" ]; then
            resubmit $((attempt + 1)) "$link"
        else
            echo "== giving up after $attempt moves; see docs/RUCHE_FOR_AGENTS.md section 7"
            echo "gpu unavailable on every node tried" > "$JA_TICKETS/$name.failed"
        fi
        exit 1
    fi
fi

# models and datasets were downloaded on the login node; compute nodes may have no internet
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-8}"

if [ "$1" = pytest ]; then
    shift
    python -m pytest "$@"; rc=$?
else
    python -m judge_audit "$@"; rc=$?
fi
echo "== command ended with code $rc at $(date '+%F %T')"

case "$rc" in
    0)
        rm -f "$JA_TICKETS/$name.failed"
        date '+%F %T' > "$JA_TICKETS/$name.done"
        ja_release_waiting
        ;;
    75)
        if [ "$link" -lt "${JA_MAX_LINKS:-20}" ]; then
            echo "== not finished (time budget): submitting the next link; the command resumes where it stopped"
            resubmit 0 $((link + 1))
        else
            echo "== not finished after $link links: stopping here. Continue with: bash slurm/ja.sh retry $name"
            echo "unfinished after $link links" > "$JA_TICKETS/$name.failed"
        fi
        ;;
    *)
        echo "exit code $rc, job ${SLURM_JOB_ID:-none}, log $JA_LOGS/$name.o${SLURM_JOB_ID:-}" > "$JA_TICKETS/$name.failed"
        echo "== FAILED. After fixing: bash slurm/ja.sh retry $name"
        ;;
esac
exit "$rc"
