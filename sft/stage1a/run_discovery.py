"""Send discovery batches to the Anthropic Message Batches API and collect the proposals.

    python stage1a/run_discovery.py show 32044004450268_0     # print one full request
    python stage1a/run_discovery.py dry-run --batch 1         # token and cost estimate
    python stage1a/run_discovery.py dry-run --batch 1 --count # exact input tokens (free API call)
    python stage1a/run_discovery.py submit --batch 1
    python stage1a/run_discovery.py status --batch 1
    python stage1a/run_discovery.py collect --batch 1          # once the batch has ended
    python stage1a/run_discovery.py submit --batch 1           # again: resends only failures
    python stage1a/run_discovery.py submit --batch 1 --rerun   # after a prompt change: all again
    python stage1a/run_discovery.py submit --batch 1 --failures  # after a small change: failures only

One passage per request. The system prompt (rendered codebook, or the blind prompt) comes
first with a cache breakpoint; the passage follows. The JSON shape is enforced with
structured outputs; the remaining rules are checked by schema.validate(). A passage whose
response fails validation is resent once on the next `submit`; after that it is logged and
left. Everything is appended to work/1a/proposals.jsonl; nothing is overwritten.

Credentials: the SDK finds them itself (`ant auth login`, or ANTHROPIC_API_KEY in the
environment). This script never reads or stores a key.

Plan: sft/stage0-1a-plan.md, 3.6.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter

import pandas as pd

from common1a import BATCHES, PASSAGES, PROPOSALS, RUNS, cfg
from render import approved_types, render_system, render_user
from schema import RESPONSE_SCHEMA, prune, validate

CHARS_PER_TOKEN = 3.3        # conservative for this tokenizer on 19th-c. prose
# Guesses for thinking + JSON per request, by effort; replaced by the measured mean of
# responses at the same effort once any are collected.
EST_OUTPUT_TOKENS = {"low": 1200, "medium": 2000, "high": 3000, "xhigh": 4500, "max": 6000}


def load_passages() -> dict[str, dict]:
    return {p["passage_id"]: p for p in map(json.loads, open(PASSAGES))}


def load_batches() -> pd.DataFrame:
    return pd.read_csv(BATCHES, dtype={"barcode": str})


def read_jsonl(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def user_text(p: dict) -> str:
    return render_user(p["meta"], p["sentences"], p["para_breaks"])


def build_params(p: dict, blind: bool, c: dict, systems: dict) -> dict:
    api = c["api"]
    text, _ = systems[blind]
    return {
        "model": api["model"],
        "max_tokens": api["max_tokens"],
        "system": [{"type": "text", "text": text,
                    "cache_control": {"type": "ephemeral", "ttl": api["cache_ttl"]}}],
        "messages": [{"role": "user", "content": user_text(p)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": api["effort"],
                          "format": {"type": "json_schema", "schema": RESPONSE_SCHEMA}},
    }


def attempts_by_passage() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in read_jsonl(PROPOSALS):
        out.setdefault(r["passage_id"], []).append(r)
    return out


def current_attempts(att: dict, blind_of: dict, systems: dict) -> dict[str, list[dict]]:
    """Only the attempts made with the prompt each passage would get now (blind or not)."""
    return {pid: [r for r in rs if r["codebook_hash"] == systems[bool(blind_of.get(pid))][1]]
            for pid, rs in att.items()}


def pending(batch: int, systems: dict | None = None) -> pd.DataFrame:
    """Passages of a batch still to send under the current prompt: never answered with it,
    or answered once with problems. A passage answered only under an older prompt counts
    as pending; `submit` resends those only with --rerun."""
    b = load_batches()
    b = b[b.batch == batch]
    systems = systems or systems_now()
    att = current_attempts(attempts_by_passage(), b.set_index("passage_id").blind.to_dict(),
                           systems)

    def todo(pid):
        a = att.get(pid, [])
        return not a or (len(a) < 2 and bool(a[-1]["problems"]))
    return b[b.passage_id.map(todo)]


def failed_latest(batch: int, systems: dict | None = None) -> pd.DataFrame:
    """Passages of a batch whose most recent reply (under any prompt) has problems and
    that have not yet been tried under the current prompt: one resend per prompt version.
    For a small prompt edit, so the rest of the batch keeps its replies."""
    b = load_batches()
    b = b[b.batch == batch]
    systems = systems or systems_now()
    att = attempts_by_passage()
    cur = current_attempts(att, b.set_index("passage_id").blind.to_dict(), systems)

    def todo(pid):
        a = att.get(pid, [])
        return bool(a) and bool(a[-1]["problems"]) and not cur.get(pid)
    return b[b.passage_id.map(todo)]


def systems_now() -> dict:
    return {False: render_system(False), True: render_system(True)}


# --------------------------------------------------------------------------- commands

def cmd_show(a, c):
    p = load_passages()[a.passage_id]
    b = load_batches().set_index("passage_id")
    blind = bool(b.loc[a.passage_id, "blind"]) if a.passage_id in b.index else a.blind
    params = build_params(p, blind, c, systems_now())
    sysblock = params["system"][0]["text"]
    params["system"][0]["text"] = f"<{len(sysblock):,} chars: codebook/rendered/system_" \
                                  f"{'blind' if blind else 'discovery'}_*.md>"
    print(json.dumps(params, indent=2, ensure_ascii=False))


def cmd_dry_run(a, c):
    systems = systems_now()
    batches = [a.batch] if a.batch else sorted(load_batches().batch.unique())
    passages = load_passages()
    pr = c["api"]["price"]
    disc = c["api"]["batch_discount"]
    effort = a.effort or c["api"]["effort"]
    measured = [r["usage"]["output_tokens"] for r in read_jsonl(PROPOSALS)
                if r.get("usage") and r.get("effort") == effort]
    out_tok = sum(measured) / len(measured) if measured else EST_OUTPUT_TOKENS[effort]
    src = (f"measured mean of {len(measured)}" if measured else "assumed") + f", effort {effort}"
    sys_tok = {k: len(v[0]) / CHARS_PER_TOKEN for k, v in systems.items()}
    if a.count:
        import anthropic
        client = anthropic.Anthropic()
        for k in (False, True):
            r = client.messages.count_tokens(
                model=c["api"]["model"], system=systems[k][0],
                messages=[{"role": "user", "content": "x"}])
            sys_tok[k] = r.input_tokens
    total = Counter()
    for bn in batches:
        todo = pending(bn)
        n = len(todo)
        nb = int(todo.blind.sum())
        user_tok = sum(len(user_text(passages[pid])) / CHARS_PER_TOKEN for pid in todo.passage_id)
        # cache: one write per system prompt per batch, reads for the rest (best case);
        # batch caching is best-effort, so also show the no-cache figure.
        cached = (sys_tok[False] * pr["cache_write_1h"] + sys_tok[True] * pr["cache_write_1h"]
                  + (n - nb - 1) * sys_tok[False] * pr["cache_read"]
                  + max(nb - 1, 0) * sys_tok[True] * pr["cache_read"])
        uncached = ((n - nb) * sys_tok[False] + nb * sys_tok[True]) * pr["input"]
        rest = user_tok * pr["input"] + n * out_tok * pr["output"]
        lo = (cached + rest) * disc / 1e6
        hi = (uncached + rest) * disc / 1e6
        total.update({"n": n, "lo": lo, "hi": hi})
        if len(batches) <= 3:
            print(f"batch {bn}: {n} requests ({nb} blind); system prompts "
                  f"{sys_tok[False]:,.0f} / {sys_tok[True]:,.0f} tokens; passages "
                  f"{user_tok / max(n, 1):,.0f} tokens avg; output {out_tok:,.0f} ({src})")
            print(f"  est. cost ${lo:.2f} (cache hits) to ${hi:.2f} (no cache hits)")
    if len(batches) > 1:
        print(f"{len(batches)} batches, {total['n']} requests: est. ${total['lo']:.2f} "
              f"to ${total['hi']:.2f}  (output {out_tok:,.0f} tokens/request, {src})")


def cmd_submit(a, c):
    import anthropic
    systems = systems_now()
    todo = failed_latest(a.batch, systems) if a.failures else pending(a.batch, systems)
    if todo.empty:
        sys.exit(f"batch {a.batch}: nothing pending")
    att = attempts_by_passage()
    cur = current_attempts(att, todo.set_index("passage_id").blind.to_dict(), systems)
    older = [pid for pid in todo.passage_id if att.get(pid) and not cur.get(pid)]
    if older and not (a.rerun or a.failures):
        sys.exit(f"batch {a.batch}: {len(older)} of {len(todo)} pending passages were answered "
                 f"only under an older prompt; add --rerun to resend them all with the current "
                 f"one, or --failures to resend only those whose latest reply has problems")
    open_runs = [r for r in read_jsonl(RUNS) if r["batch"] == a.batch and not r.get("collected")]
    if open_runs:
        sys.exit(f"batch {a.batch}: run {open_runs[-1]['batch_id']} not yet collected")
    passages = load_passages()
    reqs = [{"custom_id": r.passage_id,
             "params": build_params(passages[r.passage_id], bool(r.blind), c, systems)}
            for r in todo.itertuples()]
    client = anthropic.Anthropic()
    mb = client.messages.batches.create(requests=reqs)
    rec = {"batch": a.batch, "batch_id": mb.id, "n": len(reqs), "submitted": time.time(),
           "codebook_hash": systems[False][1], "blind_hash": systems[True][1],
           "model": c["api"]["model"], "effort": c["api"]["effort"], "collected": False}
    with open(RUNS, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"batch {a.batch}: submitted {len(reqs)} requests as {mb.id}")


def _latest_run(batch: int) -> dict:
    runs = [r for r in read_jsonl(RUNS) if r["batch"] == batch]
    if not runs:
        sys.exit(f"batch {batch}: never submitted")
    return runs[-1]


def cmd_status(a, c):
    import anthropic
    run = _latest_run(a.batch)
    mb = anthropic.Anthropic().messages.batches.retrieve(run["batch_id"])
    rc = mb.request_counts
    print(f"{run['batch_id']}: {mb.processing_status}; processing {rc.processing}, "
          f"succeeded {rc.succeeded}, errored {rc.errored}, expired {rc.expired}")


def cmd_collect(a, c):
    import anthropic
    run = _latest_run(a.batch)
    if run.get("collected"):
        sys.exit(f"{run['batch_id']} already collected")
    client = anthropic.Anthropic()
    mb = client.messages.batches.retrieve(run["batch_id"])
    if mb.processing_status != "ended":
        sys.exit(f"{run['batch_id']} is {mb.processing_status}")
    passages = load_passages()
    blind_of = load_batches().set_index("passage_id").blind.to_dict()
    types = approved_types()
    att = attempts_by_passage()
    counts = Counter()
    with open(PROPOSALS, "a") as f:
        for res in client.messages.batches.results(run["batch_id"]):
            pid = res.custom_id
            p = passages[pid]
            blind = bool(blind_of[pid])
            rec = {"batch": a.batch, "passage_id": pid, "barcode": p["barcode"], "blind": blind,
                   "batch_id": run["batch_id"], "attempt": len(att.get(pid, [])) + 1,
                   "codebook_hash": run["blind_hash"] if blind else run["codebook_hash"],
                   "model": run["model"], "effort": run["effort"], "collected": time.time(),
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
                    cat = getattr(msg.stop_details, "category", None) if msg.stop_details else None
                    rec["problems"] = [f"refusal ({cat})"]
                elif msg.stop_reason == "max_tokens":
                    rec["problems"] = ["max_tokens"]
                else:
                    text = next((b.text for b in msg.content if b.type == "text"), "")
                    try:
                        rec["response"] = json.loads(text)
                        rec["dropped"] = prune(rec["response"])
                        rec["problems"] = validate(rec["response"], len(p["sentences"]),
                                                   types, blind)
                    except json.JSONDecodeError as e:
                        rec["problems"] = [f"bad json: {e}"]
            counts["ok" if not rec["problems"] else "problem"] += 1
            counts["dropped"] += len(rec["dropped"])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    runs = read_jsonl(RUNS)
    for r in runs:
        if r["batch_id"] == run["batch_id"]:
            r["collected"] = True
    with open(RUNS, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in runs)
    att = attempts_by_passage()
    b = load_batches()
    pids = b[b.batch == a.batch].passage_id
    failing = sum(1 for pid in pids if att.get(pid) and att[pid][-1]["problems"])
    print(f"{run['batch_id']}: {counts['ok']} ok, {counts['problem']} with problems, "
          f"{counts['dropped']} opportunities dropped (short fact, no period contrast). Batch "
          f"{a.batch}: {failing} passages failing on their latest reply; "
          f"{len(pending(a.batch))} pending under the current prompt (`submit --batch "
          f"{a.batch}`), {len(failed_latest(a.batch))} failures not yet tried under it "
          f"(`--failures`)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("passage_id")
    s.add_argument("--blind", action="store_true", help="if the passage has no batch yet")
    d = sub.add_parser("dry-run")
    d.add_argument("--batch", type=int)
    d.add_argument("--count", action="store_true", help="count system tokens via the API")
    d.add_argument("--effort", help="estimate for another effort level")
    for name in ("submit", "status", "collect"):
        sp = sub.add_parser(name)
        sp.add_argument("--batch", type=int, required=True)
        if name == "submit":
            sp.add_argument("--rerun", action="store_true",
                            help="also resend passages answered only under an older prompt")
            sp.add_argument("--failures", action="store_true",
                            help="resend only passages whose latest reply, under any prompt, "
                                 "has problems")
    a = ap.parse_args()
    c = cfg()
    {"show": cmd_show, "dry-run": cmd_dry_run, "submit": cmd_submit,
     "status": cmd_status, "collect": cmd_collect}[a.cmd](a, c)


if __name__ == "__main__":
    main()
