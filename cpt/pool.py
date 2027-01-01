"""Step 1a: the CPT candidate pool (cpt/plan.md §2, §3.1).

One row per eligible volume, with everything later steps need to select and label it.
Nothing is selected or dropped for size here; caps are recorded as ranks and flags.

Eligible = Stage 0 gate "keep", not a Stage-0 eval volume, not benchmark-excluded in the
enriched-text selection, has enriched text, and is not in an excluded author group.

Author groups use sft-experiments' own author_key (persons by name + birth year;
corporate and anonymous works by author + title root), joined through work_cluster_id and
dup_group, built over every kept volume plus the SFT volumes. A group is excluded when it
contains an SFT eval, ChronoLogic-hold or dev-slice volume (plan §3.1).

Author cap (plan §3.3, Q1): within a group, volumes are ranked SFT-train first, then by a
seeded hash. A volume is within the cap if its rank is < 4, or < 6 when published before
1851. The ranks are stored, so step 6 can apply the cap.

    $PY cpt/pool.py      # writes cpt/work/pool.parquet and cpt/work/pool_report.md
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (HERE, DEV_SLICE, ET_SELECTION, ET_SHARD_INDEX, ET_STATS, INSTANCES, VOLUMES, WORK,
                    period_of, sftx_import, stable_unit)

SEED = "cpt-20261230"
CAP, CAP_EARLY, EARLY_LAST_YEAR = 4, 6, 1850
EST_TOKENS_PER_WORD = 1.3   # Stage 0's factor; measure.py replaces it
CHRONO_CANDIDATES = WORK / "chrono_candidates.csv"
CHRONO_DECISIONS = HERE / "chrono_decisions.csv"


def sft_roles() -> pd.Series:
    """barcode -> eval / hold / dev / train for every SFT volume."""
    inst = pd.read_parquet(INSTANCES, columns=["spec_id", "barcode", "split"])
    dev = set(pd.read_csv(DEV_SLICE).spec_id)
    inst["role"] = np.where(inst.spec_id.isin(dev), "dev", inst.split)
    roles = inst.groupby("barcode").role.agg(lambda s: sorted(set(s)))
    assert (roles.str.len() == 1).all(), "an SFT volume has pairs in two roles"
    return roles.str[0]


def author_groups(vols: pd.DataFrame) -> pd.Series:
    """barcode -> group id (the union-find root), using holdouts.author_key."""
    ho = sftx_import("holdouts")
    uf = ho.UnionFind()
    keys = [ho.author_key(a, b, t) for a, b, t in zip(vols.author_display, vols.birth_year, vols.title)]
    for bc, k, wc, dg in zip(vols.barcode, keys, vols.work_cluster_id, vols.dup_group):
        uf.union(("v", bc), ("k", k))
        for col, val in (("work_cluster_id", wc), ("dup_group", dg)):
            if isinstance(val, str) and val.strip():
                uf.union(("v", bc), (col, val))
    roots = {bc: uf.find(("v", bc)) for bc in vols.barcode}
    # Readable, stable id: the most common author_key in the group.
    key_of = dict(zip(vols.barcode, keys))
    df = pd.DataFrame({"barcode": vols.barcode, "root": vols.barcode.map(roots), "key": keys})
    label = df.groupby("root").key.agg(lambda s: s.value_counts().index[0])
    df["group"] = df.root.map(label)
    # Two roots can share a label; disambiguate by root.
    n_roots = df.groupby("group").root.nunique()
    clash = df.group.map(n_roots) > 1
    df.loc[clash, "group"] = df.group[clash] + "#" + df.root[clash].astype(str).str[-6:]
    del key_of
    return df.set_index("barcode").group


def chrono_held_groups() -> set | None:
    """Author groups held for ChronoLogic overlap (step 2), or None before step 2 has run.

    A candidate's verdict is its hand decision if it has one, else the automatic verdict.
    Every "check" candidate must have a decision. Like sft-experiments' holding cell, a
    hold on one volume holds its whole author group."""
    if not (CHRONO_CANDIDATES.exists() and CHRONO_DECISIONS.exists()):
        return None
    c = pd.read_csv(CHRONO_CANDIDATES, dtype={"barcode": str})
    d = pd.read_csv(CHRONO_DECISIONS, dtype={"barcode": str})
    assert d.decision.isin(["hold", "release"]).all() and d.barcode.is_unique
    auto = c.groupby("barcode").auto.agg(
        lambda s: "hold" if (s == "hold").any() else ("check" if s.str.startswith("check").any() else "release"))
    verdict = auto.copy()
    verdict.update(d.set_index("barcode").decision)
    undecided = verdict.index[verdict == "check"]
    assert len(undecided) == 0, f"check candidates without a decision: {list(undecided)[:10]}"
    group = c.drop_duplicates("barcode").set_index("barcode").author_group
    return set(group[verdict[verdict == "hold"].index])


def build() -> tuple[pd.DataFrame, dict]:
    v = pd.read_parquet(VOLUMES)
    roles = sft_roles()
    v["sft_role"] = v.barcode.map(roles)
    stats = {"volumes": len(v), "kept": int((v.gate == "keep").sum())}

    universe = v[(v.gate == "keep") | v.sft_role.notna()].copy()
    universe["author_group"] = universe.barcode.map(author_groups(universe))

    bad_roles = universe.sft_role.isin(["eval", "hold", "dev"])
    excluded_groups = set(universe.author_group[bad_roles])
    s0_eval_groups = set(universe.author_group[universe.split == "eval"])

    sel = pd.read_csv(ET_SELECTION, dtype=str, usecols=["barcode", "benchmark_excluded"])
    bench = set(sel.barcode[sel.benchmark_excluded == "True"])
    et = pd.read_parquet(ET_STATS, columns=["barcode", "token_count_gen", "word_count_gen",
                                             "bpb_median_gen", "bpb_p90_gen"])
    shards = pd.read_csv(ET_SHARD_INDEX, dtype={"barcode": str, "shard": int, "row": int})

    k = universe[universe.gate == "keep"].copy()
    steps = []

    def drop(mask, why):
        nonlocal k
        steps.append((why, int(mask.sum())))
        k = k[~mask]

    drop(k.split == "eval", "Stage-0 eval volume")
    drop(k.author_group.isin(excluded_groups), "author group has SFT eval/hold/dev volume")
    drop(k.barcode.isin(bench), "benchmark_excluded in enriched-text selection")
    k = k.merge(et, on="barcode", how="left").merge(shards, on="barcode", how="left")
    drop(k.word_count_gen.isna() | k.shard.isna(), "no enriched text")
    held = chrono_held_groups()
    if held is None:
        stats["chrono"] = "not applied (run chrono_match.py and write chrono_decisions.csv)"
    else:
        stats["chrono"] = f"{len(held)} author groups held"
        drop(k.author_group.isin(held), "ChronoLogic author/title hold (step 2)")

    k["stage0_eval_author"] = k.author_group.isin(s0_eval_groups)
    k["year"] = k.date.astype(int)
    k["decade"] = (k.year - 1) // 10 * 10 + 1          # 1831 = 1831-40
    k["period"] = k.year.map(period_of)
    k["est_tokens"] = (k.word_count_gen * EST_TOKENS_PER_WORD).round().astype(int)
    k["is_sft_train"] = k.sft_role.eq("train")

    # Author cap ranks: SFT train volumes first, then a seeded hash.
    k["_h"] = [stable_unit(b, SEED) for b in k.barcode]
    k = k.sort_values(["author_group", "is_sft_train", "_h"], ascending=[True, False, True])
    k["author_rank"] = k.groupby("author_group").cumcount()
    k["author_cap"] = np.where(k.year <= EARLY_LAST_YEAR, CAP_EARLY, CAP)
    k["within_author_cap"] = k.author_rank < k.author_cap
    k = k.drop(columns=["_h"]).sort_values("barcode").reset_index(drop=True)
    k["shard"] = k.shard.astype(int)
    k["row"] = k.row.astype(int)

    stats["drops"] = steps
    stats["excluded_groups"] = len(excluded_groups)
    return k, stats


def report(k: pd.DataFrame, stats: dict) -> str:
    L = ["# CPT pool report (step 1a)", "",
         f"Stage 0 volumes {stats['volumes']:,}; kept {stats['kept']:,}. "
         f"Author groups excluded for SFT eval/hold/dev: {stats['excluded_groups']:,}. "
         f"ChronoLogic: {stats['chrono']}.", "",
         "| removed because | volumes |", "|---|---:|"]
    L += [f"| {w} | {n:,} |" for w, n in stats["drops"]]
    L += ["", f"**Pool: {len(k):,} volumes; {int(k.within_author_cap.sum()):,} within the author cap** "
          f"(4 per group, 6 before 1851).", "",
          f"SFT train volumes in pool: {int(k.is_sft_train.sum()):,} "
          f"({int((k.is_sft_train & k.within_author_cap).sum()):,} within cap). "
          f"Volumes whose author group also has a Stage-0 eval volume (kept, flagged "
          f"`stage0_eval_author`): {int(k.stage0_eval_author.sum()):,}.", "",
          "Estimated tokens use word count × 1.3; `measure.py` replaces this factor.", "",
          "| decade | volumes | within cap | est. tokens within cap (M) |", "|---|---:|---:|---:|"]
    c = k[k.within_author_cap]
    for d, g in k.groupby("decade"):
        gc = c[c.decade == d]
        L.append(f"| {d}–{d + 9} | {len(g):,} | {len(gc):,} | {gc.est_tokens.sum() / 1e6:,.0f} |")
    L += ["", "1923–30 by year (within cap): " +
          ", ".join(f"{y}: {n}" for y, n in c[c.year >= 1921].groupby("year").size().items())]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True)
    k, stats = build()
    k.to_parquet(WORK / "pool.parquet", index=False)
    (WORK / "pool_report.md").write_text(report(k, stats))
    print(report(k, stats))
