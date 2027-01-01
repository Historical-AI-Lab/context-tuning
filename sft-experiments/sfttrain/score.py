"""Likelihood scoring for E1 and E2 (phase2-plan.md §6), shared by both trainers and the
standalone baselines.

Everything is reported per answer as a sum of log-probabilities (nats), with the token count
and the character count beside it. Per-token means are only comparable between models that
share a tokenizer; per-character values (and Δ per answer) are comparable across all three
baselines, since Talkie-web has a different vocabulary.

Every answer token's log-probability is kept too, in e1_tokens.parquet and e2_tokens.parquet
beside the per-answer scores: one row per token (key, pos, token_id, logprob), pos counting
from 0 at the first answer token, and the last row of each answer being the end marker. They
sum to the answer's score. analysis/token_gains.py groups them.

A model enters through a `logprob_fn(input_ids, targets) -> flat logprobs` callable, so the
Talkie wrapper and the HF-port wrapper are scored by the same code.

    python -m sfttrain.score --model talkie-1930-13b-base --out runs/baselines/base

--on dev scores the pilot's dev slice instead of the eval split, with exactly the rows and
date variants that the trainers' --pilot evaluation uses, so the two can be paired by key.

--data structured scores the structured-sft dataset (layout `structured`, question_full,
Date-line variants from structured_variants.py), as train.py does for a `data: structured` run.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
import torch

from . import data as D
from .model_ext import per_row_sums, target_logprobs

LogprobFn = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]

META = ("cell", "cell_genre", "period", "holdout_class", "response_mode", "answer_type",
        "template", "date_phrasing", "provenance", "author_group", "is_abstention")


def talkie_logprob_fn(model) -> LogprobFn:
    def fn(input_ids, targets):
        return target_logprobs(model, input_ids, targets)
    return fn


@torch.no_grad()
def score_examples(logprob_fn: LogprobFn, examples: list[D.Example], pad_id: int,
                   device="cpu", max_tokens: int = 16384,
                   tokens: list | None = None) -> pd.DataFrame:
    """One row per answer. If a list is passed as `tokens`, (key, token ids, log-probs) of
    every answer is appended to it, for save_tokens."""
    rows = []
    for batch in D.length_batches(examples, max_tokens):
        b = D.collate(batch, pad_id)
        vals = logprob_fn(b.input_ids.to(device), b.targets.to(device)).float().cpu()
        sums, counts = per_row_sums(vals, b.targets)
        i = 0
        for e, s, c in zip(batch, sums, counts):
            assert c == e.n_target, (e.key, c, e.n_target)
            if tokens is not None:
                tokens.append((e.key, e.ids[e.n_prompt:], vals[i:i + c].numpy()))
            i += c
            rows.append({"key": e.key, "logprob": s, "n_tokens": c,
                         "n_chars": e.n_answer_chars, **e.meta})
    return pd.DataFrame(rows).sort_values("key").reset_index(drop=True)


def token_frame(tokens: list) -> pd.DataFrame:
    """Long table of score_examples' `tokens`, sorted by key and position."""
    tokens = sorted(tokens, key=lambda t: t[0])
    n = [len(ids) for _, ids, _ in tokens]
    return pd.DataFrame({
        "key": pd.Categorical(np.repeat([k for k, _, _ in tokens], n)),
        "pos": np.concatenate([np.arange(c, dtype=np.int16) for c in n]),
        "token_id": np.concatenate([np.asarray(ids, dtype=np.int32) for _, ids, _ in tokens]),
        "logprob": np.concatenate([np.asarray(lp, dtype=np.float32) for _, _, lp in tokens])})


def save_tokens(tokens: list, path: Path) -> None:
    token_frame(tokens).to_parquet(path, index=False)


def summarize(scores: pd.DataFrame, by: str | list | None = None) -> pd.DataFrame:
    """Per-token and per-character NLL (nats), pooled over answers (sum / sum)."""
    def agg(g):
        return pd.Series({"n": len(g),
                          "nll_per_token": -g.logprob.sum() / g.n_tokens.sum(),
                          "nll_per_char": -g.logprob.sum() / g.n_chars.sum(),
                          "bits_per_char": -g.logprob.sum() / g.n_chars.sum() / math.log(2)})
    if by is None:
        return agg(scores).to_frame().T
    return scores.groupby(by).apply(agg, include_groups=False)


