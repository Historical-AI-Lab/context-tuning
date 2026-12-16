"""Small MinHash + LSH for passage-level near-duplicate checks (plan 1.6). No dependencies
beyond numpy; a few thousand passages need nothing faster."""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict

import numpy as np

_P = (1 << 31) - 1     # a*x + b stays below 2**63 in uint64


def shingles(text: str, k: int = 5) -> set[int]:
    w = re.findall(r"\w+", text.lower())
    if len(w) < k:
        w = w + [""] * (k - len(w))
    return {int.from_bytes(hashlib.blake2b(" ".join(w[i:i + k]).encode(), digest_size=8)
                           .digest(), "little") % _P for i in range(len(w) - k + 1)}


def signature(sh: set[int], num_perm: int = 128, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    a = rng.integers(1, _P, num_perm, dtype=np.uint64)[:, None]
    b = rng.integers(0, _P, num_perm, dtype=np.uint64)[:, None]
    xs = np.fromiter(sh, dtype=np.uint64, count=len(sh))[None, :]
    return ((a * xs + b) % _P).min(axis=1)


def near_duplicates(texts: list[str], k: int = 5, num_perm: int = 128, bands: int = 32,
                    threshold: float = 0.5) -> list[tuple[int, int, float]]:
    """Pairs (i, j, estimated Jaccard) with i < j and estimate >= threshold."""
    sigs = [signature(shingles(t, k), num_perm) for t in texts]
    rows = num_perm // bands
    buckets = defaultdict(list)
    for i, s in enumerate(sigs):
        for bnd in range(bands):
            buckets[(bnd, s[bnd * rows:(bnd + 1) * rows].tobytes())].append(i)
    pairs = set()
    for ids in buckets.values():
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                pairs.add((ids[x], ids[y]))
    out = []
    for i, j in sorted(pairs):
        est = float(np.mean(sigs[i] == sigs[j]))
        if est >= threshold:
            out.append((i, j, round(est, 3)))
    return out
