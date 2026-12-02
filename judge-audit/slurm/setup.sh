#!/bin/bash
# Run ONCE on a login node:  bash slurm/ja.sh setup
# Creates the Python environment under $WORKDIR and records the paths for the jobs.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
. slurm/env.sh

mkdir -p "$JA_HOME" "$JA_LOGS" "$JA_TICKETS"
cat > work/paths.env <<PATHS
JA_HOME="$JA_HOME"
JA_ENV="$JA_ENV"
HF_HOME="$HF_HOME"
PATHS
echo "data directory : $JA_HOME"
echo "environment    : $JA_ENV"

if command -v module >/dev/null 2>&1; then
    module purge
    module load "$JA_MODULE"
fi
python --version
if [ ! -x "$JA_ENV/bin/python" ]; then
    python -m venv "$JA_ENV"
fi
. "$JA_ENV/bin/activate"
python -m pip install --quiet --upgrade pip
# CUDA 12.6 build: newer default builds have no kernels for the V100 cards
python -m pip install --quiet "torch==${JA_TORCH_VERSION:-2.7.1}" --index-url https://download.pytorch.org/whl/cu126
python -m pip install --quiet -r requirements.txt
python - <<'PY'
import sys, torch, transformers, sklearn, numpy
print("python", sys.version.split()[0], "| torch", torch.__version__, "| transformers", transformers.__version__,
      "| scikit-learn", sklearn.__version__, "| numpy", numpy.__version__)
from judge_audit.answers import sympy_latex_available
print("sympy can parse LaTeX:", sympy_latex_available(), "(needed to compare MATH answers as expressions)")
PY
echo
echo "Setup done. Next: bash slurm/ja.sh download"
