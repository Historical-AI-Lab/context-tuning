#!/bin/bash
#SBATCH -J sft-lora
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:8
#SBATCH --cpus-per-task=128
#SBATCH --mem=1000G
#SBATCH -t 1-00:00:00
#SBATCH -o %x-%j.out
# Several LoRA runs per job (the queue, not GPU time, is the constraint).
#   sbatch jobs/lora_pack.sbatch jobs/runs_pilot.txt
# Each line of the run list holds train.py arguments; runs go round-robin onto the
# allocated GPUs, one at a time per GPU. Re-submitting the same list resumes unfinished
# runs and skips finished ones (train.py resumes from state.pt).
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=${1:?run list}
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST"
NGPU=$(nvidia-smi -L | wc -l)
mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
for g in $(seq 0 $((NGPU - 1))); do
    (
        for ((k = g; k < ${#RUNLINES[@]}; k += NGPU)); do
            # shellcheck disable=SC2086
            CUDA_VISIBLE_DEVICES=$g python -m sfttrain.train configs/sft_lora_v1.yaml \
                ${RUNLINES[$k]} --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
                --out-root "$RUNS" >> "$RUNS/pack-$SLURM_JOB_ID-gpu$g.log" 2>&1 \
                || echo "FAILED: ${RUNLINES[$k]}" >> "$RUNS/pack-$SLURM_JOB_ID-gpu$g.log"
        done
    ) &
done
wait
if grep -h FAILED "$RUNS"/pack-"$SLURM_JOB_ID"-gpu*.log; then exit 1; fi
echo "all runs finished"
