"""Draw the ~4,400 production volumes from the Stage 0 table (dev split), stratified by
genre x decade x juvenile with the weights in config/targets.yaml.

    python stage1b/sample_volumes.py            # -> work/1b/volumes.csv

Plan: sft/stage1b-2-plan.md, 1.2. Discovery books are not excluded (D4). Records `weight`
(inverse sampling probability within the cell).
"""
from __future__ import annotations

import os
import sys

import pandas as pd
import yaml

from common1b import CONFIG, VOLUMES, W1A_BOOKS, W1B, WORK, cfg
from allocate import allocate, draw

KEEP = ["barcode", "htid", "title", "author_display", "date", "date_status", "edition_year",
        "is_translation", "genre_top", "genre_sub", "genre_conf", "genre_assertable",
        "genre_display", "juvenile", "audience", "gender", "nationality_demonym",
        "occupation_display", "serial", "n_tokens", "ocr_score", "stratum_genre", "decade",
        "juv", "weight"]


def main():
    c = cfg()
    if os.path.exists(VOLUMES) and "--force" not in sys.argv:
        sys.exit(f"{VOLUMES} exists; the sample is drawn once (use --force to redraw)")
    vol = pd.read_parquet(os.path.join(WORK, "volumes.parquet"))
    vol = vol[(vol.gate == "keep") & (vol.split == c["sample"]["split"])]
    if c["sample"]["exclude_discovery"]:
        disc = set(pd.read_csv(W1A_BOOKS, dtype={"barcode": str}).barcode)
        vol = vol[~vol.barcode.isin(disc)]
    with open(os.path.join(CONFIG, "targets.yaml")) as f:
        targets = yaml.safe_load(f)
    al = allocate(vol, c["sample"]["n_volumes"], targets)
    books = draw(vol, al, c["seed"])[KEEP].sort_values("barcode").reset_index(drop=True)
    os.makedirs(W1B, exist_ok=True)
    books.to_csv(VOLUMES, index=False)
    disc = set(pd.read_csv(W1A_BOOKS, dtype={"barcode": str}).barcode)
    print(books.groupby("stratum_genre").size().sort_values(ascending=False).to_string())
    print(f"\n{len(books)} volumes ({books.barcode.isin(disc).sum()} also discovery books) "
          f"-> {VOLUMES}")


if __name__ == "__main__":
    main()
