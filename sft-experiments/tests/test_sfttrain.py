"""Tests for sfttrain (phase2-plan.md §8). CPU tests use a tiny random TalkieModel with the
real vocabulary size; the tokenizer is Talkie's real vocab.txt from the local HF cache (the
tests that need it skip if it is absent). GPU tests (10, 11) need CUDA and
SFTTRAIN_CHECKPOINT; they skip otherwise.

    /Users/tunder/Dropbox/python/py310hf/bin/python3 -m pytest sft-experiments/tests/test_sfttrain.py
"""

import json
import os
import re
import sys
from pathlib import Path

import pandas as pd
import pytest
import torch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from sfttrain import data as D            # noqa: E402
from sfttrain import model_ext as M       # noqa: E402
from sfttrain import score as SC          # noqa: E402
from sfttrain import subsets as S         # noqa: E402
from sfttrain import variants as V        # noqa: E402


# ----------------------------------------------------------------------------- fixtures

@pytest.fixture(scope="module")
def df():
    return D.load_instances()


@pytest.fixture(scope="module")
def tok():
    try:
        from huggingface_hub import hf_hub_download
        path = hf_hub_download("talkie-lm/talkie-1930-13b-base", "vocab.txt",
                               local_files_only=True)
    except Exception:
        pytest.skip("Talkie vocab.txt not in the local HF cache")
    return D.load_tokenizer(path)


@pytest.fixture
def tiny():
    return M.tiny_model(seed=0)


def rand_ids(n, T, seed=0):
    g = torch.Generator().manual_seed(seed)
    return torch.randint(0, 65535, (n, T), generator=g)


# ----------------------------------------------------------------------------- 1. parity

def test_full_forward_matches_talkie_last_position(tiny):
    ids = rand_ids(3, 17)
    ours = M.full_logits(tiny, ids)[:, -1]
    theirs = tiny(ids)
    torch.testing.assert_close(ours, theirs, rtol=0, atol=1e-6)


def test_causality(tiny):
    """Changing token k leaves every log-prob at positions before k unchanged."""
    ids = rand_ids(1, 30, seed=1)
    tgt = torch.roll(ids, -1, 1)
    tgt[:, -1] = -100
    a = M.target_logprobs(tiny, ids, tgt)
    ids2 = ids.clone()
    ids2[0, 20] = (ids2[0, 20] + 1) % 65535
    tgt2 = torch.roll(ids2, -1, 1)
    tgt2[:, -1] = -100
    b = M.target_logprobs(tiny, ids2, tgt2)
    torch.testing.assert_close(a[:19], b[:19], rtol=0, atol=0)
    assert not torch.allclose(a[20:], b[20:])


# ----------------------------------------------------------------------------- 2, 5. format and mask

def test_mask_covers_answer_and_terminator_only(tok, df):
    r = df[df.split == "train"].iloc[0]
    ex = D.make_example(r.spec_id, r.question_v1, r.answer, tok)
    b = D.collate([ex], tok.eot_token)
    labeled = b.targets[0][b.targets[0] != -100].tolist()
    assert labeled[-1] == tok.eot_token
    assert tok.decode(labeled[:-1]) == " " + r.answer
    first = int((b.targets[0] != -100).nonzero()[0])
    prompt = tok.decode(b.input_ids[0, :first + 1].tolist())
    assert prompt == "<|endoftext|>Question: " + r.question_v1 + "\n\nAnswer:"
    assert ex.ids[0] == tok.eot_token and ex.n_target == len(labeled)


def test_context_format(tok, df):
    """Model H's layout: the prompt ends in a newline, the answer alone is scored, and the split
    point tokenizes exactly as the whole text would, for every row."""
    r = df[df.split == "train"].iloc[0]
    ex = D.make_example(r.spec_id, r.question_v1, r.answer, tok, fmt="context")
    assert tok.decode(ex.ids[:ex.n_prompt]) == (
        "<|endoftext|>Context:\n\nQuestion:\n" + r.question_v1 + "\n\nAnswer:\n")
    assert tok.decode(ex.ids[ex.n_prompt:]) == r.answer + "<|endoftext|>"
    for _, r in df.iterrows():
        ex = D.make_example(r.spec_id, r.question_v1, r.answer, tok, fmt="context")
        whole = f"Context:\n\nQuestion:\n{r.question_v1}\n\nAnswer:\n{r.answer}"
        assert tok.encode_ordinary(whole) == ex.ids[1:-1], r.spec_id


