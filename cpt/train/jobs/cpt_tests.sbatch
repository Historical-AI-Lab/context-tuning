#!/bin/bash
#SBATCH -J cpt-tests
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH -t 00:30:00
#SBATCH -o %x-%j.out
# The CPU test suite on Skipjack's own environment (synthetic shards, tiny model), plus an
# alignment check of the uploaded shards. No training of the real model.
set -euo pipefail
source "${CPT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/cpt/train}/jobs/common.sh"
python -m pytest tests -q -rs
python - <<PY
import cpttrain
from cpttrain import data as CD
for split in CD.SPLITS:
    for v in CD.VARIANTS:
        sh = CD.shard_list("$CPT_DATA", split, v)
        print(split, v, len(sh), "shards", sum(s.n_rows for s in sh), "rows")
PY
