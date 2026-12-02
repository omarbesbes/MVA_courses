#!/bin/bash
# The one entry point on the cluster. Run on a login node, from the judge-audit directory:
#
#     bash slurm/ja.sh <command> [arguments]
#
# Nothing here computes on the login node: every heavy step is submitted as a job.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

usage() {
    cat <<'TXT'
bash slurm/ja.sh <command> [arguments]

once, on a login node
  setup                       create the Python environment under $WORKDIR
  download [qwen] [8shot]     datasets, models, AutoJudge's published labels, third-party judges

checks (run them in this order the first time)
  test                        unit tests, then the whole pipeline on toy models       (cpu_short, 5 min)
  smoke [pair] [task] [shots] 5 problems on the real models: memory, speed, exact rule (1 GPU, 15 min)

the course project, end to end (README.md, "What the course project runs")
  course [pair] [shots]       default: llama 0. Submits every job below with its dependencies:
                              published labels -> judge -> ranking; own search on GSM8K test and
                              MATH-500 -> judges -> rankings, oracle cost; label agreement
  course toy                  rehearsal of the same chain on toy models (minutes): do it first
the larger audit (answer flips and cost of every rule)
  audit <pair> <task> [shots] decoding grid + judge thresholds + oracle, then the summary

single steps (what `course` and `audit` are made of)
  release <key>                         convert a published file into the store release-<key>
  head <store> <judge> [features]       train a judge on a store (DD-DT by default)
  verify <key> [judge] [dtype]          recompute published hidden states with our code
  rank <store> <held-out|-> <applied|-> rank the signals against the labels of a store
  mine <name> <pair> <task> <split> [options of `judge_audit mine`]   search + merge -> store <name>
  agreement <store a> <store b>         compare the labels of two stores
  decode <label> <pair> <task> <split> [options of `judge_audit decode`]
  summarize <pair> <task> <split> [options of `judge_audit summarize`]

watching
  status            every job (done / running / queued / waiting / failed / lost) and progress
  logs <job> [n]    last n lines (default 40) of the job's latest log
  retry <job>       submit a failed or lost job again (mine and decode resume)
  stop [job]        stop everything, or one job: cancels it and prevents resubmission
  resume [job]      remove the stop marks (then `retry` what should run again)
  push [message]    copy results, tables, figures and log tails into the repository; commit; push
  where             print the directories in use

settings (environment variables, all optional)
  JA_SHARDS=4               GPU jobs per search or decoding run (gpua100 allows 4 GPUs per user)
  JA_DTYPE=                 float32 (default of the pair) | bfloat16 | float16
  JA_GPU_PARTITION=gpua100  e.g. gpu (V100 32 GB: needs JA_DTYPE=float16) or gpu,gpua100
  JA_GPU_HOURS=24           time limit of GPU jobs; commands stop one hour before and resubmit
  JA_FORCE=1                run again a job that is already done
TXT
}

cmd="${1:-help}"
[ $# -gt 0 ] && shift
case "$cmd" in
    help|-h|--help) usage; exit 0 ;;
    setup) exec bash slurm/setup.sh "$@" ;;
esac

# shellcheck disable=SC1091
. slurm/env.sh || exit 1
. slurm/lib.sh
mkdir -p "$JA_LOGS" "$JA_TICKETS" "$JA_HOME"

SHARDS="${JA_SHARDS:-4}"
DT=()
[ -n "${JA_DTYPE:-}" ] && DT=(--dtype "$JA_DTYPE")
dt() { printf '%s\n' ${DT[@]+"${DT[@]}"}; }   # one word per line; empty when no dtype is forced
# C values tried for the judge: AutoJudge's 13 values by default (classifier.py); JA_C_GRID=1e-5,1e-4 overrides.
# Measured: 34,000 mismatches x 4,480 features take 5 to 15 s per value on 4 cores.
CG=()
[ -n "${JA_C_GRID:-}" ] && CG=(--c-grid "$JA_C_GRID")
cg() { printf '%s\n' ${CG[@]+"${CG[@]}"}; }

