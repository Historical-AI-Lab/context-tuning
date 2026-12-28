"""Draw the 150-row pilot sample for the structured conversion (plan.md §4).

Allocation by answer type: 12 each for the five performance types (narration, verse,
reply, exhortation, letter), 10 short facts, 8 each for the other ten types. Within a type,
rows are drawn with weights that oversample persona (x3) and source_attributed (x2)
templates, and rows whose question mentions occupation, nationality, audience or gender
(x2). Ten rows (one each from ten types) come from the eval split. Rows whose question
appears among the codebook's worked examples are excluded.

Writes pilot/sample.csv (spec_id plus a few columns for reading). Drawn once; rerun only
with --force.
    uv run --with pandas --with pyarrow python structured-sft/draw_pilot.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "pilot/sample.csv"
SEED = 20261227
PERFORMANCE = ["narration", "verse", "reply", "exhortation", "letter"]
T_WEIGHT = {"persona": 3, "source_attributed": 2}


def codebook_questions() -> list[str]:
    text = (HERE / "codebook.md").read_text()
    return [m.strip()[:60] for m in re.findall(r"^> (.+)$", text, flags=re.M)]


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT} exists; use --force to redraw.")
    d = pd.read_parquet(ROOT / "sft-experiments/data/instances.parquet")
    ex = codebook_questions()
    d = d[~d.question_v1.apply(lambda q: any(e in q for e in ex))]
    rare = d.mentioned_v1.apply(lambda m: any(m.get(k) for k in
                                              ["occupation", "nationality", "audience", "gender"]))
    d = d.assign(w=d.template.map(T_WEIGHT).fillna(1) * np.where(rare, 2, 1))

    alloc = {t: (12 if t in PERFORMANCE else 10 if t == "short fact" else 8)
             for t in d.answer_type.unique()}
    assert sum(alloc.values()) == 150, sum(alloc.values())
    rng = np.random.default_rng(SEED)
    eval_types = list(rng.choice(sorted(alloc), size=10, replace=False))

    picks = []
    for t, n in sorted(alloc.items()):
        pool = d[d.answer_type == t]
        k_eval = 1 if t in eval_types else 0
        for split, k in [("eval", k_eval), ("rest", n - k_eval)]:
            sub = pool[pool.split == "eval"] if split == "eval" else pool[pool.split != "eval"]
            sub = sub[~sub.spec_id.isin([p for p in picks])]
            idx = rng.choice(len(sub), size=k, replace=False, p=(sub.w / sub.w.sum()).values)
            picks += list(sub.spec_id.iloc[idx])

    s = d.set_index("spec_id").loc[picks].reset_index()
    s[["spec_id", "answer_type", "template", "response_mode", "split", "voice_year",
       "genre_display_v2", "question_v1"]].to_csv(OUT, index=False)
    print(f"{len(s)} rows -> {OUT}")
    print(s.template.value_counts().to_dict())
    n_rare = s.mentioned_v1.apply(lambda m: any(m.get(k) for k in
                                   ["occupation", "nationality", "audience", "gender"])).sum()
    print(s.split.value_counts().to_dict(), "| rows mentioning a rare field:", int(n_rare))


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    main()
