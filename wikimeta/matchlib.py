"""
matchlib.py
===========
Shared matching primitives for building full_record_list.csv — linking IDI
volumes (resolver_test_output.csv) to Open Library editions and authors.

Everything here is pure (no network, no large-file I/O beyond loading a small
IDF lexicon) so it can be unit-tested via `python wikimeta/matchlib.py`.

Three confidence axes are supported:
  (a) title match       -> title_score(), a *distinctiveness-aware* score
  (b) publication date  -> fpub_estimate(), life_plausibility()
  (c) author match      -> name_similarity()

Design note on title matching
-----------------------------
Raw string similarity is misleading. "Poetical works" == "Poetical works" is a
perfect string match but weak evidence — thousands of books share that title.
"Lila" vs "Lila: a novel" is an imperfect string match but strong evidence,
because "lila" is a rare word. We therefore weight shared words by their
inverse document frequency (IDF) over a large lexicon of title words, and we
report the *alignment* (how well the titles overlap, 0–1) separately from the
*distinctiveness* (the IDF mass of the shared words, in nats). Calibration can
then learn how much each is worth.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Iterable, Optional

try:
    from rapidfuzz import fuzz
    _HAVE_RAPIDFUZZ = True
except ImportError:                                # pragma: no cover
    _HAVE_RAPIDFUZZ = False


# --------------------------------------------------------------------------
# Title normalization + tokenization
# --------------------------------------------------------------------------

_ARTICLE_RE = re.compile(r"^(the|a|an)\s+", re.IGNORECASE)


def normalize_title(t: str, *, drop_subtitle: bool = False) -> str:
    """Lowercase, strip accents/punctuation, normalise articles.

    Ported and extended from wikidata_resolver_0.2.py:normalize_title. By
    default we KEEP the subtitle (words after ':'/';') because subtitle words
    carry distinctiveness ("a study of the sonnet"); pass drop_subtitle=True to
    reproduce the old behaviour when you want "Lila" and "Lila: a novel" to
    collapse to an identical string.
    """
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.lower()
    if drop_subtitle:
        t = re.split(r"[:;]", t, 1)[0]
    t = _ARTICLE_RE.sub("", t.strip())
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    # LC frequently inverts the leading article to the end ("Time machine, The")
    t = re.sub(r"\s+(the|a|an)$", "", t)
    return t


def title_tokens(t: str) -> list[str]:
    """Word tokens of a title (length >= 1), for IDF and overlap scoring."""
    n = normalize_title(t)
    return [w for w in n.split() if w]


# --------------------------------------------------------------------------
# IDF lexicon
# --------------------------------------------------------------------------

@dataclass
class IdfLexicon:
    """word -> document frequency, plus total document count N."""
    df: dict[str, int]
    n_docs: int

    def idf(self, word: str) -> float:
        """Smoothed IDF. Words absent from the lexicon are treated as very
        distinctive (a word seen in *no* title out of millions is rare), but
        capped at the value of a hapax so OCR garbage can't dominate."""
        d = self.df.get(word, 0)
        return math.log((self.n_docs + 1) / (d + 1))

    @property
    def max_idf(self) -> float:
        return math.log((self.n_docs + 1) / 1)


def load_idf(path: str) -> IdfLexicon:
    """Load a title_idf.tsv written by build_title_lexicon.py.

    Format: tab-separated `word<TAB>doc_freq`, plus a special first row
    `__N__<TAB><n_docs>` recording the number of titles the lexicon was built
    from.
    """
    df: dict[str, int] = {}
    n_docs = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != 2:
                continue
            word, count = parts
            if word == "__N__":
                n_docs = int(count)
                continue
            df[word] = int(count)
    if n_docs == 0:                                # fall back if header missing
        n_docs = max(df.values()) if df else 1
    return IdfLexicon(df=df, n_docs=n_docs)


def rare_tokens(title: str, lex: IdfLexicon, k: int = 2,
                min_idf: float = 0.0) -> list[str]:
    """The k most distinctive (highest-IDF) tokens of a title — used to build a
    blocking index so we only fuzzy-compare titles that share a rare word."""
    toks = set(title_tokens(title))
    scored = sorted(((lex.idf(w), w) for w in toks), reverse=True)
    return [w for idf, w in scored[:k] if idf >= min_idf]


