#!/bin/bash
#SBATCH -J cpt-pilot
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=32
#SBATCH --mem=500G
#SBATCH -t 08:00:00
#SBATCH -o %x-%A_%a.out
# The learning-rate pilot (sequence-of-training.md): run 1 (configs/cpt_metadata.yaml) with
# three peak rates, each trained to 100M tokens on the production schedule (warmup to 40M, then
# the peak) and stopped there with its state saved; then a throwaway 20M-token decay to 0.1x from
# that state, scored on dev. Compare eval/tok0100M and <run>-cool20000000/eval/final across the
# three: empty-prefix bpc (forgetting), metadata bpc, and discrimination (metadata vs mismatched).
#   sbatch --array=0-2 jobs/cpt_pilot.sbatch
# Then set lr: in the three production configs (and the two _rep configs) to the chosen rate and
# submit run 1 as usual: it resumes from the chosen candidate's 100M state, since a stopped run
# has the same run id. Delete the other two candidates' run folders (~210 GB each).
set -euo pipefail
source "${CPT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/cpt/train}/jobs/common.sh"
LRS=(5e-6 1e-5 2e-5)
LR=${LRS[${SLURM_ARRAY_TASK_ID:?submit as an array, 0-2}]}
NGPU=$(nvidia-smi -L | wc -l)
echo "== pilot lr $LR on $(hostname), $NGPU GPUs"
run() {
    torchrun --standalone --nproc-per-node="$NGPU" -m cpttrain.train configs/cpt_metadata.yaml \
        --checkpoint "$CKPT" --vocab "$VOCAB" --out-root "$CPT_RUNS" --lr "$LR" "$@"
}
LOG=$(mktemp)
run --stop-at-tokens 1e8 | tee "$LOG"
# branch only from the 100M state, never from a state saved earlier by a time limit
grep -qE "stopped at step|already stopped at step" "$LOG" || { echo "did not reach 100M"; exit 1; }
run --cooldown-tokens 2e7
