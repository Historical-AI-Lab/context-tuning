"""Compare the two models' pilot replies (plan.md §4) and write pilot/report.md.

For each model (latest attempt per row, current codebook hash unless --any-hash):
problem and warning rates, warnings by kind, hardcode rate by answer type, token novelty,
cost. Then a side-by-side of every row where the two core questions differ, with the
original question, and the rows where neither model differs from the other at the end.

    uv run --with pandas --with pyarrow python structured-sft/pilot_report.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from checks import content_tokens  # noqa: E402
from convert import MODELS, REPLIES, read_jsonl, system_prompt, usage_cost, load_rows  # noqa: E402

OUT = HERE / "pilot/report.md"


def norm(s: str) -> str:
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def latest(model: str, h: str | None) -> dict[str, dict]:
    out = {}
    for r in read_jsonl(REPLIES):
        if r["set"] == "pilot" and r["model"] == model and (h is None or r["prompt_hash"] == h):
            out[r["spec_id"]] = r
    return out


def novelty(rec, row) -> float | None:
    if not rec.get("reply"):
        return None
    ct = content_tokens(rec["reply"]["question_core"])
    o = set(content_tokens(str(row.question_v1)))
    return sum(w not in o for w in ct) / len(ct) if ct else 0.0


def kinds(ws: list[str]) -> list[str]:
    return [re.split(r"[:'(0-9]", w)[0].strip() for w in ws]


def fmt_reply(rec) -> str:
    if not rec:
        return "_(no reply)_"
    if not rec.get("reply"):
        return f"_problem: {'; '.join(rec['problems'])}_"
    r = rec["reply"]
    bits = [f"> {r['question_core']}"]
    meta = []
    if r["question_hardcodes"]:
        meta.append("hardcodes: " + "; ".join(f"{h['field']}={h['value']} ({h['evidence']})"
                                              for h in r["question_hardcodes"]))
    if r["form_named"]:
        meta.append(f"form: {r['form_named']}")
    if r["terminus_post_quem"]:
        meta.append(f"terminus: {r['terminus_post_quem']}")
    if r["flags"]:
        meta.append("flags: " + ", ".join(r["flags"]))
    if rec["problems"]:
        meta.append("**problems:** " + "; ".join(rec["problems"]))
    if rec["warnings"]:
        meta.append("warnings: " + "; ".join(rec["warnings"]))
    return "\n".join(bits + ([""] + ["- " + m for m in meta] if meta else []))


def main():
    h = None if "--any-hash" in sys.argv else system_prompt()[1]
    sample = pd.read_csv(HERE / "pilot/sample.csv")
    rows = load_rows(sample.spec_id)
    reps = {name: latest(m, h) for name, m in MODELS.items()}
    L = ["# Pilot report: core-question extraction", "",
         f"Codebook hash {h or 'any'}; {len(sample)} pilot rows. "
         "Problems are hard failures (resent once); warnings are review prompts with many false alarms.", ""]

    # ---- summary per model
    summ = []
    for name, rp in reps.items():
        recs = [rp.get(k) for k in sample.spec_id]
        got = [r for r in recs if r]
        nov = [novelty(r, rows.loc[r["spec_id"]]) for r in got]
        nov = [x for x in nov if x is not None]
        summ.append({
            "model": MODELS[name], "replies": len(got),
            "with problems": sum(bool(r["problems"]) for r in got),
            "with warnings": sum(bool(r["warnings"]) for r in got),
            "hardcoded": sum(bool(r.get("reply") and r["reply"]["question_hardcodes"]) for r in got),
            "flagged by model": sum(bool(r.get("reply") and r["reply"]["flags"]) for r in got),
            "median novelty": round(pd.Series(nov).median(), 2) if nov else None,
            "novelty > .25": sum(x > .25 for x in nov),
            "mean output tokens": round(pd.Series([r["usage"]["output_tokens"] for r in got if r.get("usage")]).mean())
            if got else None,
            "cost $": round(sum(usage_cost(r["usage"], MODELS[name]) for r in got if r.get("usage")), 2),
        })
    L += ["## Summary", "", pd.DataFrame(summ).set_index("model").T.to_markdown(), ""]

    L += ["## Warnings by kind", ""]
    wk = {MODELS[n]: Counter(k for r in rp.values() for k in kinds(r["warnings"])) for n, rp in reps.items()}
    L += [pd.DataFrame(wk).fillna(0).astype(int).sort_values(list(wk)[0], ascending=False).to_markdown(), ""]

    L += ["## Hardcode rate by answer type", ""]
    hc = {}
    for n, rp in reps.items():
        s = pd.Series({k: bool(r.get("reply") and r["reply"]["question_hardcodes"]) for k, r in rp.items()})
        hc[MODELS[n]] = s.groupby(rows.loc[s.index, "answer_type"].values).mean().round(2)
    L += [pd.DataFrame(hc).to_markdown(), ""]

    # ---- side by side
    names = list(reps)
    diff, same = [], []
    for k in sample.spec_id:
        a, b = (reps[n].get(k) for n in names)
        qa = a and a.get("reply") and a["reply"]["question_core"]
        qb = b and b.get("reply") and b["reply"]["question_core"]
        (same if qa and qb and norm(qa) == norm(qb) else diff).append(k)
    L += [f"## Rows where the models differ ({len(diff)} of {len(sample)})", ""]
    for i, k in enumerate(diff, 1):
        r = rows.loc[k]
        m = {kk: v for kk, v in r.mentioned_v1.items() if v}
        L += [f"### {i}. {r.answer_type} · {r.template} · {r.voice_year} · `{k}`",
              f"*mentioned:* {json.dumps(m, ensure_ascii=False)} · *volume genre:* {r.genre_display_v2}", "",
              "**Original:**", f"> {r.question_v1}", ""]
        for n in names:
            L += [f"**{MODELS[n]}:**", fmt_reply(reps[n].get(k)), ""]
    L += [f"## Rows where the models agree ({len(same)})", ""]
    for k in same:
        r = rows.loc[k]
        L += [f"- `{r.answer_type}` · {r.question_v1}", f"  → {reps[names[0]][k]['reply']['question_core']}"]
    OUT.write_text("\n".join(L) + "\n")
    print(pd.DataFrame(summ).set_index("model").T.to_string())
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
