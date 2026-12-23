"""Untouched base vs LoRA on the same dev-slice questions, and one-epoch runs vs epoch 1 of
the three-epoch runs.
    python analysis/pilot_before_after.py
Everything is paired by question. NLL and date effects are in nats per 100 characters of
answer; intervals are 95% bootstraps over whole author groups."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H/"analysis"))
from date_effect import load, boot, mean, slope, f, P, meta

BASE = H/"runs/baselines-dev/talkie-1930-13b-base"
R = {}
for mf in glob.glob(str(H/"runs/pilot-*/manifest.json")):
    m = json.load(open(mf)); c = m["config"]
    for e in range(1, c["epochs"]+1):
        d = Path(mf).parent/"eval"/f"epoch{e}"
        if (d/"summary.json").exists(): R[c["epochs"], c["lr"], e] = d
name = lambda k: f"{k[1]:.0e}, {k[0]}-epoch run, epoch {k[2]}"

def e1(d): return pd.read_parquet(d/"e1_scores.parquet").set_index("key").sort_index()
def pair1(a, b):
    """a minus b in NLL (negative: a predicts better)."""
    x, y = e1(a), e1(b); assert x.index.equals(y.index) and (x.n_chars == y.n_chars).all()
    x = x.assign(author=x.author_group, dd=-100*(x.logprob-y.logprob), base=-100*y.logprob); return x
def pair2(a, b):
    x, y = (load(d)[1].set_index(["spec_id","variant"]).sort_index() for d in (a, b))
    assert x.index.equals(y.index)
    return x.assign(d_base=y.d100, dd=x.d100-y.d100).reset_index()

if __name__ == "__main__":
    q = e1(BASE).assign(author=lambda x: x.author_group); _, s = load(BASE)
    print(f"base on dev: NLL {f(boot(q,-100*q.logprob,q.n_chars))} | date effect {f(mean(s))} slope {f(slope(s))}")
    print("\n== each LoRA checkpoint minus base")
    for k in sorted(R):
        a, b = pair1(R[k], BASE), pair2(R[k], BASE)
        print(f"{name(k)}: dNLL {f(boot(a,a.dd,a.n_chars))}, better on {(a.dd<0).mean():.0%} | "
              f"date effect {b.d100.mean():.3f}, change {f(mean(b,'dd'))}, larger on {(b.groupby('spec_id').dd.mean()>0).mean():.0%} | slope change {f(slope(b,'dd'))}")
    print("\n== one-epoch run minus epoch 1 of three")
    for lr in sorted({k[1] for k in R if k[0]==1}):
        a, b = pair1(R[1,lr,1], R[3,lr,1]), pair2(R[1,lr,1], R[3,lr,1])
        print(f"{lr:.0e}: dNLL {f(boot(a,a.dd,a.n_chars))} | date effect {f(mean(b,'dd'))} slope {f(slope(b,'dd'))}")
    one = sorted(k for k in R if k[0]==1)
    for lo, hi in ((0,1),(1,2),(0,2)):
        if hi < len(one):
            a, b = pair1(R[one[hi]], R[one[lo]]), pair2(R[one[hi]], R[one[lo]])
            print(f"{one[hi][1]:.0e} minus {one[lo][1]:.0e}, one-epoch: dNLL {f(boot(a,a.dd,a.n_chars))}, better on {(a.dd<0).mean():.0%} | date effect {f(mean(b,'dd'))}")

    K = (1, 1e-4, 1); a, b = pair1(R[K], BASE), pair2(R[K], BASE)
    print("\n== detail:", name(K), "vs base")
    a["ans_len"] = pd.cut(a.n_chars, [0,50,150,400,1e9], labels=["<=50","51-150","151-400",">400"]).astype(str)
    a["dated"] = np.where(a.date_phrasing.isna(), "no date in question", "date in question")
    for c in ("dated","ans_len","response_mode","answer_type","period","holdout_class"):
        for g, x in a.groupby(c, dropna=False):
            if len(x) >= 15: print(f"  {c}={g}: n={len(x)} base {x.base.sum()/x.n_chars.sum():.1f} dNLL {f(boot(x,x.dd,x.n_chars))}")
    print("-- by distance: base, LoRA, change")
    for g, x in b.groupby("dist"): print(f"  {20*g} yr n={len(x)}: {f(mean(x,'d_base'))} -> {f(mean(x))}; {f(mean(x,'dd'))}")
    print("-- too early / too late: base, LoRA")
    for t, x in (("early", b[b.signed<0]), ("late", b[b.signed>0])): print(f"  {t}: {f(mean(x,'d_base'))} -> {f(mean(x))}")
    print(b.pivot_table(index="actual_period", columns="supplied_period", values="d_base").round(2).to_string()); print(b.pivot_table(index="actual_period", columns="supplied_period", values="d100").round(2).to_string())
    # where the extra date effect comes from: change in the answer's log-prob under each question
    print("-- change in log-prob per 100 chars under each version of the question (LoRA - base)")
    x, y = (pd.read_parquet(d/"e2_scores.parquet").set_index("key").sort_index() for d in (R[K], BASE)); assert x.index.equals(y.index)
    x["g"] = 100*(x.logprob-y.logprob)/x.n_chars; x["author"] = x.spec_id.map(meta.author_group)
    x["dist"] = (x.supplied_period.map({p:i for i,p in enumerate(P)})-x.actual_period.map({p:i for i,p in enumerate(P)})).abs()
    yd = set(b.spec_id); z = x[x.spec_id.isin(yd) & x.shift_kind.isin(["true","year","decade"])]
    for g, w in z.groupby("dist"): print(f"  {int(20*g)} yr off: {f(mean(w,'g'))}")
    u = x[x.shift_kind=="undated"]; t = x[(x.variant=="true") & x.spec_id.isin(u.spec_id)]
    print(f"  date removed n={len(u)}: {f(mean(u,'g'))}; same questions, true date: {f(mean(t,'g'))}")
    for n, d in (("base", BASE), ("LoRA", R[K])):
        w = load(d)[0]; w = w[w.shift_kind=="undated"]; print(f"  value of the true date over no date, {n}: {f(mean(w))}")
    # answers without dates in them
    inst = pd.read_parquet(H/"data/instances.parquet", columns=["spec_id","answer"]).set_index("spec_id").answer
    has = inst.str.contains(r"\b1[5-9]\d\d|\bcentur|'\d\ds?\b|\b(?:eighteen|nineteen) (?:hundred|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)", case=False, regex=True)
    n = b[~b.spec_id.map(has).astype(bool)]; print(f"-- answers with no date in them ({n.spec_id.nunique()}): {f(mean(n,'d_base'))} -> {f(mean(n))}; change {f(mean(n,'dd'))}")
    it = b.groupby("spec_id")[["d_base","d100"]].mean(); print("-- item-level correlation of base and LoRA date effects (Spearman): %.2f" % it.corr("spearman").iloc[0,1])
    print("-- is the E1 gain a fixed amount per answer, or proportional to length? nats = fixed + rate*chars")
    def fit(z): return np.polyfit(z.n_chars, z.gain, 1)
    for k in sorted(R):
        z = pair1(R[k], BASE); z["gain"] = e1(R[k]).logprob - e1(BASE).logprob
        gs = [g for _, g in z.groupby("author")]; r = np.random.default_rng(0)
        bs = np.array([fit(pd.concat([gs[i] for i in r.integers(0, len(gs), len(gs))])) for _ in range(500)])
        sl, ic = fit(z); lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
        print(f"  {name(k)}: fixed {ic:.1f} [{lo[1]:.1f}, {hi[1]:.1f}] nats per answer; rate {100*sl:.2f} [{100*lo[0]:.2f}, {100*hi[0]:.2f}] per 100 chars; mean gain {z.gain.mean():.1f}, mean length {z.n_chars.mean():.0f}")
