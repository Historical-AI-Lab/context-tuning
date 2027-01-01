"""Step 7: text extraction and windows (plan §5.1–5.3).

For each selected volume (work/selection.parquet), from the enriched release's middle matter:
  1. Cleaning (§5.1). A paragraph is dropped if it is
     - a duplicate within the selection: IDI marks non-representative copies with <aside>; a copy
       is dropped only if another copy survives in the selection (dedup_plan),
     - in a <section> whose data-bpb > SECTION_BPB_MAX,
     - data-bpb > BPB_MAX or < BPB_MIN,
     - tagged with a language not in KEEP_LANGS.
     Thresholds approved by the user after reading review/cleaning_sample.md (Q15, 2026-12-30),
     including the digit rule; dedup changed to within-selection at the same time.
  2. SFT disjointness (§5.3), for SFT volumes only: a paragraph sharing ≥ 3 normalized 8-gram
     shingles with any SFT `source_text` or `answer` is dropped.
  3. Windows (§5.2): kept paragraphs joined by a blank line and packed greedily into windows of
     at most TEXT_BUDGET Talkie tokens, each starting at a paragraph boundary; a paragraph longer
     than the budget is split at a token boundary. Windows under MIN_WINDOW tokens are dropped.
     TEXT_BUDGET = 2048 − 1 (leading EOT) − the longest possible prefix − a margin, so the same
     text fits under every prefix variant.
  4. Per-volume cap (§3.3): 48 windows before 1851 and after 1922, else 32. A longer volume keeps
     one contiguous run of windows centred on the middle of the volume.

    $PY cpt/windows.py budget              # longest prefix over selected volumes → TEXT_BUDGET
    $PY cpt/windows.py sample [--n 40]     # review sheet for Q15: review/cleaning_sample.md
    $PY cpt/windows.py run [--workers 8]   # all volumes → work/windows/<shard>.parquet + stats
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import ET_PARQUET, ET_SHARD_INDEX, INSTANCES, WORK, stable_unit, talkie_tokenizer  # noqa: E402

# ---- cleaning thresholds (provisional until Q15 review) ----
BPB_MAX = 2.5
BPB_MIN = 0.0            # 0 = off
SECTION_BPB_MAX = 3.5
KEEP_LANGS = {"eng"}
DIGIT_MAX = 0.3          # drop a paragraph of ≥ DIGIT_MIN_WORDS words when > this share of words contain a digit
DIGIT_MIN_WORDS = 6
# ---- windows ----
CONTEXT = 2048
PREFIX_MARGIN = 16
TEXT_BUDGET = 1968       # 2048 − 1 EOT − longest prefix 47 − margin 32 (`budget`, 2026-12-30)
MIN_WINDOW = 1000
SHINGLE_N, SHINGLE_HITS = 8, 3

OUT = WORK / "windows"
SECTION = re.compile(r"<section\b([^>]*)>(.*?)</section>", re.S)
ASIDE = re.compile(r"<aside\b[^>]*>.*?</aside>", re.S)
CLUSTER = re.compile(r'<aside\b[^>]*data-cluster="([^"]+)"')
PARA = re.compile(r"<p\b([^>]*)>(.*?)</p>", re.S)
ATTR = re.compile(r'data-(bpb|language)="([^"]*)"')
TAG = re.compile(r"<[^>]+>")
WORD = re.compile(r"[a-z0-9]+")
SPACE = re.compile(r"\s+")


def _bpb(a: dict) -> float:
    try:
        return float(a.get("bpb", "nan"))
    except ValueError:
        return float("nan")


def parse(middle: str):
    """Yield (text, bpb, language, section_bpb, aside) for every paragraph, in order; aside is
    False, or "<IDI cluster id>#<aside instance>" for a paragraph inside a non-representative
    duplicate (<aside>); all paragraphs of one <aside> share the instance."""
    middle = middle or ""
    chunks = SECTION.findall(middle) or [("", middle)]
    for sattrs, body in chunks:
        sb = _bpb(dict(ATTR.findall(sattrs)))
        pos = 0
        for k, m in enumerate(ASIDE.finditer(body)):
            yield from _paras(body[pos:m.start()], sb, False)
            c = CLUSTER.search(m.group(0)[:200])
            yield from _paras(m.group(0), sb, f"{c.group(1) if c else '?'}#{id(body)}-{k}")
            pos = m.end()
        yield from _paras(body[pos:], sb, False)


def _paras(chunk, sb, aside):
    for attrs, txt in PARA.findall(chunk):
        a = dict(ATTR.findall(attrs))
        t = SPACE.sub(" ", html.unescape(TAG.sub("", txt))).strip()
        if t:
            yield t, _bpb(a), a.get("language", ""), sb, aside


def digit_share(text: str) -> float:
    w = text.split()
    return sum(any(c.isdigit() for c in x) for x in w) / len(w) if len(w) >= DIGIT_MIN_WORDS else 0.0


def drop_reason(bpb, lang, sb, aside, text="") -> str | None:
    if aside:
        return "duplicate"
    if sb == sb and sb > SECTION_BPB_MAX:
        return "section bpb"
    if bpb == bpb and bpb > BPB_MAX:
        return "bpb high"
    if BPB_MIN and bpb == bpb and bpb < BPB_MIN:
        return "bpb low"
    if lang and lang not in KEEP_LANGS:
        return f"lang {lang}"
    if DIGIT_MAX and text and digit_share(text) > DIGIT_MAX:
        return "digits"
    return None


def shingles(text: str) -> set:
    w = WORD.findall(text.lower())
    return {hash(" ".join(w[i:i + SHINGLE_N])) for i in range(len(w) - SHINGLE_N + 1)}


def sft_shingles() -> dict:
    """barcode -> set of shingles from that volume's SFT source texts and answers."""
    i = pd.read_parquet(INSTANCES, columns=["barcode", "source_text", "answer"])
    out = {}
    for b, g in i.groupby("barcode"):
        s = set()
        for t in pd.concat([g.source_text, g.answer]).dropna():
            s |= shingles(str(t))
        out[b] = s
    return out


