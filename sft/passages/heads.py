"""Remove running heads and stray page numbers from IDI middlematter (plan: stage1b-2-plan.md, 1.4).

IDI joins pages into paragraphs without page boundaries, so a running head lands wherever the
page broke, often mid-sentence: "...a Vicar Apo- 224 SYRIANS AND ROMAN CATHOLICS COME TO OPEN
RUPTURE. stolic..." The rules work on running text, at volume level:

  A  recurrence    a capitals run next to a page number, whose run recurs >= `min_recur`
                   times in the volume (book and chapter running heads)
  B  interruption  a capitals run next to a page number, sitting inside a sentence: the text
                   before ends in a lowercase letter, comma or hyphen, and the text after
                   starts with a lowercase letter (page-specific headlines)
  C  stray number  a bare 1-4 digit number between a hyphenated fragment and its lowercase
                   continuation ("Apo- 224 stolic")

Runs whose word next to the number is a label (NO., FIG., CHAPTER, VOL., ...) are never
heads: "WATCH NO. 4255", "CHAPTER XVII. 1734". Nor are runs whose number looks like a
year (1500-1950): "the CIVIL WAR 1861". The rules lean to precision (user, 2026-12-14):
anything missed here can still be removed when Stage 4 forms the answer. Every removal is returned for the audit trail.

Input paragraphs should be whitespace-normalized but not yet hyphen-joined; call
window.clean() afterwards so that words split by a head rejoin.
"""
from __future__ import annotations

import re
from collections import Counter

CAPWORD = r"(?:[A-Z][A-Z'’.,;:&\-]*|&)"
RUN = rf"{CAPWORD}(?:\s+{CAPWORD})+"
NUM = r"\d{1,4}\.?"
# number then run, or run then number; the run is group "run" in either alternative
# A number glued to digits, "$" or a thousands separator is part of a larger number
# ("$121,871", "0.18"), never a page number.
CAND = re.compile(rf"(?:(?<![\w$,.\-])(?P<n1>{NUM})\s+(?P<run1>{RUN})"
                  rf"|(?<![\w-])(?P<run2>{RUN})\s+(?P<n2>{NUM}))(?![\w]|[.,]\d)")
STRAY = re.compile(r"(?<=[a-z]-)\s+\d{1,4}(?=\s+[a-z])")

LABELS = {"NO", "NOS", "FIG", "FIGS", "FIGURE", "FIGURES", "VOL", "VOLS", "CHAP", "CHAPTER", "SECT", "SECTION",
          "ART", "ARTICLE", "PLATE", "PAGE", "P", "PP", "PSALM", "PSALMS", "HYMN", "VERSE",
          "BOOK", "PART", "ACT", "SCENE", "CANTO", "LETTER", "LECTURE", "SERMON", "NUMBER",
          "TABLE", "RULE", "CASE", "CLAUSE", "STANZA", "LESSON", "EXERCISE", "MAP", "ROOM",
          "LOT", "DIVISION", "DIV", "SEC", "S", "PAR", "PARAGRAPH", "APPENDIX", "ANNO", "A.D",
          "B.C", "AD", "BC", "CH", "CAP", "ROUTE", "CONG", "VICT", "GEO", "WM", "ELIZ"}
# A month or weekday next to the number makes it a date ("SATURDAY, MAY 22", "May 20 THE").
DATES = {"JAN", "JANUARY", "FEB", "FEBRUARY", "MAR", "MARCH", "APR", "APRIL", "MAY", "JUN",
         "JUNE", "JUL", "JULY", "AUG", "AUGUST", "SEP", "SEPT", "SEPTEMBER", "OCT", "OCTOBER",
         "NOV", "NOVEMBER", "DEC", "DECEMBER", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY",
         "FRIDAY", "SATURDAY", "SUNDAY"}
# A unit after the number makes it a quantity ("A. C. WEBB. 25 cts.", "HAM MOUSSE 2 cups").
UNITS = {"cents", "cent", "cts", "ct", "vol", "vols", "volume", "volumes", "gr", "grains",
         "point", "cup", "cups", "pound", "pounds", "lb", "lbs", "oz", "mile", "miles", "per",
         "dollars", "shillings", "pence", "s", "d", "copies", "pages", "pp", "inches", "inch",
         "feet", "ft", "foot", "yards", "tons", "acres", "bushels", "times", "years", "days",
         "men", "o'clock", "p", "m", "a"}
# Numbers in this range next to capitals are taken as years, not page numbers.
YEARS = (1500, 1950)
ROMAN = re.compile(r"^(?=[IVXLCDM])M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")


def _key(run: str) -> str:
    return " ".join(re.sub(r"[^A-Z& ]", " ", run).split())


def _letters(run: str) -> int:
    return sum(ch.isalpha() for ch in run)


