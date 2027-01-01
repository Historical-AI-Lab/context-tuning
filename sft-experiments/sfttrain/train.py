"""LoRA SFT on Talkie, single GPU (phase2-plan.md §4, §5).

    python -m sfttrain.train configs/sft_lora_v1.yaml --set full --q 1 --seed 0 [--pilot]

A run directory runs/<set>-q<q>-s<seed>-<hash>/ holds:
  manifest.json            config, git commit, data and checkpoint hashes, subset ids, versions
  train_log.jsonl          one line per optimizer step
  ckpt/epoch<k>.safetensors (+ .json)   adapter weights at the end of every epoch
  state.pt                 optimizer, scheduler, RNG and step counter, for exact resumption
  eval/epoch<k>/           E1 (and E2) scores, per answer and per token, on the dev slice
                           (pilot) or eval split

Re-running the same command resumes from state.pt. The data order of every epoch is a
function of (seed, epoch) alone, so a resumed run skips the steps already taken and
continues bit-for-bit.

--pilot trains on the set minus the frozen dev slice (D4) and evaluates on the dev slice.
Matrix runs train on the whole set and evaluate on the eval split.

`data: structured` in the config (with `format: structured`) trains on the structured-sft
dataset instead (data.DATASETS): sampled Context blocks for training, full ones for scoring,
and E2 date variants that change only the Date line (structured_variants.py). Without the
key a run is naturalistic, and its run id is unchanged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import yaml

from . import data as D
from . import subsets as S
from .model_ext import (apply_lora, file_sha256, load_lora_state_dict, load_model,
                        lora_parameters, lora_state_dict, target_logprobs)

DEFAULTS = {
    "format": "plain",
    "lora": {"r": 64, "alpha": 128, "dropout": 0.05},
    "lr": 1e-4, "warmup_frac": 0.05, "betas": [0.9, 0.95], "weight_decay": 0.0,
    "grad_clip": 1.0,
    "batch_size": 32, "micro_batch_size": 8, "epochs": 3,
    "grad_checkpoint": True,
    "save_every_steps": 0,          # 0: only at epoch ends
    "eval_every_epoch": True, "eval_e2": True, "eval_max_tokens": 32768,
    "max_seq_len": 1024,
}


# ----------------------------------------------------------------------------- config

def load_config(path: str | Path | None, defaults: dict = DEFAULTS, **overrides) -> dict:
    cfg = json.loads(json.dumps(defaults))
    if path:
        for k, v in (yaml.safe_load(Path(path).read_text()) or {}).items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    cfg.update({k: v for k, v in overrides.items() if v is not None})
    for k in ("checkpoint", "vocab", "out_root", "variants"):
        if isinstance(cfg.get(k), str):
            cfg[k] = os.path.expandvars(os.path.expanduser(cfg[k]))
    return cfg


def run_id(cfg: dict) -> str:
    tag = (f"{cfg['tag']}-" if cfg.get("tag") else "") + ("pilot-" if cfg.get("pilot") else "")
    keyed = {k: cfg[k] for k in sorted(cfg) if k not in ("out_root", "checkpoint", "vocab",
                                                         "device", "variants",
                                                         "stop_after_steps",
                                                         "checkpoint_sha256")}
    h = hashlib.sha256(json.dumps(keyed, sort_keys=True).encode()).hexdigest()[:6]
    return f"{tag}{cfg['set']}-q{cfg['q']:g}-s{cfg['seed']}-{h}"


def _source_stamp() -> dict:
    """SOURCE.json, written by jobs/sync_to_skipjack.sh, since the synced copy has no .git."""
    p = D.HERE / "SOURCE.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _git_commit() -> str | None:
    try:
        return subprocess.check_output(["git", "-C", str(D.HERE), "rev-parse", "HEAD"],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return _source_stamp().get("commit")


def staged_sha256(path: str | None) -> str | None:
    """The checkpoint's hash as recorded by stage_weights in SHA256.json (not recomputed)."""
    if not path:
        return None
    p = Path(path)
    for root in (p.parent, p.parent.parent):
        f = root / "SHA256.json"
        if f.exists():
            return json.loads(f.read_text()).get(str(p.relative_to(root)))
    return None


