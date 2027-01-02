# Sourced by every CPT job script. Reuses the SFT setup (venv, scratch paths, TMPDIR, `need`),
# then moves to the rsync'd copy of cpt/train. Everything lives under ~/scratch_ssci-tunder/tunder/.
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
export CPT_ROOT=${CPT_ROOT:-$SFT_BASE/context-tuning/cpt/train}     # rsync'd copy of cpt/train
export CPT_DATA=${CPT_DATA:-$SFT_BASE/context-tuning/cpt/data}      # the user's upload of cpt/data
export CPT_RUNS=${CPT_RUNS:-$SFT_BASE/cpt-runs}
export CKPT=${CKPT:-$WEIGHTS/talkie-1930-13b-base/final.ckpt}        # fp32, as for full fine-tuning
export VOCAB=${VOCAB:-$WEIGHTS/vocab.txt}
mkdir -p "$CPT_RUNS"
cd "$CPT_ROOT"
need "$CKPT" "$VOCAB" "$CPT_DATA/manifest.json" "$CPT_DATA/text/train-00108.parquet" \
    "$CPT_DATA/text/dev-00001.parquet" "$CPT_DATA/mismatched/dev-00001.parquet"
export OMP_NUM_THREADS=8
