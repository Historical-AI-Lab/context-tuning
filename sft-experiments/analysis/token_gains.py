"""Where in an answer a tuned model gains on the base, and where the date matters.

    python analysis/token_gains.py [--opening N] [--run DIR ...]

Reads the e1_tokens / e2_tokens files (sfttrain/score.py). Every answer splits into three parts
that sum to its score: the opening (its first N tokens), the body, and the end marker (its last
token). N was fixed from the dev slice; use it unchanged on the eval split.
Token scores are conditional on the real words before them. Only models that share a tokenizer
can be compared this way (the 1930 base and its fine-tunes, not Talkie-web).
Intervals are 95% bootstraps over whole author groups."""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H), str(H/"analysis")]
OPENING = 10                     # fixed 2026-12-23 from the dev slice; leave alone for the eval set
EDGES = [0, 1, 2, 3, 5, 10, 20, 40, 80, 160, 10**6]
PARTS = ["opening", "body", "end marker"]

def pair(d, base, which):
    """The two models' token tables side by side, with each token's position and part."""
    x, b = (pd.read_parquet(Path(p)/f"{which}_tokens.parquet") for p in (d, base))
    x["key"] = x.key.astype(str); b["key"] = b.key.astype(str)
    m = x.merge(b, on=["key", "pos"], how="outer", suffixes=("", "_base"), validate="1:1")
    assert not m.isna().any().any() and (m.token_id == m.token_id_base).all(), "different tokens"
    m = m.drop(columns="token_id_base")
    for c in ("logprob", "logprob_base"): m[c] = m[c].astype(float)
    m["end"] = m.pos == m.groupby("key").pos.transform("max")
    return m

def add_parts(m, opening):
    m["part"] = np.select([m.end, m.pos < opening], ["end marker", "opening"], "body")
    lab = ["1" if b-a == 1 and a == 0 else str(a+1) if b-a == 1 else f"{a+1}-{b}" if b < 10**6 else f"{a+1}+"
           for a, b in zip(EDGES, EDGES[1:])]
    m["bin"] = pd.cut(m.pos, EDGES, right=False, labels=lab).astype(str).where(~m.end, "end marker")
    return m, lab + ["end marker"]

def with_dates(m):
    """E2 tokens under an altered date, each beside the same token under the true date.
    date = log-prob given the true date minus given the altered one."""
    k = m.key.str.rsplit("/", n=1, expand=True); m = m.assign(spec_id=k[0], variant=k[1])
    t = m[m.variant == "true"].set_index(["spec_id", "pos"])[["token_id", "logprob", "logprob_base"]]
    a = m[m.variant.str.startswith("p")].join(t, on=["spec_id", "pos"], rsuffix="_true")
    assert (a.token_id == a.token_id_true).all()
    a["date"] = a.logprob_true - a.logprob; a["date_base"] = a.logprob_base_true - a.logprob_base
    return a

def boot(df, num, den, authors, n=2000, seed=0):
    """Ratio of sums with an interval; `authors` is the full list, so every part of an answer
    is resampled the same way."""
    g = pd.DataFrame({"a": df.author.values, "n": np.asarray(num, float), "d": np.asarray(den, float)}).groupby("a").sum().reindex(authors, fill_value=0).to_numpy()
    w = np.random.default_rng(seed).multinomial(len(g), np.ones(len(g))/len(g), size=n)
    nn, dd = w@g[:, 0], w@g[:, 1]; b = nn[dd > 0]/dd[dd > 0]
    return g[:, 0].sum()/g[:, 1].sum(), *np.percentile(b, [2.5, 97.5])
f = lambda t: "%7.3f [%6.3f, %6.3f]" % t

def gains(m, order):
    """Per bin or part: base log-prob and gain per token, gain per answer, share of all gain."""
    col, names = order; A = sorted(m.author.unique()); m = m.assign(gain=m.logprob-m.logprob_base)
    total, n = m.gain.sum(), m.key.nunique(); rows = []
    for b in names:
        x = m[m[col] == b]
        if len(x): rows.append({col: b, "tokens": len(x), "base nats/token": -x.logprob_base.mean(),
            "gain/token": f(boot(x, x.gain, np.ones(len(x)), A)), "gain/answer": x.gain.sum()/n, "share": x.gain.sum()/total})
    return pd.DataFrame(rows)

def dates(a, order):
    """Per bin or part: date effect in nats per 100 tokens, base and tuned, and its share."""
    col, names = order; A = sorted(a.author.unique()); rows = []
    for b in names:
        x = a[a[col] == b]
        if len(x): rows.append({col: b, "tokens": len(x), "base": f(boot(x, 100*x.date_base, np.ones(len(x)), A)),
            "tuned": f(boot(x, 100*x.date, np.ones(len(x)), A)), "share, base": x.date_base.sum()/a.date_base.sum(), "share, tuned": x.date.sum()/a.date.sum()})
    return pd.DataFrame(rows)

FUNCTION = set("the a an and or but nor of to in on at by for from with as is are was were be been being it its he his him she her they their them we our us i my me you your this that these those which who whom whose what not no so if than then there have has had do does did will would shall should may might can could must upon into".split())
def token_type(s):
    """Exploratory. Tokens are often pieces of words; a piece with no leading space is its own type."""
    w = s.strip()
    if not w or not any(c.isalnum() for c in w): return "punctuation, space"
    if any(c.isdigit() for c in w): return "number"
    if s[:1].isalnum(): return "inside a word"
    if w.lower() in FUNCTION: return "function word"
    return "capitalized" if w[0].isupper() else "other word"

def report(d, base, opening, author, tok=None, title=""):
    show = lambda t: print(t.to_string(index=False, float_format=lambda v: "%.3f" % v))
    m, bins = add_parts(pair(d, base, "e1"), opening); m["author"] = m.key.map(author)
    print(f"\n===== {title or d}: {m.key.nunique()} answers, {len(m)} tokens; gain in nats")
    show(gains(m, ("part", PARTS))); print(); show(gains(m, ("bin", bins)))
    if tok is not None:
        kind = {i: token_type(tok.decode([i])) for i in m.token_id[~m.end].unique()}
        m["type"] = np.where(m.end, "end marker", m.token_id.map(kind))
        print("\nbody only, by token type (exploratory)"); b = m[m.part == "body"]; show(gains(b, ("type", sorted(b.type.unique()))))
    a, bins = add_parts(with_dates(pair(d, base, "e2")), opening); a["author"] = a.spec_id.map(author)
    print("\ndate effect, nats per 100 tokens"); show(dates(a, ("part", PARTS))); print(); show(dates(a, ("bin", bins)))
    return m, a

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--opening", type=int, default=OPENING)
    ap.add_argument("--base", default=str(H/"runs/baselines-dev/talkie-1930-13b-base"))
    ap.add_argument("--run", nargs="*", help="eval/epoch<k> folders (default: every pilot run)")
    o = ap.parse_args()
    from sfttrain.data import load_tokenizer
    author = pd.read_parquet(H/"data/instances.parquet", columns=["spec_id", "author_group"]).set_index("spec_id").author_group
    runs = [Path(r) for r in o.run] if o.run else sorted(p.parent for p in (H/"runs").glob("*pilot-*/eval/epoch*/e2_tokens.parquet"))
    if not runs: sys.exit("no token files in runs/ yet")
    for d in runs:
        c = json.loads((d.parents[1]/"manifest.json").read_text())["config"]
        report(d, o.base, o.opening, author, load_tokenizer(), f"{d.parents[1].name}, lr {c['lr']:g}, {d.name} of {c['epochs']}")
