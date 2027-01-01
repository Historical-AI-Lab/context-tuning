"""Step 5a: the scoped audit set (plan §4.3, user decision 2026-12-30: Sonnet, scoped).

Within-cap pool volumes that need the auditor, for one or more purposes:
  genre        genre tier `audit` (STM candidates, government, fic/poe/dra classifier disagreements)
  audience     audience tier `audit` (unresolved juvenile signal)
  spot         40 per strong-tier (`candidate`) genre label, stratified by period
  author       200 volumes with printable author fields, stratified by gender source x
               nationality status (wrong-person check against title-page credentials)

Text is cut exactly as for the pilot (draw_pilot.flat / excerpts) and stored with the set.

    $PY cpt/audit/build_scope.py      # writes cpt/audit/scoped/sample.parquet
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import ET_PARQUET, PERIODS, WORK, stable_unit  # noqa: E402
from draw_pilot import FRONT_CHARS, excerpts, flat  # noqa: E402

SEED = "cpt-scope-20261230"
OUT = HERE / "scoped/sample.parquet"
SPOT_PER_LABEL = 40
AUTHOR_N = 200


def spread(g: pd.DataFrame, n: int, key: str) -> pd.DataFrame:
    """Up to n rows, as even as possible across values of `key`, in seeded order."""
    g = g.sort_values("_u")
    parts = [x for _, x in g.groupby(key)]
    out, k = [], 0
    while len(out) < n and any(k < len(x) for x in parts):
        out += [x.iloc[k] for x in parts if k < len(x)][: n - len(out)]
        k += 1
    return pd.DataFrame(out)


def texts_for(barcodes, shard_of) -> dict:
    by = defaultdict(list)
    for b in barcodes:
        by[int(shard_of[b])].append(b)
    out = {}
    for i, (shard, bcs) in enumerate(sorted(by.items())):
        t = pq.read_table(ET_PARQUET / f"et-{shard:05d}.parquet",
                          columns=["barcode_src", "frontmatter_gen", "middlematter_gen"])
        pos = {b: j for j, b in enumerate(t.column("barcode_src").to_pylist())}
        for b in bcs:
            j = pos[b]
            e1, e2 = excerpts(t.column("middlematter_gen")[j].as_py())
            out[b] = (flat(t.column("frontmatter_gen")[j].as_py())[:FRONT_CHARS], e1, e2)
        if i % 100 == 0:
            print(f"{i}/{len(by)} shards", flush=True)
    return out


def main():
    L = pd.read_parquet(WORK / "labels.parquet")
    P = pd.read_parquet(WORK / "pool.parquet", columns=["barcode", "shard", "gender_source",
                                                         "nationality_status", "is_translation"])
    c = L[L.within_author_cap].merge(P, on="barcode")
    c["_u"] = [stable_unit(b, SEED) for b in c.barcode]
    purposes = defaultdict(list)
    for b in c.barcode[c.genre_tier.eq("audit")]:
        purposes[b].append("genre")
    for b in c.barcode[c.audience_tier.eq("audit")]:
        purposes[b].append("audience")
    cand = c[c.genre_tier.eq("candidate")]
    for label, g in cand.groupby("genre_display"):
        for b in spread(g, SPOT_PER_LABEL, "period").barcode:
            purposes[b].append("spot")
    auth = c[c.gender_tier.eq("candidate")].copy()
    auth["stratum"] = auth.gender_source.fillna("?") + "|" + auth.nationality_tier
    for b in spread(auth, AUTHOR_N, "stratum").barcode:
        purposes[b].append("author")

    s = c[c.barcode.isin(purposes)].copy()
    s["purposes"] = s.barcode.map(lambda b: ";".join(purposes[b]))
    s["proposed_genre"] = s.genre_display.where(s.genre_tier.isin(["audit", "candidate", "gold"]), None)
    s["juvenile_candidate"] = s.audience_tier.eq("audit")
    s["publication_date"] = s.year
    tx = texts_for(list(s.barcode), dict(zip(s.barcode, s.shard)))
    s["front"] = s.barcode.map(lambda b: tx[b][0])
    s["excerpt1"] = s.barcode.map(lambda b: tx[b][1])
    s["excerpt2"] = s.barcode.map(lambda b: tx[b][2])
    keep = ["barcode", "purposes", "period", "title", "author_display", "publication_date", "lc_class",
            "genre_top", "genre_sub", "genre_evidence", "genre_display", "genre_tier", "genre_reason",
            "proposed_genre", "juvenile_candidate", "juvenile_signals", "audience_tier",
            "gender_value", "gender_source", "nationality_value", "occupation_value", "is_translation",
            "est_tokens", "front", "excerpt1", "excerpt2"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    s[keep].to_parquet(OUT, index=False)
    n = pd.Series([p for b in purposes for p in purposes[b]]).value_counts()
    print(f"{len(s):,} volumes; purposes {n.to_dict()}; periods {s.period.value_counts().to_dict()}")
    assert set(s.period) <= set(PERIODS)


if __name__ == "__main__":
    main()
