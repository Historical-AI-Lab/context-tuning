"""Checks on structured-sft v3 (v3-plan.md step 10).

    uv run --with pandas --with pyarrow --with pytest python -m pytest structured-sft/tests/test_v3.py
"""
import json
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
SS = ROOT / "structured-sft"
V2 = SS / "data"
V3 = SS / "data/v3"
HELD = {"joint", "sft_only"}
FIELDS = ["date", "genre", "audience", "gender"]

if not (V3 / "structured_instances.parquet").exists():
    pytest.skip("v3 not assembled", allow_module_level=True)


@pytest.fixture(scope="module")
def s3():
    return pd.read_parquet(V3 / "structured_instances.parquet")


@pytest.fixture(scope="module")
def s2():
    return pd.read_parquet(V2 / "structured_instances.parquet").set_index("spec_id")


@pytest.fixture(scope="module")
def ordinary(s3):
    return s3[~s3.is_abstention].set_index("spec_id")


@pytest.fixture(scope="module")
def ab(s3):
    return s3[s3.is_abstention]


def geno(x):
    return json.loads(x)


def test_questions_and_answers_unchanged(ordinary, s2):
    assert list(ordinary.index) == list(s2.index)
    assert (ordinary.question_core == s2.question_core).all()
    assert (ordinary.answer == s2.answer).all()


def test_prefix_unchanged_where_metadata_unchanged(ordinary, s2):
    same = ordinary.context_genotype.map(geno) == s2.context_genotype.map(geno)
    assert same.sum() > 6000
    assert (ordinary[same].question_structured == s2[same].question_structured).all()
    assert (ordinary[same].question_full == s2[same].question_full).all()


def test_genotype_is_the_ledger_printable_value(ordinary):
    for r in ordinary.itertuples():
        g = geno(r.context_genotype)
        assert g.get("date") == (str(int(r.date_v3)) if pd.notna(r.date_v3) else None), r.Index
        assert g.get("genre") == (r.genre_preface_v3 if r.genre_assertable_v3 else None), r.Index
        assert g.get("gender") == (r.gender_v3 if isinstance(r.gender_v3, str) else None), r.Index
        # audience may also be withheld by a disagreeing audience hardcode
        assert g.get("audience") in ({r.audience_v3, None} if isinstance(r.audience_v3, str) else {None})


def test_every_eval_change_traces_to_a_decision(ordinary, s2):
    decided = pd.read_csv(SS / "v3/work/decisions_from_review.csv", dtype=str)
    ok = set(zip(decided.barcode, decided.field))
    for sid in ordinary.index[ordinary.split == "eval"]:
        a, b = geno(s2.at[sid, "context_genotype"]), geno(ordinary.at[sid, "context_genotype"])
        r = ordinary.loc[sid]
        for f in FIELDS:
            if a.get(f) == b.get(f) or (r.barcode, f) in ok:
                continue
            d2, d3 = r.genre_display_v2, r.genre_display_v3
            subgenre_only = (f == "genre" and isinstance(d2, str) and isinstance(d3, str)
                             and d2.split(" (")[0] == d3.split(" (")[0])      # v3-plan Q3
            assert subgenre_only, (sid, f, a.get(f), b.get(f))


def test_abstention_dates(ab):
    src = ab[ab.origin != "user"]
    t = src.terminus_post_quem.astype(int)
    assert (src.date_synthetic <= t - 5).all()
    assert (src.date_synthetic >= (t - 30).clip(lower=1831)).all()
    user = ab[ab.origin == "user"]
    assert len(user) == 10 and user.date_synthetic.between(1920, 1929).all() and (user.split == "train").all()


def test_abstention_context(ab):
    for r in ab.itertuples():
        for q in (r.question_structured, r.question_full):
            assert re.findall(r"^Date: (\d{4})$", q, re.M) == [str(r.date_synthetic)], r.spec_id
        if r.origin == "user":
            assert r.expressed_fields == ["date"] or list(r.expressed_fields) == ["date"]


def test_abstention_present_year_is_the_date(ab):
    for r in ab.itertuples():
        for m in re.finditer(r"(?:year|date is|currently|still|presently|now|year is) (1[89]\d\d)\b", r.answer):
            assert int(m.group(1)) == r.date_synthetic, (r.spec_id, r.answer)


def test_abstention_inherits_split_and_sets(ab, ordinary):
    src = ab[ab.origin != "user"]
    o = ordinary.loc[src.source_spec_id]
    assert (src.split.values == o.split.values).all()
    assert src.curve_u.reset_index(drop=True).equals(o.curve_u.reset_index(drop=True))
    assert (src.in_sft_full.values == o.in_sft_full.values).all()
    held = src.holdout_class_v3.isin(HELD)
    assert not src[held].in_sft_restricted_v3.any()
    assert (src[~held].in_sft_restricted_v3 == src[~held].in_sft_full).all()


def test_authors_do_not_cross_splits(s3):
    nh = s3[s3.split != "hold"]
    ev = set(nh.loc[nh.split == "eval", "author_group"])
    tr = set(nh.loc[nh.split == "train", "author_group"])
    assert not ev & tr


def test_metadataless(s3):
    m = pd.read_parquet(V3 / "metadataless_instances.parquet")
    assert list(m.spec_id) == list(s3.spec_id) and m.is_abstention.sum() == 260
    assert (m.context == "Context:").all()
    assert m.question_structured.str.startswith("Context:\n\nQuestion:\n").all()


def test_model_g_shows_no_held_date_or_genre(s3):
    g = pd.read_parquet(V3 / "model_g_instances.parquet")
    held = g[g.holdout_class_v3.isin(HELD)]
    assert not held.question_structured.str.contains(r"^(?:Date|Genre): ", regex=True).any()
    assert not (held.is_abstention).any()
    kept = set(g.spec_id)
    ab = s3[s3.is_abstention]
    assert kept >= set(ab[~ab.holdout_class_v3.isin(HELD)].spec_id)
