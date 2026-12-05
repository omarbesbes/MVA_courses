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

the project, in two phases (README.md, "What runs, in which order")
  course [pair] [shots]       PHASE 1, what the course project needs (default: llama 0):
                              published labels -> judge -> ranking; their search re-run on 100
                              training problems (bfloat16 as theirs, and float32); our search on
                              300 GSM8K test problems; then our search on MATH-500 -> judge,
                              ranking, oracle cost
  extra [pair] [shots]        PHASE 2, heavy and useful for the larger audit. Submitted now, it
                              starts by itself when every job of phase 1 has succeeded: our search
                              on the rest of GSM8K test; every rule decoded on GSM8K test, then
                              on MATH-500
  all [pair] [shots]          course, then extra
  course toy | all toy        rehearsal of the same chains on toy models (minutes): do it first
  audit <pair> <task> [shots] the decoding of every rule alone (part of `extra`)

single steps (what `course` and `audit` are made of)
  release <key>                         convert a published file into the store release-<key>
  head <store> <judge> [features]       train a judge on a store (DD-DT by default)
  verify <key> [judge] [dtype]          recompute published hidden states with our code
  precision <store>                     precision of a store's hidden states, from their bits (seconds)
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
  JA_SHARDS=4               GPUs used at once (gpua100 allows 4 per user)
  JA_GSM8K_FIRST=300        GSM8K test problems searched in phase 1 (the rest in phase 2)
  JA_AGREEMENT_FIRST=100    training problems on which AutoJudge's search is re-run
  JA_DTYPE=                 float32 (default of the pair) | bfloat16 | float16
  JA_GPU_PARTITION=gpua100  e.g. gpu (V100 32 GB: needs JA_DTYPE=float16) or gpu,gpua100
  JA_GPU_HOURS=24           time limit of GPU jobs; commands stop one hour before and resubmit
  JA_SMALL_GPU_HOURS=6      the same for the two small searches of phase 1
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

