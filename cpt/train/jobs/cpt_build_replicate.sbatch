#!/bin/bash
#SBATCH -J cpt-replicate
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --nodes=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH -t 01:00:00
#SBATCH -o %x-%j.out
# Builds the replicate corpus for runs 4a and 4b from the uploaded cpt/data: Y then X, each half
# in a fresh stratified order (cpttrain/replicate.py). No GPU work; about 20 s of ordering and a
# few minutes of reading and writing 3.7 GB. The order hash it prints must equal the one in
# cpt/train/README.md (built locally from the same data).
#   sbatch jobs/cpt_build_replicate.sbatch
set -euo pipefail
source "${CPT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/cpt/train}/jobs/common.sh"
OUT=${REP_DATA:-$SFT_BASE/context-tuning/cpt/data_rep}
python -m cpttrain.replicate --src "$CPT_DATA" --out "$OUT"
python -c "import json; print('order_sha256', json.load(open('$OUT/manifest.json'))['order_sha256'])"
