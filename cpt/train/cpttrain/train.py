"""Continued pretraining of Talkie 13B on the phase VI corpus, full fine-tuning over several GPUs.

    cd cpt/train
    torchrun --standalone --nproc-per-node=4 -m cpttrain.train configs/cpt_metadata.yaml \\
        --checkpoint .../final.ckpt --vocab .../vocab.txt --out-root .../cpt-runs

One run trains one prefix variant (metadata: E, F, F′, I; metadataless: C, D, D′; model_g: G)
on the shards of its data_root (cpt/data/, or cpt/data_rep/ for runs 4a and 4b), in their
stored order, from the first row. The model, FSDP2 sharding, AdamW, bf16 model files, sharded
resume state and sharded scoring are sfttrain.train_fsdp's, so CPT and full-fine-tuning SFT run
the same arithmetic; only the data and the schedule differ. The sequence of runs, the schedule
and the pilot are those of sequence-of-training.md.

Steps. Step s takes stream rows [s*B, (s+1)*B) (B = batch_size instances); its micro-batches are
consecutive rows, dealt out to the processes as in train_fsdp. The loss is the summed log-loss of
the step's text tokens over their number. drop_last leaves out a short final batch. The learning
rate warms up over warmup_tokens, holds to decay_start_tokens and decays linearly to min_lr_frac.

Stops and branches. stop_at_tokens (or --stop-at-half) saves the model and state at that
milestone and exits, keeping the full schedule; it is not part of the run id, so re-running
without it continues the same run. cooldown_tokens branches from a run's saved state: it decays
the rate linearly to min_lr_frac over the next tokens, scores dev, and writes only to
<run id>-cool<N>/ (the learning-rate pilot).

A run directory <out_root>/cpt-[<tag>-]<variant>-<hash>/ holds
  manifest.json              config, data manifest and hashes, step plan, milestones, versions
  train_log.jsonl            one line per step: rows, first and last instance_id, tokens, loss, lr
  ckpt/<label>.safetensors   the whole model in bf16 (26.5 GB) at each milestone (tok0040M, ...,
                             half, tok1800M) and at the end (final); a .json beside it marks it
                             complete. These are what the SFT trainers load as `checkpoint:`.
  eval/<label>/              dev scores at the start (tok0000M) and at every saved model:
                             dev_scores.parquet (per instance and prefix variant) and summary.json
                             (loss, bits per char, information gain over the empty prefix and
                             discrimination against mismatched prefixes, overall, by period and
                             by field)
  state/ + state.json        sharded fp32 weights and Adam state (~160 GB), rewritten every
                             save_state_every_tokens, when max_minutes runs out, and at a stop

Re-running the same command resumes from state/. With max_minutes, a run saves its state and
exits when that much time has passed, so one long run can be a chain of shorter jobs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.distributed as dist
import torch.nn as nn
from torch.distributed.device_mesh import init_device_mesh

from . import SFT_ROOT  # noqa: F401
from . import data as CD
from sfttrain import train as T
from sfttrain import train_fsdp as F
from sfttrain.data import collate, load_tokenizer
from sfttrain.model_ext import file_sha256, per_row_sums, read_state_dict

HERE = Path(__file__).resolve().parents[1]

DEFAULTS = {
    "variant": None,                 # metadata | metadataless | model_g
    "tag": None,                     # goes into the run id, e.g. "E"
    "data_root": str(CD.DATA_ROOT),
    "lr": 1.0e-5,                    # peak; chosen by the pilot (sequence-of-training.md)
    "schedule": "wsd",               # wsd | cosine | constant (after warmup)
    "warmup_tokens": 40_000_000,     # linear warmup from 0 over these text tokens
    "decay_start_tokens": 1_800_000_000,   # wsd: hold the peak until here, then decay linearly
    "warmup_frac": 0.02,             # used only when warmup_tokens is None
    "decay_frac": 0.2,               # used only when decay_start_tokens is None
    "min_lr_frac": 0.1,              # cosine and wsd end at lr * min_lr_frac
    "betas": [0.9, 0.95],
    "weight_decay": 0.01,            # matrices only, not the gains (train_fsdp.make_optimizer)
    "grad_clip": 1.0,
    "batch_size": 256,               # instances per optimizer step, over all GPUs
    "micro_batch_size": 4,           # instances per GPU per pass
    "total_tokens": None,            # text tokens; None: the whole stream
    "drop_last": True,               # leave out a short final batch (170 rows of the corpus)
    "half_tokens": CD.HALF_TOKENS,   # where X ends in the stored order (data.half_rows)
    "milestones": [40_000_000, 100_000_000, 200_000_000, 500_000_000, "half", 1_800_000_000],
    "grad_checkpoint": True,
    "compute_dtype": "bfloat16",
    "max_seq_len": 2048,
    "save_state": True,
    "save_state_every_tokens": 200_000_000,
    "max_minutes": None,             # save state and exit after this long
    "stop_at_tokens": None,          # save state and exit at this milestone; the schedule is kept
    "cooldown_tokens": None,         # branch: decay from the run's saved state over these tokens
    "eval_at_checkpoints": True,
    "eval_at_start": True,           # score the starting model on dev (tok0000M)
    "eval_variants": None,           # default: [variant, "metadataless"]
    "eval_max_instances": None,      # first n dev instances; None: all 10,985
    "eval_micro_batch_size": 8,
    "verify_counts": True,           # tokenized lengths must equal the stored counts
}

# keys that change where, how long or from where a run goes, not what it computes: a pilot
# stopped at 100M is the same run as the production run with its learning rate
RUNTIME_KEYS = ("out_root", "checkpoint", "vocab", "device", "data_root", "stop_after_steps",
                "max_minutes", "save_state", "save_state_every_tokens", "eval_micro_batch_size",
                "stop_at_tokens", "cooldown_tokens")
FIELDS = ("date", "genre", "audience", "gender", "nationality", "occupation")
LN2 = math.log(2)


# ----------------------------------------------------------------------------- config

def _tokens(x):
    return None if x is None else int(float(x))


def load_config(path, **overrides) -> dict:
    cfg = T.load_config(path, DEFAULTS, **overrides)
    if cfg["variant"] not in CD.VARIANTS:
        raise ValueError(f"variant must be one of {CD.VARIANTS}, not {cfg['variant']!r}")
    if isinstance(cfg.get("data_root"), str):
        cfg["data_root"] = os.path.expandvars(os.path.expanduser(cfg["data_root"]))
    cfg["lr"] = float(cfg["lr"])
    for k in ("total_tokens", "save_state_every_tokens", "warmup_tokens", "decay_start_tokens",
              "half_tokens", "stop_at_tokens", "cooldown_tokens"):
        cfg[k] = _tokens(cfg.get(k))
    ms = [m if m == "half" else int(float(m)) for m in cfg["milestones"] or []]
    cfg["milestones"] = sorted(ms, key=lambda m: (m == "half", 0 if m == "half" else m))
    ev = cfg["eval_variants"] or [cfg["variant"], "metadataless"]
    cfg["eval_variants"] = list(dict.fromkeys(ev))
    for v in cfg["eval_variants"]:
        if v not in CD.EVAL_VARIANTS:
            raise ValueError(f"unknown eval variant {v!r}")
    if cfg["batch_size"] % cfg["micro_batch_size"]:
        raise ValueError("batch_size must be a multiple of micro_batch_size")
    return cfg


def run_id(cfg: dict) -> str:
    keyed = {k: cfg[k] for k in sorted(cfg) if k not in RUNTIME_KEYS}
    h = hashlib.sha256(json.dumps(keyed, sort_keys=True).encode()).hexdigest()[:6]
    tag = f"{cfg['tag']}-" if cfg.get("tag") else ""
    return f"cpt-{tag}{cfg['variant']}-{h}"


def schedule_steps(plan: CD.StepPlan, cfg: dict) -> tuple[int, int]:
    """(warmup steps, step index at which the wsd decay begins), from token counts when set."""
    total = plan.n_steps
    if cfg.get("warmup_tokens") is not None:
        warm = plan.step_at_tokens(cfg["warmup_tokens"]) or total
    else:
        warm = max(1, round(total * cfg["warmup_frac"]))
    if cfg.get("decay_start_tokens") is not None:
        decay = plan.step_at_tokens(cfg["decay_start_tokens"]) or total
    else:
        decay = total - max(1, round(total * cfg["decay_frac"]))
    return max(1, warm), max(decay, warm)


def lr_schedule(total_steps: int, cfg: dict, warm: int | None = None,
                decay_start: int | None = None):
    """Multiplier of cfg['lr'] for the optimizer step with 0-based index `step`. wsd: linear
    warmup over `warm` steps, the peak until `decay_start`, then linear decay to min_lr_frac at
    the last step."""
    if warm is None:
        warm = max(1, round(total_steps * cfg["warmup_frac"]))
    if decay_start is None:
        decay_start = total_steps - max(1, round(total_steps * cfg["decay_frac"]))
    lo, kind = cfg["min_lr_frac"], cfg["schedule"]

    def f(step: int) -> float:
        if step < warm:
            return (step + 1) / warm
        if kind == "constant":
            return 1.0
        if kind == "cosine":
            prog = min(1.0, (step - warm) / max(1, total_steps - 1 - warm))
            return lo + (1 - lo) * 0.5 * (1 + math.cos(math.pi * prog))
        if kind == "wsd":
            if step < decay_start:
                return 1.0
            prog = min(1.0, (step - decay_start + 1) / max(1, total_steps - decay_start))
            return 1 - (1 - lo) * prog
        raise ValueError(f"unknown schedule {kind!r}")
    return f


def half_step(root: Path, counts: np.ndarray, cfg: dict) -> int | None:
    """Step count at which the stream's first half ends: from the data manifest of a replicate
    corpus (first_half_rows), else X of the stored order. None if the run never gets there."""
    dm = _read_json(Path(root) / "manifest.json")
    if "first_half_rows" in dm:
        rows = int(dm["first_half_rows"])
    else:
        try:
            rows = CD.half_rows(counts, cfg["batch_size"], cfg["half_tokens"])
        except ValueError:
            return None
    if rows % cfg["batch_size"]:
        raise ValueError(f"the first half ({rows} rows) does not end on a step boundary")
    return rows // cfg["batch_size"]


def milestone_steps(plan: CD.StepPlan, milestones: list, half: int | None = None
                    ) -> dict[int, str]:
    """{step count after which to save: label}. Milestones at or past the end fold into final.
    "half" saves at step `half` under the label 'half'."""
    out = {}
    for m in milestones:
        s = half if m == "half" else plan.step_at_tokens(m)
        if s is not None and s < plan.n_steps:
            out[s] = "half" if m == "half" else CD.milestone_label(m)
    out[plan.n_steps] = "final"
    return out


# ----------------------------------------------------------------------------- evaluation

class DevSet:
    """The dev instances under each evaluation variant, tokenized once and kept (int32)."""

    def __init__(self, cfg: dict, tok):
        self.by_variant = {}
        for v in cfg["eval_variants"]:
            st = CD.Stream(CD.shard_list(cfg["data_root"], "dev", v), v, tok,
                           cfg["max_seq_len"], cfg["verify_counts"])
            n = len(st) if cfg["eval_max_instances"] is None else min(len(st),
                                                                      cfg["eval_max_instances"])
            ex = st.examples(0, n)
            ex.sort(key=lambda e: (len(e.ids), e.key))      # less padding; scores are keyed
            self.by_variant[v] = ex


@torch.no_grad()
def evaluate(net, dev: DevSet, out: Path, cfg: dict, device, pad_id: int, write: bool,
             say=print) -> dict:
    net.eval()
    fn = F.sharded_logprob_fn(net)
    rows = []
    per_pass = cfg["eval_micro_batch_size"] * F.world()
    for v, exs in dev.by_variant.items():
        for s in range(0, len(exs), per_pass):
            chunk = exs[s:s + per_pass]
            b = collate(chunk, pad_id)
            lp = fn(b.input_ids.to(device), b.targets.to(device))
            sums, counts = per_row_sums(lp, b.targets)
            for e, sm, c in zip(chunk, sums, counts):
                assert c == e.n_target
                rows.append({"instance_id": e.key, "variant": v, "logprob": sm,
                             "n_tokens": c, "n_chars": e.n_answer_chars, **e.meta})
    net.train()
    df = pd.DataFrame(rows)
    summary = summarize(df)
    if write:
        out.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out / "dev_scores.parquet")
        F.write_json(out / "summary.json", summary)
        say(f"eval {out.name}: " + ", ".join(f"{v} {s['bits_per_char']:.4f} bpc"
                                            for v, s in summary["variants"].items()))
    return summary


def summarize(df: pd.DataFrame) -> dict:
    """Per prefix variant: loss per text token (nats) and bits per character. Information gain
    (bits per character, positive: the prefix helped) of every variant over the empty prefix, and
    discrimination: the metadata prefix over the same instance's mismatched prefix (mismatch.py).
    Both overall, by period and by field printed; discrimination leaves out empty prefixes, which
    have nothing to mismatch."""
    def bpc(g):
        return float(-g.logprob.sum() / g.n_chars.sum() / LN2)

    def gains(g, base, skip_empty=False):
        g = g.assign(gain=(g.logprob - base.logprob.reindex(g.index)))
        if g.gain.isna().any():
            raise ValueError("instances missing from the comparison scores")
        fields = g.fields.fillna("").str.split("|")
        if skip_empty:
            keep = fields.map(lambda fs: fs != [""])
            g, fields = g[keep], fields[keep]

        def ig(h):
            return float(h.gain.sum() / h.n_chars.sum() / LN2) if len(h) else None
        out = {"all": ig(g), "n": int(len(g)),
               "by_period": {p: ig(h) for p, h in sorted(g.groupby("period"))},
               "by_field": {f: ig(g[fields.map(lambda fs, f=f: f in fs)]) for f in FIELDS}}
        if not skip_empty:
            out["empty_prefix"] = ig(g[fields.map(lambda fs: fs == [""])])
        return out

    out = {"variants": {}, "info_gain_bpc": {}}
    for v, g in df.groupby("variant", sort=False):
        out["variants"][v] = {
            "n": int(len(g)), "n_tokens": int(g.n_tokens.sum()),
            "loss_per_token": float(-g.logprob.sum() / g.n_tokens.sum()),
            "bits_per_char": bpc(g),
            "by_period": {p: bpc(h) for p, h in sorted(g.groupby("period"))},
        }
    by = {v: df[df.variant == v].set_index("instance_id") for v in out["variants"]}
    if "metadataless" in by:
        for v in by:
            if v not in ("metadataless", "mismatched"):
                out["info_gain_bpc"][v] = gains(by[v], by["metadataless"])
    if "metadata" in by and "mismatched" in by:
        out["discrimination_bpc"] = gains(by["metadata"], by["mismatched"], skip_empty=True)
    return out


# ----------------------------------------------------------------------------- train

def _read_json(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def train(cfg: dict, state_dict=None, config=None, tok=None, log=print) -> Path:
    """Run (or resume) one CPT run, or with cooldown_tokens a throwaway decay branch from that
    run's saved state. Call with a process group up. `state_dict`, `config` and `tok` may be
    injected (tests)."""
    main_proc = F.rank() == 0
    say = log if main_proc else (lambda *_: None)
    device = (torch.device("cuda", torch.cuda.current_device())
              if cfg.get("device") != "cpu" and torch.cuda.is_available()
              else torch.device("cpu"))
    root, variant = Path(cfg["data_root"]), cfg["variant"]
    shards = CD.shard_list(root, "train", variant)
    counts = CD.text_token_counts(shards)
    plan = CD.plan_steps(counts, cfg["batch_size"], cfg["total_tokens"], cfg["drop_last"])
    total = plan.n_steps
    warm, decay_start = schedule_steps(plan, cfg)
    lr_at = lr_schedule(total, cfg, warm, decay_start)
    saves = milestone_steps(plan, cfg["milestones"], half_step(root, counts, cfg))
    stop_step = None
    if cfg.get("stop_at_tokens") is not None:
        stop_step = plan.step_at_tokens(cfg["stop_at_tokens"])
        if stop_step is None or stop_step >= total:
            raise ValueError(f"stop_at_tokens {cfg['stop_at_tokens']:,} is at or past the end")
    main_dir = Path(cfg.get("out_root", HERE / "runs")) / run_id(cfg)
    cooling = cfg.get("cooldown_tokens") is not None
    run_dir = (main_dir.parent / f"{main_dir.name}-cool{cfg['cooldown_tokens']}" if cooling
               else main_dir)
    if main_proc:
        run_dir.mkdir(parents=True, exist_ok=True)
    dist.barrier()

    if tok is None:
        tok = load_tokenizer(cfg.get("vocab"), style="base")
    pad_id = tok.eot_token
    stream = CD.Stream(shards, variant, tok, cfg["max_seq_len"], cfg["verify_counts"])

    model_file = lambda label: run_dir / "ckpt" / f"{label}.safetensors"   # noqa: E731
    ev_dir = lambda label: run_dir / "eval" / label                         # noqa: E731
    evaluating = cfg["eval_at_checkpoints"] or cooling
    trained, evaluated, state = F.agree((
        model_file("final").with_suffix(".json").exists(),
        (ev_dir("final") / "summary.json").exists(),
        _read_json(main_dir / "state.json")))
    if cooling:
        if evaluated:
            say(f"{run_dir.name}: already finished")
            return run_dir
        if not state.get("valid"):
            raise RuntimeError(f"{main_dir.name} has no saved state to branch from")
        trained = False
    elif trained and (evaluated or not evaluating):
        say(f"{run_dir.name}: already finished")
        return run_dir
    elif stop_step is not None and state.get("valid") and state["step"] >= stop_step:
        say(f"{run_dir.name}: already stopped at step {state['step']}; "
            "run without stop_at_tokens to continue")
        return run_dir

    if state_dict is None or trained:
        state_dict = read_state_dict(model_file("final") if trained else cfg["checkpoint"])
    mesh = init_device_mesh(device.type, (F.world(),))
    net = F.build_sharded(state_dict, device, mesh, cfg["max_seq_len"],
                          getattr(torch, cfg["compute_dtype"]), cfg["grad_checkpoint"], config)
    del state_dict

    dev = None

    def run_eval(label: str):
        nonlocal dev
        if F.agree((ev_dir(label) / "summary.json").exists()):
            return
        if dev is None:
            dev = DevSet(cfg, tok)
        evaluate(net, dev, ev_dir(label), cfg, device, pad_id, write=main_proc, say=say)
        dist.barrier()

    if trained:                                   # only the last evaluation was cut off
        run_eval("final")
        return run_dir

    opt = F.make_optimizer(net, cfg, device)

    def manifest(extra: dict):
        if not main_proc:
            return
        dm = root / "manifest.json"
        F.write_json(run_dir / "manifest.json", {
            "run_id": run_dir.name, "config": cfg, "git_commit": T._git_commit(),
            "source_stamp": T._source_stamp(),
            "cpt_source_stamp": _read_json(HERE / "SOURCE.json"),
            "data_manifest": _read_json(dm),
            "data_manifest_sha256": file_sha256(dm) if dm.exists() else None,
            "shards": [[s.name, s.n_rows] for s in shards],
            "n_rows": int(plan.starts[-1]), "n_steps": total,
            "n_text_tokens": int(plan.cum_tokens[-1]),
            "warmup_steps": warm, "decay_start_step": decay_start,
            "saves": {str(k): v for k, v in sorted(saves.items())},
            "first_instance": stream.instance_id(0),
            "last_instance": stream.instance_id(int(plan.starts[-1]) - 1),
            "checkpoint_sha256": T.staged_sha256(cfg.get("checkpoint")),
            "n_params": sum(p.numel() for p in net.parameters()),
            "world_size": F.world(),
            "versions": {"torch": torch.__version__, "python": platform.python_version()},
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"), **extra,
        })

    step = 0
    if cooling:
        F.load_state(main_dir, net, opt)
        s0 = step = state["step"]
        seen0 = int(plan.cum_tokens[s0 - 1])
        end = plan.step_at_tokens(seen0 + cfg["cooldown_tokens"]) or total
        n_cool = end - s0
        if n_cool < 1:
            raise ValueError("nothing left to cool down over")
        m0, lo = lr_at(s0), cfg["min_lr_frac"]
        mult = lambda st: m0 - (m0 - lo) * (st - s0 + 1) / n_cool     # noqa: E731
        manifest({"cooldown_from": main_dir.name, "cooldown_from_step": s0,
                  "cooldown_from_tokens": seen0, "cooldown_steps": n_cool})
        say(f"{run_dir.name}: cooling down from step {s0} ({seen0:,} tokens) over {n_cool} steps")
        saves, stop_step, last = {end: "final"}, None, end
    else:
        mult, last = lr_at, total
        if state.get("valid"):
            F.load_state(run_dir, net, opt)
            step = state["step"]
            say(f"resumed {run_dir.name} at step {step} of {total} "
                f"({int(plan.cum_tokens[step - 1]):,} tokens)")
        else:
            manifest({})
            if evaluating and cfg["eval_at_start"]:
                run_eval(CD.milestone_label(0))

    logf = (open(run_dir / "train_log.jsonl", "a" if step and not cooling else "w")
            if main_proc else None)
    t_start = time.time()
    state_tokens = int(plan.cum_tokens[step - 1]) if step else 0
    net.train()
    while step < last:
        t0 = time.time()
        a, b = plan.rows(step)
        n_tok = int(plan.tokens[step])
        lr = cfg["lr"] * mult(step)
        for g in opt.param_groups:
            g["lr"] = lr
        opt.zero_grad(set_to_none=True)
        micro = [list(range(x, y)) for x, y in CD.micro_batches((a, b), cfg["micro_batch_size"])]
        loss_sum = torch.zeros((), device=device)
        for rows, counts_ in F.my_micro_batches(micro, F.rank(), F.world()):
            bt = collate([stream.example(g) for g in rows], pad_id)
            lp = net(bt.input_ids.to(device), bt.targets.to(device))
            loss = -lp.sum() / n_tok * float(counts_)
            (loss * F.world()).backward()           # FSDP averages; we want the sum
            loss_sum += loss.detach()
        dist.all_reduce(loss_sum)
        gnorm = nn.utils.clip_grad_norm_(net.parameters(), cfg["grad_clip"])
        gnorm = float(gnorm.full_tensor() if hasattr(gnorm, "full_tensor") else gnorm)
        loss_val = float(loss_sum)
        if not (math.isfinite(loss_val) and math.isfinite(gnorm)):
            raise FloatingPointError(f"step {step + 1}: loss {loss_val}, grad {gnorm}")
        opt.step()
        step += 1
        seen = int(plan.cum_tokens[step - 1])
        if main_proc:
            rec = {"step": step, "rows": [a, b], "first": stream.instance_id(a),
                   "last": stream.instance_id(b - 1), "n_tokens": n_tok, "tokens_seen": seen,
                   "loss": loss_val, "lr": lr, "grad_norm": gnorm,
                   "sec": round(time.time() - t0, 3)}
            logf.write(json.dumps(rec) + "\n")
            logf.flush()
        if step in saves:
            label = saves[step]
            opt.zero_grad(set_to_none=True)
            if cooling:                             # throwaway: scores only, no model file
                run_eval(label)
            else:
                F.save_model(net, model_file(label), {"step": step, "tokens_seen": seen,
                                                      "label": label, "run_id": run_dir.name,
                                                      "variant": variant})
                say(f"{run_dir.name}: saved {label} at step {step} ({seen:,} tokens)")
                if evaluating:
                    run_eval(label)
        if step == last:
            break
        if stop_step is not None and step >= stop_step:
            opt.zero_grad(set_to_none=True)
            F.save_state(run_dir, net, opt, step, 0)
            say(f"{run_dir.name}: stopped at step {step} of {total} ({seen:,} tokens) with its "
                "state saved; run without stop_at_tokens to continue")
            return run_dir
        if cfg.get("stop_after_steps") and step >= cfg["stop_after_steps"]:
            opt.zero_grad(set_to_none=True)
            F.save_state(run_dir, net, opt, step, 0)
            return run_dir                          # simulated pre-emption (tests)
        if cooling:
            continue                                # never writes state: short, re-run instead
        due = cfg["save_state"] and seen - state_tokens >= cfg["save_state_every_tokens"]
        out_of_time = cfg.get("max_minutes") and F.agree(
            time.time() - t_start > 60 * cfg["max_minutes"])
        if due or out_of_time:
            opt.zero_grad(set_to_none=True)
            F.save_state(run_dir, net, opt, step, 0)
            state_tokens = seen
            if out_of_time:
                say(f"{run_dir.name}: paused at step {step} of {total} after "
                    f"{cfg['max_minutes']} minutes; re-run to resume")
                return run_dir
    if logf:
        logf.close()
    if device.type == "cuda":
        say(f"peak memory on GPU 0: {torch.cuda.max_memory_allocated() / 1e9:.1f} GB")
    if cooling:
        say(f"{run_dir.name}: finished, {n_cool} cooldown steps to step {step}")
    else:
        say(f"{run_dir.name}: finished, {step} steps, {int(plan.cum_tokens[step - 1]):,} tokens")
    return run_dir


def half_tokens_seen(cfg: dict) -> int:
    """Text tokens seen at the end of the first half of this run's stream."""
    root = Path(cfg["data_root"])
    counts = CD.text_token_counts(CD.shard_list(root, "train", cfg["variant"]))
    plan = CD.plan_steps(counts, cfg["batch_size"], cfg["total_tokens"], cfg["drop_last"])
    h = half_step(root, counts, cfg)
    if h is None:
        raise ValueError("this stream has no first half to stop at")
    return int(plan.cum_tokens[h - 1])


