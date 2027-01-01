"""Step 2: ChronoLogic author/title overlap, rerun on the whole CPT pool (plan §3.2).

Same rules as sft-experiments/chrono_match.py (user decision D5, 2026-12-19), whose functions
this script imports:
  - persons: same surname and compatible forenames; hold when birth years agree within 2,
    release when they disagree, otherwise check by hand;
  - corporate authors and anonymous works: hold only on a real title match;
  - serials: a different volume of the same journal is not held.

The SFT script compared every volume with every benchmark record. Over ~98k volumes that is
too slow, so candidates are blocked: author matches by surname, title matches by the first
word of the title key. Then the D5 tests run as before.

Decisions go in cpt/chrono_decisions.csv (barcode, decision, note). Like the SFT holding cell,
a held volume's whole author group is held.

    $PY cpt/chrono_match.py     # writes cpt/work/chrono_candidates.csv
"""
from __future__ import annotations

from collections import defaultdict
from difflib import SequenceMatcher

import pandas as pd

from common import WORK, sftx_import

cm = sftx_import("chrono_match")


def candidates(pool: pd.DataFrame) -> pd.DataFrame:
    bench = cm.load_bench()
    bench["person"] = [None if cm.CORPORATE.search(str(a)) else cm.parse_person(a) for a in bench.b_author]
    bench["tkey"] = bench.b_title.apply(cm.title_key)
    by_surname, by_tword = defaultdict(list), defaultdict(list)
    for i, b in bench.iterrows():
        if b.person:
            by_surname[b.person[0]].append(i)
        if len(b.tkey) > 10:
            by_tword[b.tkey.split()[0]].append(i)

    out = []
    for v in pool.itertuples():
        a = v.author_display if isinstance(v.author_display, str) else ""
        vp = None if (not a or cm.CORPORATE.search(a)) else cm.parse_person(a)
        tk = cm.title_key(v.title)
        ids = set(by_surname.get(vp[0], [])) if vp else set()
        if len(tk) > 10:
            ids |= set(by_tword.get(tk.split()[0], []))
        for i in ids:
            b = bench.loc[i]
            kind = None
            if vp and b.person and vp[0] == b.person[0] and cm.forenames_compatible(vp[1], b.person[1]):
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
            elif kind == "title" and cm.SERIAL.search(str(v.title)):
                auto = "release: serial, different volume"
            else:
                auto = "hold" if kind == "author+title" else "check: title match"
            out.append(dict(barcode=v.barcode, author_group=v.author_group, author=v.author_display,
                            birth=v.birth_year, title=str(v.title)[:120], year=v.year,
                            occupation=v.occupation_display, genre=v.genre_display, match=kind,
                            title_sim=round(sim, 2), b_author=b.b_author, b_birth=b.b_birth,
                            b_title=str(b.b_title)[:120], b_year=b.b_year, b_prof=b.b_prof,
                            b_src=b.src, auto=auto))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pool = pd.read_parquet(WORK / "pool.parquet")
    c = candidates(pool)
    c.to_csv(WORK / "chrono_candidates.csv", index=False)
    first = c.sort_values("auto").drop_duplicates("barcode")
    print(f"{len(c)} candidate rows, {c.barcode.nunique()} volumes, {c.author_group.nunique()} author groups")
    print(first.auto.str.split(":").str[0].value_counts().to_string())
