#!/bin/bash
# Run on the Mac: copy this folder and the talkie repo to Skipjack.
#   bash sft-experiments/jobs/sync_to_skipjack.sh USER@LOGIN-HOST [extra rsync args, e.g. -n]
# Nothing is ever deleted on the far side.
set -euo pipefail
REMOTE=${REMOTE:-scratch_ssci-tunder/tunder}      # relative to the Skipjack home directory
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
# One login for both copies. Unthrottled uploads froze twice (2026-12-21) with replies still
# arriving, so the timeouts below did not fire; the same copy at 200 KB/s went through. If the
# progress line stops for a minute, press Ctrl-C and re-run: finished files are not re-sent.
SSH="ssh -o ControlMaster=auto -o ControlPath=~/.ssh/sft-%C -o ControlPersist=120
     -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -o IPQoS=none"
SSH=$(echo $SSH)
OPTS=(-av --partial --timeout=60 --bwlimit=200 --progress -e "$SSH")
trap '[ $? -eq 0 ] && echo "ALL COPIED" || echo "INCOMPLETE: run the same command again" >&2
      $SSH -O exit "$HOST" 2>/dev/null || true' EXIT
rsync "${OPTS[@]}" "${EX[@]}" "$@" --rsync-path="mkdir -p $REMOTE/context-tuning/sft-experiments && rsync" \
    "$SFT/" "$HOST:$REMOTE/context-tuning/sft-experiments/"
rsync "${OPTS[@]}" "${EX[@]}" "$@" --rsync-path="mkdir -p $REMOTE/talkie && rsync" "$TALKIE/" "$HOST:$REMOTE/talkie/"
# The structured-sft dataset (gitignored parquets, rebuilt by structured-sft/assemble.py)
STRUCT=$SFT/../structured-sft/data
if [ -f "$STRUCT/structured_instances.parquet" ]; then
    rsync "${OPTS[@]}" "${EX[@]}" "$@" --rsync-path="mkdir -p $REMOTE/context-tuning/structured-sft/data && rsync" \
        "$STRUCT/" "$HOST:$REMOTE/context-tuning/structured-sft/data/"
else
    echo "WARNING: $STRUCT/structured_instances.parquet not built; structured runs will fail" >&2
fi
