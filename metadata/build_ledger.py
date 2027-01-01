"""The metadata ledger: current best-available metadata for every volume the project has touched.

Supplements, never replaces, the versioned dataset snapshots (SFT `*_v2`/`*_v3` columns, CPT
`labels_v1`). Datasets should build from a dated ledger snapshot and record which one.

Volumes: the CPT pool (cpt/work/labels_v1.parquet, 97,652) ∪ the SFT volumes
(sft-experiments/data/instances.parquet, 4,005; 3,194 SFT train volumes are in both).

Precedence, highest first. A lower source never overrides a higher one:
  1. the user's decisions log (metadata/decisions.csv), applied last
  2. hand audits (structured-sft/genre_audit, structured-sft/audience_audit)
  3. calibrated auditor verdicts (cpt/audit/work/replies.jsonl via cpt/labels_v1.py)
  4. rule labels (Stage 0 / v0 / v2 rules)
  5. Wikidata and catalog metadata

Each field has value, tier and reason. Tiers: gold (hand-audited), trusted (printable under
project rules), withheld (known but too uncertain to print, or evidence conflicts), none.
Project-wide print rules applied here (decided for CPT; Q7, Q8, Q14): translations and later
editions withhold the date; translations, edited/compiled/anthology volumes, corporate
authors and periodicals blank the author fields; an auditor "juvenile" answer outranks a rule
"adult" (user ruling 2026-12-31); a rule "juvenile" contradicted by the auditor is withheld. A dataset may apply its own print policy on top, using the flags.

    $PY metadata/build_ledger.py     # writes metadata/ledger.parquet, ledger.csv, ledger_report.md,
                                     # and snapshots/ledger-<date>-<hash>.parquet
"""
from __future__ import annotations

import datetime as dt
import hashlib
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cpt"))
sys.path.insert(0, str(ROOT / "cpt/audit"))
import labels_v1 as L1  # noqa: E402
from common import GENRE_STRINGS, INSTANCES, WORK  # noqa: E402
from labels import is_corporate  # noqa: E402
from stopping import group_of  # noqa: E402

DECISIONS = HERE / "decisions.csv"
FIELDS = ["genre", "audience", "date", "gender", "nationality", "occupation"]
DECISION_COLS = ["barcode", "field", "value", "tier", "decided_on", "by", "note"]


def _tier_from_outcome(o: str) -> str:
    if o == "SFT hand-audited":
        return "gold"
    if o.startswith("audit: unsure") or o.startswith("audit: reject"):
        return "withheld"
    if o == "no genre in v2":
        return "none"
    return "trusted"


def pool_rows(rep: dict) -> pd.DataFrame:
    L = pd.read_parquet(WORK / "labels_v1.parquet")
    d = pd.DataFrame({
        "barcode": L.barcode, "title": L.title, "author_display": L.author_display, "year": L.year,
        "period": L.period, "lc_class": L.lc_class, "in_cpt_pool": True, "within_author_cap": L.within_author_cap,
        "genre_value": L.genre_display_v1, "genre_tier": L.genre_tier_v1, "genre_reason": L.genre_reason_v1,
        "audience_value": L.audience_value_v1.replace({"juvenile?": None}), "audience_tier": L.audience_tier_v1,
        "audience_reason": L.audience_reason,
        "date_value": L.date_value, "date_tier": L.date_tier_v1, "date_reason": L.date_reason_v1,
        "date_basis": "first publication (fpub_final)",
        "gender_value": L.gender_value_v1, "gender_tier": L.gender_tier_v1,
        "nationality_value": L.nationality_value_v1, "nationality_tier": L.nationality_tier_v1,
        "occupation_value": L.occupation_value_v1, "occupation_tier": L.occupation_tier_v1,
        "occupation_source": L.occupation_source_v1, "author_blank_reason": L.author_blank_reason_v1,
        "probable_groups": L.probable_groups_v1, "edition_statement": L.edition_statement,
        "credential_class": L.credential_class})
    for f in ["gender", "nationality", "occupation"]:
        d[f + "_reason"] = d.author_blank_reason.where(d[f + "_tier"].eq("withheld"))
    contra = L.credential_contradiction.fillna(False).astype(bool) & d.occupation_reason.isna() & d.occupation_tier.eq("withheld")
    d.loc[contra, "occupation_reason"] = "credential contradiction"
    # labels v1 marks every SFT train audience "gold"; only the hand-audited ones are (precedence 2)
    hand = set(pd.read_csv(ROOT / "structured-sft/audience_audit/decisions.csv", dtype=str).barcode)
    g = d.audience_tier.eq("gold") & ~d.barcode.isin(hand)
    d.loc[g, "audience_tier"] = "trusted"
    d.loc[d.audience_tier.eq("gold"), "audience_reason"] = "SFT audience hand audit"
    return d


