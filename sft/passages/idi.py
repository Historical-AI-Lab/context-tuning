"""Read IDI middlematter for a list of barcodes from the local shards on PRO-G40.

Same lookup as stage1a/extract_passages.py: shard_index.csv gives the source shard; the local
et-NNNNN.parquet is that shard filtered to our selection, so rows are found by barcode.
"""
from __future__ import annotations

import os
import sys
from typing import Iterator

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def require_drive(root: str) -> None:
    if not os.path.isdir(os.path.join(root, "parquet")):
        sys.exit(f"{root} not mounted (PRO-G40 needed)")


def iter_volumes(root: str, barcodes: list[str], progress: bool = True
                 ) -> Iterator[tuple[str, str, float]]:
    """Yield (barcode, middlematter_gen html, bpb_p90_gen), grouped by shard."""
    require_drive(root)
    want = pd.DataFrame({"barcode": [b.upper() for b in barcodes]})
    idx = pd.read_csv(os.path.join(root, "shard_index.csv"), dtype={"barcode": str})
    idx["barcode"] = idx.barcode.str.upper()
    want = want.merge(idx[["barcode", "shard"]], on="barcode", how="left")
    missing = int(want.shard.isna().sum())
    if missing:
        print(f"warning: {missing} barcodes not in shard index", file=sys.stderr)
    want = want.dropna(subset=["shard"])
    groups = list(want.groupby("shard"))
    for gi, (shard, grp) in enumerate(groups):
        path = os.path.join(root, "parquet", f"et-{int(shard):05d}.parquet")
        bcs = [str(x).upper() for x in
               pq.read_table(path, columns=["barcode_src"]).column(0).to_pylist()]
        pos = {bc: i for i, bc in enumerate(bcs)}
        here = [b for b in grp.barcode if b in pos]
        for b in grp.barcode:
            if b not in pos:
                print(f"warning: {b} not in {os.path.basename(path)}", file=sys.stderr)
        if not here:
            continue
        t = pq.read_table(path, columns=["middlematter_gen", "bpb_p90_gen"])
        idx = pa.array([pos[b] for b in here])
        # large_string: gathering rows from a big shard overflows 32-bit string offsets
        texts = t.column("middlematter_gen").cast(pa.large_string()).take(idx).to_pylist()
        p90s = t.column("bpb_p90_gen").take(idx).to_pylist()
        for b, text, p90 in zip(here, texts, p90s):
            yield b, text or "", p90
        if progress and (gi + 1) % 50 == 0:
            print(f"  {gi + 1}/{len(groups)} shards", file=sys.stderr)
