import sys
from pathlib import Path

import pandas as pd
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))


@pytest.fixture(scope="module")
def D():
    return pd.read_parquet(HERE / "ledger.parquet")


def ruled(D, f):
    """Rows whose field f comes from the rules, not a user decision (decisions.csv outranks every rule)."""
    return D[~D[f + "_reason"].fillna("").str.startswith("user decision")]


def test_one_row_per_volume(D):
    assert D.barcode.is_unique
    assert len(D) > 98_000


def test_tiers_valid_and_printable_has_value(D):
    for f in ["genre", "audience", "date", "gender", "nationality", "occupation"]:
        assert set(D[f + "_tier"].unique()) <= {"gold", "trusted", "withheld", "none"}
        p = D[D[f + "_tier"].isin(["gold", "trusted"])]
        assert p[f + "_value"].notna().all(), f


def test_printable_genres_have_preface(D):
    p = D[D.genre_tier.isin(["gold", "trusted"])]
    assert p.genre_preface.notna().all()


def test_blanked_authors_not_printable(D):
    for f in ["gender", "nationality", "occupation"]:
        b = ruled(D, f)
        b = b[b.author_blank_reason.notna()]
        assert not b[f + "_tier"].isin(["gold", "trusted"]).any()


def test_translations_have_no_printable_date(D):
    # except the voice-year dates (user decision 2026-12-31: they date the text, not the printing)
    D = ruled(D, "date")
    assert not D[D.translated & D.date_tier.isin(["gold", "trusted"]) & D.date_reason.ne("SFT voice year")].shape[0]


def test_audience_gold_only_for_hand_audit(D):
    hand = set(pd.read_csv(HERE.parent / "structured-sft/audience_audit/decisions.csv", dtype=str).barcode)
    D = ruled(D, "audience")
    assert D[D.audience_tier.eq("gold")].barcode.isin(hand).all()


def test_juvenile_conflicts(D):
    D = ruled(D, "audience")
    up = D[D.juvenile_conflict.fillna("").str.startswith("auditor juvenile")]
    assert (up.audience_value.eq("juvenile") & up.audience_tier.eq("trusted")).all()
    down = D[D.juvenile_conflict.fillna("").str.startswith("rule juvenile")]
    assert down.audience_tier.eq("withheld").all()
    uns = D[D.auditor_juvenile.eq("unsure")]
    assert not (uns.audience_value.eq("adult") & uns.audience_tier.isin(["trusted"])).any()
    assert uns[uns.juvenile_conflict.fillna("").str.startswith("auditor unsure")].audience_value.isna().all()


def test_sft_genre_matches_proposed_v3(D):
    S = pd.read_csv(HERE.parent / "cpt/audit/sft_relabel.csv").set_index("barcode")
    s = D.set_index("barcode").loc[S.index]
    s = s[~s.genre_reason.fillna("").str.startswith("user decision")]
    S = S.loc[s.index]
    led = s.genre_value.where(s.genre_tier.isin(["gold", "trusted"]))
    assert ((led == S.genre_display_v3) | (led.isna() & S.genre_display_v3.isna())).all()


def test_voice_year_dates(D):
    v = D[D.date_reason.eq("SFT voice year")]
    assert len(v) > 0 and (v.date_value == v.voice_year.astype(float)).all()
    assert v.date_tier.eq("trusted").all()
    assert D.voice_year.notna().sum() <= 4005


def test_date_decision_does_not_crash(tmp_path, monkeypatch):
    import build_ledger as B
    f = tmp_path / "decisions.csv"
    pd.DataFrame([{"barcode": "X1", "field": "date", "value": "1868", "tier": "", "decided_on": "2026-12-31", "by": "t", "note": ""},
                  {"barcode": "X2", "field": "date", "value": "none", "tier": "", "decided_on": "2026-12-31", "by": "t", "note": ""}]
                 ).to_csv(f, index=False)
    monkeypatch.setattr(B, "DECISIONS", f)
    d = pd.DataFrame({"barcode": ["X1", "X2"], "date_value": [1870.0, 1901.0], "date_tier": "trusted", "date_reason": "x"})
    out, n = B.apply_decisions(d)
    assert n == 2 and out.date_value.iloc[0] == 1868.0 and pd.isna(out.date_value.iloc[1])


def test_review_decisions_applied(D):
    dec = pd.read_csv(HERE / "decisions.csv", dtype=str)
    L = D.set_index("barcode")
    for r in dec.itertuples():
        v = L.at[r.barcode, r.field + "_value"]
        if r.value.strip().lower() in ("", "none"):
            assert pd.isna(v), (r.barcode, r.field)
        else:
            assert str(int(v) if r.field == "date" else v) == r.value, (r.barcode, r.field, v)
            assert L.at[r.barcode, r.field + "_tier"] == "gold"
