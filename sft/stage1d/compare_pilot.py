"""Compare pilot replies (production prompt) with the discovery replies to the same passages.

    python stage1d/compare_pilot.py          # -> work/1d/pilot_compare.md

For each pilot passage: the passage, the latest discovery reply and the pilot reply, side by
side, with spans quoted back. Passages whose referent_date differs from the publication date
come first. Plan: sft/stage1b-2-plan.md, 2.3.
"""
from __future__ import annotations

import json
import os
from collections import Counter

from run_tagging import W1D, WORK, cfg, load_passages, paths, read_jsonl
from render import render_production
from schema1d import referent_year


def quote(sents, span):
    if not span:
        return ""
    a, b = span
    return " ".join(f"#{i} {sents[i - 1]}" for i in range(a, b + 1) if 1 <= i <= len(sents))


def opp_lines(o, sents):
    fl = f"{o['answer_type']} ({o['fit']}, {o['standalone']})"
    extra = f" — contrast: {o['period_contrast']}" if o.get("period_contrast") else ""
    ctx = f"\n    - context: {quote(sents, o['context_span'])}" if o.get("context_span") else ""
    return (f"  - **{fl}** {o['span']} *{o['anchor']}*{extra}\n    - Q: {o['question']}\n"
            f"    - A: {quote(sents, o['span'])[:600]}{ctx}")


def main():
    c = cfg()
    passages = load_passages("pilot", c)
    h = render_production()[1]
    pilot = {r["passage_id"]: r for r in read_jsonl(paths("pilot")["tags"])
             if r["prompt_hash"] == h and r["response"]}
    disc = {}
    for r in read_jsonl(os.path.join(WORK, "1a", "proposals.jsonl")):
        if r["response"]:
            disc[r["passage_id"]] = r
    def differs(pid):
        r = pilot.get(pid)
        return r and referent_year(r["response"]["referent_date"]) != int(passages[pid]["meta"]["date"])
    order = sorted(passages, key=lambda pid: (not differs(pid), pid))
    t_old, t_new = Counter(), Counter()
    for pid in passages:
        if pid in disc:
            t_old.update(o["answer_type"] for o in disc[pid]["response"]["opportunities"])
        if pid in pilot:
            t_new.update(o["answer_type"] for o in pilot[pid]["response"]["opportunities"])
    md = [f"# Pilot: production prompt `{h}` vs discovery replies\n",
          f"{len(pilot)} of {len(passages)} pilot passages answered. Opportunities: discovery "
          f"{sum(t_old.values())}, pilot {sum(t_new.values())}.\n",
          "| type | discovery | pilot |", "|---|---|---|",
          *[f"| {t} | {t_old.get(t, 0)} | {t_new.get(t, 0)} |"
            for t in sorted(set(t_old) | set(t_new), key=lambda t: -t_new.get(t, 0))],
          ""]
    for pid in order:
        p = passages[pid]
        s = p["sentences"]
        m = p["meta"]
        md.append(f"\n---\n\n## {pid}: {m.get('title')} ({m.get('date')}, {m.get('genre') or 'no genre'})\n")
        md.append(" ".join(f"#{i + 1} {x}" for i, x in enumerate(s))[:3000] + "\n")
        r = pilot.get(pid)
        if r:
            resp = r["response"]
            md.append(f"**Pilot** — referent_date `{resp['referent_date']}`"
                      + (f"; reject: {resp['reject_reason']}" if not resp["opportunities"] else "")
                      + (f"; problems: {r['problems']}" if r["problems"] else ""))
            md += [opp_lines(o, s) for o in resp["opportunities"]]
        else:
            md.append("**Pilot** — no reply")
        d = disc.get(pid)
        if d:
            resp = d["response"]
            md.append(f"\n**Discovery** (`{d['codebook_hash']}`)"
                      + (f"; reject: {resp['reject_reason']}" if not resp["opportunities"] else ""))
            md += [opp_lines(o, s) for o in resp["opportunities"]]
    out = os.path.join(W1D, "pilot_compare.md")
    with open(out, "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
