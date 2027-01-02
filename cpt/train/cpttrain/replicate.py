"""The replicate corpus for runs 4a and 4b (sequence-of-training.md): Y then X, each half in a
fresh stratified order.

X is the stored stream up to the step boundary at which 1.0B text tokens have been seen
(data.half_rows, batch 256), Y the rest less the short last batch (170 instances), which no
run trains on. Within each half, instances get a new seeded stratified order, built as
cpt/prefixes.py builds the stored one (shuffle within each period × stratum group, evenly spaced
ranks, sort by rank), so every prefix of either half is again a stratified sample. Runs 4a (E)
and 4b (C) read the same files, so they see the same passages in the same order, and every
instance keeps the prefix it has in cpt/data/.

Output: <out>/text/, <out>/<variant>/ (train shards of 10,000 rows, reordered; dev shards copied
unchanged, with mismatched/ if present) and manifest.json, which records first_half_rows (the
trainer's "half" milestone), the seed, and a hash of the new instance order.

    python -m cpttrain.replicate --src ../data --out ../data_rep

Needs about 24 GB of memory (the text of all train shards is held once) and about 2 minutes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from . import data as CD

SEED = "cpt-order-replicate-20270101"
SHARD_ROWS = 10_000


def _uniform(iid: str, seed: str) -> float:
    h = hashlib.sha256(f"{seed}:{iid}".encode()).digest()
    return float(np.random.default_rng(int.from_bytes(h[:8], "little")).random(1)[0])


def stratified_order(meta: pd.DataFrame, seed: str) -> np.ndarray:
    """meta: instance_id, period, stratum_group (any index). Returns meta's index values in a
    seeded stratified order (cpt/prefixes.py stratified_order, with another seed)."""
    m = meta.copy()
    m["u"] = [_uniform(i, seed) for i in m.instance_id]
    m = m.sort_values(["period", "stratum_group", "u"])
    pos = m.groupby(["period", "stratum_group"]).cumcount()
    n = m.groupby(["period", "stratum_group"]).instance_id.transform("size")
    m["rank"] = (pos + 0.5) / n
    return m.sort_values(["rank", "u"]).index.to_numpy()


def plan_order(light: pd.DataFrame, batch_size: int, half_tokens: int, seed: str) -> dict:
    """light: the stored stream's instance_id, period, stratum_group, n_text_tokens, in order."""
    counts = light.n_text_tokens.to_numpy().astype(np.int64)
    n = len(light)
    keep = n - n % batch_size
    xr = CD.half_rows(counts, batch_size, half_tokens)
    x, y = light.iloc[:xr], light.iloc[xr:keep]
    order = np.concatenate([stratified_order(y, seed), stratified_order(x, seed)])
    assert len(order) == keep and len(set(order.tolist())) == keep
    return {"order": order, "x_rows": xr, "y_rows": keep - xr,
            "dropped": light.instance_id.iloc[keep:].tolist()}


def _large(schema: pa.Schema) -> pa.Schema:
    """string -> large_string, so one column can hold more than 2 GB (the train text does)."""
    return pa.schema([f.with_type(pa.large_string()) if f.type == pa.string() else f
                      for f in schema])


def _read_all(paths: list[Path]) -> tuple[pa.Table, pa.Schema]:
    tabs = [pq.read_table(p) for p in paths]
    schema = tabs[0].schema
    return pa.concat_tables([t.cast(_large(schema)) for t in tabs]), schema


def _write(tab: pa.Table, schema: pa.Schema, order: np.ndarray, folder: Path) -> list[str]:
    """Shards of SHARD_ROWS rows in `order`, in the source shards' own schema."""
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for k, s in enumerate(range(0, len(order), SHARD_ROWS)):
        name = f"train-{k:05d}.parquet"
        pq.write_table(tab.take(pa.array(order[s:s + SHARD_ROWS])).cast(schema), folder / name,
                       compression="zstd")        # as cpt/data
        names.append(name)
    return names


def build(src: Path, out: Path, variants=("metadata", "metadataless"), batch_size: int = 256,
          half_tokens: int = CD.HALF_TOKENS, seed: str = SEED, say=print) -> dict:
    src, out = Path(src), Path(out)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} is not empty")
    t0 = time.time()
    shards = CD.shard_list(src, "train", variants[0])
    light = pd.concat([pd.read_parquet(s.text, columns=["instance_id", "period", "stratum_group",
                                                        "n_text_tokens"]) for s in shards],
                      ignore_index=True)
    p = plan_order(light, batch_size, half_tokens, seed)
    order = p["order"]
    ids = light.instance_id.to_numpy()[order]
    say(f"order: {p['y_rows']:,} rows of Y, then {p['x_rows']:,} of X; "
        f"{len(p['dropped'])} dropped ({time.time() - t0:.0f}s)")
    for folder in ["text", *variants]:
        tab, schema = _read_all([src / folder / s.name for s in shards])
        if not np.array_equal(tab.column("instance_id").to_numpy(zero_copy_only=False),
                              light.instance_id.to_numpy()):
            raise CD.AlignmentError(f"{folder}/ is not aligned with text/")
        _write(tab, schema, order, out / folder)
        del tab
        say(f"wrote {folder}/ ({time.time() - t0:.0f}s)")
    for folder in ["text", *variants, "mismatched"]:
        if (src / folder).exists():
            (out / folder).mkdir(parents=True, exist_ok=True)
            for f in sorted((src / folder).glob("dev-*.parquet")) + sorted(
                    (src / folder).glob("README.json")):
                shutil.copy2(f, out / folder / f.name)
    for folder in variants:                          # the trainer's own check, on every shard
        for s in CD.shard_list(out, "train", folder):
            CD.load_shard(s, folder)
    counts = light.n_text_tokens.to_numpy().astype(np.int64)[order]
    sm = src / "manifest.json"
    man = {
        "built_by": "cpt/train/cpttrain/replicate.py", "built": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "source": str(src), "source_manifest_sha256": hashlib.sha256(sm.read_bytes()).hexdigest()
        if sm.exists() else None,
        "source_manifest": json.loads(sm.read_text()) if sm.exists() else None,
        "seed": seed, "batch_size": batch_size, "half_tokens": half_tokens,
        "halves": ["Y", "X"], "first_half_rows": p["y_rows"], "second_half_rows": p["x_rows"],
        "first_half_tokens": int(counts[:p["y_rows"]].sum()),
        "second_half_tokens": int(counts[p["y_rows"]:].sum()),
        "source_x_rows": p["x_rows"], "dropped_instances": p["dropped"],
        "n_rows": int(len(order)), "n_text_tokens": int(counts.sum()),
        "variants": list(variants),
        "order_sha256": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
    }
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    say(f"done: {man['n_rows']:,} rows, order {man['order_sha256'][:12]} "
        f"({time.time() - t0:.0f}s)")
    return man


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the Y-then-X replicate corpus (runs 4a, 4b)")
    ap.add_argument("--src", default=str(CD.DATA_ROOT))
    ap.add_argument("--out", required=True)
    ap.add_argument("--variants", nargs="+", default=["metadata", "metadataless"])
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--half-tokens", type=float, default=CD.HALF_TOKENS)
    a = ap.parse_args(argv)
    build(Path(a.src), Path(a.out), tuple(a.variants), a.batch_size, int(a.half_tokens))


if __name__ == "__main__":
    main()
