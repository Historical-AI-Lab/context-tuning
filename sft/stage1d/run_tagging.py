"""Tag passages with the production codebook through the Message Batches API (Stages 1c-1d).

    python stage1d/run_tagging.py --set pilot show AH51JJ_0
    python stage1d/run_tagging.py --set pilot dry-run
    python stage1d/run_tagging.py --set pilot submit          # then status / collect
    python stage1d/run_tagging.py dry-run --chunk 1           # production (the default set)
    python stage1d/run_tagging.py submit --chunk 1
    python stage1d/run_tagging.py status --chunk 1
    python stage1d/run_tagging.py collect --chunk 1
    python stage1d/run_tagging.py submit --chunk 1            # again: resends failures once

Sets:
  pilot       ~106 discovery passages (work/1a/passages.jsonl): batch 4 plus the referent-date
              cases in config/stage1d.yaml. One chunk.
  production  work/1b/passages.jsonl, frozen (hash checked), in chunks of 500.

One passage per request. The system prompt (codebook/render.py: render_production) comes first
with a 1-hour cache breakpoint; the passage follows in the 1a format. The JSON shape, including
the answer-type enum, is enforced by structured outputs; the rest is checked by
schema.validate(). A passage whose reply fails is resent once on the next `submit`, then left.
Everything is appended to work/1d/<set>_tags.jsonl, stamped with the prompt hash.

Credentials: the SDK finds them itself. This script never reads or stores a key.

Plan: sft/stage1b-2-plan.md, 2.3 and 3.1.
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
sys.path.insert(0, os.path.join(SFT, "stage1b"))
sys.path.insert(0, os.path.join(SFT, "codebook"))

from common1b import PASSAGES as P1B, W1A_PASSAGES, WORK, check_frozen, load_config  # noqa: E402
from render import render_production, render_user  # noqa: E402
from schema1d import production_types, prune, response_schema, validate  # noqa: E402

W1D = os.path.join(WORK, "1d")
CHARS_PER_TOKEN = 3.3
EST_OUTPUT_TOKENS = 2000


def cfg() -> dict:
    return load_config("stage1d.yaml")


def paths(set_: str) -> dict:
    return {"tags": os.path.join(W1D, f"{set_}_tags.jsonl"),
            "runs": os.path.join(W1D, f"{set_}_runs.jsonl"),
            "chunks": os.path.join(W1D, f"{set_}_chunks.csv")}


def read_jsonl(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def load_passages(set_: str, c: dict) -> dict[str, dict]:
    if set_ == "production":
        check_frozen()
        return {p["passage_id"]: p for p in map(json.loads, open(P1B))}
    allp = {p["passage_id"]: p for p in map(json.loads, open(W1A_PASSAGES))}
    b = pd.read_csv(os.path.join(WORK, "1a", "batches.csv"), dtype={"barcode": str})
    ids = list(b[b.batch == c["pilot"]["batch"]].passage_id) + list(c["pilot"]["extra"])
    return {pid: allp[pid] for pid in dict.fromkeys(ids)}


def chunks(set_: str, passages: dict, c: dict) -> pd.DataFrame:
    """passage_id -> chunk, drawn once and kept."""
    path = paths(set_)["chunks"]
    if os.path.exists(path):
        return pd.read_csv(path)
    ids = sorted(passages)
    if set_ == "production":
        random.Random(c["seed"]).shuffle(ids)
        size = c["chunks"]["size"]
    else:
        size = len(ids)
    df = pd.DataFrame({"passage_id": ids, "chunk": [i // size + 1 for i in range(len(ids))]})
    os.makedirs(W1D, exist_ok=True)
    df.to_csv(path, index=False)
    return df


def build_params(p: dict, c: dict, system: tuple[str, str], schema: dict) -> dict:
    api = c["api"]
    return {
        "model": api["model"],
        "max_tokens": api["max_tokens"],
        "system": [{"type": "text", "text": system[0],
                    "cache_control": {"type": "ephemeral", "ttl": api["cache_ttl"]}}],
        "messages": [{"role": "user",
                      "content": render_user(p["meta"], p["sentences"], p["para_breaks"])}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": api["effort"],
                          "format": {"type": "json_schema", "schema": schema}},
    }


def attempts(set_: str, h: str) -> dict[str, list[dict]]:
    """Attempts per passage under prompt hash h."""
    out: dict[str, list[dict]] = {}
    for r in read_jsonl(paths(set_)["tags"]):
        if r["prompt_hash"] == h:
            out.setdefault(r["passage_id"], []).append(r)
    return out


def pending(ids, att) -> list[str]:
    def todo(pid):
        a = att.get(pid, [])
        return not a or (len(a) < 2 and bool(a[-1]["problems"]))
    return [pid for pid in ids if todo(pid)]


def chunk_ids(set_, passages, c, chunk) -> list[str]:
    ch = chunks(set_, passages, c)
    return list(ch[ch.chunk == chunk].passage_id)


# --------------------------------------------------------------------------- commands

def cmd_show(a, c):
    passages = load_passages(a.set, c)
    params = build_params(passages[a.passage_id], c, render_production(), response_schema())
    params["system"][0]["text"] = f"<{len(params['system'][0]['text']):,} chars: " \
                                  f"codebook/rendered/system_production_*.md>"
    print(json.dumps(params, indent=2, ensure_ascii=False))


def cmd_dry_run(a, c):
    passages = load_passages(a.set, c)
    system = render_production()
    att = attempts(a.set, system[1])
    ids = pending(chunk_ids(a.set, passages, c, a.chunk), att)
    pr, disc = c["api"]["price"], c["api"]["batch_discount"]
    measured = [r["usage"]["output_tokens"] for r in read_jsonl(paths(a.set)["tags"])
                if r.get("usage")]
    if not measured:   # fall back on discovery's measured output at the same effort
        measured = [r["usage"]["output_tokens"]
                    for r in read_jsonl(os.path.join(WORK, "1a", "proposals.jsonl"))
                    if r.get("usage") and r.get("effort") == c["api"]["effort"]]
    out_tok = sum(measured) / len(measured) if measured else EST_OUTPUT_TOKENS
    sys_tok = len(system[0]) / CHARS_PER_TOKEN
    n = len(ids)
    user_tok = sum(len(render_user(passages[i]["meta"], passages[i]["sentences"],
                                   passages[i]["para_breaks"])) / CHARS_PER_TOKEN for i in ids)
    rest = user_tok * pr["input"] + n * out_tok * pr["output"]
    lo = (sys_tok * pr["cache_write_1h"] + max(n - 1, 0) * sys_tok * pr["cache_read"] + rest) \
        * disc / 1e6
    hi = (n * sys_tok * pr["input"] + rest) * disc / 1e6
    print(f"{a.set} chunk {a.chunk}: {n} pending of {len(chunk_ids(a.set, passages, c, a.chunk))};"
          f" prompt {system[1]} ~{sys_tok:,.0f} tokens; output ~{out_tok:,.0f} tokens/request")
    print(f"  est. cost ${lo:.2f} (cache hits) to ${hi:.2f} (no cache hits)")


def cmd_submit(a, c):
    import anthropic
    passages = load_passages(a.set, c)
    system = render_production()
    ids = pending(chunk_ids(a.set, passages, c, a.chunk), attempts(a.set, system[1]))
    if not ids:
        sys.exit(f"{a.set} chunk {a.chunk}: nothing pending")
    open_runs = [r for r in read_jsonl(paths(a.set)["runs"])
                 if r["chunk"] == a.chunk and not r.get("collected")]
    if open_runs:
        sys.exit(f"{a.set} chunk {a.chunk}: run {open_runs[-1]['batch_id']} not yet collected")
    schema = response_schema()
    reqs = [{"custom_id": pid, "params": build_params(passages[pid], c, system, schema)}
            for pid in ids]
    mb = anthropic.Anthropic().messages.batches.create(requests=reqs)
    rec = {"set": a.set, "chunk": a.chunk, "batch_id": mb.id, "n": len(reqs),
           "submitted": time.time(), "prompt_hash": system[1], "model": c["api"]["model"],
           "effort": c["api"]["effort"], "collected": False}
    os.makedirs(W1D, exist_ok=True)
    with open(paths(a.set)["runs"], "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"{a.set} chunk {a.chunk}: submitted {len(reqs)} requests as {mb.id}")


def _latest_run(a) -> dict:
    runs = [r for r in read_jsonl(paths(a.set)["runs"]) if r["chunk"] == a.chunk]
    if not runs:
        sys.exit(f"{a.set} chunk {a.chunk}: never submitted")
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
    passages = load_passages(a.set, c)
    types = production_types()
    att = attempts(a.set, run["prompt_hash"])
    counts, cost_in, cost_out = Counter(), 0, 0
    with open(paths(a.set)["tags"], "a") as f:
        for res in client.messages.batches.results(run["batch_id"]):
            pid = res.custom_id
            p = passages[pid]
            rec = {"set": a.set, "chunk": a.chunk, "passage_id": pid, "barcode": p["barcode"],
                   "batch_id": run["batch_id"], "attempt": len(att.get(pid, [])) + 1,
                   "prompt_hash": run["prompt_hash"], "model": run["model"],
                   "effort": run["effort"], "collected": time.time(),
                   "result_type": res.result.type, "stop_reason": None, "usage": None,
                   "response": None, "dropped": [], "problems": []}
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
                if msg.stop_reason == "refusal":
                    rec["problems"] = ["refusal"]
                elif msg.stop_reason == "max_tokens":
                    rec["problems"] = ["max_tokens"]
                else:
                    text = next((b.text for b in msg.content if b.type == "text"), "")
                    try:
                        rec["response"] = json.loads(text)
                        rec["dropped"] = prune(rec["response"])
                        rec["problems"] = validate(rec["response"], len(p["sentences"]), types)
                    except json.JSONDecodeError as e:
                        rec["problems"] = [f"bad json: {e}"]
            counts["ok" if not rec["problems"] else "problem"] += 1
            counts["dropped"] += len(rec["dropped"])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    runs = read_jsonl(paths(a.set)["runs"])
    for r in runs:
        if r["batch_id"] == run["batch_id"]:
            r["collected"] = True
    with open(paths(a.set)["runs"], "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in runs)
    print(f"{run['batch_id']}: {counts['ok']} ok, {counts['problem']} with problems, "
          f"{counts['dropped']} short facts dropped. Cost so far: "
          f"${cost(a.set, c):.2f} for the {a.set} set.")


def cost(set_: str, c: dict) -> float:
    pr, disc = c["api"]["price"], c["api"]["batch_discount"]
    tot = 0.0
    for r in read_jsonl(paths(set_)["tags"]):
        u = r.get("usage")
        if u:
            tot += (u["input_tokens"] * pr["input"] + u["output_tokens"] * pr["output"]
                    + u["cache_read_input_tokens"] * pr["cache_read"]
                    + u["cache_creation_input_tokens"] * pr["cache_write_1h"])
    return tot * disc / 1e6


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["pilot", "production"], default="production")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("passage_id")
    for name in ("dry-run", "submit", "status", "collect"):
        sp = sub.add_parser(name)
        sp.add_argument("--chunk", type=int, default=1)
    a = ap.parse_args()
    c = cfg()
    {"show": cmd_show, "dry-run": cmd_dry_run, "submit": cmd_submit,
     "status": cmd_status, "collect": cmd_collect}[a.cmd](a, c)


if __name__ == "__main__":
    main()
