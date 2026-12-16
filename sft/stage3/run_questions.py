"""Write questions from specs through the Message Batches API (Stage 3c).

    python stage3/run_questions.py show <spec_id>          # print one request
    python stage3/run_questions.py dry-run --chunk 0       # cost estimate
    python stage3/run_questions.py submit --chunk 0        # then status / collect
    python stage3/run_questions.py status --chunk 0
    python stage3/run_questions.py collect --chunk 0
    python stage3/run_questions.py submit --chunk 0        # again: resends problems once
    python stage3/run_questions.py submit --chunk 0 --effort low   # D4 comparison run
    python stage3/run_questions.py assemble                # -> work/3c/questions.jsonl

Chunks (work/3c/chunks.csv, drawn once and kept):
  0   the pilot: one spec from each template x answer type cell, plus no-metadata specs
  1   the next 900, so that chunks 0-1 are the first 1,000 (then a cost check)
  2+  2,000 each
Specs whose 3a question was written on them (D1) and specs from excluded passages are left out.

One spec per request. The system prompt (question-codebook.md, codebook/render.py:
render_question) is cached for 1 hour; the user message carries the few-shot examples, the spec
and the passage. Replies are checked by checks3.check(); a reply with problems is resent once on
the next submit. Everything is appended to work/3c/replies.jsonl, stamped with prompt hash and
effort, so runs at different efforts sit side by side.

Credentials: the SDK finds them itself. This script never reads or stores a key.
Plan: sft/stage3-plan.md, Part 3.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from collections import Counter

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "codebook"))

from common3 import (EXAMPLES, FIELD_LABELS, SPECS, W3C, cfg, dict_header,  # noqa: E402
                     examples_by_spec, excluded_passages, header_style, load_passages,
                     read_jsonl, span_text)
from checks3 import check  # noqa: E402
from fewshot import choose, render_examples  # noqa: E402
from render import render_question  # noqa: E402

REPLIES = os.path.join(W3C, "replies.jsonl")
RUNS = os.path.join(W3C, "runs.jsonl")
CHUNKS = os.path.join(W3C, "chunks.csv")
QUESTIONS = os.path.join(W3C, "questions.jsonl")
# Replies the user accepted despite a failed check (e.g. a subject date flagged as dating the
# source): {"spec_id", "reason", "accepted"}; assemble uses the latest reply for each.
ACCEPTED = os.path.join(W3C, "accepted.jsonl")
CHARS_PER_TOKEN = 3.3
EST_OUTPUT_TOKENS = 1200

SCHEMA = {"type": "object", "properties": {"question": {"type": "string"}},
          "required": ["question"], "additionalProperties": False}


# --------------------------------------------------------------------------- inputs

def load_specs() -> dict[str, dict]:
    return {s["spec_id"]: s for s in read_jsonl(SPECS)}


def load_pool() -> list[dict]:
    """3a examples, each with a stable id."""
    return [dict(r, ex_id=f"3a:{n}") for n, r in enumerate(read_jsonl(EXAMPLES), 1)]


def eligible(specs: dict[str, dict]) -> list[str]:
    used, excl = examples_by_spec(), excluded_passages()
    return sorted(k for k, s in specs.items() if k not in used and s["passage_id"] not in excl)


def draw_chunks(specs: dict[str, dict], c: dict) -> pd.DataFrame:
    if os.path.exists(CHUNKS):
        return pd.read_csv(CHUNKS)
    rng = random.Random(c["seed"])
    ids = eligible(specs)
    by_cell: dict[tuple, list[str]] = {}
    for k in ids:
        by_cell.setdefault((specs[k]["template"], specs[k]["answer_type"]), []).append(k)
    pilot = [rng.choice(by_cell[cell]) for cell in sorted(by_cell)]
    empty = [k for k in ids if not specs[k]["metadata"] and k not in pilot]
    pilot += rng.sample(empty, max(c["chunks"]["pilot"] - len(pilot), 0))
    rest = [k for k in ids if k not in set(pilot)]
    rng.shuffle(rest)
    first, size = c["chunks"]["first"], c["chunks"]["size"]
    rows = [(k, 0) for k in pilot] + [(k, 1) for k in rest[:first]]
    rows += [(k, 2 + i // size) for i, k in enumerate(rest[first:])]
    df = pd.DataFrame(rows, columns=["spec_id", "chunk"])
    os.makedirs(W3C, exist_ok=True)
    df.to_csv(CHUNKS, index=False)
    return df


def chunk_ids(specs, c, chunk) -> list[str]:
    ch = draw_chunks(specs, c)
    return list(ch[ch.chunk == chunk].spec_id)


# --------------------------------------------------------------------------- the request

def render_passage(p: dict, span) -> str:
    a, b = span
    breaks = set(p["para_breaks"])
    paras, cur = [], []
    for i, s in enumerate(p["sentences"]):
        k = i + 1
        if i in breaks and cur:
            paras.append(" ".join(cur))
            cur = []
        s = f"#{k} {s}"
        if k == a:
            s = "[span begins] " + s
        if k == b:
            s = s + " [span ends]"
        cur.append(s)
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(paras)


def render_spec(sp: dict, p: dict) -> str:
    meta = sp["metadata"]
    lines = [f"answer_type: {sp['answer_type']}",
             f"response_mode: {sp['response_mode']}",
             f"template: {sp['template']}"]
    hs = header_style(sp)
    if hs == "prose":
        lines.append("header_style: prose (write the 'Context:' line yourself, then a newline, "
                     "then the question)")
    elif hs == "dict":
        lines.append(f"header_style: dict (code places the header {dict_header(meta)} above "
                     "your question; write only the question)")
    lines.append("metadata to state: " + ("; ".join(f"{FIELD_LABELS[f]}: {v}"
                                                     for f, v in meta.items())
                                           or "(none: state nothing about the source)"))
    lines.append(f"background, not to be stated unless date is in the metadata list: "
                 f"published {sp['publication_date']}; referent date {sp['referent_date']}")
    lines.append(f"draft question: {sp['proposed_question']}")
    a, b = sp["span"]
    lines.append(f"span: #{a}-{b}")
    lines.append(f"span text: {span_text(p, sp['span'])}")
    if sp.get("context_span"):
        ca, cb = sp["context_span"]
        lines.append(f"context_span: #{ca}-{cb}")
        lines.append(f"context text: {span_text(p, sp['context_span'])}")
    if sp.get("period_contrast"):
        lines.append(f"period_contrast: {sp['period_contrast']}")
    return "\n".join(lines)


def render_user(sp: dict, p: dict, examples: list[dict]) -> str:
    return ("EXAMPLES (questions written for other passages)\n\n" + render_examples(examples)
            + "\n\nSPEC\n\n" + render_spec(sp, p)
            + "\n\nPASSAGE\n\n" + render_passage(p, sp["span"]) + "\n")


def build_params(sp, p, examples, c, system, effort) -> dict:
    api = c["api"]
    return {
        "model": api["model"],
        "max_tokens": api["max_tokens"],
        "system": [{"type": "text", "text": system[0],
                    "cache_control": {"type": "ephemeral", "ttl": api["cache_ttl"]}}],
        "messages": [{"role": "user", "content": render_user(sp, p, examples)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort,
                          "format": {"type": "json_schema", "schema": SCHEMA}},
    }


def requests_for(ids, specs, c, system, effort):
    pool = load_pool()
    passages = load_passages({specs[k]["passage_id"] for k in ids})
    fs = c["fewshot"]
    out = []
    for k in ids:
        sp = specs[k]
        ex = choose(sp, pool, fs["per_type"], fs["per_template"])
        out.append((k, [e["ex_id"] for e in ex],
                    build_params(sp, passages[sp["passage_id"]], ex, c, system, effort)))
    return out


# --------------------------------------------------------------------------- bookkeeping

def attempts(h: str, effort: str) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in read_jsonl(REPLIES):
        if r["prompt_hash"] == h and r["effort"] == effort:
            out.setdefault(r["spec_id"], []).append(r)
    return out


def pending(ids, att) -> list[str]:
    def todo(k):
        a = att.get(k, [])
        return not a or (len(a) < 2 and bool(a[-1]["problems"]))
    return [k for k in ids if todo(k)]


def cost(rows: list[dict], c: dict) -> float:
    pr, disc = c["api"]["price"], c["api"]["batch_discount"]
    tot = 0.0
    for r in rows:
        u = r.get("usage")
        if u:
            tot += (u["input_tokens"] * pr["input"] + u["output_tokens"] * pr["output"]
                    + u["cache_read_input_tokens"] * pr["cache_read"]
                    + u["cache_creation_input_tokens"] * pr["cache_write_1h"])
    return tot * disc / 1e6


# --------------------------------------------------------------------------- commands

def cmd_show(a, c):
    specs = load_specs()
    (_, ex_ids, params), = requests_for([a.spec_id], specs, c, render_question(), a.effort)
    params["system"][0]["text"] = f"<{len(params['system'][0]['text']):,} chars: " \
                                  f"codebook/rendered/system_question_*.md>"
    print(json.dumps({k: v for k, v in params.items() if k != "messages"}, indent=1))
    print(f"few-shot: {ex_ids}\n")
    print(params["messages"][0]["content"])


def cmd_dry_run(a, c):
    specs = load_specs()
    system = render_question()
    ids = pending(chunk_ids(specs, c, a.chunk), attempts(system[1], a.effort))
    pr, disc = c["api"]["price"], c["api"]["batch_discount"]
    measured = [r["usage"]["output_tokens"] for r in read_jsonl(REPLIES)
                if r.get("usage") and r["effort"] == a.effort]
    out_tok = sum(measured) / len(measured) if measured else EST_OUTPUT_TOKENS
    sys_tok = len(system[0]) / CHARS_PER_TOKEN
    reqs = requests_for(ids, specs, c, system, a.effort)
    n = len(reqs)
    user_tok = sum(len(p["messages"][0]["content"]) for _, _, p in reqs) / CHARS_PER_TOKEN
    rest = user_tok * pr["input"] + n * out_tok * pr["output"]
    lo = (sys_tok * pr["cache_write_1h"] + max(n - 1, 0) * sys_tok * pr["cache_read"] + rest) \
        * disc / 1e6
    hi = (n * sys_tok * pr["input"] + rest) * disc / 1e6
    print(f"chunk {a.chunk}, effort {a.effort}: {n} pending of "
          f"{len(chunk_ids(specs, c, a.chunk))}; prompt {system[1]} ~{sys_tok:,.0f} tokens; "
          f"user ~{user_tok / max(n, 1):,.0f} tokens; output ~{out_tok:,.0f} tokens/request"
          + ("" if measured else " (guess)"))
    print(f"  est. cost ${lo:.2f} (cache hits) to ${hi:.2f} (no cache hits)")


def cmd_submit(a, c):
    import anthropic
    specs = load_specs()
    system = render_question()
    ids = pending(chunk_ids(specs, c, a.chunk), attempts(system[1], a.effort))
    if not ids:
        sys.exit(f"chunk {a.chunk} ({a.effort}): nothing pending")
    open_runs = [r for r in read_jsonl(RUNS) if r["chunk"] == a.chunk
                 and r["effort"] == a.effort and not r.get("collected")]
    if open_runs:
        sys.exit(f"chunk {a.chunk} ({a.effort}): run {open_runs[-1]['batch_id']} not collected")
    reqs = requests_for(ids, specs, c, system, a.effort)
    fewshot = {k: ex for k, ex, _ in reqs}
    mb = anthropic.Anthropic().messages.batches.create(
        requests=[{"custom_id": k.replace(":", "__"), "params": p} for k, _, p in reqs])
    rec = {"chunk": a.chunk, "batch_id": mb.id, "n": len(reqs), "submitted": time.time(),
           "prompt_hash": system[1], "model": c["api"]["model"], "effort": a.effort,
           "fewshot": fewshot, "collected": False}
    os.makedirs(W3C, exist_ok=True)
    with open(RUNS, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"chunk {a.chunk} ({a.effort}): submitted {len(reqs)} requests as {mb.id}")


def _latest_run(a) -> dict:
    runs = [r for r in read_jsonl(RUNS) if r["chunk"] == a.chunk and r["effort"] == a.effort]
    if not runs:
        sys.exit(f"chunk {a.chunk} ({a.effort}): never submitted")
    return runs[-1]


def cmd_status(a, c):
    import anthropic
    run = _latest_run(a)
    mb = anthropic.Anthropic().messages.batches.retrieve(run["batch_id"])
    rc = mb.request_counts
    print(f"{run['batch_id']}: {mb.processing_status}; processing {rc.processing}, "
          f"succeeded {rc.succeeded}, errored {rc.errored}, expired {rc.expired}")


def cmd_collect(a, c):
    import anthropic
    run = _latest_run(a)
    if run.get("collected"):
        sys.exit(f"{run['batch_id']} already collected")
    client = anthropic.Anthropic()
    mb = client.messages.batches.retrieve(run["batch_id"])
    if mb.processing_status != "ended":
        sys.exit(f"{run['batch_id']} is {mb.processing_status}")
    specs = load_specs()
    att = attempts(run["prompt_hash"], run["effort"])
    counts, new = Counter(), []
    with open(REPLIES, "a") as f:
        for res in client.messages.batches.results(run["batch_id"]):
            k = res.custom_id.replace("__", ":")
            sp = specs[k]
            rec = {"spec_id": k, "chunk": a.chunk, "batch_id": run["batch_id"],
                   "attempt": len(att.get(k, [])) + 1, "prompt_hash": run["prompt_hash"],
                   "model": run["model"], "effort": run["effort"],
                   "fewshot": run["fewshot"].get(k, []), "collected": time.time(),
                   "result_type": res.result.type, "stop_reason": None, "usage": None,
                   "question": None, "header_style": header_style(sp), "final": None,
                   "problems": [], "warnings": []}
            if res.result.type != "succeeded":
                err = getattr(getattr(res.result, "error", None), "error", None)
                rec["problems"] = [f"{res.result.type}: {getattr(err, 'message', '')}"]
            else:
                msg = res.result.message
                rec["stop_reason"] = msg.stop_reason
                u = msg.usage
                rec["usage"] = {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                                "cache_read_input_tokens": u.cache_read_input_tokens or 0,
                                "cache_creation_input_tokens": u.cache_creation_input_tokens or 0}
                if msg.stop_reason in ("refusal", "max_tokens"):
                    rec["problems"] = [msg.stop_reason]
                else:
                    text = next((b.text for b in msg.content if b.type == "text"), "")
                    try:
                        q = json.loads(text)["question"].strip()
                        rec["question"] = q
                        rec["problems"], rec["warnings"] = check(sp, q, c)
                        rec["final"] = (dict_header(sp["metadata"]) + "\n" + q
                                        if rec["header_style"] == "dict" else q)
                    except (json.JSONDecodeError, KeyError) as e:
                        rec["problems"] = [f"bad json: {e}"]
            counts["ok" if not rec["problems"] else "problem"] += 1
            counts["warned"] += bool(rec["warnings"])
            new.append(rec)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    runs = read_jsonl(RUNS)
    for r in runs:
        if r["batch_id"] == run["batch_id"]:
            r["collected"] = True
    with open(RUNS, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in runs)
    probs = Counter(p.split(":")[0] for r in new for p in r["problems"])
    print(f"{run['batch_id']}: {counts['ok']} ok, {counts['problem']} with problems "
          f"{dict(probs) or ''}, {counts['warned']} with warnings. This run ${cost(new, c):.2f}; "
          f"all 3c runs ${cost(read_jsonl(REPLIES), c):.2f}.")


def cmd_assemble(a, c):
    """One question per spec: the 3a question (D1), else the latest problem-free reply under
    the current prompt at the configured effort, else a reply the user accepted (ACCEPTED)."""
    specs = load_specs()
    h = render_question()[1]
    effort = c["api"]["effort"]
    best, last = {}, {}
    for r in read_jsonl(REPLIES):
        if r["prompt_hash"] == h and r["effort"] == effort:
            if r["final"]:
                last[r["spec_id"]] = r
            if not r["problems"]:
                best[r["spec_id"]] = r
    accepted = {a["spec_id"] for a in read_jsonl(ACCEPTED)}
    used, excl = examples_by_spec(), excluded_passages()
    n = Counter()
    with open(QUESTIONS, "w") as f:
        for k, sp in specs.items():
            if sp["passage_id"] in excl:
                n["excluded"] += 1
                continue
            if k in used:
                row = {"spec_id": k, "question": used[k]["question"], "source": "3a"}
            elif k in best:
                row = {"spec_id": k, "question": best[k]["final"], "source": "3c",
                       "prompt_hash": h, "effort": effort, "warnings": best[k]["warnings"]}
            elif k in accepted and k in last:
                row = {"spec_id": k, "question": last[k]["final"], "source": "3c-accepted",
                       "prompt_hash": h, "effort": effort,
                       "warnings": last[k]["warnings"] + last[k]["problems"]}
            else:
                n["missing"] += 1
                continue
            n[row["source"]] += 1
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{QUESTIONS}: {dict(n)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("spec_id")
    s.add_argument("--effort")
    for name in ("dry-run", "submit", "status", "collect"):
        sp = sub.add_parser(name)
        sp.add_argument("--chunk", type=int, default=0)
        sp.add_argument("--effort")
    sub.add_parser("assemble")
    a = ap.parse_args()
    c = cfg()
    if getattr(a, "effort", None) is None:
        a.effort = c["api"]["effort"]
    {"show": cmd_show, "dry-run": cmd_dry_run, "submit": cmd_submit, "status": cmd_status,
     "collect": cmd_collect, "assemble": cmd_assemble}[a.cmd](a, c)


if __name__ == "__main__":
    main()
