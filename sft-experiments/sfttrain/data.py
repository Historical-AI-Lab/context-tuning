"""Rows of instances.parquet -> tokenized training / scoring examples (phase2-plan.md §2).

Formats (D1):
  plain    <|endoftext|>Question: {q}\n\nAnswer: {a}<|endoftext|>   (pilot, baselines)
  context  <|endoftext|>Context:\n\nQuestion:\n{q}\n\nAnswer:\n{a}<|endoftext|>
           the main plan's layout (main-experimental-plan.md, "format") with an empty Context
           header: Model H, whose context stays in the question's prose
  it     <|user|>{q}<|end|><|assistant|>{a}<|end|>                 (Talkie-IT baseline only)

Loss falls on the answer tokens and the closing terminator only. Text is always encoded with
`encode_ordinary`, so literal "<|endoftext|>" or "<|end|>" inside a question or answer is
ordinary text; special tokens enter only as ids.

The model is scored on text, not on token ids, so models with different vocabularies
(Talkie-web) are compared per answer and per character, never per token.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
INSTANCES = HERE / "data" / "instances.parquet"
MAX_LEN = 1024
UNASSIGNED = "(unassigned)"

SET_COLUMNS = {
    "full": "in_sft_full",
    "restricted": "in_sft_restricted",
    "matched": "in_sft_matched",
}

EOT = "<|endoftext|>"
IT_END, IT_USER, IT_ASSISTANT = "<|end|>", "<|user|>", "<|assistant|>"


# ----------------------------------------------------------------------------- loading

def load_instances(path: Path | str = INSTANCES) -> pd.DataFrame:
    """Read instances.parquet, drop ChronoLogic 'hold' rows, add `cell` and `provenance`.

    Asserts the invariants phase 1 promised: eval and training are author-disjoint, and
    the set columns only ever mark training rows.
    """
    df = pd.read_parquet(path)
    df = df[df.split != "hold"].copy()
    assert set(df.split) <= {"train", "eval"}, set(df.split)
    assert df.spec_id.is_unique
    for col in SET_COLUMNS.values():
        assert not (df[col] & (df.split != "train")).any(), f"{col} marks a non-training row"
    ev = set(df.loc[df.split == "eval", "author_group"])
    tr = set(df.loc[df.split == "train", "author_group"])
    assert not ev & tr, f"{len(ev & tr)} author groups occur in both eval and train"
    df["cell_genre"] = df.grid_genre_v1.fillna(UNASSIGNED)
    df["cell"] = df.cell_genre + " | " + df.period
    df["provenance"] = [provenance(a, s) for a, s in zip(df.answer, df.source_text)]
    return df.reset_index(drop=True)


_NORM = re.compile(r"[^0-9a-z]+")


def _norm(s: str) -> str:
    return _NORM.sub(" ", s.lower()).strip()


def provenance(answer: str, source: str) -> str:
    """verbatim: the answer is a substring of the source passage.
    near_verbatim: it is once case, punctuation, whitespace and line breaks are ignored.
    edited: anything else (the Stage 4 reshaper changed words)."""
    if answer in source:
        return "verbatim"
    if _norm(answer) in _norm(source):
        return "near_verbatim"
    return "edited"


# ----------------------------------------------------------------------------- tokenizers

def load_tokenizer(vocab_path: str | Path | None = None, style: str = "base",
                   repo_id: str = "talkie-lm/talkie-1930-13b-base"):
    """Talkie's tiktoken encoder. Without a path, fetch only vocab.txt from the HF cache."""
    from talkie.tokenizer import build_tokenizer
    if vocab_path is None:
        from huggingface_hub import hf_hub_download
        vocab_path = hf_hub_download(repo_id=repo_id, filename="vocab.txt")
    return build_tokenizer(vocab_path, style=style)


# ----------------------------------------------------------------------------- examples

@dataclass
class Example:
    """One tokenized pair. `ids` is the whole sequence; the model reads ids[:-1] and is
    scored on predicting ids[n_prompt:], i.e. answer tokens and the terminator."""
    key: str                 # spec_id, or spec_id/variant for eval variants
    ids: list[int]
    n_prompt: int            # tokens before the first answer token (incl. leading EOT)
    n_answer_chars: int      # len(answer), for per-character scores
    meta: dict = field(default_factory=dict)

    @property
    def n_target(self) -> int:
        return len(self.ids) - self.n_prompt


