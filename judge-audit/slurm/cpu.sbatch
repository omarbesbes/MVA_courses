#!/bin/bash
# One CPU job (a whole 40-core node). Do not submit by hand: use `bash slurm/ja.sh <command>`.
# Every option below can be overridden from the ticket (options on the command line win).
#SBATCH --job-name=ja-cpu
#SBATCH --output=work/slurm_logs/%x.o%j
#SBATCH --partition=cpu_med
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=40
#SBATCH --mem=150G
#SBATCH --time=04:00:00
#SBATCH --export=NONE
cd "${SLURM_SUBMIT_DIR}" || exit 1
# sourced, not executed: the wrapper needs the batch shell's `module` function
. slurm/run_job.sh cpu "$@"