# ----------------------------------------------------------------------------- E1 / E2

def eval_frame(df: pd.DataFrame | None = None) -> pd.DataFrame:
    df = D.load_instances() if df is None else df
    return df[df.split == "eval"]


def scoring_rows(on: str, df: pd.DataFrame, variants_path=None, limit: int | None = None,
                 e2: bool = True, data: str = "naturalistic"):
    """(rows for E1, date variants for E2) for the 'eval' split or the pilot's 'dev' slice.
    Eval variants are read from the frozen file; dev variants are built as in train.evaluate."""
    if on == "dev":
        from .subsets import dev_mask
        rows = df[dev_mask(df)]
    else:
        rows = eval_frame(df)
    if limit:
        rows = rows.head(limit)
    if not e2:
        return rows, None
    if D.is_structured(data):
        from .structured_variants import build as sbuild
        return rows, sbuild(rows, D.DATASETS[data][3])
    if on == "dev":
        from .variants import build
        var, _ = build(df, rows_to_vary=rows)
    else:
        var = pd.read_parquet(variants_path)
        var = var[var.spec_id.isin(set(rows.spec_id))]
    return rows, var


def score_e1(logprob_fn, tok, fmt, pad_id, device="cpu", df=None, max_tokens=16384,
             tokens=None, question_col="question_v1"):
    """Score the rows of `df` as given (default: the eval split)."""
    ev = eval_frame() if df is None else df
    ex = D.examples_from_frame(ev, tok, fmt, question_col=question_col, meta_cols=META)
    return score_examples(logprob_fn, ex, pad_id, device, max_tokens, tokens)


def score_e2(logprob_fn, tok, fmt, pad_id, variants: pd.DataFrame, device="cpu",
             max_tokens=16384, tokens=None):
    """Score every row of eval_variants_date_v1 (one row per item x variant, including the
    'true' variant). Keys are spec_id/variant."""
    v = variants.assign(key=variants.spec_id.astype(str) + "/" + variants.variant)
    ex = D.examples_from_frame(v, tok, fmt, question_col="question", key_col="key",
                               meta_cols=("spec_id", "variant", "supplied_period",
                                          "actual_period", "shift_kind"))
    return score_examples(logprob_fn, ex, pad_id, device, max_tokens, tokens)


def deltas(e2_scores: pd.DataFrame) -> pd.DataFrame:
    """Δ = ℓ(answer | true question) − ℓ(answer | altered question), per item and variant,
    in nats per answer and per character. Positive Δ: the true date helps."""
    s = e2_scores
    true = s[s.variant == "true"].set_index("spec_id")[["logprob", "n_chars"]]
    alt = s[s.variant != "true"].copy()
    alt["delta"] = alt.spec_id.map(true.logprob) - alt.logprob
    alt["delta_per_char"] = alt.delta / alt.n_chars
    return alt.drop(columns=["key"])


def ridge(d: pd.DataFrame) -> pd.DataFrame:
    """Actual-period x supplied-period mean Δ per char (the 'diagonal ridge' figure; the
    diagonal itself is 0 by construction, so cells are mean −Δ: how much worse the
    answer scores when the question names that period)."""
    x = d[d.shift_kind.isin(["year", "decade"])]
    return x.pivot_table(index="actual_period", columns="supplied_period",
                         values="delta_per_char", aggfunc="mean")


def bootstrap(df: pd.DataFrame, stat: Callable[[pd.DataFrame], float],
              group: str = "author_group", n: int = 1000, seed: int = 0) -> dict:
    """Percentile CI resampling whole author groups, as the eval split was drawn."""
    rng = np.random.default_rng(seed)
    groups = {k: g for k, g in df.groupby(group)}
    keys = np.array(list(groups))
    vals = []
    for _ in range(n):
        pick = rng.choice(keys, size=len(keys), replace=True)
        vals.append(stat(pd.concat([groups[k] for k in pick])))
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"estimate": stat(df), "lo": float(lo), "hi": float(hi), "n_boot": n}


