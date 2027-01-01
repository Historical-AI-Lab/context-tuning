"""Invariants for CPT steps 1–3 (pool, ChronoLogic hold, label ledger v0).

    cd cpt && $PY -m pytest tests -q
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common  # noqa: E402
import labels  # noqa: E402
import pool  # noqa: E402

POOL = common.WORK / "pool.parquet"
LABELS = common.WORK / "labels.parquet"
needs_pool = pytest.mark.skipif(not POOL.exists(), reason="run pool.py first")
needs_labels = pytest.mark.skipif(not LABELS.exists(), reason="run labels.py first")


@pytest.fixture(scope="module")
def P():
    return pd.read_parquet(POOL)


@pytest.fixture(scope="module")
def L():
    return pd.read_parquet(LABELS)


# ---------------------------------------------------------------- common

def test_period_bounds():
    assert common.period_of(1831) == "1831-1850" and common.period_of(1850) == "1831-1850"
    assert common.period_of(1851) == "1851-1870" and common.period_of(1930) == "1911-1930"
    assert common.period_of(1830) is None and common.period_of(1931) is None


def test_held_cells_are_v2_cpt_cells():
    held = common.cpt_held_cells()
    assert len(held) == 12
    assert ("politics", "1831-1850") in held          # C-only in v2
    assert ("instruction", "1831-1850") in held       # J in v2
    assert not any(g in ("periodical", "poetry & drama") for g, _ in held)


@pytest.mark.parametrize("author,corp", [
    ("Hudson, W. H.", False), ("Smith, John.", False), ("Wood, Mrs. Henry", False),
    ("Church, Daniel Webster.", False), ("Churchill, May Thirza", False), ("Charles W. Eliot", False),
    ("United States.", True), ("Ohio.", True), ("Great Britain. Parliament.", True),
    ("Massachusetts. Board of Education.", True), ("Methodist Episcopal Church.", True),
    ("American Bar Association.", True), ("", True),
])
def test_is_corporate(author, corp):
    assert labels.is_corporate(author, None) == corp


def test_birth_year_means_person():
    assert labels.is_corporate("Royal Society of London.", 1820) is False


# ---------------------------------------------------------------- pool

@needs_pool
def test_pool_excludes_sft_eval_hold_dev_and_their_groups(P):
    roles = pool.sft_roles()
    bad = set(roles.index[roles.isin(["eval", "hold", "dev"])])
    assert not set(P.barcode) & bad
    assert not P.sft_role.isin(["eval", "hold", "dev"]).any()


@needs_pool
def test_pool_has_no_stage0_eval_volume(P):
    assert not (P.split == "eval").any()


@needs_pool
def test_author_cap(P):
    c = P[P.within_author_cap]
    early = c[c.year <= pool.EARLY_LAST_YEAR].groupby("author_group").size()
    late = c[c.year > pool.EARLY_LAST_YEAR].groupby("author_group").size()
    assert early.max() <= pool.CAP_EARLY and late.max() <= pool.CAP
    assert P.groupby("author_group").author_rank.apply(lambda s: sorted(s) == list(range(len(s)))).all()


@needs_pool
def test_sft_train_volumes_rank_first(P):
    g = P[P.groupby("author_group").is_sft_train.transform("any")]
    first = g.sort_values("author_rank").groupby("author_group").head(1)
    assert first.is_sft_train.all()


@needs_pool
def test_chrono_holds_applied(P):
    held = pool.chrono_held_groups()
    assert held is not None, "chrono_decisions.csv missing"
    assert not set(P.author_group) & held


# ---------------------------------------------------------------- labels

@needs_labels
def test_one_row_per_pool_volume(P, L):
    assert L.barcode.is_unique and set(L.barcode) == set(P.barcode)


@needs_labels
def test_printable_genres_have_preface_strings(L):
    keys = set(pd.read_csv(common.GENRE_STRINGS).genre_display_v2)
    shown = L[L.genre_tier.isin(["gold", "candidate", "audit"])]
    assert shown.genre_display.isin(keys).all()
    assert shown.genre_preface.notna().all()


@needs_labels
def test_gold_only_for_sft_train(L):
    for f in ["genre", "audience", "date"]:
        assert not (L[f"{f}_tier"].eq("gold") & ~L.is_sft_train).any(), f


@needs_labels
def test_fallback_labels_never_printable(L):
    fb = L[~L.is_sft_train & L.genre_evidence.str.startswith("fallback:") & L.genre_top.ne("treatise")]
    assert not fb.genre_tier.isin(labels.PRINTABLE | {"candidate"}).any()


@needs_labels
def test_probable_groups_cover_best_group_and_g_withhold(L):
    held = common.cpt_held_cells()
    for r in L.itertuples():
        if r.best_group:
            assert r.best_group in r.probable_groups
        assert r.g_withhold == any((g, r.period) in held for g in r.probable_groups)
    assert (L.g_withhold | ~L.g_withhold_best_only).all()


@needs_labels
def test_translation_date_and_author_fields_withheld(L, P):
    tr = set(P.barcode[P.is_translation.astype(bool)])
    t = L[L.barcode.isin(tr)]
    assert t.date_tier.eq("withheld").all()
    for f in ["gender", "nationality", "occupation"]:
        assert not t[f"{f}_tier"].eq("candidate").any()


@needs_labels
def test_juvenile_lc_is_trusted_and_other_signals_audited(L):
    nonsft = L[~L.is_sft_train]
    lc = nonsft.juvenile_signals.str.contains(r"\blc\b")
    assert (nonsft[lc].audience_value == "juvenile").all()
    other = nonsft[~lc & nonsft.juvenile_signals.ne("")]
    assert other.audience_tier.eq("audit").all()
    assert nonsft[nonsft.juvenile_signals.eq("")].audience_value.eq("adult").all()


# ---- labels v1 ----
import labels_v1  # noqa: E402


@pytest.fixture(scope="module")
def V():
    return pd.read_parquet(common.WORK / "labels_v1.parquet")


@pytest.mark.parametrize("stmt,later", [("Second edition", True), ("Fifty-ninth edition", True),
                                        ("Rev. and enlarged", True), ("New edition", True), ("Ed. 3", True),
                                        ("Author's edition", False), ("Copyright edition", False),
                                        ("School edition", False)])
def test_later_edition(stmt, later):
    assert bool(labels_v1.LATER_EDITION.search(stmt)) == later


def test_printed_alternative_is_broad_except_stm():
    assert labels_v1.printed_alternative("fiction (tales)") == "fiction"
    assert labels_v1.printed_alternative("treatise (STM)") == "treatise (STM)"


def test_v1_printable_genres_have_preface_strings(V):
    ok = set(pd.read_csv(common.GENRE_STRINGS).genre_display_v2)
    pr = V[V.genre_tier_v1.isin(labels_v1.PRINTABLE)]
    assert set(pr.genre_display_v1) <= ok
    assert pr.genre_preface_v1.notna().all()


def test_v1_adopted_alternative_in_probable_groups(V):
    a = V[V.genre_reason_v1 == "audit: alternative adopted"]
    assert len(a) > 0
    assert all(g in p for g, p in zip(a.best_group_v1, a.probable_groups_v1))


def test_v1_blanked_author_fields_never_printable(V):
    b = V[V.author_blank_reason_v1.notna()]
    for f in ["gender", "nationality", "occupation"]:
        assert not b[f + "_tier_v1"].isin(labels_v1.PRINTABLE).any()


def test_v1_translations_have_no_date(V):
    assert not V[V.date_reason_v1 == "translation"].date_tier_v1.isin(labels_v1.PRINTABLE).any()


# ---- selection ----
@pytest.fixture(scope="module")
def SEL():
    return pd.read_parquet(common.WORK / "selection.parquet")


def test_selection_meets_period_budgets(SEL):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit"))
    from stopping import BUDGET
    t = SEL.groupby("period").tokens.sum()
    for p, b in BUDGET.items():
        assert abs(t[p] - b) / b < 0.01


def test_selection_unique_and_within_cap(SEL, V):
    assert SEL.barcode.is_unique
    assert SEL.barcode.isin(V.loc[V.within_author_cap, "barcode"]).all()


def test_selection_takes_every_sft_train_volume(SEL, V):
    sft = set(V.loc[V.within_author_cap & V.is_sft_train, "barcode"])
    assert sft <= set(SEL.barcode)


def test_dev_split_author_disjoint_and_no_sft(SEL):
    assert not SEL.loc[SEL.dev, "is_sft_train"].any()
    assert not set(SEL.loc[SEL.dev, "author_group"]) & set(SEL.loc[~SEL.dev, "author_group"])
    assert 0.005 < SEL.dev.mean() < 0.02


def test_juvenile_share_near_target(SEL):
    s = SEL.loc[SEL.juvenile_printable, "tokens"].sum() / SEL.tokens.sum()
    assert 0.035 < s < 0.05


# ---- windows ----
import windows  # noqa: E402


def test_parse_marks_aside_cluster():
    m = ('<section data-bpb="1.2"><p data-bpb="1.1" data-language="eng">a b c</p>'
         '<aside data-cluster="X1:5"><p data-bpb="1.1" data-language="eng">dup</p></aside></section>')
    a = [p[4] for p in windows.parse(m)]
    assert a[0] is False and a[1].split("#")[0] == "X1:5"


def test_drop_reasons():
    assert windows.drop_reason(1.2, "eng", 1.2, "X:1") == "duplicate"
    assert windows.drop_reason(2.6, "eng", 1.2, False) == "bpb high"
    assert windows.drop_reason(1.2, "eng", 3.6, False) == "section bpb"
    assert windows.drop_reason(1.2, "lat", 1.2, False) == "lang lat"
    assert windows.drop_reason(1.2, "eng", 1.2, False, "Dyer, 263. Ebenezer, 22, 36, 159. Edith, 51.") == "digits"
    assert windows.drop_reason(1.2, "eng", 1.2, False, "He came home in 1850 and found the door shut.") is None


def test_cut_respects_budget_and_boundaries():
    enc = common.talkie_tokenizer()
    paras = ["word " * 300] * 20 + ["x " * 5000]
    w = windows.cut([p.strip() for p in paras], enc, budget=1000)
    assert all(n <= 1000 for _, n in w)
    assert w[0][0].startswith("word")


def test_process_volume_keeps_one_selected_copy():
    enc = common.talkie_tokenizer()
    body = "".join(f'<p data-bpb="1.1" data-language="eng">{"sentence words " * 400}</p>' for _ in range(3))
    dup = '<aside data-cluster="ZZ:1"><p data-bpb="1.1" data-language="eng">unique duplicate text</p></aside>'
    row = {"barcode": "B", "year": 1880}
    _, s_drop = windows.process_volume(row, body + dup, enc, None)
    _, s_keep = windows.process_volume(row, body + dup + dup, enc, None, {"ZZ:1"})
    assert s_drop.get("words_dropped_duplicate") == 3
    assert s_keep.get("words_dropped_duplicate") == 3      # second copy still dropped
    two = ('<aside data-cluster="ZZ:1"><p data-bpb="1.1" data-language="eng">first para here</p>'
           '<p data-bpb="1.1" data-language="eng">second para here</p></aside>')
    _, s_two = windows.process_volume(row, body + two, enc, None, {"ZZ:1"})
    assert not s_two.get("words_dropped_duplicate")       # whole <aside> kept, both paragraphs


# --- step 8: prefixes and variants ---
import prefixes  # noqa: E402

DATA_MANIFEST = prefixes.DATA / "manifest.json"
needs_data = pytest.mark.skipif(not DATA_MANIFEST.exists(), reason="run prefixes.py build first")


def test_render_fixed_order_and_sft_compatible():
    full = {"occupation": "physician", "date": "1874", "genre": "history", "audience": "adult",
            "gender": "male", "nationality": "British"}
    p = prefixes.render(full)
    assert p == ("Context:\nDate: 1874\nGenre: history\nAudience: adult\nAuthor gender: male\n"
                 "Author nationality: British\nAuthor occupation: physician\n\n")
    sft = prefixes.render({k: full[k] for k in ("date", "genre", "audience", "gender")})
    assert p.rstrip("\n").split("\n")[:-2] == sft.rstrip("\n").split("\n")
    assert prefixes.render({}) == "Context:\n\n"


def test_draw_deterministic_and_field_independent():
    a = prefixes.draw({"date": "1874", "genre": "history"}, "X#001")
    assert a == prefixes.draw({"date": "1874", "genre": "history"}, "X#001")
    # adding a field never changes whether another field is drawn
    b = prefixes.draw({"date": "1874", "genre": "history", "gender": "male"}, "X#001")
    assert [f for f in b if f != "gender"] == a


@needs_data
def test_variant_shards_aligned_and_fit():
    import json
    m = json.loads(DATA_MANIFEST.read_text())
    assert m["boundary_check"]["mismatched"] == 0
    t = pd.read_parquet(prefixes.DATA / "text/train-00000.parquet")
    for v in prefixes.VARIANTS:
        p = pd.read_parquet(prefixes.DATA / v / "train-00000.parquet")
        assert (p.instance_id.values == t.instance_id.values).all()
        assert (p.n_prefix_tokens + t.n_text_tokens + 1).max() <= prefixes.CONTEXT_LEN
    g = pd.read_parquet(prefixes.DATA / "model_g/train-00000.parquet")
    md = pd.read_parquet(prefixes.DATA / "metadata/train-00000.parquet")
    changed = g.fields != md.fields
    assert not g.prefix[changed].str.contains("Date:|Genre:").any()
    assert (pd.read_parquet(prefixes.DATA / "metadataless/train-00000.parquet").prefix == "Context:\n\n").all()
