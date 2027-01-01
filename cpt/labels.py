"""Step 3: rule labels v0, the label ledger (cpt/plan.md §4).

One row per pool volume. Each field gets a value, a tier and a reason:

  gold       SFT v2 label (audited genre and audience)
  trusted    printable without audit (LC juvenile heading; adult with no juvenile signal;
             Stage 0 dates)
  candidate  awaiting its spot-check (step 5): strong-tier genre labels, author fields
  audit      awaiting a full audit by the title-page auditor (step 5)
  withheld   known but too uncertain to print (fallback-only genres, translations' dates)
  none       no value

Only gold and trusted values are printable in v0. Step 5 promotes candidates and
audited values.

Model G uses a separate, recall-oriented `probable_groups` (plan §4.1, principle 2): every
grid group any evidence points to (rule winner including fallback, ties, every genre that
received a vote, lexical classifiers at a liberal 0.5). `g_withhold` is true when any of
those groups, crossed with the volume's period, is a CPT-held cell of holdout_cells_v2.yaml.

    $PY cpt/labels.py     # writes cpt/work/labels.parquet and cpt/work/labels_report.md
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from common import (GENRE_STRINGS, GRID_GROUP, INSTANCES, LEXICAL, SLIM_GENRE, STM, STM_CLASSES, WORK,
                    cpt_held_cells)

LEX_STRICT = {"fiction": 0.8, "poetry": 0.8, "drama": 0.9}   # memory: conservative genre thresholds
LEX_LIBERAL = 0.5                                             # for probable_groups only
JUV_LEX_SIGNAL = 0.5                                          # p_juvenile that counts as a signal
CHILDREN_OCC = re.compile(r"\bchildren\b|\bjuvenile\b", re.I)
# chrono_match.CORPORATE also treats any name ending in "." as corporate ("Hudson, W. H."), which
# is fine for blocking candidates but wrong here. Corporate = an institutional word, or a
# jurisdiction heading ("Ohio.", "Massachusetts. Board of Education."), and no birth year.
CORP_WORDS = re.compile(
    r"(\bsociety\b|united states|great britain|\(firm\)|commission|association|\(state\)|"
    r"congress|parliament|department|committee|council|institut|universit|college|\bchurch\b|"
    r"company|board|bureau|league|club|\bunion\b|conference|convention|library|museum)", re.I)
JURISDICTION = re.compile(r"^[A-Z][A-Za-z]+\.$|(?<!Mrs)(?<!Mr)(?<!Dr)(?<!St)(?<!Rev)(?<!Jr)(?<!Sr)"
                          r"[a-z]{2,}\.\)?\. [A-Z][a-z]+|[a-z]{3,}\. [A-Z][a-z]+")

PERSON_FORM = re.compile(r"^\[?[A-Z][a-z'-]+, (Mrs\. |Sir |Rev\. )?[A-Z][a-z]*\.?( [A-Z][a-z]*\.?)*\]?\.?$")


def is_corporate(author: str, birth_year) -> bool:
    if not author:
        return True
    if pd.notna(birth_year) or PERSON_FORM.match(author):
        return False
    return bool(CORP_WORDS.search(author) or JURISDICTION.search(author))


# Stage 0 subgenre spellings that differ from genre_strings.csv keys.
DISPLAY_ALIAS = {"religion (holy)": "religion (holy text)"}
PRINTABLE = {"gold", "trusted"}


def display_of(top, sub) -> str | None:
    if not isinstance(top, str) or top in ("", "none", "tie"):
        return None
    d = f"{top} ({sub})" if isinstance(sub, str) and sub else top
    return DISPLAY_ALIAS.get(d, d)


def voted_groups(genre_json: str) -> set:
    try:
        g = json.loads(genre_json).get("genre", {})
    except (TypeError, ValueError):
        return set()
    return {GRID_GROUP[k.split("/")[0]] for k, n in g.items() if n and k.split("/")[0] in GRID_GROUP}


def load() -> pd.DataFrame:
    p = pd.read_parquet(WORK / "pool.parquet")
    slim = pd.read_parquet(SLIM_GENRE, columns=["barcode", "genre_evidence", "genre_tied",
                                                 "topic_or_subject_gen", "genre_json"])
    lex = pd.read_csv(LEXICAL, dtype={"barcode": str},
                      usecols=["barcode", "p_fiction", "p_poetry", "p_drama", "p_juvenile"])
    inst = pd.read_parquet(INSTANCES, columns=["barcode", "genre_display_v2", "genre_assertable_v2",
                                               "grid_genre_v2", "juvenile_v2"]).drop_duplicates("barcode")
    p = (p.merge(slim, on="barcode", how="left").merge(lex, on="barcode", how="left")
          .merge(inst, on="barcode", how="left"))
    p = p.rename(columns={"genre_display": "genre_display_s0"})
    assert "birth_year" in p   # Stage 0's string; ours is genre_display
    p["genre_evidence"] = p.genre_evidence.fillna("")
    p["lc_class"] = p.topic_or_subject_gen
    return p


def genre(r, keys: set) -> dict:
    """Printable genre label and tier for one volume."""
    if r.is_sft_train:
        d = r.genre_display_v2 if isinstance(r.genre_display_v2, str) else None
        if r.genre_assertable_v2 and d in keys:
            return dict(genre_display=d, genre_tier="gold", genre_reason="SFT v2")
        return dict(genre_display=None, genre_tier="none", genre_reason="SFT v2: no stated genre")
    top, sub = r.genre_top, r.genre_sub
    d = display_of(top, sub)
    fallback = r.genre_evidence.startswith("fallback:")
    stm_class = r.lc_class in STM_CLASSES
    if top == "treatise":
        # The STM rule applies at any evidence tier: in SFT every fallback STM treatise was
        # hand-audited and made assertable. The auditor confirms or vetoes (plan §4.2).
        if stm_class:
            return dict(genre_display="treatise (STM)", genre_tier="audit", genre_reason="STM candidate")
        return dict(genre_display=None, genre_tier="none", genre_reason="rump treatise")
    if d is None:
        return dict(genre_display=None, genre_tier="none", genre_reason="no label or tie")
    if top == "miscellany":
        return dict(genre_display=None, genre_tier="none", genre_reason="miscellany")
    if fallback:
        return dict(genre_display=d, genre_tier="withheld", genre_reason="fallback only")
    if d not in keys:
        return dict(genre_display=None, genre_tier="none", genre_reason=f"no preface string for {d}")
    if top == "government":
        return dict(genre_display=d, genre_tier="audit", genre_reason="government (rule P1)")
    if top in LEX_STRICT:
        p = {"fiction": r.p_fiction, "poetry": r.p_poetry, "drama": r.p_drama}[top]
        if pd.notna(p) and p >= LEX_STRICT[top]:
            return dict(genre_display=d, genre_tier="candidate", genre_reason="strong tier, classifier agrees")
        return dict(genre_display=d, genre_tier="audit", genre_reason="classifier disagrees")
    return dict(genre_display=d, genre_tier="candidate", genre_reason="strong tier")


def best_group(r) -> str | None:
    if r.is_sft_train:
        return r.grid_genre_v2 if isinstance(r.grid_genre_v2, str) else None
    if r.genre_top == "treatise":
        return STM if r.lc_class in STM_CLASSES else None
    return GRID_GROUP.get(r.genre_top)


def probable_groups(r) -> list:
    if r.is_sft_train:          # audited: the gold group is the only one
        return [r.grid_genre_v2] if isinstance(r.grid_genre_v2, str) else []
    g = set()
    if r.best_group:
        g.add(r.best_group)
    for t in (r.genre_tied or "").split("|"):
        if t in GRID_GROUP:
            g.add(GRID_GROUP[t])
    g |= voted_groups(r.genre_json)
    if r.genre_top == "treatise" and r.lc_class in STM_CLASSES:
        g.add(STM)
    if pd.notna(r.p_fiction) and r.p_fiction >= LEX_LIBERAL:
        g.add("fiction")
    if (pd.notna(r.p_poetry) and r.p_poetry >= LEX_LIBERAL) or (pd.notna(r.p_drama) and r.p_drama >= LEX_LIBERAL):
        g.add("poetry & drama")
    return sorted(g)


def audience(r) -> dict:
    signals = re.findall(r"juv\.(\w+)", r.genre_evidence)
    if pd.notna(r.p_juvenile) and r.p_juvenile >= JUV_LEX_SIGNAL and "lex" not in signals:
        signals.append("lex")
    if isinstance(r.occupation_display, str) and CHILDREN_OCC.search(r.occupation_display):
        signals.append("occupation")
    sig = "|".join(sorted(set(signals)))
    if r.is_sft_train:
        v = "juvenile" if r.juvenile_v2 == "y" else "adult"
        return dict(audience_value=v, audience_tier="gold", audience_reason="SFT v2", juvenile_signals=sig)
    if "lc" in signals:
        return dict(audience_value="juvenile", audience_tier="trusted", audience_reason="LC juvenile heading",
                    juvenile_signals=sig)
    if signals:
        return dict(audience_value="juvenile?", audience_tier="audit", audience_reason="unresolved juvenile signal",
                    juvenile_signals=sig)
    return dict(audience_value="adult", audience_tier="trusted", audience_reason="no juvenile signal",
                juvenile_signals=sig)


def author_fields(r) -> dict:
    a = r.author_display if isinstance(r.author_display, str) else ""
    blank = None
    if is_corporate(a, r.birth_year):
        blank = "corporate or anonymous"
    elif r.best_group == "periodical" and r.genre_tier != "withheld":
        # Only a strong-tier or gold periodical label: serial status alone is mostly books
        # catalogued as serials (21% confirmed in the SFT audit).
        blank = "periodical"
    elif r.is_translation:
        blank = "translation"
    out = {"author_blank_reason": blank}
    g = r.gender if r.gender in ("male", "female") else None
    nat = r.nationality_demonym if r.nationality_status == "ok" and isinstance(r.nationality_demonym, str) \
        and r.nationality_demonym else None
    occ = r.occupation_display if r.author_reliable and isinstance(r.occupation_display, str) \
        and r.occupation_display else None
    for f, v in (("gender", g), ("nationality", nat), ("occupation", occ)):
        out[f"{f}_value"] = v
        out[f"{f}_tier"] = "none" if v is None else ("withheld" if blank else "candidate")
    return out


def date_field(r) -> dict:
    if r.is_translation:
        return dict(date_value=int(r.year), date_tier="withheld", date_reason="translation (Q7)")
    tier = "gold" if r.is_sft_train else "trusted"
    return dict(date_value=int(r.year), date_tier=tier, date_reason=r.date_status)


def build() -> pd.DataFrame:
    p = load()
    keys = set(pd.read_csv(GENRE_STRINGS).genre_display_v2)
    held = cpt_held_cells()
    rows = []
    for r in p.itertuples():
        rec = {"barcode": r.barcode}
        rec.update(genre(r, keys))
        rows.append(rec)
    g = pd.DataFrame(rows)
    p = p.merge(g, on="barcode")
    p["best_group"] = [best_group(r) for r in p.itertuples()]
    p["probable_groups"] = [probable_groups(r) for r in p.itertuples()]
    p["g_withhold"] = [any((grp, per) in held for grp in gs) for gs, per in zip(p.probable_groups, p.period)]
    p["g_withhold_best_only"] = [(b, per) in held for b, per in zip(p.best_group, p.period)]
    for fn in (audience, author_fields, date_field):
        p = p.join(pd.DataFrame([fn(r) for r in p.itertuples()], index=p.index))
    prefaces = pd.read_csv(GENRE_STRINGS).set_index("genre_display_v2").preface
    p["genre_preface"] = p.genre_display.map(prefaces)
    cols = ["barcode", "sft_role", "is_sft_train", "author_group", "within_author_cap", "author_rank",
            "year", "decade", "period", "word_count_gen", "est_tokens", "title", "author_display",
            "genre_top", "genre_sub", "genre_conf", "genre_evidence", "lc_class",
            "genre_display", "genre_preface", "genre_tier", "genre_reason",
            "best_group", "probable_groups", "g_withhold", "g_withhold_best_only",
            "date_value", "date_tier", "date_reason",
            "audience_value", "audience_tier", "audience_reason", "juvenile_signals",
            "author_blank_reason", "gender_value", "gender_tier", "nationality_value", "nationality_tier",
            "occupation_value", "occupation_tier",
            "p_fiction", "p_poetry", "p_drama", "p_juvenile"]
    return p[cols]


def report(L: pd.DataFrame) -> str:
    c = L[L.within_author_cap]
    w = c.word_count_gen
    out = ["# Label ledger v0 (step 3)", "",
           f"{len(L):,} pool volumes; tables below are the {len(c):,} within the author cap. "
           "Token shares weight volumes by enriched-text word count (whole volumes, before "
           "per-volume caps).", ""]
    for f in ["genre", "date", "audience", "gender", "nationality", "occupation"]:
        t = c.groupby(f"{f}_tier").agg(volumes=("barcode", "size"), words=("word_count_gen", "sum"))
        t["token share"] = (t.words / w.sum()).map("{:.1%}".format)
        out += [f"## {f}", "", "| tier | volumes | token share |", "|---|---:|---:|"]
        out += [f"| {i} | {r.volumes:,} | {r['token share']} |" for i, r in t.iterrows()]
        out.append("")
    gr = c.groupby(["genre_tier", "genre_reason"]).size().rename("volumes").reset_index()
    out += ["## genre reasons", "", "| tier | reason | volumes |", "|---|---|---:|"]
    out += [f"| {r.genre_tier} | {r.genre_reason} | {r.volumes:,} |" for r in gr.itertuples()]
    pot = c.genre_tier.isin(["gold", "candidate", "audit"])
    out += ["", f"Genre printable now (gold): {w[c.genre_tier == 'gold'].sum() / w.sum():.1%} of tokens. "
            f"If every candidate and audit label passed: {w[pot].sum() / w.sum():.1%} (the plan's target is ≥ 70%).", ""]
    # Model G
    out += ["## Model G withholding (probable cell)", "",
            "| period | volumes | withheld (probable groups) | withheld (best label only) |", "|---|---:|---:|---:|"]
    for per, g in c.groupby("period"):
        out.append(f"| {per} | {len(g):,} | {g.g_withhold.mean():.1%} | {g.g_withhold_best_only.mean():.1%} |")
    out += ["", f"All periods: {c.g_withhold.mean():.1%} of volumes "
            f"({c.word_count_gen[c.g_withhold].sum() / w.sum():.1%} of tokens) lose date and genre in model G; "
            f"best label alone would give {c.g_withhold_best_only.mean():.1%}.", ""]
    # Audit and spot-check workload
    aud = c[c.genre_tier.eq("audit") | c.audience_tier.eq("audit")]
    out += ["## Auditor workload (within cap, before selection)", "",
            f"- Genre audits: {int(c.genre_tier.eq('audit').sum()):,} "
            f"({', '.join(f'{k} {v:,}' for k, v in c[c.genre_tier == 'audit'].genre_reason.value_counts().items())})",
            f"- Audience audits: {int(c.audience_tier.eq('audit').sum()):,}",
            f"- Volumes needing any audit: {len(aud):,}",
            f"- Genre labels awaiting spot-check: {c[c.genre_tier == 'candidate'].genre_display.nunique()} labels, "
            f"{int(c.genre_tier.eq('candidate').sum()):,} volumes",
            "", "Selection (step 6) takes about 40k of these volumes, so the audit load will shrink "
            "roughly in proportion.", ""]
    return "\n".join(out)


if __name__ == "__main__":
    L = build()
    L.to_parquet(WORK / "labels.parquet", index=False)
    (WORK / "labels_report.md").write_text(report(L))
    print(report(L))