# ----------------------------------------------------------------------------- data

def dataset(cfg) -> tuple:
    """(instances path, layout, training question column, scoring question column)."""
    name = cfg.get("data", "naturalistic")
    if name not in D.DATASETS:
        raise ValueError(f"unknown data {name!r}")
    path, fmt, train_q, eval_q = D.DATASETS[name]
    if fmt and cfg.get("format") != fmt:
        raise ValueError(f"data {name!r} needs format {fmt!r}, not {cfg.get('format')!r}")
    return path, fmt, train_q, eval_q


def training_rows(df, cfg):
    rows = S.select(df, cfg["set"], cfg["q"])
    if cfg.get("pilot"):
        rows = rows[~S.dev_mask(rows)]
    assert (rows.split == "train").all()
    return rows


def eval_rows(df, cfg):
    if cfg.get("pilot"):
        return df[S.dev_mask(df)]
    return df[df.split == "eval"]


# ----------------------------------------------------------------------------- schedule

def lr_lambda(total_steps: int, warmup_frac: float):
    warm = max(1, round(total_steps * warmup_frac))

    def f(step):
        if step < warm:
            return (step + 1) / warm
        prog = (step - warm) / max(1, total_steps - warm)
        return 0.5 * (1 + math.cos(math.pi * min(1.0, prog)))
    return f


# ----------------------------------------------------------------------------- state

def rng_state() -> dict:
    st = {"python": random.getstate(), "numpy": np.random.get_state(),
          "torch": torch.get_rng_state()}
    if torch.cuda.is_available():
        st["cuda"] = torch.cuda.get_rng_state_all()
    return st


def set_rng_state(st: dict) -> None:
    random.setstate(st["python"])
    np.random.set_state(st["numpy"])
    torch.set_rng_state(st["torch"])
    if "cuda" in st and torch.cuda.is_available():
        torch.cuda.set_rng_state_all(st["cuda"])


def save_adapter(model, path: Path, cfg: dict, extra: dict | None = None) -> None:
    from safetensors.torch import save_file
    path.parent.mkdir(parents=True, exist_ok=True)
    save_file(lora_state_dict(model), str(path))
    meta = {"r": cfg["lora"]["r"], "alpha": cfg["lora"]["alpha"],
            "format": cfg.get("format", "plain"), **(extra or {})}
    path.with_suffix(".json").write_text(json.dumps(meta, indent=2))


def save_state(run_dir: Path, model, opt, sched, step: int, epoch: int) -> None:
    tmp = run_dir / "state.pt.tmp"
    torch.save({"adapter": lora_state_dict(model), "optimizer": opt.state_dict(),
                "scheduler": sched.state_dict(), "step": step, "epoch": epoch,
                "rng": rng_state()}, tmp)
    os.replace(tmp, run_dir / "state.pt")       # atomic: a pre-empted save never corrupts


# ----------------------------------------------------------------------------- train

