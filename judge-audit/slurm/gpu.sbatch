#!/bin/bash
# One GPU job. Do not submit by hand: `bash slurm/ja.sh <command>` writes a ticket that holds the
# full sbatch line, so that the job can resubmit itself (bad GPU node, time budget reached).
# Every option below can be overridden from the ticket (options on the command line win).
#SBATCH --job-name=ja-gpu
#SBATCH --output=work/slurm_logs/%x.o%j
#SBATCH --partition=gpua100
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=24:00:00
#SBATCH --export=NONE
cd "${SLURM_SUBMIT_DIR}" || exit 1
# sourced, not executed: the wrapper needs the batch shell's `module` function
. slurm/run_job.sh gpu "$@"
