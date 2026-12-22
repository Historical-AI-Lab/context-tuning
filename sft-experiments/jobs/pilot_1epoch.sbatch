#!/bin/bash
#SBATCH -J sft-pilot-1ep
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=64
#SBATCH --mem=500G
#SBATCH -t 02:00:00
#SBATCH -o %x-%j.out
# Four tasks side by side, one GPU each:
#   GPU 0      the untouched base, scored on the dev slice (E1 + E2): the pilot's "before"
#   GPUs 1-3   one-epoch LoRA at three learning rates (jobs/runs_pilot_1epoch.txt)
#   sbatch jobs/pilot_1epoch.sbatch
# Re-submitting resumes unfinished LoRA runs, skips finished ones, and scores the base again.
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
LIST=jobs/runs_pilot_1epoch.txt
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors      # the file LoRA starts from
need "$CKPT" "$WEIGHTS/vocab.txt" "$LIST"
LOG=$RUNS/pilot1ep-$SLURM_JOB_ID
mapfile -t RUNLINES < <(grep -v '^\s*#' "$LIST" | grep -v '^\s*$')
NGPU=$(nvidia-smi -L | wc -l)
[ "$NGPU" -gt "${#RUNLINES[@]}" ] || { echo "ERROR: $NGPU GPUs for $((${#RUNLINES[@]} + 1)) tasks" >&2; exit 1; }

pids=()
names=()
CUDA_VISIBLE_DEVICES=0 python -m sfttrain.score --model talkie-1930-13b-base --on dev \
    --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
    --out "$RUNS/baselines-dev/talkie-1930-13b-base" --device cuda > "$LOG-base.log" 2>&1 &
pids+=($!)
names+=("base on dev slice")
for k in "${!RUNLINES[@]}"; do
    # shellcheck disable=SC2086
    CUDA_VISIBLE_DEVICES=$((k + 1)) python -m sfttrain.train configs/sft_lora_v1.yaml \
        ${RUNLINES[$k]} --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" \
        --out-root "$RUNS" > "$LOG-lora$k.log" 2>&1 &
    pids+=($!)
    names+=("${RUNLINES[$k]}")
done
failed=0
for i in "${!pids[@]}"; do
    if wait "${pids[$i]}"; then echo "ok:     ${names[$i]}"
    else echo "FAILED: ${names[$i]}"; failed=1; fi
done
tail -n 15 "$LOG"-*.log
exit $failed          # any task that crashed marks the whole job FAILED