def test_it_format(df):
    from huggingface_hub import hf_hub_download
    try:
        path = hf_hub_download("talkie-lm/talkie-1930-13b-it", "vocab.txt",
                               local_files_only=True)
    except Exception:
        pytest.skip("IT vocab not cached")
    it = D.load_tokenizer(path, style="it")
    ex = D.make_example("x", "What is a lamp?", "A light.", it, fmt="it")
    s = it.decode(ex.ids)
    assert s == "<|user|>What is a lamp?<|end|><|assistant|>A light.<|end|>"
    assert it.decode(ex.ids[ex.n_prompt:]) == "A light.<|end|>"


def test_special_token_text_is_ordinary(tok):
    ex = D.make_example("x", "Say <|endoftext|> please", "Here: <|endoftext|> done", tok)
    assert ex.ids.count(tok.eot_token) == 2          # only the real boundary and stop
    assert ex.ids[0] == tok.eot_token and ex.ids[-1] == tok.eot_token


def test_no_truncation(tok):
    with pytest.raises(ValueError):
        D.make_example("x", "q", "word " * 2000, tok)


def test_all_examples_fit(tok, df):
    ex = D.examples_from_frame(df, tok)
    assert max(len(e.ids) for e in ex) <= D.MAX_LEN


# ----------------------------------------------------------------------------- 3. no leakage

def test_padded_batch_equals_alone(tok, df, tiny):
    rows = df[df.split == "train"].sample(5, random_state=0)
    ex = D.examples_from_frame(rows, tok)
    fn = SC.talkie_logprob_fn(tiny)
    together = SC.score_examples(fn, ex, tok.eot_token, max_tokens=10**6)
    alone = pd.concat([SC.score_examples(fn, [e], tok.eot_token) for e in ex])
    m = together.merge(alone, on="key")
    assert len(m) == 5 and (m.n_tokens_x == m.n_tokens_y).all()
    assert (m.logprob_x - m.logprob_y).abs().max() < 1e-3


def test_padded_batch_bf16(tok, df):
    model = M.tiny_model(seed=0, dtype=torch.bfloat16)
    rows = df[df.split == "train"].sample(4, random_state=1)
    ex = D.examples_from_frame(rows, tok)
    fn = SC.talkie_logprob_fn(model)
    together = SC.score_examples(fn, ex, tok.eot_token, max_tokens=10**6).set_index("key")
    for e in ex:
        alone = SC.score_examples(fn, [e], tok.eot_token).set_index("key")
        rel = abs(together.logprob[e.key] - alone.logprob[e.key]) / abs(alone.logprob[e.key])
        assert rel < 2e-2


# ----------------------------------------------------------------------------- 4, 9. LoRA

def test_lora_identity_at_init_and_trainables(tiny):
    ids = rand_ids(2, 12)
    before = M.full_logits(tiny, ids)
    params = M.apply_lora(tiny, r=4, alpha=8, dropout=0.0)
    after = M.full_logits(tiny, ids)
    torch.testing.assert_close(before, after, rtol=0, atol=0)
    names = {n for n, p in tiny.named_parameters() if p.requires_grad}
    assert names and all(".lora_" in n for n in names)
    assert len(params) == 2 * 7 * len(tiny.blocks)
    opt = torch.optim.AdamW(params, lr=1e-2)
    assert sum(len(g["params"]) for g in opt.param_groups) == len(params)
    tgt = torch.roll(ids, -1, 1)
    (-M.target_logprobs(tiny, ids, tgt).mean()).backward()
    assert all(p.grad is None for n, p in tiny.named_parameters() if ".lora_" not in n)
    opt.step()
    assert not torch.allclose(M.full_logits(tiny, ids), before)


def test_grad_checkpoint_same_gradients():
    ids = rand_ids(2, 10)
    tgt = torch.roll(ids, -1, 1)
    grads = []
    for gc in (False, True):
        m = M.tiny_model(seed=3)
        torch.manual_seed(0)
        ps = M.apply_lora(m, r=4, alpha=8, dropout=0.0)
        with torch.no_grad():
            for p in ps:
                p.normal_(0, 0.02)
        (-M.target_logprobs(m, ids, tgt, grad_checkpoint=gc).sum()).backward()
        grads.append(torch.cat([p.grad.flatten() for p in ps]))
    torch.testing.assert_close(grads[0], grads[1])


