"""Full fine-tuning of Talkie on several GPUs of one node (phase2-plan.md §4, D2).

    torchrun --standalone --nproc-per-node=4 -m sfttrain.train_fsdp \\
        configs/sft_full_v1.yaml --set full --q 1 --seed 0 [--pilot]

The model is Talkie's own TalkieModel, run through model_ext exactly as in LoRA training, and
sharded with PyTorch's FSDP2 (`fully_shard`). No Hugging Face port is involved, so LoRA and
full fine-tuning differ only in what is trained.

Precision: master weights, gradients and Adam state are fp32, split across the GPUs. Each block
is gathered as bf16 just before it runs, so the arithmetic of the forward pass is that of the
bf16 model, and a saved bf16 checkpoint scores the same as the model in training.

Data: the optimizer steps and micro-batches are the very ones the LoRA trainer uses. The
micro-batches of a step are dealt out to the processes, and gradients are summed, so the number
of GPUs changes the speed and not the training (beyond floating-point rounding).

A run directory runs/ft-<run id>/ holds manifest.json, train_log.jsonl and eval/ as in
train.py, and:
  ckpt/epoch<k>.safetensors   the whole model in bf16 (26.5 GB), loadable by score.py; the
                              final epoch only, or every epoch with save_models: all
  state/ + state.json         sharded fp32 weights and optimizer (~160 GB), overwritten at the
                              end of every epoch but the last; not written with --no-state

Re-running the same command resumes. state.json is marked invalid while state/ is being
overwritten; a run killed in that window starts again from the beginning. Nothing is deleted.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import time
from pathlib import Path
from types import SimpleNamespace

import torch
import torch.distributed as dist
import torch.nn as nn
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import MixedPrecisionPolicy, fully_shard
from torch.utils.checkpoint import checkpoint

from talkie.model import GPTConfig, TalkieModel

from . import data as D
from . import subsets as S
from . import train as T
from .model_ext import file_sha256, read_state_dict, target_logprobs

DEFAULTS = {
    "method": "full_ft",
    "format": "plain",
    "lr": 1e-5, "warmup_frac": 0.05, "betas": [0.9, 0.95], "weight_decay": 0.1,
    "grad_clip": 1.0,
    "batch_size": 32, "micro_batch_size": 8, "epochs": 3,
    "grad_checkpoint": True,
    "compute_dtype": "bfloat16",
    "save_models": "final",         # or "all": the bf16 model after every epoch
    "save_state": True,
    "eval_every_epoch": True, "eval_e2": True, "eval_max_tokens": 32768,
    "max_seq_len": 1024,
}


def run_id(cfg: dict) -> str:
    keyed = {k: v for k, v in cfg.items() if k not in ("save_models", "save_state")}
    return "ft-" + T.run_id(keyed)


# ----------------------------------------------------------------------------- processes

def rank() -> int:
    return dist.get_rank()


def world() -> int:
    return dist.get_world_size()


def agree(value):
    """Rank 0's value, on every process: decisions must never differ between processes."""
    box = [value]
    dist.broadcast_object_list(box, src=0)
    return box[0]


def write_json(path: Path, obj) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, default=str))
    os.replace(tmp, path)


# ----------------------------------------------------------------------------- model

class Scorer(nn.Module):
    """TalkieModel with target_logprobs as its forward, because FSDP gathers the weights of a
    module when that module is called."""

    def __init__(self, model: TalkieModel):
        super().__init__()
        self.model = model

    def forward(self, input_ids, targets):
        return target_logprobs(self.model, input_ids, targets)


def _checkpointed(forward):
    def fn(*args):
        if torch.is_grad_enabled():
            return checkpoint(forward, *args, use_reentrant=False)
        return forward(*args)
    return fn


