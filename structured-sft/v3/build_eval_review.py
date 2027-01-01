"""Build the v3 eval metadata review (v3-plan.md §3, step 2).

For every eval volume, compare what v2 prints with what the ledger snapshot would print, field
by field (genre, audience, date, author gender). A difference becomes one decision row, except
genre changes that only drop or alter a subgenre (same broad label), which are accepted without
review (user, Q3). An appendix adds a few train volumes (user, Q7): v2 put them in a cell held
out of SFT, v3 withdraws their genre, and the title makes the v2 label look right.

Outputs in v3/review/:
  eval_metadata.md    one entry per volume: catalog record, each proposed change with the
                      ledger's reason, auditor answers, front matter, an excerpt, and the
                      volume's eval questions
  eval_metadata.csv   one row per decision; the user fills `verdict`:
                        y      accept the proposed value
                        v2     keep the v2 value
                        none   print no line
                        <any other value from the vocabulary>
                      and optionally `note`

    uv run --with pandas --with pyarrow python structured-sft/v3/build_eval_review.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "cpt"))
sys.path.insert(0, str(ROOT / "cpt/audit"))
import labels_v1 as L1  # noqa: E402

SNAPSHOT = ROOT / "metadata/snapshots/ledger-2026-12-31-d34e5dbde9.parquet"
INSTANCES = ROOT / "structured-sft/data/structured_instances.parquet"
OUT = HERE / "review"
PRINTABLE = {"gold", "trusted"}
FIELDS = ["genre", "audience", "date", "gender"]
ORDER = {"genre": 0, "date": 1, "audience": 2, "gender": 3}
# Q7 appendix: chosen by reading the 38 train volumes that leave a held cell because v3
# withdraws their genre. These are the ones whose titles support the v2 label.
APPENDIX = ["32044074352675", "32044070726427", "HXP3NH", "HXHS59", "32044041851452",
            "32044011632924", "HWEKCR", "32044019196781"]
TEXT_SOURCES = [ROOT / "cpt/audit/scoped/sample.parquet", ROOT / "cpt/audit/pilot/sample.parquet",
                *sorted((ROOT / "cpt/audit/waves").glob("*.parquet"))]


def broad(x):
    return x.split(" (")[0] if isinstance(x, str) else None


def texts() -> pd.DataFrame:
    parts = [pd.read_parquet(p, columns=["barcode", "front", "excerpt1"]) for p in TEXT_SOURCES]
    return pd.concat(parts).drop_duplicates("barcode", keep="last").set_index("barcode")


def v2_values(v: pd.Series) -> dict:
    return {
        "genre": v.genre_display_v2 if bool(v.genre_assertable_v2) else None,
        "audience": "juvenile" if v.juvenile_v2 == "y" else "adult",
        "date": int(v.voice_year),
        "gender": v.gender if v.gender in ("male", "female") else None,
    }


def ledger_values(l: pd.Series) -> dict:
    out = {}
    for f in FIELDS:
        val = l[f + "_value"] if l[f + "_tier"] in PRINTABLE else None
        out[f] = None if pd.isna(val) else (int(val) if f == "date" else val)
    return out


def decisions(barcodes, V, L) -> list[dict]:
    rows = []
    for b in barcodes:
        a, p, l = v2_values(V.loc[b]), ledger_values(L.loc[b]), L.loc[b]
        for f in FIELDS:
            if a[f] == p[f]:
                continue
            if f == "genre" and a[f] and p[f] and broad(a[f]) == broad(p[f]):
                continue                                   # subgenre only: accepted (Q3)
            rows.append({"barcode": b, "field": f, "v2": a[f] if a[f] is not None else "none",
                         "proposed": p[f] if p[f] is not None else "none",
                         "reason": l[f + "_reason"] if isinstance(l[f + "_reason"], str) else ""})
    return rows


def fmt(x, n):
    x = " ".join(str(x).split()) if isinstance(x, str) else ""
    return x if len(x) <= n else x[:n].rsplit(" ", 1)[0] + "…"


def entry(i, b, rows, V, L, I, T, rep, section) -> list[str]:
    v, l = V.loc[b], L.loc[b]
    a = rep.get(b, (None, None, None))[1]
    out = [f"## {i}. {b} | {section} | {v.period} | v2 cell: {v.cell_v2}",
           f"- title: {v.title}",
           f"- author: {v.author_display} | LC: {v.lc_class}",
           f"- dates: voice year **{int(v.voice_year)}** (what v2 prints) | catalog {int(v.date)} | "
           f"first pub. {int(v.fpub_final)} | edition {int(v.edition_year)}"
           + (f" | voice date: {v.voice_date}" if isinstance(v.voice_date, str) and v.voice_date != str(int(v.voice_year)) else "")]
    for r in rows:
        out.append(f"- **{r['field']}:** {r['v2']} → **{r['proposed']}**  ({r['reason']})")
    if a:
        out.append(f"- auditor: juvenile **{a['juvenile']}**; roles: {', '.join(a['roles']) or '—'}; "
                   f"edition statement: {a['edition_statement'] or '—'}"
                   + (f"; credentials: {'; '.join(a['title_page_credentials'])}" if a["title_page_credentials"] else ""))
        out.append(f"- auditor's reasoning: {a['reason']}")
    if b in T.index:
        out.append(f"- front matter: {fmt(T.at[b, 'front'], 600)}")
        out.append(f"- excerpt: {fmt(T.at[b, 'excerpt1'], 400)}")
    qs = I[I.barcode == b]
    out.append(f"- questions ({section}):")
    for q in qs.itertuples():
        out.append(f"    - {fmt(q.question_core, 300)}")
    return out + [""]


def main():
    I = pd.read_parquet(INSTANCES)
    V = I.drop_duplicates("barcode").set_index("barcode")
    L = pd.read_parquet(SNAPSHOT).set_index("barcode")
    T = texts()
    rep = L1.audit_replies()
    ev = sorted(V.index[V.split == "eval"])
    rows = decisions(ev, V, L)
    app = decisions(APPENDIX, V, L)
    assert all(r["field"] == "genre" for r in app) and len({r["barcode"] for r in app}) == len(APPENDIX)

    by_vol = {}
    for r in rows:
        by_vol.setdefault(r["barcode"], []).append(r)
    # Genre-group changes and lost genres first, then by first field, then period and title.
    def key(b):
        fs = by_vol[b]
        return (min(ORDER[r["field"]] for r in fs), V.at[b, "period"], V.at[b, "title"])
    vols = sorted(by_vol, key=key)

    md = ["# v3 eval metadata review", "",
          f"Ledger snapshot `{SNAPSHOT.name}`. {len(vols)} eval volumes, {len(rows)} decisions; then an "
          f"appendix of {len(APPENDIX)} train volumes (Q7).", "",
          "Each entry shows what v2 prints and what v3 would print (**bold**), with the ledger's reason. "
          "Changes that only drop or alter a subgenre are already accepted and not listed. "
          "Record verdicts in `eval_metadata.csv`: `y` (accept), `v2` (keep), `none` (print no line), "
          "or another value. `note` is optional.", "",
          "Counts by field: " + ", ".join(f"{f} {sum(r['field'] == f for r in rows)}" for f in FIELDS), ""]
    csv, n = [], 0
    for section, order, rs in (("eval", vols, by_vol), ("train (appendix)", APPENDIX, None)):
        if section != "eval":
            md += ["# Appendix: train volumes leaving a held cell (Q7)", "",
                   "v2 put each of these in a cell held out of SFT; v3 withdraws the genre, so model G "
                   "would see its date. The titles suggest the v2 label may be right.", ""]
        for b in order:
            n += 1
            vr = rs[b] if rs else [r for r in app if r["barcode"] == b]
            md += entry(n, b, vr, V, L, I, T, rep, section)
            for r in vr:
                csv.append({"n": n, "barcode": b, "split": V.at[b, "split"], "title": fmt(V.at[b, "title"], 90),
                            "field": r["field"], "v2": r["v2"], "proposed": r["proposed"],
                            "reason": r["reason"], "verdict": "", "note": ""})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "eval_metadata.md").write_text("\n".join(md))
    pd.DataFrame(csv).to_csv(OUT / "eval_metadata.csv", index=False)
    c = pd.DataFrame(csv)
    print(f"{c.barcode.nunique()} volumes, {len(c)} decisions")
    print(c.groupby(["split", "field"]).size())
    print(c[c.split == "eval"].groupby(["field", "reason"]).size())


if __name__ == "__main__":
    main()
