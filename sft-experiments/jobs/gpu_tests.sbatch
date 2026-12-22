#!/bin/bash
#SBATCH -J sft-gpu-tests
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=200G
#SBATCH -t 01:00:00
#SBATCH -o %x-%j.out
# Tests 10-11 (smoke run, conversion parity) plus the CPU suite, then the GPU topology.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
export SFTTRAIN_CHECKPOINT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors
export SFTTRAIN_REFERENCE=$WEIGHTS/talkie-1930-13b-base/final.ckpt
need "$SFTTRAIN_CHECKPOINT" "$SFTTRAIN_REFERENCE"
echo "node $(hostname)"
nvidia-smi topo -m || true
python -m pytest tests/test_sfttrain.py -v -s -rs \
    -o tmp_path_retention_policy=failed      # the smoke run writes several GB