def sft_only_rows(pool_barcodes: set, rep: dict) -> pd.DataFrame:
    """SFT volumes outside the CPT pool (eval, hold, train beyond the cap): v2 metadata with the
    audit's genre (sft_relabel v3) and the same project rules as labels_v1."""
    S = pd.read_csv(ROOT / "cpt/audit/sft_relabel.csv")
    I = pd.read_parquet(INSTANCES).drop_duplicates("barcode").set_index("barcode")
    S = S[~S.barcode.isin(pool_barcodes)].set_index("barcode")
    I = I.loc[S.index]
    roles = S.auditor_roles.fillna("").str.split("|").map(set)
    translated = I.is_translation.fillna(False).astype(bool) | roles.map(lambda r: "translated" in r)
    edited = roles.map(lambda r: bool(r & {"edited", "compiled", "anthology"}))
    grp = S.genre_display_v3.map(group_of)
    corporate = pd.Series([is_corporate(a if isinstance(a, str) else "", b) for a, b in zip(I.author_display, I.birth_year)],
                          index=I.index)
    blank = pd.Series(None, index=I.index, dtype=object)
    blank[corporate] = "corporate or anonymous"
    blank[blank.isna() & grp.eq("periodical")] = "periodical"
    blank[blank.isna() & translated] = "translation"
    blank[blank.isna() & edited] = "edited / compiled / anthology"
    d = pd.DataFrame({
        "barcode": S.index, "title": I.title, "author_display": I.author_display, "year": I.date,
        "period": I.period, "lc_class": I.lc_class, "in_cpt_pool": False, "within_author_cap": False,
        "genre_value": S.genre_display_v3, "genre_tier": S.outcome.map(_tier_from_outcome), "genre_reason": S.outcome,
        "audience_value": I.audience_v2.replace({"": "adult"}).fillna("adult"),
        "audience_tier": "trusted", "audience_reason": "SFT v2",
        "date_value": I.date, "date_tier": "trusted", "date_reason": I.date_status,
        "date_basis": "catalog date (SFT instances)",
        "author_blank_reason": blank, "probable_groups": grp.map(lambda g: [g] if isinstance(g, str) else []),
        "edition_statement": S.edition_statement})
    d.loc[S.audience_hand_audited, "audience_tier"] = "gold"
    d.loc[S.audience_hand_audited, "audience_reason"] = "SFT audience hand audit"
    d.loc[S.later_edition.astype(bool), ["date_tier", "date_reason"]] = ["withheld", "later edition on title page"]
    d.loc[translated, ["date_tier", "date_reason"]] = ["withheld", "translation"]
    creds = d.barcode.map(lambda b: rep[b][1]["title_page_credentials"] if b in rep else [])
    d["credential_class"] = creds.map(L1.credential_class)
    g = I.gender.where(I.gender.isin(["male", "female"]))
    nat = I.nationality_demonym.where(I.nationality_status.eq("ok") & I.nationality_demonym.fillna("").ne(""))
    occ = I.occupation_display.where(I.author_reliable.fillna(False).astype(bool) & I.occupation_display.fillna("").ne(""))
    src = occ.notna().map({True: "wikidata", False: None})
    fill = occ.isna() & d.credential_class.notna()
    occ = occ.where(~fill, d.credential_class)
    src = src.where(~fill, "title page")
    for f, v in (("gender", g), ("nationality", nat), ("occupation", occ)):
        d[f + "_value"] = v
        t = pd.Series("none", index=d.index)
        t[v.notna()] = "trusted"
        t[v.notna() & blank.notna()] = "withheld"
        d[f + "_tier"] = t
        d[f + "_reason"] = blank.where(t.eq("withheld"))
    d["occupation_source"] = src.where(d.occupation_tier.eq("trusted"))
    return d.reset_index(drop=True)


