"""Rule checks on a written question (plan 3.3).

check(spec, question, cfg) -> (problems, warnings). Problems are precise enough to justify a
resend; warnings are only reported. The rules follow question-codebook.md:
  - dict headers are written by code, so the model's text must not carry one; prose headers
    must start "Context:";
  - a sampled date must appear in its given phrasing (grammatical variants allowed);
  - an unsampled date must not date the source. For answer types other than short fact, the
    exact voice year, or a decade or century phrase containing it, is a problem; nearby years
    are a warning (they may be subject dates). Performance types may keep the date of a
    particular document or occasion, and short facts may anchor the fact in time, so for
    them it is only a warning.
"""
from __future__ import annotations

import re

from common3 import dict_header, header_style

CENTURY_PARTS = [(1800, 1833, "early nineteenth"), (1834, 1866, "middle of the nineteenth"),
                 (1867, 1899, "late nineteenth"), (1900, 1930, "early twentieth")]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower().replace("-", " ")).strip()


def date_variants(phrase: str) -> list[str]:
    """Normalized strings any one of which shows the sampled date phrase was kept."""
    p = norm(phrase)
    core = p[4:] if p.startswith("the ") else p
    out = [core]
    if core.startswith("middle of the "):
        out.append("mid " + core[len("middle of the "):])           # mid nineteenth century
    if core.startswith("around "):
        out.append("around the year " + core[len("around "):])
    if core == "1900s":
        out.append("first decade of the twentieth century")
    if core.endswith("century"):
        out.append(core.replace(" century", " c."))
    return out


def years(q: str) -> list[int]:
    return [int(y) for y in re.findall(r"(?<!\d)(1[5-9]\d\d)(?!\d)", q)]


def voice_phrases(year: int) -> list[str]:
    """Decade and century-part phrases that would date a source of this year."""
    out = [f"{year // 10 * 10}s"]
    for lo, hi, ph in CENTURY_PARTS:
        if lo <= year <= hi:
            out.append(ph)
    return out


def check(spec: dict, question: str, c: dict) -> tuple[list[str], list[str]]:
    problems, warnings = [], []
    q = (question or "").strip()
    if not q:
        return ["empty"], []
    hs = header_style(spec)
    first = q.split("\n", 1)[0].strip()
    if hs == "dict" and (first.startswith("{") or first.lower().startswith("context:")):
        problems.append("dict header written by model")
    if hs == "prose" and not first.lower().startswith("context:"):
        problems.append("prose header missing 'Context:'")
    if hs is None and first.startswith("{"):
        problems.append("header on a non-header template")

    words = len(q.split())
    if spec["answer_type"] != "reply" and words > c["checks"]["max_words"]:
        warnings.append(f"long ({words} words)")

    meta = spec["metadata"]
    # under a dict header, code supplies the metadata above the model's question
    full = dict_header(meta) + "\n" + q if hs == "dict" else q
    nq = norm(full)
    ry, py = spec["referent_year"], spec["publication_date"]
    ys = years(q)            # the model's own words only
    lenient = spec["response_mode"] == "performance" or spec["answer_type"] == "short fact"
    if "date" in meta:
        if not any(v in nq for v in date_variants(meta["date"])):
            problems.append(f"sampled date {meta['date']!r} not stated as given")
        stated = set(years(meta["date"]))
        if spec["date_phrasing"] != "exact":
            sharp = [y for y in ys if y not in stated and abs(y - ry) <= c["checks"]["near_years"]]
            if sharp:
                warnings.append(f"year {sharp} near a sampled {spec['date_phrasing']} date")
    else:
        exact = [y for y in ys if y in (ry, py)]
        phrases = [ph for y in {ry, py} for ph in voice_phrases(y) if ph in nq]
        near = [y for y in ys if y not in exact
                and min(abs(y - ry), abs(y - py)) <= c["checks"]["near_years"]]
        if exact or phrases:
            msg = f"unsampled date stated: {exact + phrases}"
            (warnings if lenient else problems).append(msg)
        if near:
            warnings.append(f"year near the voice date: {near}")

    if spec["answer_type"] == "short fact" and spec.get("period_contrast"):
        caps = {w for w in re.findall(r"\b[A-Z][a-zA-Z]{3,}\b", spec["period_contrast"])}
        caps -= set(re.findall(r"\b[A-Z][a-zA-Z]{3,}\b", spec["proposed_question"]))
        leaked = sorted(w for w in caps if re.search(rf"\b{w}\b", q))
        if leaked:
            warnings.append(f"period contrast words in question: {leaked}")
    return problems, warnings
