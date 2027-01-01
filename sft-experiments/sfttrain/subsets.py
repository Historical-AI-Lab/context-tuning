"""Learning-curve subsets: select(df, set_name, q) (phase2-plan.md §3; notebook 2026-12-20 §7).

  full, restricted   rows of the set with curve_u <= q
  matched            rows with curve_u <= q * m_c, where m_c is cell c's matched share
                     (unassigned cells: m_c = 1, since all their pairs are in every set)
  equal counts       restricted and matched are then trimmed to the same size by dropping
                     the rows with the highest effective rank (curve_u / m_c), ties by spec_id

curve_u is uniform within each cell, so every subset stays stratified by cell and subsets
nest as q grows.
"""

from __future__ import annotations

import hashlib
import sys

import numpy as np
import pandas as pd

from .data import HERE, SET_COLUMNS

DEV_SLICE = HERE / "data" / "dev_slice_v1.csv"
DEV_FRACTION = 0.05            # D4
DEV_SEED = 20261221

CURVE_POINTS = (0.125, 0.25, 0.5, 1.0)       # D5


def matched_share(df: pd.DataFrame) -> pd.Series:
    """m_c per cell: matched pairs / all training pairs in the cell."""
    tr = df[df.in_sft_full]
    return tr.groupby("cell").in_sft_matched.mean()


def _effective_rank(df: pd.DataFrame, set_name: str) -> pd.Series:
    if set_name == "matched":
        return df.curve_u / df.cell.map(matched_share(df))
    return df.curve_u


def _candidates(df: pd.DataFrame, set_name: str, q: float) -> pd.DataFrame:
    if set_name not in SET_COLUMNS:
        raise ValueError(f"unknown set {set_name!r}")
    if not 0 < q <= 1:
        raise ValueError(f"q must be in (0, 1], got {q}")
    rank = _effective_rank(df, set_name)
    keep = df[SET_COLUMNS[set_name]] & (rank <= q + 1e-12)
    return df[keep].assign(_rank=rank[keep])


def select(df: pd.DataFrame, set_name: str, q: float = 1.0) -> pd.DataFrame:
    """The training rows of `set_name` at curve point q, sorted by spec_id."""
    out = _candidates(df, set_name, q)
    if set_name in ("restricted", "matched"):
        n = min(len(_candidates(df, "restricted", q)), len(_candidates(df, "matched", q)))
        out = out.sort_values(["_rank", "spec_id"]).head(n)
    return out.drop(columns="_rank").sort_values("spec_id")


def subset_hash(rows: pd.DataFrame) -> str:
    """Short hash of the sorted spec_ids, recorded in every run manifest."""
    h = hashlib.sha256("\n".join(sorted(map(str, rows.spec_id))).encode()).hexdigest()
    return h[:12]


# ----------------------------------------------------------------------------- dev slice (D4)

def draw_dev_slice(df: pd.DataFrame, frac: float = DEV_FRACTION, seed: int = DEV_SEED):
    """Whole training author groups, in a seeded random order, until about `frac` of the
    full set's pairs. Used only in the pilot, to choose method, epochs and LR."""
    tr = df[df.in_sft_full]
    sizes = tr.groupby("author_group").size()
    order = np.random.default_rng(seed).permutation(sorted(sizes.index))
    target, picked, n = frac * len(tr), [], 0
    for g in order:
        if n >= target:
            break
        picked.append(g)
        n += sizes[g]
    return tr[tr.author_group.isin(picked)].spec_id.sort_values()


def load_dev_slice() -> set:
    return set(pd.read_csv(DEV_SLICE).spec_id.astype(str))


def dev_mask(df: pd.DataFrame) -> pd.Series:
    """Rows in the dev slice: the frozen v1 ids, plus (structured-sft v3) each abstention row
    whose source question is in it, so a refusal never trains while its source is scored."""
    dev = load_dev_slice()
    m = df.spec_id.isin(dev)
    if "source_spec_id" in df:
        m |= df.is_abstention.astype(bool) & df.source_spec_id.isin(dev)
    return m


def main(argv=None):
    """python -m sfttrain.subsets [--force]: write the frozen dev slice and print sizes."""
    import argparse
    from .data import load_instances
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    df = load_instances()
    if DEV_SLICE.exists() and not a.force:
        sys.exit(f"{DEV_SLICE} exists and is frozen; pass --force to redraw")
    ids = draw_dev_slice(df)
    ids.to_frame().to_csv(DEV_SLICE, index=False)
    dev = df[df.spec_id.isin(set(ids))]
    print(f"dev slice: {len(dev)} pairs, {dev.author_group.nunique()} author groups, "
          f"{dev.cell.nunique()} cells; written to {DEV_SLICE.name}")
    for s in SET_COLUMNS:
        print(s, [len(select(df, s, q)) for q in CURVE_POINTS])


if __name__ == "__main__":
    main()
