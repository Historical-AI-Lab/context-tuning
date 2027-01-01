"""Step 5e: label ledger v1, the v0 rule labels with every audit verdict applied (plan §4).

Genre (per volume, in order):
  - hand-audited SFT labels (fallback decisions, STM split) stay gold;
  - audited label: `confirm` prints the label; `reject` with an alternative in the same
    broad genre prints the broad genre; `reject` with any other alternative ADOPTS the
    alternative's broad genre (treatise (STM) as is). User decision 2026-12-30, after
    calibration put other-group suggestions at ~92% right. `unsure`, or reject with no
    alternative, withholds;
  - unaudited strong-tier label: printable only if its label passed the spot-check outright
    (stopping.TRUSTED); otherwise withheld (the stopping rule found its cell full);
  - v0 none / withheld labels stay so.
  Probable groups for model G add the group of any audited alternative and of the final label.
Audience: an audited juvenile candidate prints juvenile (y), adult (n) or nothing (unsure).
Date: withheld for translations (Stage 0 or the auditor's `translated` role) and for volumes
  whose title page states a later edition (the volume year is then not first publication).
Author fields: blanked for corporate authors, periodicals (final group), translations, and
  edited / compiled / anthology volumes. Title-page credentials fill an empty occupation with
  physician or clergyman; a credential that contradicts the Wikidata occupation class
  withholds occupation (possible wrong-person match).

Replies from the second-opinion and calibration sets are ignored: their proposed label was the
alternative, so their verdicts answer a different question. Pilot replies count only where
the pilot's proposed label equals the label being judged.

    $PY cpt/labels_v1.py      # writes work/labels_v1.parquet, work/labels_v1_report.md, audit/sft_relabel.csv
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "audit"))
from common import GENRE_STRINGS, GRID_GROUP, INSTANCES, ROOT, STM, WORK, cpt_held_cells  # noqa: E402
from auditor import REPLIES, read_jsonl, system_prompt  # noqa: E402
from stopping import TRUSTED, group_of  # noqa: E402

PRINTABLE = {"gold", "trusted"}
IGNORE_SETS = {"second", "second_calib"}
# Waves audited only for the non-genre answers (juvenile, roles, edition, credentials): their genre
# verdict is ignored because the label was hand-audited (request from structured-SFT, 2026-12-31).
NON_GENRE_SETS = {"wave4_sft"}
NO_GENRE_PROPOSAL = "(genre not audited)"
LATER_EDITION = re.compile(r"\b(second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|improved|\w+teenth|\w+tieth|"
                           r"\d+(st|nd|rd|th)|new|stereotype(d)?)\b.{0,25}\bed(ition|\.)|\bed(ition)?\.?\s*\d|"
                           r"^\s*rev(\.|ised)|\brevised\b|\benlarged\b|\bcorrected\b", re.I)
FIRST_EDITION = re.compile(r"\bfirst\s+ed", re.I)
PHYSICIAN = re.compile(r"\bM\.\s?D\b|\bphysician to\b", re.I)
CLERGY = re.compile(r"\bRev(\.|erend)\b|\b(rector|vicar|pastor|curate) of\b|"
                    r"\bminister of\b.{0,40}\b(church|chapel|congregation|parish|gospel)", re.I)
COMPATIBLE = {"physician": {"PHYSICIAN", "SCIENCE", "ACADEMIC", "LITERARY", "REFORM", "TEACHER", "JOURNALISM",
                            "POLITICS", "CLERGY", ""},
              "clergyman": {"CLERGY", "ACADEMIC", "LITERARY", "REFORM", "TEACHER", "JOURNALISM", "POLITICS",
                            "SCIENCE", "PHYSICIAN", ""}}


def broad(label):
    return label.split(" (")[0] if isinstance(label, str) else None


def printed_alternative(alt: str) -> str:
    return alt if alt == "treatise (STM)" else broad(alt)


def audit_replies() -> dict:
    """barcode -> (proposed label the verdict judged, reply), latest per barcode."""
    _, h = system_prompt()
    pilot = pd.read_parquet(HERE / "audit/pilot/sample.parquet").set_index("barcode").proposed_genre
    sets = {"scoped": pd.read_parquet(HERE / "audit/scoped/sample.parquet").set_index("barcode").proposed_genre}
    for f in sorted((HERE / "audit/waves").glob("*.parquet")):
        if f.stem not in IGNORE_SETS:
            sets[f.stem] = pd.read_parquet(f, columns=["barcode", "proposed_genre"]).set_index("barcode").proposed_genre
    sets["pilot"] = pilot
    out = {}
    for r in read_jsonl(REPLIES):
        s = r.get("set", "pilot")
        if s in IGNORE_SETS or r["prompt_hash"] != h or not r["reply"] or "sonnet" not in r["model"]:
            continue
        label = NO_GENRE_PROPOSAL if s in NON_GENRE_SETS else sets[s].get(r["barcode"])
        out[r["barcode"]] = (label, r["reply"], s)
    return out


def genre_v1(r, rep: dict, hand: set) -> dict:
    base = dict(genre_display_v1=None, genre_tier_v1="none", genre_reason_v1=r.genre_reason, alt_group=None)
    label = r.genre_display
    if r.is_sft_train and r.genre_tier == "gold" and (r.barcode in hand or label == "treatise (STM)"):
        return {**base, "genre_display_v1": label, "genre_tier_v1": "gold", "genre_reason_v1": "SFT hand-audited"}
    a = rep.get(r.barcode)
    if label and a is not None and a[0] == label:
        v = a[1]
        alt = v["genre_alternative"]
        ag = group_of(alt)
        if v["genre_verdict"] == "confirm":
            return {**base, "genre_display_v1": label, "genre_tier_v1": "trusted", "genre_reason_v1": "audit: confirm"}
        if v["genre_verdict"] == "reject" and alt and broad(alt) == broad(label):
            return {**base, "genre_display_v1": broad(label), "genre_tier_v1": "trusted",
                    "genre_reason_v1": "audit: broad label kept"}
        if v["genre_verdict"] == "reject" and alt:
            return {**base, "genre_display_v1": printed_alternative(alt), "genre_tier_v1": "trusted",
                    "genre_reason_v1": "audit: alternative adopted", "alt_group": ag}
        return {**base, "genre_tier_v1": "withheld",
                "genre_reason_v1": f"audit: {v['genre_verdict']}" + ("" if alt else ", no alternative")}
    if r.genre_tier == "candidate" and label in TRUSTED:
        return {**base, "genre_display_v1": label, "genre_tier_v1": "trusted", "genre_reason_v1": "label passed spot-check"}
    if r.genre_tier in ("candidate", "audit", "gold"):
        return {**base, "genre_tier_v1": "withheld", "genre_reason_v1": "not audited (cell full)"}
    return {**base, "genre_tier_v1": r.genre_tier}


def credential_class(creds: list) -> str | None:
    text = " ; ".join(creds or [])
    if PHYSICIAN.search(text):
        return "physician"
    if CLERGY.search(text):
        return "clergyman"
    return None


def build() -> pd.DataFrame:
    L = pd.read_parquet(WORK / "labels.parquet")
    P = pd.read_parquet(WORK / "pool.parquet", columns=["barcode", "occupation_class", "is_translation"])
    L = L.merge(P, on="barcode", how="left")
    hand = set(pd.read_csv(ROOT / "structured-sft/genre_audit/decisions.csv", dtype=str).barcode)
    rep = audit_replies()
    g = pd.DataFrame([genre_v1(r, rep, hand) for r in L.itertuples()], index=L.index)
    L = pd.concat([L, g], axis=1)
    pref = pd.read_csv(GENRE_STRINGS).set_index("genre_display_v2").preface
    L["genre_preface_v1"] = L.genre_display_v1.map(pref).where(L.genre_tier_v1.isin(PRINTABLE))
    L["audited"] = L.barcode.map(lambda b: b in rep)
    reply = L.barcode.map(lambda b: rep[b][1] if b in rep else None)
    roles = reply.map(lambda v: set(v["roles"]) if v else set())
    creds = reply.map(lambda v: v["title_page_credentials"] if v else [])
    edition = reply.map(lambda v: v["edition_statement"] if v else None)

    # Group and probable groups.
    L["best_group_v1"] = L.genre_display_v1.map(group_of)
    held = cpt_held_cells()

    def probable(r):
        s = set(r.probable_groups)
        for x in (r.best_group_v1, r.alt_group):
            if x:
                s.add(x)
        return sorted(s)
    L["probable_groups_v1"] = [probable(r) for r in L.itertuples()]
    L["g_withhold_v1"] = [any((g, r.period) in held for g in r.probable_groups_v1) for r in L.itertuples()]

    # Audience.
    juv = reply.map(lambda v: v["juvenile"] if v else None)
    aud = L.audience_tier.eq("audit") & L.audited
    L["audience_value_v1"], L["audience_tier_v1"] = L.audience_value, L.audience_tier
    L.loc[aud & juv.eq("y"), ["audience_value_v1", "audience_tier_v1"]] = ["juvenile", "trusted"]
    L.loc[aud & juv.eq("n"), ["audience_value_v1", "audience_tier_v1"]] = ["adult", "trusted"]
    L.loc[aud & juv.eq("unsure"), ["audience_value_v1", "audience_tier_v1"]] = [None, "withheld"]
    L.loc[L.audience_tier.eq("audit") & ~L.audited, "audience_tier_v1"] = "withheld"

    # Date.
    translated = L.is_translation.fillna(False).astype(bool) | roles.map(lambda s: "translated" in s)
    later = edition.map(lambda e: bool(e) and bool(LATER_EDITION.search(e)) and not FIRST_EDITION.search(e))
    L["date_tier_v1"] = L.date_tier.where(L.date_tier != "candidate", "trusted")
    L.loc[translated, "date_tier_v1"] = "withheld"
    L.loc[later & ~translated, "date_tier_v1"] = "withheld"
    L["date_reason_v1"] = L.date_reason
    L.loc[later & ~translated, "date_reason_v1"] = "later edition on title page"
    L.loc[translated, "date_reason_v1"] = "translation"
    L["edition_statement"] = edition

    # Author fields.
    blank = L.author_blank_reason.copy()
    blank[blank.eq("periodical")] = None
    blank[L.best_group_v1.eq("periodical") & blank.isna()] = "periodical"
    blank[translated & blank.isna()] = "translation"
    blank[roles.map(lambda s: bool(s & {"edited", "compiled", "anthology"})) & blank.isna()] = "edited / compiled / anthology"
    L["author_blank_reason_v1"] = blank
    cc = creds.map(credential_class)
    L["credential_class"] = cc
    occ = L.occupation_value.copy()
    occ_src = pd.Series(["wikidata" if isinstance(x, str) else None for x in occ], index=L.index)
    fill = occ.isna() & cc.notna()
    occ[fill] = cc[fill]
    occ_src[fill] = "title page"
    contra = occ_src.eq("wikidata") & cc.notna() & ~pd.Series(
        [c is None or (oc or "") in COMPATIBLE[c] for c, oc in zip(cc, L.occupation_class)], index=L.index)
    L["credential_contradiction"] = contra
    for f, vals in (("gender", L.gender_value), ("nationality", L.nationality_value), ("occupation", occ)):
        L[f"{f}_value_v1"] = vals
        t = pd.Series("none", index=L.index)
        t[vals.notna()] = "trusted"
        t[vals.notna() & blank.notna()] = "withheld"
        L[f"{f}_tier_v1"] = t
    L.loc[contra & blank.isna(), "occupation_tier_v1"] = "withheld"
    L["occupation_source_v1"] = occ_src.where(L.occupation_tier_v1.eq("trusted"))
    return L


def sft_relabel(L: pd.DataFrame) -> pd.DataFrame:
    """Every SFT volume's v2 genre and what the audit says (for the sft-experiments session), plus
    the audit's non-genre findings (added 2026-12-31): juvenile answers, translator and editor
    roles, edition statements. The non-genre answers hold whatever label the request proposed."""
    i = pd.read_parquet(INSTANCES).drop_duplicates("barcode")
    hand = set(pd.read_csv(ROOT / "structured-sft/genre_audit/decisions.csv", dtype=str).barcode)
    aud = pd.read_csv(ROOT / "structured-sft/audience_audit/decisions.csv", dtype=str).set_index("barcode").juvenile
    rep = audit_replies()
    rows = []
    for r in i.itertuples():
        v2 = r.genre_display_v2 if r.genre_assertable_v2 and isinstance(r.genre_display_v2, str) else None
        fake = pd.Series({"barcode": r.barcode, "genre_display": v2, "is_sft_train": True,
                          "genre_tier": "gold" if v2 else "none", "genre_reason": "SFT v2"})
        g = genre_v1(fake.to_frame().T.itertuples().__next__(), rep, hand) if v2 else \
            dict(genre_display_v1=None, genre_tier_v1="none", genre_reason_v1="no genre in v2")
        if v2 and g["genre_reason_v1"] == "not audited (cell full)":
            g = dict(genre_display_v1=v2, genre_tier_v1="gold", genre_reason_v1="not audited (outside CPT pool)")
        a = rep.get(r.barcode)
        rows.append({"barcode": r.barcode, "split": r.split, "cell_v2": r.cell_v2, "title": r.title,
                     "genre_display_v2": v2, "grid_genre_v2": r.grid_genre_v2,
                     "genre_display_v3": g["genre_display_v1"], "grid_genre_v3": group_of(g["genre_display_v1"]),
                     "outcome": g["genre_reason_v1"],
                     "auditor_reason": a[1]["reason"] if a and a[0] == v2 else None,
                     "audience_v2": r.audience_v2 or "adult", "audience_hand_audited": r.barcode in aud.index,
                     "gender_v2": r.gender if r.gender in ("male", "female") else None,
                     "is_translation_v2": bool(r.is_translation) if pd.notna(r.is_translation) else False,
                     "auditor_juvenile": a[1]["juvenile"] if a else None,
                     "auditor_roles": "|".join(sorted(a[1]["roles"])) if a else None,
                     "edition_statement": a[1]["edition_statement"] if a else None})
    d = pd.DataFrame(rows)
    d["group_changed"] = d.grid_genre_v3.notna() & d.grid_genre_v2.notna() & (d.grid_genre_v3 != d.grid_genre_v2)
    roles = d.auditor_roles.fillna("").str.split("|").map(set)
    not_juv = d.audience_v2.ne("juvenile") & ~d.audience_hand_audited
    d["juvenile_addition"] = not_juv & d.auditor_juvenile.eq("y")          # needs the user's decision
    d["juvenile_unsure"] = not_juv & d.auditor_juvenile.eq("unsure")        # CPT rule: no audience line
    d["translation_new"] = roles.map(lambda r: "translated" in r) & ~d.is_translation_v2   # Q7: blank date + author
    d["editor_gender_blank"] = roles.map(lambda r: bool(r & {"edited", "compiled", "anthology"})) \
        & d.gender_v2.notna()                                                # Q8: blank author fields
    d["later_edition"] = d.edition_statement.map(
        lambda e: isinstance(e, str) and bool(LATER_EDITION.search(e)) and not FIRST_EDITION.search(e))
    return d


def share(d, mask, w="est_tokens"):
    return d.loc[mask, w].sum() / d[w].sum()


def report(L: pd.DataFrame, S: pd.DataFrame) -> str:
    c = L[L.within_author_cap]
    out = ["# Label ledger v1", "",
           f"Within-cap pool volumes: {len(c):,}. Token shares use Stage 0 `est_tokens` (uncapped).", "",
           "## Genre", "", "| tier | reason | volumes | token share |", "|---|---|---:|---:|"]
    for (t, why), g in c.groupby(["genre_tier_v1", "genre_reason_v1"]):
        out.append(f"| {t} | {why} | {len(g):,} | {g.est_tokens.sum() / c.est_tokens.sum():.1%} |")
    pr = c.genre_tier_v1.isin(PRINTABLE)
    out += ["", f"**Genre printable: {pr.mean():.1%} of volumes, {share(c, pr):.1%} of tokens** "
            "(before selection, which fills cells from printable volumes first).", ""]
    out += ["## Other fields (printable share of volumes)", ""]
    for f in ["date", "audience", "gender", "nationality", "occupation"]:
        out.append(f"- {f}: {c[f + '_tier_v1'].isin(PRINTABLE).mean():.1%}")
    out += ["", f"- audience juvenile printable: {(c.audience_value_v1.eq('juvenile') & c.audience_tier_v1.isin(PRINTABLE)).sum():,}",
            f"- author fields blanked: {c.author_blank_reason_v1.value_counts().to_dict()}",
            f"- occupation from title-page credentials: {(c.occupation_source_v1 == 'title page').sum():,}; "
            f"credential contradicts Wikidata occupation (withheld): {c.credential_contradiction.sum():,} "
            f"of {(c.credential_class.notna() & c.occupation_value.notna()).sum():,} with both",
            f"- date withheld for a later edition: {(c.date_reason_v1 == 'later edition on title page').sum():,}; "
            f"for translation: {(c.date_reason_v1 == 'translation').sum():,}",
            f"- model G withholds (probable groups): {c.g_withhold_v1.mean():.1%} of volumes (v0 {c.g_withhold.mean():.1%})",
            "", "## SFT (audit/sft_relabel.csv)", ""]
    has2 = S.genre_display_v2.notna()
    out += [f"- SFT volumes {len(S):,}; with a v2 genre {has2.sum():,} ({has2.mean():.1%}); "
            f"with a v3 genre {S.genre_display_v3.notna().sum():,} ({S.genre_display_v3.notna().mean():.1%})",
            f"- group changed: {S.group_changed.sum():,}", "", "| outcome | volumes |", "|---|---:|"]
    for k, v in S.outcome.value_counts().items():
        out.append(f"| {k} | {v:,} |")
    return "\n".join(out) + "\n"


def main():
    L = build()
    S = sft_relabel(L)
    L.to_parquet(WORK / "labels_v1.parquet", index=False)
    S.to_csv(HERE / "audit/sft_relabel.csv", index=False)
    rep = report(L, S)
    (WORK / "labels_v1_report.md").write_text(rep)
    print(rep)


if __name__ == "__main__":
    main()