def _label_next_to_number(run: str, number_first: bool) -> bool:
    words = [re.sub(r"[^A-Z.]", "", w).rstrip(".") for w in run.split()]
    w = words[0] if number_first else words[-1]
    return w in LABELS or bool(ROMAN.match(w))


TRAIL = re.compile(r"\s+[A-Z]$")
INITIAL = re.compile(r"^[A-Z]\.\s")
NAME_ENTRY = re.compile(r"^[A-Z'’\-]+,\s+[A-Z][A-Z.\-]*(?:\s+[A-Z][A-Z.\-]*)?\.?$")


def candidates(text: str, min_letters: int = 6) -> list[dict]:
    out = []
    for m in CAND.finditer(text):
        number_first = m.group("n1") is not None
        run = m.group("run1") if number_first else m.group("run2")
        start, end = m.start(), m.end()
        if number_first:
            if m.group("n1").endswith("."):          # "1. BE IT ENACTED": list numbering
                continue
            # a lone capital at the end ("48 EMPLOYEES A very large") starts the prose
            t = TRAIL.search(run)
            if t and text[end:end + 2].startswith(" ") and text[end + 1:end + 2].islower():
                run = run[:t.start()]
                end = m.start("run1") + len(run)
                if len(run.split()) < 2:
                    continue
        # Cautious exclusions (user, 2026-12-14: precision over recall; Stage 4 cleans up the rest)
        if "," in run:                                # index entries, names, dates, imprints
            continue
        if INITIAL.match(run):                        # "C. WESLEY. 854", "A. BACON."
            continue
        if not number_first and m.group("n2").endswith("."):   # "QUESTIONS AND EXERCISES 1."
            continue
        if number_first and ROMAN.match(re.sub(r"[^A-Z]", "", run.split()[-1]) or "-"):
            continue                                  # "2 SAMUEL XXIV.", "2 KINGS XI."
        if number_first and NAME_ENTRY.match(run):    # "995 MORRIS, WILLIAM." catalogue entry
            continue
        words = [re.sub(r"[^A-Z]", "", w) for w in run.split()]
        if (words[0] if number_first else words[-1]) in DATES:
            continue
        if number_first:
            before = re.search(r"([A-Za-z]+)\.?\s*$", text[:start])
            if before and before.group(1).upper() in DATES:
                continue
        else:
            after = re.match(r"\s+([a-z']+)", text[end:])
            if after and after.group(1) in UNITS:
                continue
        num = int((m.group("n1") or m.group("n2")).rstrip("."))
        if _letters(run) < min_letters or _label_next_to_number(run, number_first) \
                or YEARS[0] <= num <= YEARS[1]:
            continue
        out.append({"start": start, "end": end, "text": text[start:end], "run": run,
                    "key": _key(run)})
    return out


def _rejoins(text: str, m: re.Match) -> bool:
    """Rule C only when the halves around the number make a word: "Apo- 224 stolic"."""
    from window import dictionary, in_dict
    left = re.search(r"([A-Za-z]+)-$", text[:m.start()])
    right = re.match(r"\s+([a-z]+)", text[m.end():])
    return bool(left and right) and in_dict(left.group(1) + right.group(1), dictionary())


def _interrupts(text: str, start: int, end: int) -> bool:
    left = text[:start].rstrip()
    right = text[end:].lstrip()
    return bool(left) and bool(right) and (left[-1].islower() or left[-1] in ",-") \
        and right[0].islower()


def strip_heads(paras: list[str], min_recur: int = 3, min_letters: int = 6,
                rules: tuple = ("A", "B", "C")) -> tuple[list[str], list[dict]]:
    """Return (paragraphs with heads removed, removals). Each removal is
    {"para": index, "rule": "A"|"B"|"C", "text": removed string, "context": 80 chars}."""
    cands = [candidates(p, min_letters) for p in paras]
    counts = Counter(c["key"] for cs in cands for c in cs)
    out, removed = [], []
    for i, (p, cs) in enumerate(zip(paras, cands)):
        cuts = []
        for c in cs:
            if "A" in rules and counts[c["key"]] >= min_recur:
                cuts.append((c["start"], c["end"], "A"))
            elif "B" in rules and _interrupts(p, c["start"], c["end"]):
                cuts.append((c["start"], c["end"], "B"))
        if "C" in rules:
            for m in STRAY.finditer(p):
                if not any(a <= m.start() < b for a, b, _ in cuts) and _rejoins(p, m):
                    cuts.append((m.start(), m.end(), "C"))
        if not cuts:
            out.append(p)
            continue
        cuts.sort()
        pieces, last = [], 0
        for a, b, rule in cuts:
            if a < last:
                continue
            pieces.append(p[last:a])
            removed.append({"para": i, "rule": rule, "text": p[a:b].strip(),
                            "context": p[max(0, a - 80):b + 80],
                            "offset": a - max(0, a - 80)})
            last = b
        pieces.append(p[last:])
        out.append(" ".join("".join(pieces).split()))
    return out, removed
