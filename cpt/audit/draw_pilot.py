"""Step 4a: draw the auditor pilot set from SFT volumes with audited v2 labels (plan §4.3).

Each pilot volume gets the label CPT's rules would have proposed from Stage 0 metadata
(`proposed_genre`, `proposed_juvenile`) and the audited answer (`gold_genre`, `gold_juvenile`).
A proposal that differs from gold is a "known error": the auditor should reject it.

Strata (hard cases oversampled):
  fallback     all 302 genre-audit decisions (structured-sft/genre_audit)
  juvenile     all 205 audience-audit decisions (structured-sft/audience_audit)
  stm_hard     every STM veto, technology exclusion and addition (sft-experiments/treatise_split)
  stm_ok       60 STM treatises that the hand audit kept
  random       150 other gold volumes, 30 per period

The text inputs (front matter, two middle excerpts) are cut here and stored with the set, so
the pilot does not need PRO-G40 once drawn.

    $PY cpt/audit/draw_pilot.py      # writes cpt/audit/pilot/sample.parquet
"""
from __future__ import annotations

import html
import re
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import (ET_PARQUET, ET_SHARD_INDEX, INSTANCES, ROOT, STM_CLASSES,  # noqa: E402
                    SLIM_GENRE, stable_unit, sftx_import)
from labels import display_of  # noqa: E402

SEED = "cpt-pilot-20261230"
OUT = HERE / "pilot/sample.parquet"
FRONT_CHARS = 3000      # covers the title page for ~90% of volumes
EXCERPT_CHARS = 1000
STM_DISPLAY = "treatise (STM)"
TAG = re.compile(r"<[^>]+>")
ASIDE = re.compile(r"<aside\b[^>]*>.*?</aside>", re.S)
PARA = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S)


def flat(h: str) -> str:
    return " ".join(html.unescape(TAG.sub(" ", h or "")).split())


def excerpts(middle: str) -> tuple[str, str]:
    paras = [flat(p) for p in PARA.findall(ASIDE.sub("", middle or ""))]
    paras = [p for p in paras if len(p) > 200] or paras
    if not paras:
        return "", ""
    pick = lambda f: paras[min(len(paras) - 1, int(len(paras) * f))][:EXCERPT_CHARS]
    return pick(1 / 3), pick(2 / 3)


def proposed_genre(r) -> str | None:
    if r.genre_top == "treatise":
        return STM_DISPLAY if r.lc_class in STM_CLASSES else None
    return display_of(r.genre_top, r.genre_sub)


def main():
    ts = sftx_import("treatise_split")
    inst = pd.read_parquet(INSTANCES).drop_duplicates("barcode")
    slim = pd.read_parquet(SLIM_GENRE, columns=["barcode", "genre_evidence", "topic_or_subject_gen"])
    v = inst.merge(slim, on="barcode", how="left")
    v["lc_class"] = v.topic_or_subject_gen.fillna(v.lc_class)
    v["proposed_genre"] = [proposed_genre(r) for r in v.itertuples()]
    v["gold_genre"] = v.genre_display_v2.where(v.genre_assertable_v2.astype(bool), None)
    v["gold_juvenile"] = v.juvenile_v2

    ga = pd.read_csv(ROOT / "structured-sft/genre_audit/decisions.csv", dtype={"barcode": str})
    aa = pd.read_csv(ROOT / "structured-sft/audience_audit/decisions.csv", dtype={"barcode": str})
    hard = set(ts.VETO) | set(ts.TECH_EXCLUDE) | set(ts.ADD)
    v["u"] = [stable_unit(b, SEED) for b in v.barcode]
    v["stratum"] = None
    v.loc[v.barcode.isin(set(ga.barcode)), "stratum"] = "fallback"
    v.loc[v.stratum.isna() & v.barcode.isin(set(aa.barcode)), "stratum"] = "juvenile"
    v.loc[v.stratum.isna() & v.barcode.isin(hard), "stratum"] = "stm_hard"
    ok = v[v.stratum.isna() & v.proposed_genre.eq(STM_DISPLAY) & v.gold_genre.eq(STM_DISPLAY)]
    v.loc[ok.sort_values("u").index[:60], "stratum"] = "stm_ok"
    rest = v[v.stratum.isna()].sort_values("u").groupby("period").head(30)
    v.loc[rest.index, "stratum"] = "random"
    s = v[v.stratum.notna()].copy()
    s["juvenile_candidate"] = s.barcode.isin(set(aa.barcode))
    s["known_genre_error"] = s.proposed_genre.fillna("—") != s.gold_genre.fillna("—")

    shards = pd.read_csv(ET_SHARD_INDEX, dtype={"barcode": str})
    s = s.merge(shards[["barcode", "shard"]], on="barcode", how="left")
    assert s.shard.notna().all(), s[s.shard.isna()].barcode.tolist()[:5]
    texts = {}
    by = defaultdict(list)
    for r in s.itertuples():
        by[int(r.shard)].append(r.barcode)
    for shard, bcs in sorted(by.items()):
        t = pq.read_table(ET_PARQUET / f"et-{shard:05d}.parquet",
                          columns=["barcode_src", "frontmatter_gen", "middlematter_gen"])
        pos = {b: j for j, b in enumerate(t.column("barcode_src").to_pylist())}
        for b in bcs:
            j = pos[b]
            e1, e2 = excerpts(t.column("middlematter_gen")[j].as_py())
            texts[b] = (flat(t.column("frontmatter_gen")[j].as_py())[:FRONT_CHARS], e1, e2)
    s["front"] = s.barcode.map(lambda b: texts[b][0])
    s["excerpt1"] = s.barcode.map(lambda b: texts[b][1])
    s["excerpt2"] = s.barcode.map(lambda b: texts[b][2])

    keep = ["barcode", "stratum", "period", "title", "author_display", "publication_date", "lc_class",
            "genre_top", "genre_sub", "genre_evidence", "proposed_genre", "gold_genre",
            "known_genre_error", "juvenile_candidate", "gold_juvenile", "is_translation",
            "front", "excerpt1", "excerpt2"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    s[keep].to_parquet(OUT, index=False)
    print(s.stratum.value_counts().to_dict())
    print("known genre errors:", s.groupby("stratum").known_genre_error.sum().to_dict())
    print("front matter empty:", (s.front.str.len() < 50).sum())


if __name__ == "__main__":
    main()
