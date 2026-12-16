"""Cut one sentence-numbered production passage per volume (needs PRO-G40 mounted).

    python stage1b/extract_passages.py --limit 50 --out /tmp/x.jsonl   # quick test
    python stage1b/extract_passages.py                                 # -> work/1b/passages.jsonl

For each volume in work/1b/volumes.csv: parse middlematter_gen, drop <aside> and non-English
paragraphs, skip the first and last 5%, remove running heads and stray page numbers
(passages/heads.py), rejoin hyphens, and split into sentences ONCE. Then try random windows of
about 16 sentences, snapped to a nearby paragraph break, and keep the first whose digit
density and capitals share pass. Near-duplicate passages across volumes are dropped
(MinHash). The output is frozen with a sha256 beside it; every later stage checks it.

Plan: sft/stage1b-2-plan.md, Part 1.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from collections import Counter

import pandas as pd

from common1b import PASSAGES, PASSAGES_HASH, ROOT, VOLUMES, W1B, cfg, file_sha256

sys.path.insert(0, os.path.join(ROOT, "getET"))
from print_text import parse_paragraphs  # noqa: E402
from heads import strip_heads  # noqa: E402
from idi import iter_volumes  # noqa: E402
from minhash import near_duplicates  # noqa: E402
from window import (clean, ends_on_break, flags, join_parts, meta_block,  # noqa: E402
                    sentence_tokenizer, windows)


def volume_paragraphs(html: str, pc: dict, hc: dict) -> tuple[list[dict], list[dict]]:
    """Kept paragraphs with sentences, plus head removals (each tagged with its paragraph)."""
    raw = parse_paragraphs(html)
    langs = set(pc["languages"])
    paras = [p for p in raw if p["text"] and not p["in_aside"] and p["lang"] in langs]
    k = int(len(paras) * pc["edge_skip"])
    paras = paras[k: len(paras) - k] if k else paras
    texts = [" ".join(p["text"].split()) for p in paras]
    removed = []
    if hc.get("enabled"):
        texts, removed = strip_heads(texts, hc["min_recur"], hc["min_letters"],
                                     tuple(hc["rules"]))
    tok = sentence_tokenizer()
    out, remap = [], {}
    for i, (p, t) in enumerate(zip(paras, texts)):
        t = clean(t)
        sents = [s for s in tok.tokenize(t) if s.strip()]
        if sents:
            remap[i] = len(out)
            out.append({"text": t, "sents": sents, "bpb": p["bpb"]})
    # removals refer to indexes in `texts`; map them to kept (non-empty) paragraphs
    removed = [dict(r, para=remap[r["para"]]) for r in removed if r["para"] in remap]
    return out, removed


def volume_passage(bc: str, html: str, vol_p90: float, meta: dict, c: dict,
                   stats: Counter) -> dict | None:
    pc, hc = c["passages"], c["heads"]
    paras, removed = volume_paragraphs(html, pc, hc)
    stats["heads_removed"] += len(removed)
    for r in removed:
        stats[f"heads_rule_{r['rule']}"] += 1
    if not paras:
        stats["no_paragraphs"] += 1
        return None
    # windows with and without snapping, from the same draws, for the report
    unsnapped = windows(paras, dict(pc, para_snap=0), random.Random(f"{c['seed']}:{bc}"))
    stats["cand_unsnapped"] += len(unsnapped)
    stats["cand_unsnapped_on_break"] += sum(ends_on_break(paras, w[2]) for w in unsnapped)
    cands = windows(paras, pc, random.Random(f"{c['seed']}:{bc}"))
    stats["cand"] += len(cands)
    stats["cand_on_break"] += sum(ends_on_break(paras, w[2]) for w in cands)
    reject_on = set(pc["reject_on"])
    for s, e, parts in cands:
        # features of the window's own sentences (1a measured whole paragraphs)
        f = flags([{"text": " ".join(ss), "bpb": paras[i]["bpb"]} for i, ss in parts],
                  vol_p90, pc["flags"])
        bad = [x for x in f["fails"] if x in reject_on]
        for x in bad:
            stats[f"reject_{x}"] += 1
        if bad:
            continue
        sents, breaks = join_parts(parts)
        return {
            "passage_id": f"{bc}_p", "barcode": bc, "para_range": [s, e],
            "n_paras_volume": len(paras), "position": round(s / len(paras), 3),
            "sentences": sents, "para_breaks": breaks,
            "n_words": sum(len(x.split()) for x in sents), "flags": f,
            "ends_on_break": ends_on_break(paras, parts),
            "stripped": [{"rule": r["rule"], "text": r["text"]} for r in removed
                         if s <= r["para"] < e],
            "meta": meta,
        }
    stats["no_passing_window" if cands else "no_window"] += 1
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", default=PASSAGES)
    ap.add_argument("--force", action="store_true",
                    help="overwrite a frozen passages file (invalidates 1d and Stage 2)")
    a = ap.parse_args()
    c = cfg()
    if a.out == PASSAGES and os.path.exists(PASSAGES) and not a.force:
        sys.exit(f"{PASSAGES} is frozen; --force regenerates it and invalidates everything "
                 f"downstream (1d tags, Stage 2 specs)")
    vols = pd.read_csv(VOLUMES, dtype={"barcode": str})
    if a.limit:
        vols = vols.head(a.limit)
    by_bc = {b.barcode.upper(): b for b in vols.itertuples()}
    stats = Counter()
    recs = []
    for bc, html, p90 in iter_volumes(c["passages"]["idi_root"], list(by_bc)):
        b = by_bc[bc]
        stats["volumes"] += 1
        r = volume_passage(bc, html, p90, meta_block(b), c, stats)
        if r is None:
            continue
        r["pub_date"] = int(b.date)
        r["edition_year"] = None if pd.isna(b.edition_year) else int(b.edition_year)
        r["is_translation"] = bool(b.is_translation) if not pd.isna(b.is_translation) else False
        r["genre_top"] = b.genre_top
        recs.append(r)
    mc = c["minhash"]
    dups = near_duplicates([" ".join(r["sentences"]) for r in recs], mc["shingle_words"],
                           mc["num_perm"], mc["bands"], mc["threshold"])
    drop = {j for _, j, _ in dups}
    stats["minhash_pairs"] = len(dups)
    os.makedirs(W1B, exist_ok=True)
    with open(a.out, "w") as fo:
        for i, r in enumerate(recs):
            if i not in drop:
                fo.write(json.dumps(r, ensure_ascii=False) + "\n")
    stats["passages"] = len(recs) - len(drop)
    if a.out == PASSAGES:
        with open(PASSAGES_HASH, "w") as f:
            f.write(f"{file_sha256(PASSAGES)}  passages.jsonl\n")
    with open(os.path.join(W1B, "extract_stats.json" if a.out == PASSAGES
                           else "extract_stats_test.json"), "w") as f:
        json.dump({"stats": dict(stats),
                   "duplicates": [[recs[i]["passage_id"], recs[j]["passage_id"], s]
                                  for i, j, s in dups]}, f, indent=1)
    print(json.dumps(dict(stats), indent=1))
    print(f"{stats['passages']} passages from {stats['volumes']} volumes -> {a.out}")


if __name__ == "__main__":
    main()
