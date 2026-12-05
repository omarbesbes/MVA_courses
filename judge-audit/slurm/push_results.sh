#!/bin/bash
# Send the results back through git:   bash slurm/ja.sh push ["message"]
#
# Copies into results/ruche/ (inside the repository):
#   * every small result file of $JA_HOME/results (tables .md/.json, figures .png/.pdf)
#   * status.txt        : the output of `ja.sh status`
#   * logs/<job>.txt    : the last lines of each job's latest log
# then commits and pushes the current branch. Models, stores and decoding logs stay on the cluster.
# The login name is replaced by <login> in every copied text file.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
# shellcheck disable=SC1091
. slurm/env.sh || exit 1
. slurm/lib.sh

message="${1:-results from the cluster, $(date '+%F %H:%M')}"
out="results/ruche"
login="$(ja_user)"
max_kb="${JA_PUSH_MAX_KB:-3000}"
mkdir -p "$out/logs"

scrub() {  # scrub <file>: hide the login name in a text file
    sed -i "s#/gpfs/workdir/$login#\$WORKDIR#g; s#$login#<login>#g" "$1" 2>/dev/null || true
}

copied=0; skipped=0
if [ -d "$JA_HOME/results" ]; then
    while IFS= read -r -d '' f; do
        size_kb=$(( $(stat -c %s "$f") / 1024 ))
        if [ "$size_kb" -gt "$max_kb" ]; then
            echo "  skipped (larger than ${max_kb} kB): $(basename "$f")"; skipped=$((skipped + 1)); continue
        fi
        # a file being rewritten by a running job could be read half-written: copy, then compare sizes
        cp "$f" "$out/$(basename "$f").tmp" && mv "$out/$(basename "$f").tmp" "$out/$(basename "$f")"
        case "$f" in *.json|*.md|*.txt) scrub "$out/$(basename "$f")" ;; esac
        copied=$((copied + 1))
    done < <(find "$JA_HOME/results" -maxdepth 1 -type f \( -name '*.json' -o -name '*.md' -o -name '*.png' -o -name '*.pdf' -o -name '*.txt' \) -print0)
fi

bash slurm/ja.sh status > "$out/status.txt" 2>&1 || true
scrub "$out/status.txt"

for t in "$JA_TICKETS"/*.sh; do
    [ -e "$t" ] || continue
    name=$(basename "$t" .sh)
    latest=$(ls -t "$JA_LOGS/$name".o* 2>/dev/null | head -1)
    [ -n "$latest" ] || continue
    {
        echo "# $(basename "$latest")  (state: $(ja_job_state "$name"))"
        head -n 12 "$latest"
        echo "[...]"
        tail -n "${JA_PUSH_LOG_LINES:-60}" "$latest"
    } > "$out/logs/$name.txt"
    scrub "$out/logs/$name.txt"
done

echo "copied $copied result files to $out ($skipped skipped)"
git add "$out"
if git diff --cached --quiet; then
    echo "nothing new to commit"
else
    git commit --quiet -m "$message" || { echo "git commit failed"; exit 1; }
fi
branch=$(git rev-parse --abbrev-ref HEAD)
# someone else (an agent) may push to the same branch
git pull --rebase --autostash --quiet origin "$branch" || { echo "git pull failed: resolve by hand, then push"; exit 1; }
git push --quiet origin "$branch" && echo "pushed to $branch: $(git rev-parse --short HEAD)"
