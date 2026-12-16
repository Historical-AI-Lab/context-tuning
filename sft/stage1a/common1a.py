"""Paths and config for Stage 1a. Reuses Stage 0's helpers."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage0"))
sys.path.insert(0, os.path.join(SFT, "codebook"))

from common import CONFIG, ROOT, WORK, load_config, norm_barcode  # noqa: E402,F401

W1A = os.path.join(WORK, "1a")
BOOKS = os.path.join(W1A, "books.csv")
PASSAGES = os.path.join(W1A, "passages.jsonl")
BATCHES = os.path.join(W1A, "batches.csv")
PROPOSALS = os.path.join(W1A, "proposals.jsonl")
RUNS = os.path.join(W1A, "runs.jsonl")


def cfg() -> dict:
    return load_config("stage1a.yaml")
