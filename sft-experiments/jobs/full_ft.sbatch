#!/bin/bash
#SBATCH -J sft-full
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=64
#SBATCH --mem=500G
#SBATCH -t 12:00:00
#SBATCH -o %x-%j.out
# Full fine-tuning runs, one after another, each spread over all the job's GPUs.
#   sbatch jobs/full_ft.sbatch jobs/runs_full_pilot.txt
# Each line of the run list holds train_fsdp.py arguments. Re-submitting the same list resumes
# unfinished runs and skips finished ones.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=${1:?run list}
CKPT=$WEIGHTS/talkie-1930-13b-base/final.ckpt
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST"
NGPU=$(nvidia-smi -L | wc -l)
export OMP_NUM_THREADS=8
mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
failed=0
for line in "${RUNLINES[@]}"; do
    echo "== $line"
    # shellcheck disable=SC2086
    torchrun --standalone --nproc-per-node="$NGPU" -m sfttrain.train_fsdp \
        configs/sft_full_v1.yaml $line --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
        --out-root "$RUNS" || { echo "FAILED: $line"; failed=1; }
done
[ "$failed" = 0 ] && echo "all runs finished"
exit "$failed"
