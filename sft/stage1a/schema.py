"""Output schema for discovery responses, and the checks structured outputs can't express.

The JSON schema is sent as output_config.format, so the API guarantees the shape. What it
can't guarantee (span ranges, type membership, the reply and short-fact rules) is checked
in validate(). Plan: sft/stage0-1a-plan.md, 3.6.
"""
from __future__ import annotations

NULLABLE_SPAN = {"anyOf": [{"type": "array", "items": {"type": "integer"}}, {"type": "null"}]}
NULLABLE_STR = {"anyOf": [{"type": "string"}, {"type": "null"}]}

# Field order follows the discovery codebook's worked examples; the model writes the fields in
# this order, so the type, span and period contrast are settled before the question and fit.
FIELD_ORDER = ["answer_type", "new", "why_not_existing", "anchor", "span", "context_span",
               "standalone", "period_contrast", "question", "fit"]

_PROPS = {
    "answer_type": {"type": "string"},
    "new": {"type": "boolean"},
    "why_not_existing": NULLABLE_STR,
    "anchor": {"type": "string"},
    "span": {"type": "array", "items": {"type": "integer"}},
    "context_span": NULLABLE_SPAN,
    "standalone": {"type": "string", "enum": ["yes", "needs resolution", "no"]},
    "period_contrast": NULLABLE_STR,
    "question": {"type": "string"},
    "fit": {"type": "string", "enum": ["strong", "partial"]},
}

OPPORTUNITY = {
    "type": "object",
    "properties": {k: _PROPS[k] for k in FIELD_ORDER},
    "required": FIELD_ORDER,
    "additionalProperties": False,
}

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "opportunities": {"type": "array", "items": OPPORTUNITY},
        "reject_reason": NULLABLE_STR,
    },
    "required": ["opportunities", "reject_reason"],
    "additionalProperties": False,
}

MAX_OPPORTUNITIES = 4
# The codebook asks for spans of at most twelve sentences; the validator allows some slack
# and rejects only spans longer than this (user, 2026-12-12).
MAX_SPAN_SENTENCES = 15


def _span_ok(span, n: int) -> bool:
    return (isinstance(span, list) and len(span) == 2 and 1 <= span[0] <= span[1] <= n
            and span[1] - span[0] < MAX_SPAN_SENTENCES)


def prune(resp: dict) -> list[dict]:
    """Remove opportunities that are dropped rather than failed, and return them.
    Currently: a short fact with no period_contrast (the codebook's own test for whether a
    fact qualifies). The rest of the reply is kept. If nothing is left, a reject_reason is
    supplied so the reply still validates."""
    opps = resp.get("opportunities", [])
    keep = [o for o in opps
            if not (o.get("answer_type") == "short fact" and not o.get("period_contrast"))]
    dropped = [o for o in opps if o not in keep]
    if dropped:
        resp["opportunities"] = keep
        if not keep and not resp.get("reject_reason"):
            resp["reject_reason"] = "only short facts without a period contrast (dropped)"
    return dropped


def validate(resp: dict, n_sentences: int, types: dict[str, str], blind: bool) -> list[str]:
    """Return a list of problems (empty if the response is usable).
    `types` maps approved answer-type names to mode (answer | performance)."""
    probs = []
    opps = resp.get("opportunities", [])
    if len(opps) > MAX_OPPORTUNITIES:
        probs.append(f"{len(opps)} opportunities (max {MAX_OPPORTUNITIES})")
    if not opps and not resp.get("reject_reason"):
        probs.append("no opportunities and no reject_reason")
    for i, o in enumerate(opps):
        tag = f"[{i}] {o.get('answer_type')}"
        if not _span_ok(o.get("span"), n_sentences):
            probs.append(f"{tag}: bad span {o.get('span')} (n={n_sentences})")
        cs = o.get("context_span")
        if cs is not None and not _span_ok(cs, n_sentences):
            probs.append(f"{tag}: bad context_span {cs}")
        if blind:
            if not o.get("new"):
                probs.append(f"{tag}: blind passage but new=false")
            continue
        name, new = o.get("answer_type"), o.get("new")
        if not new and name not in types:
            probs.append(f"{tag}: not an approved type and new=false")
        if new and not o.get("why_not_existing"):
            probs.append(f"{tag}: new type without why_not_existing")
        if name == "reply" and cs is None:
            probs.append(f"{tag}: reply without context_span")
        if name == "short fact" and not o.get("period_contrast"):
            probs.append(f"{tag}: short fact without period_contrast")
    return probs
