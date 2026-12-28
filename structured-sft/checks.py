"""Rule checks on a core-question reply (plan.md §3, step 4).

check(reply, row) -> (problems, warnings)
  problems: the reply is unusable or almost certainly still states the source; it is
            resent once and then goes to manual review.
  warnings: worth a look in review; many are false alarms (a subject that happens to use a
            genre word, a pronoun for a character).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
YEAR = re.compile(r"\b(1[5-9]\d\d)(s?)\b")
CENTURY = re.compile(r"\b(sixteenth|seventeenth|eighteenth|nineteenth|twentieth)[- ]century\b", re.I)
# Nouns that usually name a source rather than a subject. Hits are warnings, exempt when
# the reply lists them as kept subject terms or as the named form.
SOURCE_NOUNS = {
    "book", "volume", "pamphlet", "tract", "treatise", "handbook", "manual", "guide",
    "report", "sermon", "sermons", "lecture", "lectures", "essay", "essays", "novel",
    "tale", "tales", "memoir", "biography", "autobiography", "diary", "journal",
    "magazine", "periodical", "textbook", "reader", "primer", "catalogue", "dictionary",
    "encyclopedia", "statute", "statutes", "travelogue", "narrative", "account", "writer",
    "author", "work", "publication", "published", "written",
}
PRONOUNS = re.compile(r"\b(he|she|his|her|him|hers|himself|herself)\b", re.I)
GENDER_NOUNS = re.compile(r"\b(man|woman|lady|gentleman)\b", re.I)
STOP = set("""a an the of to in on at for by with from and or but as is are was were be been
being do does did how what why which who whom whose when where that this these those it its
into than then there their they them would might should could can may must will shall not no
so such if about upon one any all some each very more most own same other""".split())


@lru_cache(1)
def genre_words() -> set[str]:
    g = pd.read_csv(HERE / "genre_strings.csv")
    words = set()
    for s in list(g.preface) + list(g.genre_display_v2):
        words |= {w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP and len(w) > 3}
    return words - {"writing", "question", "social", "race", "slavery", "woman", "affairs",
                    "international", "political", "theory", "economy", "conduct", "manners",
                    "scientific", "technical", "medical", "learned", "society", "holy", "text"}


def content_tokens(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP]


def covered(phrase: str, reply: dict) -> bool:
    """Is the phrase accounted for by a hardcode, a kept subject term or the named form?"""
    p = phrase.lower()
    pool = [h["evidence"].lower() + " " + h["value"].lower() for h in reply["question_hardcodes"]]
    pool += [t.lower() for t in reply["subject_terms_kept"]]
    if reply.get("form_named"):
        pool.append(reply["form_named"])
    return any(p in x or x in p for x in pool if x)


def check(reply: dict, r) -> tuple[list[str], list[str]]:
    problems, warnings = [], []
    q = reply.get("question_core", "").strip()
    orig = str(r.question_v1)
    if not q:
        return ["empty question_core"], []

    # Header remnants.
    if re.match(r"\s*(context\s*:|\{)", q, re.I) or re.search(r"\{(date|genre|audience)\s*:", q):
        problems.append("header remnant")

    # Years near the voice year, or named in the mentions, not covered by a hardcode.
    mentioned = {k: v for k, v in r.mentioned_v1.items() if v}
    m_years = {int(y) for y, _ in YEAR.findall(str(mentioned.get("date", "")))}
    for y, s in YEAR.findall(q):
        y = int(y)
        if (abs(y - int(r.voice_year)) <= 5 or y in m_years) and not covered(y and str(y), reply):
            # A year in the subject, already past for the writer, is fine; the terminus
            # field marks it when the model saw it that way.
            if reply.get("terminus_post_quem") == y:
                warnings.append(f"year {y}{s} near voice year, given as terminus")
            else:
                problems.append(f"year {y}{s} near voice year, not hardcoded")
    if CENTURY.search(q) and not CENTURY.search(" ".join(reply["subject_terms_kept"])):
        warnings.append(f"century phrase: {CENTURY.search(q).group(0)}")

    # Mentioned values still present verbatim.
    for k in ["occupation", "nationality", "genre"]:
        v = mentioned.get(k)
        if not v:
            continue
        v0 = re.sub(r"\s*\(.*\)", "", str(v)).strip().lower()
        if v0 and re.search(r"\b" + re.escape(v0) + r"\b", q.lower()) and not covered(v0, reply):
            (problems if k != "genre" else warnings).append(f"mentioned {k} '{v0}' still present")
    if mentioned.get("audience") and re.search(r"\b(young|children|child|boys|girls|juvenile)\b", q, re.I) \
            and not covered("juvenile", reply) and not any(h["field"] == "audience" for h in reply["question_hardcodes"]):
        warnings.append("juvenile wording present")

    # Volume facts the question was not allowed to state but might have picked up.
    for k, v in [("occupation", r.occupation_display), ("nationality", r.nationality_demonym)]:
        if v and str(v) != str(mentioned.get(k, "")):
            v0 = str(v).lower()
            if re.search(r"\b" + re.escape(v0) + r"\b", q.lower()) and not covered(v0, reply):
                warnings.append(f"volume {k} '{v0}' present")

    # Source nouns and genre words.
    toks = set(re.findall(r"[a-z]+", q.lower()))
    hits = sorted(w for w in (toks & (SOURCE_NOUNS | genre_words())) if not covered(w, reply))
    if hits:
        warnings.append("source words: " + ", ".join(hits))

    # Second person, pronouns, gender nouns.
    if re.match(r"\s*you are\b", q, re.I) or re.search(r"\byour\b", q, re.I):
        warnings.append("second person")
    if PRONOUNS.search(q) and not PRONOUNS.search(orig):
        warnings.append("pronoun added")
    elif PRONOUNS.search(q) and mentioned.get("gender"):
        warnings.append("pronoun with gender mentioned")
    if GENDER_NOUNS.search(q) and mentioned.get("gender") and not any(
            h["field"] == "gender" for h in reply["question_hardcodes"]):
        warnings.append(f"gender noun: {GENDER_NOUNS.search(q).group(0)}")

    # New wording and length.
    ct = content_tokens(q)
    otoks = set(content_tokens(orig))
    novel = [w for w in ct if w not in otoks]
    if ct and len(novel) / len(ct) > 0.25:
        warnings.append(f"novel wording {len(novel)}/{len(ct)}: " + ", ".join(novel[:8]))
    if len(q) > len(orig) + 10:
        warnings.append(f"longer than original ({len(q)} vs {len(orig)} chars)")

    # Hardcode sanity.
    for h in reply["question_hardcodes"]:
        if h["evidence"] and h["evidence"].replace("…", "").split()[0].lower() not in q.lower():
            warnings.append(f"hardcode evidence not in question: {h['evidence'][:40]}")
    tpq = reply.get("terminus_post_quem")
    if tpq is not None and tpq > int(r.voice_year):
        problems.append(f"terminus {tpq} after voice year {r.voice_year}")
    return problems, warnings
