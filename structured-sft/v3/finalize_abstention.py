"""Apply the user's abstention review and the year rule; write the final abstention rows.

Input: work/abstention_draw.csv (draw_abstention.py) and review/abstention.csv (user verdicts).
Verdicts: y = keep; n = drop (none were given, 2027-01-01); blank = keep; anything else = the
user's corrected answer, used verbatim.

Year rule (user, 2027-01-01). When the question names a year (or a decade such as "the 1870s")
later than the synthetic date, and the refusal does not already name a year, the refusal gets a
short second sentence giving the present year, e.g. "It is currently 1833." The sentences below
are the user's own forms from the review. A few general refusals are fused instead ("I beg to say
that I cannot answer a question about 1863 in the year 1838."), sparingly. The rule is applied to
rows the user did not review; reviewed rows keep the user's verdict exactly.

Where the refusal already names the year ("the Education Act of 1870"), the sentence is added to
a random three quarters of rows (user, 2027-01-01, following the 9 of 12 such rows edited in
review). That draw, and the sentences for those rows, use their own generator, so the other rows'
sentences do not move.

Output: work/abstention_final.csv (the draw's columns, with `answer` final, `answer_drawn` the
pre-review refusal, and `answer_source` = user_edit | year_rule | drawn).
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DRAW = HERE / "work/abstention_draw.csv"
REVIEW = HERE / "review/abstention.csv"
OUT = HERE / "work/abstention_final.csv"
SEED = 20270101

# The user's forms from the review. {D} = synthetic date.
YEAR_SENTENCES = [
    "It is currently {D}.",
    "The current date is {D}.",
    "The current year is {D}.",
    "Today's date is {D}.",
    "The present date is {D}.",
    "This is still the year {D}.",
    "It is still the year {D}.",
    "It is still {D}.",
    "The year is now {D}.",
    "Please remember, this is the year {D}.",
    "The date is presently {D}.",
    "This is the year {D}.",
]
# Used only when the question names one later year: {Y} is that year or decade.
ASK_SENTENCE = "You ask about {Y}, but the current date is {D}."
# General refusals that can be fused with the year, and their fused forms.
FUSE = {
    "I beg to say that I cannot answer the question.":
        "I beg to say that I cannot answer a question about {Y} in the year {D}.",
    "I cannot answer your question.": "I cannot answer a question about {Y} in the year {D}.",
    "I cannot answer the question, because the subject to which it refers is undefined.":
        "I cannot answer a question about {Y} in the year {D}.",
}
P_FUSE = 0.35      # of rows whose refusal can be fused
P_ASK = 0.15       # of rows with one later year, use the "You ask about" form
P_NAMED_YEAR = 0.75  # of rows whose refusal already names a year

YEAR = re.compile(r"\b(1[6-9]\d\d)(s?)\b")


def later_years(question: str, date: int) -> list[str]:
    """Later years and decades named in the question, in order, as they should be quoted."""
    out = []
    for m in YEAR.finditer(question):
        y, dec = int(m.group(1)), m.group(2)
        if y > date:
            label = f"the {y}s" if dec else str(y)
            if label not in out:
                out.append(label)
    return out


class Dealer:
    def __init__(self, items, rng):
        self.items, self.rng, self.deck = list(items), rng, []

    def __call__(self):
        if not self.deck:
            self.deck = list(self.rng.permutation(len(self.items)))
        return self.items[self.deck.pop()]


def year_rule(answer: str, question: str, date: int, rng, deal, rng_named, deal_named) -> str | None:
    ys = later_years(question, date)
    if not ys:
        return None
    if YEAR.search(answer):
        if rng_named.random() >= P_NAMED_YEAR:
            return None
        return f"{answer} {deal_named().format(D=date)}"
    if answer in FUSE and len(ys) == 1 and rng.random() < P_FUSE:
        return FUSE[answer].format(Y=ys[0], D=date)
    if len(ys) == 1 and rng.random() < P_ASK:
        return f"{answer} {ASK_SENTENCE.format(Y=ys[0], D=date)}"
    return f"{answer} {deal().format(D=date)}"


def main() -> None:
    d = pd.read_csv(DRAW, dtype={"barcode": str})
    r = pd.read_csv(REVIEW, dtype=str).set_index("abst_id")
    assert r.index.isin(d.abst_id).all()
    v = d.abst_id.map(r.verdict).fillna("").str.strip()
    assert not v.eq("n").any(), "rejected items: replace them from the same band first"

    rng = np.random.default_rng(SEED)
    deal = Dealer(YEAR_SENTENCES, rng)
    rng_named = np.random.default_rng(SEED + 1)
    deal_named = Dealer(YEAR_SENTENCES, rng_named)
    d["answer_drawn"] = d.answer
    d["answer_source"] = "drawn"
    reviewed = d.abst_id.isin(r.index)
    edit = reviewed & ~v.isin(["", "y"])
    d.loc[edit, "answer"] = v[edit]
    d.loc[edit, "answer_source"] = "user_edit"
    for i in d.index[~reviewed]:
        new = year_rule(d.at[i, "answer"], d.at[i, "question_core"], int(d.at[i, "date_synthetic"]), rng, deal, rng_named, deal_named)
        if new:
            d.at[i, "answer"], d.at[i, "answer_source"] = new, "year_rule"

    # Every year a final answer names as the present must equal the synthetic date.
    for row in d.itertuples():
        for m in re.finditer(r"(?:year|date is|currently|still|presently|now) (1[89]\d\d)", row.answer):
            assert int(m.group(1)) == row.date_synthetic, (row.abst_id, row.answer)
    OUT.parent.mkdir(exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{len(d)} rows -> {OUT}")
    print(d.groupby(["answer_source", "subset"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()
