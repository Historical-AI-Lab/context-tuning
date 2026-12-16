"""Stage 3a: hand-write few-shot questions, one or more per (template x answer type) cell.

    python stage3/write_examples.py              # work through cells that have no question yet
    python stage3/write_examples.py --status     # table of cells, spec counts, questions written
    python stage3/write_examples.py --cell 12    # revisit a cell (by number, or "persona:verse")
    python stage3/write_examples.py --all        # step through every cell, even finished ones

For each cell it shows the sampled spec from work/2/cells.jsonl: the metadata the question may
state, the answer type, the proposed question and the answer span, plus how many of the 10,000
specs fall in the cell (so you know where several varied examples will pay off).

Entering questions
  Type a question. It may run over several lines (header templates need a header line and a
  question line). A blank line ends that question. A blank line before anything is typed ends
  the cell. Commands, typed at the start of a question:
    :p   show the whole passage          :n   swap to another spec from this cell
    :u   drop the last question entered  :s   skip this cell
    :q   save this cell and quit
    :x   exclude this passage from the whole pipeline (e.g. a misdated reprint), then
         swap to another spec; an optional reason may follow (":x really 1973")
  Questions entered after :n are recorded against the new spec and its metadata.
  Excluded passages go to work/3a/excluded_passages.jsonl at once; 3c drops their specs.

Header templates (D2): each spec is assigned one of two header styles by its seed.
  prose  write the header yourself, starting "Context:" (e.g. "Context: an 1872 treatise.")
  dict   the header {date: 1870s, genre: treatise} is added for you; type only the question
         (start your entry with "{" to write the header yourself instead)

Questions go to work/3a/examples.jsonl when each cell is finished (append-only; re-running
resumes). Plan: sft/stage3-plan.md, Part 1.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import random
import readline  # noqa: F401  (line editing in input())
import shutil
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage1b"))

from common1b import PASSAGES, WORK, check_frozen  # noqa: E402

W2 = os.path.join(WORK, "2")
W3A = os.path.join(WORK, "3a")
EXAMPLES = os.path.join(W3A, "examples.jsonl")
EXCLUDED = os.path.join(W3A, "excluded_passages.jsonl")

TEMPLATE_GLOSS = {
    "integrated_present": "present-tense question, metadata woven into it",
    "header_past": "context header, then a past-tense question",
    "header_present": "context header, then a present-tense question/imperative",
    "persona": "'You are a ...' persona built from the metadata, then the question",
    "period_voiced": "asked as someone at the time would ask it (no date)",
    "source_attributed": "'How would an 1872 medical treatise ...'",
}

# Shared with 3c, which must assign the same header style to each spec.
from common3 import dict_header, header_style  # noqa: E402,F401


# ANSI, dropped when not writing to a terminal
TTY = sys.stdout.isatty()
B, D, R = ("\033[1m", "\033[2m", "\033[0m") if TTY else ("", "", "")


def suggest(n: int) -> int:
    """Rough number of varied examples worth writing for a cell holding n of 10,000 specs."""
    return 1 if n < 60 else 2 if n < 200 else 3 if n < 450 else 4


def load_jsonl(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def load_passages(ids: set[str]) -> dict[str, dict]:
    check_frozen()
    out = {}
    with open(PASSAGES) as f:
        for line in f:
            r = json.loads(line)
            if r["passage_id"] in ids:
                out[r["passage_id"]] = r
    return out


def span_text(p: dict, span) -> str:
    a, b = span
    return " ".join(p["sentences"][a - 1:b])


def wrap(text: str, indent: str = "    ") -> str:
    w = min(shutil.get_terminal_size((100, 20)).columns, 110) - 2
    return textwrap.fill(text, w, initial_indent=indent, subsequent_indent=indent)


def fmt_meta(meta: dict) -> str:
    return "  ".join(f"{k}={v!r}" for k, v in meta.items()) if meta else "(none)"


def show(i: int, n_cells: int, sp: dict, p: dict, count: int, done: int, alt: int) -> None:
    t, at = sp["cell"]
    print(f"\n{B}[{i + 1}/{n_cells}]  {t} × {at}{R}  ({sp['response_mode']})   "
          f"{count} specs ({count / 100:.1f}%) → suggest {suggest(count)}"
          + (f"   {done} written" if done else "") + (f"   {D}alt spec {alt}{R}" if alt else ""))
    print(f"{D}  {TEMPLATE_GLOSS[t]}{R}")
    print(f"  meta:     {B}{fmt_meta(sp['metadata'])}{R}")
    ry = sp["referent_year"]
    src = f"{p['meta'].get('title', '')[:70]} ({sp['publication_date']}" + \
          (f"; voice {ry})" if ry != sp["publication_date"] else ")")
    print(f"{D}  source:   {src}{R}")
    hs = header_style(sp)
    if hs == "prose":
        print(f"  header:   {B}prose{R} — begin your question with a line \"Context: ...\"")
    elif hs == "dict":
        print(f"  header:   {B}{dict_header(sp['metadata'])}{R}  (added for you; type the question)")
    print(f"  proposed: {sp['proposed_question']}")
    if sp.get("context_span"):
        a, b = sp["context_span"]
        print(f"  context #{a}–{b}:")
        print(wrap(span_text(p, sp["context_span"])))
    if sp.get("period_contrast"):
        print(f"  contrast: {sp['period_contrast']}")
    a, b = sp["span"]
    print(f"  span #{a}–{b}:")
    print(wrap(span_text(p, sp["span"])))


def show_passage(p: dict, sp: dict) -> None:
    a, b = sp["span"]
    for k, s in enumerate(p["sentences"], 1):
        mark = ">" if a <= k <= b else " "
        print(wrap(f"{mark}{k:>2} {s}", indent="  "))


def read_question() -> str | None:
    """Lines until a blank line. Returns '' if the first line is blank, None on EOF."""
    lines = []
    while True:
        try:
            line = input(f"{D}{'q> ' if not lines else '.. '}{R}")
        except EOFError:
            return None if not lines else "\n".join(lines)
        if not line.strip():
            return "\n".join(lines)
        lines.append(line.rstrip())
        first = line.strip()
        if len(lines) == 1 and first.startswith(":") and (len(first) == 2 or first.startswith(":x ")):
            return first


def cell_pool(cell_spec: dict, specs: list[dict]) -> list[dict]:
    """The cell's sampled spec first, then the cell's other specs in a fixed random order."""
    others = [s for s in specs if s["template"] == cell_spec["cell"][0]
              and s["answer_type"] == cell_spec["cell"][1] and s["spec_id"] != cell_spec["spec_id"]]
    random.Random(cell_spec["seed"]).shuffle(others)
    return [cell_spec] + [dict(s, cell=cell_spec["cell"]) for s in others]


def record(sp: dict, q: str, alt: int) -> dict:
    t, at = sp["cell"]
    hs = header_style(sp)
    if hs == "dict" and not q.lstrip().startswith("{"):
        q = dict_header(sp["metadata"]) + "\n" + q
    return {"template": t, "answer_type": at, "response_mode": sp["response_mode"],
            "question": q, "header_style": hs, "metadata": sp["metadata"], "date_phrasing": sp["date_phrasing"],
            "spec_id": sp["spec_id"], "passage_id": sp["passage_id"], "span": sp["span"],
            "alt_spec": alt > 0, "source": "3a",
            "written": dt.datetime.now().isoformat(timespec="seconds")}


def run_cell(i, n_cells, cell_spec, specs, passages, counts, done) -> str:
    """Returns 'next', 'skip' or 'quit'. Writes the cell's questions on leaving it."""
    pool = cell_pool(cell_spec, specs)
    alt, out = 0, []
    key = tuple(cell_spec["cell"])
    excluded = {r["passage_id"] for r in load_jsonl(EXCLUDED)}

    def next_alt(k):
        for step in range(1, len(pool) + 1):
            j = (k + step) % len(pool)
            if pool[j]["passage_id"] not in excluded:
                return j
        return None

    if pool[0]["passage_id"] in excluded:
        alt = next_alt(0)
        if alt is None:
            print(f"{D}  every spec in {key} is from an excluded passage; skipping{R}")
            return "skip"

    def p_of(sp):
        if sp["passage_id"] not in passages:
            passages.update(load_passages({sp["passage_id"]}))
        return passages[sp["passage_id"]]

    show(i, n_cells, pool[alt], p_of(pool[alt]), counts[key], done, alt)
    status = "next"
    while True:
        try:
            q = read_question()
        except KeyboardInterrupt:
            print()
            q = ":q"
        if q is None or q == ":q":
            status = "quit"
            break
        if q == "":
            break
        if q == ":s":
            status = "skip"
            break
        if q == ":p":
            show_passage(p_of(pool[alt]), pool[alt])
            continue
        if q == ":u":
            print(f"{D}  dropped: {out.pop()['question']!r}{R}" if out else f"{D}  nothing to drop{R}")
            continue
        if q == ":x" or q.startswith(":x "):
            sp = pool[alt]
            excluded.add(sp["passage_id"])
            os.makedirs(W3A, exist_ok=True)
            with open(EXCLUDED, "a") as f:
                f.write(json.dumps({"passage_id": sp["passage_id"], "barcode": sp["barcode"],
                                    "spec_id": sp["spec_id"], "reason": q[2:].strip() or None,
                                    "flagged": dt.datetime.now().isoformat(timespec="seconds")},
                                   ensure_ascii=False) + "\n")
            kept = [r for r in out if r["passage_id"] != sp["passage_id"]]
            if len(kept) < len(out):
                print(f"{D}  dropped {len(out) - len(kept)} question(s) written on this passage{R}")
            out = kept
            print(f"{D}  excluded passage {sp['passage_id']}{R}")
            q = ":n"
        if q == ":n":
            nxt = next_alt(alt)
            if nxt is None:
                print(f"{D}  no other usable spec in this cell{R}")
                if pool[alt]["passage_id"] in excluded:
                    break
                continue
            alt = nxt
            show(i, n_cells, pool[alt], p_of(pool[alt]), counts[key], done + len(out), alt)
            continue
        if q.startswith(":") and len(q) == 2:
            print(f"{D}  commands: :p passage  :n other spec  :u undo  :x exclude passage  :s skip  :q quit{R}")
            continue
        if header_style(pool[alt]) == "prose" and not q.lstrip().lower().startswith("context:"):
            print(f"{D}  not saved: this spec's header is prose; start with a \"Context:\" line{R}")
            continue
        out.append(record(pool[alt], q, alt))
        if out[-1]["header_style"] == "dict":
            print(f"{D}  {out[-1]['question'].splitlines()[0]}{R}")
        print(f"{D}  saved {len(out)} ({done + len(out)} in cell){R}")
    if out:
        os.makedirs(W3A, exist_ok=True)
        with open(EXAMPLES, "a") as f:
            for r in out:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return status


