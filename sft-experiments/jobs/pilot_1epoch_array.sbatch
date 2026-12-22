#!/bin/bash
#SBATCH -J sft-pilot-1ep
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --array=0-3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH -t 00:59:00
#SBATCH -o %x-%A_%a.out
# pilot_1epoch.sbatch as four independent one-GPU jobs, which fit into gaps in a busy queue:
#   task 0      the untouched base, scored on the dev slice (E1 + E2)
#   tasks 1-3   one-epoch LoRA, one line each of jobs/runs_pilot_1epoch.txt
#   sbatch jobs/pilot_1epoch_array.sbatch
# Don't have both versions queued: they write to the same run directories.
# To repeat one task: sbatch --array=2 jobs/pilot_1epoch_array.sbatch
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=jobs/runs_pilot_1epoch.txt
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors      # the file LoRA starts from
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST"
K=$SLURM_ARRAY_TASK_ID
if [ "$K" -eq 0 ]; then
    python -m sfttrain.score --model talkie-1930-13b-base --on dev \
        --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
        --out "$RUNS/baselines-dev/talkie-1930-13b-base" --device cuda
else
    mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
    [ "$K" -le "${#RUNLINES[@]}" ] || { echo "ERROR: no run for task $K" >&2; exit 1; }
    # shellcheck disable=SC2086
    python -m sfttrain.train configs/sft_lora_v1.yaml ${RUNLINES[$((K - 1))]} \
        --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" --out-root "$RUNS"
fi
echo "task $K finished"
