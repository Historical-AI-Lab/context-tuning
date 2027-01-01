"""Shared paths, constants and helpers for the CPT dataset build (cpt/plan.md).

Run every script in cpt/ with the py310hf interpreter, which has pandas, pyarrow,
tiktoken, yaml and pytest:

    PY=/Users/tunder/Dropbox/python/py310hf/bin/python3
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                   # situate/
WORK = HERE / "work"

VOLUMES = ROOT / "sft/work/volumes.parquet"          # Stage 0 volume table (160,133 rows)
SLIM_GENRE = ROOT / "genre/metadata_slim_genre.parquet"
LEXICAL = ROOT / "genre/lexical_genre_predictions.csv"
GENRE_STRINGS = ROOT / "structured-sft/genre_strings.csv"
SFTX = ROOT / "sft-experiments"
INSTANCES = SFTX / "data/instances.parquet"
DEV_SLICE = SFTX / "data/dev_slice_v1.csv"
CELLS_V2 = SFTX / "holdout_cells_v2.yaml"

ET_DIR = Path("/Volumes/PRO-G40/IDI-enriched")
ET_STATS = ET_DIR / "et_volume_stats.parquet"
ET_SHARD_INDEX = ET_DIR / "shard_index.csv"
ET_SELECTION = ET_DIR / "selection.csv"
ET_PARQUET = ET_DIR / "parquet"

TALKIE_VOCAB = Path.home() / (".cache/huggingface/hub/models--talkie-lm--talkie-1930-13b-base/"
                              "snapshots/b7c97680791f7fca4262c3c80b36ff7d666faab0/vocab.txt")
TALKIE_TOKENIZER_PY = ROOT.parent / "talkie/src/talkie/tokenizer.py"

PERIODS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]
STM = "scientific & technical treatise"
STM_CLASSES = {"SCIENCE", "MEDICINE", "TECHNOLOGY"}  # agriculture stays out (user, 2026-12-19)

# Stage 0 genre_top -> grid group (sft-experiments/build_instances.py GRID_V1, v2 rule for treatise).
GRID_GROUP = {
    "law": "law", "government": "government", "politics": "politics", "religion": "religion",
    "fiction": "fiction", "history": "history", "periodical": "periodical",
    "textbook": "instruction", "guide": "instruction", "reference": "instruction",
    "essays": "essays & oratory", "lectures": "essays & oratory",
    "speeches": "essays & oratory", "miscellany": "essays & oratory",
    "poetry": "poetry & drama", "drama": "poetry & drama",
    "biography": "life writing & travel", "letters": "life writing & travel",
    "diary": "life writing & travel", "travel": "life writing & travel",
}


def period_of(year) -> str | None:
    if pd.isna(year):
        return None
    y = int(year)
    for lo, label in zip(range(1831, 1931, 20), PERIODS):
        if lo <= y <= lo + 19:
            return label
    return None


def cpt_held_cells() -> set[tuple[str, str]]:
    """(grid group, period) pairs whose date and genre lines model G removes:
    C_held_out_of_cpt of holdout_cells_v2.yaml (C-only cells plus J cells)."""
    d = yaml.safe_load(CELLS_V2.read_text())
    out = set()
    for cell in d["C_held_out_of_cpt"]:
        g, p = (s.strip() for s in cell.split("|"))
        out.add((g, p))
    assert len(out) == 12, len(out)
    return out


def stable_unit(key: str, seed: str) -> float:
    """A reproducible number in [0, 1) for a key, independent of row order."""
    h = hashlib.sha256(f"{seed}:{key}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2**64


def sftx_import(name: str):
    """Import a module from sft-experiments/ (chrono_match, holdouts) without copying it."""
    if str(SFTX) not in sys.path:
        sys.path.insert(0, str(SFTX))
    return __import__(name)


def talkie_tokenizer():
    """Talkie's base tiktoken encoder, loaded without importing the talkie package (torch)."""
    spec = importlib.util.spec_from_file_location("talkie_tokenizer", TALKIE_TOKENIZER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build_tokenizer(TALKIE_VOCAB, style="base")