def audit_overlay(d: pd.DataFrame, rep: dict) -> pd.DataFrame:
    """Auditor evidence that applies to every volume, pool or not (precedence 3 over rules 4)."""
    a = d.barcode.map(lambda b: rep[b][1] if b in rep else None)
    d["auditor_juvenile"] = a.map(lambda v: v["juvenile"] if v else None)
    d["auditor_roles"] = a.map(lambda v: "|".join(sorted(v["roles"])) if v else None)
    d["translated"] = d.date_reason.eq("translation") | d.author_blank_reason.eq("translation")
    d["later_edition"] = d.date_reason.eq("later edition on title page")
    rule_level = d.audience_tier.eq("trusted")            # gold (hand audit) is never overridden
    up = rule_level & d.audience_value.eq("adult") & d.auditor_juvenile.eq("y")
    # User ruling 2026-12-31, after reading review/schoolbook_sample.md: audited books the auditor
    # calls juvenile (mostly schoolbooks, Sunday-school hymnals, advice to the young) are juvenile.
    d.loc[up, ["audience_value", "audience_tier", "audience_reason"]] = \
        ["juvenile", "trusted", "auditor juvenile over rule adult (user ruling 2026-12-31)"]
    down = rule_level & d.audience_value.eq("juvenile") & d.auditor_juvenile.eq("n")
    d.loc[down, ["audience_tier", "audience_reason"]] = ["withheld", "rule juvenile vs auditor adult"]
    # User ruling 2026-12-31: an unsure auditor leaves a rule "adult" unsupported (adult is the
    # default when no juvenile signal exists), so no audience line. A rule "juvenile" rests on
    # positive evidence (LC heading or classifier) and stays; gold stays.
    unsure = rule_level & d.audience_value.eq("adult") & d.auditor_juvenile.eq("unsure")
    d.loc[unsure, ["audience_value", "audience_tier", "audience_reason"]] = \
        [None, "withheld", "auditor unsure over rule adult (user ruling 2026-12-31)"]
    d["juvenile_conflict"] = None
    d.loc[up, "juvenile_conflict"] = "auditor juvenile, rule adult (resolved: juvenile)"
    d.loc[down, "juvenile_conflict"] = "rule juvenile, auditor adult"
    d.loc[unsure, "juvenile_conflict"] = "auditor unsure, rule adult (resolved: withheld)"
    return d


def voice_overlay(d: pd.DataFrame) -> pd.DataFrame:
    """User decision 2026-12-31 (request from structured-SFT v3): a volume's date is its SFT voice
    year where that departs from the catalog date, since only then is it evidence from the text.
    It dates the text, not the printing, so it prints even for later editions and translations.
    Elsewhere the date stays the earliest publication date and the withhold rules stand."""
    i = pd.read_parquet(INSTANCES, columns=["barcode", "voice_year", "voice_date", "date"]).drop_duplicates("barcode")
    i = i.set_index("barcode")
    d["voice_year"] = d.barcode.map(i.voice_year).astype("Float64")
    d["voice_date"] = d.barcode.map(i.voice_date)
    cat = d.barcode.map(i.date)
    dep = (d.voice_year.notna() & cat.notna() & (d.voice_year != cat)).fillna(False).astype(bool)
    d["date_before_voice"] = d.date_value.where(dep)
    d["voice_over_withheld"] = dep & d.date_tier.eq("withheld")
    d.loc[dep, "date_value"] = d.loc[dep, "voice_year"].astype(float)
    d.loc[dep, ["date_tier", "date_reason", "date_basis"]] = ["trusted", "SFT voice year", "SFT voice year"]
    return d