def test_adapter_round_trip_and_merge(tmp_path):
    from safetensors.torch import load_file
    from sfttrain.train import save_adapter
    ids = rand_ids(2, 9)
    m = M.tiny_model(seed=1)
    torch.manual_seed(0)
    M.apply_lora(m, r=4, alpha=8, dropout=0.0)
    with torch.no_grad():
        for p in M.lora_parameters(m):
            p.normal_(0, 0.05)
    want = M.full_logits(m, ids)
    save_adapter(m, tmp_path / "a.safetensors", {"lora": {"r": 4, "alpha": 8}})
    m2 = M.tiny_model(seed=1)
    M.apply_lora(m2, r=4, alpha=8, dropout=0.0)
    M.load_lora_state_dict(m2, load_file(str(tmp_path / "a.safetensors")))
    torch.testing.assert_close(M.full_logits(m2, ids), want, rtol=0, atol=0)
    M.merge_lora(m2)
    assert not any(isinstance(x, M.LoRALinear) for x in m2.modules())
    torch.testing.assert_close(M.full_logits(m2, ids), want, rtol=1e-4, atol=1e-4)


def test_meta_loader_and_conversion(tmp_path):
    m = M.tiny_model(seed=2)
    ids = rand_ids(2, 11)
    torch.save({"model": {"_orig_mod." + k: v for k, v in m.state_dict().items()}},
               tmp_path / "t.ckpt")
    cfg = M.tiny_config()
    m2 = M.build_model(M.read_state_dict(tmp_path / "t.ckpt"), dtype=torch.float32,
                       config=cfg, max_seq_len=1024)
    torch.testing.assert_close(M.full_logits(m2, ids), M.full_logits(m, ids), rtol=0, atol=0)
    sha = M.convert_checkpoint(tmp_path / "t.ckpt", tmp_path / "t.safetensors")
    assert len(sha) == 64
    m3 = M.build_model(M.read_state_dict(tmp_path / "t.safetensors"), config=cfg,
                       max_seq_len=1024)
    ref = M.tiny_model(seed=2, dtype=torch.bfloat16)
    torch.testing.assert_close(M.full_logits(m3, ids), M.full_logits(ref, ids))


# ----------------------------------------------------------------------------- 6. subsets

def test_subsets(df):
    hold = set(df[df.holdout_class.isin(["joint", "sft_only"])].cell)
    prev = {s: set() for s in D.SET_COLUMNS}
    for q in S.CURVE_POINTS:
        got = {s: S.select(df, s, q) for s in D.SET_COLUMNS}
        assert len(got["restricted"]) == len(got["matched"])
        for s, rows in got.items():
            ids = set(rows.spec_id)
            assert prev[s] <= ids, f"{s} not nested at q={q}"
            prev[s] = ids
            assert (rows.split == "train").all()
            assert (rows[D.SET_COLUMNS[s]]).all()
        assert not set(got["restricted"].cell) & hold
        all_cells = set(df[df.in_sft_full].cell)
        assert set(got["full"].cell) == all_cells
        assert set(got["matched"].cell) == all_cells
        assert S.subset_hash(got["full"]) == S.subset_hash(S.select(df, "full", q))
    assert len(S.select(df, "full", 1)) == 8324 and len(S.select(df, "matched", 1)) == 6847


def test_dev_slice(df):
    dev = S.load_dev_slice()
    assert set(map(str, S.draw_dev_slice(df))) == dev           # reproducible
    d = df[df.spec_id.isin(dev)]
    assert (d.split == "train").all()
    assert 0.04 < len(d) / df.in_sft_full.sum() < 0.06
    others = df[(df.split == "train") & ~df.spec_id.isin(dev)]
    assert not set(d.author_group) & set(others.author_group)   # whole author groups


# ----------------------------------------------------------------------------- 7. date variants

def _mask_dates(s: str) -> str:
    s = V.FIRST_DECADE.sub("D", s)
    s = re.sub(r"(?i)\b(an? |the )?(middle of the nineteenth century|"
               r"(mid|late|early)[- ](nineteenth|twentieth)[- ]century)", "C", s)
    s = re.sub(r"(?i)\bthe \d{4}s\b", "D", s)
    return re.sub(r"\d{4}s?", "D", s)


@pytest.fixture(scope="module")
def variants(df):
    return V.build(df)


def test_variants_change_only_the_date(variants):
    var, _ = variants
    true = var[var.variant == "true"].set_index("spec_id").question
    for r in var[~var.variant.isin(["true", "undated"])].itertuples():
        assert _mask_dates(r.question) == _mask_dates(true[r.spec_id]), r.spec_id
        assert r.question != true[r.spec_id]


def test_variant_years_land_in_target_period(variants):
    var, _ = variants
    true = var[var.variant == "true"].set_index("spec_id")
    for r in var[var.shift_kind.isin(["year", "decade"])].itertuples():
        i, j = V.PERIODS.index(r.actual_period), V.PERIODS.index(r.supplied_period)
        old = int(re.search(r"\d{4}", r.mention_date).group())
        assert str(old + 20 * (j - i)) in r.question
        if r.date_phrasing == "around":
            assert "around" in r.question.lower()
        if r.date_phrasing == "decade":
            assert re.search(rf"{old + 20 * (j - i)}s", r.question)


