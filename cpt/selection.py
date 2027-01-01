"""Step 6: volume selection (plan §3.3, §4.4, §5.5).

Input: work/labels_v1.parquet, volumes within the author cap.
- Tokens per volume: expected window tokens (expected_tokens): clean tokens × 0.99, capped at the
  volume's window cap × 1,851. v0 of this step capped at 96k / 64k and came in 5% short
  (work/selection_v0.parquet); the top-up is a strict superset of v0.
- Stratum: period × grid group. The group is the printable v1 genre's group; for volumes with no
  printable genre, the v0 rule label's group (so text keeps its natural mix even when the label
  is withheld), else "unassigned".
- Allocation within a period: ∝ supply^0.75, water-filled (stopping.allocate).
- Fill order within a stratum: SFT train volumes, then a seeded 15% of printable-juvenile volumes
  (the plan's oversampling: without it juveniles get 3.8% of tokens, with all of them first 5.9%;
  target about 4%), then volumes with a printable genre, then the rest;
  seeded random order inside each tier. A stratum takes volumes until its allocation is met.
- Dev split: about 1% of selected volumes, chosen by author group (author-disjoint from
  training), never SFT volumes.

    $PY cpt/selection.py        # writes work/selection.parquet and work/selection_report.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "audit"))
from common import PERIODS, WORK, cpt_held_cells, stable_unit  # noqa: E402
from stopping import BUDGET, TOK_PER_WORD, allocate  # noqa: E402

SEED = "cpt-select-20261230"
DEV_SHARE = 0.01
PRINTABLE = {"gold", "trusted"}
JUVENILE_TARGET = 0.04
WINDOW_MEAN = 1851       # measured in the first windows run (2026-12-30)
UNCAPPED_RATIO = 0.99    # actual / estimated tokens for volumes under their window cap, same run
JUVENILE_PRIORITY = 0.15   # seeded share of printable juveniles moved ahead; tuned so juvenile ≈ 4% of tokens


def expected_tokens(d: pd.DataFrame) -> pd.Series:
    """Window tokens a volume will yield: clean-token estimate × the measured ratio, capped at
    its window cap × the measured mean window (48 windows before 1851 and after 1922, else 32)."""
    r = d.decade.map(TOK_PER_WORD).fillna(1.0)
    cap = np.where((d.year <= 1850) | (d.year >= 1923), 48, 32) * WINDOW_MEAN
    return pd.Series(np.minimum(d.word_count_gen * r * UNCAPPED_RATIO, cap), index=d.index)


def prepare() -> pd.DataFrame:
    L = pd.read_parquet(WORK / "labels_v1.parquet")
    c = L[L.within_author_cap].copy()
    c["tokens"] = expected_tokens(c)
    c["genre_printable"] = c.genre_tier_v1.isin(PRINTABLE)
    c["juvenile_printable"] = c.audience_value_v1.eq("juvenile") & c.audience_tier_v1.isin(PRINTABLE)
    c["stratum_group"] = c.best_group_v1.where(c.genre_printable, c.best_group).fillna("unassigned")
    c["u"] = c.barcode.map(lambda b: stable_unit(b, SEED))
    pri = c.juvenile_printable & c.barcode.map(lambda b: stable_unit(b, SEED + ":juv") < JUVENILE_PRIORITY)
    c["tier"] = np.select([c.is_sft_train, pri, c.genre_printable], [0, 1, 2], 3)
    return c


def select(c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    picked, alloc_rows = [], []
    for p in PERIODS:
        cp = c[c.period == p]
        supply = cp.groupby("stratum_group").tokens.sum()
        a = allocate(supply, BUDGET[p])
        for g, target in a.items():
            s = cp[cp.stratum_group == g].sort_values(["tier", "u"])
            before = s.tokens.cumsum() - s.tokens          # tokens already taken before this volume
            take = s[before < target - 1]
            picked.append(take)
            alloc_rows.append({"period": p, "group": g, "supply": supply[g], "alloc": target,
                               "selected": take.tokens.sum(), "volumes": len(take)})
    sel = pd.concat(picked)
    return sel, pd.DataFrame(alloc_rows)


def dev_split(sel: pd.DataFrame) -> pd.Series:
    """Author groups drawn by seeded hash until ~1% of volumes; groups containing SFT volumes excluded."""
    sft_groups = set(sel.loc[sel.is_sft_train, "author_group"])
    groups = sel[~sel.author_group.isin(sft_groups)].groupby("author_group").size()
    order = sorted(groups.index, key=lambda g: stable_unit(str(g), SEED + ":dev"))
    want, n, dev = DEV_SHARE * len(sel), 0, set()
    for g in order:
        if n >= want:
            break
        dev.add(g)
        n += groups[g]
    return sel.author_group.isin(dev)


def report(c, sel, A) -> str:
    held = cpt_held_cells()
    tot = sel.tokens.sum()
    out = ["# Volume selection (step 6)", "",
           f"Selected **{len(sel):,} volumes, {tot / 1e9:.3f}B clean tokens** "
           f"(budget {sum(BUDGET.values()) / 1e9:.2f}B) from {len(c):,} within the author cap.",
           f"Dev split: {sel.dev.sum():,} volumes ({sel[sel.dev].tokens.sum() / 1e6:.1f}M tokens), author-disjoint, no SFT volumes.",
           "", "## By period", "",
           "| period | budget M | selected M | volumes | genre printable (tokens) | juvenile (tokens) | SFT volumes |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for p in PERIODS:
        s = sel[sel.period == p]
        t = s.tokens.sum()
        out.append(f"| {p} | {BUDGET[p] / 1e6:.0f} | {t / 1e6:.0f} | {len(s):,} | "
                   f"{s.loc[s.genre_printable, 'tokens'].sum() / t:.1%} | "
                   f"{s.loc[s.juvenile_printable, 'tokens'].sum() / t:.1%} | {s.is_sft_train.sum():,} |")
    gp = sel.loc[sel.genre_printable, "tokens"].sum() / tot
    jv = sel.loc[sel.juvenile_printable, "tokens"].sum() / tot
    out += ["", f"- Genre printable on **{gp:.1%}** of selected tokens; juvenile on **{jv:.1%}** "
            f"(target ≈ {JUVENILE_TARGET:.0%}; {sel.juvenile_printable.sum():,} volumes of "
            f"{c.juvenile_printable.sum():,} available).",
            f"- SFT train volumes selected: {sel.is_sft_train.sum():,} of {c.is_sft_train.sum():,} in the pool.",
            f"- Volumes longer than their per-volume cap (contribute a middle run): "
            f"{(sel.tokens < sel.word_count_gen * 0.9).mean():.1%}."]
    for f in ["date", "audience", "gender", "nationality", "occupation"]:
        col = f + "_tier_v1"
        out.append(f"- {f} printable on {sel.loc[sel[col].isin(PRINTABLE), 'tokens'].sum() / tot:.1%} of tokens")
    out += ["", "## Strata", "",
            "Allocation ∝ supply^0.75 within each period, water-filled; * marks a model-G held-out cell.", "",
            "| period | group | supply M | alloc M | selected M | volumes | fill | genre printable |",
            "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in A.sort_values(["period", "alloc"], ascending=[True, False]).itertuples():
        s = sel[(sel.period == r.period) & (sel.stratum_group == r.group)]
        gpr = s.loc[s.genre_printable, "tokens"].sum() / max(s.tokens.sum(), 1)
        star = " *" if (r.group, r.period) in held else ""
        out.append(f"| {r.period} | {r.group}{star} | {r.supply / 1e6:.1f} | {r.alloc / 1e6:.1f} | "
                   f"{r.selected / 1e6:.1f} | {r.volumes:,} | {r.selected / max(r.alloc, 1):.2f} | {gpr:.0%} |")
    out += ["", "## Model G", "",
            f"- Selected volumes whose probable groups touch a held-out cell (date and genre withheld in model G): "
            f"{sel.g_withhold_v1.mean():.1%} of volumes, {sel.loc[sel.g_withhold_v1, 'tokens'].sum() / tot:.1%} of tokens.",
            "", "| held-out cell | selected M (best group) | of which genre printable M |", "|---|---:|---:|"]
    for g, p in sorted(held, key=lambda x: (x[1], x[0])):
        s = sel[(sel.period == p) & (sel.stratum_group == g)]
        out.append(f"| {g} \\| {p} | {s.tokens.sum() / 1e6:.1f} | {s.loc[s.genre_printable, 'tokens'].sum() / 1e6:.1f} |")
    return "\n".join(out) + "\n"


def main():
    c = prepare()
    sel, A = select(c)
    sel["dev"] = dev_split(sel)
    keep = ["barcode", "period", "year", "stratum_group", "tier", "tokens", "word_count_gen", "author_group",
            "is_sft_train", "dev", "genre_printable", "juvenile_printable", "g_withhold_v1"]
    sel[keep].to_parquet(WORK / "selection.parquet", index=False)
    r = report(c, sel, A)
    (WORK / "selection_report.md").write_text(r)
    print(r)


if __name__ == "__main__":
    main()
