"""Build question specs from tagged opportunities (Stage 2; rule-driven, no model calls).

    python stage2/build_specs.py                 # -> work/2/specs.jsonl and work/2/cells.jsonl
    python stage2/build_specs.py --set pilot     # dry run on the 1c pilot -> work/2/pilot_*

A spec is not text. It fixes, for one opportunity: which metadata the question may state, how
the date is phrased, and the framing template. Stage 3 writes the question from it. The
passage itself is not copied; Stage 3 looks it up by passage_id in the frozen 1b file.

Order of draws (so that each spec can be regenerated from its own seed):
  1. per spec, from its seed: one coin flip per metadata field, capped at 3 fields;
  2. across specs, from the global seed: blank or re-flip specs so the no-metadata share
     lands at the target if it fell outside the 5-10% band;
  3. per spec, from its seed: date phrasing, then the framing template.

Plan: sft/stage1b-2-plan.md, Part 4.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage1b"))
sys.path.insert(0, os.path.join(SFT, "codebook"))

from common1b import VOLUMES, WORK, check_frozen, load_config  # noqa: E402
from render import approved_types  # noqa: E402
from dates import phrase_date  # noqa: E402

W2 = os.path.join(WORK, "2")
W1D = os.path.join(WORK, "1d")
TEMPLATES = ["integrated_present", "header_past", "header_present", "persona",
             "period_voiced", "source_attributed"]
FIELDS = ["date", "genre", "occupation", "audience", "nationality", "gender"]


def cfg() -> dict:
    return load_config("stage2.yaml")


def spec_seed(seed: int, opp_id: str) -> int:
    return int(hashlib.sha1(f"{seed}:{opp_id}".encode()).hexdigest()[:8], 16)


def s(x) -> str:
    return "" if x is None or (isinstance(x, float) and x != x) else str(x)


def available(vol: dict) -> dict[str, str]:
    """Field -> the value a question would state, for fields this volume has."""
    out = {"date": "referent"}                    # the referent year; phrased later
    if vol.get("genre_assertable") in (True, "True", 1) and s(vol.get("genre_display")):
        out["genre"] = s(vol["genre_display"])
    for f, col in (("occupation", "occupation_display"), ("nationality", "nationality_demonym"),
                   ("gender", "gender")):
        if s(vol.get(col)):
            out[f] = s(vol[col])
    if s(vol.get("juvenile")) == "y":
        out["audience"] = "juvenile"
    return out


def rates(mc: dict, mode: str, vol: dict) -> dict[str, float]:
    r = mc["rates"]
    boosted = s(vol.get("genre_top")) in mc["nationality_boost_genres"]
    return {"date": r["date"], "genre": r["genre"][mode], "occupation": r["occupation"],
            "audience": r["audience"]["juvenile" if s(vol.get("juvenile")) == "y" else "other"],
            "nationality": r["nationality"]["boosted" if boosted else "default"],
            "gender": r["gender"]}


def flip(avail: dict, rt: dict, cap: int, rng: random.Random) -> list[str]:
    chosen = [f for f in FIELDS if rng.random() < rt[f] and f in avail]
    if len(chosen) > cap:
        chosen = sorted(rng.sample(chosen, cap), key=FIELDS.index)
    return chosen


def template_weights(tc: dict, mode: str, fields: list[str]) -> dict[str, float]:
    n = len(fields)
    w = dict(tc)
    if mode == "performance" or n == 0:
        w["header_past"] = 0
    if n == 0:
        w["header_present"] = 0
        w["source_attributed"] = 0
    if n < 2:
        w["persona"] = 0
    if "date" in fields:
        w["period_voiced"] = 0
    return w


def adjust_band(specs: list[dict], ctx: dict, mc: dict, rng: random.Random) -> dict:
    """Bring the no-metadata share into the band, at the target. Returns before/after."""
    lo, hi = mc["no_metadata_band"]
    target = mc["no_metadata_target"]
    n = len(specs)
    empty = [i for i, x in enumerate(specs) if not x["_fields"]]
    before = len(empty) / max(n, 1)
    if before < lo:
        full = [i for i, x in enumerate(specs) if x["_fields"]]
        for i in rng.sample(full, round(target * n) - len(empty)):
            specs[i]["_fields"] = []
            specs[i]["_blanked"] = True
    elif before > hi:
        k = len(empty) - round(target * n)
        for i in rng.sample(empty, k):
            avail, rt = ctx[i]
            for _ in range(100):                     # flip again until something comes up
                f = flip(avail, rt, mc["max_fields"], rng)
                if f:
                    specs[i]["_fields"] = f
                    specs[i]["_reflipped"] = True
                    break
    after = sum(not x["_fields"] for x in specs) / max(n, 1)
    return {"before": round(before, 4), "after": round(after, 4)}


def build(opps: list[dict], vols: dict[str, dict], c: dict, modes: dict[str, str]
          ) -> tuple[list[dict], dict]:
    mc, tc, dc = c["metadata"], c["templates"], c["dates"]
    rng = random.Random(c["seed"])
    opps = sorted(opps, key=lambda o: o["opp_id"])
    rng.shuffle(opps)
    opps = opps[: c["max_specs"]]
    specs, ctx = [], []
    for o in opps:
        vol = vols[o["barcode"].upper()]
        mode = modes[o["answer_type"]]
        seed = spec_seed(c["seed"], o["opp_id"])
        r = random.Random(seed)
        avail, rt = available(vol), rates(mc, mode, vol)
        specs.append({"o": o, "vol": vol, "mode": mode, "seed": seed, "rng": r,
                      "_fields": flip(avail, rt, mc["max_fields"], r)})
        ctx.append((avail, rt))
    band = adjust_band(specs, ctx, mc, rng)
    out = []
    for x, (avail, _) in zip(specs, ctx):
        o, r, fields = x["o"], x["rng"], x["_fields"]
        meta, granularity = {}, None
        for f in fields:
            if f == "date":
                granularity, meta["date"] = phrase_date(o["referent_year"], dc, r)
            else:
                meta[f] = avail[f]
        w = template_weights(tc, x["mode"], fields)
        template = r.choices(TEMPLATES, weights=[w[t] for t in TEMPLATES])[0]
        out.append({
            "spec_id": o["opp_id"], "opp_id": o["opp_id"], "passage_id": o["passage_id"],
            "barcode": o["barcode"], "answer_type": o["answer_type"], "response_mode": x["mode"],
            "span": o["span"], "context_span": o["context_span"],
            "period_contrast": o["period_contrast"], "anchor": o["anchor"],
            "proposed_question": o["question"], "standalone": o["standalone"], "fit": o["fit"],
            "publication_date": o["publication_date"], "referent_date": o["referent_date"],
            "referent_year": o["referent_year"], "metadata": meta, "date_phrasing": granularity,
            "template": template, "seed": x["seed"],
            "adjusted": "blanked" if x.get("_blanked") else
                        "reflipped" if x.get("_reflipped") else None,
            "genre_top": s(x["vol"].get("genre_top")),
        })
    return out, {"no_metadata": band, "n_opportunities": len(opps)}


def cells(specs: list[dict], seed: int) -> list[dict]:
    """One spec at random for each (template, answer type) cell that has any (plan 4.7)."""
    rng = random.Random(seed)
    by = {}
    for sp in specs:
        by.setdefault((sp["template"], sp["answer_type"]), []).append(sp)
    return [dict(rng.choice(by[k]), cell=list(k)) for k in sorted(by)]


def load_inputs(set_: str) -> tuple[list[dict], dict[str, dict]]:
    opps = [json.loads(l) for l in open(os.path.join(W1D, f"{set_}_opportunities.jsonl"))]
    if set_ == "production":
        check_frozen()
        v = pd.read_csv(VOLUMES, dtype={"barcode": str})
    else:
        v = pd.read_parquet(os.path.join(WORK, "volumes.parquet"))
        v = v[v.barcode.str.upper().isin({o["barcode"].upper() for o in opps})]
    vols = {b.upper(): r for b, r in zip(v.barcode, v.to_dict("records"))}
    return opps, vols


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["pilot", "production"], default="production")
    a = ap.parse_args()
    c = cfg()
    opps, vols = load_inputs(a.set)
    modes = approved_types(production=True)
    specs, info = build(opps, vols, c, modes)
    os.makedirs(W2, exist_ok=True)
    pre = "" if a.set == "production" else "pilot_"
    with open(os.path.join(W2, f"{pre}specs.jsonl"), "w") as f:
        for sp in specs:
            f.write(json.dumps(sp, ensure_ascii=False) + "\n")
    cs = cells(specs, c["seed"])
    with open(os.path.join(W2, f"{pre}cells.jsonl"), "w") as f:
        for sp in cs:
            f.write(json.dumps(sp, ensure_ascii=False) + "\n")
    with open(os.path.join(W2, f"{pre}build_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(f"{len(specs)} specs, {len(cs)} cells -> {W2}/{pre}specs.jsonl; no-metadata share "
          f"{info['no_metadata']['before']:.1%} -> {info['no_metadata']['after']:.1%}")


if __name__ == "__main__":
    main()
