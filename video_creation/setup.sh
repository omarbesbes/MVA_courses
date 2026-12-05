#!/usr/bin/env bash
# Install everything needed to make explanation videos, then test the whole chain on the demo film.
#
#   bash video_creation/setup.sh
#
# Run it on every new machine or container (a cloud container starts empty). On a machine that is already
# set up it is quick: it skips what is there. The steps:
#   1. system packages with apt: LaTeX, ffmpeg, Cairo, Pango, the Inter font (needs root or sudo)
#   2. a Python environment in .venv with the packages of requirements.txt
#   3. the models: Kokoro-82M (the voice, about 350 MB) and faster-whisper small.en (the speech check,
#      about 450 MB)
#   4. env.sh, to source in every shell:  source video_creation/env.sh
#   5. selftest.sh: render the demo film in a temporary copy of template/ and run every check on it
# Options (environment variables): SKIP_APT=1  SKIP_TEST=1  PYTHON=python3.12  VENV=dir  MODELS=dir
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${VENV:-$HERE/.venv}"
MODELS="${MODELS:-$HERE/models}"
PYTHON="${PYTHON:-python3}"
LOG="$HERE/setup.log"
: > "$LOG"
step() { printf '\n== %s\n' "$*"; }
fail() { echo "!! $*"; echo "!! details in $LOG"; exit 1; }

# ---------------------------------------------------------------- 1. system packages
APT_PACKAGES=(
  build-essential python3-dev python3-venv pkg-config libcairo2-dev libpango1.0-dev   # drawing and text
  ffmpeg                                                                              # video, audio, checks
  texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended
  texlive-science cm-super dvisvgm                                                    # formulas
)
step "1/5 system packages"
if [ "${SKIP_APT:-0}" = 1 ]; then
  echo "skipped (SKIP_APT=1)"
elif command -v apt-get > /dev/null; then
  SUDO=""
  [ "$(id -u)" = 0 ] || SUDO="sudo"
  export DEBIAN_FRONTEND=noninteractive
  echo "apt-get install (the LaTeX packages are large: this can take several minutes)"
  NOROOT="without root or sudo, install the packages listed in setup.sh yourself, then run with SKIP_APT=1"
  $SUDO apt-get update >> "$LOG" 2>&1 || fail "apt-get update failed ($NOROOT)"
  $SUDO apt-get install -y "${APT_PACKAGES[@]}" >> "$LOG" 2>&1 || fail "apt-get install failed ($NOROOT)"
  # the font of template/common.py (FONT); without it, text silently falls back to another font
  $SUDO apt-get install -y fonts-inter >> "$LOG" 2>&1 \
    || echo "!! fonts-inter is not available: install the Inter font another way, or change FONT in common.py"
  echo "done"
else
  echo "!! no apt-get: install these packages (or their equivalents) yourself, following Manim's installation guide:"
  printf '   %s\n' "${APT_PACKAGES[@]}" fonts-inter
fi
for tool in latex dvisvgm ffmpeg ffprobe fc-list curl sha256sum; do
  command -v "$tool" > /dev/null || fail "$tool is missing"
done
fc-list : family | grep -iE '(^|,)Inter(,|$)' > /dev/null \
  || echo "!! the Inter font is not installed: text will use another font"

# ---------------------------------------------------------------- 2. Python environment
step "2/5 Python environment: $VENV"
"$PYTHON" -c 'import sys; assert sys.version_info >= (3, 10)' 2> /dev/null \
  || fail "$PYTHON is missing or older than 3.10: set PYTHON to a newer one (for example PYTHON=python3.12)"
if [ ! -x "$VENV/bin/python" ]; then
  "$PYTHON" -m venv "$VENV" >> "$LOG" 2>&1 || fail "could not create the environment (is python3-venv installed?)"
fi
PY="$VENV/bin/python"
PIP=("$PY" -m pip install --disable-pip-version-check --retries 5 --timeout 60)
"${PIP[@]}" --upgrade pip >> "$LOG" 2>&1 || fail "could not upgrade pip"
if "${PIP[@]}" -r "$HERE/requirements.txt" >> "$LOG" 2>&1; then
  echo "installed the tested versions (requirements.txt)"
else
  echo "!! the tested versions did not install (another Python version?): installing the latest versions instead."
  echo "!! Read the self-test results carefully."
  "${PIP[@]}" manim kokoro-onnx soundfile scipy faster-whisper >> "$LOG" 2>&1 || fail "pip install failed"
fi
"$PY" -c "import manim, kokoro_onnx, faster_whisper, soundfile, scipy; print('manim', manim.__version__)" \
  2>> "$LOG" || fail "the Python packages do not import"

# ---------------------------------------------------------------- 3. models
step "3/5 models: $MODELS"
mkdir -p "$MODELS"
KOKORO_URL="https://huggingface.co/fastrtc/kokoro-onnx/resolve/main"
fetch() {  # fetch FILE SHA256: download a Kokoro file unless it is already there, and verify it
  local f="$MODELS/$1"
  if [ -f "$f" ] && echo "$2  $f" | sha256sum -c --status; then
    echo "$1: already there"
    return
  fi
  curl -fsSL --retry 4 --retry-delay 5 -o "$f.part" "$KOKORO_URL/$1" 2>> "$LOG" \
    || fail "could not download $KOKORO_URL/$1"
  echo "$2  $f.part" | sha256sum -c --status \
    || fail "$1: wrong checksum (incomplete download, or the file changed upstream)"
  mv "$f.part" "$f"
  echo "$1: downloaded"
}
fetch kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
fetch voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
"$PY" - "$MODELS/asr" << 'EOF' 2>> "$LOG" || fail "could not get the speech-recognition model"
import sys
from faster_whisper import WhisperModel
WhisperModel("small.en", device="cpu", compute_type="int8", download_root=sys.argv[1])
print("faster-whisper small.en: ready")
EOF

# ---------------------------------------------------------------- 4. env.sh
step "4/5 env.sh"
cat > "$HERE/env.sh" << EOF
# Written by setup.sh for this machine. In every shell that makes videos:
#   source $HERE/env.sh
. "$VENV/bin/activate"
# where make_voice.py finds the voice model, and tools/asr_check.py the speech-recognition model
export KOKORO_DIR="$MODELS"
export ASR_MODEL_DIR="$MODELS/asr"
# start a film with:  cp -r "\$VIDEO_TEMPLATE" path/to/project/video
export VIDEO_TEMPLATE="$HERE/template"
EOF
echo "wrote $HERE/env.sh"

# ---------------------------------------------------------------- 5. self-test
step "5/5 self-test"
if [ "${SKIP_TEST:-0}" = 1 ]; then
  echo "skipped (SKIP_TEST=1). Run it later:  bash $HERE/selftest.sh"
else
  bash "$HERE/selftest.sh"
fi

cat << EOF

Ready. In every new shell:
  source $HERE/env.sh
Start each film from a copy of the template, next to the material it explains:
  cp -r "\$VIDEO_TEMPLATE" path/to/project/video
Before writing anything, read $HERE/INSTRUCTIONS.md completely.
EOF
