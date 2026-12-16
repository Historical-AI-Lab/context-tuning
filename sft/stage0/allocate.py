"""Stratified allocation over genre x decade x audience (plan 2.6).

    python sft/stage0/allocate.py --n 1000 [--split dev] [--out PATH]

Reads sft/work/volumes.parquet (gate == keep) and sft/config/targets.yaml, and writes
an allocation table: for each (genre, decade, juvenile) cell, the available volumes,
the ideal target and the allocated count. Demand a cell cannot meet is redistributed
to cells that still have supply, in proportion to their targets, so the total is met
whenever the pool is large enough. Cells whose demand exceeds supply are reported.

`allocate()` and `draw()` are imported by sft/stage1a/sample_books.py.
"""
from __future__ import annotations

import argparse
import os
import random

import pandas as pd
import yaml

from common import CONFIG, WORK


def decade(year) -> int:
    return int(year) // 10 * 10


def strata(vol: pd.DataFrame) -> pd.DataFrame:
    v = vol.copy()
    v["stratum_genre"] = v.genre_top.where(~v.genre_top.isin(["none", "tie"]), "unlabeled")
    v["decade"] = v.date.map(decade)
    v["juv"] = v.juvenile == "y"
    return v


def _fill(target: pd.Series, avail: pd.Series, total: int) -> pd.Series:
    """Integer allocation <= avail, proportional to target, summing to min(total, avail.sum())."""
    total = int(min(total, avail.sum()))
    alloc = pd.Series(0, index=target.index, dtype=int)
    open_ = avail > 0
    remaining = total
    while remaining > 0 and open_.any():
        w = target.where(open_, 0.0)
        if w.sum() <= 0:
            w = avail.where(open_, 0).astype(float)
        share = w / w.sum() * remaining
        add = share.astype(int)
        # distribute the rounding remainder to the largest fractional parts
        short = remaining - add.sum()
        if short > 0:
            frac = (share - add).sort_values(ascending=False)
            add[frac.index[:short]] += 1
        add = add.clip(upper=avail - alloc)
        if add.sum() == 0:
            # tiny weights rounded to zero everywhere: give one to each open cell in order
            for i in w[w > 0].sort_values(ascending=False).index:
                if remaining == 0:
                    break
                if alloc[i] < avail[i]:
                    alloc[i] += 1
                    remaining -= 1
            open_ = alloc < avail
            continue
        alloc += add
        remaining -= int(add.sum())
        open_ = alloc < avail
    return alloc


def allocate(vol: pd.DataFrame, n: int, targets: dict) -> pd.DataFrame:
    v = strata(vol)
    g_w = {g: float(w) for g, w in targets["genres"].items()}
    d_w = {int(d): float(w) for d, w in targets["decades"].items()}
    juv = float(targets.get("juvenile_share", 0))

    avail = v.groupby(["stratum_genre", "decade", "juv"]).size()
    idx = pd.MultiIndex.from_product([list(g_w), list(d_w), [False, True]],
                                     names=["stratum_genre", "decade", "juv"])
    avail = avail.reindex(idx, fill_value=0)
    gs, ds = sum(g_w.values()), sum(d_w.values())
    target = pd.Series([g_w[g] / gs * d_w[d] / ds * (juv if j else 1 - juv) * n
                        for g, d, j in idx], index=idx)

    alloc = _fill(target, avail, n)
    out = pd.DataFrame({"available": avail, "target": target.round(2), "allocated": alloc})
    out["short"] = (out.target - out.available).clip(lower=0).round(2)
    return out.reset_index()


def draw(vol: pd.DataFrame, allocation: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Sample volumes per the allocation; adds a `weight` column (available / allocated),
    the inverse sampling probability within the cell, for re-weighting to the corpus."""
    v = strata(vol)
    rng = random.Random(seed)
    parts = []
    for row in allocation.itertuples():
        if row.allocated <= 0:
            continue
        cell = v[(v.stratum_genre == row.stratum_genre) & (v.decade == row.decade) & (v.juv == row.juv)]
        ids = sorted(cell.barcode)
        pick = set(rng.sample(ids, row.allocated))
        sel = cell[cell.barcode.isin(pick)].copy()
        sel["weight"] = row.available / row.allocated
        parts.append(sel)
    return pd.concat(parts, ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--split", default="dev")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    vol = pd.read_parquet(os.path.join(WORK, "volumes.parquet"))
    vol = vol[(vol.gate == "keep") & (vol.split == a.split)]
    with open(os.path.join(CONFIG, "targets.yaml")) as f:
        targets = yaml.safe_load(f)
    al = allocate(vol, a.n, targets)
    out = a.out or os.path.join(WORK, f"allocation_{a.split}_{a.n}.csv")
    al.to_csv(out, index=False)
    by_g = al.groupby("stratum_genre")[["available", "target", "allocated"]].sum()
    print(by_g.round(1).sort_values("target", ascending=False).to_string())
    print(f"\nallocated {al.allocated.sum()} of {a.n}; cells short of target: "
          f"{(al.short > 0).sum()}  -> {out}")


if __name__ == "__main__":
    main()
