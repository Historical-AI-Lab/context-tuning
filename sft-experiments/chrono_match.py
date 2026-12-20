"""Find SFT volumes that share an author or a work with a ChronoLogic source (1b, step 1).

Volume-ID overlap was already removed in sft/ Stage 0 (gate "benchmark"). This script
lists *candidates* for author and title overlap with automatic verdicts. Hand decisions
live in data/chrono_decisions.csv (barcode, decision, note), which holdouts.py reads; a
decision there overrides the automatic one.

Rules (user decision D5, 2026-12-19):
  - persons: same surname and compatible forenames; confirmed when birth years agree
    within 2; rejected when they disagree; otherwise left for a hand check;
  - corporate authors and anonymous works: hold only on a real title match (the same
    report, debate, state paper);
  - serials: a different volume of the same journal is not held.

    python sft-experiments/chrono_match.py   # writes data/chrono_candidates.csv
"""

import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BENCH = ROOT.parent / "GPT-1914" / "chronologic" / "booksample"
INSTANCES = HERE / "data/instances.parquet"
OUT = HERE / "data/chrono_candidates.csv"

CORPORATE = re.compile(
    r"(\.$|\bsociety\b|united states|great britain|\(firm\)|powers|commission|association|"
    r"\(state\)|congress|parliament|department|committee|council|institut|universit|college|"
    r"church|company|board|bureau|league|club|union\b)",
    re.I,
)
STOP = {"the", "a", "an", "of", "and", "on", "in", "to", "for", "with", "by"}
# A wide net for serial titles: these never match across volumes (D5).
SERIAL = re.compile(r"\b(journal|proceedings|transactions|magazine|review|monthly|quarterly|"
                    r"annual report|reports?\b|bulletin|papers|publications|debates|statutes)", re.I)


def ascii_lower(s) -> str:
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()


def parse_person(s):
    """(surname, forenames) from 'Last, First' or 'First Last'; None if unusable."""
    if not isinstance(s, str) or not s.strip():
        return None
    s = ascii_lower(s)
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[\d?]+-?[\d?]*", "", s).strip(" ,.")
    if "," in s:
        last, first = (p.strip(" .") for p in s.split(",", 1))
    else:
        parts = s.split()
        if len(parts) < 2:
            return None
        last, first = parts[-1], " ".join(parts[:-1])
    first = re.sub(r"^(sir|mrs?|miss|rev|dr|prof)\.?\s+", "", first)
    last = re.sub(r"[^a-z\-]", "", last)
    if not first or not last:
        return None
    return last, re.findall(r"[a-z]+", first)


def forenames_compatible(a: list, b: list) -> bool:
    """Every aligned forename agrees as a full name or as an initial."""
    if not a or not b:
        return False
    for x, y in zip(a, b):
        if len(x) > 1 and len(y) > 1:
            if x != y:
                return False
        elif x[0] != y[0]:
            return False
    return True


def birth_year(s):
    m = re.search(r"(1[5-9]\d\d)", str(s)) if isinstance(s, str) else None
    return int(m.group(1)) if m else None


def title_key(s) -> str:
    s = ascii_lower(s)
    s = re.split(r" : |;|/", s)[0]
    words = [w for w in re.sub(r"[^a-z ]", " ", s).split() if w not in STOP]
    return " ".join(words[:8])


def load_bench() -> pd.DataFrame:
    rows = []
    for f in [BENCH / "primary_metadata.csv", BENCH / "1875-1924" / "1875-1924_primary_metadata.csv"]:
        t = pd.read_csv(f, dtype=str)
        for _, r in t.iterrows():
            rows.append(dict(src=f.name, b_id=r.barcode_src, b_author=r.author_src, b_title=r.title_src,
                             b_birth=birth_year(r.get("authordates")), b_year=r.get("firstpub"),
                             b_prof=r.get("author_profession")))
    for line in open(BENCH / "chronologic_en_1.0.jsonl"):
        q = json.loads(line)
        rows.append(dict(src="chronologic_en_1.0", b_id=q.get("source_htid"), b_author=q.get("source_author"),
                         b_title=q.get("source_title"), b_birth=birth_year(str(q.get("author_birth"))),
                         b_year=q.get("source_date"), b_prof=q.get("author_profession")))
    b = pd.DataFrame(rows)
    b = b.drop_duplicates(["b_author", "b_title"])
    # Pool the birth years known for each author string across sources.
    b["b_birth"] = b.groupby("b_author").b_birth.transform(lambda s: s.dropna().iloc[0] if s.notna().any() else None)
    return b


def candidates() -> pd.DataFrame:
    bench = load_bench()
    vols = pd.read_parquet(INSTANCES).drop_duplicates("barcode")
    bench["person"] = [None if CORPORATE.search(str(a)) else parse_person(a) for a in bench.b_author]
    bench["tkey"] = bench.b_title.apply(title_key)

    out = []
    for _, v in vols.iterrows():
        a = str(v.author_display) if isinstance(v.author_display, str) else ""
        is_corp = bool(CORPORATE.search(a)) or not a
        vp = None if is_corp else parse_person(a)
        tk = title_key(v.title)
        for _, b in bench.iterrows():
            kind = None
            if vp and b.person and vp[0] == b.person[0] and forenames_compatible(vp[1], b.person[1]):
                kind = "author"
            sim = SequenceMatcher(None, tk, b.tkey).ratio() if len(tk) > 10 and len(b.tkey) > 10 else 0
            if sim >= 0.9:
                kind = "author+title" if kind else "title"
            if not kind:
                continue
            if kind == "author":
                vb, bb = v.birth_year, b.b_birth
                if pd.notna(vb) and pd.notna(bb):
                    auto = "hold" if abs(int(vb) - int(bb)) <= 2 else "release: birth years differ"
                else:
                    auto = "check: no birth year"
            elif kind == "title" and SERIAL.search(str(v.title)):
                auto = "release: serial, different volume"
            else:
                auto = "hold" if kind == "author+title" else "check: title match"
            out.append(dict(barcode=v.barcode, sft_author=v.author_display, sft_birth=v.birth_year,
                            sft_title=str(v.title)[:120], sft_year=v.voice_year, sft_occupation=v.occupation_display,
                            match=kind, title_sim=round(sim, 2), b_author=b.b_author, b_birth=b.b_birth,
                            b_title=str(b.b_title)[:120], b_year=b.b_year, b_prof=b.b_prof, b_src=b.src,
                            auto=auto))
    return pd.DataFrame(out)


if __name__ == "__main__":
    c = candidates()
    c.to_csv(OUT, index=False)
    print(f"{len(c)} candidate rows, {c.barcode.nunique()} volumes -> {OUT}")
    print(c.drop_duplicates("barcode").auto.str.split(":").str[0].value_counts())
