"""Stage 1b: holding cell, author groups, eval split, holdout cells, matched set, curve ranks.

Plan: stage1b-plan.md (decisions D1-D6 answered 2026-12-19/20). Reads the instance table
as build_instances.build() makes it, plus data/chrono_decisions.csv. Writes:

  data/splits_1b.parquet   one row per spec_id: chrono_hold, author_group, split,
                           holdout_class, in_sft_full, in_sft_restricted, in_sft_matched,
                           curve_u. build_instances.py merges it into instances.parquet.
  holdout_cells.yaml       the 18 held-out cells by class, seeds, constraint report.
  data/holdouts_report.md  counts.

The split is permanent: the script refuses to overwrite splits_1b.parquet without --force.
Every random choice uses a recorded seed, so a forced rebuild reproduces the same result.

    python sft-experiments/holdouts.py [--force]
"""

import argparse
import itertools
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_instances as bi  # noqa: E402
from chrono_match import CORPORATE, parse_person, title_key  # noqa: E402

DATA = HERE / "data"
DECISIONS = DATA / "chrono_decisions.csv"
CANDIDATES = DATA / "chrono_candidates.csv"
SPLITS = DATA / "splits_1b.parquet"
DESIGN = HERE / "holdout_cells.yaml"
REPORT = DATA / "holdouts_report.md"

EVAL_FRACTION = 0.15            # D1
EVAL_TOLERANCE = 3              # pairs per cell
EVAL_SEEDS = range(20)
DESIGN_SEED = 20261220
CURVE_SEED = 1831
UNASSIGNED = "(unassigned)"
PERIODS = bi.PERIOD_LABELS


# ---------------------------------------------------------------- step 1: holding cell

def chrono_holds(df: pd.DataFrame) -> pd.Series:
    """Barcodes to hold, from the hand decisions. Every candidate must have a decision."""
    dec = pd.read_csv(DECISIONS, dtype=str)
    assert dec.decision.isin(["hold", "release"]).all()
    if CANDIDATES.exists():
        cand = set(pd.read_csv(CANDIDATES, dtype=str).barcode)
        undecided = cand - set(dec.barcode)
        assert not undecided, f"candidates without a decision: {sorted(undecided)}"
    held = set(dec.barcode[dec.decision == "hold"])
    return df.barcode.isin(held)


# ---------------------------------------------------------------- step 2: author groups

class UnionFind:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def author_key(author, birth, title) -> str:
    """Persons by name (and birth year when known); corporate or anonymous by title root."""
    a = author if isinstance(author, str) else ""
    if a and not CORPORATE.search(a):
        p = parse_person(a)
        if p:
            first = " ".join(p[1])
            return f"person:{p[0]}|{first}" + (f"|{int(birth)}" if pd.notna(birth) else "")
    root = " ".join(title_key(title).split()[:5])
    corp = re.sub(r"[^a-z ]", "", a.lower()).strip()
    return f"work:{corp}|{root}" if corp else f"work:|{root}"


def author_groups(vols: pd.DataFrame) -> pd.Series:
    uf = UnionFind()
    keys = {}
    for _, v in vols.iterrows():
        k = author_key(v.author_display, v.birth_year, v.title)
        keys[v.barcode] = k
        uf.union(("v", v.barcode), ("k", k))
        for col in ["work_cluster_id", "dup_group"]:
            val = v[col]
            if isinstance(val, str) and val.strip():
                uf.union(("v", v.barcode), (col, val))
    # Name each group after its most common key, for readability.
    members = defaultdict(list)
    for b in vols.barcode:
        members[uf.find(("v", b))].append(b)
    name = {}
    for root, bs in members.items():
        label = pd.Series([keys[b] for b in bs]).value_counts().index[0]
        for b in bs:
            name[b] = label if len(set(keys[x] for x in bs)) == 1 else f"{label}+{len(bs)}"
    # Disambiguate distinct groups that got the same label.
    out = pd.Series(name)
    roots = pd.Series({b: uf.find(("v", b)) for b in vols.barcode})
    for label, idx in out.groupby(out).groups.items():
        rs = roots[idx].unique()
        if len(rs) > 1:
            for i, r in enumerate(rs):
                out[roots[roots == r].index.intersection(idx)] = f"{label}#{i}"
    return out


# ---------------------------------------------------------------- step 3: eval split

