#!/bin/bash
# Run once on the Skipjack login node: make the Python environment.
set -euo pipefail
SFT_BASE=${SFT_BASE:-$HOME/scratch_ssci-tunder/tunder}
VENV=${VENV:-$SFT_BASE/envs/sft}
TALKIE_SRC=${TALKIE_SRC:-$SFT_BASE/talkie}
export PATH="$HOME/.local/bin:$PATH"        # where the uv installer puts it
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv --python 3.12 "$VENV"
source "$VENV/bin/activate"
# PyTorch wheels bundle their own CUDA runtime; driver 595.71 supports up to CUDA 13.2
uv pip install torch --index-url https://download.pytorch.org/whl/cu128
uv pip install -e "$TALKIE_SRC" tiktoken huggingface_hub safetensors pandas pyarrow pyyaml \
    pytest transformers accelerate
python -c "import torch, talkie; print(torch.__version__, torch.version.cuda)"
