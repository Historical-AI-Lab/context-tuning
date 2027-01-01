"""Holdout cells v2 (2026-12-30): break the confound between the joint class and genre.

In v1 (holdouts.py) each genre held exactly one S cell and one C cell, either the same cell
(joint) or two different periods. So the six "joint" genres had only J cells and the other
six only S and C cells, and every J-vs-S or J-vs-C contrast was also a contrast of genres.
The user decided (main-experimental-plan.md, note under the RQ2 grid; assistant notebook
2026-12-30):

- Poetry & drama and periodical hold no cells. Poetry & drama names its form in 70% of its
  questions (the held eval would be tiny once hardcoded rows drop); periodical is the
  smallest genre.
- The other ten genres mix classes. Six cells per class over these genre types:
      J+C x2, J+S x3, C+S x3, lone C, lone J     (variant "lone_c")
  or the mirror image
      J+C x3, J+S x2, C+S x3, lone S, lone J     (variant "lone_s").
  Either gives J 6, S-only 6, C-only 6, 12 cells out of SFT (J+S) and 12 out of CPT (J+C).

Constraints kept from v1: two held cells in one genre lie in different periods; the S cells
and the C cells each fall 2-3 per period; every class covers at least 4 periods; each
class's mean training size is within 10% of the grid mean. Sizes are v2 cells
(grid_genre_v2 x period, train split). Seeded random search: sample until 500 valid designs,
then pick one at random.

Reads data/instances.parquet (only split, grid_genre_v2, period and in_sft_full, none of which
depend on the holdout cells). Writes holdout_cells_v2.yaml, which variant_v2.py reads, and
data/holdouts_v2_report.md (eval and train pairs per v2 cell, class totals, training-set
sizes). holdout_cells.yaml and data/holdouts_report.md (v1) stay as they were, the record of
the v1 design.

    python sft-experiments/holdouts_v2.py                 # search, then write the report
    python sft-experiments/holdouts_v2.py --report-only   # report from the existing yaml
"""

import argparse
import random
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
INST = HERE / "data/instances.parquet"
DESIGN = HERE / "holdout_cells_v2.yaml"
REPORT = HERE / "data/holdouts_v2_report.md"
PERIODS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]
EXCLUDED = ["periodical", "poetry & drama"]
SEED = 20261230
N_VALID = 500
TYPES = {
    "lone_c": ["JC"] * 2 + ["JS"] * 3 + ["CS"] * 3 + ["C", "J"],
    "lone_s": ["JC"] * 3 + ["JS"] * 2 + ["CS"] * 3 + ["S", "J"],
}
CLASS_OF = {"J": "joint", "S": "sft_only", "C": "cpt_only"}


def cell(g, p):
    return f"{g} | {p}"


def sample(genres, rng):
    variant = rng.choice(sorted(TYPES))
    types = TYPES[variant][:]
    rng.shuffle(types)
    classes = {"joint": [], "sft_only": [], "cpt_only": []}
    for g, t in zip(genres, types):
        for letter, p in zip(t, rng.sample(PERIODS, len(t))):   # distinct periods within a genre
            classes[CLASS_OF[letter]].append((g, p))
    return variant, dict(zip(genres, types)), classes


def valid(classes, sizes, grid_mean):
    S = classes["joint"] + classes["sft_only"]
    C = classes["joint"] + classes["cpt_only"]
    for held in (S, C):
        counts = pd.Series([p for _, p in held]).value_counts().reindex(PERIODS, fill_value=0)
        if not counts.between(2, 3).all():
            return None
    if any(len({p for _, p in v}) < 4 for v in classes.values()):
        return None
    means = {k: float(np.mean([sizes[cell(*x)] for x in v])) for k, v in classes.items()}
    if any(abs(m / grid_mean - 1) > 0.10 for m in means.values()):
        return None
    return means


def design(df: pd.DataFrame, seed: int = SEED):
    train = df[(df.split == "train") & df.grid_genre_v2.notna()]
    sizes = train.groupby(train.grid_genre_v2 + " | " + train.period).size()
    assert len(sizes) == 60, f"expected a full 12 x 5 grid, got {len(sizes)} cells"
    grid_mean = sizes.mean()
    genres = sorted(set(train.grid_genre_v2) - set(EXCLUDED))
    assert len(genres) == 10 and set(EXCLUDED) <= set(train.grid_genre_v2)
    rng = random.Random(seed)
    found = []
    for _ in range(500_000):
        variant, types, classes = sample(genres, rng)
        means = valid(classes, sizes, grid_mean)
        if means is not None:
            found.append((variant, types, classes, means))
            if len(found) >= N_VALID:
                break
    assert found, "no design satisfies the constraints"
    variant, types, classes, means = found[rng.randrange(len(found))]
    n_lone_c = sum(v == "lone_c" for v, *_ in found)
    return {
        "grid": "v2 (grid_genre_v2 x period by voice_year)",
        "seed": seed,
        "excluded_genres": EXCLUDED,
        "valid_designs_sampled": len(found),
        "valid_designs_by_variant": {"lone_c": n_lone_c, "lone_s": len(found) - n_lone_c},
        "variant": variant,
        "genre_types": {g: types[g] for g in genres},
        "grid_mean_train_pairs_per_cell": round(float(grid_mean), 1),
        "class_mean_train_pairs": {k: round(v, 1) for k, v in means.items()},
        "S_held_out_of_sft": sorted(cell(*x) for k in ["joint", "sft_only"] for x in classes[k]),
        "C_held_out_of_cpt": sorted(cell(*x) for k in ["joint", "cpt_only"] for x in classes[k]),
        "classes": {k: sorted(cell(*x) for x in v) for k, v in classes.items()},
    }


