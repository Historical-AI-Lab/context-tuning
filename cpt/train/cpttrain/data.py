"""The CPT corpus in cpt/data/ as one ordered stream of tokenized instances (cpt/data/README.md).

Layout. `text/<split>-NNNNN.parquet` holds the window text; `<variant>/<split>-NNNNN.parquet`
holds that variant's prefixes. Row i of a text shard pairs with row i of the variant shard of the
same name, and the two `instance_id`s must be equal: load_shard checks every row.

An instance is   [EOT] + encode_ordinary(prefix) + encode_ordinary(text),   with loss on the text
tokens only (n_prompt = 1 + n_prefix_tokens) and no closing EOT. It is one row of a batch, right-
padded, never packed with another instance (plan §5.4): Talkie's attention is causal within a
row, so no instance can see another's prefix.

Order. The shards are already in training order, and the stream is their concatenation in file
order, row by row. Optimizer step s takes rows [s*B, (s+1)*B), so any run is a prefix of the
stream; nothing here shuffles. A shorter run (total_tokens) stops at the first step whose
cumulative text tokens reach it. With drop_last, a short final step is left out, so every step
holds batch_size rows.

Halves (sequence-of-training.md). X is the rows of the stored stream up to the first step
boundary at which HALF_TOKENS (1.0B) text tokens have been seen, Y the rest (less a dropped short
last batch). The replicate corpus (replicate.py) is Y then X, each half reordered; its manifest
records where its first half ends. The milestone "half" is that boundary in either order.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from . import SFT_ROOT  # noqa: F401  (puts sfttrain on sys.path)
from sfttrain.data import Example

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
VARIANTS = ("metadata", "metadataless", "model_g")
EVAL_VARIANTS = VARIANTS + ("mismatched",)     # mismatched: dev only (mismatch.py)
HALF_TOKENS = 1_000_000_000
SPLITS = ("train", "dev")
EMPTY_PREFIX = "Context:\n\n"
TEXT_COLS = ["instance_id", "text", "n_text_tokens", "period", "stratum_group"]
PREFIX_COLS = ["instance_id", "prefix", "n_prefix_tokens", "fields"]


class AlignmentError(ValueError):
    """A text shard and a prefix shard disagree (names, row counts or instance ids)."""


@dataclass(frozen=True)
class Shard:
    name: str            # e.g. train-00042.parquet
    text: Path
    prefix: Path
    n_rows: int


def _rows(path: Path) -> int:
    return pq.ParquetFile(path).metadata.num_rows


def shard_list(root: Path | str, split: str, variant: str) -> list[Shard]:
    """The shards of one split, in training order, paired text/prefix by file name. Fails unless
    both folders hold the same contiguous run of names with the same row counts."""
    if split not in SPLITS:
        raise ValueError(f"unknown split {split!r}")
    if variant not in EVAL_VARIANTS or (variant == "mismatched" and split != "dev"):
        raise ValueError(f"unknown variant {variant!r} for {split}")
    root = Path(root)
    pat = re.compile(rf"^{split}-(\d{{5}})\.parquet$")
    names = {}
    for sub in ("text", variant):
        found = sorted(p.name for p in (root / sub).glob(f"{split}-*.parquet") if pat.match(p.name))
        if not found:
            raise FileNotFoundError(f"no {split} shards in {root / sub}")
        names[sub] = found
    if names["text"] != names[variant]:
        only = sorted(set(names["text"]) ^ set(names[variant]))
        raise AlignmentError(f"text/ and {variant}/ hold different {split} shards: {only[:5]}")
    nums = [int(pat.match(n).group(1)) for n in names["text"]]
    if nums != list(range(len(nums))):
        raise AlignmentError(f"{split} shards are not numbered 0..{len(nums) - 1}")
    out = []
    for n in names["text"]:
        t, p = root / "text" / n, root / variant / n
        nt, npf = _rows(t), _rows(p)
        if nt != npf:
            raise AlignmentError(f"{n}: {nt} text rows but {npf} {variant} rows")
        out.append(Shard(n, t, p, nt))
    return out


def text_token_counts(shards: list[Shard]) -> np.ndarray:
    """n_text_tokens of every row of the stream, in order (reads one column of each text shard).
    These are the loss tokens, so they set the step boundaries of a token budget."""
    return np.concatenate([pq.read_table(s.text, columns=["n_text_tokens"])
                           .column(0).to_numpy().astype(np.int64) for s in shards])


def load_shard(shard: Shard, variant: str):
    """(text table, prefix table) as pandas frames, checked row for row."""
    t = pq.read_table(shard.text, columns=TEXT_COLS).to_pandas()
    p = pq.read_table(shard.prefix, columns=PREFIX_COLS).to_pandas()
    if len(t) != len(p):
        raise AlignmentError(f"{shard.name}: {len(t)} text rows but {len(p)} prefix rows")
    bad = np.flatnonzero(t.instance_id.to_numpy() != p.instance_id.to_numpy())
    if len(bad):
        i = int(bad[0])
        raise AlignmentError(f"{shard.name} ({variant}) row {i}: text {t.instance_id[i]!r} "
                             f"but prefix {p.instance_id[i]!r} ({len(bad)} rows differ)")
    if not p.prefix.str.startswith("Context:\n").all() or not p.prefix.str.endswith("\n\n").all():
        raise ValueError(f"{shard.name} ({variant}): a prefix is not a Context: block")
    if variant == "metadataless" and not (p.prefix == EMPTY_PREFIX).all():
        raise ValueError(f"{shard.name}: a metadataless prefix is not {EMPTY_PREFIX!r}")
    return t, p


def encode_instance(tok, prefix: str, text: str) -> tuple[np.ndarray, int]:
    """(ids, n_prompt). Special tokens enter only as ids: a literal '<|endoftext|>' in the text
    is ordinary text."""
    p = tok.encode_ordinary(prefix)
    x = tok.encode_ordinary(text)
    ids = np.empty(1 + len(p) + len(x), dtype=np.int32)
    ids[0] = tok.eot_token
    ids[1:1 + len(p)] = p
    ids[1 + len(p):] = x
    return ids, 1 + len(p)


class Stream:
    """Random access to instance g of the stream (0-based, over all shards in order), built into
    an sfttrain Example: `ids` (int32 array), `n_prompt`, `n_answer_chars` = len(text), and
    meta with the instance's period, stratum group and drawn fields.

    verify_counts checks every instance's token counts against the stored n_prefix_tokens and
    n_text_tokens, which catches a wrong tokenizer at the first step."""

    def __init__(self, shards: list[Shard], variant: str, tok, max_len: int = 2048,
                 verify_counts: bool = True, cache_shards: int = 2):
        self.shards, self.variant, self.tok = shards, variant, tok
        self.max_len, self.verify_counts = max_len, verify_counts
        self.starts = np.concatenate([[0], np.cumsum([s.n_rows for s in shards])])
        self._cache: dict[int, tuple] = {}
        self._cache_size = cache_shards

    def __len__(self) -> int:
        return int(self.starts[-1])

    def _shard(self, k: int):
        if k not in self._cache:
            if len(self._cache) >= self._cache_size:
                self._cache.pop(next(iter(self._cache)))
            self._cache[k] = load_shard(self.shards[k], self.variant)
        return self._cache[k]

    def locate(self, g: int) -> tuple[int, int]:
        if not 0 <= g < len(self):
            raise IndexError(g)
        k = int(np.searchsorted(self.starts, g, side="right")) - 1
        return k, g - int(self.starts[k])

    def instance_id(self, g: int) -> str:
        k, i = self.locate(g)
        return self._shard(k)[0].instance_id.iat[i]

    def example(self, g: int) -> Example:
        k, i = self.locate(g)
        t, p = self._shard(k)
        iid, text, prefix = t.instance_id.iat[i], t.text.iat[i], p.prefix.iat[i]
        ids, n_prompt = encode_instance(self.tok, prefix, text)
        if self.verify_counts:
            n_pref, n_text = n_prompt - 1, len(ids) - n_prompt
            if (n_pref, n_text) != (p.n_prefix_tokens.iat[i], t.n_text_tokens.iat[i]):
                raise ValueError(f"{iid}: tokenized to {n_pref} prefix + {n_text} text tokens, "
                                 f"stored {p.n_prefix_tokens.iat[i]} + {t.n_text_tokens.iat[i]}; "
                                 "wrong tokenizer?")
        if len(ids) > self.max_len:
            raise ValueError(f"{iid}: {len(ids)} tokens > {self.max_len}; refusing to truncate")
        meta = {"period": t.period.iat[i], "stratum_group": t.stratum_group.iat[i],
                "fields": p.fields.iat[i], "variant": self.variant}
        return Example(iid, ids, n_prompt, len(text), meta)

    def examples(self, start: int, stop: int) -> list[Example]:
        return [self.example(g) for g in range(start, stop)]


# ----------------------------------------------------------------------------- steps

@dataclass(frozen=True)
class StepPlan:
    """Which rows each optimizer step takes, and how many loss tokens it holds."""
    starts: np.ndarray       # [n_steps + 1] row boundaries: step s is rows starts[s]:starts[s+1]
    tokens: np.ndarray       # [n_steps] text (loss) tokens per step
    batch_size: int

    @property
    def n_steps(self) -> int:
        return len(self.tokens)

    @property
    def cum_tokens(self) -> np.ndarray:
        """Loss tokens seen after steps 1..n."""
        return np.cumsum(self.tokens)

    def rows(self, s: int) -> tuple[int, int]:
        return int(self.starts[s]), int(self.starts[s + 1])

    def step_at_tokens(self, n: int) -> int | None:
        """The first step (1-based count of steps taken) after which at least n loss tokens have
        been seen, or None if the plan never gets there."""
        k = int(np.searchsorted(self.cum_tokens, n, side="left"))
        return k + 1 if k < self.n_steps else None


def plan_steps(n_text_tokens: np.ndarray, batch_size: int,
               total_tokens: int | None = None, drop_last: bool = False) -> StepPlan:
    """Consecutive blocks of batch_size rows from the start of the stream. With total_tokens, the
    plan ends at the first step whose cumulative loss tokens reach it; the last step may be short
    only when the stream itself runs out, and drop_last leaves that short step out."""
    n = len(n_text_tokens)
    if drop_last:
        n -= n % batch_size
    starts = np.arange(0, n, batch_size, dtype=np.int64)
    starts = np.append(starts, n)
    cum = np.concatenate([[0], np.cumsum(n_text_tokens)])
    tokens = cum[starts[1:]] - cum[starts[:-1]]
    if total_tokens is not None:
        k = int(np.searchsorted(np.cumsum(tokens), total_tokens, side="left"))
        if k < len(tokens):
            tokens, starts = tokens[:k + 1], starts[:k + 2]
    return StepPlan(starts, tokens, batch_size)


def half_rows(n_text_tokens: np.ndarray, batch_size: int, half_tokens: int = HALF_TOKENS) -> int:
    """Rows in X: the stored stream up to the end of the first step after which half_tokens text
    tokens have been seen (so X always ends on a step boundary)."""
    plan = plan_steps(n_text_tokens, batch_size, drop_last=True)
    s = plan.step_at_tokens(half_tokens)
    if s is None or s >= plan.n_steps:
        raise ValueError(f"the stream holds fewer than {half_tokens:,} tokens before its last step")
    return int(plan.starts[s])


def micro_batches(rows: tuple[int, int], micro_batch_size: int) -> list[tuple[int, int]]:
    """A step's rows cut into consecutive micro-batches, in stream order."""
    a, b = rows
    return [(s, min(s + micro_batch_size, b)) for s in range(a, b, micro_batch_size)]


def milestone_label(tokens: int | None) -> str:
    """tok0000M, tok0050M, tok1000M for whole millions of loss tokens, tok1900000 otherwise (so
    two milestones never share a label); 'final' for None."""
    if tokens is None:
        return "final"
    return f"tok{tokens // 10**6:04d}M" if tokens % 10**6 == 0 else f"tok{tokens}"
