"""Variant v2 (2026-12-27): corrected genre and audience from the structured-sft audits.

Unlike v1, v2 relabels volumes. The user decided (structured-sft/plan.md, Q3) that a
miscategorized book should move in the grid, even if the naturalistic questions drift
out of step with it. The v1 columns are left as they were.

Sources:
  structured-sft/genre_audit/decisions.csv     300 volumes whose law/religion/politics/
                                               government/periodical label rested on fallback
                                               evidence only. genre_top "treatise" with sub
                                               "STM" = STM treatise; "rump" or "none" = no genre.
                                               Rows 301+ (conf "user") are later corrections
                                               the user approved from the step-6 review.
  structured-sft/audience_audit/decisions.csv  205 juvenile-flagged volumes; juvenile y/n.

Columns added:
  genre_top_v2, genre_sub_v2, genre_display_v2, genre_assertable_v2, grid_genre_v2,
  cell_v2, holdout_class_v2, in_sft_restricted_v2, in_sft_matched_v2, juvenile_v2, audience_v2

Assertability (plan Q3): every STM treatise and every audited volume with a real genre can
be stated; rump treatise, miscellany and "none" cannot. Holdout cells are those of
holdout_cells_v2.yaml (holdouts_v2.py, 2026-12-30), which mixes classes within genres; the
v1 cells (holdout_cells.yaml) remain only in holdout_class / in_sft_restricted /
in_sft_matched. split, in_sft_full and curve_u stay frozen. A pair that
changes cell keeps its curve_u.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GENRE_AUDIT = ROOT / "structured-sft/genre_audit/decisions.csv"
AUDIENCE_AUDIT = ROOT / "structured-sft/audience_audit/decisions.csv"
CELLS = HERE / "holdout_cells_v2.yaml"
UNASSIGNED = "unassigned"
STM = "scientific & technical treatise"


def _grid(top, sub, grid_v1_map):
    if top == "treatise":
        return STM if sub == "STM" else None
    return grid_v1_map.get(top)


def add_v2(df: pd.DataFrame, grid_v1_map: dict) -> pd.DataFrame:
    df = df.copy()
    g = pd.read_csv(GENRE_AUDIT, dtype=str).fillna("")
    a = pd.read_csv(AUDIENCE_AUDIT, dtype=str).fillna("")
    assert g.barcode.is_unique and a.barcode.is_unique
    assert set(g.barcode) <= set(df.barcode) and set(a.barcode) <= set(df.barcode)

    # ---- genre
    top = df.barcode.map(g.set_index("barcode").genre_top)
    sub = df.barcode.map(g.set_index("barcode").genre_sub)
    audited = top.notna()
    df["genre_top_v2"] = top.where(audited, df.genre_top)
    df["genre_sub_v2"] = sub.where(audited, df.genre_sub).replace("", None)
    df.loc[audited & (df.genre_top_v2 == "treatise") & (df.genre_sub_v2 == "rump"), "genre_sub_v2"] = None
    disp = [f"{t} ({s})" if isinstance(s, str) and s else t
            for t, s in zip(df.genre_top_v2, df.genre_sub_v2)]
    df["genre_display_v2"] = np.where(audited, disp, df.genre_display)

    is_treatise = df.genre_top_v2 == "treatise"
    stm = np.where(audited, sub == "STM", is_treatise & (df.treatise_stm == True))  # noqa: E712
    # One spelling for every STM treatise, audited or not.
    df.loc[stm, "genre_sub_v2"] = "STM"
    df.loc[stm, "genre_display_v2"] = "treatise (STM)"
    df["grid_genre_v2"] = [
        _grid(t, "STM" if s else "", grid_v1_map) for t, s in zip(df.genre_top_v2, stm)
    ]
    no_genre = df.grid_genre_v2.isna() | (df.genre_top_v2 == "miscellany")
    df["genre_assertable_v2"] = (df.genre_assertable.astype(bool) | stm | audited) & ~no_genre
    # Rump treatise and "none" are unassigned; the grid map already gives None for them.

    # ---- audience
    juv = df.barcode.map(a.set_index("barcode").juvenile)
    df["juvenile_v2"] = juv.where(juv.notna(), df.juvenile)
    df["audience_v2"] = np.where(df.juvenile_v2 == "y", "juvenile", "")

    # ---- cells and training sets (only once splits_1b is merged)
    if "curve_u" not in df:
        return df
    hc = yaml.safe_load(CELLS.read_text())["classes"]
    cls_of = {c: k for k, cells in hc.items() for c in cells}
    df["cell_v2"] = df.grid_genre_v2.fillna(UNASSIGNED) + " | " + df.period
    df["holdout_class_v2"] = df.cell_v2.map(cls_of).fillna("none")
    df["in_sft_restricted_v2"] = df.in_sft_full & ~df.holdout_class_v2.isin(["joint", "sft_only"])

    # Matched set: same total as restricted, spread over grid cells in proportion to size,
    # lowest curve_u first (the rule of holdouts.py, applied to the v2 cells).
    grid_train = df.in_sft_full & df.grid_genre_v2.notna()
    keep_total = grid_train.sum() - (grid_train & ~df.in_sft_restricted_v2).sum()
    sizes = df[grid_train].groupby("cell_v2").size()
    quota = sizes * keep_total / sizes.sum()
    base = np.floor(quota).astype(int)
    extra = (quota - base).sort_values(ascending=False).index[: keep_total - base.sum()]
    base[extra] += 1
    df["in_sft_matched_v2"] = df.in_sft_full & df.grid_genre_v2.isna()
    for cell, k in base.items():
        idx = df[grid_train & (df.cell_v2 == cell)].sort_values("curve_u").index[:k]
        df.loc[idx, "in_sft_matched_v2"] = True
    assert df.in_sft_matched_v2.sum() == df.in_sft_restricted_v2.sum()
    return df