def apply_decisions(d: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    if not DECISIONS.exists():
        pd.DataFrame(columns=DECISION_COLS).to_csv(DECISIONS, index=False)
    dec = pd.read_csv(DECISIONS, dtype=str)
    d = d.set_index("barcode")
    n = 0
    for r in dec.itertuples():
        assert r.field in FIELDS, r.field
        if r.barcode not in d.index:
            continue
        blank = not isinstance(r.value, str) or r.value.strip().lower() in ("", "none")
        if r.field == "date":            # date_value is numeric; a string would crash the assignment
            val = float("nan") if blank else float(r.value)
        else:
            val = None if blank else r.value
        d.loc[r.barcode, f"{r.field}_value"] = val
        d.loc[r.barcode, f"{r.field}_tier"] = r.tier if isinstance(r.tier, str) and r.tier else "gold"
        d.loc[r.barcode, f"{r.field}_reason"] = f"user decision {r.decided_on}" + (f": {r.note}" if isinstance(r.note, str) else "")
        n += 1
    return d.reset_index(), n


def finish(d: pd.DataFrame) -> pd.DataFrame:
    pref = pd.read_csv(GENRE_STRINGS).set_index("genre_display_v2").preface
    d["genre_group"] = d.genre_value.map(group_of)
    d["genre_preface"] = d.genre_value.map(pref)
    I = pd.read_parquet(INSTANCES, columns=["barcode", "split"]).drop_duplicates("barcode").set_index("barcode").split
    d["sft_split"] = d.barcode.map(I)
    for f in FIELDS:
        d.loc[d[f + "_value"].isna() & d[f + "_tier"].isin(["gold", "trusted"]), f + "_tier"] = "none"
    lead = ["barcode", "title", "author_display", "year", "period", "lc_class", "in_cpt_pool", "within_author_cap", "sft_split"]
    cols = lead + [c for f in FIELDS for c in (f + "_value", f + "_tier", f + "_reason")] + \
        ["genre_group", "genre_preface", "date_basis", "voice_year", "voice_date", "date_before_voice", "voice_over_withheld", "occupation_source", "author_blank_reason", "translated",
         "later_edition", "edition_statement", "auditor_juvenile", "juvenile_conflict", "auditor_roles",
         "credential_class", "probable_groups"]
    return d[cols].sort_values("barcode").reset_index(drop=True)


def drift(d: pd.DataFrame) -> list[str]:
    """Where dataset snapshots differ from the ledger (printable value, or printability)."""
    out = ["## Drift: dataset snapshots vs the ledger", ""]
    P = {"gold", "trusted"}
    L = pd.read_parquet(WORK / "labels_v1.parquet").set_index("barcode")
    led = d.set_index("barcode")
    c = led[led.in_cpt_pool]
    out += ["**CPT labels v1** (pool volumes), printable value differs:", ""]
    for f, col in [("genre", "genre_display_v1"), ("audience", "audience_value_v1"), ("date", "date_value"),
                   ("gender", "gender_value_v1"), ("nationality", "nationality_value_v1"), ("occupation", "occupation_value_v1")]:
        a = c[f + "_value"].where(c[f + "_tier"].isin(P))
        b = L.loc[c.index, col].where(L.loc[c.index, f + "_tier_v1" if f != "date" else "date_tier_v1"].isin(P))
        diff = ~((a == b) | (a.isna() & b.isna()))
        out.append(f"- {f}: {int(diff.sum()):,}")
    S = pd.read_csv(ROOT / "cpt/audit/sft_relabel.csv").set_index("barcode")
    I = pd.read_parquet(INSTANCES).drop_duplicates("barcode").set_index("barcode")
    s = led.loc[S.index]
    g_led = s.genre_value.where(s.genre_tier.isin(P))
    out += ["", "**SFT** (4,005 volumes):", "",
            f"- genre, ledger vs the proposed v3 (`sft_relabel.csv`): {int((~((g_led == S.genre_display_v3) | (g_led.isna() & S.genre_display_v3.isna()))).sum()):,}"]
    v2 = I.genre_display_v2.where(I.genre_assertable_v2.astype(bool))
    out.append(f"- genre, ledger vs v2 (what SFT prints now): {int((~((g_led == v2) | (g_led.isna() & v2.isna()))).sum()):,}")
    a2 = I.audience_v2.replace({"": "adult"})
    a_led = s.audience_value.where(s.audience_tier.isin(P))
    out.append(f"- audience, ledger vs v2: {int((a_led != a2).sum()):,} "
               f"(ledger withholds {int((a_led.isna() & a2.notna()).sum()):,}; changes value {int((a_led.notna() & (a_led != a2)).sum()):,})")
    gl = s.gender_value.where(s.gender_tier.isin(P))
    g2 = I.gender.where(I.gender.isin(["male", "female"]))
    out.append(f"- gender, ledger vs v2: {int((~((gl == g2) | (gl.isna() & g2.isna()))).sum()):,}")
    dl = s.date_value.where(s.date_tier.isin(P))
    out.append(f"- date withheld by the ledger, printed by v2: {int((dl.isna() & I.date.notna()).sum()):,} "
               f"(basis: CPT first publication, v2 voice year; values differ on "
               f"{int(((dl.notna()) & (dl != I.date)).sum()):,})")
    return out


def voice_moves(d: pd.DataFrame) -> list[str]:
    """Voice-year dates: how many, which direction, and which CPT-selection volumes change period."""
    from common import cpt_held_cells, period_of
    v = d[d.date_reason.eq("SFT voice year")]
    out = ["## Voice-year dates (user decision 2026-12-31)", "",
           f"- {len(v):,} volumes dated by voice year: earlier than before {int((v.date_value < v.date_before_voice).sum()):,}, "
           f"later {int((v.date_value > v.date_before_voice).sum()):,}, previously withheld "
           f"{int(v.voice_over_withheld.sum()):,}; in the CPT pool {int(v.in_cpt_pool.sum()):,}"]
    S = pd.read_parquet(WORK / "selection.parquet").set_index("barcode")
    held = cpt_held_cells()
    m = v[v.barcode.isin(S.index)].copy()
    m["old"] = m.barcode.map(S.period)
    m["new"] = m.date_value.map(period_of)
    mv = m[m.old != m.new]
    out.append(f"- in the CPT selection {len(m):,}; change period {len(mv):,} "
               f"({int(S.loc[mv.barcode, 'tokens'].sum()) / 1e6:.2f}M tokens)")
    if len(mv):
        out += ["", "| barcode | title | group | old period | new period | C-held old → new |", "|---|---|---|---|---|---|"]
        for r in mv.itertuples():
            g = S.loc[r.barcode, "stratum_group"]
            out.append(f"| {r.barcode} | {str(r.title)[:50]} | {g} | {r.old} | {r.new} or out of range | "
                       f"{(g, r.old) in held} → {(g, r.new) in held} |" if r.new is None else
                       f"| {r.barcode} | {str(r.title)[:50]} | {g} | {r.old} | {r.new} | {(g, r.old) in held} → {(g, r.new) in held} |")
    return out


def conflicts(d: pd.DataFrame) -> list[str]:
    out = ["## Conflicts between sources (resolved by precedence; listed for review)", ""]
    sel = d.barcode.isin(set(pd.read_parquet(WORK / "selection.parquet").barcode))
    for k, g in d[d.juvenile_conflict.notna()].groupby("juvenile_conflict"):
        out.append(f"- Juvenile, {k}: {len(g):,} volumes (CPT selection {int(sel[g.index].sum()):,}; "
                   f"SFT {int(g.sft_split.notna().sum()):,})")
    gen = d[d.genre_reason.eq("audit: alternative adopted")]
    out.append(f"- Genre: auditor alternative adopted over the rule label: {len(gen):,}")
    out.append(f"- Occupation: title-page credential contradicts Wikidata (occupation withheld): "
               f"{int(d.occupation_reason.eq('credential contradiction').sum()):,}")
    return out


def report(d: pd.DataFrame, n_dec: int, snap: Path) -> str:
    out = ["# Metadata ledger", "", f"Built {dt.date.today()}; snapshot `{snap.relative_to(ROOT)}`.", "",
           f"- Volumes: {len(d):,} (CPT pool {int(d.in_cpt_pool.sum()):,}; SFT {int(d.sft_split.notna().sum()):,}; "
           f"both {int((d.in_cpt_pool & d.sft_split.notna()).sum()):,})",
           f"- User decisions applied: {n_dec}", "",
           "## Printable share (gold + trusted)", "", "| field | all | CPT pool | SFT |", "|---|---:|---:|---:|"]
    P = {"gold", "trusted"}
    for f in FIELDS:
        t = d[f + "_tier"].isin(P)
        out.append(f"| {f} | {t.mean():.1%} | {t[d.in_cpt_pool].mean():.1%} | {t[d.sft_split.notna()].mean():.1%} |")
    out += ["", "## Tiers", "", "| field | gold | trusted | withheld | none |", "|---|---:|---:|---:|---:|"]
    for f in FIELDS:
        vc = d[f + "_tier"].value_counts()
        out.append(f"| {f} | " + " | ".join(f"{int(vc.get(k, 0)):,}" for k in ["gold", "trusted", "withheld", "none"]) + " |")
    out += [""] + conflicts(d) + [""] + voice_moves(d) + [""] + drift(d)
    return "\n".join(out) + "\n"


def main():
    rep = L1.audit_replies()
    pool = pool_rows(rep)
    sft = sft_only_rows(set(pool.barcode), rep)
    d = pd.concat([pool, sft], ignore_index=True)
    assert d.barcode.is_unique
    d = audit_overlay(d, rep)
    d = voice_overlay(d)
    d, n_dec = apply_decisions(d)
    d = finish(d)
    d.to_parquet(HERE / "ledger.parquet", index=False)
    d.drop(columns=["probable_groups"]).assign(
        probable_groups=d.probable_groups.map(lambda x: "|".join(x) if x is not None else "")).to_csv(HERE / "ledger.csv", index=False)
    h = hashlib.sha256((HERE / "ledger.csv").read_bytes()).hexdigest()[:10]
    snap = HERE / f"snapshots/ledger-{dt.date.today()}-{h}.parquet"
    snap.parent.mkdir(exist_ok=True)
    d.to_parquet(snap, index=False)
    r = report(d, n_dec, snap)
    (HERE / "ledger_report.md").write_text(r)
    print(r)


if __name__ == "__main__":
    main()