pair_settings() {  # pair_settings <pair> [shots] -> KEY (published labels, may be empty) SHOTS THIRD
    local pair="$1" shots="${2:-}"
    case "$pair" in
        llama)
            SHOTS="${shots:-0}"; KEY="llama-gsm8k-${SHOTS}shot"
            THIRD="judi-autojudge,selfjudge,selfjudge-auto" ;;
        qwen-rp)  # Qwen with the target as AutoJudge's search ran it (repetition penalty 1.05)
            SHOTS="${shots:-8}"; KEY=""; [ "$SHOTS" = 8 ] && KEY="qwen-gsm8k-8shot"
            THIRD="selfjudge-qwen" ;;
        qwen)     # Qwen with a plain greedy target: no published labels describe it
            SHOTS="${shots:-8}"; KEY=""; THIRD="selfjudge-qwen" ;;
        toy)      # rehearsal: toy models, no download, no GPU memory; exercises the jobs themselves
            SHOTS=0; KEY=""; THIRD="" ;;
        *) echo "unknown pair '$pair' (llama, qwen, qwen-rp, toy)" >&2; exit 2 ;;
    esac
    # third-party judges are optional: keep the ones that were imported by `download`
    local kept="" h
    for h in ${THIRD//,/ }; do
        [ -e "$JA_HOME/heads/$h.npz" ] && kept="${kept:+$kept,}$h"
    done
    THIRD="$kept"
}

store_name() {  # store_name <pair> <task> <shots> -> name of the store our search writes for the test split
    if [ "$2" = gsm8k ]; then echo "$1-gsm8k-$3shot-test"; else echo "$1-$2-test"; fi
}

join() {  # join a b c -> a,b,c (empty words dropped)
    local out="" w
    for w in "$@"; do [ -n "$w" ] && out="${out:+$out,}$w"; done
    echo "$out"
}

submit_mine() {  # submit_mine <name> <after|-> <options of judge_audit mine...>  -> shard jobs, then merge
    local name="$1" after="$2"; shift 2
    local i deps=""
    for ((i = 0; i < SHARDS; i++)); do
        # shellcheck disable=SC2046
        ja_submit gpu "mine-$name-s$i" "$after" mine --name "$name" --shard "$i" --num-shards "$SHARDS" \
            --time-budget-h "$(ja_budget_hours)" $(dt) "$@"
        deps="${deps:+$deps,}mine-$name-s$i"
    done
    ja_submit cpu "merge-$name" "$deps" merge --name "$name"
}

submit_decode() {  # submit_decode <label> <after|-> <options of judge_audit decode...> -> sets DECODE_JOBS
    local label="$1" after="$2"; shift 2
    local i
    DECODE_JOBS=""
    for ((i = 0; i < SHARDS; i++)); do
        # shellcheck disable=SC2046
        ja_submit gpu "decode-$label-s$i" "$after" decode --shard "$i" --num-shards "$SHARDS" \
            --time-budget-h "$(ja_budget_hours)" $(dt) "$@"
        DECODE_JOBS="${DECODE_JOBS:+$DECODE_JOBS,}decode-$label-s$i"
    done
}

rank_args() {  # rank_args <held-out|-> <applied|->  -> options of judge_audit rank
    [ "$1" != "-" ] && [ -n "$1" ] && printf -- '--oof\n%s\n' "$1"
    [ "$2" != "-" ] && [ -n "$2" ] && printf -- '--apply\n%s\n' "$2"
    return 0
}

