"""Turn the user's eval-metadata verdicts into rows for metadata/decisions.csv.

Input: structured-sft/v3/review/eval_verdicts.csv (the user's filled copy of eval_metadata.csv).
Verdict codes: y = adopt the proposed value; v2 = keep the v2 value; anything else = that value
(`none` = no value printed). Every row becomes a gold decision, including "keep v2", so the ledger
stops drifting from what the user approved.

EXTRA holds decisions that came out of the review notes rather than the verdict column.

Output: structured-sft/v3/work/decisions_from_review.csv, in decisions.csv's columns. The CPT
session owns metadata/ and appends these rows there before rebuilding the ledger.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERDICTS = HERE / "review/eval_verdicts.csv"
OUT = HERE / "work/decisions_from_review.csv"
GENRES = ROOT / "structured-sft/genre_strings.csv"
DECIDED_ON = "2027-01-01"
BY = "user (SFT v3 eval review)"
FIELDS = {"genre", "audience", "date", "gender"}

# Decisions from the review notes and the follow-up discussion (2027-01-01).
EXTRA = [
    # n52 note: "this is also juvenile"
    ("32044028895472", "audience", "juvenile", "review n52 note: also juvenile"),
    # Legislative debates reported verbatim are speeches (debates); journals (minutes) stay
    # government (legislative journal). Consistency with the Congressional Record verdicts.
    ("HNNX98", "genre", "speeches (debates)",
     "Hawaiian Hansard: verbatim debates; same rule as Congressional Record and Hansard"),
    ("32044011686235", "genre", "speeches (debates)",
     "Abridgment of the Debates of Congress: condensed Annals/Register/Globe debates"),
    # n133 note: the SFT answer is the editor's 1900 introduction to a school edition, not the poem
    ("HN6KXF", "genre", "textbook",
     "In Memoriam, 1900 school edition; answer is the editor's prose introduction"),
]


def main() -> None:
    d = pd.read_csv(VERDICTS, dtype=str)
    assert d.verdict.notna().all(), "blank verdicts"
    assert set(d.field) <= FIELDS, set(d.field) - FIELDS
    v = d.verdict.str.strip()
    value = v.where(~v.eq("y"), d.proposed).where(~v.eq("v2"), d.v2)
    rows = pd.DataFrame({
        "barcode": d.barcode, "field": d.field, "value": value, "tier": "gold",
        "decided_on": DECIDED_ON, "by": BY,
        "note": "review n" + d.n + ": " + d.reason.fillna("") + "; verdict " + v
                + d.note.fillna("").map(lambda s: f"; user note: {s}" if s else ""),
    })
    extra = pd.DataFrame([dict(barcode=b, field=f, value=val, tier="gold", decided_on=DECIDED_ON,
                               by=BY, note=n) for b, f, val, n in EXTRA])
    out = pd.concat([rows, extra], ignore_index=True)

    genres = set(pd.read_csv(GENRES).genre_display_v2)
    g = out[(out.field == "genre") & (out.value != "none")]
    assert g.value.isin(genres).all(), sorted(set(g.value) - genres)
    dt = out[(out.field == "date") & (out.value != "none")]
    assert dt.value.str.fullmatch(r"1[89]\d\d").all(), list(dt.value)
    assert out[out.field == "audience"].value.isin(["adult", "juvenile", "none"]).all()
    assert out[out.field == "gender"].value.isin(["male", "female", "none"]).all()
    assert not out.duplicated(["barcode", "field"]).any(), "two decisions for one field"

    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"{len(out)} rows ({len(rows)} from verdicts, {len(extra)} extra) -> {OUT}")
    print(out.groupby(["field", out.value.eq("none").map({True: "none", False: "value"})]).size().to_string())


if __name__ == "__main__":
    main()