def build_sharded(state_dict: dict, device: torch.device, mesh, max_seq_len: int = 1024,
                  compute_dtype=torch.bfloat16, grad_checkpoint: bool = True,
                  config: GPTConfig | None = None) -> Scorer:
    """Shard first, then fill: no GPU ever holds the whole fp32 model. Every process reads the
    same (memory-mapped) state dict and copies out only its own rows."""
    config = config or GPTConfig(vocab_size=state_dict["embed.weight"].shape[0])
    with torch.device("meta"):
        model = TalkieModel(config, device, max_seq_len=max_seq_len)
    if grad_checkpoint:
        # inside FSDP's hooks: the block's weights are gathered once for the backward pass,
        # and the recomputation uses them
        for b in model.blocks:
            b.forward = _checkpointed(b.forward)
    policy = MixedPrecisionPolicy(param_dtype=compute_dtype, reduce_dtype=torch.float32)
    for b in model.blocks:
        fully_shard(b, mesh=mesh, mp_policy=policy)
    net = Scorer(model)
    fully_shard(net, mesh=mesh, mp_policy=policy)       # embedding, lm_head and its gain
    net.to_empty(device=device)

    params = dict(model.named_parameters())
    if set(params) != set(state_dict):
        raise KeyError(f"checkpoint mismatch: {sorted(set(params) ^ set(state_dict))[:5]}")
    with torch.no_grad():
        for name, p in params.items():
            src, local = state_dict[name], p.to_local()
            if src.shape != p.shape:
                raise ValueError(f"{name}: checkpoint {src.shape}, model {p.shape}")
            chunks = src.chunk(world(), 0)              # FSDP2 splits rows as torch.chunk does
            if rank() < len(chunks):
                assert chunks[rank()].shape == local.shape, name
                local.copy_(chunks[rank()])
            else:
                assert local.numel() == 0, name         # a gain with fewer rows than processes
    # rotary tables, computed on the CPU as model_ext.build_model does
    cos, sin = TalkieModel._precompute_rotary_embeddings(SimpleNamespace(), max_seq_len,
                                                         config.head_dim)
    model.register_buffer("cos", cos.to(device), persistent=False)
    model.register_buffer("sin", sin.to(device), persistent=False)
    return net


def make_optimizer(net: Scorer, cfg: dict, device) -> torch.optim.Optimizer:
    """AdamW. Weight decay applies to the matrices, not to the 1-D gains, which it would pull
    toward zero (a neutral gain is 1)."""
    ps = list(net.parameters())
    groups = [{"params": [p for p in ps if p.ndim >= 2], "weight_decay": cfg["weight_decay"]},
              {"params": [p for p in ps if p.ndim < 2], "weight_decay": 0.0}]
    return torch.optim.AdamW(groups, lr=cfg["lr"], betas=tuple(cfg["betas"]),
                             fused=device.type == "cuda")


def save_model(net: Scorer, path: Path, meta: dict) -> None:
    """Gather one tensor at a time onto rank 0 and write the bf16 model. The .json beside it is
    written last, so its presence means the model file is complete."""
    from safetensors.torch import save_file
    sd = {}
    for name, p in net.model.named_parameters():
        full = p.detach().full_tensor()
        if rank() == 0:
            sd[name] = full.to("cpu", torch.bfloat16).contiguous()
        del full
    if rank() == 0:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        save_file(sd, str(tmp))
        os.replace(tmp, path)
        write_json(path.with_suffix(".json"), meta)
    dist.barrier()


# ----------------------------------------------------------------------------- resume state

def save_state(run_dir: Path, net, opt, step: int, epoch: int) -> None:
    import torch.distributed.checkpoint as dcp
    from torch.distributed.checkpoint.state_dict import get_state_dict
    marker = run_dir / "state.json"
    if rank() == 0:
        write_json(marker, {"valid": False})
    dist.barrier()
    model_sd, opt_sd = get_state_dict(net, opt)
    dcp.save({"model": model_sd, "optimizer": opt_sd}, checkpoint_id=str(run_dir / "state"))
    if rank() == 0:
        write_json(marker, {"valid": True, "step": step, "epoch": epoch,
                            "world_size": world()})
    dist.barrier()


def load_state(run_dir: Path, net, opt) -> None:
    import torch.distributed.checkpoint as dcp
    from torch.distributed.checkpoint.state_dict import get_state_dict, set_state_dict
    model_sd, opt_sd = get_state_dict(net, opt)
    dcp.load({"model": model_sd, "optimizer": opt_sd}, checkpoint_id=str(run_dir / "state"))
    set_state_dict(net, opt, model_state_dict=model_sd, optim_state_dict=opt_sd)


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


# ----------------------------------------------------------------------------- batches

def my_micro_batches(micro: list, r: int, n: int) -> list[tuple[list, bool]]:
    """Deal one step's micro-batches out to n processes as (batch, counts) pairs. Every process
    must run the same number of passes, since each pass gathers weights from all of them, so a
    process left short repeats an example with its loss multiplied by zero."""
    rounds = math.ceil(len(micro) / n)
    mine = [(mb, True) for mb in micro[r::n]]
    return mine + [([micro[0][0]], False)] * (rounds - len(mine))