# --------------------------------------------------------------------------
# Title scoring
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class TitleScore:
    align: float          # 0–1: how well the two titles overlap
    idf_shared: float     # nats: IDF mass of shared words (distinctiveness)
    idf_coverage: float   # 0–1: IDF-weighted overlap of the *shorter* title
    exact: bool           # normalized (subtitle-dropped) strings identical


def _seq_ratio(a: str, b: str) -> float:
    if _HAVE_RAPIDFUZZ:
        return fuzz.token_sort_ratio(a, b) / 100.0
    return SequenceMatcher(None, a, b).ratio()


def title_score(a: str, b: str, lex: Optional[IdfLexicon] = None) -> TitleScore:
    """Distinctiveness-aware comparison of two titles.

    `align` blends IDF-weighted word coverage with a fuzzy string ratio, so it
    rewards both "shares the rare words" (Lila / Lila: a novel) and "matches as
    a distinctive phrase" (Novel AM Works). `idf_shared` reports the raw
    evidence so a perfect-but-generic match ("Poetical works") can be
    down-weighted downstream.
    """
    ta, tb = title_tokens(a), title_tokens(b)
    sa, sb = set(ta), set(tb)
    na = normalize_title(a, drop_subtitle=True)
    nb = normalize_title(b, drop_subtitle=True)
    exact = bool(na) and na == nb

    if not sa or not sb:
        return TitleScore(0.0, 0.0, 0.0, exact)

    shared = sa & sb
    if lex is not None:
        idf = lex.idf
    else:                                          # uniform fallback
        idf = lambda w: 1.0                        # noqa: E731
    idf_shared = sum(idf(w) for w in shared)
    idf_a = sum(idf(w) for w in sa)
    idf_b = sum(idf(w) for w in sb)
    # coverage of the "smaller" title (by IDF mass) — handles containment
    smaller = min(idf_a, idf_b) or 1.0
    idf_coverage = idf_shared / smaller

    fuzzy = _seq_ratio(normalize_title(a), normalize_title(b))
    align = 0.6 * idf_coverage + 0.4 * fuzzy
    if exact:
        align = max(align, 1.0)
    align = min(align, 1.0)

    return TitleScore(align=align, idf_shared=idf_shared,
                      idf_coverage=idf_coverage, exact=exact)


def title_evidence(ts: TitleScore, *, idf_half: float = 6.0) -> float:
    """Collapse a TitleScore to a single 0–1 "same book" evidence value that
    respects distinctiveness: a well-aligned but generic title (low idf_shared)
    is discounted. idf_half is the IDF mass at which the distinctiveness factor
    reaches 0.5. Provisional only — calibration supersedes this."""
    distinct = ts.idf_shared / (ts.idf_shared + idf_half)
    return ts.align * distinct


# --------------------------------------------------------------------------
# Identifier normalization (OCLC / LCCN)
# --------------------------------------------------------------------------

def norm_oclc(raw: str) -> str:
    """Normalise an OCLC number to bare digits without leading zeros.

    Handles '(OCoLC)00272423', 'ocm00272423', 'ocn272423', 'on272423',
    '(OCoLC)ocm...', plain '272423'. Returns '' if no digits.
    """
    if not raw:
        return ""
    m = re.search(r"\d+", raw)
    if not m:
        return ""
    return m.group().lstrip("0") or "0"


def norm_lccn(raw: str) -> str:
    """Normalise an LCCN for exact matching (approximation of the LC algorithm).

    Lowercase, drop everything from a '/' on, remove blanks and hyphens. IDI
    gives 'gs 17000364'; OL may give 'gs17000364' or '17000364' — we also expose
    a digits-only variant via norm_lccn_digits() so both can be indexed.
    """
    if not raw:
        return ""
    s = raw.strip().lower()
    s = s.split("/")[0]
    s = re.sub(r"[\s-]+", "", s)
    return s


def norm_lccn_digits(raw: str) -> str:
    """Digits-only LCCN key (prefix-agnostic fallback)."""
    if not raw:
        return ""
    m = re.findall(r"\d+", norm_lccn(raw))
    return "".join(m)


# --------------------------------------------------------------------------
# Author-name similarity
# --------------------------------------------------------------------------

_LIFEDATE_TAIL = re.compile(r",?\s*\(?\d{3,4}\??\s*-?\s*\d{0,4}\??\)?\s*$")


def _strip_dates(name: str) -> str:
    return _LIFEDATE_TAIL.sub("", name or "").strip().rstrip(",")


