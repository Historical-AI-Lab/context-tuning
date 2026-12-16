"""Shared paths, config loading and small parsers for SFT Stage 0.

Plan: sft/stage0-1a-plan.md, Part 2.
"""
from __future__ import annotations

import os
import re
import sys

import yaml

SFT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SFT)                       # situate/
WORK = os.path.join(SFT, "work")
VOCAB = os.path.join(SFT, "vocab")
CONFIG = os.path.join(SFT, "config")

CALIBRATED = os.path.join(ROOT, "wikimeta", "full_record_list_calibrated.csv")
GENDER = os.path.join(ROOT, "wikimeta", "author_gender.csv")
GENRE = os.path.join(ROOT, "genre", "metadata_slim_genre.parquet")

sys.path.insert(0, os.path.join(ROOT, "wikimeta"))
from calibrate import author_prob  # noqa: E402,F401  (single definition of author confidence)


def load_config(name: str = "stage0.yaml") -> dict:
    with open(os.path.join(CONFIG, name)) as f:
        return yaml.safe_load(f)


def norm_barcode(bc) -> str:
    return str(bc).replace("hvd.", "").upper()


_SPLIT = re.compile(r"\s*;\s*")


def parse_qid_list(s) -> list[str]:
    """'Q30:United States; Q145:United Kingdom' -> ['United States', 'United Kingdom'].
    Accepts either separator ('; ' or ';'). Labels only; QIDs are dropped."""
    if not isinstance(s, str) or not s.strip():
        return []
    out = []
    for tok in _SPLIT.split(s.strip()):
        if not tok:
            continue
        lab = tok.split(":", 1)[1] if re.match(r"^Q\d+:", tok) else tok
        lab = lab.strip()
        if lab and lab not in out:
            out.append(lab)
    return out


def to_int(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if v != v:  # NaN
        return None
    return int(v)