submit_mine() {  # submit_mine <store> <search> <first N problems|all> <after|-> <options of judge_audit mine...>
    # Jobs mine-<store>-s<i>, then merge-<store>. <search> names the raw output: two calls with the
    # same <search> continue one search (problems already done are skipped), so a store of the first
    # N problems can be made first and the full store later, without computing anything twice.
    local store="$1" search="$2" first="$3" after="$4"; shift 4
    local i deps="" lim=()
    [ "$first" != all ] && lim=(--limit "$first")
    for ((i = 0; i < SHARDS; i++)); do
        # shellcheck disable=SC2046
        ja_submit gpu "mine-$store-s$i" "$after" mine --name "$search" --shard "$i" --num-shards "$SHARDS" \
            --time-budget-h "$(ja_budget_hours)" $(dt) ${lim[@]+"${lim[@]}"} "$@"
        deps="${deps:+$deps,}mine-$store-s$i"
    done
    ja_submit cpu "merge-$store" "$deps" merge --name "$search" --store "$store" ${lim[@]+"${lim[@]}"}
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

plan() {  # plan <pair> [shots]: every name used by `course`, `extra` and `all`
    pair_settings "$1" "${2:-}"
    PAIR="$1"
    if [ "$PAIR" = toy ]; then   # rehearsal: toy models, short jobs
        G_TASK=toy; M_TASK=""; G_FIRST=30; AJ_FIRST=0; export JA_GPU_HOURS=1
    else
        G_TASK=gsm8k; M_TASK=math500; G_FIRST="${JA_GSM8K_FIRST:-300}"; AJ_FIRST="${JA_AGREEMENT_FIRST:-100}"
    fi
    G_SHOTS=(); [ "$G_TASK" = gsm8k ] && G_SHOTS=(--shots "$SHOTS")
    G_STORE=$(store_name "$PAIR" "$G_TASK" "$SHOTS")   # our labels on all of the test split (phase 2)
    G_SUB="$G_STORE-n$G_FIRST"                          # ... on its first problems (phase 1)
    M_STORE=""; [ -n "$M_TASK" ] && M_STORE=$(store_name "$PAIR" "$M_TASK" "$SHOTS")
    JUDGE=""; AGAIN=""; AGAIN_BF16=""; JUDGE_JOB=""; APPLIED="$THIRD"
    if [ -n "$KEY" ]; then
        JUDGE="aj-$PAIR-gsm8k-${SHOTS}shot"            # the judge trained on AutoJudge's published labels
        JUDGE_JOB="head-$JUDGE"
        APPLIED=$(join "$JUDGE" "$THIRD")
        AGAIN="$PAIR-gsm8k-${SHOTS}shot-train-aj$AJ_FIRST"   # their search, our precision (float32)
        AGAIN_BF16="$AGAIN-bf16"                            # their search, their precision (bfloat16)
    fi
    # the last jobs of phase 1: phase 2 starts when every one of them has succeeded
    COURSE_LAST="rank-$G_SUB"
    [ -n "$M_STORE" ] && COURSE_LAST="$COURSE_LAST,rank-$M_STORE"
    [ -n "$KEY" ] && COURSE_LAST="$COURSE_LAST,rank-release-$KEY,verify-$KEY,agreement-$AGAIN,agreement-$AGAIN_BF16,agreement-$AGAIN-precision"
    return 0
}

submit_judge_and_rank() {  # submit_judge_and_rank <store>: a judge trained on the store, then the ranking
    local store="$1"
    # shellcheck disable=SC2046
    ja_submit cpu "head-own-$store" "merge-$store" train-head --store "$store" --name "own-$store" --features DD-DT $(cg)
    # shellcheck disable=SC2046
    ja_submit cpu "rank-$store" "$(join "head-own-$store" "$JUDGE_JOB")" rank --store "$store" $(rank_args "own-$store" "$APPLIED")
}

phase_course() {  # what the course project needs, cheapest first
    local all_shards="$SHARDS" small="" all_hours="${JA_GPU_HOURS:-24}" small_hours
    # the two small searches ask for a short time limit, so that they start sooner; a search that
    # needs more continues in a second job
    small_hours="${JA_SMALL_GPU_HOURS:-6}"
    [ "$all_hours" -lt "$small_hours" ] && small_hours="$all_hours"
    echo "== PHASE 1, the course project: pair $PAIR, GSM8K ${SHOTS}-shot, published labels: ${KEY:-none}, up to $SHARDS GPUs"
    if [ -n "$KEY" ]; then
        echo "-- 1a. AutoJudge's published labels (GSM8K train): store, judge, check of hidden states, ranking   [CPU, 1 short GPU job]"
        if [ -z "$(ls "$JA_HOME/release" 2>/dev/null)" ]; then
            echo "   WARNING: $JA_HOME/release is empty. Run first: bash slurm/ja.sh download   (README.md)"
        fi
        ja_submit cpu "release-$KEY" - convert-release --key "$KEY"
        # shellcheck disable=SC2046
        ja_submit cpu "head-$JUDGE" "release-$KEY" train-head --store "release-$KEY" --name "$JUDGE" --features DD-DT $(cg)
        # shellcheck disable=SC2046
        ja_submit gpu_quick "verify-$KEY" "head-$JUDGE" verify-release --key "$KEY" --n 20 --head "$JUDGE" $(dt)
        # shellcheck disable=SC2046
        ja_submit cpu "rank-release-$KEY" "head-$JUDGE" rank --store "release-$KEY" $(rank_args "$JUDGE" "$THIRD")

        # AutoJudge's scripts load the models with torch_dtype=auto, i.e. bfloat16: their labels
        # describe the bfloat16 pair. The re-run in bfloat16 compares like with like (does our code
        # find their labels?); the re-run in float32 against it measures what precision alone moves.
        echo "-- 1b. their search re-run by our code on $AJ_FIRST training problems, in bfloat16 (theirs) and float32 (ours)   [2 GPUs]"
        SHARDS=1
        export JA_GPU_HOURS="$small_hours"
        submit_mine "$AGAIN_BF16" "$AGAIN_BF16" "$AJ_FIRST" - --pair "$PAIR" --task gsm8k --shots "$SHOTS" --split train --autojudge-compat --dtype bfloat16
        submit_mine "$AGAIN" "$AGAIN" "$AJ_FIRST" - --pair "$PAIR" --task gsm8k --shots "$SHOTS" --split train --autojudge-compat
        ja_submit cpu "agreement-$AGAIN_BF16" "$(join "merge-$AGAIN_BF16" "release-$KEY")" agreement --a "release-$KEY" --b "$AGAIN_BF16"
        ja_submit cpu "agreement-$AGAIN" "$(join "merge-$AGAIN" "release-$KEY")" agreement --a "release-$KEY" --b "$AGAIN"
        ja_submit cpu "agreement-$AGAIN-precision" "$(join "merge-$AGAIN_BF16" "merge-$AGAIN")" agreement --a "$AGAIN_BF16" --b "$AGAIN"
        small=$(join "merge-$AGAIN_BF16" "merge-$AGAIN")
        SHARDS=$((all_shards > 2 ? all_shards - 2 : 1))
    fi

    echo "-- 1c. our search on the first $G_FIRST problems of $G_TASK test: oracle cost, judge, ranking   [$SHARDS GPUs]"
    export JA_GPU_HOURS="$small_hours"
    submit_mine "$G_SUB" "$G_STORE" "$G_FIRST" - --pair "$PAIR" --task "$G_TASK" ${G_SHOTS[@]+"${G_SHOTS[@]}"} --split test
    submit_judge_and_rank "$G_SUB"
    small=$(join "$small" "merge-$G_SUB")
    SHARDS="$all_shards"
    export JA_GPU_HOURS="$all_hours"

    if [ -n "$M_TASK" ]; then
        echo "-- 1d. our search on $M_TASK (the dataset the paper does not use): labels, oracle cost, judge, ranking   [$SHARDS GPUs]"
        echo "       the long one: it starts when the small searches above have succeeded"
        submit_mine "$M_STORE" "$M_STORE" all "$small" --pair "$PAIR" --task "$M_TASK" --split test
        submit_judge_and_rank "$M_STORE"
    fi
}

submit_audit() {  # submit_audit <task> <extra after, may be empty>: decode every rule on the test split, then summarize
    local task="$1" extra="$2" store judge judge_job="" shots=() head_args=()
    store=$(store_name "$PAIR" "$task" "$SHOTS")
    [ "$task" = gsm8k ] && shots=(--shots "$SHOTS")
    if [ ! -e "$JA_TICKETS/merge-$store.sh" ]; then
        echo "the store $store has no merge job yet: run 'course' and 'extra' (or 'mine') first" >&2; exit 2
    fi
    # the judge: trained on the published labels when there is one, else trained on this store
    judge="aj-$PAIR-gsm8k-${SHOTS}shot"
    [ -e "$JA_HOME/heads/$judge.npz" ] || [ -e "$JA_TICKETS/head-$judge.sh" ] || judge="own-$store"
    [ -e "$JA_HOME/heads/$judge.npz" ] || [ -e "$JA_TICKETS/head-$judge.sh" ] || judge=""
    [ -n "$judge" ] && [ -e "$JA_TICKETS/head-$judge.sh" ] && judge_job="head-$judge"
    [ -n "$judge" ] && head_args=(--head "$judge" --threshold-keys recall_0.8,recall_0.9,recall_0.95,recall_0.99)
    echo "   audit of $task: judge ${judge:-none}, oracle labels from $store"
    submit_decode "$store" "$(join "merge-$store" "$judge_job" "$extra")" --pair "$PAIR" --task "$task" ${shots[@]+"${shots[@]}"} --split test \
        --rule target --grid main ${head_args[@]+"${head_args[@]}"} --oracle-store "$store"
    ja_submit cpu "summarize-$store" "$DECODE_JOBS" summarize --pair "$PAIR" --task "$task" ${shots[@]+"${shots[@]}"} --split test --oracle-store "$store"
}

phase_extra() {  # heavy work for the larger audit; starts when phase 1 has fully succeeded
    local j
    for j in ${COURSE_LAST//,/ }; do
        if [ ! -e "$JA_TICKETS/$j.sh" ]; then
            echo "phase 1 has not been submitted for this pair (no job '$j'): run 'bash slurm/ja.sh course $PAIR' or 'all'" >&2; exit 2
        fi
    done
    echo "== PHASE 2, the larger audit: starts by itself when phase 1 is done"
    echo "-- 2a. our search extended from the first $G_FIRST problems to all of $G_TASK test: judge, ranking   [$SHARDS GPUs]"
    submit_mine "$G_STORE" "$G_STORE" all "$COURSE_LAST" --pair "$PAIR" --task "$G_TASK" ${G_SHOTS[@]+"${G_SHOTS[@]}"} --split test
    submit_judge_and_rank "$G_STORE"
    echo "-- 2b. every rule decoded end to end on $G_TASK test: flips, cost per answer   [$SHARDS GPUs]"
    submit_audit "$G_TASK" ""
    if [ -n "$M_TASK" ]; then
        echo "-- 2c. the same on $M_TASK, after 2b   [$SHARDS GPUs]"
        submit_audit "$M_TASK" "summarize-$G_STORE"
    fi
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

    precision)
        store="${1:?usage: precision <store>   e.g. release-llama-gsm8k-0shot}"
        ja_activate && python -m judge_audit precision --store "$store" ;;

    rank)
        store="${1:?usage: rank <store> <held-out judges|-> <applied judges|->}"
        # shellcheck disable=SC2046
        ja_submit cpu "rank-$store" - rank --store "$store" $(rank_args "${2:--}" "${3:--}") ;;

    mine)
        name="${1:?usage: mine <name> <pair> <task> <split> [options]}"
        pair="${2:?pair}"; task="${3:?task}"; split="${4:?split}"; shift 4
        submit_mine "$name" "$name" all - --pair "$pair" --task "$task" --split "$split" "$@" ;;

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
        plan "${1:-llama}" "${2:-}"
        phase_course
        echo
        echo "Submitted. Follow with:  bash slurm/ja.sh status      Send results with:  bash slurm/ja.sh push"
        echo "The heavy extras (full GSM8K test labels, decoding of every rule) are not submitted: bash slurm/ja.sh extra $PAIR" ;;

    extra)
        plan "${1:-llama}" "${2:-}"
        phase_extra
        echo
        echo "Submitted: nothing of phase 2 uses a GPU before phase 1 is done. Follow with:  bash slurm/ja.sh status" ;;

    all)
        plan "${1:-llama}" "${2:-}"
        phase_course
        echo
        phase_extra
        echo
        echo "Submitted. Follow with:  bash slurm/ja.sh status      Send results with:  bash slurm/ja.sh push" ;;

    audit)
        pair="${1:?usage: audit <pair> <task> [shots]}"; task="${2:?task (gsm8k | math500)}"
        plan "$pair" "${3:-}"
        submit_audit "$task" ""
        ;;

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
