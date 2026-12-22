#!/bin/bash
#SBATCH -J sft-full-test
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=32
#SBATCH --mem=300G
#SBATCH -t 02:00:00
#SBATCH -o %x-%j.out
# Test 13: full fine-tuning on the real model, 20 steps, with a stop and a resume, after the
# CPU versions of the same checks. Prints the GPU topology (is there NVLink?).
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
export SFTTRAIN_REFERENCE=$WEIGHTS/talkie-1930-13b-base/final.ckpt
need "$SFTTRAIN_REFERENCE" "$WEIGHTS/vocab.txt"
echo "node $(hostname)"
nvidia-smi topo -m || true
# writes ~190 GB under $TMPDIR; pytest removes it if the test passes, keeps it if not
python -m pytest tests/test_fsdp.py -v -s -rs -o tmp_path_retention_policy=failed
