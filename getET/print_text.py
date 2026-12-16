#!/usr/bin/env python3
"""
print_text.py -- Phase 3 of the IB-HL-ET pipeline.

Reads the local Parquet master (<dest>/parquet/et-*.parquet) and writes one
plaintext file per volume, applying a chosen paragraph filter to the annotated
middlematter HTML. Network-free and fully re-runnable: the master is filter-free,
so you can regenerate txt/ with a different --filter at any time.

    txt/{barcode[:2]}/{barcode}{suffix}      two-level fan-out (455k files in one
                                             dir is hostile to Finder and ls)

Filters:
  none       every paragraph, tags stripped
  dedup      drop <aside> cross-volume duplicates, keep all bpb        [default]
  dedup-hi   dedup + drop paragraphs above the volume's bpb p90 only
             (the Phase-1 recommendation: cut the non-English / tabular / math
             junk, keep clean-but-predictable prose that the low-bpb cut loses)
  idi        dedup + bpb p10-p90  (reproduces processed_middlematter_gen)
  custom     dedup + --bpb-lo / --bpb-hi percentiles

Benchmark volumes (benchmark_excluded in selection.csv) are EXCLUDED BY DEFAULT:
this script emits Talkie continued-pretraining text and training on a benchmark
source contaminates the measurement. --include-benchmark overrides with a warning.

    python print_text.py --dest /Volumes/PRO-G40/IDI-enriched --filter dedup
    python print_text.py --dest /Volumes/PRO-G40/IDI-enriched --compare-processed 20

See -h for the full CLI.
"""

from __future__ import annotations

import argparse
import glob
import os
import random
import re
import sys
from collections import Counter
from html.parser import HTMLParser

import numpy as np
import pyarrow.parquet as pq

N_SHARDS = 4916
SRC_BASE = ("datasets/institutional/institutional-books-hl-enriched-text"
            "/train/data/train-{:05d}-of-04916.parquet")


# ---------------------------------------------------------------------------
# HTML extraction (shared shape with dup_bpb_report.py, verified against the
# dataset card). aside -> data-cluster ; <p> -> data-clusterid -- different keys.
# ---------------------------------------------------------------------------

class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack: list[str] = []
        self.paras: list[dict] = []
        self.cur: dict | None = None

    def handle_starttag(self, tag, attrs):
        self.stack.append(tag)
        if tag == "p":
            self.cur = {"attrs": dict(attrs), "in_aside": "aside" in self.stack,
                        "text": []}

    def handle_endtag(self, tag):
        if tag == "p" and self.cur is not None:
            self.cur["text"] = "".join(self.cur["text"])
            self.paras.append(self.cur)
            self.cur = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i] == tag:
                del self.stack[i]
                break

    def handle_data(self, data):
        if self.cur is not None:
            self.cur["text"].append(data)


def parse_paragraphs(html: str) -> list[dict]:
    if not html:
        return []
    ex = Extract()
    ex.feed(html)
    out = []
    for p in ex.paras:
        try:
            bpb = float(p["attrs"].get("data-bpb", "nan"))
        except ValueError:
            bpb = float("nan")
        out.append({
            "text": " ".join(p["text"].split()),
            "bpb": bpb,
            "lang": p["attrs"].get("data-language", ""),
            "in_aside": p["in_aside"],
        })
    return out


def plain_from_html(html: str) -> str:
    return "\n\n".join(p["text"] for p in parse_paragraphs(html) if p["text"])


# ---------------------------------------------------------------------------
# filter
# ---------------------------------------------------------------------------

def keep_mask(paras: list[dict], mode: str, p10: float, p90: float,
              bpb_lo: float, bpb_hi: float, lang: str | None) -> list[bool]:
    bpbs = np.array([p["bpb"] for p in paras], dtype=float)
    finite = bpbs[~np.isnan(bpbs)]

    if mode == "custom" and finite.size:
        lo = np.percentile(finite, bpb_lo)
        hi = np.percentile(finite, bpb_hi)
    else:
        lo, hi = p10, p90

    out = []
    for i, p in enumerate(paras):
        k = True
        if mode != "none" and p["in_aside"]:
            k = False
        if k and mode in ("idi", "custom") and not np.isnan(p["bpb"]):
            if not (lo <= p["bpb"] <= hi):
                k = False
        if k and mode == "dedup-hi" and not np.isnan(p["bpb"]) and not np.isnan(hi):
            if p["bpb"] > hi:
                k = False
        if k and lang and p["lang"] and p["lang"] != lang:
            k = False
        out.append(k)
    return out


