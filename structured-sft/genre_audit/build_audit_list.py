"""Build the list of volumes whose genre label rests only on fallback evidence.

Scope (plan.md Q3, user decision 2026-12-27): non-assertable volumes labelled law,
religion or politics (LC-class fallback), government (government-author fallback) or
periodical (serial fallback). STM treatise is asserted without audit; rump treatise and
miscellany stay without a stated genre.

Writes audit_volumes.csv (one row per volume) and audit_sheet.md (for reading).
Run from situate/: uv run --with pandas --with pyarrow python structured-sft/genre_audit/build_audit_list.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SCOPE = ["law", "religion", "politics", "government", "periodical"]


def main():
    d = pd.read_parquet(ROOT / "sft-experiments/data/instances.parquet")
    g = pd.read_parquet(ROOT / "genre/metadata_slim_genre.parquet",
                        columns=["barcode", "title_src", "author_src", "page_count_src",
                                 "genre_or_form_src", "topic_or_subject_src",
                                 "topic_or_subject_gen", "general_note_src", "genre_evidence"])
    g["barcode"] = g.barcode.astype(str).str.replace("hvd.", "").str.upper()
    g = g.drop_duplicates("barcode")

    sel = d[~d.genre_assertable & d.genre_top.isin(SCOPE)]
    pairs = sel.groupby("barcode").agg(
        n_pairs=("spec_id", "size"),
        splits=("split", lambda s: ",".join(sorted(set(s)))),
        answer_types=("answer_type", lambda s: ",".join(s)),
        answers=("answer", lambda s: list(s)),
    ).reset_index()
    vol = (sel.drop_duplicates("barcode")
           [["barcode", "htid", "title", "author_display", "voice_year", "period",
             "genre_top", "genre_sub", "genre_display", "grid_genre_v1", "lc_class",
             "occupation_display", "juvenile", "holdout_class"]]
           .merge(pairs, on="barcode").merge(g, on="barcode", how="left")
           .sort_values(["genre_top", "voice_year"]))

    cols = [c for c in vol.columns if c != "answers"]
    vol[cols].to_csv(OUT / "audit_volumes.csv", index=False)

    def clip(x, n):
        x = "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x)
        return x if len(x) <= n else x[:n] + "…"

    L = [f"# Genre audit sheet: {len(vol)} volumes, {int(vol.n_pairs.sum())} pairs", ""]
    for i, r in enumerate(vol.itertuples(), 1):
        L += [f"## {i}. {r.barcode} | current: {r.genre_display} | {r.voice_year} | "
              f"{r.n_pairs} pairs ({r.splits}) | cell: {r.grid_genre_v1} {r.period} [{r.holdout_class}]",
              f"- title: {clip(r.title_src, 250)}",
              f"- author: {clip(r.author_src, 120)} | occupation: {r.occupation_display or '-'} | pages: {r.page_count_src}",
              f"- LC: {r.topic_or_subject_gen} | 655: {clip(r.genre_or_form_src, 150)} | 650: {clip(r.topic_or_subject_src, 200)}",
              f"- note: {clip(r.general_note_src, 150)}"]
        for t, a in list(zip(r.answer_types.split(","), r.answers))[:3]:
            L.append(f"- [{t}] {clip(" ".join(str(a).split()), 220)}")
        L.append("")
    (OUT / "audit_sheet.md").write_text("\n".join(L))
    print(len(vol), "volumes;", vol.genre_top.value_counts().to_dict())


if __name__ == "__main__":
    main()
