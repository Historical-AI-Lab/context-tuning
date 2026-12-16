"""Summarize Stage 1b output (plan 1.8).

    python stage1b/report.py          # -> work/1b/report.md
"""
from __future__ import annotations

import json
import os

import pandas as pd

from common1b import PASSAGES, VOLUMES, W1B, check_frozen


def main():
    check_frozen()
    ps = pd.DataFrame([json.loads(l) for l in open(PASSAGES)])
    vols = pd.read_csv(VOLUMES, dtype={"barcode": str})
    st = json.load(open(os.path.join(W1B, "extract_stats.json")))
    s = st["stats"]
    vols["yielded"] = vols.barcode.str.upper().isin(set(ps.barcode))
    by = vols.groupby("stratum_genre").agg(drawn=("barcode", "size"), yielded=("yielded", "sum"))
    by["share"] = (by.yielded / by.drawn).round(3)
    dec = vols.groupby("decade").agg(drawn=("barcode", "size"), yielded=("yielded", "sum"))
    nsent = ps.sentences.map(len)
    md = ["# Stage 1b report\n",
          f"{s.get('passages', 0)} passages from {s.get('volumes', 0)} volumes read "
          f"({len(vols)} drawn).\n",
          "## Losses\n",
          f"- no paragraphs after filtering: {s.get('no_paragraphs', 0)}",
          f"- no window long enough: {s.get('no_window', 0)}",
          f"- every window rejected: {s.get('no_passing_window', 0)}",
          f"- near-duplicate pairs (later passage dropped): {s.get('minhash_pairs', 0)}",
          "\n## Windows\n",
          f"- sentences: median {nsent.median():.0f}, range {nsent.min()}–{nsent.max()}; "
          f"words: median {ps.n_words.median():.0f}, range {ps.n_words.min()}–{ps.n_words.max()}",
          f"- candidates ending on a paragraph break: "
          f"{s.get('cand_unsnapped_on_break', 0) / max(s.get('cand_unsnapped', 1), 1):.1%} "
          f"without snapping, {s.get('cand_on_break', 0) / max(s.get('cand', 1), 1):.1%} with "
          f"(chosen passages: {ps.ends_on_break.mean():.1%})",
          f"- candidate windows rejected: digits {s.get('reject_digits', 0)}, caps "
          f"{s.get('reject_caps', 0)} (of {s.get('cand', 0)})",
          "\n## Running heads\n",
          f"- removed in the volumes read: {s.get('heads_removed', 0)} (rule A "
          f"{s.get('heads_rule_A', 0)}, B {s.get('heads_rule_B', 0)}, C "
          f"{s.get('heads_rule_C', 0)})",
          f"- passages with at least one removal: {(ps.stripped.map(len) > 0).sum()}",
          "\n## Yield by genre stratum\n", by.to_markdown(),
          "\n## Yield by decade\n", dec.to_markdown()]
    out = os.path.join(W1B, "report.md")
    with open(out, "w") as f:
        f.write("\n".join(md) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
