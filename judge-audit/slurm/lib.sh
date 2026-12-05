# Functions shared by the launcher (ja.sh) and the job wrapper (run_job.sh). Sourced after env.sh.
#
# Bookkeeping lives in work/tickets/ (one set of small files per job name):
#   <name>.sh      the ticket: the full sbatch line. `bash <ticket> [attempt] [link]` submits the job.
#   <name>.jobid   id of the last submission
#   <name>.wait    the job is not submitted yet: comma-separated names it waits for
#   <name>.done    the job succeeded (jobs waiting for it are then submitted)
#   <name>.failed  the job failed; holds the reason
#   <name>.stop    do not run or resubmit this job;   STOP: the same for every job

ja_user() { echo "${USER:-$(id -un)}"; }

ja_stop_requested() {  # ja_stop_requested <name>
    [ -e "$JA_TICKETS/STOP" ] || [ -e "$JA_TICKETS/$1.stop" ]
}

ja_bad_nodes() {  # comma-separated GPU nodes to leave out (written by jobs whose GPU refused to work)
    [ -s "$JA_HOME/bad_gpu_nodes" ] || return 0
    sort -u "$JA_HOME/bad_gpu_nodes" | grep -v -e '^unknown$' -e '^$' | paste -sd, -
}

ja_queue_state() {  # ja_queue_state <name> -> RUNNING | PENDING | ... | empty when not in the queue
    command -v squeue >/dev/null 2>&1 || return 0
    squeue -h -u "$(ja_user)" -n "$1" -o "%T" 2>/dev/null | sort | tail -1
}

ja_job_state() {  # ja_job_state <name> -> done | failed | waiting | queued | running | lost | new
    local name="$1" q
    if [ -e "$JA_TICKETS/$name.done" ]; then echo done; return; fi
    q=$(ja_queue_state "$name")
    case "$q" in
        RUNNING|COMPLETING|CONFIGURING) echo running; return ;;
        "") ;;
        *) echo queued; return ;;
    esac
    if [ -e "$JA_TICKETS/$name.failed" ]; then echo failed; return; fi
    if [ -e "$JA_TICKETS/$name.wait" ]; then echo waiting; return; fi
    if [ -e "$JA_TICKETS/$name.jobid" ]; then echo lost; return; fi
    echo new
}

ja_deps_done() {  # ja_deps_done "a,b,c"
    local d deps
    IFS=, read -ra deps <<< "$1"
    for d in "${deps[@]}"; do
        [ -e "$JA_TICKETS/$d.done" ] || return 1
    done
    return 0
}

