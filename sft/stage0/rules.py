"""Pure decision rules for SFT Stage 0. No I/O; everything is unit-tested in
sft/tests/test_stage0.py. Plan: sft/stage0-1a-plan.md, Part 2.
"""
from __future__ import annotations

import csv
import json
import math
import os
import re
import sys
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Dates (D1, D2)
# ---------------------------------------------------------------------------


def resolve_date(fpub, p_fpub, birth, death, cfg) -> tuple[int | None, str]:
    """Return (date_for_sft, status). status is 'ok' or 'death_year' for usable rows,
    otherwise the drop reason.

    D2: when the first-publication year falls after the author's death, the words were
    written by the death year at the latest. Within posthumous_max_gap years we use the
    death year; beyond it the volume is dropped, since a long gap risks anachronistic
    editorial apparatus. The underlying corpus value is not changed (the caller keeps
    fpub_final in its own column)."""
    d = cfg["dates"]
    if fpub is None:
        return None, "no_date"
    if p_fpub is None or p_fpub < d["p_fpub_min"]:
        return None, "low_conf_date"
    date, status = fpub, "ok"
    if death is not None and fpub > death:
        if fpub - death > d["posthumous_max_gap"]:
            return None, "posthumous"
        date, status = death, "death_year"
    if birth is not None and date < birth + d["min_age_at_writing"]:
        return None, "implausible_date"
    if not d["year_min"] <= date <= d["year_max"]:
        return None, "out_of_range"
    return date, status


_YEAR = re.compile(r"(?<!\d)(1[6-9]\d\d)(?:\s*[-/]\s*(\d{1,4}))?(?!\d)")


def serial_year(description, rights_date, serial_start, lo=1600, hi=1999) -> tuple[int | None, str]:
    """Per-volume year for a volume of a continuing resource.

    1. A year in the Hathifile enumeration/chronology ("v.45 1910", "1890/91",
       "no.3 (Mar. 1884)"). The earliest year is used, since the volume was being
       written from then. A two-digit range end ("1890/91") is ignored.
    2. Otherwise rights_date_used, but only when it differs from the serial's start
       year: for undated enumerations HathiTrust often falls back to the record's
       date1, which is exactly the wrong value we are replacing.
    Returns (year, source) with source 'enumcron' / 'rights_date' / '' (no date)."""
    years = [int(m.group(1)) for m in _YEAR.finditer(str(description or ""))]
    years = [y for y in years if lo <= y <= hi]
    if years:
        return min(years), "enumcron"
    try:
        rd = int(str(rights_date).strip())
    except (TypeError, ValueError):
        rd = None
    if rd is not None and lo <= rd <= hi and rd != serial_start:
        return rd, "rights_date"
    return None, ""


# ---------------------------------------------------------------------------
# Genre confidence (D4)
# ---------------------------------------------------------------------------

_SPECIAL_RIDS = {
    "poe.t.poetical_works": ("poetry",),
    "dra.t.dramatic_works": ("drama",),
    "gov.author+doc": ("government",),
    "pol.650.woman_question": ("politics",),
    "pol.650.theory": ("politics",),
}