def train(cfg: dict, model=None, tok=None, df=None, log=print) -> Path:
    """Run (or resume) one LoRA run. `model`/`tok`/`df` may be injected (tests)."""
    inst_path, _, train_q, _ = dataset(cfg)
    df = D.load_instances(inst_path) if df is None else df
    run_dir = Path(cfg.get("out_root", D.HERE / "runs")) / run_id(cfg)
    run_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device(cfg.get("device") or ("cuda" if torch.cuda.is_available() else "cpu"))

    if tok is None:
        tok = D.load_tokenizer(cfg.get("vocab"), style="base")
    pad_id = tok.eot_token
    rows = training_rows(df, cfg)
    examples = D.examples_from_frame(rows, tok, cfg["format"], question_col=train_q,
                                     max_len=cfg["max_seq_len"])
    ev_rows = eval_rows(df, cfg)
    if (cfg["eval_every_epoch"] and cfg["eval_e2"] and not cfg.get("pilot")
            and cfg.get("data", "naturalistic") == "naturalistic"):
        from .variants import OUT
        vpath = Path(cfg.get("variants", OUT))
        if not vpath.exists():                # fail now, not after an epoch of training
            raise FileNotFoundError(f"{vpath} (gitignored: rsync it)")

    torch.manual_seed(cfg["seed"])            # LoRA A init, dropout
    random.seed(cfg["seed"])
    np.random.seed(cfg["seed"])
    if model is None:
        model = load_model(cfg["checkpoint"], device, torch.bfloat16,
                           max_seq_len=cfg["max_seq_len"])
    model.to(device)
    params = apply_lora(model, **cfg["lora"])
    model.train()

    steps_per_epoch = len(D.step_batches(examples, cfg["batch_size"],
                                         cfg["micro_batch_size"], cfg["seed"], 0))
    total = steps_per_epoch * cfg["epochs"]
    opt = torch.optim.AdamW(params, lr=cfg["lr"], betas=tuple(cfg["betas"]),
                            weight_decay=cfg["weight_decay"])
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda(total, cfg["warmup_frac"]))

    step, start_epoch = 0, 0
    if (run_dir / "state.pt").exists():
        st = torch.load(run_dir / "state.pt", map_location="cpu", weights_only=False)
        load_lora_state_dict(model, st["adapter"])
        opt.load_state_dict(st["optimizer"])
        sched.load_state_dict(st["scheduler"])
        set_rng_state(st["rng"])
        step, start_epoch = st["step"], st["epoch"]
        log(f"resumed {run_dir.name} at step {step} (epoch {start_epoch})")
        # cut off between an epoch's checkpoint and the end of its evaluation: redo the latter
        ev_dir = run_dir / "eval" / f"epoch{start_epoch}"
        if (cfg["eval_every_epoch"] and start_epoch > 0
                and step == start_epoch * steps_per_epoch
                and not (ev_dir / "summary.json").exists()):
            evaluate(model, tok, cfg, ev_rows, ev_dir, device, df, log)
            model.train()
    else:
        manifest = {
            "run_id": run_dir.name, "config": cfg, "git_commit": _git_commit(),
            "source_stamp": _source_stamp(),
            "subset_hash": S.subset_hash(rows), "n_train": len(rows),
            "n_train_tokens": sum(len(e.ids) for e in examples),
            "n_answer_tokens": sum(e.n_target for e in examples),
            "steps_per_epoch": steps_per_epoch, "total_steps": total,
            "train_spec_ids": sorted(rows.spec_id.astype(str)),
            "eval_on": "dev_slice" if cfg.get("pilot") else "eval",
            "data": cfg.get("data", "naturalistic"),
            "instances_path": str(inst_path),
            "instances_sha256": file_sha256(inst_path),
            "checkpoint_sha256": staged_sha256(cfg.get("checkpoint")),
            "n_trainable_params": sum(p.numel() for p in params),
            "versions": {"torch": torch.__version__, "python": platform.python_version()},
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, default=str))

    logf = open(run_dir / "train_log.jsonl", "a")
    for epoch in range(start_epoch, cfg["epochs"]):
        steps = D.step_batches(examples, cfg["batch_size"], cfg["micro_batch_size"],
                               cfg["seed"], epoch)
        for i, micro in enumerate(steps):
            if epoch * steps_per_epoch + i < step:
                continue                                  # already taken before a resume
            t0 = time.time()
            n_tok = sum(e.n_target for mb in micro for e in mb)
            opt.zero_grad(set_to_none=True)
            loss_sum = 0.0
            for mb in micro:
                b = D.collate(mb, pad_id)
                lp = target_logprobs(model, b.input_ids.to(device), b.targets.to(device),
                                     grad_checkpoint=cfg["grad_checkpoint"])
                loss = -lp.sum() / n_tok
                loss.backward()
                loss_sum += float(loss.detach())
            gnorm = float(torch.nn.utils.clip_grad_norm_(params, cfg["grad_clip"]))
            opt.step()
            sched.step()
            step += 1
            rec = {"step": step, "epoch": epoch, "loss": loss_sum, "n_tokens": n_tok,
                   "lr": sched.get_last_lr()[0], "grad_norm": gnorm,
                   "sec": round(time.time() - t0, 3)}
            logf.write(json.dumps(rec) + "\n")
            logf.flush()
            if cfg["save_every_steps"] and step % cfg["save_every_steps"] == 0:
                save_state(run_dir, model, opt, sched, step, epoch)
            if cfg.get("stop_after_steps") and step >= cfg["stop_after_steps"]:
                save_state(run_dir, model, opt, sched, step, epoch)
                logf.close()
                return run_dir                            # simulated pre-emption (tests)
        save_adapter(model, run_dir / "ckpt" / f"epoch{epoch + 1}.safetensors", cfg,
                     {"step": step, "epoch": epoch + 1, "run_id": run_dir.name})
        save_state(run_dir, model, opt, sched, step, epoch + 1)
        if cfg["eval_every_epoch"]:
            evaluate(model, tok, cfg, ev_rows, run_dir / "eval" / f"epoch{epoch + 1}", device,
                     df, log)
            model.train()
        log(f"{run_dir.name}: epoch {epoch + 1} done, step {step}")
    logf.close()
    return run_dir