def cut(paras: list[str], enc, budget: int = None) -> list[tuple[str, int]]:
    """Greedy paragraph packing into windows of ≤ budget tokens (text, n_tokens)."""
    budget = budget or TEXT_BUDGET
    sep = enc.encode_ordinary("\n\n")
    wins, cur, n = [], [], 0
    for p in paras:
        ids = enc.encode_ordinary(p)
        while len(ids) > budget:                      # paragraph longer than a window
            if cur:
                wins.append(cur); cur, n = [], 0
            wins.append([ids[:budget]])
            ids = ids[budget:]
        add = len(ids) + (len(sep) if cur else 0)
        if n + add > budget:
            wins.append(cur); cur, n = [], 0
            add = len(ids)
        cur.append(ids)
        n += add
    if cur:
        wins.append(cur)
    out = []
    for w in wins:
        ids = []
        for k, piece in enumerate(w):
            ids += (sep if k else []) + piece
        text = enc.decode(ids)
        n = len(enc.encode_ordinary(text))            # re-tokenize: merges across seams can differ
        while n > budget:                              # rare; trim from the end
            ids = ids[:budget - (n - budget) - 1]
            text = enc.decode(ids)
            n = len(enc.encode_ordinary(text))
        out.append((text, n))
    return out


def cap_windows(wins: list, year: int) -> tuple[list, int]:
    cap = 48 if (year <= 1850 or year >= 1923) else 32
    if len(wins) <= cap:
        return wins, 0
    start = (len(wins) - cap) // 2
    return wins[start:start + cap], start


def process_volume(row, middle, enc, sh, keep_clusters=frozenset()) -> tuple[list[dict], dict]:
    kept, stats = [], {"barcode": row["barcode"], "tok_raw": 0}
    reasons, kept_clusters = {}, {}
    for t, bpb, lang, sb, aside in parse(middle):
        if aside:
            cl = aside.split("#")[0]
            if cl in keep_clusters and kept_clusters.setdefault(cl, aside) == aside:
                aside = False                 # this volume holds the selection's one copy (dedup_plan)
        why = drop_reason(bpb, lang, sb, aside, t)
        if why is None and sh:
            hits = len(shingles(t) & sh)
            if hits >= SHINGLE_HITS:
                why = "sft overlap"
        n = len(t.split())
        stats["tok_raw"] += n
        if why:
            reasons[why.split(" ")[0] if why.startswith("lang") else why] = \
                reasons.get(why.split(" ")[0] if why.startswith("lang") else why, 0) + n
        else:
            kept.append(t)
    wins = [w for w in cut(kept, enc) if w[1] >= MIN_WINDOW]
    n_all = len(wins)
    wins, start = cap_windows(wins, int(row["year"]))
    recs = [{"barcode": row["barcode"], "window": start + k, "text": t, "n_tokens": n}
            for k, (t, n) in enumerate(wins)]
    stats.update({f"words_dropped_{k.replace(' ', '_')}": v for k, v in reasons.items()})
    stats.update({"windows_all": n_all, "windows": len(recs), "tokens": sum(r["n_tokens"] for r in recs)})
    return recs, stats


def _read(shard: str, barcodes: list):
    t = pq.read_table(ET_PARQUET / f"{shard}.parquet", columns=["barcode_src", "middlematter_gen"],
                      filters=[("barcode_src", "in", list(barcodes))])
    return zip(t.column(0).to_pylist(), t.column(1).to_pylist())


