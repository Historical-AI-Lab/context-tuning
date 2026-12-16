"""Date phrasing for question specs (plan 4.5)."""
from __future__ import annotations

import random


def century_part(year: int, dc: dict) -> str | None:
    """The century-part phrase, or None when the year is within `boundary_margin` of a
    boundary between parts (or outside the table)."""
    parts = dc["century_parts"]
    m = dc["boundary_margin"]
    for i, (lo, hi, phrase) in enumerate(parts):
        if lo <= year <= hi:
            near_lo = i > 0 and year - lo < m
            near_hi = i < len(parts) - 1 and hi - year < m
            return None if (near_lo or near_hi) else phrase
    return None


def decade(year: int) -> str:
    return f"the {year // 10 * 10}s"


def phrase_date(year: int, dc: dict, rng: random.Random) -> tuple[str, str]:
    """Return (granularity, phrase) for a referent year."""
    kinds = list(dc["weights"])
    kind = rng.choices(kinds, weights=[dc["weights"][k] for k in kinds])[0]
    if kind == "exact":
        return kind, str(year)
    if kind == "around":
        shift = rng.choice(dc["around_shift"]) * rng.choice([-1, 1])
        return kind, f"around {year + shift}"
    if kind == "century_part":
        p = century_part(year, dc)
        if p:
            return kind, p
        kind = "decade"
    return kind, decade(year)
