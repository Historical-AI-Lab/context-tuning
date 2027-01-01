"""Assemble the structured SFT dataset (plan.md §3, step 5; main-experimental-plan.md).

Inputs: instances.parquet (genotype, v2 columns), work/replies.jsonl (latest Opus reply
under the current codebook hash), work/manual_edits.jsonl, work/accepted.jsonl,
genre_strings.csv.

Per row:
1. question_core: the model's reply, or a manual edit.
2. Genotype fields (known values only): date = voice_year (always); genre = preface string
   for genre_display_v2 when genre_assertable_v2; audience = juvenile/adult from
   juvenile_v2 (always); gender = male/female when known.
3. Hardcodes. The model's date/genre/audience/gender hardcodes, plus a genre hardcode from
   the named form when it agrees with the volume's genre (FORM_GENRE). The value shown is
   always the genotype's, never the model's wording; a hardcode for a field the genotype
   doesn't know is dropped (and counted). An audience hardcode that disagrees with the
   genotype (a passage addressed to children in a book for adults) withholds the audience
   line for that row. Nationality and occupation hardcodes are only
   recorded.
4. Sampling, seeded per row: 0.10 empty context; otherwise each known field with
   p = date .85, genre .85, audience .85, gender .60. Hardcoded fields are always shown,
   unless the empty draw came up (plan Q5).
5. Render:
       Context:
       Date: 1874
       Genre: novel
       Audience: adult
       Author gender: male

       Question:
       <question_core>
   An empty draw renders "Context:" with no lines under it.

Outputs, in instances.parquet order, in data/:
  structured_instances.parquet   every instances column + question_core, question_hardcodes,
                                 hardcodes_shown, terminus_post_quem, flags, expressed_fields,
                                 context, question_structured, sample_seed, question_full
                                 (every known field shown, no dropout: the evaluation layout,
                                 main-experimental-plan.md; the same in all three files)
  metadataless_instances.parquet same rows and order, empty Context (overrides hardcodes)
  model_g_instances.parquet      date and genre removed in SFT-held cells (holdout_class_v2
                                 joint or sft_only); rows there with a date or genre
                                 hardcode dropped
  assembly_report.md

Version v3 (`--version v3`, 2027-01-01; v3-plan.md): writes to data/v3/. Every printed field comes
from the *_v3 columns (variant_v3.py, one ledger snapshot): date = date_v3, genre = genre_preface_v3,
audience = audience_v3, gender = gender_v3, each only where printable, so a field may be absent
(v2 always printed date and audience). Model G uses holdout_class_v3. The per-row seeds are v2's,
so a row whose printed metadata did not change comes out identical to v2.
v3 also appends the abstention rows (v3/work/abstention_final.csv: questions moved before their
terminus, answered with a period refusal):
  - spec_id "abst:<source spec_id>" (or "abst:user:NN" for the user's ten), is_abstention True;
    the source's instance columns, except voice_year/period/date_v3/period_v3 = the synthetic
    date, answer = the refusal, original_answer = the source's answer.
  - Context: Date always shown (it is what makes the question unanswerable, even where the
    source drew an empty context); the source's v3 genre/audience/gender sampled as usual with
    the row's own seed. The user's ten have a Date line only.
  - cell_v3 = the source's grid genre in the synthetic period; in_sft_restricted_v3 drops the row
    if that cell is held out of SFT; curve_u and the other set columns are the source's.
    The user's ten: own author group, unassigned, in every training set, curve_u seeded.
  - metadataless: every abstention row, empty Context (v3-plan Q6).
  - model G: abstention rows whose synthetic cell is held out of SFT are dropped (without Date
    the refusal makes no sense); the rest keep their Context.

    uv run --with pandas --with pyarrow python structured-sft/assemble.py [--version v3]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from convert import INSTANCES, REPLIES, WORK, read_jsonl, system_prompt  # noqa: E402

OUT = HERE / "data"
ABSTENTION = HERE / "v3/work/abstention_final.csv"
CELLS_V2 = HERE.parent / "sft-experiments/holdout_cells_v2.yaml"
HELD_SFT = ["joint", "sft_only"]
GLOBAL_SEED = 20261227
P_EMPTY = 0.10
P_FIELD = {"date": 0.85, "genre": 0.85, "audience": 0.85, "gender": 0.60}
FIELD_ORDER = ["date", "genre", "audience", "gender"]
LABEL = {"date": "Date", "genre": "Genre", "audience": "Audience", "gender": "Author gender"}
# Named form -> volume genre_top values it implies (codebook: "Write a stanza" in a poetry
# volume is hardcoded; a stanza quoted in a history is not). "dialogue" implies nothing.
FORM_GENRE = {
    "stanza": {"poetry"}, "poem": {"poetry"}, "song": {"poetry"}, "hymn": {"poetry", "religion"},
    "letter": {"letters"}, "note": {"letters"}, "sermon": {"religion"}, "speech": {"speeches"},
    "lecture": {"lectures"}, "prayer": {"religion"},
}


def row_rng(spec_id: str) -> np.random.Generator:
    h = hashlib.sha256(f"{GLOBAL_SEED}:{spec_id}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little"))


def load_replies(h: str) -> dict[str, dict]:
    reps = {r["spec_id"]: r for r in read_jsonl(REPLIES)
            if r["set"] == "all" and r["prompt_hash"] == h and r.get("reply")}
    for e in read_jsonl(WORK / "manual_edits.jsonl"):
        if e["prompt_hash"] == h:
            reps[e["spec_id"]]["reply"]["question_core"] = e["question_core"]
            reps[e["spec_id"]]["manual_edit"] = True
    accepted = {a["spec_id"] for a in read_jsonl(WORK / "accepted.jsonl") if a["prompt_hash"] == h}
    bad = [k for k, r in reps.items() if r["problems"] and k not in accepted]
    assert not bad, f"unresolved problems: {bad}"
    return reps


def genotype(r, genre_str: dict, version: str = "v2") -> dict:
    if version == "v3":
        g = {}
        if pd.notna(r.date_v3):
            g["date"] = str(int(r.date_v3))
        if r.genre_assertable_v3:
            g["genre"] = r.genre_preface_v3
        if isinstance(r.audience_v3, str):
            g["audience"] = r.audience_v3
        if isinstance(r.gender_v3, str):
            g["gender"] = r.gender_v3
        return g
    g = {"date": str(int(r.voice_year)),
         "audience": "juvenile" if r.juvenile_v2 == "y" else "adult"}
    if r.genre_assertable_v2:
        g["genre"] = genre_str[r.genre_display_v2]
    if r.gender in ("male", "female"):
        g["gender"] = r.gender
    return g


def hardcoded_fields(reply: dict, r, geno: dict, stats: Counter, version: str = "v2") -> list[str]:
    fields = set()
    for h in reply["question_hardcodes"]:
        f = h["field"]
        if f in ("nationality", "occupation"):
            continue
        if f not in geno:
            stats[f"hardcode dropped, {f} unknown in genotype"] += 1
            continue
        if f == "audience" and h["value"].lower() != geno["audience"]:
            # The question addresses children inside a book for adults (or the reverse):
            # neither value can be shown without contradicting the question or the book.
            stats["audience hardcode disagrees with genotype (audience withheld)"] += 1
            geno.pop("audience")
            continue
        fields.add(f)
    form = reply.get("form_named")
    top = r.genre_top_v3 if version == "v3" else r.genre_top_v2
    if form in FORM_GENRE and "genre" in geno and top in FORM_GENRE[form]:
        fields.add("genre")
        stats["genre hardcode from named form"] += 1
    return [f for f in FIELD_ORDER if f in fields]


def render(context: dict, q: str) -> tuple[str, str]:
    lines = [f"{LABEL[f]}: {context[f]}" for f in FIELD_ORDER if f in context]
    ctx = "\n".join(["Context:"] + lines)
    return ctx, f"{ctx}\n\nQuestion:\n{q}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=["v2", "v3"], default="v2")
    version = ap.parse_args().version
    out = OUT / "v3" if version == "v3" else OUT
    hc = "holdout_class_v3" if version == "v3" else "holdout_class_v2"
    h = system_prompt()[1]
    d = pd.read_parquet(INSTANCES)
    reps = load_replies(h)
    missing = set(d.spec_id) - set(reps)
    assert not missing, f"{len(missing)} rows lack a reply"
    gs = pd.read_csv(HERE / "genre_strings.csv").set_index("genre_display_v2").preface.to_dict()

    stats = Counter()
    rec = []
    for r in d.itertuples():
        rep = reps[r.spec_id]["reply"]
        geno = genotype(r, gs, version)
        hard = hardcoded_fields(rep, r, geno, stats, version)
        rng = row_rng(r.spec_id)
        empty = rng.random() < P_EMPTY
        draws = {f: rng.random() for f in FIELD_ORDER}  # drawn for every field, so seeds stay aligned
        if empty:
            shown = []
        else:
            shown = [f for f in FIELD_ORDER if f in geno and (f in hard or draws[f] < P_FIELD[f])]
        ctx, full = render({f: geno[f] for f in shown}, rep["question_core"])
        rec.append({
            "spec_id": r.spec_id, "question_core": rep["question_core"],
            "question_hardcodes": json.dumps(rep["question_hardcodes"], ensure_ascii=False),
            "hardcodes_shown": hard, "terminus_post_quem": rep["terminus_post_quem"],
            "form_named": rep["form_named"], "flags": rep["flags"],
            "empty_draw": empty, "expressed_fields": shown,
            "context_genotype": json.dumps(geno, ensure_ascii=False),
            "context": ctx, "question_structured": full,
            "question_full": render(geno, rep["question_core"])[1],
            "manual_edit": bool(reps[r.spec_id].get("manual_edit")),
            "sample_seed": f"{GLOBAL_SEED}:{r.spec_id}",
        })
    add = pd.DataFrame(rec)
    s = d.merge(add, on="spec_id", how="left", validate="1:1")
    assert list(s.spec_id) == list(d.spec_id)
    if version == "v3":
        s["is_abstention"] = False
        s = pd.concat([s, abstention_rows(s)], ignore_index=True)
        s["date_synthetic"] = s.date_synthetic.astype("Int64")
        s["date_v3"] = s.date_v3.astype("Int64")

    # Metadataless twin: same rows, same order, empty Context.
    m = s.copy()
    m["expressed_fields"] = [[] for _ in range(len(m))]
    m["context"] = "Context:"
    m["question_structured"] = ["Context:\n\nQuestion:\n" + q for q in m.question_core]

    # Model G: drop date and genre in SFT-held cells; drop rows there that hardcode either.
    g = s.copy()
    held = g[hc].isin(HELD_SFT)
    hard_dg = g.hardcodes_shown.apply(lambda x: bool({"date", "genre"} & set(x)))
    if version == "v3":      # an abstention row's Date is effectively hardcoded
        hard_dg |= g.is_abstention
    dropped = g[held & hard_dg]
    g = g[~(held & hard_dg)].copy()
    held = g[hc].isin(HELD_SFT)
    for i in g.index[held]:
        geno = json.loads(g.at[i, "context_genotype"])
        shown = [f for f in g.at[i, "expressed_fields"] if f not in ("date", "genre")]
        ctx, full = render({f: geno[f] for f in shown}, g.at[i, "question_core"])
        g.at[i, "expressed_fields"], g.at[i, "context"], g.at[i, "question_structured"] = shown, ctx, full

    out.mkdir(exist_ok=True)
    s.to_parquet(out / "structured_instances.parquet", index=False)
    m.to_parquet(out / "metadataless_instances.parquet", index=False)
    g.to_parquet(out / "model_g_instances.parquet", index=False)
    write_report(s, g, dropped, stats, version, out)


def abstention_rows(s: pd.DataFrame) -> pd.DataFrame:
    """The v3 abstention rows, built on their source rows (see the module docstring)."""
    import yaml
    a = pd.read_csv(ABSTENTION, dtype={"barcode": str, "source_spec_id": str})
    cls_of = {c: k for k, cells in yaml.safe_load(CELLS_V2.read_text())["classes"].items() for c in cells}
    src = s.set_index("spec_id")
    v2_cols = [c for c in s.columns if c.endswith("_v2") and c.startswith(("cell", "holdout", "in_sft"))]
    rows = []
    for x in a.itertuples():
        date = int(x.date_synthetic)
        if x.origin == "user":
            r = {c: None for c in s.columns}
            r.update(split="train", author_group=x.abst_id, author_display=None,
                     in_sft_full=True, in_sft_restricted=True, in_sft_matched=True,
                     in_sft_restricted_v3=True, in_sft_matched_v3=True,
                     curve_u=float(row_rng(x.abst_id).random()), grid_genre_v3=None,
                     genre_assertable_v3=False, genre_assertable_v2=False, holdout_class="none")
            geno = {"date": str(date)}
        else:
            r = src.loc[x.source_spec_id].to_dict()
            assert r["split"] == x.split and r["barcode"] == x.barcode, x.abst_id
            geno = json.loads(r["context_genotype"])
            geno["date"] = str(date)
            geno = {f: geno[f] for f in FIELD_ORDER if f in geno}
            r["original_answer"] = r["answer"]
            for c in v2_cols:
                r[c] = None
        period = x.period_synthetic
        grid = r["grid_genre_v3"]
        cell = (grid if isinstance(grid, str) else "unassigned") + " | " + period
        r.update(spec_id=x.abst_id, is_abstention=True, source_spec_id=x.source_spec_id,
                 origin=x.origin, date_synthetic=date, voice_year=float(date), period=period,
                 date_v3=date, period_v3=period, cell_v3=cell, holdout_class_v3=cls_of.get(cell, "none"),
                 answer=x.answer, answer_source=x.answer_source, refusal_template=x.refusal_template,
                 refusal_noun=x.refusal_noun, question_core=x.question_core,
                 terminus_post_quem=x.terminus_post_quem, question_hardcodes="[]",
                 hardcodes_shown=["date"], form_named=None, flags=[], manual_edit=False,
                 sample_seed=f"{GLOBAL_SEED}:{x.abst_id}", context_genotype=json.dumps(geno))
        r["in_sft_restricted_v3"] = bool(r["in_sft_full"]) and r["holdout_class_v3"] not in HELD_SFT
        rng = row_rng(x.abst_id)
        rng.random()                              # the empty draw, ignored: Date is always shown
        draws = {f: rng.random() for f in FIELD_ORDER}
        shown = [f for f in FIELD_ORDER if f in geno and (f == "date" or draws[f] < P_FIELD[f])]
        r["empty_draw"] = False
        r["expressed_fields"] = shown
        r["context"], r["question_structured"] = render({f: geno[f] for f in shown}, x.question_core)
        r["question_full"] = render(geno, x.question_core)[1]
        rows.append(r)
    out = pd.DataFrame(rows)
    assert out.spec_id.is_unique and not out.spec_id.isin(s.spec_id).any()
    return out


def write_report(s, g, dropped, stats, version="v2", out=OUT):
    hc = "holdout_class_v3" if version == "v3" else "holdout_class_v2"
    cell = "cell_v3" if version == "v3" else "cell_v2"
    ab = s[s.is_abstention] if version == "v3" else s.iloc[:0]
    s = s[~s.is_abstention] if version == "v3" else s
    if version == "v3":      # abstention rows are reported in their own section
        dropped = dropped[~dropped.is_abstention]
    nh = s[s.split != "hold"]
    n_exp = nh.expressed_fields.apply(len)
    L = [f"# Assembly report ({version})", "",
         f"{len(s)} rows ({(s.split == 'train').sum()} train, {(s.split == 'eval').sum()} eval, "
         f"{(s.split == 'hold').sum()} hold). Shares below exclude hold rows.", "",
         "## Fields expressed per question", "",
         pd.DataFrame({"questions": n_exp.value_counts().sort_index(),
                       "share": (n_exp.value_counts(normalize=True).sort_index() * 100).round(1)}).to_markdown(), "",
         "## Each field", ""]
    known = {f: nh.context_genotype.apply(lambda x, f=f: f in json.loads(x)).mean() for f in FIELD_ORDER}
    shown = {f: nh.expressed_fields.apply(lambda x, f=f: f in x).mean() for f in FIELD_ORDER}
    L += [pd.DataFrame({"known in genotype %": {f: round(100 * known[f], 1) for f in FIELD_ORDER},
                        "expressed %": {f: round(100 * shown[f], 1) for f in FIELD_ORDER}}).to_markdown(), ""]
    juv = nh[nh.expressed_fields.apply(lambda x: "audience" in x)
             & nh.context.str.contains("Audience: juvenile")]
    L += [f"Questions expressing Audience: juvenile: {len(juv)} ({(juv.split == 'train').sum()} train).", ""]
    gx = nh[nh.expressed_fields.apply(lambda x: "genre" in x)]
    L += ["Most common Genre lines: " + ", ".join(
        f"{k} ({v})" for k, v in gx.context.str.extract(r"Genre: (.+)")[0].value_counts().head(8).items()), ""]
    L += ["## Hardcodes", "",
          f"Rows with a shown hardcode: {(s.hardcodes_shown.apply(len) > 0).sum()}; "
          f"by field: {dict(Counter(f for x in s.hardcodes_shown for f in x))}.",
          f"Rows where the empty draw overrode a hardcode: "
          f"{(s.empty_draw & (s.hardcodes_shown.apply(len) > 0)).sum()}.", ""]
    L += [f"- {k}: {v}" for k, v in stats.items()] + [""]
    L += ["## Model G", "",
          f"Rows in SFT-held cells (joint or sft_only): {s[hc].isin(HELD_SFT).sum()}. "
          f"Dropped for a date or genre hardcode: {len(dropped)} "
          f"({(dropped.split == 'train').sum()} train, {(dropped.split == 'eval').sum()} eval); by cell: "
          f"{dropped[cell].value_counts().to_dict()}.", "",
          f"Model G file: {len(g)} rows.", ""]
    if len(ab):
        from datetime import date
        L += ["## Abstention rows", "",
              f"{len(ab)} rows ({(ab.split == 'train').sum()} train, {(ab.split == 'eval').sum()} eval); "
              f"made {date.today()} from {ABSTENTION.relative_to(HERE)}.", "",
              pd.crosstab(ab.period_v3, ab.split, margins=True).to_markdown(), "",
              f"Refusal answers: {ab.answer_source.value_counts().to_dict()}. "
              f"Fields shown besides Date: "
              f"{dict(Counter(f for x in ab.expressed_fields for f in x if f != 'date'))}. "
              f"In an SFT-held cell (dropped from model G, out of the v3 restricted set): "
              f"{ab[hc].isin(HELD_SFT).sum()}.", ""]
        for _, r in ab.sample(3, random_state=1).iterrows():
            L += ["```", r.question_structured, "", "Answer:", r.answer, "```", ""]
    L += ["## Examples", ""]
    for _, r in s.sample(4, random_state=1).iterrows():
        L += ["```", r.question_structured, "```", ""]
    (out / "assembly_report.md").write_text("\n".join(L))
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
