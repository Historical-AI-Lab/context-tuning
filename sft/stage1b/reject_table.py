"""Recompute the digit / capitals reject table on the tagged discovery passages, with running
heads stripped as 1b will strip them (plan 1.5).

    python stage1b/reject_table.py        # -> work/1b/reject_table.md

Uses the latest reply per passage in work/1a/proposals.jsonl. Heads are stripped from the
passage text alone (rules B and C, and A within the passage), so this slightly understates
what 1b removes. Blind passages are shown separately: production sends none.
"""
from __future__ import annotations

import json
import os

from common1b import W1A_PASSAGES, W1A_PROPOSALS, W1B, cfg
from heads import strip_heads
from window import clean, features

DIGITS = [0.03, 0.04, 0.05, 0.06, 0.08, 0.10]
CAPS = [0.10, 0.12, 0.15, 0.18, 0.20, 0.25]


def rows(hc: dict) -> list[dict]:
    ps = {p["passage_id"]: p for p in map(json.loads, open(W1A_PASSAGES))}
    latest = {}
    for line in open(W1A_PROPOSALS):
        r = json.loads(line)
        latest[r["passage_id"]] = r
    out = []
    for pid, r in latest.items():
        if r["response"] is None:
            continue
        text = " ".join(ps[pid]["sentences"])
        stripped, _ = strip_heads([text], hc["min_recur"], hc["min_letters"],
                                  tuple(hc["rules"]))
        f0, f1 = features(text), features(clean(stripped[0]))
        opps = r["response"]["opportunities"]
        out.append({"pid": pid, "blind": r["blind"], "n": len(opps),
                    "strong": sum(o["fit"] == "strong" for o in opps),
                    "digits_raw": f0["digit_density"], "caps_raw": f0["caps_share"],
                    "digits": f1["digit_density"], "caps": f1["caps_share"]})
    return out


def table(rs: list[dict], key: str, thresholds: list[float]) -> list[str]:
    nb = [r for r in rs if not r["blind"]]
    lines = [f"| {key} > | flagged | empty | empty, not blind | strong opportunities lost |",
             "|---|---|---|---|---|"]
    for t in thresholds:
        sel = [r for r in rs if r[key] > t]
        lines.append(f"| {t} | {len(sel)} | {sum(r['n'] == 0 for r in sel)} | "
                     f"{sum(r['n'] == 0 for r in sel if not r['blind'])} of "
                     f"{sum(r['n'] == 0 for r in nb)} | {sum(r['strong'] for r in sel)} |")
    return lines


def main():
    c = cfg()
    rs = rows(c["heads"])
    fc = c["passages"]["flags"]
    d, k = fc["max_digit_density"], fc["max_caps_share"]
    changed = sum(r["digits"] != r["digits_raw"] or r["caps"] != r["caps_raw"] for r in rs)
    both = [r for r in rs if r["digits"] > d or r["caps"] > k]
    caps_only = [r for r in rs if r["caps"] > k and r["digits"] <= d]
    md = ["# Reject rules on tagged discovery passages, heads stripped\n",
          f"{len(rs)} passages with a reply; {sum(r['n'] == 0 for r in rs)} empty "
          f"({sum(r['n'] == 0 and r['blind'] for r in rs)} of them blind). Head stripping "
          f"changed the features of {changed} passages.\n",
          "## Digit density\n", *table(rs, "digits", DIGITS),
          "\n## Capitals share\n", *table(rs, "caps", CAPS),
          f"\n## Configured rules (digits > {d}, caps > {k})\n",
          f"- Rejected: {len(both)}, of which empty {sum(r['n'] == 0 for r in both)}; "
          f"strong opportunities lost {sum(r['strong'] for r in both)}.",
          f"- Rejected by caps alone: {len(caps_only)} "
          f"({', '.join(r['pid'] for r in caps_only) or 'none'}).",
          f"- Empty, not blind, and not rejected: "
          f"{', '.join(r['pid'] for r in rs if r['n'] == 0 and not r['blind'] and r not in both)}."]
    os.makedirs(W1B, exist_ok=True)
    out = os.path.join(W1B, "reject_table.md")
    with open(out, "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