def draw_eval(df: pd.DataFrame, seed: int):
    """Greedy draw of whole author groups toward 15% of pairs in every cell."""
    cells = df.cell.unique()
    target = (df.groupby("cell").size() * EVAL_FRACTION).reindex(cells)
    by_group = df.groupby(["author_group", "cell"]).size().unstack(fill_value=0).reindex(columns=cells, fill_value=0)
    order = list(by_group.index)
    random.Random(seed).shuffle(order)
    M = by_group.to_numpy(dtype=float)
    tgt = target.to_numpy()
    pos = {g: i for i, g in enumerate(by_group.index)}
    cur = np.zeros(len(cells))
    chosen = set()

    def cost(v):
        d = v - tgt
        return (d ** 2).sum() + 4 * (np.abs(d).max() ** 2)

    # Add or remove single groups until nothing improves (local search from a greedy start).
    for _ in range(10):
        changed = False
        for g in order:
            row = M[pos[g]]
            new = cur - row if g in chosen else cur + row
            if cost(new) < cost(cur):
                cur = new
                chosen.symmetric_difference_update({g})
                changed = True
        if not changed:
            break
    dev = np.abs(cur - tgt)
    return chosen, dev.max(), dev.sum()


# ---------------------------------------------------------------- step 4: holdout cells

def design_cells(train: pd.DataFrame, genres: list, seed: int):
    """S and C: one cell per genre each, 6 genres shared (D2, D3)."""
    sizes = train.groupby(["grid_genre_v1", "period"]).size()
    grid_mean = sizes.mean()
    rng = random.Random(seed)
    valid = []
    for _ in range(200_000):
        s = {g: rng.choice(PERIODS) for g in genres}
        joint = set(rng.sample(genres, 6))
        c = {g: (s[g] if g in joint else rng.choice([p for p in PERIODS if p != s[g]])) for g in genres}
        if not all(2 <= list(s.values()).count(p) <= 3 for p in PERIODS):
            continue
        if not all(2 <= list(c.values()).count(p) <= 3 for p in PERIODS):
            continue
        classes = {
            "joint": [(g, s[g]) for g in genres if g in joint],
            "sft_only": [(g, s[g]) for g in genres if g not in joint],
            "cpt_only": [(g, c[g]) for g in genres if g not in joint],
        }
        if any(len({p for _, p in cl}) < 4 for cl in classes.values()):
            continue
        means = {k: np.mean([sizes[x] for x in v]) for k, v in classes.items()}
        if any(abs(m / grid_mean - 1) > 0.10 for m in means.values()):
            continue
        valid.append((classes, means))
        if len(valid) >= 500:
            break
    assert valid, "no design satisfies the constraints"
    classes, means = valid[rng.randrange(len(valid))]
    return classes, means, grid_mean, len(valid)


# ---------------------------------------------------------------- main

def build(force=False):
    if SPLITS.exists() and not force:
        sys.exit(f"{SPLITS} exists; the split is permanent. Use --force to rebuild it.")
    df = bi.build()
    df["cell_genre"] = df.grid_genre_v1.fillna(UNASSIGNED)
    df["cell"] = df.cell_genre + " | " + df.period

    # 1. holding cell
    df["chrono_hold"] = chrono_holds(df)

    # 2. author groups (over all volumes, held ones included, so they can't leak into eval)
    vols = df.drop_duplicates("barcode")
    df["author_group"] = df.barcode.map(author_groups(vols))
    held_groups = set(df.author_group[df.chrono_hold])
    # A held author's other volumes are held too.
    df["chrono_hold"] = df.author_group.isin(held_groups)

    # 3. eval split
    pool = df[~df.chrono_hold]
    draws = []
    for seed in EVAL_SEEDS:
        chosen, maxdev, sumdev = draw_eval(pool, seed)
        draws.append((maxdev, sumdev, seed, chosen))
    maxdev, sumdev, eval_seed, chosen = min(draws, key=lambda t: (t[0], t[1]))
    assert maxdev <= EVAL_TOLERANCE, f"best eval draw misses a cell by {maxdev:.1f}"
    df["split"] = np.where(df.chrono_hold, "hold", np.where(df.author_group.isin(chosen), "eval", "train"))

    # 4. holdout cells
    train = df[(df.split == "train") & df.grid_genre_v1.notna()]
    genres = sorted(train.grid_genre_v1.unique())
    classes, means, grid_mean, n_valid = design_cells(train, genres, DESIGN_SEED)
    cls_of = {f"{g} | {p}": k for k, v in classes.items() for g, p in v}
    df["holdout_class"] = df.cell.map(cls_of).fillna("none")

    # 5. training sets and curve ranks
    df["in_sft_full"] = df.split == "train"
    df["in_sft_restricted"] = df.in_sft_full & ~df.holdout_class.isin(["joint", "sft_only"])
    rng = np.random.default_rng(CURVE_SEED)
    df["curve_u"] = np.nan
    for cell, idx in df[df.in_sft_full].groupby("cell").groups.items():
        n = len(idx)
        df.loc[idx, "curve_u"] = (rng.permutation(n) + 1) / n  # uniform within cell, nested
    grid_train = df.in_sft_full & df.grid_genre_v1.notna()
    removed = (grid_train & ~df.in_sft_restricted).sum()
    keep_total = grid_train.sum() - removed
    sizes = df[grid_train].groupby("cell").size()
    quota = sizes * keep_total / sizes.sum()
    base = np.floor(quota).astype(int)
    extra = (quota - base).sort_values(ascending=False).index[: keep_total - base.sum()]
    base[extra] += 1
    df["in_sft_matched"] = df.in_sft_full & df.grid_genre_v1.isna()
    for cell, k in base.items():
        idx = df[grid_train & (df.cell == cell)].sort_values("curve_u").index[:k]
        df.loc[idx, "in_sft_matched"] = True
    assert df.in_sft_matched.sum() == df.in_sft_restricted.sum()

    cols = ["spec_id", "chrono_hold", "author_group", "split", "holdout_class",
            "in_sft_full", "in_sft_restricted", "in_sft_matched", "curve_u"]
    out = df[cols]
    out.to_parquet(SPLITS, index=False)

    design = {
        "grid": "v1 (grid_genre_v1 x period by voice_year)",
        "seeds": {"eval": int(eval_seed), "design": DESIGN_SEED, "curve": CURVE_SEED},
        "eval_fraction": EVAL_FRACTION,
        "eval_max_cell_deviation_pairs": round(float(maxdev), 2),
        "valid_designs_sampled": n_valid,
        "grid_mean_train_pairs_per_cell": round(float(grid_mean), 1),
        "class_mean_train_pairs": {k: round(float(v), 1) for k, v in means.items()},
        "S_held_out_of_sft": sorted(f"{g} | {p}" for k in ["joint", "sft_only"] for g, p in classes[k]),
        "C_held_out_of_cpt": sorted(f"{g} | {p}" for k in ["joint", "cpt_only"] for g, p in classes[k]),
        "classes": {k: sorted(f"{g} | {p}" for g, p in v) for k, v in classes.items()},
    }
    DESIGN.write_text(yaml.safe_dump(design, sort_keys=False, width=100))
    write_report(df, design)
    return df


