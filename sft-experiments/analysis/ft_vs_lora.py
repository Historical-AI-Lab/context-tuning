"""Full fine-tuning vs LoRA on the dev slice (decision D2).
    python analysis/ft_vs_lora.py
Paired by question; NLL and date effects in nats per 100 characters of answer; intervals are
95% bootstraps over whole author groups (one seed, so they leave out run-to-run variation)."""
import json, sys
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H/"analysis"))
from date_effect import load, boot, mean, slope, f
from pilot_before_after import BASE, e1, pair1, pair2

R = {}
for mf in H.glob("runs/*pilot-*/manifest.json"):
    c = json.loads(mf.read_text())["config"]; k = "FT" if c.get("method") == "full_ft" else "LoRA"
    for e in range(1, c["epochs"]+1):
        d = mf.parent/"eval"/f"epoch{e}"
        if (d/"summary.json").exists(): R[k, c["lr"], c["epochs"], e] = d
name = lambda k: f"{k[0]} {k[1]:.0e} ep {k[3]} of {k[2]}"

def compare(k, j):
    a, b = pair1(R[k], R[j]), pair2(R[k], R[j])
    print(f"{name(k)} minus {name(j)}: dNLL {f(boot(a,a.dd,a.n_chars))}, better on {(a.dd<0).mean():.0%} | date effect {f(mean(b,'dd'))} slope {f(slope(b,'dd'))}")
    return a, b

if __name__ == "__main__":
    print("== every checkpoint"); nll = {}
    for k in sorted(R):
        x = e1(R[k]); nll[k] = -100*x.logprob.sum()/x.n_chars.sum(); a, (_, s) = pair1(R[k], BASE), load(R[k])
        print(f"{name(k)}: NLL {nll[k]:.2f}, vs base {f(boot(a,a.dd,a.n_chars))} | date effect {f(mean(s))} slope {f(slope(s))}")
    best = {m: min((k for k in nll if k[0] == m), key=nll.get) for m in ("FT", "LoRA")}
    print("\n== best of each:", {m: name(k) for m, k in best.items()}); a, b = compare(best["FT"], best["LoRA"])
    print("\n== every FT epoch 1 vs LoRA epoch 1 of three (same schedule)")
    for k in sorted(R):
        if k[0] == "FT" and k[3] == 1:
            for j in sorted(R):
                if j[0] == "LoRA" and j[2] == 3 and j[3] == 1: compare(k, j)
    print("\n== where the best two differ")
    for c in ("holdout_class", "period", "response_mode", "answer_type"):
        for g, x in a.groupby(c, dropna=False):
            if len(x) >= 15: print(f"  {c}={g}: n={len(x)} dNLL {f(boot(x,x.dd,x.n_chars))}")
    for g, x in b.groupby("dist"): print(f"  {20*g} yr: LoRA {f(mean(x,'d_base'))} FT {f(mean(x))}; difference {f(mean(x,'dd'))}")
    for t, x in (("early", b[b.signed<0]), ("late", b[b.signed>0])): print(f"  {t}: LoRA {f(mean(x,'d_base'))} FT {f(mean(x))}; difference {f(mean(x,'dd'))}")
    print("\n== do they agree question by question? (Pearson / Spearman)")
    lo = [k for k in R if k[0] == "LoRA" and k[2] == 1]
    def agree(k, j):
        g = pd.DataFrame({n: 100*(e1(R[z]).logprob-e1(BASE).logprob)/e1(BASE).n_chars for n, z in (("a", k), ("b", j))})
        d = pd.DataFrame({n: load(R[z])[1].groupby("spec_id").d100.mean() for n, z in (("a", k), ("b", j))})
        return "  ".join(f"{t} {q.corr().iloc[0,1]:.2f}/{q.corr('spearman').iloc[0,1]:.2f}" for t, q in (("NLL gain", g), ("date effect", d)))
    print("  best FT vs best LoRA:", agree(best["FT"], best["LoRA"]))
    for j in sorted(lo):
        if j != best["LoRA"]: print(f"  yardstick, {name(j)} vs best LoRA:", agree(j, best["LoRA"]))
