"""Dose-response of the date effect (E2), and the LoRA pilot, from score files in runs/.
    python analysis/date_effect.py
Delta = logprob(answer | true date) - logprob(answer | altered date), nats per 100 characters
of answer (positive: true date helps). Intervals are 95% bootstraps over whole author groups."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H))
from sfttrain.score import deltas
P = ["1831-1850", "1851-1870", "1871-1890", "1891-1910", "1911-1930"]
meta = pd.read_parquet(H/"data/instances.parquet",
        columns=["spec_id","author_group","holdout_class","response_mode","voice_date","date_phrasing"]).set_index("spec_id")

def load(d):
    x = deltas(pd.read_parquet(Path(d)/"e2_scores.parquet"))
    x["d100"] = 100*x.delta_per_char
    x["author"] = x.spec_id.map(meta.author_group)
    x["hold"] = x.spec_id.map(meta.holdout_class)
    s = x[x.shift_kind.isin(["year","decade"])].copy()
    s["signed"] = s.supplied_period.map(P.index) - s.actual_period.map(P.index)
    s["dist"] = s.signed.abs()
    return x, s

def boot(df, num, den, n=2000, seed=0):
    """CI for sum(num)/sum(den), resampling authors."""
    g = pd.DataFrame({"a": df.author.values, "n": np.asarray(num,float), "d": np.asarray(den,float)}).groupby("a").sum().to_numpy()
    r = np.random.default_rng(seed); w = r.multinomial(len(g), np.ones(len(g))/len(g), size=n)
    b = (w@g[:,0])/(w@g[:,1]); return g[:,0].sum()/g[:,1].sum(), *np.percentile(b,[2.5,97.5])
def mean(df, c="d100"): return boot(df, df[c], np.ones(len(df)))
def slope(df, c="d100"):
    """Within-answer slope on distance: each answer compared only with itself."""
    x = df.dist - df.groupby("spec_id").dist.transform("mean"); y = df[c] - df.groupby("spec_id")[c].transform("mean")
    return boot(df, x*y, x*x)
f = lambda t: "%.3f [%.3f, %.3f]" % t

def report(name, d):
    x, s = load(d); print(f"\n===== {name}: {s.spec_id.nunique()} answers, {s.author.nunique()} authors")
    print("mean, year/decade:", f(mean(s)), "| item-level share of answers with mean delta>0: %.3f" % (s.groupby("spec_id").d100.mean()>0).mean())
    for k in sorted(s.dist.unique()): print(f"  distance {k} (~{20*k} yr) all: n={sum(s.dist==k):4d}", f(mean(s[s.dist==k])))
    ends = s[s.actual_period.isin([P[0],P[4]])]
    for k in (1,2,3,4): print(f"  distance {k}, end-period answers only: n={sum(ends.dist==k):4d}", f(mean(ends[ends.dist==k])))
    print("  within-answer slope per period step:", f(slope(s)))
    for a in P: print("    slope, answers from", a, f(slope(s[s.actual_period==a])) if s[s.actual_period==a].groupby('spec_id').dist.nunique().max()>1 else "")
    e=s[s.signed<0]; l=s[s.signed>0]; print("  too early:", f(mean(e)), "| too late:", f(mean(l)))
    print(s.pivot_table(index="actual_period", columns="supplied_period", values="d100", aggfunc="mean").round(3).to_string())
    for k in ("undated","century_part"):
        u=x[x.shift_kind==k]
        if len(u): print(f"  {k}: n={len(u)}", f(mean(u)))
    return x, s

if __name__ == "__main__":
    B = {m: report(m, H/"runs/baselines"/m) for m in ("talkie-1930-13b-base","talkie-1930-13b-it","talkie-web-13b-base")}
    b = B["talkie-1930-13b-base"][1].set_index(["spec_id","variant"])
    print("\n===== paired differences from 1930 base")
    for m in ("talkie-1930-13b-it","talkie-web-13b-base"):
        t = B[m][1].set_index(["spec_id","variant"]).loc[b.index].reset_index(); t["dd"]=t.d100.values-b.d100.values
        print(m, "mean", f(mean(t,"dd")), "slope", f(slope(t,"dd")))
    R = {}
    for mf in glob.glob(str(H/"runs/pilot-*/manifest.json")):
        c = json.load(open(mf))["config"]
        if c["epochs"] != 3: continue        # one-epoch runs: see pilot_before_after.py
        for e in (1,2,3): R[c["lr"],e] = Path(mf).parent/"eval"/f"epoch{e}"
    print("\n===== LoRA pilot (dev slice)")
    ref = pd.read_parquet(R[1e-4,1]/"e1_scores.parquet").set_index("key")
    for (lr,e),d in sorted(R.items()):
        x,s = load(d); q = pd.read_parquet(d/"e1_scores.parquet"); 
        q["author"]=q.author_group; q["dd"]=-(q.logprob.values-ref.loc[q.key].logprob.values)
        print(f"lr {lr:.0e} ep {e}: NLL/char {-q.logprob.sum()/q.n_chars.sum():.4f}  vs 1e-4/ep1 {f(boot(q,q.dd,q.n_chars))} | date effect {f(mean(s))} slope {f(slope(s))}")
    report("LoRA lr 1e-4 epoch 1", R[1e-4,1]); report("LoRA lr 1e-4 epoch 3", R[1e-4,3])
    q = pd.read_parquet(R[1e-4,1]/"e1_scores.parquet"); print(q.groupby("holdout_class",dropna=False).size())

    print("\n===== checks")
    inst = pd.read_parquet(H/"data/instances.parquet", columns=["spec_id","answer"]).set_index("spec_id").answer
    # any year, decade, or century word inside the answer itself
    has = inst.str.contains(r"\b1[5-9]\d\d|\bcentur|'\d\ds?\b|\b(?:eighteen|nineteen) (?:hundred|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)", case=False, regex=True)
    for n, d in (("base (eval set)", H/"runs/baselines/talkie-1930-13b-base"), ("LoRA 1e-4 ep1 (dev)", R[1e-4,1])):
        _, s = load(d); no = s[~s.spec_id.map(has).astype(bool)]
        print(f"{n}: answers with no date in them {no.spec_id.nunique()} of {s.spec_id.nunique()}: mean {f(mean(no))} slope {f(slope(no))}")
    _, dv = load(R[1e-4,1]); _, bs = load(H/"runs/baselines/talkie-1930-13b-base")
    keys = ["actual_period","supplied_period"]
    w = dv.groupby(keys).size(); c = bs.groupby(keys).d100.mean()
    print("base, reweighted to the dev slice's mix of periods and shifts: %.3f (unweighted %.3f)" % ((w*c).sum()/w.sum(), bs.d100.mean()))
    for h,g in dv.groupby("hold", dropna=False): print("  LoRA ep1 date effect,", h, f"n={g.spec_id.nunique()}", f(mean(g)))
    for h,g in bs.groupby("hold", dropna=False): print("  base date effect,", h, f"n={g.spec_id.nunique()}", f(mean(g)))