def sharded_logprob_fn(net: Scorer):
    """For score.py: split each scoring batch by rows over the processes and put the results
    back in row order. Every process returns the whole answer."""
    def fn(input_ids, targets):
        ids, tgt = input_ids.chunk(world()), targets.chunk(world())
        real = rank() < len(ids)
        k = rank() if real else 0
        lp = net(ids[k], tgt[k]).float().cpu()
        parts = [None] * world()
        dist.all_gather_object(parts, lp if real else lp[:0])
        return torch.cat(parts)
    return fn


# ----------------------------------------------------------------------------- train

def train(cfg: dict, state_dict=None, config=None, tok=None, df=None, log=print) -> Path:
    """Run (or resume) one full fine-tuning run. Call with a process group already up;
    `state_dict`/`config`/`tok`/`df` may be injected (tests)."""
    main_proc = rank() == 0
    say = log if main_proc else (lambda *_: None)
    device = (torch.device("cuda", torch.cuda.current_device())
              if cfg.get("device") != "cpu" and torch.cuda.is_available()
              else torch.device("cpu"))
    if cfg.get("data", "naturalistic") != "naturalistic":
        raise NotImplementedError("full fine-tuning reads the naturalistic set only (train.py has `data:`)")
    df = D.load_instances() if df is None else df
    run_dir = Path(cfg.get("out_root", D.HERE / "runs")) / run_id(cfg)
    run_dir.mkdir(parents=True, exist_ok=True)

    if tok is None:
        tok = D.load_tokenizer(cfg.get("vocab"), style="base")
    pad_id = tok.eot_token
    rows = T.training_rows(df, cfg)
    examples = D.examples_from_frame(rows, tok, cfg["format"], max_len=cfg["max_seq_len"])
    ev_rows = T.eval_rows(df, cfg)
    if cfg["eval_every_epoch"] and cfg["eval_e2"] and not cfg.get("pilot"):
        from .variants import OUT
        vpath = Path(cfg.get("variants", OUT))
        if not vpath.exists():
            raise FileNotFoundError(f"{vpath} (gitignored: rsync it)")

    steps_per_epoch = len(D.step_batches(examples, cfg["batch_size"],
                                         cfg["micro_batch_size"], cfg["seed"], 0))
    total = steps_per_epoch * cfg["epochs"]
    lr_at = T.lr_lambda(total, cfg["warmup_frac"])

    # where a previous attempt got to
    model_file = lambda e: run_dir / "ckpt" / f"epoch{e}.safetensors"
    ev_dir = lambda e: run_dir / "eval" / f"epoch{e}"
    trained, evaluated, state = agree((
        model_file(cfg["epochs"]).with_suffix(".json").exists(),
        (ev_dir(cfg["epochs"]) / "summary.json").exists(),
        _read_json(run_dir / "state.json")))
    if trained and (evaluated or not cfg["eval_every_epoch"]):
        say(f"{run_dir.name}: already finished")
        return run_dir

    if state_dict is None or trained:
        state_dict = read_state_dict(model_file(cfg["epochs"]) if trained
                                     else cfg["checkpoint"])
    mesh = init_device_mesh(device.type, (world(),))
    net = build_sharded(state_dict, device, mesh, cfg["max_seq_len"],
                        getattr(torch, cfg["compute_dtype"]), cfg["grad_checkpoint"], config)
    del state_dict

    def run_eval(epoch):
        T.evaluate(net, tok, cfg, ev_rows, ev_dir(epoch), device, df, say,
                   fn=sharded_logprob_fn(net), write=main_proc)
        net.train()
        dist.barrier()

    if trained:                             # only the last evaluation was cut off
        run_eval(cfg["epochs"])
        return run_dir

    opt = make_optimizer(net, cfg, device)
    step, start_epoch = 0, 0
    if state.get("valid"):
        load_state(run_dir, net, opt)
        step, start_epoch = state["step"], state["epoch"]
        say(f"resumed {run_dir.name} at step {step} (epoch {start_epoch})")
        if (cfg["eval_every_epoch"] and start_epoch > 0
                and step == start_epoch * steps_per_epoch
                and agree(not (ev_dir(start_epoch) / "summary.json").exists())):
            run_eval(start_epoch)
    elif main_proc:
        write_json(run_dir / "manifest.json", {
            "run_id": run_dir.name, "config": cfg, "git_commit": T._git_commit(),
            "source_stamp": T._source_stamp(),
            "subset_hash": S.subset_hash(rows), "n_train": len(rows),
            "n_train_tokens": sum(len(e.ids) for e in examples),
            "n_answer_tokens": sum(e.n_target for e in examples),
            "steps_per_epoch": steps_per_epoch, "total_steps": total,
            "train_spec_ids": sorted(rows.spec_id.astype(str)),
            "eval_on": "dev_slice" if cfg.get("pilot") else "eval",
            "instances_sha256": file_sha256(D.INSTANCES),
            "checkpoint_sha256": T.staged_sha256(cfg.get("checkpoint")),
            "n_trainable_params": sum(p.numel() for p in net.parameters()),
            "world_size": world(),
            "versions": {"torch": torch.__version__, "python": platform.python_version()},
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
        })

    # a run that starts over replaces the log of the attempt it repeats
    logf = open(run_dir / "train_log.jsonl", "a" if step else "w") if main_proc else None
    net.train()
    for epoch in range(start_epoch, cfg["epochs"]):
        steps = D.step_batches(examples, cfg["batch_size"], cfg["micro_batch_size"],
                               cfg["seed"], epoch)
        for i, micro in enumerate(steps):
            if epoch * steps_per_epoch + i < step:
                continue                                  # already taken before a resume
            t0 = time.time()
            n_tok = sum(e.n_target for mb in micro for e in mb)
            lr = cfg["lr"] * lr_at(step)
            for g in opt.param_groups:
                g["lr"] = lr
            opt.zero_grad(set_to_none=True)
            loss_sum = torch.zeros((), device=device)
            for mb, counts in my_micro_batches(micro, rank(), world()):
                b = D.collate(mb, pad_id)
                lp = net(b.input_ids.to(device), b.targets.to(device))
                loss = -lp.sum() / n_tok * float(counts)
                (loss * world()).backward()               # FSDP averages; we want the sum
                loss_sum += loss.detach()
            dist.all_reduce(loss_sum)
            gnorm = nn.utils.clip_grad_norm_(net.parameters(), cfg["grad_clip"])
            gnorm = float(gnorm.full_tensor() if hasattr(gnorm, "full_tensor") else gnorm)
            loss_val = float(loss_sum)
            if not (math.isfinite(loss_val) and math.isfinite(gnorm)):
                raise FloatingPointError(f"step {step + 1}: loss {loss_val}, grad {gnorm}")
            opt.step()
            step += 1
            if main_proc:
                rec = {"step": step, "epoch": epoch, "loss": loss_val, "n_tokens": n_tok,
                       "lr": lr, "grad_norm": gnorm, "sec": round(time.time() - t0, 3)}
                logf.write(json.dumps(rec) + "\n")
                logf.flush()
            if cfg.get("stop_after_steps") and step >= cfg["stop_after_steps"]:
                opt.zero_grad(set_to_none=True)
                save_state(run_dir, net, opt, step, epoch)
                return run_dir                            # simulated pre-emption (tests)
        opt.zero_grad(set_to_none=True)                   # free the gradients before saving
        last = epoch + 1 == cfg["epochs"]
        if last or cfg["save_models"] == "all":
            save_model(net, model_file(epoch + 1),
                       {"step": step, "epoch": epoch + 1, "run_id": run_dir.name})
        if cfg["save_state"] and not last:
            save_state(run_dir, net, opt, step, epoch + 1)
        if cfg["eval_every_epoch"]:
            run_eval(epoch + 1)
        say(f"{run_dir.name}: epoch {epoch + 1} done, step {step}")
    if device.type == "cuda":
        say(f"peak memory on GPU 0: {torch.cuda.max_memory_allocated() / 1e9:.1f} GB")
    return run_dir


def init_processes(device: str | None = None) -> None:
    if device != "cpu" and torch.cuda.is_available():
        torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
        dist.init_process_group("nccl")
    else:
        dist.init_process_group("gloo")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Full fine-tuning of Talkie (run under torchrun)")
    ap.add_argument("config")
    ap.add_argument("--set", choices=sorted(D.SET_COLUMNS))
    ap.add_argument("--q", type=float)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--pilot", action="store_true", default=None)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--lr", type=float)
    ap.add_argument("--no-state", dest="save_state", action="store_false", default=None,
                    help="write no resume state (~160 GB): an interrupted run starts over")
    ap.add_argument("--checkpoint")
    ap.add_argument("--vocab")
    ap.add_argument("--out-root", dest="out_root")
    ap.add_argument("--device")
    a = vars(ap.parse_args(argv))
    cfg = T.load_config(a.pop("config"), DEFAULTS, **a)
    for k in ("set", "q", "seed", "checkpoint"):
        if cfg.get(k) is None:
            ap.error(f"--{k} (or `{k}:` in the config) is required")
    init_processes(cfg.get("device"))
    out = train(cfg)
    if rank() == 0:
        print(out)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
