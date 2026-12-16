"""Shuffle discovery passages into batches of 100 and mark ~15% of each batch blind.

    python stage1a/make_batches.py            # -> work/1a/batches.csv

A book's two passages go to different batches. Batches are reviewed one at a time, and
the codebook can grow between them, so the assignment is fixed once and never redrawn.

Plan: sft/stage0-1a-plan.md, 3.5.
"""
from __future__ import annotations

import json
import os
import random
import sys

import pandas as pd

from common1a import BATCHES, PASSAGES, cfg


def assign(passages: pd.DataFrame, size: int, blind_share: float, seed: int) -> pd.DataFrame:
    rng = random.Random(seed)
    n_batches = -(-len(passages) // size)
    # Round-robin over shuffled books: a book's slot-s passage goes to batch
    # (k + s * offset) mod n, so batches stay equal in size and a book's passages differ.
    books = sorted(passages.barcode.unique())
    rng.shuffle(books)
    rank = {bc: k for k, bc in enumerate(books)}
    offset = max(1, n_batches // 2)
    out = passages[["passage_id", "barcode", "slot"]].copy()
    out["batch"] = [(rank[bc] + s * offset) % n_batches + 1
                    for bc, s in zip(out.barcode, out.slot)]
    out["blind"] = False
    for b, g in out.groupby("batch"):
        k = round(len(g) * blind_share)
        out.loc[rng.sample(list(g.index), k), "blind"] = True
    return out.sort_values(["batch", "passage_id"]).reset_index(drop=True)


def main():
    c = cfg()
    if os.path.exists(BATCHES) and "--force" not in sys.argv:
        sys.exit(f"{BATCHES} exists; batches are fixed once drawn (use --force to redraw)")
    rows = [json.loads(l) for l in open(PASSAGES)]
    p = pd.DataFrame({"passage_id": [r["passage_id"] for r in rows],
                      "barcode": [r["barcode"] for r in rows]})
    p["slot"] = p.passage_id.str.rsplit("_", n=1).str[1].astype(int)
    out = assign(p, c["batches"]["size"], c["batches"]["blind_share"], c["seed"])
    out.to_csv(BATCHES, index=False)
    s = out.groupby("batch").agg(n=("passage_id", "size"), blind=("blind", "sum"))
    print(s.T.to_string())
    print(f"{len(out)} passages in {len(s)} batches -> {BATCHES}")


if __name__ == "__main__":
    main()
