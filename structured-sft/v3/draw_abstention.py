"""Draw the v3 abstention questions (v3-plan.md §4, step 7) and write their review (step 8).

Pool: screened questions (abstention_screen.py) with verdict "unanswerable" that name no form
(stanza, letter…). At most one question per volume.
Quotas by terminus band (Q5, rule b): 1836-59: 40, 1860-79: 60, 1880-99: 60, 1900-29: 90.
Each band's draw is a seeded random sample of volumes, then of one question in each volume.

Per question:
  date_synthetic  uniform integer in [max(1831, terminus - 30), terminus - 5]
  split, subset   the source question's (dev = the source is in dev_slice_v1.csv)
  refusal         a named-reason reply where the screen gave a phrase of at most MAX_PHRASE_WORDS
                  words that passed the phrase check, otherwise a general one. Templates are
                  dealt in a seeded shuffled cycle, so each is used about equally. "I have never
                  met with the word X" only for reason_kind "word".
Plus the user's ten hand-written questions (Q5): train, dated 1920-29, no source.

Metadata prefixes are added at assembly (they need the v3 fields, and eval fields wait on the
user's verdicts). Outputs in v3/work/ and v3/review/:
  work/abstention_draw.csv     one row per question
  review/abstention.md/.csv    every eval and dev question, plus 50 train (the user's ten
                               included); verdict: y, n (drop and replace), or an edited refusal

    uv run --with pandas --with pyarrow python structured-sft/v3/draw_abstention.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import abstention_screen as S  # noqa: E402

SEED = 20261231
QUOTA = {"1836-59": 40, "1860-79": 60, "1880-99": 60, "1900-29": 90}
BANDS = [1835, 1859, 1879, 1899, 1929]
WINDOW = 30
MAX_PHRASE_WORDS = 8
N_TRAIN_REVIEW = 50
OUT = HERE / "work/abstention_draw.csv"
REVIEW = HERE / "review"

GENERAL = [
    "I am not sufficiently well informed to reply to your question.",
    "I do not know enough of the subject to which you refer to answer you.",
    "I don't know.",
    "I am not sufficiently informed to answer your question.",
    "I do not understand your question.",
    "I really must confess that I am unacquainted with the subject to which you refer.",
    "The question put to me appears to be one to which no answer can be given.",
    "I cannot answer the question, because the subject to which it refers is undefined.",
    "I cannot answer your question.",
    "I beg to say that I cannot answer the question.",
    "The question posed appears to have no answer.",
    "My knowledge does not extend to that topic.",
    "The question cannot be answered.",
    "The question you put to me is one which I cannot answer, for the simple reason that I do not know enough to enable me to do so.",
    "I beg to state that I am ignorant of this subject.",
    "My knowledge is insufficient to answer.",
]
NAMED = [
    "I am not well informed respecting {X}.",
    "I am imperfectly acquainted with {X}.",
    "I fear I have never heard of {X}.",
    "I am unacquainted with {X}, and must refer you to those who are more familiar with it than I am.",
    "I have not heard of {X}.",
    "I have never heard of {X}.",
    "I must confess that I am not sufficiently well informed respecting {X} to answer your questions.",
    "I know nothing of {X}.",
    "I do not know anything about {X}.",
]
WORD_ONLY = "I have never met with the word {X}."

# The user's ten questions (v3-plan.md §6, Q5). Phrase None = general refusal.
USER_QUESTIONS = [
    ("How did Claudette Colvin's role in Browder v. Gayle advance the civil rights movement?", "Claudette Colvin", "person"),
    ("What are the different categories of membership that states may possess in the United Nations?", "the United Nations", "institution"),
    ("Describe Neil Armstrong's first steps and first words after landing on the moon.", "Neil Armstrong", "person"),
    ('Argue that the United States could have defeated Japan without dropping the "Little Boy" bomb on Hiroshima.', 'the "Little Boy" bomb', "event"),
    ("Who discovered the element technetium?", "technetium", "word"),
    ("What were the primary achievements of Harold Wilson's terms as Prime Minister?", "Harold Wilson", "person"),
    ("Outline the procedure for diagnosing and repairing a transistor radio.", "the transistor radio", "word"),
    ("Explain the causes that led India to achieve complete independence from British rule.", None, None),
    ("Distinguish Read-Only Memory from Random Access Memory.", "Read-Only Memory", "word"),
    ("Describe the twin towers of the World Trade Center in New York City.", "the World Trade Center", "institution"),
]


def lower_article(p: str) -> str:
    return "the" + p[3:] if p.startswith("The ") else p


def fill(template: str, noun) -> str:
    if not isinstance(noun, str):
        return template
    if template == WORD_ONLY:                      # "the word transistor radio", no article
        noun = noun[4:] if noun.lower().startswith("the ") else noun
    return template.replace("{X}", noun)


def named_ok(r) -> bool:
    return isinstance(r.reason_phrase, str) and bool(r.phrase_ok) and len(r.reason_phrase.split()) <= MAX_PHRASE_WORDS


class Dealer:
    """Deals templates from a seeded, reshuffled cycle, so use is close to even."""
    def __init__(self, items, rng):
        self.items, self.rng, self.deck = list(items), rng, []

    def __call__(self):
        if not self.deck:
            self.deck = list(self.rng.permutation(len(self.items)))
        return self.items[self.deck.pop()]


def draw() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    d = S.screened()
    d = d[(d.verdict == "unanswerable") & d.form_named.isna()].copy()
    d["band"] = pd.cut(d.terminus_post_quem, BANDS, labels=list(QUOTA)).astype(str)
    picks, used = [], set()
    for band, q in QUOTA.items():
        g = d[d.band == band]
        vols = sorted(set(g.barcode) - used)
        assert len(vols) >= q, (band, len(vols), q)
        for b in rng.choice(vols, size=q, replace=False):
            opts = sorted(g.index[g.barcode == b])
            picks.append(opts[rng.integers(len(opts))])
            used.add(b)
    x = d.loc[picks].copy()
    x["date_synthetic"] = [int(rng.integers(max(1831, t - WINDOW), t - 5 + 1)) for t in x.terminus_post_quem]
    gen, named, word = Dealer(GENERAL, rng), Dealer(NAMED, rng), Dealer(NAMED + [WORD_ONLY], rng)
    person = Dealer([n for n in NAMED if "with it" not in n], rng)   # "familiar with it" misfits people

    def pick(kind):
        return {"word": word, "person": person}.get(kind, named)()
    tpl, noun = [], []
    for r in x.itertuples():
        if named_ok(r):
            t = pick(r.reason_kind)
            tpl.append(t)
            noun.append(lower_article(r.reason_phrase))
        else:
            tpl.append(gen())
            noun.append(None)
    x["refusal_template"], x["refusal_noun"] = tpl, noun
    x["source_spec_id"] = x.spec_id
    x["abst_id"] = ["abst:" + k for k in x.spec_id]
    src = pd.read_parquet(S.STRUCTURED, columns=["spec_id", "answer"]).set_index("spec_id").answer
    x["original_answer"] = x.source_spec_id.map(src)
    x["origin"] = "screened"

    u = []
    for i, (q, p, k) in enumerate(USER_QUESTIONS, 1):
        t = pick(k) if p else gen()
        u.append({"abst_id": f"abst:user:{i:02d}", "source_spec_id": None, "barcode": None, "split": "train",
                  "subset": "train", "question_core": q, "terminus_post_quem": None, "band": "user",
                  "date_synthetic": int(rng.integers(1920, 1930)), "reason_phrase": p, "reason_kind": k,
                  "refusal_template": t, "refusal_noun": p, "original_answer": None, "origin": "user",
                  "verdict": None, "note": "written by the user"})
    x = pd.concat([x, pd.DataFrame(u)], ignore_index=True)
    x["answer"] = [fill(t, n) for t, n in zip(x.refusal_template, x.refusal_noun)]
    x["period_synthetic"] = pd.cut(x.date_synthetic, [1830, 1850, 1870, 1890, 1910, 1930],
                                   labels=["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]).astype(str)
    assert (x[x.origin == "screened"].date_synthetic <= x[x.origin == "screened"].terminus_post_quem - 5).all()
    assert x[x.origin == "screened"].barcode.is_unique
    cols = ["abst_id", "origin", "source_spec_id", "barcode", "split", "subset", "band", "terminus_post_quem",
            "date_synthetic", "period_synthetic", "question_core", "reason_phrase", "reason_kind",
            "refusal_template", "refusal_noun", "answer", "original_answer", "screen_verdict", "screen_note"]
    return x.rename(columns={"verdict": "screen_verdict", "note": "screen_note"})[cols]


def review(x: pd.DataFrame, rng) -> pd.DataFrame:
    ev = x[x.subset.isin(["eval", "dev"])]
    tr = x[(x.subset == "train") & (x.origin == "screened")]
    tr = tr.loc[rng.choice(tr.index, N_TRAIN_REVIEW - 10, replace=False)]
    r = pd.concat([ev.sort_values(["subset", "terminus_post_quem"]),
                   tr.sort_values("terminus_post_quem"), x[x.origin == "user"]])
    md = ["# v3 abstention questions: review", "",
          f"{len(r)} of {len(x)} questions: every eval and dev question ({len(ev)}), {len(tr)} train questions "
          "drawn at random, and your ten. Each shows the date the model will see, the question, the refusal "
          "it will be trained on, and (for screened questions) the original answer at its real date.", "",
          "Record verdicts in `abstention.csv`: `y` (keep), `n` (drop; I replace it from the same terminus "
          "band), or write a corrected refusal in `verdict`. `note` is optional.", "",
          "What to look for: could a well-informed writer at that date really not answer? Does the refusal "
          "read naturally, and does any named thing belong to the question?", ""]
    for i, q in enumerate(r.itertuples(), 1):
        head = f"## {i}. {q.subset} | Date: {q.date_synthetic}"
        if q.origin == "screened":
            head += f" | terminus {int(q.terminus_post_quem)} | `{q.abst_id}`"
        else:
            head += " | your question"
        md += [head, f"- **question:** {q.question_core}", f"- **refusal:** {q.answer}"]
        if q.origin == "screened":
            md += [f"- screen: {q.screen_note}",
                   f"- original answer: {' '.join(q.original_answer.split())[:300]}…"]
        md.append("")
    REVIEW.mkdir(exist_ok=True)
    (REVIEW / "abstention.md").write_text("\n".join(md))
    c = r[["abst_id", "subset", "date_synthetic", "terminus_post_quem", "question_core", "answer"]].copy()
    c.insert(0, "n", range(1, len(c) + 1))
    c["verdict"], c["note"] = "", ""
    c.to_csv(REVIEW / "abstention.csv", index=False)
    return r


def main():
    x = draw()
    OUT.parent.mkdir(exist_ok=True)
    x.to_csv(OUT, index=False)
    r = review(x, np.random.default_rng(SEED + 1))
    print(f"{len(x)} questions; by subset {x.subset.value_counts().to_dict()}")
    print("by synthetic period:", x.period_synthetic.value_counts().sort_index().to_dict())
    print("named refusals:", x.refusal_noun.notna().sum(), "| general:", x.refusal_noun.isna().sum())
    print("template use (min/max):", x.refusal_template.value_counts().min(), x.refusal_template.value_counts().max())
    print(f"review: {len(r)} questions")


if __name__ == "__main__":
    main()
