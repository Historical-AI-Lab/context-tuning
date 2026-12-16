"""Output schema for production tagging, and the checks structured outputs can't express.

Copied from stage1a/schema.py (named schema1d so the two never collide on import) and changed for production (plan 2.2): `referent_date` comes
first, `new` and `why_not_existing` are gone, and answer_type is an enum of the 16 production
types, so the API itself refuses invented types.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "codebook"))
from render import approved_types  # noqa: E402

NULLABLE_SPAN = {"anyOf": [{"type": "array", "items": {"type": "integer"}}, {"type": "null"}]}
NULLABLE_STR = {"anyOf": [{"type": "string"}, {"type": "null"}]}

TOP_ORDER = ["referent_date", "opportunities", "reject_reason"]
FIELD_ORDER = ["answer_type", "anchor", "span", "context_span", "standalone",
               "period_contrast", "question", "fit"]


def production_types() -> dict[str, str]:
    return approved_types(production=True)


def response_schema(types: dict[str, str] | None = None) -> dict:
    types = types or production_types()
    props = {
        "answer_type": {"type": "string", "enum": sorted(types)},
        "anchor": {"type": "string"},
        "span": {"type": "array", "items": {"type": "integer"}},
        "context_span": NULLABLE_SPAN,
        "standalone": {"type": "string", "enum": ["yes", "needs resolution", "no"]},
        "period_contrast": NULLABLE_STR,
        "question": {"type": "string"},
        "fit": {"type": "string", "enum": ["strong", "partial"]},
    }
    opp = {"type": "object", "properties": {k: props[k] for k in FIELD_ORDER},
           "required": FIELD_ORDER, "additionalProperties": False}
    return {
        "type": "object",
        "properties": {"referent_date": {"type": "string"},
                       "opportunities": {"type": "array", "items": opp},
                       "reject_reason": NULLABLE_STR},
        "required": TOP_ORDER,
        "additionalProperties": False,
    }


MAX_OPPORTUNITIES = 4
MAX_SPAN_SENTENCES = 15
YEAR = re.compile(r"^\s*(-?\d{1,4})\b")


def referent_year(s) -> int | None:
    """Leading year of a referent_date string ("1854", "-370; Xenophon's ..."), else None."""
    if not isinstance(s, str):
        return None
    m = YEAR.match(s)
    return int(m.group(1)) if m else None


def _span_ok(span, n: int) -> bool:
    return (isinstance(span, list) and len(span) == 2 and 1 <= span[0] <= span[1] <= n
            and span[1] - span[0] < MAX_SPAN_SENTENCES)


def prune(resp: dict) -> list[dict]:
    """Drop short facts with no period_contrast (as in 1a); return them."""
    opps = resp.get("opportunities", [])
    keep = [o for o in opps
            if not (o.get("answer_type") == "short fact" and not o.get("period_contrast"))]
    dropped = [o for o in opps if o not in keep]
    if dropped:
        resp["opportunities"] = keep
        if not keep and not resp.get("reject_reason"):
            resp["reject_reason"] = "only short facts without a period contrast (dropped)"
    return dropped


def validate(resp: dict, n_sentences: int, types: dict[str, str] | None = None) -> list[str]:
    types = types or production_types()
    probs = []
    if referent_year(resp.get("referent_date")) is None:
        probs.append(f"referent_date does not start with a year: {resp.get('referent_date')!r}")
    opps = resp.get("opportunities", [])
    if len(opps) > MAX_OPPORTUNITIES:
        probs.append(f"{len(opps)} opportunities (max {MAX_OPPORTUNITIES})")
    if not opps and not resp.get("reject_reason"):
        probs.append("no opportunities and no reject_reason")
    for i, o in enumerate(opps):
        tag = f"[{i}] {o.get('answer_type')}"
        if o.get("answer_type") not in types:
            probs.append(f"{tag}: not a production type")
        if not _span_ok(o.get("span"), n_sentences):
            probs.append(f"{tag}: bad span {o.get('span')} (n={n_sentences})")
        cs = o.get("context_span")
        if cs is not None and not _span_ok(cs, n_sentences):
            probs.append(f"{tag}: bad context_span {cs}")
        if o.get("answer_type") == "reply" and cs is None:
            probs.append(f"{tag}: reply without context_span")
        if o.get("answer_type") == "short fact" and not o.get("period_contrast"):
            probs.append(f"{tag}: short fact without period_contrast")
    return probs
