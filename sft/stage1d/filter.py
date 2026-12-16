"""Turn tagging replies into one row per usable opportunity (plan 3.2).

    python stage1d/filter.py                 # production -> work/1d/production_opportunities.jsonl
    python stage1d/filter.py --set pilot     # pilot      -> work/1d/pilot_opportunities.jsonl

Takes the latest valid reply per passage under the current production prompt and discards:
  - every description with fit == partial;
  - every opportunity of a passage whose referent year is outside 1831-1930;
  - short facts without a period contrast (already pruned at collect).
Writes <set>_report.md beside the output.
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter

import pandas as pd

from run_tagging import W1D, WORK, cfg, load_passages, paths, read_jsonl
from render import render_production
from schema1d import referent_year


def latest_valid(set_: str, h: str) -> dict[str, dict]:
    out = {}
    for r in read_jsonl(paths(set_)["tags"]):
        if r["prompt_hash"] == h and not r["problems"]:
            out[r["passage_id"]] = r
    return out


def filter_set(set_: str, c: dict) -> tuple[list[dict], dict]:
    fc = c["filter"]
    passages = load_passages(set_, c)
    h = render_production()[1]
    replies = latest_valid(set_, h)
    rows, st = [], Counter()
    raw_types, dropped = Counter(), Counter()
    years = []
    for pid, r in replies.items():
        p = passages[pid]
        resp = r["response"]
        ry = referent_year(resp["referent_date"])
        pub = p.get("pub_date") or int(p["meta"]["date"])
        years.append({"passage_id": pid, "pub": pub, "referent": ry,
                      "referent_date": resp["referent_date"]})
        opps = resp["opportunities"]
        st["passages"] += 1
        st["empty"] += not opps
        for o in opps:
            raw_types[o["answer_type"]] += 1
        if not (fc["referent_min"] <= ry <= fc["referent_max"]):
            st["passages_out_of_range"] += 1
            dropped["referent out of range"] += len(opps)
            continue
        for k, o in enumerate(opps):
            if o["fit"] == "partial" and o["answer_type"] in fc["drop_partial"]:
                dropped[f"partial {o['answer_type']}"] += 1
                continue
            rows.append({"opp_id": f"{pid}:{k}", "passage_id": pid, "barcode": p["barcode"],
                         **o, "referent_date": resp["referent_date"], "referent_year": ry,
                         "publication_date": pub})
    return rows, {"stats": st, "raw_types": raw_types, "dropped": dropped, "years": years,
                  "n_passages_set": len(passages), "n_replies": len(replies), "hash": h}


def report(set_: str, rows: list[dict], info: dict) -> str:
    st, raw = info["stats"], info["raw_types"]
    kept = Counter(r["answer_type"] for r in rows)
    disc = {"description": 18.2, "causal explanation": 14.1, "narration": 11.7,
            "judgment": 9.6, "argument": 9.4, "verse": 5.7, "comparison": 5.6, "rule": 4.8,
            "recommendation": 4.5, "procedure": 3.5, "short fact": 3.5, "definition": 2.9,
            "classification scheme": 2.2, "exhortation": 1.8, "reply": 1.2, "letter": 0.5}
    tr = sum(raw.values()) or 1
    tk = sum(kept.values()) or 1
    lines = ["| type | raw | raw % | kept | kept % | discovery 1-3 % |", "|---|---|---|---|---|---|"]
    for t in sorted(set(raw) | set(disc), key=lambda t: -raw.get(t, 0)):
        lines.append(f"| {t} | {raw.get(t, 0)} | {100 * raw.get(t, 0) / tr:.1f} | "
                     f"{kept.get(t, 0)} | {100 * kept.get(t, 0) / tk:.1f} | {disc.get(t, '')} |")
    y = pd.DataFrame(info["years"])
    diff = y[y.referent != y.pub] if len(y) else y
    md = [f"# Stage 1d filter report ({set_})\n",
          f"Prompt `{info['hash']}`. {info['n_replies']} valid replies for "
          f"{info['n_passages_set']} passages; {st['empty']} empty "
          f"({st['empty'] / max(st['passages'], 1):.1%}). {sum(raw.values())} opportunities "
          f"proposed ({sum(raw.values()) / max(st['passages'], 1):.2f} per passage), "
          f"{len(rows)} kept.\n",
          "## Dropped\n", *[f"- {k}: {v}" for k, v in info["dropped"].items()],
          f"- passages with referent year out of range: {st['passages_out_of_range']}",
          "\n## Answer types\n", *lines,
          f"\n## Referent dates that differ from publication ({len(diff)})\n"]
    for r in diff.itertuples() if len(diff) else []:
        md.append(f"- `{r.passage_id}`: published {r.pub}, referent `{r.referent_date}`")
    return "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["pilot", "production"], default="production")
    a = ap.parse_args()
    c = cfg()
    rows, info = filter_set(a.set, c)
    os.makedirs(W1D, exist_ok=True)
    out = os.path.join(W1D, f"{a.set}_opportunities.jsonl")
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(W1D, f"{a.set}_report.md"), "w") as f:
        f.write(report(a.set, rows, info))
    print(f"{len(rows)} opportunities -> {out}")


if __name__ == "__main__":
    main()
