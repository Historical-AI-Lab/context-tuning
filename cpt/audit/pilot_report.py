"""Step 4c: score the pilot auditors against the audited SFT labels (plan §4.3).

    $PY cpt/audit/pilot_report.py      # writes cpt/audit/pilot_report.md

Genre metrics, per model and effort:
  confirm precision   share of `confirm` verdicts whose proposed label equals the gold label
                      (the plan's bar: >= 95% on the hard strata)
  error catch         share of known errors (proposed != gold) not confirmed; `reject` alone shown too
  keep rate           share of correct proposals confirmed (low = labels needlessly withheld)
  alternative         share of rejects with an alternative where it equals gold (exact, broad genre)
Juvenile: precision and recall of `y` against gold, on the juvenile candidates.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from auditor import PRICE, REPLIES, SAMPLE, read_jsonl, system_prompt, usage_cost  # noqa: E402

OUT = HERE / "pilot_report.md"
HARD = ["fallback", "stm_hard", "juvenile"]


def wilson_lo(k: int, n: int, z=1.96) -> float:
    if n == 0:
        return float("nan")
    p = k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def broad(label):
    return label.split(" (")[0] if isinstance(label, str) else None


def compatible(proposed, gold) -> bool:
    """A printed label is true if it equals gold, or is gold's broad genre (printing
    "government" for a government report is not an error)."""
    if not isinstance(gold, str) or not isinstance(proposed, str):
        return False
    return proposed == gold or ("(" not in proposed and proposed == broad(gold))


def load() -> pd.DataFrame:
    s = pd.read_parquet(SAMPLE)
    _, h = system_prompt()
    recs = [r for r in read_jsonl(REPLIES) if r["prompt_hash"] == h and r["reply"] and r.get("set", "pilot") == "pilot"]
    last = {}
    for r in recs:                      # keep the latest good attempt per (model, effort, barcode)
        last[(r["model"], r["effort"], r["barcode"])] = r
    rows = [{"model": m, "effort": e, "barcode": b, **r["reply"], "usage": r["usage"]}
            for (m, e, b), r in last.items()]
    d = pd.DataFrame(rows).merge(s, on="barcode")
    # Score against "is the printed label true", not exact match with the audited subtype.
    d["known_genre_error"] = [not compatible(p, g) and not (p is None and g is None)
                              for p, g in zip(d.proposed_genre, d.gold_genre)]
    return d


def pct(k, n):
    return f"{k / n:.1%} ({k}/{n})" if n else "—"


def genre_table(d: pd.DataFrame) -> list[str]:
    out = ["| auditor | strata | n | confirm precision (Wilson lo) | error catch (reject only) | keep rate | alternative exact / broad |",
           "|---|---|---:|---|---|---|---|"]
    for (m, e), g in d.groupby(["model", "effort"]):
        for name, sub in [("hard", g[g.stratum.isin(HARD)]), ("stm_ok + random", g[~g.stratum.isin(HARD)]),
                          ("all", g)]:
            conf = sub[sub.genre_verdict == "confirm"]
            ok = pd.Series([compatible(p, g) for p, g in zip(conf.proposed_genre, conf.gold_genre)],
                           index=conf.index, dtype=bool)
            err = sub[sub.known_genre_error]
            right = sub[~sub.known_genre_error & sub.gold_genre.notna()]
            alt = sub[(sub.genre_verdict == "reject") & sub.genre_alternative.notna()]
            ex = (alt.genre_alternative == alt.gold_genre).sum()
            br = (alt.genre_alternative.map(broad) == alt.gold_genre.map(broad)).sum()
            out.append(f"| {m.replace('claude-', '')} {e} | {name} | {len(sub)} | "
                       f"{pct(ok.sum(), len(conf))} ({wilson_lo(ok.sum(), len(conf)):.1%}) | "
                       f"{pct((err.genre_verdict != 'confirm').sum(), len(err))} "
                       f"({(err.genre_verdict == 'reject').sum()}) | "
                       f"{pct((right.genre_verdict == 'confirm').sum(), len(right))} | "
                       f"{pct(ex, len(alt))} / {br / len(alt):.0%} |" if len(alt) else
                       f"{pct(ok.sum(), len(conf))} | — | — | — |")
    return out


def stratum_table(d: pd.DataFrame) -> list[str]:
    out = ["| auditor | stratum | n | known errors | confirmed errors | correct labels confirmed |",
           "|---|---|---:|---:|---:|---|"]
    for (m, e), g in d.groupby(["model", "effort"]):
        for st, sub in g.groupby("stratum"):
            err = sub[sub.known_genre_error]
            right = sub[~sub.known_genre_error & sub.gold_genre.notna()]
            out.append(f"| {m.replace('claude-', '')} {e} | {st} | {len(sub)} | {len(err)} | "
                       f"{(err.genre_verdict == 'confirm').sum()} | "
                       f"{pct((right.genre_verdict == 'confirm').sum(), len(right))} |")
    return out


def juvenile_table(d: pd.DataFrame) -> list[str]:
    out = ["| auditor | candidates | gold y | said y | precision of y | recall of y | unsure | false y among non-candidates |",
           "|---|---:|---:|---:|---|---|---:|---:|"]
    for (m, e), g in d.groupby(["model", "effort"]):
        c = g[g.juvenile_candidate]
        y = c[c.juvenile == "y"]
        tp = (y.gold_juvenile == "y").sum()
        gy = (c.gold_juvenile == "y").sum()
        nc = g[~g.juvenile_candidate]
        out.append(f"| {m.replace('claude-', '')} {e} | {len(c)} | {gy} | {len(y)} | {pct(tp, len(y))} | "
                   f"{pct(tp, gy)} | {(c.juvenile == 'unsure').sum()} | "
                   f"{((nc.juvenile == 'y') & (nc.gold_juvenile != 'y')).sum()} |")
    return out


def cost_table(d: pd.DataFrame) -> list[str]:
    out = ["| auditor | replies | mean in (uncached) | mean cache read | mean cache write | mean out | batch $/volume | $/10k volumes |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for (m, e), g in d.groupby(["model", "effort"]):
        u = pd.DataFrame(list(g.usage))
        c = sum(usage_cost(r, m) for r in u.to_dict("records")) / len(u)
        out.append(f"| {m.replace('claude-', '')} {e} | {len(g)} | {u.input_tokens.mean():,.0f} | "
                   f"{u.cache_read_input_tokens.mean():,.0f} | {u.cache_creation_input_tokens.mean():,.0f} | "
                   f"{u.output_tokens.mean():,.0f} | ${c:.5f} | ${c * 1e4:.2f} |")
    return out


def main():
    d = load()
    s = pd.read_parquet(SAMPLE)
    lines = ["# Auditor pilot (step 4)", "",
             f"Pilot set: {len(s)} SFT volumes with audited v2 labels "
             f"({', '.join(f'{k} {v}' for k, v in s.stratum.value_counts().items())}). "
             f"Known genre errors: {d.drop_duplicates('barcode').known_genre_error.sum()} "
             f"(a proposed label counts as right if it equals the audited label or is its broad genre; "
             f"{s.known_genre_error.sum()} by exact match).",
             "Hard strata = fallback, stm_hard, juvenile. Bar: confirm precision ≥ 95% on the hard strata.", "",
             "## Genre", "", *genre_table(d), "", "### By stratum", "", *stratum_table(d), "",
             "## Juvenile", "", *juvenile_table(d), "", "## Cost (measured)", "", *cost_table(d), ""]
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
