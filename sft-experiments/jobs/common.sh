# Sourced by every Skipjack job script. Paths and Slurm settings live here only.
export SFT_ROOT=${SFT_ROOT:-$HOME/context-tuning/sft-experiments}   # rsync'd copy of this folder
export TALKIE_SRC=${TALKIE_SRC:-$HOME/talkie}                         # rsync'd talkie repo
export WEIGHTS=${WEIGHTS:-$HOME/scratch_ssci-tunder/talkie}           # staged once (stage_weights)
export RUNS=${RUNS:-$HOME/scratch_ssci-tunder/sft-runs}
export VENV=${VENV:-$HOME/envs/sft}
export HF_HOME=${HF_HOME:-$HOME/scratch_ssci-tunder/hf-cache}
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-1}         # jobs use staged weights, never the network
export PYTHONUNBUFFERED=1
source "$VENV/bin/activate"
cd "$SFT_ROOT"
mkdir -p "$RUNS"

# Node-local weights are private to this job and removed when it ends (the disk is shared).
LOCAL_WEIGHTS=${TMPDIR:-/tmp}/sft-weights-${SLURM_JOB_ID:-$$}
trap 'rm -rf "$LOCAL_WEIGHTS"' EXIT

# copy_local FILE: copy a staged file to node-local NVMe ($TMPDIR) once per job; prints path
copy_local() {
    local src=$1 dst=$LOCAL_WEIGHTS/$(basename "$1")
    mkdir -p "$(dirname "$dst")"
    [ -f "$dst" ] || cp "$src" "$dst"
    echo "$dst"
}
