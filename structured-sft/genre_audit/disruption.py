"""Measure what the genre audit (decisions.csv) would change in the grid.

Reads instances.parquet, holdout_cells.yaml and decisions.csv; prints a report and writes
disruption_report.md. Changes nothing upstream.
Run from situate/: uv run --with pandas --with pyarrow --with pyyaml python structured-sft/genre_audit/disruption.py
"""
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
GRID = {
    "law": "law", "government": "government", "politics": "politics", "religion": "religion",
    "fiction": "fiction", "history": "history", "periodical": "periodical",
    "textbook": "instruction", "guide": "instruction", "reference": "instruction",
    "essays": "essays & oratory", "lectures": "essays & oratory", "speeches": "essays & oratory",
    "miscellany": "essays & oratory", "poetry": "poetry & drama", "drama": "poetry & drama",
    "biography": "life writing & travel", "letters": "life writing & travel",
    "diary": "life writing & travel", "travel": "life writing & travel",
}


def new_grid(top, sub):
    if top == "treatise":
        return "scientific & technical treatise" if sub == "STM" else None
    return GRID.get(top)


def main():
    d = pd.read_parquet(ROOT / "sft-experiments/data/instances.parquet")
    dec = pd.read_csv(HERE / "decisions.csv", dtype=str).fillna("")
    assert dec.barcode.is_unique and len(dec) == 300
    hc = yaml.safe_load(open(ROOT / "sft-experiments/holdout_cells.yaml"))
    cls = {}
    for c in hc["S_held_out_of_sft"]:
        cls[c] = "sft_only"
    for c in hc["C_held_out_of_cpt"]:
        cls[c] = "joint" if c in cls else "cpt_only"

    x = d.merge(dec[["barcode", "genre_top", "genre_sub", "conf"]].rename(
        columns={"genre_top": "new_top", "genre_sub": "new_sub"}), on="barcode", how="inner")
    x["new_grid"] = [new_grid(t, s) for t, s in zip(x.new_top, x.new_sub)]
    x["old_cell"] = x.grid_genre_v1.fillna("(none)") + " | " + x.period
    x["new_cell"] = x.new_grid.fillna("(none)") + " | " + x.period
    x["old_class"] = x.holdout_class
    x["new_class"] = [cls.get(c, "none") if not c.startswith("(none)") else "none" for c in x.new_cell]
    x["same_label"] = x.new_top == x.genre_top
    x["moved"] = x.old_cell != x.new_cell

    L = ["# Genre audit: disruption report", ""]
    vols = x.drop_duplicates("barcode")
    L += [f"- volumes audited: {len(vols)}; pairs: {len(x)} "
          f"(train {int((x.split == 'train').sum())}, eval {int((x.split == 'eval').sum())}, hold {int((x.split == 'hold').sum())})",
          f"- label confirmed (same top genre): {int(vols.same_label.sum())} volumes, {int(x.same_label.sum())} pairs",
          f"- grid cell changes: {int(vols.moved.sum())} volumes, {int(x.moved.sum())} pairs",
          f"- left without a stated genre (rump/none): {int(vols.new_grid.isna().sum())} volumes, {int(x.new_grid.isna().sum())} pairs",
          f"- decisions marked 'ask': {int((vols.conf == 'ask').sum())}", ""]

    L += ["## Confirmation rate by fallback source", ""]
    t = vols.groupby("genre_top").agg(volumes=("barcode", "size"), confirmed=("same_label", "sum"))
    t["rate"] = (t.confirmed / t.volumes).round(2)
    L += [t.to_markdown(), ""]

    L += ["## Where the volumes go (old fallback label → new top genre), volumes", ""]
    L += [pd.crosstab(vols.genre_top, vols.new_top).to_markdown(), ""]

    L += ["## Holdout-class transitions, pairs", ""]
    L += [pd.crosstab(x.old_class, x.new_class, margins=True).to_markdown(), ""]

    tr = d[d.split == "train"]
    before = tr.groupby(tr.grid_genre_v1.fillna("(none)") + " | " + tr.period).size()
    xm = x[x.split == "train"]
    delta = (xm.groupby("new_cell").size().reindex(before.index.union(xm.new_cell.unique()), fill_value=0)
             - xm.groupby("old_cell").size().reindex(before.index.union(xm.new_cell.unique()), fill_value=0))
    after = before.reindex(delta.index, fill_value=0) + delta
    tab = pd.DataFrame({"train_before": before.reindex(delta.index, fill_value=0), "delta": delta, "train_after": after})
    tab["class"] = [cls.get(c, "none") for c in tab.index]
    tab = tab[tab.delta != 0].sort_values("delta")
    L += ["## Train pairs per cell that change", "", tab.to_markdown(), ""]

    ev = x[x.split == "eval"]
    L += ["## Eval pairs that change cell", "",
          f"{int(ev.moved.sum())} of {len(ev)} audited eval pairs change cell.", ""]
    (HERE / "disruption_report.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