def test_every_eval_row_accounted_for(df, variants):
    var, sk = variants
    ev = set(df[df.split == "eval"].spec_id)
    varied, skipped = set(var.spec_id), set(sk.spec_id)
    assert varied | skipped == ev and not varied & skipped
    assert (sk.reason != "").all()
    assert (var.groupby("spec_id").variant.apply(lambda v: (v == "true").sum()) == 1).all()


def test_frozen_variants_match_builder(variants):
    if not V.OUT.exists():
        pytest.skip("variants file not built")
    frozen = pd.read_parquet(V.OUT)
    var, _ = variants
    pd.testing.assert_frame_equal(frozen.reset_index(drop=True), var.reset_index(drop=True))


# ----------------------------------------------------------------------------- scoring

def test_deltas_and_summary():
    s = pd.DataFrame({"key": ["a/true", "a/p1", "b/true", "b/p1"], "spec_id": list("aabb"),
                      "variant": ["true", "p1", "true", "p1"], "logprob": [-10., -12., -5., -4.],
                      "n_tokens": [4, 4, 2, 2], "n_chars": [20, 20, 10, 10],
                      "supplied_period": ["x"] * 4, "actual_period": ["y"] * 4,
                      "shift_kind": ["true", "year"] * 2})
    d = SC.deltas(s).set_index("spec_id")
    assert d.delta["a"] == 2 and d.delta["b"] == -1
    summ = SC.summarize(s[s.variant == "true"]).iloc[0]
    assert summ.nll_per_token == pytest.approx(15 / 6) and summ.nll_per_char == pytest.approx(0.5)


@pytest.mark.parametrize("fmt", ["plain", "context"])
def test_dev_scoring_matches_pilot_evaluation(tmp_path, tok, df, tiny, monkeypatch, fmt):
    """`score --on dev` (the untouched base) and train.evaluate under --pilot must score the
    same rows and variants, with the same results, so before and after can be paired, in
    either layout."""
    from sfttrain.train import eval_rows, evaluate
    monkeypatch.setattr(M, "load_model", lambda *a, **k: tiny)
    monkeypatch.setattr(D, "load_tokenizer", lambda *a, **k: tok)
    SC.main(["--model", "talkie-1930-13b-base", "--on", "dev", "--checkpoint", "tiny",
             "--vocab", "x", "--variants", "absent.parquet", "--device", "cpu",
             "--format", fmt, "--out", str(tmp_path / "cli")])
    assert json.loads((tmp_path / "cli" / "summary.json").read_text())["format"] == fmt
    cfg = _cfg(tmp_path, pilot=True, format=fmt)
    rows = eval_rows(df, cfg)
    evaluate(tiny, tok, cfg, rows, tmp_path / "pilot", "cpu", df, log=lambda *_: None)
    e1 = pd.read_parquet(tmp_path / "cli" / "e1_scores.parquet")
    assert set(e1.key) == set(rows.spec_id) == S.load_dev_slice()
    for f in ("e1_scores.parquet", "e2_scores.parquet"):
        a, b = (pd.read_parquet(tmp_path / d / f) for d in ("cli", "pilot"))
        assert len(a) > 0
        pd.testing.assert_frame_equal(a, b)


@pytest.fixture
def token_runs(tmp_path, tok, df, monkeypatch):
    """A base and two adapters scored as the first pilot was (no token files), on a few dev rows."""
    from sfttrain import rescore as RS
    from sfttrain.train import evaluate, save_adapter
    ids = sorted(df[df.spec_id.isin(S.load_dev_slice()) & df.date_phrasing.notna()].spec_id)[:12]
    monkeypatch.setattr(S, "load_dev_slice", lambda: set(ids))
    monkeypatch.setattr(D, "load_tokenizer", lambda *a, **k: tok)
    monkeypatch.setattr(RS, "load_model", lambda *a, **k: M.tiny_model(seed=0))
    cfg = _cfg(tmp_path, pilot=True)
    rows = df[df.spec_id.isin(ids)]
    quiet = dict(log=lambda *_: None)
    base, run = tmp_path / "base", tmp_path / "pilot-x"
    evaluate(M.tiny_model(seed=0), tok, cfg, rows, base, "cpu", df, **quiet)
    m = M.tiny_model(seed=0)
    M.apply_lora(m, **cfg["lora"])
    for e in (1, 2):
        torch.manual_seed(e)
        with torch.no_grad():
            for p in M.lora_parameters(m):
                p.normal_(0, 0.02)
        save_adapter(m, run / "ckpt" / f"epoch{e}.safetensors", cfg)
        evaluate(m, tok, cfg, rows, run / "eval" / f"epoch{e}", "cpu", df, **quiet)
    (run / "manifest.json").write_text('{"eval_on": "dev_slice"}')
    outs = [base, run / "eval/epoch1", run / "eval/epoch2"]
    args = ["--checkpoint", "x", "--device", "cpu", "--base-out", str(base), str(run)]
    return outs, args, rows