ja_release_waiting() {  # submit every waiting job whose dependencies are all done
    local w name
    [ -e "$JA_TICKETS/STOP" ] && return 0
    for w in "$JA_TICKETS"/*.wait; do
        [ -e "$w" ] || continue
        name=$(basename "$w" .wait)
        ja_stop_requested "$name" && continue
        if ja_deps_done "$(cat "$w")"; then
            # renaming is the claim: two jobs ending together cannot both submit the same job
            if mv "$w" "$w.claimed.$$" 2>/dev/null; then
                rm -f "$w.claimed.$$"
                bash "$JA_TICKETS/$name.sh" 0 0 || echo "  could not submit $name"
            fi
        fi
    done
}

ja_write_ticket() {  # ja_write_ticket <gpu|gpu_quick|cpu|cpu_long|short> <name> <command...>
    local kind="$1" name="$2"; shift 2
    local file opts gpu=0 ticket="$JA_TICKETS/$name.sh"
    case "$kind" in
        gpu)
            file=slurm/gpu.sbatch; gpu=1
            opts="--partition=${JA_GPU_PARTITION:-gpua100} --time=${JA_GPU_HOURS:-24}:00:00 --mem=${JA_GPU_MEM:-64G} --cpus-per-task=${JA_GPU_CPUS:-8}" ;;
        gpu_quick)  # short GPU jobs (checks): a small time limit starts sooner
            file=slurm/gpu.sbatch; gpu=1
            opts="--partition=${JA_GPU_PARTITION:-gpua100} --time=02:00:00 --mem=${JA_GPU_MEM:-64G} --cpus-per-task=${JA_GPU_CPUS:-8}" ;;
        cpu)
            file=slurm/cpu.sbatch
            opts="--partition=${JA_CPU_PARTITION:-cpu_med} --time=${JA_CPU_TIME:-04:00:00} --mem=${JA_CPU_MEM:-150G} --cpus-per-task=${JA_CPU_CPUS:-40}" ;;
        cpu_long)  # work that cannot resume and may exceed 4 hours (training the judges)
            file=slurm/cpu.sbatch
            opts="--partition=${JA_CPU_LONG_PARTITION:-cpu_long} --time=${JA_CPU_LONG_TIME:-24:00:00} --mem=${JA_CPU_MEM:-150G} --cpus-per-task=${JA_CPU_CPUS:-40}" ;;
        short)
            file=slurm/cpu.sbatch
            opts="--partition=${JA_SHORT_PARTITION:-cpu_short} --time=01:00:00 --mem=32G --cpus-per-task=8" ;;
        *) echo "ja_write_ticket: unknown kind '$kind'" >&2; return 2 ;;
    esac
    mkdir -p "$JA_TICKETS" "$JA_LOGS"
    {
        echo '#!/bin/bash'
        echo "# Ticket of job '$name', written by slurm/ja.sh on $(date '+%F %T'). Usage: bash <this file> [attempt] [link]"
        printf 'cd %q || exit 1\n' "$JA_PROJECT"
        echo '. slurm/env.sh || exit 1'
        echo '. slurm/lib.sh'
        echo 'mkdir -p "$JA_LOGS"'
        if [ "$gpu" = 1 ]; then echo 'exclude=$(ja_bad_nodes)'; else echo 'exclude='; fi
        printf 'jid=$(sbatch --parsable --job-name=%q --output="$JA_LOGS/%%x.o%%j" %s ${JA_SBATCH_EXTRA:-} ${exclude:+--exclude="$exclude"} %s %q "${1:-0}" "${2:-0}"' \
            "$name" "$opts" "$file" "$name"
        printf ' %q' "$@"
        printf ') || { echo "  sbatch refused job %s" >&2; exit 1; }\n' "$name"
        echo 'jid="${jid%%;*}"'
        printf 'echo "$jid" > "$JA_TICKETS"/%q.jobid\n' "$name"
        printf 'echo "  submitted %s as job $jid${exclude:+ (leaving out $exclude)}"\n' "$name"
    } > "$ticket.tmp" && mv "$ticket.tmp" "$ticket"
}

ja_submit() {  # ja_submit <kind> <name> <after: "-" or "a,b"> <command...>
    local kind="$1" name="$2" after="$3"; shift 3
    local state
    state=$(ja_job_state "$name")
    case "$state" in
        done)
            if [ -z "${JA_FORCE:-}" ]; then echo "  $name: already done (JA_FORCE=1 to run it again)"; return 0; fi ;;
        queued|running)
            echo "  $name: already $state"; return 0 ;;
    esac
    rm -f "$JA_TICKETS/$name.done" "$JA_TICKETS/$name.failed" "$JA_TICKETS/$name.wait" "$JA_TICKETS/$name.jobid" "$JA_TICKETS/$name.stop"
    ja_write_ticket "$kind" "$name" "$@" || return 1
    if [ "$after" != "-" ] && ! ja_deps_done "$after"; then
        echo "$after" > "$JA_TICKETS/$name.wait"
        echo "  $name: will be submitted when these are done: $after"
    else
        bash "$JA_TICKETS/$name.sh" 0 0
    fi
}

ja_budget_hours() {  # time budget given to resumable commands: the job's limit minus a margin
    awk -v h="${JA_GPU_HOURS:-24}" 'BEGIN { if (h > 2) print h - 1; else print h * 0.7 }'
}