def render_volume(mid_html: str, front_html: str, back_html: str,
                  args, p10: float, p90: float) -> tuple[str, int, int]:
    paras = parse_paragraphs(mid_html)
    mask = keep_mask(paras, args.filter, p10, p90,
                     args.bpb_lo, args.bpb_hi, args.lang)
    body = [p["text"] for p, k in zip(paras, mask) if k and p["text"]]
    parts = []
    if args.include_front:
        f = plain_from_html(front_html)
        if f:
            parts.append(f)
    parts.append("\n\n".join(body))
    if args.include_back:
        b = plain_from_html(back_html)
        if b:
            parts.append(b)
    return "\n\n".join(x for x in parts if x), len(paras), sum(mask)


# ---------------------------------------------------------------------------
# selection.csv -> benchmark flag
# ---------------------------------------------------------------------------

def load_benchmark_flags(dest: str) -> dict[str, bool]:
    import pandas as pd
    df = pd.read_csv(os.path.join(dest, "selection.csv"), dtype={"barcode": str})
    return dict(zip(df["barcode"], df["benchmark_excluded"].astype(bool)))


# ---------------------------------------------------------------------------
# main print
# ---------------------------------------------------------------------------

def cmd_print(args) -> None:
    files = sorted(glob.glob(os.path.join(args.parquet_dir, "et-*.parquet")))
    if not files:
        sys.exit(f"no parquet master at {args.parquet_dir}")

    bench = load_benchmark_flags(args.dest)
    n_bench = sum(bench.values())
    if args.include_benchmark:
        print("!" * 72)
        print(f"!!  --include-benchmark: {n_bench} benchmark-source volumes WILL be")
        print("!!  written. Do NOT use this output to train a model that is later")
        print("!!  scored on the ChronoLogic benchmark.")
        print("!" * 72)
    else:
        print(f"excluding {n_bench} benchmark_excluded volumes (default)")

    only = None
    if args.barcodes:
        with open(args.barcodes) as f:
            only = {ln.strip() for ln in f if ln.strip()}
        print(f"restricting to {len(only)} barcodes from {args.barcodes}")

    cols = ["barcode_src", "middlematter_gen", "bpb_p10_gen", "bpb_p90_gen"]
    if args.include_front:
        cols.append("frontmatter_gen")
    if args.include_back:
        cols.append("backmatter_gen")

    out_root = os.path.join(args.dest, args.out)
    os.makedirs(out_root, exist_ok=True)

    n_written = n_skip_bench = n_skip_only = n_empty = 0
    tot_paras = tot_kept = 0
    for fi, fp in enumerate(files):
        tbl = pq.read_table(fp, columns=cols)
        d = tbl.to_pydict()
        for k in range(tbl.num_rows):
            bc = d["barcode_src"][k]
            if only is not None and bc not in only:
                n_skip_only += 1
                continue
            if not args.include_benchmark and bench.get(bc, False):
                n_skip_bench += 1
                continue
            p10 = d["bpb_p10_gen"][k]
            p90 = d["bpb_p90_gen"][k]
            p10 = float(p10) if p10 is not None else float("nan")
            p90 = float(p90) if p90 is not None else float("nan")
            text, npar, nkept = render_volume(
                d["middlematter_gen"][k] or "",
                (d.get("frontmatter_gen") or [None] * tbl.num_rows)[k] or "",
                (d.get("backmatter_gen") or [None] * tbl.num_rows)[k] or "",
                args, p10, p90)
            tot_paras += npar
            tot_kept += nkept
            if not text.strip():
                n_empty += 1
                continue
            sub = os.path.join(out_root, bc[:2])
            os.makedirs(sub, exist_ok=True)
            with open(os.path.join(sub, bc + args.suffix), "w") as fh:
                fh.write(text)
                fh.write("\n")
            n_written += 1
        if (fi + 1) % 200 == 0 or fi + 1 == len(files):
            print(f"  {fi + 1}/{len(files)} shards  {n_written} files", file=sys.stderr)

    print(f"\n--- done ({args.filter}) ---")
    print(f"  files written:   {n_written}  -> {out_root}/{{xx}}/*{args.suffix}")
    print(f"  skipped (benchmark_excluded): {n_skip_bench}")
    if only is not None:
        print(f"  skipped (not in --barcodes): {n_skip_only}")
    print(f"  empty after filter (no file): {n_empty}")
    if tot_paras:
        print(f"  paragraphs kept: {tot_kept:,} / {tot_paras:,} "
              f"= {100 * tot_kept / tot_paras:.1f}%")


# ---------------------------------------------------------------------------
# --compare-processed : round-trip validation of the HTML parser
# ---------------------------------------------------------------------------

