"""Write a labelling sheet of running-head removals, to set the head rules (plan 1.4).

    python stage1b/audit_heads.py                   # whole discovery books (needs PRO-G40)
    python stage1b/audit_heads.py --from-passages   # discovery passages only (no drive)

Volume mode applies all three rules to the 1,000 discovery books, as 1b will. Passage mode
works on the 1,985 discovery passages, so rule A (recurrence) only sees repeats inside one
passage and is much weaker; rules B and C behave as in production.

Output: work/1b/heads_audit.csv (up to --per-rule removals per rule, at random), with an
empty `correct` column for the user to fill with y / n, and work/1b/heads_audit.md with
counts and the same rows for reading.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from collections import Counter

import pandas as pd

from common1b import ROOT, W1A_BOOKS, W1A_PASSAGES, W1B, cfg

sys.path.insert(0, os.path.join(ROOT, "getET"))
from heads import strip_heads  # noqa: E402
from window import features  # noqa: E402


def mark(r: dict) -> str:
    """Context with the removed string bracketed where it actually was."""
    c, o = r["context"], r["offset"]
    raw = c[o:].lstrip()
    o += len(c[o:]) - len(raw)
    return f"{c[:o]}**[{c[o:o + len(r['text'])]}]**{c[o + len(r['text']):]}"


def from_passages(hc: dict) -> tuple[list[dict], int]:
    rows, n = [], 0
    for line in open(W1A_PASSAGES):
        p = json.loads(line)
        n += 1
        _, rem = strip_heads([" ".join(p["sentences"])], hc["min_recur"], hc["min_letters"],
                             tuple(hc["rules"]))
        rows += [dict(r, source=p["passage_id"]) for r in rem]
    return rows, n


def from_volumes(c: dict) -> tuple[list[dict], int]:
    from print_text import parse_paragraphs
    from idi import iter_volumes
    pc, hc = c["passages"], c["heads"]
    bcs = list(pd.read_csv(W1A_BOOKS, dtype={"barcode": str}).barcode)
    rows, n = [], 0
    for bc, html, _ in iter_volumes(pc["idi_root"], bcs):
        n += 1
        paras = [p for p in parse_paragraphs(html)
                 if p["text"] and not p["in_aside"] and p["lang"] in set(pc["languages"])]
        _, rem = strip_heads([" ".join(p["text"].split()) for p in paras], hc["min_recur"],
                             hc["min_letters"], tuple(hc["rules"]))
        rows += [dict(r, source=bc) for r in rem]
    return rows, n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--from-passages", action="store_true")
    ap.add_argument("--per-rule", type=int, default=60)
    a = ap.parse_args()
    c = cfg()
    rows, n = from_passages(c["heads"]) if a.from_passages else from_volumes(c)
    mode = "passages" if a.from_passages else "volumes"
    counts = Counter(r["rule"] for r in rows)
    rng = random.Random(c["seed"])
    sample = []
    # Sample only removals in low-digit context: tables and accounts are rejected by the digit
    # rule anyway, so what matters is precision where a passage can survive.
    for r in rows:
        ctx = r["context"].replace(r["text"], "", 1)
        r["low_digit"] = features(ctx)["digit_density"] <= c["passages"]["flags"]["max_digit_density"]
    low = Counter(r["rule"] for r in rows if r["low_digit"])
    for rule in sorted(counts):
        rr = [r for r in rows if r["rule"] == rule and r["low_digit"]]
        sample += rng.sample(rr, min(a.per_rule, len(rr)))
    df = pd.DataFrame([{"source": r["source"], "rule": r["rule"], "removed": r["text"],
                        "context": mark(r), "correct": ""} for r in sample])
    os.makedirs(W1B, exist_ok=True)
    csv = os.path.join(W1B, f"heads_audit_{mode}.csv")
    df.to_csv(csv, index=False)
    md = [f"# Running-head removals ({mode} mode)\n",
          f"{n} {mode}; {len(rows)} removals: " +
          ", ".join(f"rule {k} {v}" for k, v in sorted(counts.items())) + ". In low-digit "
          "context (where a passage can pass the digit rule): " +
          ", ".join(f"rule {k} {v}" for k, v in sorted(low.items())) + ". The sample is drawn "
          "from those.\n",
          f"Label the `correct` column of `{os.path.basename(csv)}` y or n. Target: at "
          f"least 95% y per rule (plan 1.4).\n"]
    for rule in sorted(counts):
        md.append(f"\n## Rule {rule}\n")
        for r in df[df.rule == rule].itertuples():
            md.append(f"- `{r.source}`: …{r.context}…")
    with open(os.path.join(W1B, f"heads_audit_{mode}.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"{n} {mode}, {len(rows)} removals {dict(counts)}; {len(df)} sampled -> {csv}")


if __name__ == "__main__":
    main()
