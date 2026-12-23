"""Token scores for models that were scored before token scores were kept: the untouched base
and saved LoRA adapters. No training; the base is loaded once and the adapters swapped in.

    python -m sfttrain.rescore --checkpoint BASE --vocab VOCAB \\
        --base-out runs/baselines-dev/talkie-1930-13b-base runs/pilot-*

For each model it writes e1_tokens.parquet and e2_tokens.parquet next to the existing
e1_scores.parquet and e2_scores.parquet, which it never changes. Before writing, it checks that
the tokens of every answer sum to the score already on file; a model that fails is reported,
nothing is written for it, and the exit code is 1. Models that already have both files are
skipped, so the same command resumes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import torch

from . import data as D
from . import score as SC
from .model_ext import apply_lora, load_lora_state_dict, load_model

FILES = ("e1", "e2")


def done(out: Path) -> bool:
    return all((out / f"{f}_tokens.parquet").exists() for f in FILES)


def rescore(fn, tok, out: Path, rows, var, device, max_tokens=32768, fmt="plain", tol=0.5) -> bool:
    """Score one model and, if it reproduces the totals in `out`, write its token files.
    `tol` (nats per answer) allows for bf16 rounding on another GPU or batch layout."""
    t = {"e1": [], "e2": []}
    pad = tok.eot_token
    got = {"e1": SC.score_e1(fn, tok, fmt, pad, device, rows, max_tokens, t["e1"]),
           "e2": SC.score_e2(fn, tok, fmt, pad, var, device, max_tokens, t["e2"])}
    ok, msg = True, []
    for f in FILES:
        old = pd.read_parquet(out / f"{f}_scores.parquet").set_index("key").logprob
        new = SC.token_frame(t[f]).groupby("key", observed=True).logprob.sum()
        if set(old.index) != set(new.index):
            print(f"FAILED {out}: {f} covers different questions", flush=True)
            return False
        diff = (new.astype(float) - old.loc[new.index]).abs()
        msg.append(f"{f} max difference {diff.max():.4f} nats over {len(diff)} answers")
        ok &= bool(diff.max() <= tol) and len(got[f]) == len(old)
    print(("ok     " if ok else "FAILED ") + f"{out}: " + "; ".join(msg), flush=True)
    if ok:
        for f in FILES:
            tmp = out / f"{f}_tokens.parquet.tmp"
            SC.save_tokens(t[f], tmp)
            tmp.replace(out / f"{f}_tokens.parquet")
    return ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("runs", nargs="*", help="LoRA run directories")
    ap.add_argument("--base-out", help="folder with the base's existing scores")
    ap.add_argument("--on", choices=("eval", "dev"), default="dev",
                    help="which questions the existing scores cover")
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--vocab")
    ap.add_argument("--variants", default=str(D.HERE / "data/eval_variants_date_v1.parquet"))
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--max-tokens", type=int, default=32768)
    a = ap.parse_args(argv)

    todo = []
    for r in map(Path, a.runs):
        on = json.loads((r / "manifest.json").read_text())["eval_on"]
        if {"dev_slice": "dev", "eval": "eval"}[on] != a.on:
            ap.error(f"{r} was evaluated on {on}, not --on {a.on}")
        for ck in sorted((r / "ckpt").glob("epoch*.safetensors")):
            out = r / "eval" / ck.stem
            if not done(out):
                todo.append((ck, out))
    base = Path(a.base_out) if a.base_out and not done(Path(a.base_out)) else None
    print(f"to score: {'base and ' if base else ''}{len(todo)} adapters", flush=True)
    if not todo and not base:
        return 0

    tok = D.load_tokenizer(a.vocab, style="base")
    rows, var = SC.scoring_rows(a.on, D.load_instances(), a.variants)
    model = load_model(a.checkpoint, a.device)
    fn = SC.talkie_logprob_fn(model)
    kw = dict(rows=rows, var=var, device=a.device, max_tokens=a.max_tokens)
    ok = True
    if base:                                   # before any adapter is attached
        ok &= rescore(fn, tok, base, **kw)
    shape = None
    for ck, out in todo:
        from safetensors.torch import load_file
        meta = json.loads(ck.with_suffix(".json").read_text())
        if shape is None:
            shape = (meta["r"], meta["alpha"])
            apply_lora(model, *shape, 0.0)
            model.eval()
        if (meta["r"], meta["alpha"]) != shape:
            print(f"FAILED {ck}: rank/alpha differ from {shape}; rescore it separately")
            ok = False
            continue
        load_lora_state_dict(model, load_file(str(ck)))      # replaces every adapter weight
        ok &= rescore(fn, tok, out, **kw)
    print("all rescored" if ok else "SOME FAILED", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