def normalize_name(name: str) -> str:
    """Lowercase, strip accents, dates, and punctuation; put in a canonical
    'forename surname' token bag. Accepts both 'Surname, Forename' (LC) and
    'Forename Surname' forms."""
    if not name:
        return ""
    n = _strip_dates(name)
    n = unicodedata.normalize("NFKD", n)
    n = "".join(c for c in n if not unicodedata.combining(c)).lower()
    if "," in n:
        surname, rest = n.split(",", 1)
        n = f"{rest} {surname}"
    n = re.sub(r"\(.*?\)", " ", n)                 # drop parenthetical expansions
    n = re.sub(r"[^a-z ]+", " ", n)
    n = re.sub(r"\s+", " ", n).strip()
    return n


def name_similarity(a: str, b: str) -> float:
    """0–1 similarity of two author names, order-insensitive. Uses rapidfuzz
    token_set_ratio (initials-friendly) when available."""
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return 0.0
    if _HAVE_RAPIDFUZZ:
        return fuzz.token_set_ratio(na, nb) / 100.0
    ta, tb = set(na.split()), set(nb.split())
    jac = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
    return 0.5 * jac + 0.5 * SequenceMatcher(None, na, nb).ratio()


# --------------------------------------------------------------------------
# Dates
# --------------------------------------------------------------------------

_YEAR_RE = re.compile(r"1[6-9]\d\d")


def parse_year(s) -> Optional[int]:
    """Extract a 4-digit 16xx–19xx year from a string/number, or None."""
    if s is None:
        return None
    m = _YEAR_RE.search(str(s))
    return int(m.group()) if m else None


@dataclass(frozen=True)
class FpubEstimate:
    year: Optional[int]     # best estimate of first-publication year
    n_attest: int           # how many independent sources supplied a year
    spread: Optional[int]   # max - min across attestations
    sources: str            # which sources agreed on the estimate, e.g. "idi,ol"


def fpub_estimate(idi: Optional[int], wd: Optional[int],
                  ol_years: Iterable[int],
                  work: Optional[int] = None) -> FpubEstimate:
    """Combine publication-year attestations into an estimate.

    First publication is by definition the *earliest*, so the estimate is the
    minimum of the attested years — but we ignore lone OCR-outlier lows by
    requiring the minimum to be within 3 years of a second attestation when one
    exists. Confidence signals (n_attest, spread) are returned for calibration.

    `work` is the OL work-level first_publish_date, treated as one more
    attestation (labeled "work"). It can pull the estimate earlier (as the min,
    or by corroborating an early edition/IDI year that would otherwise be
    rejected as a lone outlier). Note it can *also* raise the estimate: if work
    corroborates a late edition against a lone-early baseline, the corroboration
    branch may prefer the later cluster. OL work dates skew late, so callers that
    want a strict "never later than baseline" (earliest-plausible) rule should
    cap the result with the no-work estimate — build_full_record_list does this
    for `fpub_estimate_wf`. See integration-pipeline.md.
    """
    ol_list = sorted({y for y in ol_years if y})
    attest: list[tuple[int, str]] = []
    if idi:
        attest.append((idi, "idi"))
    if wd:
        attest.append((wd, "wd"))
    for y in ol_list:
        attest.append((y, "ol"))
    if work:
        attest.append((work, "work"))

    if not attest:
        return FpubEstimate(None, 0, None, "")

    years = [y for y, _ in attest]
    n_sources = len({src for _, src in attest})
    spread = max(years) - min(years)

    # robust minimum: the earliest year that is corroborated (within 3y) by
    # another attestation, else the plain minimum.
    ordered = sorted(years)
    best = ordered[0]
    if len(ordered) > 1:
        corroborated = [y for y in ordered
                        if sum(1 for z in years if abs(z - y) <= 3) >= 2]
        if corroborated:
            best = min(corroborated)

    agree_sources = ",".join(sorted({src for y, src in attest
                                     if abs(y - best) <= 3}))
    return FpubEstimate(year=best, n_attest=n_sources, spread=spread,
                        sources=agree_sources)


def life_plausibility(fpub: Optional[int], birth: Optional[int],
                      death: Optional[int], *, min_age: int = 12) -> str:
    """Classify a first-pub year against an author's life dates.

    Returns one of: 'unknown', 'plausible', 'implausible_early' (before the
    author could plausibly write), 'posthumous' (after death — the *volume* is
    likely a reprint, informative for dedup/date). Posthumous is not
    necessarily wrong, just flagged.
    """
    if fpub is None or (birth is None and death is None):
        return "unknown"
    if birth is not None and fpub < birth + min_age:
        return "implausible_early"
    if death is not None and fpub > death:
        return "posthumous"
    return "plausible"


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------

