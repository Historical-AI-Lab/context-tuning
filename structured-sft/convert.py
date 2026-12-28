"""Write core questions through the Message Batches API (plan.md §3, steps 2-3).

    python structured-sft/convert.py show <spec_id>                 # print one request
    python structured-sft/convert.py try <spec_id> --model sonnet   # one live call, printed
    python structured-sft/convert.py dry-run --set pilot --model sonnet
    python structured-sft/convert.py submit  --set pilot --model sonnet
    python structured-sft/convert.py status  --set pilot --model sonnet
    python structured-sft/convert.py collect --set pilot --model sonnet

A large set is split into batches of BATCH_SIZE; status and collect handle every open batch.

Sets: "pilot" = pilot/sample.csv; "all" = every row of instances.parquet.
One pair per request. The system prompt is codebook.md, cached for an hour. The user
message holds the input fields in the layout of the codebook's worked examples. Replies
use structured output (OUTPUT_SCHEMA) and are checked by checks.check(). Everything is
appended to work/replies.jsonl, stamped with model, effort and the codebook hash.

No server-side refusal fallback: a fallback would answer with a different model and blur
the model comparison. A refusal is recorded as a problem.
Credentials: the SDK finds them itself (ant auth login, or ANTHROPIC_API_KEY).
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
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from checks import check  # noqa: E402

INSTANCES = ROOT / "sft-experiments/data/instances.parquet"
CODEBOOK = HERE / "codebook.md"
WORK = HERE / "work"
REPLIES = WORK / "replies.jsonl"
RUNS = WORK / "runs.jsonl"
SETS = {"pilot": HERE / "pilot/sample.csv"}
EXCERPT_CHARS = 300

MODELS = {"sonnet": "claude-sonnet-5-6", "opus": "claude-opus-5-5"}
# $/1M tokens; batch discount 0.5.
PRICE = {"claude-sonnet-5-6": {"input": 2.0, "output": 10.0, "cache_write_1h": 4.0, "cache_read": 0.10},
         "claude-opus-5-5": {"input": 4.0, "output": 20.0, "cache_write_1h": 8.0, "cache_read": 0.20}}
BATCH_DISCOUNT = 0.5
MAX_TOKENS = 16000

FORMS = ["stanza", "hymn", "poem", "song", "letter", "note", "sermon", "speech", "lecture",
         "dialogue", "prayer"]
FIELDS = ["date", "genre", "audience", "gender", "nationality", "occupation"]
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "question_core": {"type": "string"},
        "removed": {"type": "array", "items": {"type": "string"}},
        "subject_terms_kept": {"type": "array", "items": {"type": "string"}},
        "form_named": {"anyOf": [{"type": "string", "enum": FORMS}, {"type": "null"}]},
        "question_hardcodes": {"type": "array", "items": {
            "type": "object",
            "properties": {"field": {"type": "string", "enum": FIELDS},
                           "value": {"type": "string"},
                           "evidence": {"type": "string"}},
            "required": ["field", "value", "evidence"], "additionalProperties": False}},
        "terminus_post_quem": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "flags": {"type": "array", "items": {"type": "string", "enum":
                  ["cannot_extract", "answer_mismatch", "subject_ambiguous"]}},
    },
    "required": ["question_core", "removed", "subject_terms_kept", "form_named",
                 "question_hardcodes", "terminus_post_quem", "flags"],
    "additionalProperties": False,
}


# --------------------------------------------------------------------------- inputs

def system_prompt() -> tuple[str, str]:
    text = CODEBOOK.read_text()
    return text, hashlib.sha256(text.encode()).hexdigest()[:10]


def load_rows(ids=None) -> pd.DataFrame:
    d = pd.read_parquet(INSTANCES)
    if ids is not None:
        d = d.set_index("spec_id").loc[list(ids)].reset_index()
    return d.set_index("spec_id", drop=False)


def set_ids(name: str) -> list[str]:
    if name == "all":
        return list(pd.read_parquet(INSTANCES, columns=["spec_id"]).spec_id)
    return list(pd.read_csv(SETS[name]).spec_id)


def excerpt(text: str) -> str:
    t = " ".join(str(text).split())
    return t if len(t) <= EXCERPT_CHARS else t[:EXCERPT_CHARS].rsplit(" ", 1)[0] + "…"


def render_user(r) -> str:
    mentioned = {k: v for k, v in r.mentioned_v1.items() if v}
    return "\n".join([
        f"answer_type: {r.answer_type}",
        f"template: {r.template}",
        f"response_mode: {r.response_mode}",
        f"voice year: {r.voice_year}",
        f"mentioned: {json.dumps(mentioned, ensure_ascii=False)}",
        "",
        "Original question:",
        str(r.question_v1),
        "",
        "Answer excerpt:",
        excerpt(r.answer),
    ])


def build_params(r, model: str, effort: str, system: str) -> dict:
    return {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "system": [{"type": "text", "text": system,
                    "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
        "messages": [{"role": "user", "content": render_user(r)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort,
                          "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA}},
    }


# --------------------------------------------------------------------------- bookkeeping

def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def append_jsonl(p: Path, recs: list[dict]):
    WORK.mkdir(exist_ok=True)
    with open(p, "a") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def attempts(model, effort, h) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in read_jsonl(REPLIES):
        if (r["model"], r["effort"], r["prompt_hash"]) == (model, effort, h):
            out.setdefault(r["spec_id"], []).append(r)
    return out


def pending(ids, att) -> list[str]:
    """Never tried, or tried once with a hard problem (resent once)."""
    def todo(k):
        a = att.get(k, [])
        return not a or (len(a) < 2 and bool(a[-1]["problems"]))
    return [k for k in ids if todo(k)]


def usage_cost(u: dict, model: str, batch=True) -> float:
    p = PRICE[model]
    c = (u["input_tokens"] * p["input"] + u["output_tokens"] * p["output"]
         + u["cache_read_input_tokens"] * p["cache_read"]
         + u["cache_creation_input_tokens"] * p["cache_write_1h"]) / 1e6
    return c * (BATCH_DISCOUNT if batch else 1)


def parse_message(msg, r) -> dict:
    """Turn an API message into the stored reply fields."""
    u = msg.usage
    rec = {"stop_reason": msg.stop_reason,
           "usage": {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                     "cache_read_input_tokens": u.cache_read_input_tokens or 0,
                     "cache_creation_input_tokens": u.cache_creation_input_tokens or 0},
           "reply": None, "problems": [], "warnings": []}
    if msg.stop_reason != "end_turn":
        rec["problems"] = [f"stop_reason: {msg.stop_reason}"]
        return rec
    text = "".join(b.text for b in msg.content if b.type == "text")
    try:
        rec["reply"] = json.loads(text)
    except json.JSONDecodeError:
        rec["problems"] = ["bad JSON"]
        return rec
    rec["problems"], rec["warnings"] = check(rec["reply"], r)
    return rec


# --------------------------------------------------------------------------- commands

def cmd_show(a):
    system, h = system_prompt()
    r = load_rows([a.spec_id]).iloc[0]
    p = build_params(r, MODELS[a.model], a.effort, system)
    print(f"system: codebook.md, {len(system):,} chars, hash {h}")
    print(json.dumps({k: v for k, v in p.items() if k not in ("system", "messages")}, indent=1)[:400])
    print("\n" + p["messages"][0]["content"])


def cmd_try(a):
    import anthropic
    system, h = system_prompt()
    r = load_rows([a.spec_id]).iloc[0]
    msg = anthropic.Anthropic().messages.create(**build_params(r, MODELS[a.model], a.effort, system))
    rec = parse_message(msg, r)
    print(json.dumps(rec, indent=1, ensure_ascii=False))
    print(f"cost (unbatched): ${usage_cost(rec['usage'], MODELS[a.model], batch=False):.4f}")


def cmd_dry_run(a):
    system, h = system_prompt()
    model = MODELS[a.model]
    ids = pending(set_ids(a.set), attempts(model, a.effort, h))
    rows = load_rows(ids)
    measured = [r["usage"]["output_tokens"] for r in read_jsonl(REPLIES)
                if r.get("usage") and r["model"] == model]
    out_tok = sum(measured) / len(measured) if measured else 1500
    sys_tok = len(system) / 3.3
    user_tok = sum(len(render_user(r)) for r in rows.itertuples()) / 3.3
    p = PRICE[model]
    est = (sys_tok * p["cache_write_1h"] + max(len(ids) - 1, 0) * sys_tok * p["cache_read"]
           + user_tok * p["input"] + len(ids) * out_tok * p["output"]) / 1e6 * BATCH_DISCOUNT
    worst = (len(ids) * sys_tok * p["input"] + user_tok * p["input"]
             + len(ids) * out_tok * p["output"]) / 1e6 * BATCH_DISCOUNT
    print(f"{a.set} / {model} / {a.effort}: {len(ids)} pending; system ~{sys_tok:,.0f} tokens; "
          f"output ~{out_tok:,.0f}/request{'' if measured else ' (guess)'}")
    print(f"  est. ${est:.2f} with cache hits, ${worst:.2f} without")


BATCH_SIZE = 2000  # each request repeats the ~28 KB codebook; keeps a batch well under 256 MB


def _runs(a, open_only=False) -> list[dict]:
    return [r for r in read_jsonl(RUNS) if (r["set"], r["model"], r["effort"]) ==
            (a.set, MODELS[a.model], a.effort) and not (open_only and r.get("collected"))]


def cmd_submit(a):
    import anthropic
    system, h = system_prompt()
    model = MODELS[a.model]
    if _runs(a, open_only=True):
        sys.exit(f"{len(_runs(a, open_only=True))} run(s) not collected yet")
    ids = pending(set_ids(a.set), attempts(model, a.effort, h))
    if not ids:
        sys.exit("nothing pending")
    rows = load_rows(ids)
    client = anthropic.Anthropic()
    for i in range(0, len(ids), BATCH_SIZE):
        chunk = ids[i:i + BATCH_SIZE]
        reqs = [{"custom_id": k.replace(":", "__"),
                 "params": build_params(rows.loc[k], model, a.effort, system)} for k in chunk]
        mb = client.messages.batches.create(requests=reqs)
        append_jsonl(RUNS, [{"set": a.set, "model": model, "effort": a.effort, "prompt_hash": h,
                             "batch_id": mb.id, "n": len(reqs), "submitted": time.time(),
                             "collected": False}])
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
    runs = _runs(a, open_only=True)
    if not runs:
        sys.exit("nothing to collect")
    client = anthropic.Anthropic()
    for run in runs:
        mb = client.messages.batches.retrieve(run["batch_id"])
        if mb.processing_status != "ended":
            print(f"{run['batch_id']} is {mb.processing_status}; skipped")
            continue
        _collect_one(client, run)


def _collect_one(client, run):
    att = attempts(run["model"], run["effort"], run["prompt_hash"])
    results = list(client.messages.batches.results(run["batch_id"]))
    rows = load_rows([res.custom_id.replace("__", ":") for res in results])
    recs, cost = [], 0.0
    for res in results:
        k = res.custom_id.replace("__", ":")
        base = {"spec_id": k, "set": run["set"], "model": run["model"], "effort": run["effort"],
                "prompt_hash": run["prompt_hash"], "batch_id": run["batch_id"],
                "attempt": len(att.get(k, [])) + 1, "collected": time.time()}
        if res.result.type != "succeeded":
            err = getattr(getattr(res.result, "error", None), "error", None)
            base.update({"stop_reason": None, "usage": None, "reply": None, "warnings": [],
                         "problems": [f"{res.result.type}: {getattr(err, 'message', '')}"]})
        else:
            base.update(parse_message(res.result.message, rows.loc[k]))
            cost += usage_cost(base["usage"], run["model"])
        recs.append(base)
    append_jsonl(REPLIES, recs)
    runs = read_jsonl(RUNS)
    for r in runs:
        if r["batch_id"] == run["batch_id"]:
            r["collected"] = True
    RUNS.write_text("".join(json.dumps(r) + "\n" for r in runs))
    n_prob = sum(bool(r["problems"]) for r in recs)
    n_warn = sum(bool(r["warnings"]) for r in recs)
    print(f"{run['batch_id']}: collected {len(recs)}: {n_prob} with problems, "
          f"{n_warn} with warnings; cost ${cost:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["show", "try", "dry-run", "submit", "status", "collect"])
    ap.add_argument("spec_id", nargs="?")
    ap.add_argument("--set", default="pilot", choices=["pilot", "all"])
    ap.add_argument("--model", default="sonnet", choices=sorted(MODELS))
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    a = ap.parse_args()
    {"show": cmd_show, "try": cmd_try, "dry-run": cmd_dry_run, "submit": cmd_submit,
     "status": cmd_status, "collect": cmd_collect}[a.cmd](a)


if __name__ == "__main__":
    main()