def test_tokens_sum_to_scores(token_runs, tok, df):
    outs, _, rows = token_runs
    ans = rows.set_index("spec_id").answer
    for out in outs:
        for w in ("e1", "e2"):
            t = pd.read_parquet(out / f"{w}_tokens.parquet")
            s = pd.read_parquet(out / f"{w}_scores.parquet").set_index("key")
            g = t.assign(key=t.key.astype(str)).groupby("key")
            assert set(g.groups) == set(s.index)
            pd.testing.assert_series_equal(g.logprob.sum().astype(float), s.logprob.loc[list(g.groups)],
                                           check_names=False, check_exact=False, atol=1e-3)
            assert (g.size() == s.n_tokens.loc[list(g.groups)]).all()
            for k, x in g:
                assert list(x.pos) == list(range(len(x))) and x.token_id.iloc[-1] == tok.eot_token
                assert tok.decode(list(x.token_id[:-1])) == " " + ans[k.split("/")[0]]


def test_rescore_reproduces_training_time_tokens(token_runs, capsys):
    from sfttrain import rescore as RS
    outs, args, _ = token_runs
    files = [o / f"{w}_tokens.parquet" for o in outs for w in ("e1", "e2")]
    want = [pd.read_parquet(f) for f in files]
    scores = [(o / "e1_scores.parquet").read_bytes() for o in outs]
    for f in files:
        f.unlink()
    assert RS.main(args) == 0
    for f, w in zip(files, want):
        pd.testing.assert_frame_equal(pd.read_parquet(f), w, atol=1e-5, check_exact=False)
    assert scores == [(o / "e1_scores.parquet").read_bytes() for o in outs]
    assert RS.main(args) == 0 and "to score: 0 adapters" in capsys.readouterr().out
    # a score on file that the model does not reproduce: nothing written, and the job fails
    s = pd.read_parquet(outs[2] / "e1_scores.parquet")
    s.loc[0, "logprob"] += 5
    s.to_parquet(outs[2] / "e1_scores.parquet")
    files[4].unlink()
    files[5].unlink()
    assert RS.main(args) == 1 and not files[4].exists() and not files[5].exists()


def test_token_analysis_finds_planted_gains(token_runs, df):
    """Give the 'tuned' model a known gain on the end marker, the opening and dated questions."""
    sys.path.insert(0, str(HERE / "analysis"))
    import token_gains as TG
    base, d, _ = token_runs[0]
    for w in ("e1", "e2"):
        t = pd.read_parquet(base / f"{w}_tokens.parquet")
        end = t.pos == t.groupby("key", observed=True).pos.transform("max")
        t["logprob"] += 6.0 * end + 0.5 * ((t.pos < 4) & ~end)
        if w == "e2":                        # wrong dates cost 0.1 more on body tokens only
            t["logprob"] -= 0.1 * (t.key.astype(str).str.contains("/p") & (t.pos >= 4) & ~end)
        t.to_parquet(d / f"{w}_tokens.parquet")
    author = df.set_index("spec_id").author_group
    m, a = TG.report(d, base, 4, author)
    g = TG.gains(m, ("part", TG.PARTS)).set_index("part")
    assert g["gain/answer"].tolist() == pytest.approx([2.0, 0.0, 6.0], abs=1e-3)
    assert g.share.sum() == pytest.approx(1)
    extra = (a.date - a.date_base).groupby(a.part).mean()
    assert extra[TG.PARTS].tolist() == pytest.approx([0, 0.1, 0], abs=1e-3)


def test_eval_scoring_rows_unchanged(df):
    rows, var = SC.scoring_rows("eval", df, V.OUT)
    assert (rows.split == "eval").all() and len(rows) == (df.split == "eval").sum()
    assert len(var) == len(pd.read_parquet(V.OUT))


# ----------------------------------------------------------------------------- 8. resume

def _cfg(tmp, **kw):
    from sfttrain.train import load_config
    base = dict(set="full", q=0.125, seed=7, epochs=1, batch_size=4, micro_batch_size=2,
                lora={"r": 4, "alpha": 8, "dropout": 0.1}, lr=1e-2, out_root=str(tmp),
                device="cpu", eval_every_epoch=False)
    return load_config(None, **{**base, **kw})


