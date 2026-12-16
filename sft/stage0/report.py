"""Write sft/work/stage0_report.md from sft/work/volumes.parquet (plan 2.7).

    python sft/stage0/report.py
"""
from __future__ import annotations

import os
from collections import Counter

import pandas as pd

from common import WORK, load_config, parse_qid_list
from allocate import strata


def md(df: pd.DataFrame) -> str:
    return df.to_markdown() if hasattr(df, "to_markdown") else "```\n" + df.to_string() + "\n```"


def coverage(v: pd.DataFrame) -> pd.Series:
    return pd.Series({
        "date": v.date.notna().mean(),
        "genre asserted (conf >= min)": v.genre_assertable.mean(),
        "genre label (any conf)": (~v.genre_top.isin(["none", "tie"])).mean(),
        "juvenile = y": (v.juvenile == "y").mean(),
        "gender": (v.gender != "").mean(),
        "nationality": (v.nationality_demonym != "").mean(),
        "occupation": (v.occupation_display != "").mean(),
        "reliable author": v.author_reliable.mean(),
    }).map(lambda x: f"{x:.1%}")


def main():
    cfg = load_config()
    v = pd.read_parquet(os.path.join(WORK, "volumes.parquet"))
    k = v[v.gate == "keep"]
    L = ["# Stage 0 report", "",
         f"Volumes with text: {len(v):,}. Kept: {len(k):,} "
         f"(eval {int((k.split == 'eval').sum())}, dev {int((k.split == 'dev').sum())}).", "",
         "## Gates (first failing reason)", "", md(v.gate.value_counts().to_frame("volumes")), "",
         "## Date status of kept volumes", "",
         "`death_year`: first publication within "
         f"{cfg['dates']['posthumous_max_gap']} years after the author's death; the death year is used.", "",
         md(k.date_status.value_counts().to_frame("volumes")), "",
         "## Field coverage", "",
         md(pd.DataFrame({"all volumes": coverage(v), "kept": coverage(k)})), "",
         "## Genre confidence (kept)", "",
         md(k.genre_conf.value_counts().sort_index().to_frame("volumes")), ""]

    s = strata(k)
    gd = pd.crosstab(s.stratum_genre, s.decade, margins=True)
    L += ["## Genre x decade (kept; 1830 = 1831-39)", "", md(gd), ""]
    ga = pd.crosstab(s[s.genre_assertable].stratum_genre, s[s.genre_assertable].decade, margins=True)
    L += ["## Genre x decade, genre assertable only", "", md(ga), ""]
    jg = pd.crosstab(s.stratum_genre, s.juvenile, margins=True)
    L += ["## Juvenile x genre (kept)", "", md(jg), ""]

    L += ["## Display values (kept)", "",
          "These strings are what prompts and the codebook will show.", "",
          "### Nationality", "", md(k.nationality_demonym.replace("", "(blank)").value_counts().to_frame("volumes")), "",
          "### Nationality status", "", md(k.nationality_status.value_counts().to_frame("volumes")), "",
          "### Top 40 occupation displays", "",
          md(k.occupation_display.replace("", "(blank)").value_counts().head(40).to_frame("volumes")), "",
          "### Genre displays", "", md(k.genre_display.replace("", "(blank)").value_counts().to_frame("volumes")), ""]

    # Unmapped labels among reliable kept authors, to extend the maps.
    from rules import load_nationality_map, load_occupation_map
    from common import VOCAB
    natmap = load_nationality_map(os.path.join(VOCAB, "nationality_map.tsv"))
    occmap = load_occupation_map(os.path.join(VOCAB, "occupation_map.tsv"))
    rel = k[k.author_reliable]
    un_o, un_n = Counter(), Counter()
    for s_ in rel.occupations_raw:
        un_o.update(lab for lab in parse_qid_list(s_) if lab not in occmap)
    for s_ in rel.citizenships_raw:
        un_n.update(lab for lab in parse_qid_list(s_) if lab not in natmap)
    L += ["## Unmapped labels (kept volumes, reliable authors)", "",
          "### Occupation (top 40)", "",
          md(pd.Series(dict(un_o.most_common(40)), name="volumes").to_frame()), "",
          "### Nationality (top 20)", "",
          md(pd.Series(dict(un_n.most_common(20)), name="volumes").to_frame()), ""]

    path = os.path.join(WORK, "stage0_report.md")
    with open(path, "w") as f:
        f.write("\n".join(L))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
