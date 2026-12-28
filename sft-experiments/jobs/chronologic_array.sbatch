#!/bin/bash
#SBATCH -J chronologic
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --array=0-3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH -t 01:30:00
#SBATCH -o %x-%A_%a.out
# Chronologic-EN likelihood evaluation (main plan, phase IV), one one-GPU job per model:
#   task 0      model A, the untouched Talkie-1930 base
#   tasks 1-3   model H, full set, seeds 0, 1, 2 (adapter merged into the bf16 base)
# Each task writes three Chronologic reports (scorings published, fixed, sft; see
# sfttrain/chronologic.py) to $RUNS/chronologic/. Needs the Chronologic-EN checkout at
# $SFT_BASE/Chronologic-EN with the withheld benchmark copied into its booksample/.
#   sbatch jobs/chronologic_array.sbatch
set -euo pipefail
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
CHRONO=${CHRONO:-$SFT_BASE/Chronologic-EN}
BENCH=$CHRONO/booksample/chronologic_en_1.0.jsonl
CKPT=$WEIGHTS/talkie-1930-13b-base-bf16.safetensors
need "$CKPT" "$WEIGHTS/vocab.txt" "$BENCH" "$CHRONO/evalcode/benchmark_evaluation.py"
python -c "import httpx, scipy" || { echo "ERROR: pip install httpx scipy into $VENV" >&2; exit 1; }
K=$SLURM_ARRAY_TASK_ID
if [ "$K" -eq 0 ]; then
    NAME=A-talkie-1930-13b-base; ADAPTER=()
else
    SEED=$((K - 1))
    DIRS=("$RUNS"/H-full-q1-s${SEED}-*/)
    [ "${#DIRS[@]}" -eq 1 ] && [ -d "${DIRS[0]}" ] || { echo "ERROR: need one run H-full-q1-s${SEED}-* in $RUNS" >&2; exit 1; }
    NAME=$(basename "${DIRS[0]}")
    ADAPTER=(--adapter "${DIRS[0]}ckpt/epoch1.safetensors")
    need "${DIRS[0]}ckpt/epoch1.safetensors" "${DIRS[0]}ckpt/epoch1.json"
fi
python -m sfttrain.chronologic --chrono-repo "$CHRONO" --benchmark "$BENCH" \
    --checkpoint "$CKPT" --vocab "$WEIGHTS/vocab.txt" ${ADAPTER[@]+"${ADAPTER[@]}"} \
    --name "$NAME" --out "$RUNS/chronologic" --device cuda
echo "task $K finished"
