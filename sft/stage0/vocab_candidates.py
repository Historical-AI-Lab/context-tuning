"""Emit label-frequency lists for the hand-edited nationality and occupation maps.

    python sft/stage0/vocab_candidates.py

Writes sft/vocab/occupation_candidates.tsv and sft/vocab/nationality_candidates.tsv:
one row per Wikidata label, with the number of volumes (reliable author only,
author_prob >= 0.5, volumes with enriched text) carrying it, the number of distinct
authors, and three example authors. Used to draft and extend the *_map.tsv files.
"""
from __future__ import annotations

import csv
import os
from collections import Counter, defaultdict

import pandas as pd

from common import CALIBRATED, GENRE, VOCAB, author_prob, norm_barcode, parse_qid_list


def main():
    df = pd.read_csv(CALIBRATED, dtype=str, keep_default_na=False)
    have_text = set(pd.read_parquet(GENRE, columns=["barcode"]).barcode.map(norm_barcode))
    df = df[df.barcode.map(norm_barcode).isin(have_text)]
    ap = pd.to_numeric(pd.Series([author_prob(r) for r in df.to_dict("records")], index=df.index))
    df = df[ap >= 0.5]
    os.makedirs(VOCAB, exist_ok=True)
    for col, name in (("occupations", "occupation"), ("citizenships", "nationality")):
        vols, authors = Counter(), defaultdict(Counter)
        for lab_str, who in zip(df[col], df.author_label.where(df.author_label != "", df.idi_author)):
            for lab in parse_qid_list(lab_str):
                vols[lab] += 1
                authors[lab][who] += 1
        path = os.path.join(VOCAB, f"{name}_candidates.tsv")
        with open(path, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["wd_label", "n_volumes", "n_authors", "examples"])
            for lab, n in vols.most_common():
                ex = "; ".join(a for a, _ in authors[lab].most_common(3))
                w.writerow([lab, n, len(authors[lab]), ex])
        cum = 0
        tot = sum(vols.values())
        for i, (_, n) in enumerate(vols.most_common(), 1):
            cum += n
            if i in (50, 100, 250, 400):
                print(f"{name}: top {i} labels cover {cum / tot:.1%} of label tokens")
        print(f"wrote {path} ({len(vols)} labels)")


if __name__ == "__main__":
    main()
