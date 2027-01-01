"""Summarize step 7 output: work/windows/*.parquet + work/windows_stats.jsonl → work/windows_report.md."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "audit"))
from common import PERIODS, WORK  # noqa: E402
from stopping import BUDGET  # noqa: E402


def main():
    st = pd.read_json(WORK / "windows_stats.jsonl", lines=True).drop_duplicates("barcode", keep="last")
    sel = pd.read_parquet(WORK / "selection.parquet")
    w = pd.concat(pq.read_table(p, columns=["barcode", "n_tokens"]).to_pandas()
                  for p in sorted((WORK / "windows").glob("*.parquet")) if "n_tokens" in pq.read_schema(p).names)
    d = sel.merge(st, on="barcode", how="left")
    miss = d.missing.fillna(False).astype(bool) if "missing" in d else pd.Series(False, index=d.index)
    drop_cols = [c for c in d.columns if c.startswith("words_dropped_")]
    out = ["# Windows (step 7)", "",
           f"- Volumes {len(sel):,}; missing from the release {int(miss.sum())}; with no window "
           f"{int((d.windows.fillna(0) == 0).sum()):,}.",
           f"- Windows {len(w):,}; text tokens **{w.n_tokens.sum() / 1e9:.3f}B** (selection estimate "
           f"{sel.tokens.sum() / 1e9:.3f}B; budget {sum(BUDGET.values()) / 1e9:.2f}B).",
           f"- Mean window {w.n_tokens.mean():.0f} tokens; under 1,500: {(w.n_tokens < 1500).mean():.1%}.",
           f"- Volumes cut to their window cap: {(d.windows < d.windows_all).mean():.1%}.",
           f"- Dev split: {d[d.dev].tokens_y.sum() / 1e6:.1f}M tokens." if "tokens_y" in d else "", "",
           "## Words dropped (share of raw middle-matter words)", ""]
    raw = d.tok_raw.sum()
    for c in sorted(drop_cols):
        out.append(f"- {c.replace('words_dropped_', '').replace('_', ' ')}: {d[c].sum() / raw:.2%}")
    sft = d[d.is_sft_train]
    if "words_dropped_sft_overlap" in d:
        out.append(f"- SFT overlap per SFT volume: median {sft.words_dropped_sft_overlap.fillna(0).median():.0f} words, "
                   f"p90 {sft.words_dropped_sft_overlap.fillna(0).quantile(.9):.0f}")
    tok = "tokens_y" if "tokens_y" in d else "tokens"
    out += ["", "## By period", "", "| period | budget M | estimate M | actual M | ratio |", "|---|---:|---:|---:|---:|"]
    for p in PERIODS:
        g = d[d.period == p]
        est = g["tokens_x" if "tokens_x" in g else "tokens"].sum()
        act = g[tok].fillna(0).sum()
        out.append(f"| {p} | {BUDGET[p] / 1e6:.0f} | {est / 1e6:.0f} | {act / 1e6:.0f} | {act / est:.3f} |")
    (WORK / "windows_report.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
