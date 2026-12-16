"""Draw the ~1,000 discovery books from the Stage 0 table (dev split), stratified by
genre x decade x juvenile with the weights in config/targets.yaml.

    python stage1a/sample_books.py            # -> work/1a/books.csv

Plan: sft/stage0-1a-plan.md, 3.3. Records `weight` (inverse sampling probability within
the cell) so 1b frequencies can be re-weighted to the corpus.
"""
from __future__ import annotations

import os

import pandas as pd
import yaml

from common1a import BOOKS, CONFIG, W1A, WORK, cfg
from allocate import allocate, draw

KEEP = ["barcode", "htid", "title", "author_display", "date", "date_status", "genre_top",
        "genre_sub", "genre_conf", "genre_assertable", "genre_display", "juvenile", "audience",
        "gender", "nationality_demonym", "occupation_display", "serial", "n_tokens",
        "ocr_score", "stratum_genre", "decade", "juv", "weight"]


def main():
    c = cfg()
    vol = pd.read_parquet(os.path.join(WORK, "volumes.parquet"))
    vol = vol[(vol.gate == "keep") & (vol.split == c["sample"]["split"])]
    with open(os.path.join(CONFIG, "targets.yaml")) as f:
        targets = yaml.safe_load(f)
    al = allocate(vol, c["sample"]["n_books"], targets)
    books = draw(vol, al, c["seed"])[KEEP].sort_values("barcode").reset_index(drop=True)
    os.makedirs(W1A, exist_ok=True)
    books.to_csv(BOOKS, index=False)
    print(books.groupby("stratum_genre").size().sort_values(ascending=False).to_string())
    print(f"\n{len(books)} books -> {BOOKS}")


if __name__ == "__main__":
    main()
