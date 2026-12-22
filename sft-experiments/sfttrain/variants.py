"""E2: counterfactual-date variants of the eval questions (phase2-plan.md §6).

For every eval question that mentions a date (`mention_date`, typed by `date_phrasing`), we
write one variant per other period, changing only the date mention:

  exact / around   every occurrence of the mentioned year shifts by 20 * (j - i) years,
                   where i is the row's period and j the supplied period, so the year keeps
                   its position within the period ("around 1885" -> "around 1845")
  decade           "the 1910s" shifts the same way ("the 1890s"); the spelled-out form
                   "the first decade of the twentieth century" (= the 1900s) is rewritten
                   as a numeric decade and flagged `rephrased`
  century_part     only three phrases occur (middle of the nineteenth, late nineteenth,
                   early twentieth century), so these rows get one variant per *other
                   phrase*, in the same grammatical form (noun phrase or hyphenated
                   adjective); supplied_period is left empty and they stay out of the
                   period x period ridge

Each item also gets a 'true' row (the unchanged question), so E2 scores need no join, and,
where the date sits in a `{date: ...}` header, an 'undated' variant with that key removed.

Rows that cannot be varied cleanly are listed with a reason in the skip file. Other years in
the question (6% of dated rows) are left alone and counted in `other_years`.

    python -m sfttrain.variants            # refuses to overwrite the frozen file
    python -m sfttrain.variants --force
"""

from __future__ import annotations

import argparse
import re
import sys

import pandas as pd

from . import data as D

OUT = D.HERE / "data" / "eval_variants_date_v1.parquet"
SKIPS = D.HERE / "data" / "eval_variants_date_v1_skipped.csv"
AUDIT = D.HERE / "data" / "eval_variants_date_v1_audit.md"

PERIODS = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]
YEAR_RANGE = (1700, 1990)     # shifted years must stay plausible

FIRST_DECADE = re.compile(r"(?i)\bthe first decade of the twentieth century\b")

# century parts: label -> (noun regex, adjective regex [must contain a hyphen]), outputs
CENTURY = {
    "mid19": (r"middle of the nineteenth century", r"mid-nineteenth[- ]century"),
    "late19": (r"late nineteenth century", r"late-nineteenth[- ]century|late nineteenth-century"),
    "early20": (r"early twentieth century",
                r"early-twentieth[- ]century|early twentieth-century"),
}
CENTURY_NOUN = {"mid19": "middle of the nineteenth century",
                "late19": "late nineteenth century", "early20": "early twentieth century"}
CENTURY_ADJ = {"mid19": "mid-nineteenth-century", "late19": "late-nineteenth-century",
               "early20": "early-twentieth-century"}
CENTURY_OF_MENTION = {"the middle of the nineteenth century": "mid19",
                      "the late nineteenth century": "late19",
                      "the early twentieth century": "early20"}

HEADER = re.compile(r"\{([^{}]*)\}")


def _year_pattern(y: str) -> re.Pattern:
    return re.compile(rf"(?<!\d){y}(?!\d)")


def shift_year(question: str, year: int, shift: int):
    """Replace every standalone occurrence of `year` (not its decade form) by year+shift."""
    pat = re.compile(rf"(?<!\d){year}(?![\d])(?!s\b)")
    new, n = pat.subn(str(year + shift), question)
    return new, n


def shift_decade(question: str, decade: int, shift: int):
    new, n = re.subn(rf"(?<!\d){decade}s\b", f"{decade + shift}s", question)
    rephrased = False
    if n == 0 and decade == 1900:
        rep = f"the {1900 + shift}s"
        new, n = FIRST_DECADE.subn(lambda m: rep.capitalize() if m.group(0)[0] == "T" else rep,
                                   question)
        rephrased = n > 0
    return new, n, rephrased


def _cap(src: str, rep: str) -> str:
    return rep[0].upper() + rep[1:] if src[:1].isupper() else rep


def shift_century(question: str, src: str, dst: str):
    """Swap one century-part phrase for another, keeping its grammatical form: the noun
    phrase ("the late nineteenth century") or the hyphenated adjective, whose indefinite
    article is re-agreed ("a mid-nineteenth-century", "an early-twentieth-century")."""
    noun_s, adj_s = CENTURY[src]
    adj_d, noun_d = CENTURY_ADJ[dst], CENTURY_NOUN[dst]

    def adj_repl(m):
        art = m.group("art")
        if art and art.lower() == "the":
            # "the mid-nineteenth century" is a noun phrase despite its hyphen
            body = adj_d if m.group("adj").lower().endswith("-century") else noun_d
            return art + " " + body
        if art:
            new_art = "an" if adj_d[0] in "aeiou" else "a"
            return _cap(art, new_art) + " " + adj_d
        return _cap(m.group("adj"), adj_d)

    new, n1 = re.subn(rf"(?i)(?:\b(?P<art>an?|the) )?\b(?P<adj>{adj_s})\b", adj_repl,
                      question)
    new, n2 = re.subn(rf"(?i)\b{noun_s}\b(?!-)", lambda m: _cap(m.group(0), noun_d), new)
    return new, n1 + n2


