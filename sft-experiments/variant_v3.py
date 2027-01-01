"""Variant v3 (2027-01-01): every printed field taken from the metadata ledger.

Plan: structured-sft/v3-plan.md, steps 4–5. v3 imports the CPT metadata audit (auditor answers on
every SFT volume, wave 4 included) and the user's review of every eval change
(structured-sft/v3/review/eval_verdicts.csv, recorded as gold rows in metadata/decisions.csv).
The v1 and v2 columns are left as they were.

Source: one named ledger snapshot (LEDGER below). Printable = tier gold or trusted; anything
else prints no line.

Columns added:
  genre_display_v3   the ledger genre label ("fiction (novel)"), or None if not printable
  genre_top_v3, genre_sub_v3   that label split at the parenthesis
  genre_preface_v3   the string the Genre line prints ("novel"), from genre_strings.csv via the ledger
  genre_assertable_v3  a Genre line can be printed
  grid_genre_v3      the ledger's genre group when the genre is printable, else None (unassigned)
  date_v3            the printable ledger date (the voice year where it departs from the catalog
                     date; the user's hand dates; earliest publication otherwise), else None
  period_v3          20-year bin of date_v3; where the date is withheld, of voice_year. Differs
                     from `period` only on 4 eval volumes whose date the user corrected by hand.
  audience_v3        juvenile / adult, or None (withheld: no Audience line)
  gender_v3          male / female, or None
  cell_v3, holdout_class_v3, in_sft_restricted_v3, in_sft_matched_v3
                     holdout_cells_v2.yaml (frozen) applied to the v3 cells; same rules as v2.

split, in_sft_full and curve_u stay frozen. Hold volumes follow the train rules.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEDGER = ROOT / "metadata/snapshots/ledger-2027-01-01-eaa6153fe2.parquet"
CELLS = HERE / "holdout_cells_v2.yaml"
UNASSIGNED = "unassigned"
PRINTABLE = {"gold", "trusted"}
PERIOD_BINS = [1830, 1850, 1870, 1890, 1910, 1930]
PERIOD_LABELS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]


def _printable(L: pd.DataFrame, field: str) -> pd.Series:
    return L[f"{field}_value"].where(L[f"{field}_tier"].isin(PRINTABLE))


def add_v3(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    L = pd.read_parquet(LEDGER).set_index("barcode")
    assert df.barcode.isin(L.index).all(), "SFT volumes missing from the ledger"
    L = L.loc[df.barcode.unique()]

    # ---- genre
    genre = _printable(L, "genre")
    df["genre_display_v3"] = df.barcode.map(genre)
    parts = df.genre_display_v3.str.extract(r"^([^(]+?)(?: \((.+)\))?$")
    df["genre_top_v3"], df["genre_sub_v3"] = parts[0], parts[1]
    df["genre_preface_v3"] = df.barcode.map(L.genre_preface.where(genre.notna()))
    df["genre_assertable_v3"] = df.genre_display_v3.notna()
    assert df.loc[df.genre_assertable_v3, "genre_preface_v3"].notna().all(), "genre without a preface"
    df["grid_genre_v3"] = df.barcode.map(L.genre_group.where(genre.notna()))

    # ---- date and period
    df["date_v3"] = df.barcode.map(_printable(L, "date")).astype("Int64")
    basis = df.date_v3.astype(float).fillna(df.voice_year)
    df["period_v3"] = pd.cut(basis, PERIOD_BINS, labels=PERIOD_LABELS).astype(str)
    assert (df.period_v3 != "nan").all()

    # ---- audience and gender
    df["audience_v3"] = df.barcode.map(_printable(L, "audience"))
    df["gender_v3"] = df.barcode.map(_printable(L, "gender"))
    assert df.audience_v3.dropna().isin(["juvenile", "adult"]).all()
    assert df.gender_v3.dropna().isin(["male", "female"]).all()

    # ---- cells and training sets (only once splits_1b is merged)
    if "curve_u" not in df:
        return df
    hc = yaml.safe_load(CELLS.read_text())["classes"]
    cls_of = {c: k for k, cells in hc.items() for c in cells}
    df["cell_v3"] = df.grid_genre_v3.fillna(UNASSIGNED) + " | " + df.period_v3
    df["holdout_class_v3"] = df.cell_v3.map(cls_of).fillna("none")
    df["in_sft_restricted_v3"] = df.in_sft_full & ~df.holdout_class_v3.isin(["joint", "sft_only"])

    # Matched set: same total as restricted, spread over grid cells in proportion to size,
    # lowest curve_u first (the rule of holdouts.py and variant_v2.py).
    grid_train = df.in_sft_full & df.grid_genre_v3.notna()
    keep_total = grid_train.sum() - (grid_train & ~df.in_sft_restricted_v3).sum()
    sizes = df[grid_train].groupby("cell_v3").size()
    quota = sizes * keep_total / sizes.sum()
    base = np.floor(quota).astype(int)
    extra = (quota - base).sort_values(ascending=False).index[: keep_total - base.sum()]
    base[extra] += 1
    df["in_sft_matched_v3"] = df.in_sft_full & df.grid_genre_v3.isna()
    for cell, k in base.items():
        idx = df[grid_train & (df.cell_v3 == cell)].sort_values("curve_u").index[:k]
        df.loc[idx, "in_sft_matched_v3"] = True
    assert df.in_sft_matched_v3.sum() == df.in_sft_restricted_v3.sum()
    return df