# ----------------------------------------------------------------------------- CLI

BASELINES = {
    # name: (format, tokenizer style, repo for vocab/checkpoint)
    "talkie-1930-13b-base": ("plain", "base", "talkie-lm/talkie-1930-13b-base"),
    "talkie-web-13b-base": ("plain", "base", "talkie-lm/talkie-web-13b-base"),
    "talkie-1930-13b-it": ("it", "it", "talkie-lm/talkie-1930-13b-it"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--model", required=True, help="a baseline name, or 'adapter'")
    ap.add_argument("--checkpoint", help="weights path (default: from the HF cache)")
    ap.add_argument("--vocab", help="vocab.txt path (default: from the HF cache)")
    ap.add_argument("--adapter", help="LoRA adapter .safetensors to apply to the base")
    ap.add_argument("--variants", default=str(D.HERE / "data/eval_variants_date_v1.parquet"))
    ap.add_argument("--on", choices=("eval", "dev"), default="eval",
                    help="eval split (final results) or the pilot's dev slice (choices)")
    ap.add_argument("--data", choices=sorted(D.DATASETS), default="naturalistic",
                    help="naturalistic (instances.parquet) or the structured-sft dataset")
    ap.add_argument("--format", choices=("plain", "context", "structured", "it"),
                    help="layout (default: the baseline's own; for --adapter, the run's)")
    ap.add_argument("--no-e2", action="store_true", help="skip the date variants")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--limit", type=int, help="score only the first N items (smoke)")
    a = ap.parse_args(argv)
    inst_path, data_fmt, _, eval_q = D.DATASETS[a.data]
    if a.on == "eval" and not a.no_e2 and a.data == "naturalistic" and not Path(a.variants).exists():
        ap.error(f"{a.variants} not found (it is gitignored: rsync it, or pass --no-e2)")

    from .model_ext import load_model
    fmt, style, repo = BASELINES[a.model]
    if a.adapter:
        fmt = json.loads(Path(a.adapter).with_suffix(".json").read_text()).get("format", fmt)
    fmt = a.format or data_fmt or fmt
    if data_fmt and fmt != data_fmt:
        ap.error(f"--data {a.data} needs --format {data_fmt}")
    tok = D.load_tokenizer(a.vocab, style=style, repo_id=repo)
    ckpt = a.checkpoint
    if ckpt is None:
        from huggingface_hub import hf_hub_download
        from talkie.config import MODELS
        ckpt = hf_hub_download(repo_id=repo, filename=MODELS[a.model].checkpoint_filename)
    model = load_model(ckpt, a.device)
    if a.adapter:
        from safetensors.torch import load_file
        from .model_ext import apply_lora, load_lora_state_dict, merge_lora
        meta = json.loads(Path(a.adapter).with_suffix(".json").read_text())
        apply_lora(model, meta["r"], meta["alpha"], 0.0)
        load_lora_state_dict(model, load_file(a.adapter))
        merge_lora(model)
    fn = talkie_logprob_fn(model)
    pad = tok.eot_token
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    df = D.load_instances(inst_path)
    ev, var = scoring_rows(a.on, df, a.variants, a.limit, e2=not a.no_e2, data=a.data)
    t1, t2 = [], []
    e1 = score_e1(fn, tok, fmt, pad, a.device, df=ev, max_tokens=a.max_tokens, tokens=t1,
                  question_col=eval_q)
    e1.to_parquet(out / "e1_scores.parquet")
    save_tokens(t1, out / "e1_tokens.parquet")
    summary = {"model": a.model, "format": fmt, "data": a.data, "scored_on": a.on,
               "checkpoint": str(ckpt), "e1": summarize(e1).iloc[0].to_dict()}
    if not a.no_e2:
        e2 = score_e2(fn, tok, fmt, pad, var, a.device, max_tokens=a.max_tokens, tokens=t2)
        e2.to_parquet(out / "e2_scores.parquet")
        save_tokens(t2, out / "e2_tokens.parquet")
        d = deltas(e2)
        summary["e2_mean_delta_per_char"] = float(d.delta_per_char.mean())
    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
    print(json.dumps(summary, indent=2, default=float))


if __name__ == "__main__":
    main()
