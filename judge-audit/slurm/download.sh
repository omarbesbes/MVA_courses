#!/bin/bash
# Run on a login node (compute nodes may have no internet):  bash slurm/ja.sh download [qwen] [8shot]
#   default : datasets, the Llama pair, AutoJudge's published labels for Llama 0-shot, third-party judges
#   qwen    : also the Qwen pair and its published labels (8-shot only)
#   8shot   : also AutoJudge's published labels for Llama 8-shot
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
. slurm/env.sh
ja_activate

pairs=(llama)
releases=(llama-gsm8k-0shot)
for arg in "$@"; do
    case "$arg" in
        qwen) pairs+=(qwen); releases+=(qwen-gsm8k-8shot) ;;
        8shot) releases+=(llama-gsm8k-8shot) ;;
        *) echo "unknown option '$arg' (expected: qwen, 8shot)" >&2; exit 2 ;;
    esac
done

echo "== datasets"
python -m judge_audit download --what data

echo "== access to the Llama models (they are gated on Hugging Face)"
if ! python - <<'PY'
import sys
from huggingface_hub import hf_hub_download
for repo in ("meta-llama/Llama-3.2-1B-Instruct", "meta-llama/Llama-3.1-8B-Instruct"):
    try:
        hf_hub_download(repo, "config.json")
        print("  access ok:", repo)
    except Exception as exc:
        print(f"  NO ACCESS to {repo}: {type(exc).__name__}", file=sys.stderr)
        sys.exit(1)
PY
then
    cat >&2 <<'MSG'

The Llama models could not be downloaded. Do these two things yourself, then run this script again:
  1. On huggingface.co, open both model pages while logged in and accept the licence:
       meta-llama/Llama-3.2-1B-Instruct     meta-llama/Llama-3.1-8B-Instruct
  2. On this login node, with the environment active, run:   huggingface-cli login
     and paste a READ token when asked. The token is stored under $HF_HOME; do not paste it anywhere else.
MSG
    exit 1
fi

echo "== models: ${pairs[*]}"
python -m judge_audit download --what models --pair "${pairs[@]}"

echo "== AutoJudge's published search output: ${releases[*]}"
python -m judge_audit download --what release --release "${releases[@]}"

echo "== third-party judges (classifier files shipped in the JuDi and SelfJudge repositories; optional)"
mkdir -p "$JA_HOME/third_party"
clone() {  # clone <url> <dir>
    if [ -d "$2/.git" ]; then echo "  already cloned: $2"; else git clone --quiet --depth 1 "$1" "$2"; fi
}
import_head() {  # import_head <pair> <name> <file>   (a missing file is reported, not fatal)
    if [ -f "$3" ]; then
        python -m judge_audit import-head --pair "$1" --name "$2" --path "$3" || echo "  SKIPPED $2: could not read $3"
    else
        echo "  SKIPPED $2: $3 not found (the repository may have changed; the course project runs without it)"
    fi
}
clone https://github.com/sunshy-1/JuDi "$JA_HOME/third_party/JuDi" || echo "  could not clone JuDi"
clone https://github.com/naver-aics/SelfJudge "$JA_HOME/third_party/SelfJudge" || echo "  could not clone SelfJudge"
import_head llama judi-autojudge "$JA_HOME/third_party/JuDi/code/models/checkpoints/gsm8k/llama3-8b-1b/checkpoint_head.pkl"
import_head llama selfjudge "$JA_HOME/third_party/SelfJudge/verifier_general/Llama-3.1-8B-self-logistic-num20.pkl"
import_head llama selfjudge-auto "$JA_HOME/third_party/SelfJudge/verifier_general/Llama-3.1-8B-auto-logistic.pkl"
for pair in "${pairs[@]}"; do
    if [ "$pair" = qwen ]; then
        import_head qwen selfjudge-qwen "$JA_HOME/third_party/SelfJudge/verifier_general/qwen2.5-7b-self-logistic-num20.pkl"
    fi
done

echo
python -m judge_audit info
du -sh "$JA_HOME" 2>/dev/null || true
echo
echo "Download done. Next: bash slurm/ja.sh test ; then bash slurm/ja.sh course toy ; then bash slurm/ja.sh smoke   (HANDOFF.md, section 2)"
