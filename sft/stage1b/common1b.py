"""Paths and config for Stage 1b. Reuses Stage 0's helpers and the shared passage code."""
from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage0"))
sys.path.insert(0, os.path.join(SFT, "passages"))

from common import CONFIG, ROOT, WORK, load_config, norm_barcode  # noqa: E402,F401

W1B = os.path.join(WORK, "1b")
VOLUMES = os.path.join(W1B, "volumes.csv")
PASSAGES = os.path.join(W1B, "passages.jsonl")
PASSAGES_HASH = os.path.join(W1B, "passages.sha256")
W1A_PASSAGES = os.path.join(WORK, "1a", "passages.jsonl")
W1A_BOOKS = os.path.join(WORK, "1a", "books.csv")
W1A_PROPOSALS = os.path.join(WORK, "1a", "proposals.jsonl")


def cfg() -> dict:
    return load_config("stage1b.yaml")


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_frozen(path: str = PASSAGES, hash_path: str = PASSAGES_HASH) -> str:
    """Every stage after 1b calls this: the passages file must match the hash written when it
    was frozen, so that sentence indices can never refer to a different split."""
    if not os.path.exists(hash_path):
        sys.exit(f"{hash_path} missing: passages were never frozen")
    want = open(hash_path).read().split()[0]
    got = file_sha256(path)
    if got != want:
        sys.exit(f"{path} does not match {hash_path}: passages changed after freezing")
    return got
