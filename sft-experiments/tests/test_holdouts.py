"""Checks on the frozen Stage 1b outputs (data/instances.parquet, holdout_cells.yaml)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

INST = HERE / "data/instances.parquet"
DESIGN = HERE / "holdout_cells.yaml"


@pytest.fixture(scope="module")
def df():
    d = pd.read_parquet(INST)
    d["cell"] = d.grid_genre_v1.fillna("(unassigned)") + " | " + d.period
    return d


@pytest.fixture(scope="module")
def design():
    return yaml.safe_load(DESIGN.read_text())


def test_author_and_volume_disjoint(df):
    sides = df[df.split.isin(["train", "eval"])].groupby("author_group").split.nunique()
    assert (sides == 1).all()
    assert (df.groupby("barcode").split.nunique() == 1).all()
    assert (df.groupby("author_group").split.nunique() == 1).all()


def test_chrono_held_in_no_set(df):
    held = df[df.chrono_hold]
    assert len(held) > 0 and (held.split == "hold").all()
    assert not held[["in_sft_full", "in_sft_restricted", "in_sft_matched"]].any().any()


def test_eval_fraction_per_cell(df):
    pool = df[df.split != "hold"]
    target = pool.groupby("cell").size() * 0.15
    got = pool[pool.split == "eval"].groupby("cell").size().reindex(target.index, fill_value=0)
    assert (got - target).abs().max() <= 3


def test_design_shape(design):
    S, C = set(design["S_held_out_of_sft"]), set(design["C_held_out_of_cpt"])
    assert len(S) == len(C) == 12 and len(S & C) == 6
    for cells in (S, C):
        genres = [c.split(" | ")[0] for c in cells]
        assert len(set(genres)) == 12                       # one per genre
        periods = pd.Series([c.split(" | ")[1] for c in cells]).value_counts()
        assert len(periods) == 5 and periods.between(2, 3).all()
    for cl in design["classes"].values():
        assert len({c.split(" | ")[1] for c in cl}) >= 4


def test_restricted_set(df, design):
    S = set(design["S_held_out_of_sft"])
    r = df[df.in_sft_restricted]
    assert not r.cell.isin(S).any()
    expected = df.in_sft_full & ~df.cell.isin(S)
    assert (df.in_sft_restricted == expected).all()
    # Unassigned pairs are in every training set.
    un = df[df.grid_genre_v1.isna() & df.in_sft_full]
    assert un.in_sft_restricted.all() and un.in_sft_matched.all()


def test_matched_set(df):
    assert df.in_sft_matched.sum() == df.in_sft_restricted.sum()
    assert not (df.in_sft_matched & ~df.in_sft_full).any()
    grid_cells = set(df[df.in_sft_full & df.grid_genre_v1.notna()].cell)
    assert set(df[df.in_sft_matched & df.grid_genre_v1.notna()].cell) == grid_cells
    # Within a cell, the matched pairs are the lowest-ranked ones (nested with the curve).
    for _, g in df[df.in_sft_full & df.grid_genre_v1.notna()].groupby("cell"):
        m = g[g.in_sft_matched]
        if len(m) < len(g):
            assert m.curve_u.max() < g[~g.in_sft_matched].curve_u.min()


def test_curve_ranks(df):
    t = df[df.in_sft_full]
    assert t.curve_u.between(0, 1, inclusive="right").all()
    assert df[~df.in_sft_full].curve_u.isna().all()
    for _, g in t.groupby("cell"):
        assert np.isclose(g.curve_u.max(), 1.0) and g.curve_u.is_unique


def test_treatise_v1(df):
    rump = df[(df.genre_top == "treatise") & (df.treatise_stm == False)]  # noqa: E712
    assert not rump.mentioned_v1.apply(lambda m: m.get("genre") == "treatise").any()
    assert rump.grid_genre_v1.isna().all()


def test_reproducible(df, design):
    import build_instances as bi
    import holdouts as h

    base = bi.build()
    base["cell"] = base.grid_genre_v1.fillna("(unassigned)") + " | " + base.period
    base = base.merge(df[["spec_id", "author_group", "chrono_hold"]], on="spec_id")
    chosen, _, _ = h.draw_eval(base[~base.chrono_hold], design["seeds"]["eval"])
    frozen = set(df.author_group[df.split == "eval"])
    assert chosen == frozen


# ---------------------------------------------------------------- v2 cells (holdouts_v2.py)

DESIGN_V2 = HERE / "holdout_cells_v2.yaml"


@pytest.fixture(scope="module")
def design_v2():
    return yaml.safe_load(DESIGN_V2.read_text())


def test_v2_design_shape(design_v2):
    cl = design_v2["classes"]
    assert all(len(v) == 6 for v in cl.values())
    allc = [c for v in cl.values() for c in v]
    assert len(set(allc)) == 18
    genre = lambda c: c.split(" | ")[0]  # noqa: E731
    period = lambda c: c.split(" | ")[1]  # noqa: E731
    assert not {genre(c) for c in allc} & {"poetry & drama", "periodical"}
    assert len({genre(c) for c in allc}) == 10
    # Two held cells in one genre are in different periods.
    for g in {genre(c) for c in allc}:
        ps = [period(c) for c in allc if genre(c) == g]
        assert len(ps) == len(set(ps)) <= 2
    # The classes are mixed within genres: every pair type occurs.
    letter = {"joint": "J", "sft_only": "S", "cpt_only": "C"}
    types = {}
    for k, v in cl.items():
        for c in v:
            types.setdefault(genre(c), []).append(letter[k])
    kinds = {"".join(sorted(t)) for t in types.values()}
    assert {"CJ", "JS", "CS", "J"} <= kinds
    assert {"".join(sorted(t)) for t in design_v2["genre_types"].values()} == kinds
    S, C = set(design_v2["S_held_out_of_sft"]), set(design_v2["C_held_out_of_cpt"])
    assert S == set(cl["joint"]) | set(cl["sft_only"]) and C == set(cl["joint"]) | set(cl["cpt_only"])
    for cells in (S, C):
        counts = pd.Series([period(c) for c in cells]).value_counts()
        assert len(counts) == 5 and counts.between(2, 3).all()
    for v in cl.values():
        assert len({period(c) for c in v}) >= 4


def test_v2_columns_follow_design(df, design_v2):
    cls_of = {c: k for k, v in design_v2["classes"].items() for c in v}
    assert (df.holdout_class_v2 == df.cell_v2.map(cls_of).fillna("none")).all()
    S = set(design_v2["S_held_out_of_sft"])
    assert (df.in_sft_restricted_v2 == (df.in_sft_full & ~df.cell_v2.isin(S))).all()
    assert df.in_sft_matched_v2.sum() == df.in_sft_restricted_v2.sum()
    assert not (df.in_sft_matched_v2 & ~df.in_sft_full).any()


def test_v2_design_reproducible(design_v2):
    import holdouts_v2 as h2

    d = pd.read_parquet(INST, columns=["split", "grid_genre_v2", "period"])
    assert h2.design(d, design_v2["seed"]) == design_v2
