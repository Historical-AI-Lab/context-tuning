"""Chronologic-EN likelihood evaluation of Talkie-1930 base, optionally with a LoRA adapter
(main plan, phase IV: models A and H).

    python -m sfttrain.chronologic --chrono-repo DIR --benchmark FILE.jsonl \
        --checkpoint BF16.safetensors --vocab vocab.txt [--adapter ckpt/epoch1.safetensors] \
        --name NAME --out DIR [--scorings published fixed sft]

Chronologic's own evaluation code does all of the evaluation: prompts, softmax over answer options,
Brier, bootstrap, Platt scaling, JSON report (evalcode/benchmark_evaluation.full_eval_hf). This
module only supplies the model and, for two of the three scorings, replaces how one answer is
scored. Each scoring writes its own report, eval_results_full_<NAME>-<scoring>_<time>.json.

  published  Chronologic's code unchanged: prompt "<frame>\\nQUESTION: <q>\\nANSWER: ", answer
             scored as the tokens after the prompt's own tokens. Because the prompt ends in a
             space, BPE joins that space to the answer's first word, so the first answer token
             is never scored, and a one-token answer gets no tokens at all and the sentinel 0.0
             (the best possible score). Comparable with the published leaderboard.
  fixed      same prompt; the trailing space moves to the answer, so every answer token is
             scored ("ANSWER:" + " Burgundy").
  sft        H's training layout (sfttrain.data.render, format "context"): leading end-of-text,
             "Context:" left empty, and the question block holds the frame, the abstention
             reminder where Chronologic adds one, and the question. Answer tokens are scored;
             the end marker is not (Chronologic scores answers only).

Scores are mean log-probability per answer token, as in Chronologic. Writes no question text
(no --verbose-report), so the reports can leave Skipjack.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch

from . import data as D
from .model_ext import (apply_lora, load_lora_state_dict, load_model, merge_lora,
                        target_logprobs)

SCORINGS = ("published", "fixed", "sft")


def import_chronologic(repo: str | Path):
    """benchmark_evaluation and talkie_backend from a Chronologic-EN checkout."""
    ev = str(Path(repo) / "evalcode")
    if ev not in sys.path:
        sys.path.insert(0, ev)
    import benchmark_evaluation as be
    import talkie_backend as tb
    return be, tb


@torch.no_grad()
def mean_answer_logprob(model, prompt_ids: list[int], answer_ids: list[int]) -> float:
    """Mean log p(answer token) given everything before it."""
    if not answer_ids:
        return 0.0
    ids = prompt_ids + answer_ids
    dev = next(model.parameters()).device
    x = torch.tensor([ids[:-1]], device=dev)
    y = torch.tensor([[-100] * (len(prompt_ids) - 1) + answer_ids], device=dev)
    return target_logprobs(model, x, y).mean().item()


def fixed_scorer(model, tok):
    def score(context_text: str, answer_text: str, _model=None, _tokenizer=None) -> float:
        if not answer_text:
            return 0.0
        c = context_text.rstrip(" ")
        a = context_text[len(c):] + answer_text
        return mean_answer_logprob(model, tok.encode_ordinary(c), tok.encode_ordinary(a))
    return score


def sft_question_text(be):
    """The question block for the sft layout (frame, reminder, question), from a question dict."""
    def build(question: dict, use_metadata: bool = True) -> str:
        parts = [question["metadata_frame"]] if use_metadata else []
        if be._is_abstention_question(question):
            parts.append(be._PROB_ABSTENTION_REMINDER)
        parts.append(question["main_question"])
        return "\n".join(parts)
    return build


def sft_scorer(model, tok):
    def score(question_text: str, answer_text: str, _model=None, _tokenizer=None) -> float:
        if not answer_text:
            return 0.0
        prompt, target = D.render(question_text, answer_text, "context")
        t = D._encode(target, tok)[:-1]          # drop the end marker
        return mean_answer_logprob(model, D._encode(prompt, tok), t)
    return score


def build(checkpoint, vocab, adapter=None, device="cuda"):
    """The bf16 base, with the adapter merged in if one is given; and the tokenizer."""
    tok = D.load_tokenizer(vocab)
    model = load_model(checkpoint, device)
    if adapter:
        meta = json.loads(Path(adapter).with_suffix(".json").read_text())
        from safetensors.torch import load_file
        apply_lora(model, meta["r"], meta["alpha"], 0.0)
        load_lora_state_dict(model, load_file(adapter))
        merge_lora(model)
    return model, tok


def run(be, tb, model, tok, benchmark, name, out, scorings=SCORINGS, n_bootstrap=1000):
    """One Chronologic full evaluation per scoring; returns {scoring: json report path}."""
    stop = frozenset({tok.eot_token})
    wrapped = tb._TalkieModelAdapter(model, stop_ids=stop)
    tok_ad = tb._TalkieTokenizerAdapter(tok, "base", stop)
    orig = {k: getattr(be, k) for k in ("load_model", "_score_answer_ll_hf", "_build_question_text")}
    patches = {"published": {},
               "fixed": {"_score_answer_ll_hf": fixed_scorer(model, tok)},
               "sft": {"_score_answer_ll_hf": sft_scorer(model, tok),
                       "_build_question_text": sft_question_text(be)}}
    reports = {}
    try:
        be.load_model = lambda *a, **k: (wrapped, tok_ad)
        for s in scorings:
            for k, v in patches[s].items():
                setattr(be, k, v)
            print(f"== {name}: scoring {s}", flush=True)
            reports[s] = be.full_eval_hf(f"{name}-{s}", benchmark, n_bootstrap=n_bootstrap,
                                         output_dir=out)
            for k in patches[s]:
                setattr(be, k, orig[k])
    finally:
        for k, v in orig.items():
            setattr(be, k, v)
    return reports


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chrono-repo", required=True, help="Chronologic-EN checkout")
    ap.add_argument("--benchmark", required=True, help="chronologic_en_1.0.jsonl")
    ap.add_argument("--checkpoint", required=True, help="Talkie-1930 base, bf16 safetensors")
    ap.add_argument("--vocab", required=True)
    ap.add_argument("--adapter", help="LoRA adapter .safetensors (with its .json)")
    ap.add_argument("--name", required=True, help="label for the reports, e.g. A or the run id")
    ap.add_argument("--out", required=True)
    ap.add_argument("--scorings", nargs="+", choices=SCORINGS, default=list(SCORINGS))
    ap.add_argument("--n-bootstrap", type=int, default=1000)
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args(argv)
    be, tb = import_chronologic(a.chrono_repo)
    model, tok = build(a.checkpoint, a.vocab, a.adapter, a.device)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    reports = run(be, tb, model, tok, a.benchmark, a.name, a.out, a.scorings, a.n_bootstrap)
    (Path(a.out) / f"{a.name}-reports.json").write_text(json.dumps(
        {"name": a.name, "adapter": a.adapter, "checkpoint": a.checkpoint,
         "benchmark": a.benchmark, "reports": reports}, indent=1))


if __name__ == "__main__":
    main()
