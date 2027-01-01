"""Screen terminus-bearing questions for use as dated refusals (v3-plan.md §4, step 6).

Candidates: every train and eval question in data/structured_instances.parquet (v2 cores,
which v3 doesn't change) with a terminus post quem in 1836-1929. One request per question.
The system prompt is abstention_screen_prompt.md (cached); replies use structured output.
Everything is appended to work/screen_replies.jsonl, stamped with model, effort and the
prompt hash.

    python structured-sft/v3/abstention_screen.py candidates           # count and write candidates.csv
    python structured-sft/v3/abstention_screen.py try <spec_id>        # one live call, printed
    python structured-sft/v3/abstention_screen.py submit               # Message Batches
    python structured-sft/v3/abstention_screen.py status
    python structured-sft/v3/abstention_screen.py collect
    python structured-sft/v3/abstention_screen.py report               # writes work/screen_report.md

Code checks that every content word of reason_phrase occurs in the question (case and
possessives ignored). A reply that fails the check is kept but marked phrase_ok = False.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SFT = HERE.parent
STRUCTURED = SFT / "data/structured_instances.parquet"
PROMPT = HERE / "abstention_screen_prompt.md"
WORK = HERE / "work"
REPLIES = WORK / "screen_replies.jsonl"
RUNS = WORK / "screen_runs.jsonl"
CANDIDATES = WORK / "candidates.csv"
DEV_SLICE = SFT.parent / "sft-experiments/data/dev_slice_v1.csv"
MODEL = "claude-opus-5-5"
EFFORT = "medium"
PRICE = {"input": 4.0, "output": 20.0, "cache_write_1h": 8.0, "cache_read": 0.20}
BATCH_DISCOUNT = 0.5
MAX_TOKENS = 8000
TPQ_MIN, TPQ_MAX = 1836, 1929
KINDS = ["word", "person", "event", "document", "institution", "other"]
SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["unanswerable", "answerable", "unclear"]},
        "reason_phrase": {"anyOf": [{"type": "string"}, {"type": "null"}]},
        "reason_kind": {"anyOf": [{"type": "string", "enum": KINDS}, {"type": "null"}]},
        "note": {"type": "string"},
    },
    "required": ["verdict", "reason_phrase", "reason_kind", "note"],
    "additionalProperties": False,
}
STOP = {"the", "a", "an", "of", "and", "in", "on", "at", "to", "for", "by", "with", "from"}


# --------------------------------------------------------------------------- inputs

def system_prompt() -> tuple[str, str]:
    t = PROMPT.read_text()
    return t, hashlib.sha256(t.encode()).hexdigest()[:10]


def candidates() -> pd.DataFrame:
    d = pd.read_parquet(STRUCTURED, columns=["spec_id", "barcode", "split", "voice_year", "period",
                                             "question_core", "terminus_post_quem", "form_named",
                                             "response_mode", "answer_type"])
    d = d[d.split.isin(["train", "eval"]) & d.terminus_post_quem.between(TPQ_MIN, TPQ_MAX)].copy()
    d["terminus_post_quem"] = d.terminus_post_quem.astype(int)
    dev = set(pd.read_csv(DEV_SLICE).iloc[:, 0])
    d["subset"] = d.split.where(~d.spec_id.isin(dev), "dev")
    return d.set_index("spec_id", drop=False)


def render_user(r) -> str:
    return f"terminus: {r.terminus_post_quem}\nvoice year: {r.voice_year}\nquestion: {r.question_core}"


def build_params(r, system: str) -> dict:
    return {
        "model": MODEL, "max_tokens": MAX_TOKENS,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
        "messages": [{"role": "user", "content": render_user(r)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
    }


def _words(s: str) -> set[str]:
    s = re.sub(r"['’]s\b", "", s.lower())
    return {w for w in re.findall(r"[a-z0-9]+", s) if w not in STOP}


def phrase_ok(reply: dict, question: str) -> bool:
    p = reply.get("reason_phrase")
    return p is None or _words(p) <= _words(question)


# --------------------------------------------------------------------------- bookkeeping

def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def append_jsonl(p: Path, recs: list[dict]):
    WORK.mkdir(exist_ok=True)
    with open(p, "a") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def done(h: str) -> set[str]:
    return {r["spec_id"] for r in read_jsonl(REPLIES) if r["prompt_hash"] == h and r["reply"]}


def usage_cost(u: dict, batch=True) -> float:
    c = (u["input_tokens"] * PRICE["input"] + u["output_tokens"] * PRICE["output"]
         + u["cache_read_input_tokens"] * PRICE["cache_read"]
         + u["cache_creation_input_tokens"] * PRICE["cache_write_1h"]) / 1e6
    return c * (BATCH_DISCOUNT if batch else 1)


def parse(msg, r) -> dict:
    u = msg.usage
    rec = {"stop_reason": msg.stop_reason, "reply": None, "phrase_ok": None,
           "usage": {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                     "cache_read_input_tokens": u.cache_read_input_tokens or 0,
                     "cache_creation_input_tokens": u.cache_creation_input_tokens or 0}}
    if msg.stop_reason != "end_turn":
        return rec
    try:
        rec["reply"] = json.loads("".join(b.text for b in msg.content if b.type == "text"))
    except json.JSONDecodeError:
        return rec
    rec["phrase_ok"] = phrase_ok(rec["reply"], r.question_core)
    return rec


# --------------------------------------------------------------------------- commands

def cmd_candidates(a):
    d = candidates()
    WORK.mkdir(exist_ok=True)
    d.drop(columns="spec_id").to_csv(CANDIDATES)
    print(f"{len(d)} candidates, {d.barcode.nunique()} volumes; {d.subset.value_counts().to_dict()}")


def cmd_try(a):
    import anthropic
    system, h = system_prompt()
    r = candidates().loc[a.spec_id]
    msg = anthropic.Anthropic().messages.create(**build_params(r, system))
    rec = parse(msg, r)
    print(render_user(r), "\n", json.dumps(rec, indent=1, ensure_ascii=False))
    print(f"cost (unbatched): ${usage_cost(rec['usage'], batch=False):.4f}")


def cmd_submit(a):
    import anthropic
    system, h = system_prompt()
    if [r for r in read_jsonl(RUNS) if not r["collected"]]:
        sys.exit("a batch is not collected yet")
    d = candidates()
    ids = [k for k in d.index if k not in done(h)]
    if not ids:
        sys.exit("nothing pending")
    reqs = [{"custom_id": k.replace(":", "__"), "params": build_params(d.loc[k], system)} for k in ids]
    mb = anthropic.Anthropic().messages.batches.create(requests=reqs)
    append_jsonl(RUNS, [{"model": MODEL, "effort": EFFORT, "prompt_hash": h, "batch_id": mb.id,
                         "n": len(reqs), "submitted": time.time(), "collected": False}])
    print(f"submitted {len(reqs)} requests as {mb.id}")


def cmd_status(a):
    import anthropic
    c = anthropic.Anthropic()
    for run in read_jsonl(RUNS)[-3:]:
        mb = c.messages.batches.retrieve(run["batch_id"])
        rc = mb.request_counts
        print(f"{run['batch_id']}: {mb.processing_status}; succeeded {rc.succeeded}, "
              f"errored {rc.errored}, processing {rc.processing}; collected {run['collected']}")


def cmd_collect(a):
    import anthropic
    c = anthropic.Anthropic()
    runs = read_jsonl(RUNS)
    d = candidates()
    for run in runs:
        if run["collected"]:
            continue
        if c.messages.batches.retrieve(run["batch_id"]).processing_status != "ended":
            print(f"{run['batch_id']} not ended")
            continue
        recs, cost = [], 0.0
        for res in c.messages.batches.results(run["batch_id"]):
            k = res.custom_id.replace("__", ":")
            base = {"spec_id": k, "model": run["model"], "effort": run["effort"],
                    "prompt_hash": run["prompt_hash"], "batch_id": run["batch_id"], "collected": time.time()}
            if res.result.type != "succeeded":
                base.update({"reply": None, "phrase_ok": None, "usage": None, "stop_reason": res.result.type})
            else:
                base.update(parse(res.result.message, d.loc[k]))
                cost += usage_cost(base["usage"])
            recs.append(base)
        append_jsonl(REPLIES, recs)
        run["collected"] = True
        print(f"{run['batch_id']}: {len(recs)} replies, {sum(r['reply'] is None for r in recs)} failed; ${cost:.2f}")
    RUNS.write_text("".join(json.dumps(r) + "\n" for r in runs))


def screened() -> pd.DataFrame:
    _, h = system_prompt()
    reps = {r["spec_id"]: r for r in read_jsonl(REPLIES) if r["prompt_hash"] == h and r["reply"]}
    d = candidates()
    d = d[d.index.isin(reps)].copy()
    for f in ["verdict", "reason_phrase", "reason_kind", "note"]:
        d[f] = [reps[k]["reply"][f] for k in d.index]
    d["phrase_ok"] = [reps[k]["phrase_ok"] for k in d.index]
    return d


def cmd_report(a):
    d = screened()
    d["stratum"] = pd.cut(d.terminus_post_quem, [1835, 1859, 1879, 1899, 1929],
                          labels=["1836-59", "1860-79", "1880-99", "1900-29"])
    ok = d[(d.verdict == "unanswerable") & d.phrase_ok & d.form_named.isna()]
    L = ["# Abstention screen", "", f"{len(d)} screened of {len(candidates())} candidates.", "",
         "| verdict | questions |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in d.verdict.value_counts().items()]
    L += ["", f"Usable (unanswerable, phrase check passed, no named form): {len(ok)} questions, "
          f"{ok.barcode.nunique()} volumes. Phrase check failed: {int((d.phrase_ok == False).sum())}.", "",  # noqa: E712
          "| terminus | usable questions | usable volumes | quota |", "|---|---:|---:|---:|"]
    quota = {"1836-59": 40, "1860-79": 60, "1880-99": 60, "1900-29": 90}
    for s, q in quota.items():
        g = ok[ok.stratum == s]
        L.append(f"| {s} | {len(g)} | {g.barcode.nunique()} | {q} |")
    L += ["", f"Usable by subset (volumes): {ok.drop_duplicates('barcode').subset.value_counts().to_dict()}",
          f"Reason phrase given: {ok.reason_phrase.notna().sum()}; kinds: {ok.reason_kind.value_counts().to_dict()}", "",
          "## Sample of 'answerable' verdicts", ""]
    for _, r in d[d.verdict == "answerable"].sample(min(15, (d.verdict == "answerable").sum()), random_state=1).iterrows():
        L.append(f"- ({r.terminus_post_quem}) {r.question_core} — *{r.note}*")
    L += ["", "## Sample of usable questions", ""]
    for _, r in ok.sample(min(25, len(ok)), random_state=1).iterrows():
        L.append(f"- ({r.terminus_post_quem}) {r.question_core} → **{r.reason_phrase}** ({r.reason_kind})")
    (WORK / "screen_report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["candidates", "try", "submit", "status", "collect", "report"])
    ap.add_argument("spec_id", nargs="?")
    a = ap.parse_args()
    {"candidates": cmd_candidates, "try": cmd_try, "submit": cmd_submit, "status": cmd_status,
     "collect": cmd_collect, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