def _clusters(shard: str, barcodes: list) -> list[tuple[str, str]]:
    out = []
    for b, m in _read(shard, barcodes):
        out += [(b, c) for c in set(CLUSTER.findall(m or ""))]
    return out


def dedup_plan(sel: pd.DataFrame, workers: int) -> dict:
    """Duplicates are resolved within the selection (user, 2026-12-30). For each IDI cluster that
    appears as an <aside> in a selected volume: if the cluster's representative volume is selected,
    every aside copy is dropped (the representative stays inline there); otherwise the first
    selected volume (by barcode) holding a copy keeps one copy. Returns barcode -> clusters to keep."""
    path = WORK / "dedup_clusters.parquet"
    if path.exists():
        d = pd.read_parquet(path)
    else:
        rows = []
        with ProcessPoolExecutor(workers) as ex:
            futs = [ex.submit(_clusters, s, list(g.barcode)) for s, g in sel.groupby("shard")]
            for k, f in enumerate(as_completed(futs), 1):
                rows += f.result()
                if k % 500 == 0:
                    print(f"dedup pass {k}/{len(futs)} shards", flush=True)
        d = pd.DataFrame(rows, columns=["barcode", "cluster"])
        d.to_parquet(path, index=False)
    selected = set(sel.barcode)
    d["rep"] = d.cluster.str.split(":").str[0]
    d = d[~d.rep.isin(selected)]
    keeper = d.sort_values("barcode").drop_duplicates("cluster")
    out = {}
    for b, c in zip(keeper.barcode, keeper.cluster):
        out.setdefault(b, set()).add(c)
    print(f"dedup: {d.cluster.nunique():,} clusters with no selected representative; "
          f"one copy kept in {len(out):,} volumes")
    return out


def _worker(shard: str, rows: list[dict], sh_by: dict, keep_by: dict) -> tuple[str, int, list[dict]]:
    enc = talkie_tokenizer()
    want = {r["barcode"]: r for r in rows}
    recs, stats = [], []
    for b, m in _read(shard, list(want)):
        if b in want:
            r, s = process_volume(want.pop(b), m, enc, sh_by.get(b), keep_by.get(b, frozenset()))
            recs += r
            stats.append(s)
    for b in want:
        stats.append({"barcode": b, "missing": True})
    pd.DataFrame(recs, columns=["barcode", "window", "text", "n_tokens"]).to_parquet(OUT / f"{shard}.parquet", index=False)
    return shard, len(recs), stats


def shard_map(barcodes) -> dict:
    s = pd.read_csv(ET_SHARD_INDEX, dtype={"barcode": str})
    s = s[s.barcode.isin(set(barcodes))]
    return {b: f"et-{int(x):05d}" for b, x in zip(s.barcode, s.shard)}


def cmd_budget(a):
    """Longest prefix any selected volume could get (all six fields)."""
    enc = talkie_tokenizer()
    sel = pd.read_parquet(WORK / "selection.parquet", columns=["barcode"])
    L = pd.read_parquet(WORK / "labels_v1.parquet").merge(sel, on="barcode")
    longest = 0
    for r in L.itertuples():
        lines = ["Context:", f"Date: {r.year}", f"Genre: {r.genre_preface_v1 or 'x'}",
                 f"Audience: {'juvenile'}", f"Author gender: {r.gender_value_v1 or 'female'}",
                 f"Author nationality: {r.nationality_value_v1 or ''}",
                 f"Author occupation: {r.occupation_value_v1 or ''}"]
        longest = max(longest, len(enc.encode_ordinary("\n".join(lines) + "\n\n")))
    budget = CONTEXT - 1 - longest - PREFIX_MARGIN
    print(f"longest prefix {longest} tokens → TEXT_BUDGET {budget} (margin {PREFIX_MARGIN})")


