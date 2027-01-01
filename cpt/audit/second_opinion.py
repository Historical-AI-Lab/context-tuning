"""Step 5c: second opinion on other-group alternatives (user, 2026-12-30).

When the auditor rejected a label and offered an alternative in a different grid group, the
alternative is sent back as the proposed label in a fresh request at medium effort.
Only a clean `confirm` adopts it; anything else goes to the human queue (SFT) or withholds
(CPT).

Scope: the 409 SFT volumes whose v2 label would change group, plus within-cap CPT volumes
published before 1871 (where cells stay short after the full audit).

    $PY cpt/audit/second_opinion.py build     # writes audit/waves/second.parquet
    $PY cpt/audit/second_opinion.py report    # adoption, human queue (audit/review/second_opinion_queue.md)
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import stopping as S  # noqa: E402
from auditor import REPLIES, read_jsonl, system_prompt  # noqa: E402
from common import INSTANCES  # noqa: E402

OUT = HERE / "waves/second.parquet"


def build():
    o = pd.read_parquet(HERE / "work/sft_outcomes.parquet")
    v = S.verdicts().set_index("barcode")
    sft = o[o.outcome == "changed group (alt offered)"].copy()
    sft = pd.DataFrame({"barcode": sft.barcode, "period": sft.period, "queue": "sft " + sft.split,
                        "first_label": sft.genre_display_v2, "proposed_genre": sft.barcode.map(v.genre_alternative),
                        "title": sft.title, "author_display": sft.author_display,
                        "publication_date": sft.publication_date, "lc_class": sft.lc_class,
                        "juvenile_candidate": False})
    c = S.state()
    a = c[c.audited & (c.year < 1871) & (c.genre_verdict == "reject") & c.genre_alternative.notna()
          & (c.genre_alternative.map(S.group_of) != c.proposed.map(S.group_of)) & ~c.barcode.isin(sft.barcode)]
    cpt = pd.DataFrame({"barcode": a.barcode, "period": a.period, "queue": "cpt",
                        "first_label": a.proposed, "proposed_genre": a.genre_alternative,
                        "title": a.title, "author_display": a.author_display, "publication_date": a.year,
                        "lc_class": a.lc_class, "juvenile_candidate": a.audience_tier.eq("audit")})
    w = pd.concat([sft, cpt], ignore_index=True)
    w["cell_group"] = w.proposed_genre.map(S.group_of)
    S.write_wave(w, "_second")
    (HERE / "waves/wave_second.parquet").rename(OUT)
    # keep the first label alongside (write_wave keeps only its own columns)
    d = pd.read_parquet(OUT).merge(w[["barcode", "first_label"]], on="barcode")
    d.to_parquet(OUT, index=False)
    print(d["queue"].value_counts().to_dict())


def replies():
    _, h = system_prompt()
    first, second = {}, {}
    for r in read_jsonl(REPLIES):
        if r["prompt_hash"] != h or not r["reply"] or "sonnet" not in r["model"]:
            continue
        (second if r.get("set") == "second" else first)[r["barcode"]] = r["reply"]
    return first, second


def report():
    d = pd.read_parquet(OUT)
    first, second = replies()
    d = d[d.barcode.isin(second)].copy()
    d["first_reason"] = d.barcode.map(lambda b: first[b]["reason"])
    for k in ["genre_verdict", "genre_alternative", "reason"]:
        d["second_" + k] = d.barcode.map(lambda b: second[b][k])
    d["adopt"] = d.second_genre_verdict.eq("confirm")
    d["is_sft"] = d["queue"].str.startswith("sft")
    d[["barcode", "queue", "period", "title", "first_label", "proposed_genre", "adopt", "second_genre_verdict",
       "second_genre_alternative", "first_reason", "second_reason"]].to_csv(HERE / "work/second_opinion.csv", index=False)
    print(pd.crosstab(d["queue"], d.second_genre_verdict, margins=True))
    q = d[d.is_sft & ~d.adopt].sort_values(["queue", "period", "barcode"])
    rev = HERE / "review"
    rev.mkdir(exist_ok=True)
    lines = [f"# SFT genre review: {len(q)} volumes", "",
             "The first audit rejected the v2 label and suggested a label in another grid group. A second,",
             "independent audit of that suggestion did not cleanly confirm it. Write your decision in",
             "`second_opinion_decisions.csv` (column `decision`: the v2 label, the suggested label, any",
             "other label from the 51, or `none`).", ""]
    for n, r in enumerate(q.itertuples(), 1):
        lines += [f"## {n}. {r.barcode} | {r.queue} | {r.period}",
                  f"- title: {r.title}",
                  f"- author: {r.author_display} | date: {r.publication_date} | LC: {r.lc_class}",
                  f"- **v2 label:** {r.first_label} → **suggested:** {r.proposed_genre} → second audit: "
                  f"**{r.second_genre_verdict}**" + (f" (suggests {r.second_genre_alternative})"
                                                      if isinstance(r.second_genre_alternative, str) else ""),
                  f"- first audit: {r.first_reason}",
                  f"- second audit: {r.second_reason}",
                  f"- front matter: {r.front[:600]}", ""]
    (rev / "second_opinion_queue.md").write_text("\n".join(lines))
    dec = rev / "second_opinion_decisions.csv"
    if not dec.exists():
        q.assign(decision="", note="")[["barcode", "queue", "title", "first_label", "proposed_genre",
                                        "second_genre_alternative", "decision", "note"]].to_csv(dec, index=False)
    print(f"SFT human queue: {len(q)} → {rev / 'second_opinion_queue.md'}")


if __name__ == "__main__":
    {"build": build, "report": report}[sys.argv[1]]()
