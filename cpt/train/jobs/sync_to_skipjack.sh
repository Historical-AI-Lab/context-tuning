#!/bin/bash
# Run on the Mac: copy cpt/train (code, configs, jobs, tests) to Skipjack, and with --data also
# cpt/data (3.7 GB). sft-experiments and talkie are copied by sft-experiments/jobs/sync_to_skipjack.sh,
# which must have run since the last change to sfttrain.
#   bash cpt/train/jobs/sync_to_skipjack.sh USER@LOGIN-HOST [--data] [extra rsync args, e.g. -n]
# Nothing is ever deleted on the far side. At the default 200 KB/s (the rate that kept uploads
# from freezing on 2026-12-21) the data take about five hours; BWLIMIT=0 removes the limit.
set -euo pipefail
REMOTE=${REMOTE:-scratch_ssci-tunder/tunder}      # relative to the Skipjack home directory
HOST=${1:?usage: sync_to_skipjack.sh USER@LOGIN-HOST [--data] [rsync args]}
shift
DATA=false
if [ "${1:-}" = "--data" ]; then DATA=true; shift; fi
TRAIN=$(cd "$(dirname "$0")/.." && pwd)
REPO=$(cd "$TRAIN/../.." && pwd)
dirty=false
git -C "$REPO" diff --quiet HEAD -- cpt/train sft-experiments/sfttrain || dirty=true
[ "$dirty" = false ] || echo "WARNING: uncommitted edits in cpt/train or sfttrain" >&2
printf '{"commit": "%s", "dirty": %s, "synced": "%s"}\n' \
    "$(git -C "$REPO" rev-parse HEAD)" "$dirty" "$(date +%Y-%m-%dT%H:%M:%S)" > "$TRAIN/SOURCE.json"
EX=(--exclude .git --exclude __pycache__ --exclude .pytest_cache --exclude .DS_Store --exclude runs/)
SSH="ssh -o ControlMaster=auto -o ControlPath=~/.ssh/cpt-%C -o ControlPersist=120
     -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -o IPQoS=none"
SSH=$(echo $SSH)
OPTS=(-av --partial --timeout=60 --bwlimit="${BWLIMIT:-200}" --progress -e "$SSH")
trap '[ $? -eq 0 ] && echo "ALL COPIED" || echo "INCOMPLETE: run the same command again" >&2
      $SSH -O exit "$HOST" 2>/dev/null || true' EXIT
rsync "${OPTS[@]}" "${EX[@]}" "$@" --rsync-path="mkdir -p $REMOTE/context-tuning/cpt/train && rsync" \
    "$TRAIN/" "$HOST:$REMOTE/context-tuning/cpt/train/"
if [ "$DATA" = true ]; then
    rsync "${OPTS[@]}" "${EX[@]}" "$@" --rsync-path="mkdir -p $REMOTE/context-tuning/cpt/data && rsync" \
        "$REPO/cpt/data/" "$HOST:$REMOTE/context-tuning/cpt/data/"
fi