def test_adapter_records_its_layout_and_run_tag(tmp_path, tok):
    """Scoring an adapter later uses the layout it was trained in; tagged runs are named."""
    from sfttrain.train import load_config, run_id, save_adapter
    m = M.tiny_model(seed=0)
    cfg = _cfg(tmp_path, format="context", tag="H")
    M.apply_lora(m, **cfg["lora"])
    save_adapter(m, tmp_path / "a.safetensors", cfg)
    assert json.loads((tmp_path / "a.json").read_text())["format"] == "context"
    assert run_id(cfg).startswith("H-full-q0.125-s7-")
    h = load_config(str(D.HERE / "configs/sft_lora_h.yaml"))
    assert (h["format"], h["lr"], h["epochs"], h["tag"]) == ("context", 2e-4, 1, "H")
    old = _cfg(tmp_path)
    assert "tag" not in old and run_id(old).startswith("full-")


def test_resume_is_bit_for_bit(tmp_path, tok, df):
    from sfttrain.train import train
    small = df  # selection happens inside train()
    a = train(_cfg(tmp_path / "a", stop_after_steps=6), model=M.tiny_model(seed=5),
              tok=tok, df=small, log=lambda *_: None)
    train(_cfg(tmp_path / "b", stop_after_steps=3), model=M.tiny_model(seed=5),
          tok=tok, df=small, log=lambda *_: None)
    b = train(_cfg(tmp_path / "b", stop_after_steps=6), model=M.tiny_model(seed=5),
              tok=tok, df=small, log=lambda *_: None)
    assert a.name == b.name
    sa = torch.load(a / "state.pt", weights_only=False)
    sb = torch.load(b / "state.pt", weights_only=False)
    assert sa["step"] == sb["step"] == 6
    for k in sa["adapter"]:
        assert torch.equal(sa["adapter"][k], sb["adapter"][k]), k
    log_a = (a / "train_log.jsonl").read_text().splitlines()
    log_b = (b / "train_log.jsonl").read_text().splitlines()
    loss = lambda lines: [round(__import__("json").loads(x)["loss"], 6) for x in lines]
    assert loss(log_a) == loss(log_b)


def test_interrupted_evaluation_is_redone(tmp_path, tok, df):
    """Killed after the epoch checkpoint but before its evaluation finished."""
    from sfttrain.train import train
    sub = df.copy()
    sub["in_sft_full"] = sub.spec_id.isin(set(S.select(df, "full", 0.125).spec_id[:8]))
    ev = set(sub[sub.split == "eval"].spec_id[:3])
    sub = sub[(sub.split == "train") | sub.spec_id.isin(ev)]
    cfg = _cfg(tmp_path, q=1.0, eval_every_epoch=True, eval_e2=False)
    kw = dict(tok=tok, df=sub, log=lambda *_: None)
    rd = train(cfg, model=M.tiny_model(seed=6), **kw)
    summ = rd / "eval" / "epoch1" / "summary.json"
    want = summ.read_text()
    summ.unlink()
    train(cfg, model=M.tiny_model(seed=6), **kw)
    assert summ.read_text() == want


def test_loss_falls(tmp_path, tok, df):
    """A few steps over the same 8 examples, many epochs: the loss must drop."""
    import json
    from sfttrain.train import train
    sub = df.copy()
    keep = set(S.select(df, "full", 0.125).spec_id[:8])
    sub["in_sft_full"] = sub.spec_id.isin(keep)
    cfg = _cfg(tmp_path, stop_after_steps=None, set="full", q=1.0, epochs=8,
               batch_size=8, micro_batch_size=4, lr=3e-2, warmup_frac=0.0)
    cfg["lora"]["dropout"] = 0.0
    rd = train(cfg, model=M.tiny_model(seed=6), tok=tok, df=sub, log=lambda *_: None)
    losses = [json.loads(x)["loss"] for x in (rd / "train_log.jsonl").read_text().splitlines()]
    assert len(losses) == 8 and losses[-1] < losses[0] - 0.2
    assert all(b <= a + 1e-3 for a, b in zip(losses, losses[1:]))
    assert (rd / "ckpt" / "epoch8.safetensors").exists()
    man = json.loads((rd / "manifest.json").read_text())
    assert man["n_train"] == 8 and len(man["train_spec_ids"]) == 8


# ----------------------------------------------------------------------------- structured data

@pytest.fixture(scope="module")
def sdf():
    path = D.DATASETS["structured"][0]
    if not path.exists():
        pytest.skip(f"{path} not built (structured-sft/assemble.py)")
    return D.load_instances(path)


def test_structured_rows_match_instances(df, sdf):
    """The structured file has instances.parquet's rows, splits, sets and answers."""
    cols = ["spec_id", "split", "in_sft_full", "answer", "author_group", "period"]
    pd.testing.assert_frame_equal(df[cols].reset_index(drop=True), sdf[cols].reset_index(drop=True))


