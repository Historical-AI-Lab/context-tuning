"""Draw the step-6 human review sample: ~100 structured pairs, stratified.

Six per answer type (by template where possible), then topped up from rows with a
hardcode, a subject_ambiguous flag, or an empty draw, so the rare paths are seen.
Writes review/review_sample.md (original, structured, notes) and review/review_sample.csv
(with an empty verdict column for the user).

    uv run --with pandas --with pyarrow python structured-sft/draw_review.py
"""
from pathlib import Path
import json
import pandas as pd

HERE = Path(__file__).resolve().parent
SEED = 20261228
s = pd.read_parquet(HERE / "data/structured_instances.parquet")
s = s[s.split != "hold"]

picked = []
for at, g in s.groupby("answer_type"):
    g = g.sample(frac=1, random_state=SEED)
    # one per template first, then fill to 6
    first = g.drop_duplicates("template").head(6)
    rest = g.drop(first.index).head(6 - len(first))
    picked += list(first.index) + list(rest.index)
pool = s.drop(picked)
extras = [
    pool[pool.hardcodes_shown.apply(len) > 0].sample(6, random_state=SEED),
    pool[pool.question_hardcodes.str.contains("nationality|occupation")].sample(3, random_state=SEED),
    pool[pool["flags"].apply(lambda f: "subject_ambiguous" in f)].sample(3, random_state=SEED),
    pool[pool.terminus_post_quem.notna()].sample(3, random_state=SEED),
]
ex = pd.concat(extras)
ex = ex[~ex.index.duplicated()]
R = s.loc[picked].assign(why="answer type").pipe(
    lambda d: pd.concat([d, ex.assign(why="rare path")])).reset_index(drop=True)
R.insert(0, "n", range(1, len(R) + 1))

L = ["# Structured SFT: review sample", "",
     f"{len(R)} pairs: six per answer type, plus {len(ex)} drawn for rare paths (hardcodes, "
     "nationality/occupation records, subject_ambiguous flags, termini). Each shows the "
     "original v1 question, then the structured version exactly as training will see it. "
     "Record verdicts in review_sample.csv (ok / fix / drop, with a note).", ""]
for _, r in R.iterrows():
    meta = f"{r.answer_type} · {r.template} · {r.split} · voice {r.voice_year} · `{r.spec_id}`"
    notes = []
    if len(r.hardcodes_shown): notes.append(f"hardcoded: {', '.join(r.hardcodes_shown)}")
    hc = [h for h in json.loads(r.question_hardcodes) if h["field"] in ("nationality", "occupation")]
    if hc: notes.append("recorded: " + "; ".join(f"{h['field']}={h['value']}" for h in hc))
    if r.terminus_post_quem is not None and r.terminus_post_quem == r.terminus_post_quem:
        notes.append(f"terminus {int(r.terminus_post_quem)}")
    if r.empty_draw: notes.append("empty draw")
    if len(r["flags"]): notes.append("flags: " + ", ".join(r["flags"]))
    notes.append("genotype: " + ", ".join(f"{k}={v}" for k, v in json.loads(r.context_genotype).items()))
    L += [f"### {r.n}. {meta}", "", "**Original:**", "", "> " + r.question_v1.replace("\n", "\n> "), "",
          "**Structured:**", "", "```", r.question_structured, "```", "", "*" + " · ".join(notes) + "*", ""]
(HERE / "review").mkdir(exist_ok=True)
(HERE / "review/review_sample.md").write_text("\n".join(L))
R[["n", "spec_id", "answer_type", "template", "why", "question_v1", "question_structured"]].assign(
    verdict="", note="").to_csv(HERE / "review/review_sample.csv", index=False)
print(len(R), R.why.value_counts().to_dict(), R.answer_type.nunique(), "answer types")
