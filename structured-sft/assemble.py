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
                                 context, question_structured, sample_seed
  metadataless_instances.parquet same rows and order, empty Context (overrides hardcodes)
  model_g_instances.parquet      date and genre removed in SFT-held cells (holdout_class_v2
                                 joint or sft_only); rows there with a date or genre
                                 hardcode dropped
  assembly_report.md

    uv run --with pandas --with pyarrow python structured-sft/assemble.py
"""
from __future__ import annotations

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


def genotype(r, genre_str: dict) -> dict:
    g = {"date": str(int(r.voice_year)),
         "audience": "juvenile" if r.juvenile_v2 == "y" else "adult"}
    if r.genre_assertable_v2:
        g["genre"] = genre_str[r.genre_display_v2]
    if r.gender in ("male", "female"):
        g["gender"] = r.gender
    return g


def hardcoded_fields(reply: dict, r, geno: dict, stats: Counter) -> list[str]:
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
    if form in FORM_GENRE and "genre" in geno and r.genre_top_v2 in FORM_GENRE[form]:
        fields.add("genre")
        stats["genre hardcode from named form"] += 1
    return [f for f in FIELD_ORDER if f in fields]


def render(context: dict, q: str) -> tuple[str, str]:
    lines = [f"{LABEL[f]}: {context[f]}" for f in FIELD_ORDER if f in context]
    ctx = "\n".join(["Context:"] + lines)
    return ctx, f"{ctx}\n\nQuestion:\n{q}"


def main():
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
        geno = genotype(r, gs)
        hard = hardcoded_fields(rep, r, geno, stats)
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
            "manual_edit": bool(reps[r.spec_id].get("manual_edit")),
            "sample_seed": f"{GLOBAL_SEED}:{r.spec_id}",
        })
    add = pd.DataFrame(rec)
    s = d.merge(add, on="spec_id", how="left", validate="1:1")
    assert list(s.spec_id) == list(d.spec_id)

    # Metadataless twin: same rows, same order, empty Context.
    m = s.copy()
    m["expressed_fields"] = [[] for _ in range(len(m))]
    m["context"] = "Context:"
    m["question_structured"] = ["Context:\n\nQuestion:\n" + q for q in m.question_core]

    # Model G: drop date and genre in SFT-held cells; drop rows there that hardcode either.
    g = s.copy()
    held = g.holdout_class_v2.isin(["joint", "sft_only"])
    hard_dg = g.hardcodes_shown.apply(lambda x: bool({"date", "genre"} & set(x)))
    dropped = g[held & hard_dg]
    g = g[~(held & hard_dg)].copy()
    held = g.holdout_class_v2.isin(["joint", "sft_only"])
    for i in g.index[held]:
        geno = json.loads(g.at[i, "context_genotype"])
        shown = [f for f in g.at[i, "expressed_fields"] if f not in ("date", "genre")]
        ctx, full = render({f: geno[f] for f in shown}, g.at[i, "question_core"])
        g.at[i, "expressed_fields"], g.at[i, "context"], g.at[i, "question_structured"] = shown, ctx, full

    OUT.mkdir(exist_ok=True)
    s.to_parquet(OUT / "structured_instances.parquet", index=False)
    m.to_parquet(OUT / "metadataless_instances.parquet", index=False)
    g.to_parquet(OUT / "model_g_instances.parquet", index=False)
    write_report(s, g, dropped, stats)


def write_report(s, g, dropped, stats):
    nh = s[s.split != "hold"]
    n_exp = nh.expressed_fields.apply(len)
    L = ["# Assembly report", "",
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
    juv = nh[nh.expressed_fields.apply(lambda x: "audience" in x) & (nh.juvenile_v2 == "y")]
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
          f"Rows in SFT-held cells (joint or sft_only): {s.holdout_class_v2.isin(['joint', 'sft_only']).sum()}. "
          f"Dropped for a date or genre hardcode: {len(dropped)} "
          f"({(dropped.split == 'train').sum()} train, {(dropped.split == 'eval').sum()} eval); by cell: "
          f"{dropped.cell_v2.value_counts().to_dict()}.", "",
          f"Model G file: {len(g)} rows.", ""]
    L += ["## Examples", ""]
    for _, r in s.sample(4, random_state=1).iterrows():
        L += ["```", r.question_structured, "```", ""]
    (OUT / "assembly_report.md").write_text("\n".join(L))
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