def status_table(cells, counts, written) -> None:
    print(f"{'#':>3}  {'template':<19}{'answer type':<22}{'specs':>6}{'sugg':>5}{'done':>5}")
    for i, c in enumerate(cells):
        k = tuple(c["cell"])
        print(f"{i + 1:>3}  {k[0]:<19}{k[1]:<22}{counts[k]:>6}{suggest(counts[k]):>5}"
              f"{written[k] or '':>5}")
    n_done = sum(1 for c in cells if written[tuple(c['cell'])])
    print(f"\n{n_done}/{len(cells)} cells have questions; {sum(written.values())} questions; "
          f"{sum(1 for r in load_jsonl(EXAMPLES) if not r['metadata'])} with no metadata.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--cell", help="cell number (from --status) or template:answer_type")
    ap.add_argument("--all", action="store_true", help="include cells that already have questions")
    a = ap.parse_args()

    cells = load_jsonl(os.path.join(W2, "cells.jsonl"))
    specs = load_jsonl(os.path.join(W2, "specs.jsonl"))
    counts = collections.Counter((s["template"], s["answer_type"]) for s in specs)
    written = collections.Counter((r["template"], r["answer_type"]) for r in load_jsonl(EXAMPLES))

    if a.status:
        return status_table(cells, counts, written)

    if a.cell:
        if a.cell.isdigit():
            todo = [int(a.cell) - 1]
        else:
            t, _, at = a.cell.partition(":")
            todo = [i for i, c in enumerate(cells) if c["cell"] == [t, at]]
        if not todo or not 0 <= todo[0] < len(cells):
            sys.exit(f"no such cell: {a.cell}")
    else:
        todo = [i for i, c in enumerate(cells) if a.all or not written[tuple(c["cell"])]]
    if not todo:
        return print("Every cell has at least one question. Use --cell N or --all to add more.")

    print(f"{len(todo)} cells to go. Blank line ends a question; blank line at q> ends the cell. "
          f":p passage  :n other spec  :u undo  :x exclude  :s skip  :q quit")
    passages = load_passages({cells[i]["passage_id"] for i in todo})
    for i in todo:
        st = run_cell(i, len(cells), cells[i], specs, passages, counts, written[tuple(cells[i]["cell"])])
        if st == "quit":
            break
    n = len(load_jsonl(EXAMPLES))
    print(f"\n{n} questions in {EXAMPLES}")


if __name__ == "__main__":
    main()
