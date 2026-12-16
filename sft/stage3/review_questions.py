"""Review pilot questions by hand (Stage 3c; plan 3.5). The low/medium comparison is blind.

    python stage3/review_questions.py            # 50 pilot specs, resumable
    python stage3/review_questions.py --n 30     # a different number
    python stage3/review_questions.py --summary  # tallies so far, by effort

For each spec it shows the cell, the metadata to state, the draft question and the span, then
the questions written at medium and at low effort as A and B, in random order (identical
questions are shown once). Rate each in one line:

    g g                 both good
    g m vague opening   A good, B minor flaw, with a note
    b g                 A bad, B good
    g                   when only one question is shown

g = good as is; m = usable with a small flaw; b = wrong (leaks metadata, misses the span,
presupposes the passage, ...). Anything after the ratings is a note.
Commands: :p passage   :s skip   :q quit.

Ratings go to work/3c/review.jsonl, stored by effort (the A/B order is recorded too).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import readline  # noqa: F401
import shutil
import sys
import textwrap
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from common3 import (FIELD_LABELS, W3C, cfg, load_passages, read_jsonl,  # noqa: E402
                     span_text)
from run_questions import REPLIES, load_specs, render_question  # noqa: E402

REVIEW = os.path.join(W3C, "review.jsonl")
EFFORTS = ("medium", "low")
TTY = sys.stdout.isatty()
B, D, R = ("\033[1m", "\033[2m", "\033[0m") if TTY else ("", "", "")


def wrap(text: str, indent: str = "    ") -> str:
    w = min(shutil.get_terminal_size((100, 20)).columns, 110) - 2
    return "\n".join(textwrap.fill(line, w, initial_indent=indent, subsequent_indent=indent)
                     for line in text.split("\n"))


def latest(h: str) -> dict[str, dict[str, dict]]:
    """spec_id -> effort -> latest problem-free pilot reply under prompt h."""
    out: dict[str, dict[str, dict]] = defaultdict(dict)
    for r in read_jsonl(REPLIES):
        if r["chunk"] == 0 and r["prompt_hash"] == h and not r["problems"]:
            out[r["spec_id"]][r["effort"]] = r
    return out


def sample(ids: list[str], specs: dict, n: int, seed: int) -> list[str]:
    """Round-robin over templates, so every template is represented."""
    rng = random.Random(f"review:{seed}")
    by = defaultdict(list)
    for k in sorted(ids):
        by[specs[k]["template"]].append(k)
    for v in by.values():
        rng.shuffle(v)
    out = []
    while len(out) < n and any(by.values()):
        for t in sorted(by):
            if by[t] and len(out) < n:
                out.append(by[t].pop())
    rng.shuffle(out)
    return out


def show(i, n, sp, p, qs) -> None:
    meta = "; ".join(f"{FIELD_LABELS[f]}={v!r}" for f, v in sp["metadata"].items()) or "(none)"
    print(f"\n{B}[{i}/{n}]  {sp['template']} × {sp['answer_type']}{R}  ({sp['response_mode']})")
    print(f"  meta:     {B}{meta}{R}")
    print(f"{D}  source:   {p['meta'].get('title', '')[:70]} ({sp['publication_date']}){R}")
    print(f"  draft:    {sp['proposed_question']}")
    if sp.get("context_span"):
        print("  context:\n" + wrap(span_text(p, sp["context_span"])))
    if sp.get("period_contrast"):
        print(f"  contrast: {sp['period_contrast']}")
    a, b = sp["span"]
    print(f"  span #{a}–{b}:\n" + wrap(span_text(p, sp["span"])))
    for label, r in qs:
        warn = f"  {D}[{'; '.join(r['warnings'])}]{R}" if r["warnings"] else ""
        print(f"\n  {B}{label}:{R}{warn}\n" + wrap(r["final"], indent="     "))


def parse(line: str, k: int) -> tuple[list[str], str] | None:
    toks = line.split()
    if len(toks) < k or any(t not in ("g", "m", "b") for t in toks[:k]):
        return None
    return toks[:k], " ".join(toks[k:])


def summary() -> None:
    rows = read_jsonl(REVIEW)
    t = {e: Counter() for e in EFFORTS}
    for r in rows:
        for e, v in r["ratings"].items():
            t[e][v] += 1
    for e in EFFORTS:
        n = sum(t[e].values())
        if n:
            print(f"{e:>6}: {n} rated; good {t[e]['g']}, minor {t[e]['m']}, bad {t[e]['b']}")
    print(f"{len(rows)} specs reviewed; {sum(1 for r in rows if r['note'])} with notes")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:
        return summary()
    c = cfg()
    h = render_question()[1]
    specs = load_specs()
    rep = latest(h)
    both = [k for k, v in rep.items() if all(e in v for e in EFFORTS)]
    order = sample(both, specs, a.n, c["seed"])
    done = {r["spec_id"] for r in read_jsonl(REVIEW)}
    todo = [k for k in order if k not in done]
    if not todo:
        return summary()
    passages = load_passages({specs[k]["passage_id"] for k in todo})
    print(f"{len(todo)} of {len(order)} to review. Rate A and B: g/m/b each, then an optional "
          f"note. :p passage  :s skip  :q quit")
    for k in todo:
        sp, p = specs[k], passages[specs[k]["passage_id"]]
        rng = random.Random(f"ab:{k}")
        effs = list(EFFORTS)
        rng.shuffle(effs)
        same = rep[k]["medium"]["final"] == rep[k]["low"]["final"]
        shown = [("A=B", rep[k]["medium"])] if same else \
                [(lab, rep[k][e]) for lab, e in zip("AB", effs)]
        show(order.index(k) + 1, len(order), sp, p, shown)
        while True:
            try:
                line = input(f"{D}rate> {R}").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return summary()
            if line == ":q":
                return summary()
            if line == ":s":
                break
            if line == ":p":
                a_, b_ = sp["span"]
                for i, s in enumerate(p["sentences"], 1):
                    print(wrap(f"{'>' if a_ <= i <= b_ else ' '}{i:>2} {s}", indent="  "))
                continue
            got = parse(line, 1 if same else 2)
            if not got:
                print(f"{D}  enter {'one rating' if same else 'two ratings'} (g/m/b), then an "
                      f"optional note{R}")
                continue
            vals, note = got
            ratings = {e: vals[0] for e in EFFORTS} if same else dict(zip(effs, vals))
            os.makedirs(W3C, exist_ok=True)
            with open(REVIEW, "a") as f:
                f.write(json.dumps({"spec_id": k, "prompt_hash": h, "ratings": ratings,
                                    "identical": same, "ab_order": None if same else effs,
                                    "note": note or None,
                                    "reviewed": dt.datetime.now().isoformat(timespec="seconds")},
                                   ensure_ascii=False) + "\n")
            break
    summary()


if __name__ == "__main__":
    main()
