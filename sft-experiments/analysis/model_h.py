"""Model H (LoRA, naturalistic SFT, Context layout) against the untouched base, on the eval set.
    python analysis/model_h.py
Everything is paired by question with the base scored in the same Context layout. NLL and date
effects are in nats per 100 characters of answer; intervals are 95% bootstraps over whole author
groups (within one run, so they leave out run-to-run variation; the three seeds show that)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H/"analysis"))
from date_effect import load, boot, mean, slope, f
from pilot_before_after import e1, pair1, pair2

BASE = H/"runs/baselines/talkie-1930-13b-base-context"
PLAIN = H/"runs/baselines"
R = {}
for mf in H.glob("runs/H-*/manifest.json"):
    c = json.loads(mf.read_text())["config"]; d = mf.parent/"eval"/"epoch1"
    if (d/"summary.json").exists(): R[c["q"], c["seed"]] = d
name = lambda k: f"q={k[0]:<5} seed {k[1]}"
nll = lambda d: (lambda x: -100*x.logprob.sum()/x.n_chars.sum())(e1(d))

if __name__ == "__main__":
    q = e1(BASE).assign(author=lambda x: x.author_group); _, s = load(BASE)
    print(f"base, Context layout: NLL {f(boot(q,-100*q.logprob,q.n_chars))} | date effect {f(mean(s))} slope {f(slope(s))}")
    for m in ("talkie-1930-13b-base", "talkie-1930-13b-it", "talkie-web-13b-base"):
        print(f"  plain layout, {m}: NLL {nll(PLAIN/m):.2f}")
    a = pair1(BASE, PLAIN/"talkie-1930-13b-base")
    print(f"  base, Context minus plain layout: dNLL {f(boot(a,a.dd,a.n_chars))}")

    print("\n== each H run minus base")
    G, D = {}, {}
    for k in sorted(R):
        a, b = pair1(R[k], BASE), pair2(R[k], BASE); G[k] = a.dd; D[k] = b.groupby("spec_id").dd.mean()
        print(f"{name(k)}: NLL {nll(R[k]):.2f}, dNLL {f(boot(a,a.dd,a.n_chars))}, better on {(a.dd<0).mean():.0%} | "
              f"date effect {b.d100.mean():.3f}, change {f(mean(b,'dd'))}, larger on {(b.groupby('spec_id').dd.mean()>0).mean():.0%} | slope change {f(slope(b,'dd'))}")

    seeds = [k for k in R if k[0] == 1]
    print("\n== seed spread (full set)")
    g = [boot(pair1(R[k], BASE), pair1(R[k], BASE).dd, pair1(R[k], BASE).n_chars)[0] for k in seeds]
    d = [mean(pair2(R[k], BASE), "dd")[0] for k in seeds]
    print(f"  dNLL across seeds: mean {np.mean(g):.3f}, sd {np.std(g, ddof=1):.3f}, range {min(g):.3f} to {max(g):.3f}")
    print(f"  date-effect change across seeds: mean {np.mean(d):.3f}, sd {np.std(d, ddof=1):.3f}, range {min(d):.3f} to {max(d):.3f}")
    for i, j in ((0, 1), (0, 2), (1, 2)):
        ki, kj = (1.0, i), (1.0, j)
        if ki in R and kj in R:
            a = pair1(R[ki], R[kj]); b = pair2(R[ki], R[kj])
            print(f"  seed {i} minus seed {j}: dNLL {f(boot(a,a.dd,a.n_chars))} | date effect {f(mean(b,'dd'))}"
                  f" | agreement by question: gain r={G[ki].corr(G[kj]):.2f}, date effect r={D[ki].corr(D[kj]):.2f}")

    print("\n== learning curve, seed 0 (minus base)")
    for k in sorted(k for k in R if k[1] == 0):
        a, b = pair1(R[k], BASE), pair2(R[k], BASE)
        print(f"  q={k[0]:<5}: dNLL {f(boot(a,a.dd,a.n_chars))} | date-effect change {f(mean(b,'dd'))}")
    for lo, hi in ((0.125, 0.25), (0.25, 0.5), (0.5, 1.0)):
        a = pair1(R[hi, 0], R[lo, 0]); print(f"  q={hi} minus q={lo}: dNLL {f(boot(a,a.dd,a.n_chars))}")

    print("\n== where the full-set gain falls (three seeds averaged per question)")
    x = pair1(R[seeds[0]], BASE)
    x["dd"] = np.mean([pair1(R[k], BASE).dd for k in seeds], axis=0)
    b = pd.concat([pair2(R[k], BASE) for k in seeds]).groupby(["spec_id","variant"], as_index=False).agg(
        dd=("dd","mean"), d_base=("d_base","mean"), author=("author","first"), dist=("dist","first"), signed=("signed","first"))
    print(f"  all: dNLL {f(boot(x,x.dd,x.n_chars))} | date effect base {f(mean(b,'d_base'))}, change {f(mean(b,'dd'))}")
    for c in ("response_mode", "answer_type", "period", "holdout_class"):
        for v, y in x.groupby(c, dropna=False):
            if len(y) >= 15: print(f"  {c}={v}: n={len(y)} dNLL {f(boot(y,y.dd,y.n_chars))}")
    for v, y in b.groupby("dist"): print(f"  date shift ~{20*v} yr: base {f(mean(y,'d_base'))}, change {f(mean(y,'dd'))}")
    for t, y in (("too early", b[b.signed<0]), ("too late", b[b.signed>0])): print(f"  {t}: base {f(mean(y,'d_base'))}, change {f(mean(y,'dd'))}")
