#!/bin/bash
#SBATCH -J stage-weights
#SBATCH -A ssci-tunder
#SBATCH --qos=ssci
#SBATCH -p b200
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=200G
#SBATCH -t 03:00:00
#SBATCH -o %x-%j.out
# Once: download the three baselines into scratch and write the bf16 safetensors for LoRA.
# (Uses a GPU slot only because no CPU partition is known; the GPU sits idle.)
set -euo pipefail
# Slurm runs a spooled copy of this script, so find common.sh through SFT_ROOT
source "${SFT_ROOT:-$HOME/scratch_ssci-tunder/tunder/context-tuning/sft-experiments}/jobs/common.sh"
export HF_HUB_OFFLINE=0
mkdir -p "$WEIGHTS"
python - <<'PY'
import json, os
from pathlib import Path
from huggingface_hub import hf_hub_download
from sfttrain.model_ext import convert_checkpoint, file_sha256
W = Path(os.environ["WEIGHTS"])
files = {"talkie-1930-13b-base": ["final.ckpt", "vocab.txt"],
         "talkie-1930-13b-it": ["rl-refined.pt", "vocab.txt"],
         "talkie-web-13b-base": ["base.ckpt", "vocab.txt"]}
paths = {f"{m}/{f}": hf_hub_download(f"talkie-lm/{m}", f) for m, fs in files.items() for f in fs}
for k, p in paths.items():
    (W / k).parent.mkdir(parents=True, exist_ok=True)
    if not (W / k).exists():
        os.symlink(p, W / k)
out = W / "talkie-1930-13b-base-bf16.safetensors"
if not out.exists():
    convert_checkpoint(W / "talkie-1930-13b-base/final.ckpt", out)
(W / "vocab.txt").unlink(missing_ok=True)
os.symlink(W / "talkie-1930-13b-base/vocab.txt", W / "vocab.txt")
hashes = {str(p.relative_to(W)): file_sha256(p) for p in sorted(W.rglob("*")) if p.is_file() or p.is_symlink()}
(W / "SHA256.json").write_text(json.dumps(hashes, indent=2))
print(json.dumps(hashes, indent=2))
PY
