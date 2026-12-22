"""Training-side additions around talkie.model.TalkieModel (phase2-plan.md §1, §4).

Talkie's own forward returns last-position logits only. Here:
  hidden_states      the full-sequence forward, optionally with per-block gradient
                     checkpointing; identical arithmetic to TalkieModel.forward
  target_logprobs    log p(target) at the scored positions only, so the [T, 65536] logit
                     matrix is never built for prompt or pad positions
  LoRA               a small self-contained implementation (no peft): LoRALinear wraps the
                     seven nn.Linear layers of every block; only A and B train
  loading            fp32 .ckpt or bf16 safetensors, built on the meta device so a 13B model
                     never exists twice in memory; convert_checkpoint writes the safetensors

The `talkie` package is imported, never edited.
"""

from __future__ import annotations

import hashlib
import math
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint

from talkie.model import GPTConfig, TalkieModel

LORA_TARGETS = ("attn_query", "attn_key", "attn_value", "attn_resid",
                "mlp_gate", "mlp_linear", "mlp_resid")


# ----------------------------------------------------------------------------- forward

def hidden_states(model: TalkieModel, input_ids: torch.Tensor,
                  grad_checkpoint: bool = False) -> torch.Tensor:
    """[B, T, d] final-normed hidden states for every position (TalkieModel.forward without
    the last-position slice)."""
    _, T = input_ids.shape
    if T > model.cos.shape[1]:
        raise ValueError(f"sequence length {T} > rotary table {model.cos.shape[1]}")
    cos_sin = model.cos[:, :T], model.sin[:, :T]
    x = model.embed(input_ids)
    x = F.rms_norm(x, (x.shape[-1],))
    e_x = x
    for block in model.blocks:
        if grad_checkpoint and torch.is_grad_enabled():
            x = checkpoint(block, e_x, x, cos_sin, use_reentrant=False)
        else:
            x = block(e_x, x, cos_sin)
    return F.rms_norm(x, (x.shape[-1],))


def output_weight(model: TalkieModel) -> torch.Tensor:
    return model.lm_head_gain(model.lm_head)


def full_logits(model: TalkieModel, input_ids: torch.Tensor) -> torch.Tensor:
    """[B, T, V] float logits. For tests and small inputs; training uses target_logprobs."""
    return F.linear(hidden_states(model, input_ids), output_weight(model)).float()


def target_logprobs(model: TalkieModel, input_ids: torch.Tensor, targets: torch.Tensor,
                    grad_checkpoint: bool = False, chunk: int = 2048) -> torch.Tensor:
    """log p(targets[b, t] | input_ids[b, :t+1]) for every position with targets != -100,
    returned as a flat float32 vector in row-major order of those positions."""
    h = hidden_states(model, input_ids, grad_checkpoint)
    mask = targets != -100
    h, y = h[mask], targets[mask]
    W = output_weight(model)
    out = []
    for s in range(0, h.shape[0], chunk):
        logits = F.linear(h[s:s + chunk], W).float()
        out.append(-F.cross_entropy(logits, y[s:s + chunk], reduction="none"))
    return torch.cat(out) if out else h.new_zeros(0, dtype=torch.float32)


def per_row_sums(values: torch.Tensor, targets: torch.Tensor) -> tuple[list, list]:
    """Split target_logprobs output back into per-row (sum, count)."""
    counts = (targets != -100).sum(1).tolist()
    sums, i = [], 0
    for c in counts:
        sums.append(float(values[i:i + c].sum()))
        i += c
    return sums, counts


# ----------------------------------------------------------------------------- LoRA

class LoRALinear(nn.Module):
    """y = W x + (alpha / r) * B(A(dropout(x))). B starts at zero, so the wrapped layer
    starts identical to the base layer."""

    def __init__(self, base: nn.Linear, r: int, alpha: float, dropout: float = 0.0):
        super().__init__()
        self.base = base
        self.r, self.alpha = r, alpha
        self.scaling = alpha / r
        self.lora_A = nn.Parameter(torch.empty(r, base.in_features,
                                               dtype=torch.float32, device=base.weight.device))
        self.lora_B = nn.Parameter(torch.zeros(base.out_features, r,
                                               dtype=torch.float32, device=base.weight.device))
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))
        self.dropout = nn.Dropout(dropout) if dropout > 0 else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.base(x)
        z = F.linear(F.linear(self.dropout(x), self.lora_A.to(x.dtype)), self.lora_B.to(x.dtype))
        return y + self.scaling * z


def apply_lora(model: TalkieModel, r: int = 64, alpha: float = 128, dropout: float = 0.05,
               targets: tuple = LORA_TARGETS) -> list[nn.Parameter]:
    """Freeze every base parameter and wrap the target linears. Adapter weights are fp32
    (the optimizer state is then fp32 too); the base stays in its own dtype. Returns the
    trainable parameters."""
    for p in model.parameters():
        p.requires_grad_(False)
    for block in model.blocks:
        for parent in (block.attn, block.mlp):
            for name in targets:
                if hasattr(parent, name) and isinstance(getattr(parent, name), nn.Linear):
                    setattr(parent, name, LoRALinear(getattr(parent, name), r, alpha, dropout))
    return lora_parameters(model)


