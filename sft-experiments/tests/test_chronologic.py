"""Tests for sfttrain/chronologic.py on a tiny random Talkie with the real vocabulary. Need the
Chronologic-EN checkout (CHRONOLOGIC_REPO, default ~/Dropbox/python/Chronologic-EN) and its public
sample; skip otherwise.

    /Users/tunder/Dropbox/python/py310hf/bin/python3 -m pytest sft-experiments/tests/test_chronologic.py
"""
import json
import os
import sys
from pathlib import Path

import pytest
import torch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from sfttrain import chronologic as C     # noqa: E402
from sfttrain import data as D            # noqa: E402
from sfttrain import model_ext as M       # noqa: E402

REPO = Path(os.environ.get("CHRONOLOGIC_REPO", Path.home() / "Dropbox/python/Chronologic-EN"))
SAMPLE = REPO / "booksample/chronologic_en_1.0_sample.jsonl"


@pytest.fixture(scope="module")
def tok():
    try:
        from huggingface_hub import hf_hub_download
        path = hf_hub_download("talkie-lm/talkie-1930-13b-base", "vocab.txt", local_files_only=True)
    except Exception:
        pytest.skip("Talkie vocab.txt not in the local HF cache")
    return D.load_tokenizer(path)


@pytest.fixture(scope="module")
def chrono():
    if not SAMPLE.exists():
        pytest.skip(f"no Chronologic-EN checkout at {REPO}")
    return C.import_chronologic(REPO)


@pytest.fixture(scope="module")
def tiny():
    return M.tiny_model(seed=0)


def all_token_mean(model, tok, prompt, answer):
    """Reference: mean log p over every answer token, from the full logits."""
    p, a = tok.encode_ordinary(prompt), tok.encode_ordinary(answer)
    lp = torch.log_softmax(M.full_logits(model, torch.tensor([p + a]))[0], -1)
    return sum(lp[len(p) + i - 1, t].item() for i, t in enumerate(a)) / len(a)


CTX = "Some frame.\nQUESTION: Which wine?\nANSWER: "


def test_published_scoring_has_the_boundary_bug(chrono, tiny, tok):
    """Pins the bug the fixed scoring exists for: a one-token answer gets the sentinel 0.0,
    and a word-initial answer loses its first token."""
    be, tb = chrono
    stop = frozenset({tok.eot_token})
    W, T = tb._TalkieModelAdapter(tiny, stop), tb._TalkieTokenizerAdapter(tok, "base", stop)
    assert len(tok.encode_ordinary(" Burgundy")) == 1
    assert be._score_answer_ll_hf(CTX, "Burgundy", W, T) == 0.0
    pub = be._score_answer_ll_hf(CTX, "a dozen", W, T)
    assert pub == pytest.approx(all_token_mean(tiny, tok, CTX + "a", " dozen"), abs=1e-4)


@pytest.mark.parametrize("answer", ["Burgundy", "a dozen", "126 wine gallons", "insufficient information"])
def test_fixed_scoring_scores_every_answer_token(tiny, tok, answer):
    s = C.fixed_scorer(tiny, tok)(CTX, answer)
    assert s == pytest.approx(all_token_mean(tiny, tok, CTX.rstrip(" "), " " + answer), abs=1e-4)
    assert s != 0.0


def test_sft_layout_matches_training_tokens(chrono, tiny, tok):
    be, _ = chrono
    q = json.loads(SAMPLE.read_text().splitlines()[0])
    text = C.sft_question_text(be)(q)
    assert text.startswith(q["metadata_frame"]) and text.endswith(q["main_question"])
    assert (be._PROB_ABSTENTION_REMINDER in text) == be._is_abstention_question(q)
    a = q["answer_strings"][0]
    ex = D.make_example("k", text, a, tok, "context")
    p, t = ex.ids[:ex.n_prompt], ex.ids[ex.n_prompt:-1]     # answer tokens without the end marker
    assert ex.ids[-1] == tok.eot_token and ex.ids[0] == tok.eot_token
    assert tok.decode(p).endswith("\n\nAnswer:\n") and tok.decode(t) == a
    assert C.sft_scorer(tiny, tok)(text, a) == pytest.approx(C.mean_answer_logprob(tiny, p, t), abs=1e-6)


def test_run_writes_three_chronologic_reports_and_restores_the_module(chrono, tiny, tok, tmp_path):
    be, tb = chrono
    bench = tmp_path / "bench.jsonl"
    bench.write_text("\n".join(SAMPLE.read_text().splitlines()[:6]) + "\n")
    before = {k: getattr(be, k) for k in ("load_model", "_score_answer_ll_hf", "_build_question_text")}
    reps = C.run(be, tb, tiny, tok, str(bench), "toy", str(tmp_path / "out"), n_bootstrap=20)
    assert set(reps) == set(C.SCORINGS)
    assert {k: getattr(be, k) for k in before} == before
    lps = {}
    for s, path in reps.items():
        d = json.loads(Path(path).read_text())
        assert f"toy-{s}" in Path(path).name and d["metadata"]["n_questions"] == 6
        lps[s] = [x["model_logprobs"] for x in d["per_question_results"]]
    qs = [json.loads(l) for l in bench.read_text().splitlines()]
    assert [len(x) for x in lps["fixed"]] == [len(q["answer_strings"]) for q in qs]
    assert lps["published"] != lps["fixed"] != lps["sft"]
    assert all(v != 0.0 for row in lps["fixed"] + lps["sft"] for v in row)
    # the published report is Chronologic's own function, unpatched
    stop = frozenset({tok.eot_token})
    W, T = tb._TalkieModelAdapter(tiny, stop), tb._TalkieTokenizerAdapter(tok, "base", stop)
    q = qs[0]
    assert lps["published"][0] == pytest.approx(be.get_answer_lls_hf(q, W, T), abs=1e-5)
