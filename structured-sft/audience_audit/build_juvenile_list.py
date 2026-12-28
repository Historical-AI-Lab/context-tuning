"""Build the audit sheet for volumes flagged juvenile (audience = juvenile).

The flag comes from genre/rules/genre_rules.py: juvenile = y if any one of three sources
fires (juv.lc: 655/650 juvenile terms; juv.title: phrases like "for boys", "nursery",
"juvenile"; juv.lex: lexical classifier p > 0.99). The user suspects many are books
*about* children rather than *for* them.

Writes audit_volumes.csv and audit_sheet.md.
Run from situate/: uv run --with pandas --with pyarrow python structured-sft/audience_audit/build_juvenile_list.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def clip(x, n):
    x = "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x)
    return x if len(x) <= n else x[:n] + "…"


def main():
    d = pd.read_parquet(ROOT / "sft-experiments/data/instances.parquet")
    g = pd.read_parquet(ROOT / "genre/metadata_slim_genre.parquet",
                        columns=["barcode", "title_src", "author_src", "page_count_src",
                                 "genre_or_form_src", "topic_or_subject_src", "genre_evidence"])
    g["barcode"] = g.barcode.astype(str).str.replace("hvd.", "").str.upper()
    g = g.drop_duplicates("barcode")
    g["juv_sources"] = g.genre_evidence.fillna("").map(
        lambda e: "+".join(sorted(x for x in e.split("|") if x.startswith("juv."))))

    sel = d[d.juvenile == "y"]
    pairs = sel.groupby("barcode").agg(
        n_pairs=("spec_id", "size"),
        splits=("split", lambda s: ",".join(sorted(set(s)))),
        answer_types=("answer_type", lambda s: ",".join(s)),
        answers=("answer", lambda s: list(s)),
    ).reset_index()
    vol = (sel.drop_duplicates("barcode")
           [["barcode", "title", "author_display", "voice_year", "genre_display",
             "grid_genre_v1", "occupation_display"]]
           .merge(pairs, on="barcode").merge(g, on="barcode", how="left")
           .sort_values(["juv_sources", "voice_year"]))
    vol[[c for c in vol.columns if c != "answers"]].to_csv(OUT / "audit_volumes.csv", index=False)

    L = [f"# Juvenile audit sheet: {len(vol)} volumes, {int(vol.n_pairs.sum())} pairs", ""]
    for i, r in enumerate(vol.itertuples(), 1):
        L += [f"## {i}. {r.barcode} | {r.juv_sources} | {r.genre_display or '-'} | {r.voice_year} | {r.n_pairs} pairs ({r.splits})",
              f"- title: {clip(r.title_src, 220)}",
              f"- author: {clip(r.author_src, 80)} | occ: {r.occupation_display or '-'} | pp. {r.page_count_src}",
              f"- 655: {clip(r.genre_or_form_src, 120)} | 650: {clip(r.topic_or_subject_src, 160)}"]
        for t, a in list(zip(r.answer_types.split(","), r.answers))[:2]:
            L.append(f"- [{t}] {clip(' '.join(str(a).split()), 200)}")
        L.append("")
    (OUT / "audit_sheet.md").write_text("\n".join(L))
    print(len(vol), "volumes;", vol.juv_sources.value_counts().to_dict())


if __name__ == "__main__":
    main()