def lora_parameters(model: nn.Module) -> list[nn.Parameter]:
    return [p for n, p in model.named_parameters() if ".lora_" in n]


def lora_state_dict(model: nn.Module) -> dict[str, torch.Tensor]:
    return {n: p.detach().cpu().clone() for n, p in model.named_parameters() if ".lora_" in n}


def load_lora_state_dict(model: nn.Module, sd: dict[str, torch.Tensor]) -> None:
    params = dict(model.named_parameters())
    missing = [n for n in params if ".lora_" in n and n not in sd]
    extra = [n for n in sd if n not in params]
    if missing or extra:
        raise KeyError(f"adapter mismatch: missing {missing[:3]}, unexpected {extra[:3]}")
    with torch.no_grad():
        for n, t in sd.items():
            params[n].copy_(t.to(params[n].device, params[n].dtype))


@torch.no_grad()
def merge_lora(model: TalkieModel) -> None:
    """Fold every adapter into its base weight and unwrap (for export or fast scoring)."""
    for block in model.blocks:
        for parent in (block.attn, block.mlp):
            for name, mod in list(parent.named_children()):
                if isinstance(mod, LoRALinear):
                    delta = (mod.lora_B @ mod.lora_A) * mod.scaling
                    mod.base.weight += delta.to(mod.base.weight.dtype)
                    setattr(parent, name, mod.base)


# ----------------------------------------------------------------------------- loading

def _clean_state_dict(sd: dict) -> dict:
    for k in ("model_state_dict", "model"):
        if k in sd and isinstance(sd[k], dict):
            sd = sd[k]
            break
    return {k.replace("_orig_mod.", ""): v for k, v in sd.items()}


def read_state_dict(path: str | Path) -> dict[str, torch.Tensor]:
    path = Path(path)
    if path.suffix == ".safetensors":
        from safetensors.torch import load_file
        return load_file(str(path))
    try:
        sd = torch.load(str(path), map_location="cpu", mmap=True, weights_only=False)
    except RuntimeError:      # legacy (non-zip) serialization cannot be memory-mapped
        sd = torch.load(str(path), map_location="cpu", weights_only=False)
    return _clean_state_dict(sd)


def build_model(state_dict: dict[str, torch.Tensor], device="cpu", dtype=torch.bfloat16,
                max_seq_len: int = 2048, config: GPTConfig | None = None) -> TalkieModel:
    """TalkieModel from a state dict, built on the meta device (no 2x memory spike)."""
    if config is None:
        config = GPTConfig(vocab_size=state_dict["embed.weight"].shape[0])
    device = torch.device(device)
    with torch.device("meta"):
        model = TalkieModel(config, device, max_seq_len=max_seq_len)
    sd = {k: v.to(dtype=dtype) for k, v in state_dict.items()}
    model.load_state_dict(sd, strict=True, assign=True)
    del sd
    # the rotary tables were made on meta; rebuild them on the CPU before moving
    cos, sin = model._precompute_rotary_embeddings(max_seq_len, config.head_dim)
    model.register_buffer("cos", cos, persistent=False)
    model.register_buffer("sin", sin, persistent=False)
    model = model.to(device)
    model.device = device
    model.eval()
    return model


def load_model(path: str | Path, device="cpu", dtype=torch.bfloat16,
               max_seq_len: int = 2048) -> TalkieModel:
    return build_model(read_state_dict(path), device, dtype, max_seq_len)


def convert_checkpoint(src: str | Path, dst: str | Path, dtype=torch.bfloat16) -> str:
    """fp32 final.ckpt -> bf16 safetensors. Returns the sha256 of the output file."""
    from safetensors.torch import save_file
    sd = read_state_dict(src)
    save_file({k: v.to(dtype).contiguous() for k, v in sd.items()}, str(dst))
    return file_sha256(dst)


def file_sha256(path: str | Path, block: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(block):
            h.update(chunk)
    return h.hexdigest()


def tiny_config(vocab_size: int = 65536) -> GPTConfig:
    """For CPU tests: the real vocabulary, two narrow blocks."""
    return GPTConfig(vocab_size=vocab_size, n_layer=2, n_head=4, n_embd=64, head_dim=16)


def tiny_model(seed: int = 0, vocab_size: int = 65536, dtype=torch.float32) -> TalkieModel:
    """Random tiny TalkieModel with non-trivial gains (lm_head is zeros in __init__)."""
    g = torch.Generator().manual_seed(seed)
    m = TalkieModel(tiny_config(vocab_size), torch.device("cpu"), max_seq_len=1024)
    with torch.no_grad():
        for n, p in m.named_parameters():
            if n.endswith(("a_g", "w_g", "head_g")):
                p.copy_(1 + 0.1 * torch.randn(p.shape, generator=g))
            else:
                p.copy_(0.05 * torch.randn(p.shape, generator=g))
    return m.to(dtype).eval()