def test_structured_format(tok, sdf):
    """Every training and scoring question splits where the whole text would tokenize, and
    a question with an empty Context is the same token sequence as Model H's layout."""
    for _, r in sdf.iterrows():
        for col in ("question_structured", "question_full"):
            ex = D.make_example(r.spec_id, r[col], r.answer, tok, fmt="structured")
            assert tok.encode_ordinary(f"{r[col]}\n\nAnswer:\n{r.answer}") == ex.ids[1:-1], r.spec_id
    r = sdf[sdf.question_structured.str.startswith("Context:\n\n")].iloc[0]
    a = D.make_example("x", r.question_structured, r.answer, tok, fmt="structured")
    b = D.make_example("x", r.question_core, r.answer, tok, fmt="context")
    assert a.ids == b.ids and a.n_prompt == b.n_prompt
    with pytest.raises(ValueError):
        D.make_example("x", r.question_core, r.answer, tok, fmt="structured")


def test_structured_variants_change_only_the_date(sdf):
    from sfttrain import structured_variants as SV
    rows = sdf[sdf.spec_id.isin(S.load_dev_slice())]
    v = SV.build(rows)
    assert (v.groupby("spec_id").size() == 6).all() and set(v.spec_id) == set(rows.spec_id)
    true = v[v.variant == "true"].set_index("spec_id").question
    for r in v[v.shift_kind == "year"].itertuples():
        y = int(re.search(r"^Date: (\d{4})$", r.question, re.M).group(1))
        lo, hi = map(int, r.supplied_period.split("-"))
        assert lo <= y <= hi
        assert re.sub(r"Date: \d{4}", "", r.question) == re.sub(r"Date: \d{4}", "", true[r.spec_id])
    for r in v[v.variant == "undated"].itertuples():
        assert "Date:" not in r.question and r.question.startswith("Context:\n")
        assert re.sub(r"Date: \d{4}\n", "", true[r.spec_id]) == r.question


@pytest.fixture(scope="module")
def s3df():
    path = D.DATASETS["structured_v3"][0]
    if not path.exists():
        pytest.skip(f"{path} not built (structured-sft/assemble.py --version v3)")
    return D.load_instances(path)


def test_structured_v3_loads_with_abstention_rows(s3df):
    """v3 passes load_instances' invariants; abstention rows are flagged and never verbatim."""
    ab = s3df[s3df.is_abstention]
    assert len(ab) == 260 and (ab.provenance == "refusal").all()
    assert not s3df[~s3df.is_abstention].provenance.eq("refusal").any()
    dev = s3df[S.dev_mask(s3df)]
    assert dev.is_abstention.sum() == 10 and (dev.split == "train").all()


def test_v3_datasets_use_the_v3_grid(df, s3df):
    """v3 data selects on the v3 holdout columns and cells; everything else stays on v1."""
    assert df.attrs["grid"] == "v1" and s3df.attrs["grid"] == "v3"
    assert D.load_instances(D.DATASETS["structured"][0]).attrs["grid"] == "v1"
    assert (s3df.in_sft_restricted == s3df.in_sft_restricted_v3.fillna(False).astype(bool)).all()
    assert (s3df.in_sft_matched == s3df.in_sft_matched_v3.fillna(False).astype(bool)).all()
    assert (s3df.holdout_class == s3df.holdout_class_v3).all()
    assert (s3df.cell == s3df.grid_genre_v3.fillna(D.UNASSIGNED) + " | " + s3df.period_v3).all()
    held = s3df.holdout_class_v3.isin(["joint", "sft_only"])
    for q in S.CURVE_POINTS:
        r, m = S.select(s3df, "restricted", q), S.select(s3df, "matched", q)
        assert not r.spec_id.isin(s3df[held].spec_id).any()
        assert len(r) == len(m) and (r.split == "train").all()
    # rows whose v1 and v3 grids disagree really do move
    assert (s3df.in_sft_restricted != s3df.in_sft_restricted_v1).any()


def test_structured_v3_variants_skip_abstention_and_undated(s3df):
    from sfttrain import structured_variants as SV
    rows = s3df[s3df.split == "eval"]
    v = SV.build(rows)
    dated = rows[~rows.is_abstention & rows.question_full.str.contains(r"(?m)^Date: ", regex=True)]
    assert set(v.spec_id) == set(dated.spec_id)
    assert (v.groupby("spec_id").size() == 6).all()
    assert (v.loc[v.variant == "true", "actual_period"].values
            == dated.set_index("spec_id").loc[v.loc[v.variant == "true", "spec_id"], "period_v3"].values).all()


