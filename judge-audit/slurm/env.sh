# Sourced by every script and job (never executed). Defines where things live.
#
#   JA_PROJECT  this directory's parent (the judge-audit checkout)
#   JA_HOME     everything large: models, datasets, stores, decoding logs   ($WORKDIR/judge-audit-data)
#   JA_ENV      the Python environment                                       ($WORKDIR/judge-audit-env)
#   HF_HOME     Hugging Face cache                                           ($JA_HOME/hf)
#
# slurm/setup.sh records the three paths in work/paths.env, so that jobs do not depend on the
# login shell's variables.

JA_PROJECT="${JA_PROJECT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export JA_PROJECT
if [ -f "$JA_PROJECT/work/paths.env" ]; then
    . "$JA_PROJECT/work/paths.env"
fi
if [ -z "${JA_HOME:-}" ] || [ -z "${JA_ENV:-}" ]; then
    if [ -z "${WORKDIR:-}" ]; then
        echo "env.sh: neither work/paths.env nor \$WORKDIR is available; run 'bash slurm/ja.sh setup' on a login node first" >&2
        return 1 2>/dev/null || exit 1
    fi
    JA_HOME="${JA_HOME:-$WORKDIR/judge-audit-data}"
    JA_ENV="${JA_ENV:-$WORKDIR/judge-audit-env}"
fi
export JA_HOME JA_ENV
export HF_HOME="${HF_HOME:-$JA_HOME/hf}"
export PYTHONPATH="$JA_PROJECT/src${PYTHONPATH:+:$PYTHONPATH}"
export TOKENIZERS_PARALLELISM=false
export PYTHONUNBUFFERED=1
export MPLBACKEND=Agg

JA_LOGS="$JA_PROJECT/work/slurm_logs"
JA_TICKETS="$JA_PROJECT/work/tickets"
JA_MODULE="${JA_MODULE:-anaconda3/2023.09-0/none-none}"

ja_activate() {
    # `module` and `activate` read unset variables: relax `set -u` while they run
    local restore_u=0
    case "$-" in *u*) restore_u=1; set +u ;; esac
    if ! command -v module >/dev/null 2>&1; then
        local init
        for init in /etc/profile.d/modules.sh /etc/profile.d/lmod.sh /usr/share/Modules/init/bash; do
            if [ -r "$init" ]; then . "$init"; break; fi
        done
    fi
    if command -v module >/dev/null 2>&1; then
        module purge
        module load "$JA_MODULE"
    fi
    local status=0
    if [ -r "$JA_ENV/bin/activate" ]; then
        # shellcheck disable=SC1091
        . "$JA_ENV/bin/activate"
    else
        echo "ja_activate: no Python environment at $JA_ENV (run: bash slurm/ja.sh setup)" >&2
        status=1
    fi
    [ "$restore_u" = 1 ] && set -u
    return "$status"
}
