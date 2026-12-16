"""Cut two sentence-numbered passages from each discovery book (needs PRO-G40 mounted).

    python stage1a/extract_passages.py              # -> work/1a/passages.jsonl
    python stage1a/extract_passages.py --limit 20   # quick test on 20 books

For each book: parse middlematter_gen with getET/print_text.py, drop <aside> paragraphs
(cross-volume duplicates) and non-English paragraphs, skip the first and last 2%, and try
random windows of about 16 sentences (at least 250 words; see config). Each gets the Stage 1c
rule features as flags. Two non-overlapping windows are kept per book: normally passing
ones, but about 5% of passage slots deliberately take a flag-failing window, so 1c can be
calibrated on the same material later.

Plan: sft/stage0-1a-plan.md, 3.4.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys

import pandas as pd
import pyarrow.parquet as pq

from common1a import BOOKS, PASSAGES, ROOT, W1A, cfg

sys.path.insert(0, os.path.join(ROOT, "getET"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "passages"))
from print_text import parse_paragraphs  # noqa: E402
from window import (ABBREVS, clean, dictionary, flags, in_dict, join_parts,  # noqa: E402,F401
                    meta_block, sentence_tokenizer, short_title, windows)


def slot_fails(passage_id: str, seed: int, share: float) -> bool:
    h = hashlib.sha1(f"{seed}:fail:{passage_id}".encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF < share


def book_passages(bc: str, html: str, vol_p90: float, meta: dict, c: dict) -> list[dict]:
    pc = c["passages"]
    raw = parse_paragraphs(html)
    langs = set(pc["languages"])
    paras = [p for p in raw if p["text"] and not p["in_aside"] and p["lang"] in langs]
    k = int(len(paras) * pc["edge_skip"])
    paras = paras[k: len(paras) - k] if k else paras
    if not paras:
        return []
    tok = sentence_tokenizer()
    for p in paras:
        p["text"] = clean(p["text"])
        p["sents"] = [s for s in tok.tokenize(p["text"]) if s.strip()]
    rng = random.Random(f"{c['seed']}:{bc}")
    cands = [(s, e, parts, flags(paras[s:e], vol_p90, pc["flags"]))
             for (s, e, parts) in windows(paras, pc, rng)]
    out, used = [], []
    for slot in range(pc["per_book"]):
        pid = f"{bc}_{slot}"
        want_fail = slot_fails(pid, c["seed"], pc["fail_share"])
        free = [x for x in cands if all(x[1] <= a or x[0] >= b for a, b in used)]
        pool = [x for x in free if bool(x[3]["fails"]) == want_fail] or \
               [x for x in free if not x[3]["fails"]] or free
        if not pool:
            break
        s, e, parts, f = pool[0]
        used.append((s, e))
        sents, breaks = join_parts(parts)
        out.append({
            "passage_id": pid, "barcode": bc, "para_range": [s, e], "n_paras_volume": len(paras),
            "position": round(s / len(paras), 3), "sentences": sents, "para_breaks": breaks,
            "n_words": sum(len(x.split()) for x in sents), "flags": f,
            "passes_1c": not f["fails"], "drawn_as_failing": want_fail and bool(f["fails"]),
            "meta": meta,
        })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", default=PASSAGES)
    a = ap.parse_args()
    c = cfg()
    root = c["passages"]["idi_root"]
    if not os.path.isdir(os.path.join(root, "parquet")):
        sys.exit(f"{root} not mounted")
    books = pd.read_csv(BOOKS, dtype={"barcode": str})
    if a.limit:
        books = books.head(a.limit)
    idx = pd.read_csv(os.path.join(root, "shard_index.csv"), dtype={"barcode": str})
    idx["barcode"] = idx.barcode.str.upper()
    books = books.merge(idx, on="barcode", how="left")
    missing = books.shard.isna().sum()
    if missing:
        print(f"warning: {missing} books not in shard index", file=sys.stderr)
    books = books.dropna(subset=["shard"])
    os.makedirs(W1A, exist_ok=True)
    n_out, n_books, n_short = 0, 0, 0
    with open(a.out, "w") as fo:
        groups = list(books.groupby("shard"))
        for gi, (shard, grp) in enumerate(groups):
            path = os.path.join(root, "parquet", f"et-{int(shard):05d}.parquet")
            # Local et-NNNNN files are source shard NNNNN filtered to our selection, so the
            # index's row numbers don't apply: find each book by barcode.
            bcs = [str(x).upper() for x in
                   pq.read_table(path, columns=["barcode_src"]).column(0).to_pylist()]
            pos = {bc: i for i, bc in enumerate(bcs)}
            want = [b for b in grp.itertuples() if b.barcode in pos]
            for b in grp.itertuples():
                if b.barcode not in pos:
                    print(f"warning: {b.barcode} not in {os.path.basename(path)}", file=sys.stderr)
            if not want:
                continue
            t = pq.read_table(path, columns=["middlematter_gen", "bpb_p90_gen"])
            rows = t.take(pa_indices([pos[b.barcode] for b in want])).to_pylist()
            for row, b in zip(rows, want):
                ps = book_passages(b.barcode, row["middlematter_gen"] or "",
                                   row["bpb_p90_gen"], meta_block(b), c)
                n_books += 1
                n_short += len(ps) < c["passages"]["per_book"]
                for p in ps:
                    fo.write(json.dumps(p, ensure_ascii=False) + "\n")
                    n_out += 1
            if (gi + 1) % 50 == 0:
                print(f"  {gi + 1}/{len(groups)} shards, {n_out} passages", file=sys.stderr)
    print(f"{n_out} passages from {n_books} books ({n_short} books gave fewer than "
          f"{c['passages']['per_book']}) -> {a.out}")


def pa_indices(rows):
    import pyarrow as pa
    return pa.array([int(r) for r in rows])


if __name__ == "__main__":
    main()