def load_rule_genres() -> dict:
    """rule id -> tuple of top-level genres it votes for, from genre/rules/genre_rules.py."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, "..", "..", "genre", "rules"))
    import genre_rules  # noqa: E402

    out = {rid: tuple(sorted({lab.split("/")[0] for lab in labels}))
           for rid, _f, _rx, labels in genre_rules.RULES}
    out.update(_SPECIAL_RIDS)
    return out


def evidence_genres(rid: str, rule_genres: dict) -> tuple:
    if rid.startswith("fallback:") or rid.startswith("juv."):
        return ()
    if rid.startswith("lex."):
        return (rid.split(".", 1)[1],)
    if rid.startswith("per."):
        return ("periodical",)
    return rule_genres.get(rid, ())


def genre_confidence(genre_json: str, genre_top: str, evidence: str, rule_genres: dict) -> int:
    """Ordinal 0-3 (plan 2.3).

    0  none / tie, or the winner rests only on fallback evidence
    1  winner with one vote
    2  winner with >= 2 votes (exact ties broken by Phase 2's curated precedence count)
       or a margin >= 2
    3  >= 2 votes, a strict lead, and the winner's evidence includes an LC 655 term or a
       lexical-classifier vote
    """
    if genre_top in ("none", "tie", "", None):
        return 0
    votes = (json.loads(genre_json) or {}).get("genre", {}) if genre_json else {}
    tops = sorted((v for k, v in votes.items() if "/" not in k and k != genre_top), reverse=True)
    w = votes.get(genre_top, 0)
    r = tops[0] if tops else 0
    rids = [x for x in (evidence or "").split("|") if x]
    strong = [x for x in rids if genre_top in evidence_genres(x, rule_genres)]
    if not strong:
        return 0
    if w >= 2 and w > r and any(".655." in x or x.startswith("lex.") for x in strong):
        return 3
    if w >= 2 or w - r >= 2:
        return 2
    return 1


def genre_display(top: str, sub: str, overrides: dict) -> str:
    if top in ("none", "tie", "", None):
        return ""
    sub = overrides.get(sub, sub) if sub else ""
    return f"{top} ({sub})" if sub else top


# ---------------------------------------------------------------------------
# Nationality (D3)
# ---------------------------------------------------------------------------


def load_nationality_map(path: str) -> dict:
    """wd_label -> (code, demonym); code may be '' (ignored label)."""
    out = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            out[row["wd_label"]] = (row["code"].strip(), row["demonym"].strip())
    return out


def pick_nationality(labels: list, natmap: dict, cfg) -> tuple[str, str, str]:
    """Return (code, demonym, status). status: ok / none / unmapped / ambiguous."""
    if not labels:
        return "", "", "none"
    codes = {}
    for lab in labels:
        code, dem = natmap.get(lab, ("", ""))
        if code:
            codes[code] = dem
    if not codes:
        return "", "", "unmapped"
    if len(codes) == 1:
        (code, dem), = codes.items()
        return code, dem, "ok"
    key = "+".join(sorted(codes))
    target = (cfg["nationality"].get("resolve_pairs") or {}).get(key)
    if target and target in codes:
        return target, codes[target], "ok"
    return "", "", "ambiguous"


# ---------------------------------------------------------------------------
# Occupation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Occ:
    term: str
    female: str
    cls: str
    rank: int
    generic: bool
    drop: bool


def load_occupation_map(path: str) -> dict:
    out = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            out[row["wd_label"]] = Occ(
                term=row["period_term"].strip(), female=(row.get("female_term") or "").strip(),
                cls=row["class"].strip(), rank=int(row["rank"] or 9),
                generic=row["generic"].strip() == "y", drop=row["drop"].strip() == "y")
    return out


def pick_occupation(labels: list, occmap: dict, genre_top: str, gender: str,
                    term_freq: dict, cfg) -> dict:
    """Choose up to two period occupation terms for display.

    Candidates are mapped, non-dropped labels (deduplicated by period term). Generic
    terms ("writer") are used only when nothing else is available. Order: genre
    agreement (term listed for the genre = 2, class listed = 1), then rank, then corpus
    frequency of the term (commoner first: the author's main identity in Wikidata is
    usually the commonest label). A second term must come from a different class, be
    rank <= secondary_max_rank, and the author's profile must be short."""
    oc = cfg["occupation"]
    gterms = set(oc["genre_terms"].get(genre_top, []))
    gclasses = set(oc["genre_classes"].get(genre_top, []))
    cands = {}
    for lab in labels:
        o = occmap.get(lab)
        if o is None or o.drop or not o.term:
            continue
        if o.term not in cands or o.rank < cands[o.term].rank:
            cands[o.term] = o
    if not cands:
        return {"occupation_primary": "", "occupation_secondary": "",
                "occupation_class": "", "occupation_display": ""}
    specific = {t: o for t, o in cands.items() if not o.generic}
    # A term that names a *different* literary genre ("poet" on a novel) would assert
    # the wrong genre in a prompt; it may not be primary there. Fall back to generic.
    lit = oc.get("exclusive_genres", [])
    other = set()
    if genre_top in lit:
        other = {t for g in lit if g != genre_top for t in oc["genre_terms"].get(g, [])} - gterms
        primary_ok = {t: o for t, o in specific.items() if t not in other}
        generic = {t: o for t, o in cands.items() if o.generic}
        pool = primary_ok or generic or specific
    else:
        pool = specific or cands

    def score(item):
        t, o = item
        agree = 2 if t in gterms else (1 if o.cls in gclasses else 0)
        return (-agree, o.rank, -term_freq.get(t, 0), t)

    ranked = sorted(pool.items(), key=score)
    p_term, p = ranked[0]
    second = None
    if oc["max_terms"] >= 2 and not p.generic and len(specific) <= oc["secondary_max_profile"]:
        rest = sorted(((t, o) for t, o in specific.items() if t != p_term and t not in other),
                      key=score)
        for t, o in rest:
            if o.cls != p.cls and o.rank <= oc["secondary_max_rank"]:
                second = (t, o)
                break

    def word(t, o):
        return o.female if (gender == "female" and o.female) else t

    prim = word(p_term, p)
    sec = word(*second) if second else ""
    return {"occupation_primary": prim, "occupation_secondary": sec,
            "occupation_class": p.cls,
            "occupation_display": f"{prim} and {sec}" if sec else prim}


# ---------------------------------------------------------------------------
# Dedup and caps
# ---------------------------------------------------------------------------


class UnionFind:
    def __init__(self, items):
        self.p = {x: x for x in items}

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            self.p[rb] = ra


def dup_groups(barcodes: list, dup_lists: list, cluster_ids: list) -> dict:
    """Connected components over (a) IDI likely-duplicate lists and (b) shared work
    cluster ids. Only barcodes in `barcodes` participate. Returns barcode -> group id
    (the smallest barcode in the component)."""
    present = set(barcodes)
    uf = UnionFind(barcodes)
    for bc, dups in zip(barcodes, dup_lists):
        for d in dups or ():
            if d in present:
                uf.union(bc, d)
    first = {}
    for bc, cid in zip(barcodes, cluster_ids):
        if not cid:
            continue
        if cid in first:
            uf.union(bc, first[cid])
        else:
            first[cid] = bc
    return {bc: uf.find(bc) for bc in barcodes}


def pair_cap(n_tokens, lo: int = 3, hi: int = 8) -> int:
    """Pairs allowed per volume, growing sublinearly with length (plan 2.6)."""
    if not n_tokens or n_tokens <= 0:
        return lo
    return int(min(hi, max(lo, round(2 * math.log2(n_tokens / 5000)))))
