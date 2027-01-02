#!/bin/bash
#SBATCH -J cpt
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=32
#SBATCH --mem=500G
#SBATCH -t 12:00:00
#SBATCH -o %x-%A_%a.out
# One CPT run as a chain of 12-hour jobs. Each task resumes the run from its saved state, trains
# for up to MAX_MINUTES (default 600), saves state and exits; a task that finds the run finished
# exits at once. Submit as a throttled array so the tasks run one after another:
#   sbatch --array=0-3%1 -J cpt-E jobs/cpt_run.sbatch configs/cpt_metadata.yaml
#   sbatch --array=0-3%1 -J cpt-C jobs/cpt_run.sbatch configs/cpt_metadataless.yaml
#   sbatch --array=0-3%1 -J cpt-G jobs/cpt_run.sbatch configs/cpt_model_g.yaml
# Runs 4a and 4b (replicate corpus, built by jobs/cpt_build_replicate.sbatch) stop at the half:
#   sbatch --array=0-2%1 -J cpt-E-rep jobs/cpt_run.sbatch configs/cpt_metadata_rep.yaml --stop-at-half
#   sbatch --array=0-2%1 -J cpt-C-rep jobs/cpt_run.sbatch configs/cpt_metadataless_rep.yaml --stop-at-half
# and finish later when submitted again without --stop-at-half.
# The data folder is the config's data_root. Extra arguments go to cpttrain.train.
set -euo pipefail
source "${CPT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/cpt/train}/jobs/common.sh"
CFG=${1:?config}
shift
need "$CFG"
NGPU=$(nvidia-smi -L | wc -l)
echo "== $CFG on $(hostname), $NGPU GPUs, task ${SLURM_ARRAY_TASK_ID:-none}"
torchrun --standalone --nproc-per-node="$NGPU" -m cpttrain.train "$CFG" \
    --checkpoint "$CKPT" --vocab "$VOCAB" --out-root "$CPT_RUNS" \
    --max-minutes "${MAX_MINUTES:-600}" "$@"