@torch.no_grad()
def evaluate(model, tok, cfg, ev_rows, out: Path, device, df, log=print, fn=None,
             write=True) -> dict:
    """E1 (and E2) scores for one checkpoint. The full-fine-tuning trainer passes its own
    sharded `fn`, and write=False on every process but the first."""
    from . import score as SC
    from . import variants as V
    model.eval()
    fn = fn or SC.talkie_logprob_fn(model)
    _, _, _, eval_q = dataset(cfg)
    structured = D.is_structured(cfg.get("data", "naturalistic"))
    ex = D.examples_from_frame(ev_rows, tok, cfg["format"], question_col=eval_q,
                               meta_cols=SC.META)
    t1, t2 = [], []
    e1 = SC.score_examples(fn, ex, tok.eot_token, device, cfg["eval_max_tokens"], t1)
    if write:
        out.mkdir(parents=True, exist_ok=True)
        e1.to_parquet(out / "e1_scores.parquet")
        SC.save_tokens(t1, out / "e1_tokens.parquet")
    ab = e1.is_abstention.astype(bool) if "is_abstention" in e1 else None
    if ab is not None and ab.any():     # abstention rows are reported apart, never pooled
        summary = {"e1": SC.summarize(e1[~ab]).iloc[0].to_dict(),
                   "e1_abstention": SC.summarize(e1[ab]).iloc[0].to_dict()}
    else:
        summary = {"e1": SC.summarize(e1).iloc[0].to_dict()}
    if cfg["eval_e2"]:
        if structured:
            from . import structured_variants as SV
            var = SV.build(ev_rows, eval_q)
        elif cfg.get("pilot"):
            var, _ = V.build(df, rows_to_vary=ev_rows)
        else:
            var = __import__("pandas").read_parquet(cfg.get("variants", V.OUT))
        e2 = SC.score_e2(fn, tok, cfg["format"], tok.eot_token, var, device,
                         cfg["eval_max_tokens"], t2)
        if write:
            e2.to_parquet(out / "e2_scores.parquet")
            SC.save_tokens(t2, out / "e2_tokens.parquet")
        summary["e2_mean_delta_per_char"] = float(SC.deltas(e2).delta_per_char.mean())
    if write:
        (out / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
        log(f"eval {out}: {summary}")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="LoRA SFT on Talkie")
    ap.add_argument("config")
    ap.add_argument("--set", choices=sorted(D.SET_COLUMNS))
    ap.add_argument("--q", type=float)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--pilot", action="store_true", default=None)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--lr", type=float)
    ap.add_argument("--checkpoint")
    ap.add_argument("--vocab")
    ap.add_argument("--out-root", dest="out_root")
    ap.add_argument("--device")
    a = vars(ap.parse_args(argv))
    cfg = load_config(a.pop("config"), **a)
    for k in ("set", "q", "seed", "checkpoint"):
        if cfg.get(k) is None:
            ap.error(f"--{k} (or `{k}:` in the config) is required")
    print(train(cfg))


if __name__ == "__main__":
    main()