def write_report(df: pd.DataFrame, d: dict) -> str:
    """Counts per v2 cell, computed from the design itself (not from holdout_class_v2)."""
    mark = {"joint": "J", "sft_only": "S", "cpt_only": "C"}
    of = {c: mark[k] for k, v in d["classes"].items() for c in v}
    x = df[df.split.isin(["train", "eval"]) & df.grid_genre_v2.notna()].copy()
    x["cell"] = x.grid_genre_v2 + " | " + x.period
    tr = x[x.split == "train"].groupby("cell").size()
    ev = x[x.split == "eval"].groupby("cell").size()
    S = set(d["S_held_out_of_sft"])
    full = df.in_sft_full
    grid_full = full & df.grid_genre_v2.notna()
    in_s = (df.grid_genre_v2 + " | " + df.period).isin(S)
    L = [f"# Holdout cells v2: counts ({date.today().isoformat()})", "",
         "Design: holdout_cells_v2.yaml (holdouts_v2.py). The v1 report is data/holdouts_report.md.",
         f"Excluded genres (no held cells): {', '.join(d['excluded_genres'])}. "
         f"Variant {d['variant']}; seed {d['seed']}.", "",
         "## Training sets", "", "| set | pairs |", "|---|---:|",
         f"| eval | {(df.split == 'eval').sum()} |",
         f"| SFT full | {full.sum()} |",
         f"| SFT restricted (minus S cells) | {(full & ~in_s).sum()} |",
         f"| SFT matched (same size, proportional) | {(full & ~in_s).sum()} |",
         f"| of SFT full, in grid cells | {grid_full.sum()} |", "",
         "## Classes", "",
         "| class | cells | train pairs | mean per cell | eval pairs |", "|---|---:|---:|---:|---:|"]
    for k, v in d["classes"].items():
        t_, e_ = sum(tr.get(c, 0) for c in v), sum(ev.get(c, 0) for c in v)
        L.append(f"| {k} | {len(v)} | {t_} | {t_ / len(v):.1f} | {e_} |")
    L.append(f"| grid (all 60 cells) | {len(tr)} | {tr.sum()} | {tr.mean():.1f} | {ev.sum()} |")
    L += ["", "Held out of SFT (S = J + S-only): "
          f"{sum(tr.get(c, 0) for c in S)} train, {sum(ev.get(c, 0) for c in S)} eval pairs. "
          "Held out of CPT (C = J + C-only): "
          f"{sum(tr.get(c, 0) for c in d['C_held_out_of_cpt'])} train, "
          f"{sum(ev.get(c, 0) for c in d['C_held_out_of_cpt'])} eval pairs.", "",
          "## Eval pairs by cell (train in parentheses)", "",
          "| genre | " + " | ".join(PERIODS) + " | type |", "|---|" + "---:|" * len(PERIODS) + "---|"]
    for g in sorted(x.grid_genre_v2.unique()):
        row = []
        for p in PERIODS:
            c = cell(g, p)
            m = of.get(c, "")
            row.append(f"{ev.get(c, 0)} ({tr.get(c, 0)}){' **' + m + '**' if m else ''}")
        L.append(f"| {g} | " + " | ".join(row) + f" | {d['genre_types'].get(g, '—')} |")
    L += ["", "J = held out of both SFT and CPT; S = SFT only; C = CPT only. "
          "Type: the genre's held cells (JC, JS, CS, or a lone J/S/C)."]
    REPORT.write_text("\n".join(L) + "\n")
    return REPORT.read_text()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    df = pd.read_parquet(INST, columns=["split", "grid_genre_v2", "period", "in_sft_full"])
    if a.report_only:
        d = yaml.safe_load(DESIGN.read_text())
    else:
        d = design(df)
        DESIGN.write_text(yaml.safe_dump(d, sort_keys=False, width=100))
        print(DESIGN.read_text())
    print(write_report(df, d))


if __name__ == "__main__":
    main()
