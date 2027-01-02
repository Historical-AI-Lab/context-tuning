#!/bin/bash
#SBATCH -J cpt-smoke
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=32
#SBATCH --mem=500G
#SBATCH -t 02:00:00
#SBATCH -o %x-%j.out
# Bring-up on the real 13B model (configs/cpt_smoke.yaml): 8 steps of 256 instances (~3.8M
# tokens) on a miniature of the production schedule, a mid-run and a final bf16 save, dev scores
# on 256 instances (metadata, empty, mismatched prefixes) at start, middle and end. Then the same
# run in a second folder, stopped at the mid-run save, branched into a cooldown from that state,
# and resumed: the resumed run must reproduce the first run's losses and learning rates exactly.
# Reports seconds per step and peak memory, which size the production runs. Writes ~4 x 26.5 GB
# of models and 160 GB of state to $CPT_RUNS/smoke*/: delete them afterwards.
#   sbatch jobs/cpt_smoke.sbatch              (or --gres=gpu:2 to try two GPUs)
set -euo pipefail
source "${CPT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/cpt/train}/jobs/common.sh"
NGPU=$(nvidia-smi -L | wc -l)
echo "node $(hostname), $NGPU GPUs"
run() {
    torchrun --standalone --nproc-per-node="$NGPU" -m cpttrain.train configs/cpt_smoke.yaml \
        --checkpoint "$CKPT" --vocab "$VOCAB" --data-root "$CPT_DATA" "$@"
}
run --out-root "$CPT_RUNS/smoke"
run --out-root "$CPT_RUNS/smoke-resume" --no-eval --stop-at-tokens 1.9e6
run --out-root "$CPT_RUNS/smoke-resume" --no-eval --cooldown-tokens 1e6
run --out-root "$CPT_RUNS/smoke-resume" --no-eval
python - <<PY
import json, glob
a, = glob.glob("$CPT_RUNS/smoke/cpt-*/train_log.jsonl")
b, = [x for x in glob.glob("$CPT_RUNS/smoke-resume/cpt-*/train_log.jsonl") if "-cool" not in x]
c, = glob.glob("$CPT_RUNS/smoke-resume/cpt-*-cool*/eval/final/summary.json")
la = [json.loads(x) for x in open(a)]
lb = [json.loads(x) for x in open(b)]
print("seconds per step:", [r["sec"] for r in la])
print("losses:", [round(r["loss"], 4) for r in la])
print("lr:", [r["lr"] for r in la])
print("cooldown discrimination (bpc):", json.load(open(c))["discrimination_bpc"]["all"])
same = [(r["rows"], r["loss"], r["lr"]) for r in la] == [(r["rows"], r["loss"], r["lr"]) for r in lb]
print("resumed run reproduces the losses:", same)
raise SystemExit(0 if same else 1)
PY
