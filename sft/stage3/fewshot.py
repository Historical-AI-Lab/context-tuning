"""Choose few-shot examples for a spec (plan 3.2).

3 examples with the spec's answer type and 3 with its template, drawn with the spec's own seed;
never from the spec's passage; each example used once; plus one no-metadata example when the
spec has no metadata and none of the others does. Thin strata give what they have.
"""
from __future__ import annotations

import random

from common3 import FIELD_LABELS, dict_header


def choose(spec: dict, pool: list[dict], per_type: int = 3, per_template: int = 3) -> list[dict]:
    rng = random.Random(f"fewshot:{spec['seed']}")
    usable = [e for e in pool if e["passage_id"] != spec["passage_id"]]
    chosen: list[dict] = []

    def draw(cands, k):
        cands = [e for e in cands if e not in chosen]
        rng.shuffle(cands)
        chosen.extend(cands[:k])

    draw([e for e in usable if e["answer_type"] == spec["answer_type"]], per_type)
    draw([e for e in usable if e["template"] == spec["template"]], per_template)
    if not spec["metadata"] and all(e["metadata"] for e in chosen):
        # prefer one in the spec's own template (only integrated_present / period_voiced
        # allow no metadata), else any
        empty = [e for e in usable if not e["metadata"]]
        same = [e for e in empty if e["template"] == spec["template"]]
        draw(same or empty, 1)
    return chosen


def render_example(k: int, e: dict) -> str:
    meta = "; ".join(f"{FIELD_LABELS[f]}: {v}" for f, v in e["metadata"].items()) or "(none)"
    head = (f"Example {k}. template: {e['template']}"
            + (f" ({e['header_style']} header)" if e.get("header_style") else "")
            + f"; answer type: {e['answer_type']}; metadata: {meta}")
    q = e["question"]
    if e.get("header_style") == "dict" and q.startswith("{"):
        first, _, rest = q.partition("\n")
        return f"{head}\nheader (added by code): {first}\nquestion: {rest.strip()}"
    return f"{head}\nquestion: {q}"


def render_examples(examples: list[dict]) -> str:
    return "\n\n".join(render_example(k, e) for k, e in enumerate(examples, 1))


__all__ = ["choose", "render_examples", "dict_header"]