def test_structured_dev_scoring_matches_pilot_evaluation(tmp_path, tok, sdf, tiny, monkeypatch):
    """`score --on dev --data structured` and a `data: structured` pilot evaluation score the
    same rows and variants identically, so the untouched base pairs with the runs."""
    from sfttrain.train import eval_rows, evaluate
    monkeypatch.setattr(M, "load_model", lambda *a, **k: tiny)
    monkeypatch.setattr(D, "load_tokenizer", lambda *a, **k: tok)
    SC.main(["--model", "talkie-1930-13b-base", "--on", "dev", "--data", "structured",
             "--checkpoint", "tiny", "--vocab", "x", "--device", "cpu",
             "--out", str(tmp_path / "cli")])
    summ = json.loads((tmp_path / "cli" / "summary.json").read_text())
    assert summ["format"] == "structured" and summ["data"] == "structured"
    cfg = _cfg(tmp_path, pilot=True, data="structured", format="structured")
    rows = eval_rows(sdf, cfg)
    evaluate(tiny, tok, cfg, rows, tmp_path / "pilot", "cpu", sdf, log=lambda *_: None)
    for f in ("e1_scores.parquet", "e2_scores.parquet"):
        a, b = (pd.read_parquet(tmp_path / d / f) for d in ("cli", "pilot"))
        assert len(a) > 0
        pd.testing.assert_frame_equal(a, b)
    assert len(pd.read_parquet(tmp_path / "cli" / "e2_scores.parquet")) == 6 * len(rows)


def test_structured_run_trains_on_sampled_context(tmp_path, tok, sdf):
    """A `data: structured` run trains on question_structured, records its data, and keeps a
    naturalistic run's id unchanged when the key is absent."""
    from sfttrain.train import run_id, train
    cfg = _cfg(tmp_path, data="structured", format="structured", stop_after_steps=2, pilot=True)
    rd = train(cfg, model=M.tiny_model(seed=1), tok=tok, df=sdf, log=lambda *_: None)
    man = json.loads((rd / "manifest.json").read_text())
    assert man["data"] == "structured" and man["instances_path"].endswith("structured_instances.parquet")
    assert not set(man["train_spec_ids"]) & S.load_dev_slice()
    with pytest.raises(ValueError):
        train(_cfg(tmp_path, data="structured", format="context"), model=M.tiny_model(seed=1),
              tok=tok, df=sdf, log=lambda *_: None)
    assert run_id(_cfg(tmp_path)) == run_id(_cfg(tmp_path, **{}))
    assert "data" not in _cfg(tmp_path)


# ----------------------------------------------------------------------------- GPU (10, 11)

GPU = pytest.mark.skipif(not (torch.cuda.is_available() and os.environ.get("SFTTRAIN_CHECKPOINT")),
                         reason="needs CUDA and SFTTRAIN_CHECKPOINT")


@GPU
def test_real_conversion_parity():
    """11: the bf16 safetensors gives Talkie's own logits (SFTTRAIN_REFERENCE = final.ckpt)."""
    from talkie.model import load_checkpoint
    ref_path = os.environ.get("SFTTRAIN_REFERENCE")
    if not ref_path:
        pytest.skip("SFTTRAIN_REFERENCE not set")
    ids = rand_ids(2, 64)
    ours = M.load_model(os.environ["SFTTRAIN_CHECKPOINT"], "cuda")
    a = M.full_logits(ours, ids.cuda())[:, -1]
    del ours
    theirs = load_checkpoint(ref_path, torch.device("cuda"))
    b = theirs(ids.cuda())
    torch.testing.assert_close(a, b, rtol=0, atol=0)


@GPU
def test_real_smoke_run(tmp_path, tok):
    """10: 20 steps on the real model with 64 examples; loss falls, E1 runs."""
    import json
    from sfttrain.train import load_config, train
    df = D.load_instances()
    sub = df.copy()
    keep = set(S.select(df, "full", 0.125).spec_id[:64])
    sub["in_sft_full"] = sub.spec_id.isin(keep)
    cfg = load_config(None, set="full", q=1.0, seed=0, epochs=10, batch_size=32,
                      micro_batch_size=8, out_root=str(tmp_path),
                      checkpoint=os.environ["SFTTRAIN_CHECKPOINT"], eval_every_epoch=False)
    rd = train(cfg, tok=tok, df=sub)
    losses = [json.loads(x)["loss"] for x in (rd / "train_log.jsonl").read_text().splitlines()]
    assert len(losses) == 20 and losses[-1] < losses[0]
    print("peak memory GB", torch.cuda.max_memory_allocated() / 1e9)
