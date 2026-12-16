"""Summarize Stage 2 specs (plan 4.8).

    python stage2/report.py              # -> work/2/report.md
    python stage2/report.py --set pilot  # -> work/2/pilot_report.md
"""
from __future__ import annotations

import argparse
import json
import os
import random

import pandas as pd

from build_specs import FIELDS, TEMPLATES, W2, cfg


def readable(sp: dict) -> str:
    meta = "; ".join(f"{k}: {v}" for k, v in sp["metadata"].items()) or "no metadata"
    return (f"- `{sp['spec_id']}` **{sp['answer_type']}** ({sp['response_mode']}), "
            f"template `{sp['template']}`, {meta}. Referent {sp['referent_date']}. "
            f"Proposed: \"{sp['proposed_question']}\"")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["pilot", "production"], default="production")
    a = ap.parse_args()
    pre = "" if a.set == "production" else "pilot_"
    specs = [json.loads(l) for l in open(os.path.join(W2, f"{pre}specs.jsonl"))]
    info = json.load(open(os.path.join(W2, f"{pre}build_info.json")))
    cells = [json.loads(l) for l in open(os.path.join(W2, f"{pre}cells.jsonl"))]
    df = pd.DataFrame(specs)
    for f in FIELDS:
        df[f] = df.metadata.map(lambda m: f in m)
    df["n_fields"] = df.metadata.map(len)
    rates = df.groupby("response_mode")[FIELDS].mean().round(3)
    tt = pd.crosstab(df.answer_type, df.template).reindex(columns=TEMPLATES, fill_value=0)
    types = sorted(df.answer_type.unique())
    filled = {tuple(x["cell"]) for x in cells}
    empty = [f"{t} × {ty}" for t in TEMPLATES for ty in types
             if (t, ty) not in filled and not (t == "header_past" and
                                               df[df.answer_type == ty].response_mode.iloc[0] == "performance")]
    md = [f"# Stage 2 report ({a.set})\n",
          f"{len(df)} specs from {info['n_opportunities']} opportunities. No-metadata share "
          f"{info['no_metadata']['before']:.1%} before adjustment, "
          f"{info['no_metadata']['after']:.1%} after.\n",
          "## Realized rate of each field, by response mode\n", rates.to_markdown(),
          "\n## Fields per spec\n", df.n_fields.value_counts().sort_index().to_markdown(),
          "\n## Date granularity (specs stating a date)\n",
          df.date_phrasing.value_counts(normalize=True).round(3).to_markdown(),
          "\n## Answer type × template\n", tt.to_markdown(),
          f"\n## Cells for 3a: {len(cells)} filled\n",
          "Possible but empty: " + (", ".join(empty) or "none") + ".\n",
          "\n## 20 random specs\n",
          *[readable(sp) for sp in random.Random(cfg()["seed"]).sample(specs, min(20, len(specs)))]]
    out = os.path.join(W2, f"{pre}report.md")
    with open(out, "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