def drop_date_header(question: str):
    """Remove the `date:` key from a {..} header; drop the header line if it empties.
    Returns None when the date is not (only) in a header."""
    m = HEADER.search(question)
    if not m or "date:" not in m.group(1):
        return None
    keys = [k.strip() for k in re.split(r",\s*(?=[a-z][a-z ]*:)", m.group(1))]
    rest = [k for k in keys if not k.startswith("date:")]
    if rest:
        return question[:m.start()] + "{" + ", ".join(rest) + "}" + question[m.end():]
    out = (question[:m.start()] + question[m.end():]).lstrip("\n ")
    return out


def other_years(question: str, mentioned: str | None) -> int:
    ys = set(re.findall(r"(?<!\d)1[6-9]\d\d(?!\d)", question))
    if mentioned:
        ys -= set(re.findall(r"\d{4}", mentioned))
    return len(ys)


def build(df: pd.DataFrame | None = None, rows_to_vary: pd.DataFrame | None = None):
    """Variants for the eval split, or for `rows_to_vary` (e.g. the pilot's dev slice)."""
    df = D.load_instances() if df is None else df
    ev = df[df.split == "eval"] if rows_to_vary is None else rows_to_vary
    rows, skips = [], []

    def add(r, variant, question, supplied, kind, n_repl=0, rephrased=False):
        rows.append({"spec_id": r.spec_id, "variant": variant, "question": question,
                     "answer": r.answer, "actual_period": r.period,
                     "supplied_period": supplied, "shift_kind": kind,
                     "date_phrasing": r.date_phrasing, "mention_date": r.mention_date,
                     "n_replaced": n_repl, "rephrased": rephrased,
                     "other_years": other_years(r.question_v1, r.mention_date)})

    for r in ev.itertuples():
        q, ph = r.question_v1, r.date_phrasing
        if ph is None or pd.isna(ph):
            skips.append((r.spec_id, "no date mention"))
            continue
        i = PERIODS.index(r.period)
        made = []
        if ph in ("exact", "around"):
            year = int(re.search(r"\d{4}", r.mention_date).group())
            for j, p in enumerate(PERIODS):
                if j == i:
                    continue
                new, n = shift_year(q, year, 20 * (j - i))
                if n and YEAR_RANGE[0] <= year + 20 * (j - i) <= YEAR_RANGE[1]:
                    made.append((f"p{p}", new, p, "year", n, False))
        elif ph == "decade":
            dec = int(re.search(r"\d{4}", r.mention_date).group())
            for j, p in enumerate(PERIODS):
                if j == i:
                    continue
                new, n, reph = shift_decade(q, dec, 20 * (j - i))
                if n:
                    made.append((f"p{p}", new, p, "decade", n, reph))
        elif ph == "century_part":
            src = CENTURY_OF_MENTION.get(r.mention_date)
            if src is None:
                skips.append((r.spec_id, f"century phrase without variants: {r.mention_date}"))
                continue
            for dst in CENTURY:
                if dst != src:
                    new, n = shift_century(q, src, dst)
                    if n:
                        made.append((f"c{dst}", new, None, "century_part", n, False))
        if not made:
            skips.append((r.spec_id, f"{ph}: mention '{r.mention_date}' not found in question"))
            continue
        add(r, "true", q, r.period, "true")
        for v, new, sup, kind, n, reph in made:
            assert new != q, (r.spec_id, v)
            add(r, v, new, sup, kind, n, reph)
        und = drop_date_header(q)
        if und is not None and und != q:
            add(r, "undated", und, None, "undated")
    out = pd.DataFrame(rows)
    sk = pd.DataFrame(skips, columns=["spec_id", "reason"])
    return out, sk


def audit_sample(var: pd.DataFrame, n: int = 50, seed: int = 0) -> str:
    """Markdown with n items (stratified by shift kind), each true question and its variants."""
    items = (var[var.variant != "true"].drop_duplicates("spec_id")
             .groupby("shift_kind", group_keys=False)[list(var.columns)]
             .apply(lambda g: g.sample(min(len(g), max(1, n * len(g) // var.spec_id.nunique()
                                                         + 1)), random_state=seed)))
    ids = list(items.spec_id.unique())[:n]
    L = ["# E2 date variants: audit sample", "",
         f"{len(ids)} items, stratified by shift kind. Check that only the date changed, "
         "that the new date reads naturally, and that nothing else in the question now "
         "contradicts it.", ""]
    for sid in ids:
        g = var[var.spec_id == sid]
        t = g[g.variant == "true"].iloc[0]
        L += [f"## {sid} ({t.date_phrasing}: {t.mention_date}; period {t.actual_period})", "",
              # fenced, because some Markdown viewers hide a leading "{date: ...}" line
              "```text", f"[true] {t.question}"]
        for v in g[g.variant != "true"].itertuples():
            flag = " (rephrased)" if v.rephrased else ""
            L += ["", f"[{v.variant}]{flag} {v.question}"]
        L += ["```", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    if OUT.exists() and not a.force:
        sys.exit(f"{OUT} exists and is frozen; pass --force to rebuild")
    var, sk = build()
    var.to_parquet(OUT, index=False)
    sk.to_csv(SKIPS, index=False)
    AUDIT.write_text(audit_sample(var))
    n_items = var.spec_id.nunique()
    print(f"{n_items} items varied, {len(var)} rows; {len(sk)} skipped")
    print(var.shift_kind.value_counts().to_string())
    print(sk.reason.str.split(":").str[0].value_counts().to_string())


if __name__ == "__main__":
    main()
