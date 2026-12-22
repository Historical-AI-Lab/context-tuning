# Sourced by every Skipjack job script. Paths and Slurm settings live here only.
export SFT_BASE=${SFT_BASE:-$HOME/scratch_ssci-tunder/tunder}      # the user's own space on Skipjack
export SFT_ROOT=${SFT_ROOT:-$SFT_BASE/context-tuning/sft-experiments}   # rsync'd copy of this folder
export TALKIE_SRC=${TALKIE_SRC:-$SFT_BASE/talkie}                         # rsync'd talkie repo
export WEIGHTS=${WEIGHTS:-$SFT_BASE/talkie-weights}           # staged once (stage_weights)
export RUNS=${RUNS:-$SFT_BASE/sft-runs}
export VENV=${VENV:-$SFT_BASE/envs/sft}
export HF_HOME=${HF_HOME:-$SFT_BASE/hf-cache}
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-1}         # jobs use staged weights, never the network
export PYTHONUNBUFFERED=1
source "$VENV/bin/activate"
cd "$SFT_ROOT"
mkdir -p "$RUNS"

# Nothing is written to the nodes' own disks: they are shared and can be full (job 3060512,
# 2026-12-22). Weights are read from scratch, once per run, and temp files go there too.
export TMPDIR=$SFT_BASE/tmp
mkdir -p "$TMPDIR"

# need FILE...: stop the job now if a staged file is missing
need() {
    local f
    for f in "$@"; do [ -r "$f" ] || { echo "ERROR: cannot read $f" >&2; exit 1; }; done
}