def write_report(df, design):
    L = ["# Stage 1b holdouts report", ""]
    L.append(f"Pairs {len(df)}; held (ChronoLogic) {df.chrono_hold.sum()} pairs, "
             f"{df[df.chrono_hold].barcode.nunique()} volumes; "
             f"author groups {df.author_group.nunique()}.")
    L.append("")
    L.append("| set | pairs |\n|---|---:|")
    for name, m in [("eval", df.split == "eval"), ("SFT full", df.in_sft_full),
                    ("SFT restricted (minus S)", df.in_sft_restricted), ("SFT matched", df.in_sft_matched)]:
        L.append(f"| {name} | {m.sum()} |")
    L.append("")
    L.append("## Eval pairs by cell (train in parentheses)\n")
    t = df[df.split != "hold"].pivot_table(index="cell_genre", columns="period", values="spec_id",
                                            aggfunc="size", fill_value=0)
    e = df[df.split == "eval"].pivot_table(index="cell_genre", columns="period", values="spec_id",
                                            aggfunc="size", fill_value=0).reindex_like(t).fillna(0).astype(int)
    tr = df[df.split == "train"].pivot_table(index="cell_genre", columns="period", values="spec_id",
                                             aggfunc="size", fill_value=0).reindex_like(t).fillna(0).astype(int)
    L.append("| genre | " + " | ".join(PERIODS) + " |")
    L.append("|---|" + "---:|" * len(PERIODS))
    mark = {"joint": "J", "sft_only": "S", "cpt_only": "C", "none": ""}
    cls = df.drop_duplicates("cell").set_index("cell").holdout_class
    for g in t.index:
        row = []
        for p in PERIODS:
            m = mark[cls.get(f"{g} | {p}", "none")]
            row.append(f"{e.loc[g, p]} ({tr.loc[g, p]}){' **' + m + '**' if m else ''}")
        L.append(f"| {g} | " + " | ".join(row) + " |")
    L.append("\nJ = held out of both SFT and CPT; S = SFT only; C = CPT only.\n")
    L.append("## Eval vs train margins (share of pairs)\n")
    for col in ["response_mode", "template", "answer_type", "nationality_demonym", "gender"]:
        sub = df[df.split.isin(["train", "eval"])]
        ct = pd.crosstab(sub[col].fillna("(none)"), sub.split, normalize="columns").round(3)
        ct = ct.sort_values("train", ascending=False).head(8)
        L.append(f"**{col}**\n")
        L.append("| value | train | eval |\n|---|---:|---:|")
        for v, r in ct.iterrows():
            L.append(f"| {v} | {r.get('train', 0):.3f} | {r.get('eval', 0):.3f} |")
        L.append("")
    L.append("## Largest author groups\n")
    for g, n in df.drop_duplicates("barcode").author_group.value_counts().head(15).items():
        L.append(f"- {g}: {n} volumes")
    REPORT.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    df = build(ap.parse_args().force)
    print(open(DESIGN).read())
    print(open(REPORT).read()[:2500])
