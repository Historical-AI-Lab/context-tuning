"""Step 5d: two-label choice test for disputed genres (user, 2026-12-30).

The first audit rejected a label and suggested one from another grid group. A "confirm" of
the suggestion in a fresh request proved uninformative (the model agrees with itself). Here
the auditor sees both labels, in seeded random order as A and B, and chooses:
  A / B      that label fits and the other does not
  both       both are defensible descriptions of the book
  neither    neither fits
The genre label list and rules P1 and S1 come from codebook.md, so definitions stay in step.

    $PY cpt/audit/choice.py submit --set second_calib     # sets are audit/waves/<name>.parquet
    $PY cpt/audit/choice.py collect --set second_calib
    $PY cpt/audit/choice.py score                         # calibration against the pilot's gold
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
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from auditor import BATCH_SIZE, CODEBOOK, MAX_TOKENS, MODELS, append_jsonl, read_jsonl, usage_cost  # noqa: E402
from common import stable_unit  # noqa: E402

WORK = HERE / "work"
REPLIES = WORK / "choice_replies.jsonl"
RUNS = WORK / "choice_runs.jsonl"
SEED = "cpt-choice-20261230"
SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string"},
                   "choice": {"type": "string", "enum": ["A", "B", "both", "neither"]}},
    "required": ["reason", "choice"], "additionalProperties": False,
}

INTRO = """# Choosing between two genre labels

You help label books published in Britain and North America between 1831 and 1930. Two
cataloguers disagree about one book's genre. You get the catalog record, the book's front
matter (title page, preface, contents; often with OCR errors and library stamps) and two
excerpts from the middle of the book, and the two labels, called A and B. The order of A and B
means nothing.

Decide which label describes the book as a whole:
- `A` or `B`: that label fits and the other does not.
- `both`: each label is a fair description of this book (a memoir of a minister can be
  biography and religion). Use this only when you would accept either label printed on the book.
- `neither`: neither label fits.

Judge the whole book, not one excerpt. Give a one-sentence `reason` naming the evidence first.
Where the rules below say to confirm or reject a label, read that as accepting or rejecting it
here; where a rule accepts two labels for the same book, answer `both`.

