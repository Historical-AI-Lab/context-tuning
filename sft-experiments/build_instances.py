"""Build the instance-level metadata table for SFT experiments.

One row per instruction/answer pair in sft/work/4/pairs.jsonl. It holds everything
known about the source volume, the tags the question actually mentions, and the grid
assignment. Original genre designations are never altered. Each experimental variant
adds its own `grid_genre_<v>`, `mentioned_<v>` and `question_<v>` columns.

Glossary: `voice_date` / `voice_year` are sft/'s `referent_date` / `referent_year`, the date
of the voice speaking in the answer. `period` is the 20-year bin of `voice_year`.

Variant v1 (2026-12-19, grid-proposal.md): the treatise split. STM treatises keep
"treatise". Rump treatises become unassigned, and "treatise" is removed from their
questions as recorded in data/question_edits_v1.csv.

Variant v2 (2026-12-27, variant_v2.py): genre and audience corrected by the structured-sft
audits. It relabels volumes, adding *_v2 genre, grid, holdout and audience columns.

Variant v3 (2027-01-01, variant_v3.py): every printed field (genre, date, audience, gender) from a
named snapshot of the metadata ledger, with *_v3 genre, date, period, grid and holdout columns.

Outputs: data/instances.parquet, plus data/instances.csv for inspection (dict columns
serialized as JSON).

    python sft-experiments/build_instances.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import treatise_split as ts  # noqa: E402
import variant_v2  # noqa: E402
import variant_v3  # noqa: E402

PAIRS = ROOT / "sft/work/4/pairs.jsonl"
SPECS = ROOT / "sft/work/2/specs.jsonl"
VOLUMES = ROOT / "sft/work/volumes.parquet"
EDITS_V1 = HERE / "data/question_edits_v1.csv"
OUT = HERE / "data/instances"
SPLITS_1B = HERE / "data/splits_1b.parquet"   # frozen by holdouts.py; merged if present

PERIOD_BINS = [1830, 1850, 1870, 1890, 1910, 1930]
PERIOD_LABELS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]

# genre_top -> grid group (decisions of 2026-12-19). "treatise" is resolved per volume
# for v1; None means unassigned (trained on in every run, never held out).
GRID_V1 = {
    "law": "law",
    "government": "government",
    "politics": "politics",
    "religion": "religion",
    "fiction": "fiction",
    "history": "history",
    "periodical": "periodical",
    "textbook": "instruction", "guide": "instruction", "reference": "instruction",
    "essays": "essays & oratory", "lectures": "essays & oratory",
    "speeches": "essays & oratory", "miscellany": "essays & oratory",
    "poetry": "poetry & drama", "drama": "poetry & drama",
    "biography": "life writing & travel", "letters": "life writing & travel",
    "diary": "life writing & travel", "travel": "life writing & travel",
    "none": None, "tie": None,
}

VOLUME_COLS = [
    "barcode", "htid", "title", "author_display", "author_reliable", "birth_year", "death_year",
    "fpub_final", "edition_year", "date", "date_status", "genre_sub", "genre_display",
    "genre_assertable", "juvenile", "audience", "gender", "is_translation",
    "nationality_demonym", "nationality_status", "occupation_display", "occupation_class",
    "serial", "enumcron", "ocr_score", "work_cluster_id", "dup_group",
]


def build() -> pd.DataFrame:
    pairs = pd.read_json(PAIRS, lines=True)
    specs = pd.read_json(SPECS, lines=True)[
        ["spec_id", "barcode", "genre_top", "publication_date", "referent_date", "date_phrasing"]
    ]
    df = pairs.merge(specs, on="spec_id", how="left", validate="1:1")
    assert df.barcode.notna().all()

    vols = pd.read_parquet(VOLUMES, columns=VOLUME_COLS)
    df = df.merge(vols, on="barcode", how="left", validate="m:1")
    df = df.merge(ts.lc_classes(df.barcode.unique()), on="barcode", how="left", validate="m:1")

    # "referent_date" in sft/ is the date of the voice speaking in the answer (production-codebook):
    # first publication by default, earlier for translations, reprints, quoted letters. The
    # question states this year, so periods are assigned by it. Renamed here (2026-12-20).
    df = df.rename(columns={"referent_date": "voice_date", "referent_year": "voice_year"})
    assert df.voice_year.between(1831, 1930).all()
    df["period"] = pd.cut(df.voice_year.astype(int), PERIOD_BINS, labels=PERIOD_LABELS).astype(str)

    # Tags the question mentions, as stored by Stage 2 (a subset of the volume's tags).
    df = df.rename(columns={"metadata": "mentioned_orig", "question": "question_orig"})
    for key in ["date", "genre", "occupation", "nationality", "audience", "gender"]:
        df[f"mention_{key}"] = df.mentioned_orig.apply(lambda m, k=key: m.get(k))

    # Variant v1: treatise split.
    is_treatise = df.genre_top == "treatise"
    df["treatise_stm"] = [
        ts.is_stm(b, c) if t else None for b, c, t in zip(df.barcode, df.lc_class, is_treatise)
    ]
    df["grid_genre_v1"] = df.genre_top.map(GRID_V1)
    df.loc[is_treatise & (df.treatise_stm == True), "grid_genre_v1"] = "scientific & technical treatise"  # noqa: E712
    unknown = set(df.genre_top) - set(GRID_V1) - {"treatise"}
    assert not unknown, unknown

    edits = pd.read_csv(EDITS_V1).set_index("spec_id")
    rump = is_treatise & (df.treatise_stm == False)  # noqa: E712
    needs_edit = rump & (
        (df.mention_genre == "treatise") | df.question_orig.str.contains("treatise", case=False)
    )
    missing = set(df.spec_id[needs_edit]) - set(edits.index)
    extra = set(edits.index) - set(df.spec_id[needs_edit])
    assert not missing and not extra, (missing, extra)

    df["question_v1"] = df.question_orig
    df["mentioned_v1"] = df.mentioned_orig
    idx = df.spec_id.isin(edits.index)
    df.loc[idx, "question_v1"] = df.loc[idx, "spec_id"].map(edits.question_new)
    df.loc[idx, "mentioned_v1"] = df.loc[idx, "spec_id"].map(edits.mentioned_new).map(json.loads)
    df["edited_v1"] = idx

    front = [
        "spec_id", "passage_id", "barcode", "htid", "title", "author_display",
        "genre_top", "genre_sub", "lc_class", "treatise_stm", "grid_genre_v1",
        "voice_year", "period", "publication_date", "voice_date",
        "template", "response_mode", "answer_type",
        "mentioned_orig", "mentioned_v1", "edited_v1", "question_orig", "question_v1",
    ]
    return df[front + [c for c in df.columns if c not in front]]


def main():
    df = build()
    if SPLITS_1B.exists():
        splits = pd.read_parquet(SPLITS_1B)
        assert set(splits.spec_id) == set(df.spec_id), "splits_1b.parquet is out of step with the pairs"
        df = df.merge(splits, on="spec_id", how="left", validate="1:1")
    df = variant_v2.add_v2(df, GRID_V1)
    df = variant_v3.add_v3(df)
    OUT.parent.mkdir(exist_ok=True)
    df.to_parquet(OUT.with_suffix(".parquet"), index=False)
    flat = df.copy()
    for c in ["mentioned_orig", "mentioned_v1", "span", "warnings"]:
        if c in flat:
            flat[c] = flat[c].apply(json.dumps)
    flat.to_csv(OUT.with_suffix(".csv"), index=False)

    print(f"{len(df)} instances, {df.barcode.nunique()} volumes -> {OUT}.parquet")
    print(f"v1 edits applied: {df.edited_v1.sum()}")
    grid = pd.crosstab(df.grid_genre_v1.fillna("(unassigned)"), df.period, margins=True)
    print(grid.sort_values("All", ascending=False))


if __name__ == "__main__":
    main()
