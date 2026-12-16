"""Paths, config and small shared helpers for Stage 3 (3a examples, 3c question writing)."""
from __future__ import annotations

import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage1b"))

from common1b import PASSAGES, WORK, check_frozen, load_config  # noqa: E402,F401

W2 = os.path.join(WORK, "2")
W3A = os.path.join(WORK, "3a")
W3C = os.path.join(WORK, "3c")
SPECS = os.path.join(W2, "specs.jsonl")
CELLS = os.path.join(W2, "cells.jsonl")
EXAMPLES = os.path.join(W3A, "examples.jsonl")
EXCLUDED = os.path.join(W3A, "excluded_passages.jsonl")
QUESTION_MD = os.path.join(SFT, "question-codebook.md")

HEADER_TEMPLATES = {"header_past", "header_present"}
HEADER_STYLES = ["prose", "dict"]
# How metadata fields are labelled wherever the model or a dict header sees them.
FIELD_LABELS = {"date": "date", "genre": "genre", "occupation": "author occupation",
                "nationality": "author nationality", "gender": "author gender",
                "audience": "audience"}


def cfg() -> dict:
    return load_config("stage3.yaml")


def read_jsonl(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def header_style(sp: dict) -> str | None:
    """Prose or dict header for a header-template spec, fixed by the spec's seed (D2)."""
    if sp["template"] not in HEADER_TEMPLATES:
        return None
    return random.Random(f"header:{sp['seed']}").choice(HEADER_STYLES)


def dict_header(meta: dict) -> str:
    """{date: 1870s, genre: treatise, author gender: female}: no quotation marks."""
    def val(k, v):
        return v[4:] if k == "date" and v.startswith("the ") else v
    return "{" + ", ".join(f"{FIELD_LABELS[k]}: {val(k, v)}" for k, v in meta.items()) + "}"


def load_passages(ids: set[str] | None = None) -> dict[str, dict]:
    """Frozen 1b passages (hash checked), optionally only some."""
    check_frozen()
    out = {}
    with open(PASSAGES) as f:
        for line in f:
            r = json.loads(line)
            if ids is None or r["passage_id"] in ids:
                out[r["passage_id"]] = r
    return out


def span_text(p: dict, span) -> str:
    a, b = span
    return " ".join(p["sentences"][a - 1:b])


def excluded_passages() -> set[str]:
    return {r["passage_id"] for r in read_jsonl(EXCLUDED)}


def examples_by_spec() -> dict[str, dict]:
    """The first 3a question written on each spec (D1: it becomes that spec's question)."""
    out = {}
    for r in read_jsonl(EXAMPLES):
        out.setdefault(r["spec_id"], r)
    return out
