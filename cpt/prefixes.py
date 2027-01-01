"""Step 8: prefixes, variants, order and dev split (plan §1, §5.5).

Inputs:
  - work/windows/*.parquet     window text (step 7)
  - work/selection.parquet     period × group strata, dev flag (step 6)
  - metadata/ledger.parquet    the printable metadata; its snapshot name is recorded in the manifest

An instance is   <|endoftext|> + prefix + text,   with loss on the text only
(n_prompt = 1 + n_prefix_tokens). The prefix is

    Context:
    Date: 1874
    Genre: scientific, technical, or medical treatise
    Audience: adult
    Author gender: male
    Author nationality: British
    Author occupation: physician
    <blank line>

with the field order fixed and lines left out where not drawn. An empty draw is "Context:\n\n".
So an SFT prefix is a CPT prefix minus its last two lines (assemble.py renders the same way).

Draws (plan §1): 0.10 empty; otherwise each printable field on its own, date 0.85, genre 0.85,
audience 0.6 (deliberately not the master plan's SFT 0.85), gender, nationality, occupation 0.6.
Seeded per instance: sha256(SEED:instance_id). Every uniform is drawn whether or not the field is
known, so a ledger change to one field never moves the draws of another.

Variants, same instances in the same order:
  - metadata      the draw above (models E, F, F′, I)
  - metadataless  "Context:\n\n" (models C, D, D′)
  - model_g       the metadata draw minus the Date and Genre lines for volumes that may belong to a
                  C_held_out_of_cpt cell. Liberal, for recall: any of the volume's probable groups
                  (ledger probable_groups, its genre group, its selection stratum) crossed with
                  any of its periods (selection period, period of the ledger date even if withheld).

Order (§5.5): within each period × group stratum of the selection, instances get a seeded shuffle
and evenly spaced ranks (i + 0.5) / n; the stream sorts by rank. Any prefix of the stream is then a
stratified sample. Dev (selection.dev: 1% of volumes, author-disjoint, no SFT) is ordered the
same way in its own files.

Output (cpt/data/): text stored once, prefixes per variant, row-aligned shards:
  text/{train,dev}-NNNNN.parquet          instance_id, barcode, window, text, n_text_tokens,
                                          period, stratum_group
  {variant}/{train,dev}-NNNNN.parquet     instance_id, prefix, n_prefix_tokens, fields
  manifest.json                           seeds, ledger snapshot, counts, checks

    $PY cpt/prefixes.py build
    $PY cpt/prefixes.py show <instance_id> [--variant metadata]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import ROOT, WORK, cpt_held_cells, period_of, talkie_tokenizer  # noqa: E402

DATA = HERE / "data"
LEDGER = ROOT / "metadata/ledger.parquet"
LEDGER_REPORT = ROOT / "metadata/ledger_report.md"
SEED = "cpt-prefix-20261231"
ORDER_SEED = "cpt-order-20261231"
P_EMPTY = 0.10
P_FIELD = {"date": 0.85, "genre": 0.85, "audience": 0.60, "gender": 0.60,
           "nationality": 0.60, "occupation": 0.60}
FIELD_ORDER = ["date", "genre", "audience", "gender", "nationality", "occupation"]
LABEL = {"date": "Date", "genre": "Genre", "audience": "Audience", "gender": "Author gender",
         "nationality": "Author nationality", "occupation": "Author occupation"}
G_DROPS = ("date", "genre")
VARIANTS = ("metadata", "metadataless", "model_g")
CONTEXT_LEN = 2048
SHARD_ROWS = 10_000
PRINTABLE = {"gold", "trusted"}


def instance_id(barcode: str, window: int) -> str:
    return f"{barcode}#{int(window):03d}"


def uniforms(key: str, seed: str, n: int) -> np.ndarray:
    h = hashlib.sha256(f"{seed}:{key}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little")).random(n)


def render(values: dict) -> str:
    """values: field -> string, already drawn. Returns the prefix without the leading EOT."""
    return "\n".join(["Context:"] + [f"{LABEL[f]}: {values[f]}" for f in FIELD_ORDER if f in values]) + "\n\n"


def draw(known: dict, iid: str) -> list[str]:
    """Which known fields this instance prints (fixed order). Draws 1 + 6 uniforms always."""
    u = uniforms(iid, SEED, 1 + len(FIELD_ORDER))
    if u[0] < P_EMPTY:
        return []
    return [f for f, x in zip(FIELD_ORDER, u[1:]) if f in known and x < P_FIELD[f]]


def volume_table(sel: pd.DataFrame) -> pd.DataFrame:
    """One row per selected volume: printable field strings and the model-G flag."""
    L = pd.read_parquet(LEDGER).set_index("barcode")
    missing = set(sel.barcode) - set(L.index)
    assert not missing, f"{len(missing)} selected volumes not in the ledger"
    L = L.loc[sel.barcode]
    ok = lambda f: L[f + "_tier"].isin(PRINTABLE) & L[f + "_value"].notna()
    v = pd.DataFrame(index=L.index)
    v["date"] = L.date_value.where(ok("date")).map(lambda x: str(int(x)) if pd.notna(x) else None)
    v["genre"] = L.genre_preface.where(ok("genre"))
    assert not (ok("genre") & L.genre_preface.isna()).any(), "printable genre without a preface"
    for f in ("audience", "gender", "nationality", "occupation"):
        v[f] = L[f + "_value"].where(ok(f))
    held = cpt_held_cells()
    s = sel.set_index("barcode")

    def g_withhold(b) -> bool:
        groups = set(L.at[b, "probable_groups"] if L.at[b, "probable_groups"] is not None else [])
        groups |= {x for x in (s.at[b, "stratum_group"], L.at[b, "genre_group"]) if isinstance(x, str)}
        periods = {s.at[b, "period"], period_of(L.at[b, "date_value"])} - {None}
        return any((g, p) in held for g in groups for p in periods)

    v["g_withhold"] = [g_withhold(b) for b in v.index]
    return v


def stratified_order(meta: pd.DataFrame) -> pd.DataFrame:
    """meta: instance_id, period, stratum_group. Adds rank and returns sorted by it."""
    meta = meta.copy()
    meta["u"] = [uniforms(i, ORDER_SEED, 1)[0] for i in meta.instance_id]
    meta = meta.sort_values(["period", "stratum_group", "u"])
    pos = meta.groupby(["period", "stratum_group"]).cumcount()
    n = meta.groupby(["period", "stratum_group"]).instance_id.transform("size")
    meta["rank"] = (pos + 0.5) / n
    return meta.sort_values(["rank", "u"]).reset_index(drop=True)


def load_windows() -> pa.Table:
    tabs = [pq.read_table(f) for f in sorted((WORK / "windows").glob("*.parquet"))]
    tabs = [t.select(["barcode", "window", "text", "n_tokens"]) for t in tabs if t.num_rows]
    tabs = [t.cast(pa.schema([("barcode", pa.string()), ("window", t.schema.field("window").type),
                              ("text", pa.large_string()), ("n_tokens", t.schema.field("n_tokens").type)]))
            for t in tabs]
    return pa.concat_tables(tabs)


def snapshot_name() -> str:
    m = re.search(r"snapshot `([^`]+)`", LEDGER_REPORT.read_text())
    return m.group(1) if m else "unknown"


def build():
    enc = talkie_tokenizer()
    sel = pd.read_parquet(WORK / "selection.parquet")
    vol = volume_table(sel)
    W = load_windows()
    meta = W.select(["barcode", "window", "n_tokens"]).to_pandas()
    meta["instance_id"] = [instance_id(b, w) for b, w in zip(meta.barcode, meta.window)]
    assert meta.instance_id.is_unique
    s = sel.set_index("barcode")
    meta["period"] = meta.barcode.map(s.period)
    meta["stratum_group"] = meta.barcode.map(s.stratum_group)
    meta["dev"] = meta.barcode.map(s.dev).astype(bool)
    meta["row"] = np.arange(len(meta))
    assert meta.period.notna().all(), "windows from unselected volumes"

    # Prefixes per instance, all three variants.
    prefix_cache: dict[str, int] = {}

    def ntok(p: str) -> int:
        if p not in prefix_cache:
            prefix_cache[p] = len(enc.encode_ordinary(p))
        return prefix_cache[p]

    known = {b: {f: r[f] for f in FIELD_ORDER if isinstance(r[f], str)} for b, r in vol.iterrows()}
    rows = {k: [] for k in VARIANTS}
    for iid, b in zip(meta.instance_id, meta.barcode):
        kv = known[b]
        fs = draw(kv, iid)
        rows["metadata"].append(fs)
        rows["model_g"].append([f for f in fs if f not in G_DROPS] if vol.at[b, "g_withhold"] else fs)
        rows["metadataless"].append([])
    pre = {}
    for k in VARIANTS:
        p = [render({f: known[b][f] for f in fs}) for b, fs in zip(meta.barcode, rows[k])]
        pre[k] = pd.DataFrame({"instance_id": meta.instance_id, "prefix": p,
                               "n_prefix_tokens": [ntok(x) for x in p],
                               "fields": ["|".join(fs) for fs in rows[k]]})
        worst = int((pre[k].n_prefix_tokens + meta.n_tokens + 1).max())
        assert worst <= CONTEXT_LEN, f"{k}: an instance is {worst} tokens"

    # Order and write.
    DATA.mkdir(exist_ok=True)
    for sub in ["text", *VARIANTS]:
        (DATA / sub).mkdir(exist_ok=True)
        for f in (DATA / sub).glob("*.parquet"):
            f.unlink()
    counts = {}
    for split in ("train", "dev"):
        m = stratified_order(meta[meta.dev == (split == "dev")][["instance_id", "period", "stratum_group", "row"]])
        idx = m.row.to_numpy()
        n_sh = 0
        for k0 in range(0, len(m), SHARD_ROWS):
            sl = slice(k0, k0 + SHARD_ROWS)
            name = f"{split}-{n_sh:05d}.parquet"
            t = W.take(pa.array(idx[sl]))
            text = pa.table({"instance_id": pa.array(m.instance_id.iloc[sl].tolist()),
                             "barcode": t["barcode"], "window": t["window"], "text": t["text"].cast(pa.string()),
                             "n_text_tokens": t["n_tokens"],
                             "period": pa.array(m.period.iloc[sl].tolist()),
                             "stratum_group": pa.array(m.stratum_group.iloc[sl].tolist())})
            pq.write_table(text, DATA / "text" / name, compression="zstd")
            for k in VARIANTS:
                pq.write_table(pa.Table.from_pandas(pre[k].iloc[idx[sl]].reset_index(drop=True), preserve_index=False),
                               DATA / k / name, compression="zstd")
            n_sh += 1
        counts[split] = {"instances": int(len(m)), "shards": n_sh,
                         "text_tokens": int(meta.n_tokens.to_numpy()[idx].sum()),
                         "volumes": int(meta.barcode.to_numpy()[idx].size and pd.unique(meta.barcode.to_numpy()[idx]).size)}

    check = boundary_check(enc, W, meta, pre["metadata"])
    manifest = {
        "built": str(dt.date.today()), "ledger_snapshot": snapshot_name(),
        "selection_sha256": hashlib.sha256((WORK / "selection.parquet").read_bytes()).hexdigest()[:12],
        "seed": SEED, "order_seed": ORDER_SEED, "p_empty": P_EMPTY, "p_field": P_FIELD,
        "field_order": FIELD_ORDER, "labels": LABEL, "model_g_drops": list(G_DROPS),
        "model_g_volumes": int(vol.g_withhold.sum()), "context_len": CONTEXT_LEN, "counts": counts,
        "instance_format": "<|endoftext|> + prefix + text; n_prompt = 1 + n_prefix_tokens; loss on text",
        "boundary_check": check,
    }
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))


def boundary_check(enc, W, meta, pre, n=2000) -> dict:
    """Does encoding prefix + text give the concatenation of the separate encodings?"""
    rng = np.random.default_rng(0)
    rows = rng.choice(len(meta), size=min(n, len(meta)), replace=False)
    text = W.column("text").take(pa.array(rows)).to_pylist()
    bad = 0
    for r, t in zip(rows, text):
        p = pre.prefix.iat[r]
        if enc.encode_ordinary(p + t) != enc.encode_ordinary(p) + enc.encode_ordinary(t):
            bad += 1
    return {"sampled": int(len(rows)), "mismatched": bad}


def show(iid: str, variant: str):
    for f in sorted((DATA / variant).glob("*.parquet")):
        p = pq.read_table(f, filters=[("instance_id", "=", iid)]).to_pandas()
        if len(p):
            t = pq.read_table(DATA / "text" / f.name, filters=[("instance_id", "=", iid)]).to_pandas()
            print("<|endoftext|>" + p.prefix.iat[0] + t.text.iat[0][:1500])
            return
    print("not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "show"])
    ap.add_argument("instance_id", nargs="?")
    ap.add_argument("--variant", default="metadata", choices=VARIANTS)
    a = ap.parse_args()
    build() if a.cmd == "build" else show(a.instance_id, a.variant)


if __name__ == "__main__":
    main()