def render(question: str, answer: str, fmt: str = "plain") -> tuple[list, list]:
    """Return (prompt_parts, target_parts): lists of str (ordinary text) or ('special', name).
    The answer's leading space belongs to the target, matching how BPE splits ' The'."""
    if fmt == "plain":
        return ([("special", EOT), f"Question: {question}\n\nAnswer:"],
                [f" {answer}", ("special", EOT)])
    if fmt == "context":         # "\n" ends the prompt: BPE never joins it to the next word
        return ([("special", EOT), f"Context:\n\nQuestion:\n{question}\n\nAnswer:\n"],
                [answer, ("special", EOT)])
    if fmt == "it":
        return ([("special", IT_USER), question, ("special", IT_END), ("special", IT_ASSISTANT)],
                [answer, ("special", IT_END)])
    raise ValueError(f"unknown format {fmt!r}")


def _encode(parts, tok) -> list[int]:
    ids: list[int] = []
    for p in parts:
        if isinstance(p, tuple):
            ids.append(tok.encode_single_token(p[1]))
        else:
            ids.extend(tok.encode_ordinary(p))
    return ids


def make_example(key: str, question: str, answer: str, tok, fmt: str = "plain",
                 max_len: int = MAX_LEN, meta: dict | None = None) -> Example:
    prompt, target = render(question, answer, fmt)
    p_ids, t_ids = _encode(prompt, tok), _encode(target, tok)
    ids = p_ids + t_ids
    if len(ids) > max_len:
        raise ValueError(f"{key}: {len(ids)} tokens > max_len {max_len}; refusing to truncate")
    return Example(key, ids, len(p_ids), len(answer), meta or {})


def examples_from_frame(df: pd.DataFrame, tok, fmt: str = "plain", *,
                        question_col: str = "question_v1", key_col: str = "spec_id",
                        meta_cols: tuple = (), max_len: int = MAX_LEN) -> list[Example]:
    return [make_example(str(r[key_col]), r[question_col], r["answer"], tok, fmt, max_len,
                         {c: r[c] for c in meta_cols})
            for _, r in df.iterrows()]


# ----------------------------------------------------------------------------- batching

@dataclass
class Batch:
    input_ids: "torch.Tensor"     # [B, T] right-padded with pad_id
    targets: "torch.Tensor"       # [B, T] next-token ids; -100 where no loss
    keys: list[str]

    @property
    def n_target_tokens(self) -> int:
        return int((self.targets != -100).sum())


def collate(examples: list[Example], pad_id: int):
    """Right-pad. Position t of input predicts targets[t] = ids[t+1]. Pads sit after every
    real token, so causal attention never lets a real token see one, and they get -100."""
    import torch
    T = max(len(e.ids) for e in examples) - 1
    inp = torch.full((len(examples), T), pad_id, dtype=torch.long)
    tgt = torch.full((len(examples), T), -100, dtype=torch.long)
    for i, e in enumerate(examples):
        ids = torch.tensor(e.ids, dtype=torch.long)
        n = len(e.ids) - 1
        inp[i, :n] = ids[:-1]
        tgt[i, e.n_prompt - 1:n] = ids[e.n_prompt:]
    return Batch(inp, tgt, [e.key for e in examples])


def step_batches(examples: list[Example], batch_size: int, micro_batch_size: int,
                 seed: int, epoch: int, drop_last: bool = False) -> list[list[list[Example]]]:
    """One epoch as a list of optimizer steps, each a list of micro-batches.

    Steps are a seeded shuffle, so each step is a random draw of `batch_size` examples
    (the batch means the same thing at every curve point). Within a step the examples are
    sorted by length before being cut into micro-batches, which keeps padding low without
    changing which examples share a step."""
    order = list(range(len(examples)))
    random.Random(f"{seed}:{epoch}").shuffle(order)
    steps = []
    for s in range(0, len(order), batch_size):
        chunk = order[s:s + batch_size]
        if drop_last and len(chunk) < batch_size:
            break
        chunk.sort(key=lambda i: (len(examples[i].ids), i))
        steps.append([[examples[i] for i in chunk[m:m + micro_batch_size]]
                      for m in range(0, len(chunk), micro_batch_size)])
    return steps


def length_batches(examples: list[Example], max_tokens: int) -> list[list[Example]]:
    """Scoring batches: sort by length, fill up to `max_tokens` padded tokens."""
    out, cur = [], []
    for e in sorted(examples, key=lambda e: len(e.ids)):
        if cur and len(e.ids) * (len(cur) + 1) > max_tokens:
            out.append(cur)
            cur = []
        cur.append(e)
    if cur:
        out.append(cur)
    return out
