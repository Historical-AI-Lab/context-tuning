#!/bin/bash
#SBATCH -J sft-model-h
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --array=0-6
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH -t 01:30:00
#SBATCH -o %x-%A_%a.out
# Model H: Talkie-1930 base + LoRA on the naturalistic SFT set, one one-GPU job per task.
#   task 0      the untouched base, scored on the eval set in H's layout (E1 + E2), so H
#               can be compared with it question by question
#   tasks 1-6   one line each of jobs/runs_model_h.txt, trained and then scored on the eval set
#   sbatch jobs/model_h_array.sbatch
# A task that runs out of time resumes from its last saved state when resubmitted:
#   sbatch --array=3 jobs/model_h_array.sbatch
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=jobs/runs_model_h.txt
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors      # the file LoRA starts from
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST" data/eval_variants_date_v1.parquet
K=$SLURM_ARRAY_TASK_ID
if [ "$K" -eq 0 ]; then
    python -m sfttrain.score --model talkie-1930-13b-base --on eval --format context \
        --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
        --out "$RUNS/baselines/talkie-1930-13b-base-context" --device cuda
else
    mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
    [ "$K" -le "${#RUNLINES[@]}" ] || { echo "ERROR: no run for task $K" >&2; exit 1; }
    # shellcheck disable=SC2086
    python -m sfttrain.train configs/sft_lora_h.yaml ${RUNLINES[$((K - 1))]} \
        --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" --out-root "$RUNS"
fi
echo "task $K finished"