def _tok(text: str) -> Counter:
    return Counter(re.findall(r"\w+", text.lower()))


def _jaccard(a: Counter, b: Counter) -> float:
    inter = sum((a & b).values())
    union = sum((a | b).values())
    return inter / union if union else 1.0


def cmd_compare(args, n: int) -> None:
    import pandas as pd
    from huggingface_hub import HfFileSystem

    idx = pd.read_csv(os.path.join(args.dest, "shard_index.csv"),
                      dtype={"barcode": str}).set_index("barcode")
    files = sorted(glob.glob(os.path.join(args.parquet_dir, "et-*.parquet")))
    rng = random.Random(1914)
    rng.shuffle(files)

    # one volume from each of n distinct output shards, for spread across the
    # sort order (a single shard is not a representative parser test)
    picked: list[tuple[str, str, float, float]] = []  # bc, html, p10, p90
    for fp in files[:n]:
        t = pq.read_table(fp, columns=["barcode_src", "middlematter_gen",
                                       "bpb_p10_gen", "bpb_p90_gen"])
        d = t.to_pydict()
        k = rng.randrange(t.num_rows)
        picked.append((d["barcode_src"][k], d["middlematter_gen"][k] or "",
                       float(d["bpb_p10_gen"][k]), float(d["bpb_p90_gen"][k])))

    fs = HfFileSystem()
    by_shard: dict[int, list] = {}
    for bc, html, p10, p90 in picked:
        sh = int(idx.loc[bc, "shard"])
        by_shard.setdefault(sh, []).append((bc, html, p10, p90))

    print(f"comparing {len(picked)} volumes across {len(by_shard)} source shards")
    results = []
    for sh, items in sorted(by_shard.items()):
        with fs.open(SRC_BASE.format(sh), "rb") as f:
            src = pq.ParquetFile(f).read(
                columns=["barcode_src", "processed_middlematter_gen"]).to_pydict()
        proc_by_bc = dict(zip(src["barcode_src"], src["processed_middlematter_gen"]))
        for bc, html, p10, p90 in items:
            proc = proc_by_bc.get(bc) or ""
            paras = parse_paragraphs(html)
            mask = keep_mask(paras, "idi", p10, p90, 10, 90, None)
            ours = "\n\n".join(p["text"] for p, kmask in zip(paras, mask)
                               if kmask and p["text"])
            j = _jaccard(_tok(ours), _tok(proc))
            results.append((bc, j, len(_tok(ours)), len(_tok(proc))))
            flag = "  <-- LOW" if j < 0.95 else ""
            print(f"  {bc}  jaccard={j:.4f}  "
                  f"our_types={len(_tok(ours))} idi_types={len(_tok(proc))}{flag}")

    js = [r[1] for r in results]
    print(f"\nmean jaccard {np.mean(js):.4f}  min {min(js):.4f}  "
          f"(expect > 0.98; < 0.95 means the parser drops/dupes content)")


# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest", required=True)
    ap.add_argument("--filter", default="dedup",
                    choices=["none", "dedup", "dedup-hi", "idi", "custom"])
    ap.add_argument("--bpb-lo", type=float, default=10.0,
                    help="Lower bpb percentile (0-100) for --filter custom.")
    ap.add_argument("--bpb-hi", type=float, default=90.0,
                    help="Upper bpb percentile (0-100) for --filter custom.")
    ap.add_argument("--include-front", action="store_true")
    ap.add_argument("--include-back", action="store_true")
    ap.add_argument("--lang", default=None,
                    help="Keep only paragraphs whose data-language == this code.")
    ap.add_argument("--include-benchmark", action="store_true",
                    help="Include benchmark_excluded volumes (loud warning).")
    ap.add_argument("--barcodes", default=None,
                    help="Print only barcodes listed in this file.")
    ap.add_argument("--out", default="txt", help="Output dir under --dest.")
    ap.add_argument("--suffix", default=".txt")
    ap.add_argument("--compare-processed", type=int, default=None, metavar="N",
                    help="Validate the parser: for N random volumes, compare our "
                         "--filter idi output against processed_middlematter_gen "
                         "from the source shard (token-multiset Jaccard).")
    args = ap.parse_args()

    args.dest = os.path.abspath(args.dest)
    args.parquet_dir = os.path.join(args.dest, "parquet")
    for pct in (args.bpb_lo, args.bpb_hi):
        if not 0 <= pct <= 100:
            sys.exit("--bpb-lo / --bpb-hi are percentiles in [0, 100]")

    if args.compare_processed:
        cmd_compare(args, args.compare_processed)
    else:
        cmd_print(args)


if __name__ == "__main__":
    main()
