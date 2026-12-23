#!/bin/bash
#SBATCH -J sft-full
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --array=0-2
#SBATCH --nodes=1
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=16
#SBATCH --mem=300G
#SBATCH -t 03:00:00
#SBATCH -o %x-%A_%a.out
# Full fine-tuning runs, one 2-GPU job each, which fit a busy queue better than one big job.
#   sbatch jobs/full_ft_array.sbatch jobs/runs_full_pilot.txt
# Task k runs line k+1 of the list; for another length of list: sbatch --array=0-N ...
# No resume state is written (--no-state): re-submitting skips finished runs and starts
# unfinished ones over.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=${1:?run list}
CKPT=$WEIGHTS/talkie-1930-13b-base/final.ckpt
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST"
export OMP_NUM_THREADS=8
mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
K=$SLURM_ARRAY_TASK_ID
[ "$K" -lt "${#RUNLINES[@]}" ] || { echo "ERROR: no run for task $K" >&2; exit 1; }
echo "== ${RUNLINES[$K]}"
# shellcheck disable=SC2086
torchrun --standalone --nproc-per-node=2 -m sfttrain.train_fsdp \
    configs/sft_full_v1.yaml ${RUNLINES[$K]} --no-state --checkpoint "$CKPT" \
    --vocab "$WEIGHTS/vocab.txt" --out-root "$RUNS"
echo "task $K finished"
