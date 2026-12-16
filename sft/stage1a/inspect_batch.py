"""Render passages, the literal requests and (once collected) the replies as markdown.

    python stage1a/inspect_batch.py --batch 1                 # -> work/1a/inspect_batch01.md
    python stage1a/inspect_batch.py --passages ID ID --out work/1a/example_requests.md

Each passage shows the exact user message sent, and each reply shows the JSON with the
spans quoted back from the passage, so a human can check them. Suspected indiscriminate
short facts (anchor is a number or proper name, fit partial) are marked.

Plan: sft/stage0-1a-plan.md, 3.7. (Named inspect_batch.py: `inspect` shadows the stdlib.)
"""
from __future__ import annotations

import argparse
import json
import os
import re

from common1a import W1A, cfg
from run_discovery import (attempts_by_passage, load_batches,
                           load_passages, systems_now, user_text)


def quote(sents: list[str], span) -> str:
    if not span:
        return ""
    a, b = span
    return " ".join(f"#{i} {sents[i - 1]}" for i in range(a, b + 1) if 1 <= i <= len(sents))


def suspect_short_fact(o: dict) -> bool:
    return (o.get("answer_type") == "short fact" and o.get("fit") == "partial"
            and bool(re.fullmatch(r"[\d,.\s£$]+|([A-Z][\w'.-]*\s?)+", o.get("anchor", "").strip())))


def render(pids: list[str], blind_of: dict, c: dict, all_prompts: bool = False) -> str:
    passages = load_passages()
    systems = systems_now()
    att = attempts_by_passage()
    if not all_prompts:   # the latest reply only, whichever prompt produced it
        att = {pid: rs[-1:] for pid, rs in att.items()}
    api = c["api"]
    out = [f"# Discovery requests and replies\n",
           f"Model `{api['model']}`, effort `{api['effort']}`, adaptive thinking, structured "
           f"output (schema in `stage1a/schema.py`). System prompt: "
           f"`codebook/rendered/system_discovery_{systems[False][1]}.md` "
           f"(blind: `system_blind_{systems[True][1]}.md`), sent first and cached. "
           + ("Every reply is shown, from every prompt version.\n" if all_prompts else
              "Only the latest reply to each passage is shown; its prompt version is given "
              "with it.\n")]
    for pid in pids:
        p = passages[pid]
        blind = bool(blind_of.get(pid, False))
        f = p["flags"]
        out.append(f"\n---\n\n## {pid}{'  (BLIND)' if blind else ''}\n")
        out.append(f"{p['n_words']} words, {len(p['sentences'])} sentences, paragraphs "
                   f"{p['para_range'][0]}-{p['para_range'][1] - 1} of {p['n_paras_volume']} "
                   f"(position {p['position']:.2f}). 1c flags: "
                   f"{', '.join(f['fails']) or 'pass'} (digits {f['digit_density']}, caps "
                   f"{f['caps_share']}, dict {f['dict_rate']}, bpb {f['mean_bpb']})\n")
        out.append("**User message, verbatim:**\n\n```text\n" + user_text(p) + "```\n")
        for r in att.get(pid, []):
            out.append(f"**Reply** (attempt {r['attempt']}, prompt `{r['codebook_hash']}`, "
                       f"stop `{r['stop_reason']}`, "
                       f"tokens in/out {r['usage'] and r['usage']['input_tokens']}/"
                       f"{r['usage'] and r['usage']['output_tokens']}, cache read "
                       f"{r['usage'] and r['usage']['cache_read_input_tokens']}):\n")
            if r["problems"]:
                out.append("Problems: " + "; ".join(r["problems"]) + "\n")
            for o in r.get("dropped", []):
                out.append(f"Dropped: **{o['answer_type']}** ({o['fit']}) — *{o['question']}* "
                           f"(no period contrast): {quote(p['sentences'], o['span'])}\n")
            if r["response"] is not None:
                out.append("```json\n" + json.dumps(r["response"], indent=1,
                                                     ensure_ascii=False) + "\n```\n")
                for o in r["response"]["opportunities"]:
                    mark = "  ⚠ suspect short fact" if suspect_short_fact(o) else ""
                    new = " [NEW]" if o.get("new") else ""
                    out.append(f"- **{o['answer_type']}**{new} ({o['fit']}, {o['standalone']})"
                               f" — *{o['question']}*{mark}")
                    if o.get("context_span"):
                        out.append(f"  - context: {quote(p['sentences'], o['context_span'])}")
                    out.append(f"  - answer: {quote(p['sentences'], o['span'])}")
                    if o.get("period_contrast"):
                        out.append(f"  - period contrast: {o['period_contrast']}")
                    if o.get("why_not_existing"):
                        out.append(f"  - why not existing: {o['why_not_existing']}")
                out.append("")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--batch", type=int)
    ap.add_argument("--passages", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--all-prompts", action="store_true",
                    help="also show replies from earlier prompt versions")
    a = ap.parse_args()
    c = cfg()
    b = load_batches() if os.path.exists(os.path.join(W1A, "batches.csv")) else None
    blind_of = b.set_index("passage_id").blind.to_dict() if b is not None else {}
    if a.batch:
        pids = sorted(b[b.batch == a.batch].passage_id)
        out = a.out or os.path.join(W1A, f"inspect_batch{a.batch:02d}.md")
    else:
        pids = a.passages
        out = a.out or os.path.join(W1A, "inspect_passages.md")
    with open(out, "w") as f:
        f.write(render(pids, blind_of, c, a.all_prompts))
    print(f"{len(pids)} passages -> {out}")


if __name__ == "__main__":
    main()
