#!/bin/bash
# Run on the Mac: copy this folder and the talkie repo to Skipjack.
#   bash sft-experiments/jobs/sync_to_skipjack.sh USER@LOGIN-HOST [extra rsync args, e.g. -n]
# Nothing is ever deleted on the far side.
set -euo pipefail
HOST=${1:?usage: sync_to_skipjack.sh USER@LOGIN-HOST [rsync args]}
shift
SFT=$(cd "$(dirname "$0")/.." && pwd)
TALKIE=${TALKIE:-$SFT/../../talkie}
for f in instances.parquet eval_variants_date_v1.parquet dev_slice_v1.csv; do
    [ -f "$SFT/data/$f" ] || { echo "missing data/$f" >&2; exit 1; }
done
dirty=false
git -C "$SFT" diff --quiet HEAD -- . || dirty=true
[ "$dirty" = false ] || echo "WARNING: uncommitted edits in sft-experiments" >&2
printf '{"commit": "%s", "dirty": %s, "talkie_commit": "%s", "synced": "%s"}\n' \
    "$(git -C "$SFT" rev-parse HEAD)" "$dirty" "$(git -C "$TALKIE" rev-parse HEAD)" \
    "$(date +%Y-%m-%dT%H:%M:%S)" > "$SFT/SOURCE.json"
EX=(--exclude .git --exclude .venv --exclude __pycache__ --exclude .pytest_cache
    --exclude .DS_Store --exclude runs/ --exclude instances.csv)
rsync -av "${EX[@]}" "$@" --rsync-path="mkdir -p context-tuning/sft-experiments && rsync" \
    "$SFT/" "$HOST:context-tuning/sft-experiments/"
rsync -av "${EX[@]}" "$@" --rsync-path="mkdir -p talkie && rsync" "$TALKIE/" "$HOST:talkie/"
