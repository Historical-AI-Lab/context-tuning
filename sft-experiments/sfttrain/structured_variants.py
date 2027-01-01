"""E2 for the structured dataset: counterfactual dates by changing only the "Date:" line.

Every structured question scored in the evaluation layout (question_full) carries a
"Date: YYYY" line, so, unlike the naturalistic variants (variants.py), every row can be
varied, in the same way, with nothing in the question's prose touched:

  true          the question as it stands
  p<period>     one per other period: the year shifts by 20 * (j - i), where i is the row's
                period and j the supplied one, so it keeps its place within the period
                (1874 -> 1834, 1854, 1894, 1914); shift_kind "year"
  undated       the Date line removed (the other fields stay); shift_kind "undated"

Rows that cannot be varied are skipped: abstention rows (structured-sft v3: their date is the
point of the question) and rows with no Date line (v3 prints no date where the ledger withholds
it). The period is period_v3 where the rows have it (v3 dates follow the user's hand dates).

Variants are built on the fly from the rows being scored; nothing is frozen on disk.
The output has the columns score.score_e2 and score.deltas expect, and the variant names
and shift kinds of variants.py, so analysis/date_effect.py reads both.
"""
from __future__ import annotations

import re

import pandas as pd

PERIODS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]
DATE_LINE = re.compile(r"^Date: (\d{4})\n", re.M)


def _in_period(year: int, period: str) -> bool:
    lo, hi = map(int, period.split("-"))
    return lo <= year <= hi


def build(rows: pd.DataFrame, question_col: str = "question_full") -> pd.DataFrame:
    out = []
    period_col = "period_v3" if "period_v3" in rows else "period"
    for r in rows.itertuples():
        if getattr(r, "is_abstention", False):
            continue
        q = getattr(r, question_col)
        found = DATE_LINE.findall(q)
        if not found and period_col == "period_v3":
            continue
        if len(found) != 1:
            raise ValueError(f"{r.spec_id}: expected one Date line, found {len(found)}")
        year = int(found[0])
        period = getattr(r, period_col)
        i = PERIODS.index(period)
        if not _in_period(year, period):
            raise ValueError(f"{r.spec_id}: Date {year} outside period {period}")
        base = {"spec_id": r.spec_id, "answer": r.answer, "actual_period": period}
        out.append({**base, "variant": "true", "question": q,
                    "supplied_period": period, "shift_kind": "true"})
        for j, p in enumerate(PERIODS):
            if j == i:
                continue
            y = year + 20 * (j - i)
            assert _in_period(y, p), (r.spec_id, year, y, p)
            out.append({**base, "variant": f"p{p}", "supplied_period": p, "shift_kind": "year",
                        "question": DATE_LINE.sub(f"Date: {y}\n", q, count=1)})
        out.append({**base, "variant": "undated", "supplied_period": None,
                    "shift_kind": "undated", "question": DATE_LINE.sub("", q, count=1)})
    return pd.DataFrame(out)