def cmd_sample(a):
    """Q15 review sheet: one window per volume from a stratified sample, with every dropped
    paragraph in that stretch shown in place, plus a table of borderline paragraphs."""
    enc = talkie_tokenizer()
    sel = pd.read_parquet(WORK / "selection.parquet")
    L = pd.read_parquet(WORK / "labels_v1.parquet", columns=["barcode", "title", "genre_display_v1", "lc_class"])
    sel = sel.merge(L, on="barcode")
    sel["u"] = sel.barcode.map(lambda b: stable_unit(b, "cpt-q15"))
    strata = {"poetry & drama": 8, "government": 6, "periodical": 4, "scientific & technical treatise": 4,
              "unassigned": 6}
    picks = [sel[sel.stratum_group == g].nsmallest(k, "u") for g, k in strata.items()]
    rest = sel[~sel.barcode.isin(pd.concat(picks).barcode)]
    picks.append(rest.nsmallest(a.n - sum(strata.values()), "u"))
    s = pd.concat(picks)
    sm = shard_map(s.barcode)
    out = [f"# Cleaning sample (Q15): {len(s)} volumes", "",
           f"Provisional thresholds: paragraph bpb > {BPB_MAX} dropped; section bpb > {SECTION_BPB_MAX} "
           f"dropped; language not in {sorted(KEEP_LANGS)} dropped; `<aside>` duplicates dropped; "
           f"**proposed:** paragraphs of ≥ {DIGIT_MIN_WORDS} words where > {DIGIT_MAX:.0%} of words contain a digit "
           f"dropped (`digits`; tables, indexes, accounts).", "",
           "Each entry shows a stretch of about 700 kept tokens from the middle of the volume (long paragraphs cut",
           "at 700 characters). Kept text is plain;",
           "**dropped paragraphs are struck through** with the reason and their bpb. Look for (a) good",
           "prose or verse struck out (too aggressive) and (b) garbage or tables left in (too lenient).",
           "Note your verdicts in `cleaning_sample_notes.md` or inline.", ""]
    border = []
    for n, r in enumerate(s.itertuples(), 1):
        t = pq.read_table(ET_PARQUET / f"{sm[r.barcode]}.parquet", columns=["barcode_src", "middlematter_gen"],
                          filters=[("barcode_src", "=", r.barcode)])
        paras = list(parse(t.column(1)[0].as_py()))
        k = len(paras)
        # a stretch around the middle of the volume, about one window of kept text
        i, toks, block = int(k * stable_unit(r.barcode, "q15pos") * 0.6 + k * 0.2), 0, []
        while i < k and toks < 700:
            txt, bpb, lang, sb, aside = paras[i]
            why = drop_reason(bpb, lang, sb, aside, txt)
            if why:
                block.append(f"~~{txt[:400]}~~ — *dropped: {why}, bpb {bpb:.2f}, section {sb:.2f}, digits {digit_share(txt):.0%}*")
            else:
                block.append(txt if len(txt) < 700 else txt[:700] + " […]")
                toks += len(enc.encode_ordinary(txt))
            i += 1
        for txt, bpb, lang, sb, aside in paras:
            if bpb == bpb and 2.0 <= bpb <= 3.2 and not aside:
                border.append((bpb, r.stratum_group, txt[:160], drop_reason(bpb, lang, sb, aside, txt) or "kept"))
        out += [f"## {n}. {r.barcode} | {r.year} | {r.stratum_group}", f"*{r.title}* ({r.genre_display_v1 or 'no genre'}, LC {r.lc_class})", ""]
        out += [b + "\n" for b in block]
    rng = np.random.default_rng(15)
    border = sorted([border[j] for j in rng.choice(len(border), min(60, len(border)), replace=False)])
    out += ["## Borderline paragraphs (bpb 2.0–3.2), random 60 from the sample", "",
            "| bpb | group | decision | text |", "|---:|---|---|---|"]
    out += [f"| {b:.2f} | {g} | {d} | {t.replace('|', '/')} |" for b, g, t, d in border]
    (HERE / "review").mkdir(exist_ok=True)
    (HERE / "review/cleaning_sample.md").write_text("\n".join(out) + "\n")
    print(f"wrote review/cleaning_sample.md ({len(s)} volumes)")


def cmd_run(a):
    sel = pd.read_parquet(WORK / "selection.parquet")
    sm = shard_map(sel.barcode)
    sel["shard"] = sel.barcode.map(sm)
    assert sel.shard.notna().all(), sel[sel.shard.isna()].barcode.tolist()[:5]
    sh = sft_shingles()
    keep = dedup_plan(sel, a.workers)
    OUT.mkdir(parents=True, exist_ok=True)
    done = {p.stem for p in OUT.glob("*.parquet")}
    stats_path = WORK / "windows_stats.jsonl"
    todo = [(s, g) for s, g in sel.groupby("shard") if s not in done]
    print(f"{len(todo)} shards to do ({len(done)} done)")
    with ProcessPoolExecutor(a.workers) as ex, open(stats_path, "a") as fh:
        futs = [ex.submit(_worker, s, g[["barcode", "year"]].to_dict("records"),
                          {b: sh[b] for b in g.barcode if b in sh},
                          {b: keep[b] for b in g.barcode if b in keep}) for s, g in todo]
        for k, f in enumerate(as_completed(futs), 1):
            shard, n, stats = f.result()
            for s in stats:
                fh.write(json.dumps(s) + "\n")
            fh.flush()
            if k % 10 == 0 or k == len(futs):
                print(f"{k}/{len(futs)} shards", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["budget", "sample", "run"])
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    {"budget": cmd_budget, "sample": cmd_sample, "run": cmd_run}[a.cmd](a)


if __name__ == "__main__":
    main()
