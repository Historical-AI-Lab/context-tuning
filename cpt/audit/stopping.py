"""Step 5b: audit strong-tier candidates in waves, stopping per cell once it is full (user, 2026-12-30).

Selection (plan §3.3) fills each period x grid-group cell up to an allocation A
(period budget split ∝ supply^0.75, water-filled). Volumes whose genre is confirmed fill a
cell first. So a cell needs no more audits once its confirmed tokens reach f·A; f is
FILL (1.0 = fill the whole allocation with confirmed volumes where supply allows).

Queue order inside each cell:
  1. SFT volumes (all splits) whose v2 genre came from the strong tier and was never hand-audited.
     Auditing them also checks SFT's own labels (findings go back to sft-experiments; nothing
     here edits SFT data). Pilot replies on the current codebook already count.
  2. Other strong-tier candidates, in seeded random order.

A volume counts as confirmed for its cell when the auditor confirms the label, or rejects it
but gives an alternative in the same grid group (the broad label is then printable). Labels
that passed their spot-check outright (TRUSTED) count without an audit.

    $PY cpt/audit/stopping.py plan [--fill 1.0]          # targets, expected audits, cost
    $PY cpt/audit/stopping.py wave --n-wave 1            # write the next wave's set to audit/waves/
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import GRID_GROUP, INSTANCES, PERIODS, STM, WORK, stable_unit  # noqa: E402
from auditor import REPLIES, read_jsonl, system_prompt  # noqa: E402

SEED = "cpt-waves-20261230"
BUDGET = {"1831-1850": 300e6, "1851-1870": 420e6, "1871-1890": 430e6, "1891-1910": 430e6, "1911-1930": 420e6}
TOK_PER_WORD = {1831: 0.958, 1841: 0.999, 1851: 1.001, 1861: 1.0, 1871: 1.014, 1881: 1.006,
                1891: 1.004, 1901: 1.004, 1911: 0.94, 1921: 0.978}    # measure_report, clean tokens
TRUSTED = {"drama", "fiction (novel)", "speeches (debates)"}   # spot ≥ 93%, Wilson lo ≥ 85%
SAFETY = 1.15            # audit this much more than the expected need, per wave
COST_PER_VOL = 0.00236   # Sonnet low, measured


def group_of(display) -> str | None:
    if not isinstance(display, str):
        return None
    if display == "treatise (STM)":
        return STM
    return GRID_GROUP.get(display.split(" (")[0])


def capped_tokens(d: pd.DataFrame) -> pd.Series:
    r = d.decade.map(TOK_PER_WORD).fillna(1.0)
    cap = np.where((d.year <= 1850) | (d.year >= 1923), 96e3, 64e3)
    return np.minimum(d.word_count_gen * r, cap)


def allocate(supply: pd.Series, budget: float) -> pd.Series:
    """∝ supply^0.75, capped at supply, remainder re-spread by the same rule."""
    alloc = pd.Series(0.0, index=supply.index)
    open_ = supply[supply > 0].index
    left = budget
    while len(open_) and left > 1:
        w = supply[open_] ** 0.75
        share = left * w / w.sum()
        full = share >= supply[open_] - alloc[open_]
        if not full.any():
            alloc[open_] += share
            break
        for g in open_[full]:
            left -= supply[g] - alloc[g]
            alloc[g] = supply[g]
        open_ = open_[~full]
    return alloc


def verdicts() -> pd.DataFrame:
    """Latest reply per barcode on the current codebook, any set."""
    _, h = system_prompt()
    last = {}
    for r in read_jsonl(REPLIES):
        if r["prompt_hash"] == h and r["reply"] and "sonnet" in r["model"]:
            last[r["barcode"]] = r["reply"]
    return pd.DataFrame([{"barcode": b, "genre_verdict": v["genre_verdict"],
                          "genre_alternative": v["genre_alternative"]} for b, v in last.items()])


def state() -> pd.DataFrame:
    L = pd.read_parquet(WORK / "labels.parquet")
    c = L[L.within_author_cap].copy()
    inst = pd.read_parquet(INSTANCES, columns=["barcode", "genre_display_v2", "genre_assertable_v2"]
                           ).drop_duplicates("barcode")
    hand = set(pd.read_csv(HERE.parents[1] / "structured-sft/genre_audit/decisions.csv", dtype=str).barcode)
    c["tokens"] = capped_tokens(c)
    c["proposed"] = np.where(c.is_sft_train, c.genre_display, c.genre_display)
    c["cell_group"] = c.best_group
    v = verdicts()
    c = c.merge(v, on="barcode", how="left")
    same = c.genre_alternative.map(group_of) == c.proposed.map(group_of)
    c["audited"] = c.genre_verdict.notna()
    c["confirmed"] = c.audited & ((c.genre_verdict == "confirm") | ((c.genre_verdict == "reject") & same))
    c["confirmed"] |= c.genre_tier.eq("candidate") & c.proposed.isin(TRUSTED)
    # SFT train volumes whose v2 label was hand-audited (fallback audit, STM split) stay gold.
    stm_hand = c.is_sft_train & c.proposed.eq("treatise (STM)")
    c["confirmed"] |= c.is_sft_train & (c.barcode.isin(hand) | stm_hand) & c.genre_tier.eq("gold")
    c["queue"] = None
    c.loc[c.is_sft_train & c.genre_tier.eq("gold") & ~c.confirmed & ~c.audited, "queue"] = "1 sft"
    c.loc[c.genre_tier.eq("candidate") & ~c.confirmed & ~c.audited, "queue"] = "2 candidate"
    c["u"] = [stable_unit(b, SEED) for b in c.barcode]
    return c


def yield_rates(c: pd.DataFrame) -> pd.Series:
    """Share of audited strong-tier volumes confirmed for their cell, per label (spot-checks)."""
    a = c[c.audited & c.genre_tier.isin(["candidate", "gold"])]
    return a.groupby("proposed").confirmed.mean()


def plan(c: pd.DataFrame, fill: float) -> pd.DataFrame:
    rates = yield_rates(c)
    default = rates.median()
    rows = []
    for p in PERIODS:
        cp = c[c.period == p]
        supply = cp.groupby(cp.cell_group.fillna("unassigned")).tokens.sum()
        alloc = allocate(supply, BUDGET[p])
        for g, A in alloc.items():
            if g == "unassigned":
                continue
            cg = cp[cp.cell_group == g]
            have = cg.tokens[cg.confirmed].sum()
            need = max(0.0, fill * A - have)
            q = cg[cg.queue.notna()].sort_values(["queue", "u"])
            exp = q.tokens * q.proposed.map(rates).fillna(default)
            k = int((exp.cumsum() < need * SAFETY).sum() + (need > 0)) if need > 0 else 0
            k = min(k, len(q))
            rows.append(dict(period=p, group=g, alloc_M=A / 1e6, confirmed_M=have / 1e6, need_M=need / 1e6,
                             queue=len(q), sft_queue=int((q.queue == "1 sft").sum()),
                             audits=k, short=exp.sum() < need))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "wave"])
    ap.add_argument("--fill", type=float, default=1.0)
    ap.add_argument("--n-wave", type=int, default=1)
    a = ap.parse_args()
    c = state()
    t = plan(c, a.fill)
    if a.cmd == "plan":
        pd.set_option("display.width", 200)
        print(t.round(1).to_string(index=False))
        sft_all = int((c.queue == "1 sft").sum())
        print(f"\nfill {a.fill}: audits {t.audits.sum():,} (of {t.queue.sum():,} queued) "
              f"→ ${t.audits.sum() * COST_PER_VOL:.0f}; cells short of target even if all audited: "
              f"{int(t.short.sum())}; SFT volumes queued: {sft_all:,}")
        return
    picks = []
    for r in t.itertuples():
        q = c[(c.period == r.period) & (c.cell_group == r.group) & c.queue.notna()].sort_values(["queue", "u"])
        picks.append(q.head(r.audits))
    w = pd.concat(picks)
    w = w.assign(proposed_genre=w.proposed, juvenile_candidate=w.audience_tier.eq("audit"),
                 publication_date=w.year)
    if a.n_wave == 1:
        w = pd.concat([w, sft_outside_pool(set(w.barcode))], ignore_index=True)
    write_wave(w, a.n_wave)


def sft_outside_pool(have: set) -> pd.DataFrame:
    """SFT eval/hold volumes with strong-tier v2 labels never hand-audited (not in the CPT pool)."""
    i = pd.read_parquet(INSTANCES).drop_duplicates("barcode")
    hand = set(pd.read_csv(HERE.parents[1] / "structured-sft/genre_audit/decisions.csv", dtype=str).barcode)
    audited = set(verdicts().barcode) if len(verdicts()) else set()
    e = i[i.split.isin(["eval", "hold"]) & i.genre_assertable_v2.astype(bool) & ~i.barcode.isin(hand | audited | have)
          & i.genre_display_v2.ne("treatise (STM)")]
    return pd.DataFrame({"barcode": e.barcode, "period": e.period, "cell_group": e.grid_genre_v2,
                         "proposed_genre": e.genre_display_v2, "queue": "0 sft eval",
                         "juvenile_candidate": False, "title": e.title, "author_display": e.author_display,
                         "publication_date": e.publication_date, "lc_class": e.lc_class})


def write_wave(w: pd.DataFrame, n: int):
    from build_scope import texts_for
    from common import ET_SHARD_INDEX
    shards = pd.read_csv(ET_SHARD_INDEX, dtype={"barcode": str})
    shard_of = dict(zip(shards.barcode, shards.shard))
    tx = texts_for(list(w.barcode), shard_of)
    for k, col in enumerate(["front", "excerpt1", "excerpt2"]):
        w[col] = w.barcode.map(lambda b: tx[b][k])
    keep = ["barcode", "period", "cell_group", "queue", "title", "author_display", "publication_date",
            "lc_class", "proposed_genre", "juvenile_candidate", "front", "excerpt1", "excerpt2"]
    out = HERE / f"waves/wave{n}.parquet"
    out.parent.mkdir(exist_ok=True)
    w[keep].to_parquet(out, index=False)
    print(f"wave {n}: {len(w):,} volumes; queues {w.queue.value_counts().to_dict()} → {out}")


if __name__ == "__main__":
    main()
