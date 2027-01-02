"""Continued pretraining (CPT) of Talkie on the phase VI corpus in cpt/data/ (cpt/plan.md).

The model code, FSDP sharding, optimizer, resume state and sharded scoring come from the SFT
trainer in sft-experiments/sfttrain/, which is imported, never copied. It is found at
$SFT_ROOT, else at ../../sft-experiments relative to this folder (the same layout on the Mac
and on Skipjack).
"""

import os
import sys
from pathlib import Path

SFT_ROOT = Path(os.environ.get("SFT_ROOT")
                or Path(__file__).resolve().parents[3] / "sft-experiments")
if not (SFT_ROOT / "sfttrain").is_dir():
    raise ImportError(f"sfttrain not found under {SFT_ROOT}; set SFT_ROOT")
if str(SFT_ROOT) not in sys.path:
    sys.path.insert(0, str(SFT_ROOT))