case "$cmd" in
    download)
        exec bash slurm/download.sh "$@" ;;

    where)
        echo "project  $JA_PROJECT"
        echo "data     $JA_HOME"
        echo "python   $JA_ENV"
        echo "hf cache $HF_HOME"
        echo "logs     $JA_LOGS"
        echo "tickets  $JA_TICKETS" ;;

    test)
        ja_submit short ja-test - pytest tests
        ja_submit short ja-selftest ja-test selftest ;;

    smoke)
        pair="${1:-llama}"; task="${2:-gsm8k}"
        pair_settings "$pair" "${3:-}"
        # shellcheck disable=SC2046
        ja_submit gpu_quick "smoke-$pair-$task-${SHOTS}shot" - smoke --pair "$pair" --task "$task" --shots "$SHOTS" \
            --split test --n 5 --search 1 $(dt) ;;

    release)
        key="${1:?usage: release <key>  (llama-gsm8k-0shot | llama-gsm8k-8shot | qwen-gsm8k-8shot)}"
        ja_submit cpu "release-$key" - convert-release --key "$key" ;;

    head)
        store="${1:?usage: head <store> <judge name> [features]}"; name="${2:?judge name}"
        # shellcheck disable=SC2046
        ja_submit cpu "head-$name" - train-head --store "$store" --name "$name" --features "${3:-DD-DT}" $(cg) ;;

    verify)
        key="${1:?usage: verify <key> [judge] [dtype]}"; judge="${2:-}"; dtype="${3:-}"
        extra=()
        [ -n "$judge" ] && [ "$judge" != "-" ] && extra+=(--head "$judge")
        [ -n "$dtype" ] && extra+=(--dtype "$dtype")
        ja_submit gpu_quick "verify-$key${dtype:+-$dtype}" - verify-release --key "$key" --n 20 ${extra[@]+"${extra[@]}"} ;;

    rank)
        store="${1:?usage: rank <store> <held-out judges|-> <applied judges|->}"
        # shellcheck disable=SC2046
        ja_submit cpu "rank-$store" - rank --store "$store" $(rank_args "${2:--}" "${3:--}") ;;

    mine)
        name="${1:?usage: mine <name> <pair> <task> <split> [options]}"
        pair="${2:?pair}"; task="${3:?task}"; split="${4:?split}"; shift 4
        submit_mine "$name" - --pair "$pair" --task "$task" --split "$split" "$@" ;;

    agreement)
        a="${1:?usage: agreement <store a> <store b>}"; b="${2:?store b}"
        ja_submit cpu "agreement-$a--$b" - agreement --a "$a" --b "$b" ;;

    decode)
        label="${1:?usage: decode <label> <pair> <task> <split> [options]}"
        pair="${2:?pair}"; task="${3:?task}"; split="${4:?split}"; shift 4
        submit_decode "$label" - --pair "$pair" --task "$task" --split "$split" "$@" ;;

    summarize)
        pair="${1:?usage: summarize <pair> <task> <split> [options]}"; task="${2:?task}"; split="${3:?split}"; shift 3
        ja_submit cpu "summarize-$pair-$task-$split" - summarize --pair "$pair" --task "$task" --split "$split" "$@" ;;

    course)
        pair="${1:-llama}"
        pair_settings "$pair" "${2:-}"
        judge="aj-$pair-gsm8k-${SHOTS}shot"     # the judge trained on AutoJudge's published labels
        tasks=(gsm8k math500)
        if [ "$pair" = toy ]; then tasks=(toy); export JA_GPU_HOURS=1; fi   # rehearsal: short jobs start sooner
        echo "== course project: pair $pair, GSM8K ${SHOTS}-shot, published labels: ${KEY:-none}, $SHARDS GPU jobs per search"

        echo "-- AutoJudge's published labels (GSM8K train) -> store, judge, check, ranking"
        if [ -n "$KEY" ]; then
            if [ -z "$(ls "$JA_HOME/release" 2>/dev/null)" ]; then
                echo "   WARNING: $JA_HOME/release is empty. Run first: bash slurm/ja.sh download   (README.md)"
            fi
            ja_submit cpu "release-$KEY" - convert-release --key "$KEY"
            # shellcheck disable=SC2046
            ja_submit cpu "head-$judge" "release-$KEY" train-head --store "release-$KEY" --name "$judge" --features DD-DT $(cg)
            # shellcheck disable=SC2046
            ja_submit gpu_quick "verify-$KEY" "head-$judge" verify-release --key "$KEY" --n 20 --head "$judge" $(dt)
            # shellcheck disable=SC2046
            ja_submit cpu "rank-release-$KEY" "head-$judge" rank --store "release-$KEY" $(rank_args "$judge" "$THIRD")
            applied=$(join "$judge" "$THIRD"); judge_job="head-$judge"
        else
            echo "   none for this pair: judges are trained on our own labels only"
            applied="$THIRD"; judge_job=""
        fi

        for task in "${tasks[@]}"; do
            store=$(store_name "$pair" "$task" "$SHOTS")
            shots=(); [ "$task" = gsm8k ] && shots=(--shots "$SHOTS")
            echo "-- our search on $task test -> labels and oracle cost ($store), judge, ranking"
            submit_mine "$store" - --pair "$pair" --task "$task" ${shots[@]+"${shots[@]}"} --split test
            # shellcheck disable=SC2046
            ja_submit cpu "head-own-$store" "merge-$store" train-head --store "$store" --name "own-$store" --features DD-DT $(cg)
            # shellcheck disable=SC2046
            ja_submit cpu "rank-$store" "$(join "head-own-$store" "$judge_job")" rank --store "$store" $(rank_args "own-$store" "$applied")
        done

        if [ -n "$KEY" ]; then
            echo "-- do we find AutoJudge's labels again? their search, re-run by our code on 300 training problems"
            again="$pair-gsm8k-${SHOTS}shot-train-aj300"
            SHARDS_SAVED="$SHARDS"; SHARDS=2
            submit_mine "$again" - --pair "$pair" --task gsm8k --shots "$SHOTS" --split train --limit 300 --autojudge-compat
            SHARDS="$SHARDS_SAVED"
            ja_submit cpu "agreement-$again" "$(join "merge-$again" "release-$KEY")" agreement --a "release-$KEY" --b "$again"
        fi
        echo
        echo "Submitted. Follow with:  bash slurm/ja.sh status      Send results with:  bash slurm/ja.sh push" ;;

    audit)
        pair="${1:?usage: audit <pair> <task> [shots]}"; task="${2:?task (gsm8k | math500)}"
        pair_settings "$pair" "${3:-}"
        store=$(store_name "$pair" "$task" "$SHOTS")
        shots=(); [ "$task" = gsm8k ] && shots=(--shots "$SHOTS")
        [ "$pair" = toy ] && export JA_GPU_HOURS=1
        [ -e "$JA_TICKETS/merge-$store.sh" ] || { echo "the store $store does not exist yet: run 'course' (or 'mine') first" >&2; exit 2; }
        # the judge: the one trained on the published labels when there is one, else the one trained on this store
        judge="aj-$pair-gsm8k-${SHOTS}shot"
        [ -e "$JA_HOME/heads/$judge.npz" ] || [ -e "$JA_TICKETS/head-$judge.sh" ] || judge="own-$store"
        [ -e "$JA_HOME/heads/$judge.npz" ] || [ -e "$JA_TICKETS/head-$judge.sh" ] || judge=""
        judge_job=""
        [ -n "$judge" ] && [ -e "$JA_TICKETS/head-$judge.sh" ] && judge_job="head-$judge"
        head_args=()
        [ -n "$judge" ] && head_args=(--head "$judge" --threshold-keys recall_0.8,recall_0.9,recall_0.95,recall_0.99)
        echo "== audit: pair $pair, task $task, judge ${judge:-none}, oracle labels from $store"
        submit_decode "$store" "$(join "merge-$store" "$judge_job")" --pair "$pair" --task "$task" ${shots[@]+"${shots[@]}"} --split test \
            --rule target --grid main ${head_args[@]+"${head_args[@]}"} --oracle-store "$store"
        ja_submit cpu "summarize-$store" "$DECODE_JOBS" summarize --pair "$pair" --task "$task" ${shots[@]+"${shots[@]}"} --split test --oracle-store "$store" ;;

    status)
        ja_release_waiting
        printf '%-44s %-8s %s\n' "job" "state" "detail"
        n=0
        for t in "$JA_TICKETS"/*.sh; do
            [ -e "$t" ] || continue
            name=$(basename "$t" .sh); state=$(ja_job_state "$name"); detail=""; n=$((n + 1))
            case "$state" in
                waiting) detail="for $(cat "$JA_TICKETS/$name.wait")" ;;
                failed)  detail="$(cat "$JA_TICKETS/$name.failed")  -> bash slurm/ja.sh logs $name" ;;
                lost)    detail="job $(cat "$JA_TICKETS/$name.jobid") ended without a result (killed?) -> bash slurm/ja.sh logs $name ; then retry" ;;
                running|queued) detail="job $(cat "$JA_TICKETS/$name.jobid" 2>/dev/null)" ;;
                done)    detail="$(cat "$JA_TICKETS/$name.done")" ;;
            esac
            ja_stop_requested "$name" && detail="[stop requested] $detail"
            printf '%-44s %-8s %s\n' "$name" "$state" "$detail"
        done
        [ "$n" = 0 ] && echo "(no job was submitted yet)"
        if [ -s "$JA_HOME/bad_gpu_nodes" ]; then echo; echo "GPU nodes left out: $(ja_bad_nodes)"; fi
        if command -v squeue >/dev/null 2>&1; then
            echo; echo "queue:"
            squeue -u "$(ja_user)" -h -o "%.10i %.34j %.9T %.10M %.10l %.9P %R" 2>/dev/null | sort -k2 || true
        fi
        echo
        if ja_activate 2>/dev/null; then python -m judge_audit progress || true; else echo "(environment not set up: no progress report)"; fi ;;

    logs)
        name="${1:?usage: logs <job> [lines]}"
        latest=$(ls -t "$JA_LOGS/$name".o* 2>/dev/null | head -1)
        [ -n "$latest" ] || { echo "no log for '$name' in $JA_LOGS"; exit 1; }
        echo "== $latest"
        tail -n "${2:-40}" "$latest" ;;

    retry)
        name="${1:?usage: retry <job>}"
        [ -e "$JA_TICKETS/$name.sh" ] || { echo "no ticket for '$name' (see: bash slurm/ja.sh status)"; exit 1; }
        state=$(ja_job_state "$name")
        case "$state" in
            running|queued) echo "$name is already $state"; exit 0 ;;
            waiting) echo "$name waits for: $(cat "$JA_TICKETS/$name.wait")"; ja_release_waiting; exit 0 ;;
        esac
        rm -f "$JA_TICKETS/$name.failed" "$JA_TICKETS/$name.done" "$JA_TICKETS/$name.stop"
        bash "$JA_TICKETS/$name.sh" 0 0 ;;

    stop)
        if [ $# -gt 0 ]; then
            names=("$@")
            for name in "${names[@]}"; do touch "$JA_TICKETS/$name.stop"; done
        else
            touch "$JA_TICKETS/STOP"
            names=()
            for t in "$JA_TICKETS"/*.sh; do [ -e "$t" ] && names+=("$(basename "$t" .sh)"); done
        fi
        for name in ${names[@]+"${names[@]}"}; do
            if [ -n "$(ja_queue_state "$name")" ]; then
                scancel -u "$(ja_user)" -n "$name" && echo "cancelled $name"
            fi
        done
        echo "Stop marks written: nothing starts or resubmits until 'bash slurm/ja.sh resume'. Finished work is kept." ;;

    resume)
        if [ $# -gt 0 ]; then
            for name in "$@"; do rm -f "$JA_TICKETS/$name.stop"; done
        else
            rm -f "$JA_TICKETS/STOP" "$JA_TICKETS"/*.stop
        fi
        echo "Stop marks removed. Jobs that were cancelled show as 'lost' in status: bash slurm/ja.sh retry <job>"
        ja_release_waiting ;;

    push)
        exec bash slurm/push_results.sh "$@" ;;

    *)
        echo "unknown command '$cmd'" >&2
        usage >&2
        exit 2 ;;
esac