"""


def system_prompt() -> tuple[str, str]:
    cb = CODEBOOK.read_text()
    labels = re.search(r"## Genre labels.*?(?=\n## Rules)", cb, re.S).group(0)
    rules = "\n\n".join(re.search(rf"\*\*{k}\..*?(?=\n\n\*\*|\n## )", cb, re.S).group(0) for k in ["P1", "S1"])
    text = INTRO + labels.replace("If the broad genre is right but the subtype is wrong, answer `reject` and give the better label\nas the alternative (the broad genre alone, if no subtype fits).", "") + "\n## Rules\n\n" + rules + "\n"
    return text, hashlib.sha256(text.encode()).hexdigest()[:10]


def ab(r) -> tuple[str, str, bool]:
    """(A, B, flipped): flipped means A is the suggestion, B the first label."""
    flip = stable_unit(r.barcode, SEED) < 0.5
    return (r.proposed_genre, r.first_label, True) if flip else (r.first_label, r.proposed_genre, False)


def render_user(r) -> str:
    val = lambda x: "—" if x is None or (isinstance(x, float) and pd.isna(x)) or x == "" else x
    a, b, _ = ab(r)
    return "\n".join([f"title: {val(r.title)}", f"author: {val(r.author_display)}",
                      f"date: {val(r.publication_date)}", f"LC class: {val(r.lc_class)}",
                      f"label A: {a}", f"label B: {b}", "", "FRONT MATTER:", val(r.front), "",
                      "EXCERPT 1:", val(r.excerpt1), "", "EXCERPT 2:", val(r.excerpt2)])


def params(r, model, effort, system) -> dict:
    return {"model": model, "max_tokens": MAX_TOKENS,
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
            "messages": [{"role": "user", "content": render_user(r)}], "thinking": {"type": "adaptive"},
            "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": SCHEMA}}}


def rows(set_name) -> pd.DataFrame:
    return pd.read_parquet(HERE / f"waves/{set_name}.parquet").set_index("barcode", drop=False)


def cmd_submit(a):
    import anthropic
    system, h = system_prompt()
    d = rows(a.set)
    done = {r["barcode"] for r in read_jsonl(REPLIES) if r["set"] == a.set and r["prompt_hash"] == h and r["reply"]}
    ids = [b for b in d.index if b not in done]
    client = anthropic.Anthropic()
    for i in range(0, len(ids), BATCH_SIZE):
        reqs = [{"custom_id": b, "params": params(d.loc[b], MODELS[a.model], a.effort, system)} for b in ids[i:i + BATCH_SIZE]]
        mb = client.messages.batches.create(requests=reqs)
        append_jsonl(RUNS, [{"set": a.set, "model": MODELS[a.model], "effort": a.effort, "prompt_hash": h,
                             "batch_id": mb.id, "n": len(reqs), "collected": False}])
        print(f"submitted {len(reqs)} as {mb.id}")


def cmd_collect(a):
    import anthropic
    client = anthropic.Anthropic()
    runs = read_jsonl(RUNS)
    for run in [r for r in runs if r["set"] == a.set and not r["collected"]]:
        while client.messages.batches.retrieve(run["batch_id"]).processing_status != "ended":
            time.sleep(30)
        recs, cost = [], 0.0
        for res in client.messages.batches.results(run["batch_id"]):
            rec = {"barcode": res.custom_id, **{k: run[k] for k in ["set", "model", "effort", "prompt_hash"]}, "reply": None}
            if res.result.type == "succeeded":
                m = res.result.message
                u = {"input_tokens": m.usage.input_tokens, "output_tokens": m.usage.output_tokens,
                     "cache_read_input_tokens": m.usage.cache_read_input_tokens or 0,
                     "cache_creation_input_tokens": m.usage.cache_creation_input_tokens or 0}
                cost += usage_cost(u, run["model"])
                if m.stop_reason == "end_turn":
                    rec["reply"] = json.loads("".join(b.text for b in m.content if b.type == "text"))
            recs.append(rec)
        append_jsonl(REPLIES, recs)
        run["collected"] = True
        print(f"{run['batch_id']}: {len(recs)} replies, {sum(r['reply'] is None for r in recs)} failed, ${cost:.2f}")
    RUNS.write_text("".join(json.dumps(r) + "\n" for r in runs))


def outcomes(set_name) -> pd.DataFrame:
    """Per volume: which label won (first / suggestion / both / neither)."""
    _, h = system_prompt()
    rep = {r["barcode"]: r["reply"] for r in read_jsonl(REPLIES)
           if r["set"] == set_name and r["prompt_hash"] == h and r["reply"]}
    d = rows(set_name)
    d = d[d.barcode.isin(rep)].copy()
    out = []
    for r in d.itertuples():
        _, _, flip = ab(r)
        c = rep[r.barcode]["choice"]
        out.append({"A": "suggestion" if flip else "first", "B": "first" if flip else "suggestion"}.get(c, c))
    d["winner"] = out
    d["choice_reason"] = d.barcode.map(lambda b: rep[b]["reason"])
    return d


def cmd_score(a):
    import stopping as S
    d = outcomes("second_calib")
    gold = pd.read_parquet(HERE / "pilot/sample.parquet").set_index("barcode").gold_genre
    d["gold"] = d.barcode.map(gold)
    d["sugg_ok"] = d.proposed_genre.map(S.group_of) == d.gold.map(S.group_of)
    d["first_ok"] = d.first_label.map(S.group_of) == d.gold.map(S.group_of)
    print(pd.crosstab(d.winner, [d.sugg_ok, d.first_ok], margins=True))
    w = d[d.winner == "suggestion"]
    print(f"\nadopt suggestion when it wins: precision {w.sugg_ok.mean():.1%} ({w.sugg_ok.sum()}/{len(w)}); "
          f"recall of right suggestions {w.sugg_ok.sum()}/{d.sugg_ok.sum()}")
    b = d[d.winner.isin(["suggestion", "both"])]
    print(f"adopt when suggestion wins or both: precision {b.sugg_ok.mean():.1%} ({b.sugg_ok.sum()}/{len(b)})")
    f = d[d.winner == "first"]
    print(f"first label wins: {len(f)}; first label right in {f.first_ok.sum()}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["submit", "collect", "score", "show"])
    ap.add_argument("--set", default="second_calib")
    ap.add_argument("--model", default="sonnet", choices=sorted(MODELS))
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    a = ap.parse_args()
    if a.cmd == "show":
        s, h = system_prompt()
        print(s, "\nhash", h, "\n----\n", render_user(rows(a.set).iloc[0]))
        return
    {"submit": cmd_submit, "collect": cmd_collect, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
