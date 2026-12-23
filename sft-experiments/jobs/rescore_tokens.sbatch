#!/bin/bash
#SBATCH -J sft-tokens
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH -t 00:59:00
#SBATCH -o %x-%j.out
# Per-token scores for the base and every LoRA pilot checkpoint, on the dev slice. No training.
#   sbatch jobs/rescore_tokens.sbatch
# Re-submitting skips the models already done.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors
need "$CKPT" "$WEIGHTS/vocab.txt"
python -m sfttrain.rescore --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" --device cuda \
    --on dev --base-out "$RUNS/baselines-dev/talkie-1930-13b-base" "$RUNS"/pilot-*
