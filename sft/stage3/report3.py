"""Stage 3c report: coverage, cost, checks, length, and the most common four-word openers.

    python stage3/report3.py            # -> work/3c/report.md and work/3c/openers.tsv

Reads work/3c/questions.jsonl (run `run_questions.py assemble` first) and replies.jsonl.

Openers are counted two ways, since the Stage 5 four-word cap was dropped (user, 2026-12-16)
and the list is for inspection only:
  - as written: the first four words of the question, after removing a code-written dict
    header (a prose "Context:" line or a persona line counts as part of the question);
  - after the frame: the first four words after a header or persona line, i.e. of the
    question proper.
openers.tsv holds every opener with its count in both modes, for looking past the top 20.
"""
from __future__ import annotations

import os
import re
import statistics as st
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from common3 import W3C, cfg, read_jsonl  # noqa: E402
from run_questions import QUESTIONS, REPLIES, cost, load_specs  # noqa: E402

REPORT = os.path.join(W3C, "report.md")
OPENERS = os.path.join(W3C, "openers.tsv")
TOP = 20
TWO = re.compile(r", and (how|what|why|which|who|whom|where|when|whether|does|do|did|is|are|"
                 r"was|were|can|should|must|has|have|for)\b")


def strip_dict(q: str) -> str:
    return q.split("\n", 1)[1] if q.startswith("{") and "\n" in q else q


def after_frame(q: str) -> str:
    q = strip_dict(q)
    lines = q.split("\n")
    if len(lines) > 1 and (lines[0].lower().startswith("context:") or lines[0].startswith("You ")):
        return " ".join(lines[1:])
    return q


def opener(text: str) -> str:
    return " ".join(text.split()[:4])


def main():
    c = cfg()
    specs = load_specs()
    qs = read_jsonl(QUESTIONS)
    reps = read_jsonl(REPLIES)
    if not qs:
        sys.exit("no questions.jsonl: run stage3/run_questions.py assemble first")
    n = len(qs)
    src = Counter(q["source"] for q in qs)
    written = Counter(opener(strip_dict(q["question"])) for q in qs)
    framed = Counter(opener(after_frame(q["question"])) for q in qs)

    with open(OPENERS, "w") as f:
        f.write("opener\tas_written\tafter_frame\n")
        for o in sorted(set(written) | set(framed), key=lambda o: -(written[o] + framed[o])):
            f.write(f"{o}\t{written[o]}\t{framed[o]}\n")

    nonreply = [q for q in qs if specs[q["spec_id"]]["answer_type"] != "reply"]
    words = [len(after_frame(q["question"]).split()) for q in nonreply]
    by_tpl = Counter(specs[q["spec_id"]]["template"] for q in qs)
    probs = Counter(p.split(":")[0] for r in reps for p in r["problems"])
    warned = sum(bool(q.get("warnings")) for q in qs)
    final_fail = 10000 - n

    L = ["# Stage 3c report", "",
         f"{n:,} questions: {src['3c'] + src['3c-accepted']:,} written by the model (of them "
         f"{src['3c-accepted']} accepted by the user despite a failed check), {src['3a']:,} "
         f"hand-written in 3a (D1). Specs without a question: {final_fail:,} (excluded passages, or two failed "
         f"attempts).", "",
         f"Cost of all 3c batches, pilots included: ${cost(reps, c):.2f}.", "",
         f"Problems across all attempts: {dict(probs) or 'none'}. Questions kept with a warning: "
         f"{warned:,}.", "",
         f"Length (non-reply, after any header or persona line): median {st.median(words)} words; "
         f"{sum(w > 36 for w in words):,} over 36; two-part "
         f"{sum(bool(TWO.search(after_frame(q['question']))) for q in nonreply):,} of "
         f"{len(nonreply):,}.", "",
         "Templates: " + ", ".join(f"{t} {k:,}" for t, k in by_tpl.most_common()), ""]
    for title, cnt, note in (
            ("as written", written, "first four words, dict headers removed; prose headers and "
             "persona lines included"),
            ("after the frame", framed, "first four words after any header or persona line")):
        L += [f"## Top {TOP} openers, {title}", "", f"({note}; {len(cnt):,} distinct)", "",
              "| # | opener | n | share |", "|---|---|---|---|"]
        L += [f"| {i} | {o} | {k:,} | {k / n:.1%} |"
              for i, (o, k) in enumerate(cnt.most_common(TOP), 1)]
        L.append("")
    L.append(f"Every opener with both counts: `{os.path.relpath(OPENERS, os.path.dirname(W3C))}`.")
    with open(REPORT, "w") as f:
        f.write("\n".join(L) + "\n")
    print(f"{REPORT}, {OPENERS}")


if __name__ == "__main__":
    main()
