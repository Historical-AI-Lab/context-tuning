"""Step 4b: the title-page auditor (plan §4.3), on the pilot set or later on CPT volumes.

    $PY cpt/audit/auditor.py show <barcode>                     # print one request
    $PY cpt/audit/auditor.py try <barcode> --model haiku        # one live call, printed
    $PY cpt/audit/auditor.py dry-run --model sonnet             # token and cost estimate
    $PY cpt/audit/auditor.py submit  --model haiku              # Message Batches API
    $PY cpt/audit/auditor.py status  --model haiku
    $PY cpt/audit/auditor.py collect --model haiku

One request per volume. The system prompt is codebook.md, cached for an hour. Replies use
structured output (OUTPUT_SCHEMA) and go to audit/work/replies.jsonl, stamped with model,
effort and codebook hash. No server-side refusal fallback: it would answer with another
model and blur the comparison; a refusal is recorded as a problem.
Credentials: the SDK finds them itself (ant auth login, or ANTHROPIC_API_KEY).

The open-weight auditor, if run, reads the same system prompt and user message and is
held to the same schema by constrained decoding (render_user and OUTPUT_SCHEMA are the
shared contract).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CODEBOOK = HERE / "codebook.md"
SETS = {"pilot": HERE / "pilot/sample.parquet", "scoped": HERE / "scoped/sample.parquet",
        **{f.stem: f for f in sorted((HERE / "waves").glob("*.parquet"))}}
SAMPLE = SETS["pilot"]
WORK = HERE / "work"
REPLIES = WORK / "replies.jsonl"
RUNS = WORK / "runs.jsonl"

MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}
# $/1M tokens (Haiku: prompts under 100k). Batch discount 0.5.
PRICE = {"claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write_1h": 0.20, "cache_read": 0.01},
         "claude-sonnet-5-6": {"input": 2.0, "output": 10.0, "cache_write_1h": 4.0, "cache_read": 0.10}}
BATCH_DISCOUNT = 0.5
MAX_TOKENS = 8000
CHARS_PER_TOKEN = 3.3        # OCR text runs short; replaced by measured usage once replies exist
GUESS_OUT = {"claude-haiku-5-5": 400, "claude-sonnet-5-6": 800}   # visible JSON + thinking

LABELS = sorted(pd.read_csv(HERE.parents[1] / "structured-sft/genre_strings.csv").genre_display_v2)
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "genre_verdict": {"type": "string", "enum": ["confirm", "reject", "unsure"]},
        "genre_alternative": {"anyOf": [{"type": "string", "enum": LABELS}, {"type": "null"}]},
        "juvenile": {"type": "string", "enum": ["y", "n", "unsure"]},
        "edition_statement": {"anyOf": [{"type": "string"}, {"type": "null"}]},
        "roles": {"type": "array", "items": {"type": "string",
                  "enum": ["edited", "compiled", "translated", "anthology"]}},
        "title_page_credentials": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["reason", "genre_verdict", "genre_alternative", "juvenile", "edition_statement",
                 "roles", "title_page_credentials"],
    "additionalProperties": False,
}


def system_prompt() -> tuple[str, str]:
    text = CODEBOOK.read_text()
    return text, hashlib.sha256(text.encode()).hexdigest()[:10]


def load_rows(ids=None, set_name="pilot") -> pd.DataFrame:
    d = pd.read_parquet(SETS[set_name]).set_index("barcode", drop=False)
    return d if ids is None else d.loc[list(ids)]


def render_user(r) -> str:
    val = lambda x: "—" if x is None or (isinstance(x, float) and pd.isna(x)) or x == "" else x
    return "\n".join([
        f"title: {val(r.title)}",
        f"author: {val(r.author_display)}",
        f"date: {val(r.publication_date)}",
        f"LC class: {val(r.lc_class)}",
        f"proposed genre: {r.proposed_genre or 'none'}",
        f"juvenile candidate: {'yes' if r.juvenile_candidate else 'no'}",
        "",
        "FRONT MATTER:",
        val(r.front),
        "",
        "EXCERPT 1:",
        val(r.excerpt1),
        "",
        "EXCERPT 2:",
        val(r.excerpt2),
    ])


def build_params(r, model: str, effort: str, system: str) -> dict:
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
        "messages": [{"role": "user", "content": render_user(r)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA}},
    }


# --------------------------------------------------------------------------- bookkeeping

def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def append_jsonl(p: Path, recs: list[dict]):
    WORK.mkdir(exist_ok=True)
    with open(p, "a") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def attempts(model, effort, h, set_name="pilot") -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in read_jsonl(REPLIES):
        if (r["model"], r["effort"], r["prompt_hash"], r.get("set", "pilot")) == (model, effort, h, set_name):
            out.setdefault(r["barcode"], []).append(r)
    return out


def pending(ids, att) -> list[str]:
    """Never tried, or tried once with a problem (resent once)."""
    return [k for k in ids if not att.get(k) or (len(att[k]) < 2 and att[k][-1]["problems"])]


def usage_cost(u: dict, model: str, batch=True) -> float:
    p = PRICE[model]
    c = (u["input_tokens"] * p["input"] + u["output_tokens"] * p["output"]
         + u["cache_read_input_tokens"] * p["cache_read"]
         + u["cache_creation_input_tokens"] * p["cache_write_1h"]) / 1e6
    return c * (BATCH_DISCOUNT if batch else 1)


def parse_message(msg) -> dict:
    u = msg.usage
    rec = {"stop_reason": msg.stop_reason,
           "usage": {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                     "cache_read_input_tokens": u.cache_read_input_tokens or 0,
                     "cache_creation_input_tokens": u.cache_creation_input_tokens or 0},
           "reply": None, "problems": []}
    if msg.stop_reason != "end_turn":
        rec["problems"] = [f"stop_reason: {msg.stop_reason}"]
        return rec
    try:
        rec["reply"] = json.loads("".join(b.text for b in msg.content if b.type == "text"))
    except json.JSONDecodeError:
        rec["problems"] = ["bad JSON"]
    return rec


# --------------------------------------------------------------------------- commands

def cmd_show(a):
    system, h = system_prompt()
    r = load_rows([a.barcode], a.set).iloc[0]
    print(f"system: codebook.md, {len(system):,} chars, hash {h}\n")
    print(render_user(r))


def cmd_try(a):
    import anthropic
    system, _ = system_prompt()
    r = load_rows([a.barcode], a.set).iloc[0]
    msg = anthropic.Anthropic().messages.create(**build_params(r, MODELS[a.model], a.effort, system))
    rec = parse_message(msg)
    print(json.dumps(rec, indent=1, ensure_ascii=False))
    print(f"cost (unbatched): ${usage_cost(rec['usage'], MODELS[a.model], batch=False):.5f}")


def per_volume_estimate(model: str, system: str, rows: pd.DataFrame) -> dict:
    """Mean tokens and batch cost per request, from measured replies where they exist."""
    got = [r["usage"] for r in read_jsonl(REPLIES) if r.get("usage") and r["model"] == model]
    if got:
        m = {k: sum(u[k] for u in got) / len(got) for k in got[0]}
        m["measured"] = len(got)
    else:
        m = {"input_tokens": sum(len(render_user(r)) for r in rows.itertuples()) / len(rows) / CHARS_PER_TOKEN,
             "cache_read_input_tokens": len(system) / CHARS_PER_TOKEN, "cache_creation_input_tokens": 0,
             "output_tokens": GUESS_OUT[model], "measured": 0}
    m["cost"] = usage_cost(m, model)
    return m


def cmd_dry_run(a):
    system, h = system_prompt()
    model = MODELS[a.model]
    rows = load_rows(set_name=a.set)
    ids = pending(list(rows.index), attempts(model, a.effort, h, a.set))
    m = per_volume_estimate(model, system, rows)
    src = f"measured on {m['measured']} replies" if m["measured"] else "estimated from characters"
    print(f"{model} / {a.effort}: {len(ids)} pending; per request ({src}): "
          f"{m['input_tokens']:,.0f} uncached in, {m['cache_read_input_tokens']:,.0f} cached, "
          f"{m['output_tokens']:,.0f} out → ${m['cost']:.5f} batched")
    print(f"  {a.set}: ${m['cost'] * len(ids):.2f}; per 10k volumes: ${m['cost'] * 1e4:.2f}")


BATCH_SIZE = 5000


def _runs(a, open_only=False) -> list[dict]:
    return [r for r in read_jsonl(RUNS) if (r["model"], r["effort"], r.get("set", "pilot")) ==
            (MODELS[a.model], a.effort, a.set)
            and not (open_only and r.get("collected"))]


def cmd_submit(a):
    import anthropic
    system, h = system_prompt()
    model = MODELS[a.model]
    if _runs(a, open_only=True):
        sys.exit("a run is not collected yet")
    rows = load_rows(set_name=a.set)
    ids = pending(list(rows.index), attempts(model, a.effort, h, a.set))
    if not ids:
        sys.exit("nothing pending")
    client = anthropic.Anthropic()
    for i in range(0, len(ids), BATCH_SIZE):
        chunk = ids[i:i + BATCH_SIZE]
        reqs = [{"custom_id": k, "params": build_params(rows.loc[k], model, a.effort, system)} for k in chunk]
        mb = client.messages.batches.create(requests=reqs)
        append_jsonl(RUNS, [{"set": a.set, "model": model, "effort": a.effort, "prompt_hash": h, "batch_id": mb.id,
                             "n": len(reqs), "submitted": time.time(), "collected": False}])
        print(f"submitted {len(reqs)} requests as {mb.id}")


def cmd_status(a):
    import anthropic
    runs = _runs(a, open_only=True) or _runs(a)[-1:]
    if not runs:
        sys.exit("never submitted")
    client = anthropic.Anthropic()
    for run in runs:
        mb = client.messages.batches.retrieve(run["batch_id"])
        rc = mb.request_counts
        print(f"{run['batch_id']}: {mb.processing_status}; processing {rc.processing}, "
              f"succeeded {rc.succeeded}, errored {rc.errored}, expired {rc.expired}")


def cmd_collect(a):
    import anthropic
    client = anthropic.Anthropic()
    for run in _runs(a, open_only=True):
        mb = client.messages.batches.retrieve(run["batch_id"])
        if mb.processing_status != "ended":
            print(f"{run['batch_id']} is {mb.processing_status}; skipped")
            continue
        set_name = run.get("set", "pilot")
        att = attempts(run["model"], run["effort"], run["prompt_hash"], set_name)
        recs, cost = [], 0.0
        for res in client.messages.batches.results(run["batch_id"]):
            k = res.custom_id
            base = {"barcode": k, "set": set_name, "model": run["model"], "effort": run["effort"],
                    "prompt_hash": run["prompt_hash"], "batch_id": run["batch_id"],
                    "attempt": len(att.get(k, [])) + 1, "collected": time.time()}
            if res.result.type != "succeeded":
                err = getattr(getattr(res.result, "error", None), "error", None)
                base.update({"stop_reason": None, "usage": None, "reply": None,
                             "problems": [f"{res.result.type}: {getattr(err, 'message', '')}"]})
            else:
                base.update(parse_message(res.result.message))
                cost += usage_cost(base["usage"], run["model"])
            recs.append(base)
        append_jsonl(REPLIES, recs)
        runs = read_jsonl(RUNS)
        for r in runs:
            if r["batch_id"] == run["batch_id"]:
                r["collected"] = True
        RUNS.write_text("".join(json.dumps(r) + "\n" for r in runs))
        print(f"{run['batch_id']}: collected {len(recs)}, {sum(bool(r['problems']) for r in recs)} "
              f"with problems; cost ${cost:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["show", "try", "dry-run", "submit", "status", "collect"])
    ap.add_argument("barcode", nargs="?")
    ap.add_argument("--model", default="haiku", choices=sorted(MODELS))
    ap.add_argument("--set", default="pilot", choices=sorted(SETS))
    ap.add_argument("--effort", default="low", choices=["low", "medium", "high"])
    a = ap.parse_args()
    {"show": cmd_show, "try": cmd_try, "dry-run": cmd_dry_run, "submit": cmd_submit,
     "status": cmd_status, "collect": cmd_collect}[a.cmd](a)


if __name__ == "__main__":
    main()
