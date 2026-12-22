#!/bin/bash
#SBATCH -J sft-baselines
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:3
#SBATCH --cpus-per-task=48
#SBATCH --mem=400G
#SBATCH -t 04:00:00
#SBATCH -o %x-%j.out
# D8: E1 + E2 for the three baselines, one GPU each, in parallel.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
declare -A CKPT=([talkie-1930-13b-base]=final.ckpt [talkie-1930-13b-it]=rl-refined.pt
                 [talkie-web-13b-base]=base.ckpt)
i=0
pids=()
for m in talkie-1930-13b-base talkie-1930-13b-it talkie-web-13b-base; do
    CUDA_VISIBLE_DEVICES=$i python -m sfttrain.score --model "$m" \
        --checkpoint "$WEIGHTS/$m/${CKPT[$m]}" --vocab "$WEIGHTS/$m/vocab.txt" \
        --out "$RUNS/baselines/$m" --device cuda > "$RUNS/baselines-$m.log" 2>&1 &
    pids+=($!)
    i=$((i + 1))
done
failed=0
for p in "${pids[@]}"; do wait "$p" || failed=1; done
tail -n 15 "$RUNS"/baselines-*.log
exit $failed          # a baseline that crashed marks the whole job FAILED
