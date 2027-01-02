"""Mismatched dev prefixes, for discrimination (sequence-of-training.md, learning-rate pilot).

Each dev instance keeps the fields its metadata prefix printed, in the same order, and every
printed value is replaced by a different one:

  - Date: a year from a different period (1831-1850, ..., 1911-1930), drawn from the printed dev
    years of the other periods, weighted by how often each is printed.
  - every other field: a different value of that field, drawn from the printed dev values,
    weighted by frequency (Audience and Author gender have two values, so they simply flip).

A field whose dev values offer no alternative falls back to the printed train values (the real
dev set never needs this; tiny test corpora do). An empty prefix stays empty; summarize() leaves those instances out of discrimination. Draws are
seeded per instance (sha256 of SEED and the instance id), so the file is reproducible.

Output: <data_root>/mismatched/dev-NNNNN.parquet, row-aligned with text/dev-NNNNN.parquet and in
the same columns as a variant shard (instance_id, prefix, n_prefix_tokens, fields).

    python -m cpttrain.mismatch --data-root ../data --vocab .../vocab.txt
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from . import data as CD

SEED = "cpt-mismatch-20270101"
PERIODS = [(1831, 1850), (1851, 1870), (1871, 1890), (1891, 1910), (1911, 1930)]
LABEL = {"date": "Date", "genre": "Genre", "audience": "Audience", "gender": "Author gender",
         "nationality": "Author nationality", "occupation": "Author occupation"}
FIELD_OF = {v: k for k, v in LABEL.items()}


def period_of(year: int) -> int:
    for i, (a, b) in enumerate(PERIODS):
        if a <= year <= b:
            return i
    return 0 if year < PERIODS[0][0] else len(PERIODS) - 1


def parse(prefix: str) -> list[tuple[str, str]]:
    """[(field, value)] in printed order."""
    lines = prefix.split("\n")
    if lines[0] != "Context:" or prefix[-2:] != "\n\n":
        raise ValueError(f"not a Context: block: {prefix!r}")
    out = []
    for line in lines[1:]:
        if line:
            label, value = line.split(": ", 1)
            out.append((FIELD_OF[label], value))
    return out


def render(pairs: list[tuple[str, str]]) -> str:
    return "\n".join(["Context:"] + [f"{LABEL[f]}: {v}" for f, v in pairs]) + "\n\n"


def pools(prefixes) -> dict[str, Counter]:
    c = {f: Counter() for f in LABEL}
    for p in prefixes:
        for f, v in parse(p):
            c[f][v] += 1
    return c


def _rng(iid: str) -> np.random.Generator:
    h = hashlib.sha256(f"{SEED}:{iid}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little"))


def _draw(rng, counter: Counter, keep) -> str:
    vals = sorted(v for v in counter if keep(v))
    if not vals:
        raise ValueError("no different value to draw")
    w = np.array([counter[v] for v in vals], dtype=float)
    return vals[int(rng.choice(len(vals), p=w / w.sum()))]


def mismatch(prefix: str, iid: str, pool: dict[str, Counter], fallback=None) -> str:
    """fallback: a function returning the train pools, called only if the dev pool offers no
    different value."""
    rng = _rng(iid)
    out = []
    for f, v in parse(prefix):
        if f == "date":
            p = period_of(int(v))
            keep = lambda y, p=p: period_of(int(y)) != p     # noqa: E731
        else:
            keep = lambda x, v=v: x != v                      # noqa: E731
        src = pool[f] if any(keep(x) for x in pool[f]) or fallback is None else fallback()[f]
        out.append((f, _draw(rng, src, keep)))
    return render(out)


def build(root: Path, tok) -> list[Path]:
    root = Path(root)
    shards = CD.shard_list(root, "dev", "metadata")
    frames = [pd.read_parquet(s.prefix) for s in shards]
    pool = pools(p for df in frames for p in df.prefix)
    train_pool = {}

    def fallback():
        if not train_pool:
            train_pool.update(pools(p for t in CD.shard_list(root, "train", "metadata")
                                    for p in pd.read_parquet(t.prefix, columns=["prefix"]).prefix))
        return train_pool
    (root / "mismatched").mkdir(exist_ok=True)
    written = []
    for s, df in zip(shards, frames):
        t = pd.read_parquet(s.text, columns=["instance_id"])
        if not (t.instance_id.to_numpy() == df.instance_id.to_numpy()).all():
            raise CD.AlignmentError(f"{s.name}: metadata and text disagree")
        pref = [mismatch(p, i, pool, fallback) for p, i in zip(df.prefix, df.instance_id)]
        out = pd.DataFrame({"instance_id": df.instance_id, "prefix": pref,
                            "n_prefix_tokens": [len(tok.encode_ordinary(p)) for p in pref],
                            "fields": df.fields})
        path = root / "mismatched" / s.name
        out.to_parquet(path, index=False)
        written.append(path)
    (root / "mismatched" / "README.json").write_text(json.dumps({
        "built_by": "cpt/train/cpttrain/mismatch.py", "seed": SEED, "periods": PERIODS,
        "from": "metadata/dev-*", "n_instances": int(sum(len(f) for f in frames)),
        "pool_sizes": {f: len(c) for f, c in pool.items()},
        "used_train_fallback": bool(train_pool)}, indent=1))
    return written


def main(argv=None):
    from sfttrain.data import load_tokenizer
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-root", default=str(CD.DATA_ROOT))
    ap.add_argument("--vocab")
    a = ap.parse_args(argv)
    for p in build(Path(a.data_root), load_tokenizer(a.vocab, style="base")):
        print(p)


if __name__ == "__main__":
    main()