def _selftest() -> None:
    # Build a tiny lexicon reflecting real frequencies: common words frequent,
    # "lila" rare, "am" moderately rare.
    lex = IdfLexicon(
        df={"poetical": 40000, "works": 300000, "novel": 120000,
            "the": 2000000, "a": 1800000, "lila": 30, "am": 900,
            "time": 60000, "machine": 8000, "study": 90000, "sonnet": 2000},
        n_docs=3_000_000,
    )

    # 1. Generic perfect match: high alignment but LOW distinctiveness.
    generic = title_score("Poetical works", "Poetical works", lex)
    assert generic.exact and generic.align > 0.95
    # 2. Distinctive containment: subtitle drops away (so it reads as exact),
    #    and the shared word is rare -> much higher evidence than the generic
    #    perfect match above.
    lila = title_score("Lila", "Lila: a novel", lex)
    assert lila.idf_coverage > 0.95            # "lila" fully covered
    assert lila.idf_shared > generic.idf_shared  # rarer word => more evidence
    # A genuinely non-exact but distinctive pairing also scores well:
    lila2 = title_score("Lila", "Lila Grey", lex)
    assert not lila2.exact and lila2.idf_shared > generic.idf_shared
    # 3. title_evidence: distinctive match should beat the generic one.
    assert title_evidence(lila) > title_evidence(generic), (
        title_evidence(lila), title_evidence(generic))
    # 4. Distinctive phrase of common words still scores via fuzzy path.
    phrase = title_score("Novel AM Works", "Novel AM Works", lex)
    assert phrase.exact and phrase.align > 0.95

    # 5. rare_tokens picks the distinctive word for blocking.
    assert "lila" in rare_tokens("Lila: a novel", lex, k=2)

    # 6. OCLC normalization.
    assert norm_oclc("(OCoLC)00272423") == "272423"
    assert norm_oclc("ocm00272423 ") == "272423"
    assert norm_oclc("272423") == "272423"
    assert norm_oclc("") == ""

    # 7. LCCN normalization.
    assert norm_lccn("gs 17000364") == "gs17000364"
    assert norm_lccn_digits("gs 17000364") == "17000364"

    # 8. Name similarity: LC vs natural order, initials.
    assert name_similarity("Wells, H. G., 1866-1946", "H. G. Wells") > 0.9
    assert name_similarity("Scott, Walter", "Walter Scott") > 0.9
    assert name_similarity("Scott, Walter", "Charles Dickens") < 0.5

    # 9. fpub estimate: earliest corroborated year.
    est = fpub_estimate(1895, 1895, [1897, 1920])
    assert est.year == 1895 and est.n_attest == 3
    # lone early OCR outlier ignored in favour of corroborated cluster
    est2 = fpub_estimate(1850, None, [1902, 1903])
    assert est2.year == 1902, est2

    # 9b. work-level date as an extra attestation.
    assert fpub_estimate(1885, None, []).year == 1885
    pulled = fpub_estimate(1885, None, [], work=1884)   # work corroborates earlier
    assert pulled.year == 1884 and pulled.n_attest == 2
    later = fpub_estimate(1885, None, [], work=1920)    # later lone work ignored
    assert later.year == 1885
    # lone far-earlier work ignored when others corroborate a later cluster
    assert fpub_estimate(1900, None, [1902], work=1860).year == 1900
    # work rescues an early edition from lone-outlier rejection (pulls earlier)
    assert fpub_estimate(1913, 1913, [1896], work=1896).year == 1896
    # DOCUMENTED: raw fpub_estimate is NOT capped — work can corroborate a late
    # cluster and raise a lone-early baseline. The never-later cap is applied by
    # the caller (build_full_record_list.make_output_row), not here.
    assert fpub_estimate(1887, None, [1915]).year == 1887
    assert fpub_estimate(1887, None, [1915], work=1915).year == 1915

    # 10. life plausibility.
    assert life_plausibility(1906, 1840, 1900) == "posthumous"
    assert life_plausibility(1850, 1840, 1900) == "implausible_early"
    assert life_plausibility(1880, 1840, 1900) == "plausible"
    assert life_plausibility(1880, None, None) == "unknown"

    print("matchlib self-test passed"
          f" (rapidfuzz={'yes' if _HAVE_RAPIDFUZZ else 'no'})")


if __name__ == "__main__":
    _selftest()
