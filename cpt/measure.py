"""Step 1b: measure real Talkie token counts and cleaning survival on a pool sample.

Replaces the two guessed factors in plan §2 (1.3 tokens/word; 0.85 survival). Reads the
middle matter of a decade-stratified sample of within-cap pool volumes from the enriched
release and counts Talkie tokens under cumulative cleaning filters:

  all       every middle-matter paragraph
  dedup     minus paragraphs inside <aside data-cluster> (cross-volume duplicates)
  eng       minus paragraphs whose data-language is not "eng"
  bpb       minus paragraphs with data-bpb above BPB_MAX (provisional; Q15 sets the real
            threshold after reading samples)

Front and back matter are never counted: CPT drops them (plan §5.1).

    $PY cpt/measure.py [--per-decade 80]   # writes cpt/work/measure_sample.parquet, measure_report.md
"""
from __future__ import annotations

import argparse
import html
import re
from collections import defaultdict

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from common import ET_PARQUET, WORK, stable_unit, talkie_tokenizer

BPB_MAX = 2.5            # provisional; about the pooled p90 in getET's dup_bpb_report
ASIDE = re.compile(r"<aside\b[^>]*>.*?</aside>", re.S)
PARA = re.compile(r"<p\b([^>]*)>(.*?)</p>", re.S)
ATTR = re.compile(r'data-(bpb|language)="([^"]*)"')
TAG = re.compile(r"<[^>]+>")


def paragraphs(middle: str, keep_asides: bool):
    text = middle if keep_asides else ASIDE.sub("", middle)
    for attrs, body in PARA.findall(text):
        a = dict(ATTR.findall(attrs))
        try:
            bpb = float(a.get("bpb", "nan"))
        except ValueError:
            bpb = float("nan")
        yield html.unescape(TAG.sub("", body)), bpb, a.get("language", "")


def count(middle: str, enc) -> dict:
    allp = list(paragraphs(middle, keep_asides=True))
    dedup = list(paragraphs(middle, keep_asides=False))
    n = lambda ps: sum(len(t) for t in enc.encode_ordinary_batch([p[0] for p in ps])) if ps else 0
    eng = [p for p in dedup if p[2] in ("eng", "")]
    clean = [p for p in eng if not (p[1] > BPB_MAX)]
    return {"tok_all": n(allp), "tok_dedup": n(dedup), "tok_eng": n(eng), "tok_bpb": n(clean),
            "paras_all": len(allp), "paras_clean": len(clean)}


def sample(pool: pd.DataFrame, per_decade: int) -> pd.DataFrame:
    c = pool[pool.within_author_cap].copy()
    c["_u"] = [stable_unit(b, "measure") for b in c.barcode]
    return c.sort_values("_u").groupby("decade").head(per_decade).drop(columns="_u")


def main(per_decade: int):
    pool = pd.read_parquet(WORK / "pool.parquet")
    s = sample(pool, per_decade)
    enc = talkie_tokenizer()
    rows = []
    by_shard = defaultdict(list)
    for r in s.itertuples():
        by_shard[r.shard].append(r)
    for i, (shard, rs) in enumerate(sorted(by_shard.items())):
        t = pq.read_table(ET_PARQUET / f"et-{shard:05d}.parquet", columns=["barcode_src", "middlematter_gen"])
        # shard_index's `row` is the row in the HF shard; the local file keeps only selected
        # rows, so look the barcode up instead.
        pos = {b: j for j, b in enumerate(t.column("barcode_src").to_pylist())}
        for r in rs:
            j = pos[r.barcode]
            middle = t.column("middlematter_gen")[j].as_py() or ""
            rows.append({"barcode": r.barcode, "decade": r.decade, "word_count_gen": r.word_count_gen,
                         "est_tokens": r.est_tokens, "genre_top": r.genre_top, **count(middle, enc)})
        if i % 50 == 0:
            print(f"{i}/{len(by_shard)} shards", flush=True)
    m = pd.DataFrame(rows)
    m.to_parquet(WORK / "measure_sample.parquet", index=False)
    (WORK / "measure_report.md").write_text(report(m, pool))
    print(report(m, pool))


def report(m: pd.DataFrame, pool: pd.DataFrame) -> str:
    tpw = m.tok_all.sum() / m.word_count_gen.sum()
    surv = {k: m[k].sum() / m.tok_all.sum() for k in ["tok_dedup", "tok_eng", "tok_bpb"]}
    L = ["# Token measurement (step 1b)", "",
         f"Sample: {len(m)} within-cap pool volumes, up to {m.groupby('decade').size().max()} per decade. "
         f"Talkie tokenizer; middle matter only.", "",
         f"- **Talkie tokens per enriched-text word: {tpw:.3f}** (Stage 0 assumed 1.3). "
         f"Per-volume median {np.median(m.tok_all / m.word_count_gen):.3f}.",
         f"- Survival after dedup: {surv['tok_dedup']:.1%}; + English only: {surv['tok_eng']:.1%}; "
         f"+ bpb ≤ {BPB_MAX}: **{surv['tok_bpb']:.1%}** (plan guessed 85%).", "",
         "| decade | vols | tokens/word | dedup | +eng | +bpb | clean tokens/vol (median) |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for d, g in m.groupby("decade"):
        L.append(f"| {d}–{d + 9} | {len(g)} | {g.tok_all.sum() / g.word_count_gen.sum():.3f} | "
                 f"{g.tok_dedup.sum() / g.tok_all.sum():.1%} | {g.tok_eng.sum() / g.tok_all.sum():.1%} | "
                 f"{g.tok_bpb.sum() / g.tok_all.sum():.1%} | {g.tok_bpb.median():,.0f} |")
    # Extrapolate clean supply within cap by decade, and under per-volume caps.
    ratio = (m.tok_bpb / m.word_count_gen).groupby(m.decade).mean()
    c = pool[pool.within_author_cap].copy()
    c["clean_est"] = c.word_count_gen * c.decade.map(ratio)
    L += ["", "Extrapolated clean supply within the author cap (M tokens), using each decade's "
          "measured clean tokens per word:", "",
          "| decade | whole volumes | cap 32 windows (64k) | cap 48 windows (96k) |", "|---|---:|---:|---:|"]
    for d, g in c.groupby("decade"):
        L.append(f"| {d}–{d + 9} | {g.clean_est.sum() / 1e6:,.0f} | "
                 f"{np.minimum(g.clean_est, 64e3).sum() / 1e6:,.0f} | {np.minimum(g.clean_est, 96e3).sum() / 1e6:,.0f} |")
    L += ["", f"Total whole volumes: {c.clean_est.sum() / 1e9:.2f}B."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-decade", type=int, default=80)
    main(ap.parse_args().per_decade)