def main(argv=None):
    ap = argparse.ArgumentParser(description="Continued pretraining of Talkie (run under torchrun)")
    ap.add_argument("config")
    ap.add_argument("--total-tokens", dest="total_tokens", type=float)
    ap.add_argument("--lr", type=float, help="peak learning rate (the pilot's candidates)")
    ap.add_argument("--stop-at-tokens", dest="stop_at_tokens", type=float,
                    help="save state and exit at this milestone (pilot: 1e8; 4a/4b: the half)")
    ap.add_argument("--stop-at-half", dest="stop_at_half", action="store_true",
                    help="stop at the end of the first half (runs 4a and 4b)")
    ap.add_argument("--cooldown-tokens", dest="cooldown_tokens", type=float,
                    help="throwaway decay branch from the run's saved state (pilot: 2e7)")
    ap.add_argument("--max-minutes", dest="max_minutes", type=float)
    ap.add_argument("--no-state", dest="save_state", action="store_false", default=None)
    ap.add_argument("--no-eval", dest="eval_at_checkpoints", action="store_false", default=None)
    ap.add_argument("--checkpoint")
    ap.add_argument("--vocab")
    ap.add_argument("--data-root", dest="data_root")
    ap.add_argument("--out-root", dest="out_root")
    ap.add_argument("--device")
    a = vars(ap.parse_args(argv))
    at_half = a.pop("stop_at_half")
    cfg = load_config(a.pop("config"), **a)
    if at_half:
        cfg["stop_at_tokens"] = half_tokens_seen(cfg)
    if not cfg.get("checkpoint"):
        ap.error("--checkpoint (or `checkpoint:` in the config) is required")
    F.init_processes(cfg.get("device"))
    out = train(cfg)
    if F.rank() == 0:
        print(out)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
