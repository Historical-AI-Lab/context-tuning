"""Tests for full fine-tuning (phase2-plan.md §8, test 13 and the tiny-model checks). Each run
is a real torchrun launch: several CPU processes on the tiny model, or, where CUDA and
SFTTRAIN_REFERENCE (final.ckpt) are present, real GPUs on the real model.

This file is also the program those launches run: `test_fsdp.py <job.json>`.
"""

import json
import os
import subprocess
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
from sfttrain import train as T           # noqa: E402

N_TRAIN, N_EVAL, SEED = 9, 5, 6
# 9 examples in steps of 4 leave a last step with one example, so with 2 or 3 processes some
# have nothing to do; the 1-row gains are also fewer than the processes


def small_df():
    df = D.load_instances()
    keep = set(S.select(df, "full", 0.125).spec_id[:N_TRAIN])
    df["in_sft_full"] = df.spec_id.isin(keep)
    ev = set(df[df.split == "eval"].spec_id[:N_EVAL])
    return df[df.spec_id.isin(keep | ev)]


def make_cfg(out, **kw):
    from sfttrain.train_fsdp import DEFAULTS
    base = dict(set="full", q=1.0, seed=7, epochs=2, batch_size=4, micro_batch_size=2, lr=3e-3,
                compute_dtype="float32", device="cpu", out_root=str(out), eval_e2=False,
                eval_max_tokens=600)
    return T.load_config(None, DEFAULTS, **{**base, **kw})


def worker(job_path):
    from sfttrain import train_fsdp as F
    job = json.loads(Path(job_path).read_text())
    real = job.get("real")
    F.init_processes(None if real else "cpu")
    df = small_df() if not real else None
    for kw in job["runs"]:
        if real:
            df = D.load_instances()
            keep = set(S.select(df, "full", 0.125).spec_id[:64])
            df["in_sft_full"] = df.spec_id.isin(keep)
            ev = set(df[df.split == "eval"].spec_id[:32])
            df = df[df.spec_id.isin(keep | ev)]
            F.train(T.load_config(None, F.DEFAULTS, **kw), df=df)
        else:
            m = M.tiny_model(seed=SEED)
            F.train(make_cfg(**kw), state_dict=m.state_dict(), config=M.tiny_config(), df=df,
                    tok=D.load_tokenizer(job["vocab"]))
    torch.distributed.destroy_process_group()


def launch(tmp, n, runs, **job):
    p = tmp / f"job{len(list(tmp.glob('job*.json')))}.json"
    p.write_text(json.dumps({"runs": runs, **job}))
    r = subprocess.run([sys.executable, "-m", "torch.distributed.run", "--nproc-per-node", str(n),
                        "--rdzv-backend=c10d", "--rdzv-endpoint=127.0.0.1:0",
                        "--local-addr=127.0.0.1", __file__, str(p)],
                       capture_output=True, text=True,
                       env={**os.environ, "OMP_NUM_THREADS": "1"}, timeout=1500)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-6000:]
    return r.stdout


def run_dir(out):
    (d,) = Path(out).glob("ft-*")
    return d


def losses(d):
    return [json.loads(x)["loss"] for x in (d / "train_log.jsonl").read_text().splitlines()]


def state(d, tmp):
    from torch.distributed.checkpoint.format_utils import dcp_to_torch_save
    f = tmp / f"{d.parent.name}-full.pt"
    dcp_to_torch_save(str(d / "state"), str(f))
    return torch.load(f, weights_only=False)


def flat(x, prefix=""):
    if isinstance(x, dict):
        return {k: v for a, b in x.items() for k, v in flat(b, f"{prefix}/{a}").items()}
    return {prefix: x}


@pytest.fixture(scope="module")
def vocab():
    try:
        from huggingface_hub import hf_hub_download
        return hf_hub_download("talkie-lm/talkie-1930-13b-base", "vocab.txt",
                               local_files_only=True)
    except Exception:
        w = os.environ.get("WEIGHTS")
        if w and (Path(w) / "vocab.txt").exists():
            return str(Path(w) / "vocab.txt")
        pytest.skip("Talkie vocab.txt not found")


def reference(vocab, steps):
    """The same training written plainly: one process, no FSDP, no trainer code."""
    cfg = make_cfg("unused")
    tok, df = D.load_tokenizer(vocab), small_df()
    ex = D.examples_from_frame(T.training_rows(df, cfg), tok)
    m = M.tiny_model(seed=SEED)
    ps = list(m.parameters())
    opt = torch.optim.AdamW([{"params": [p for p in ps if p.ndim >= 2], "weight_decay": 0.1},
                             {"params": [p for p in ps if p.ndim < 2], "weight_decay": 0.0}],
                            lr=cfg["lr"], betas=(0.9, 0.95))
    plan = [s for e in range(2) for s in D.step_batches(ex, 4, 2, cfg["seed"], e)]
    f, out = T.lr_lambda(len(plan), 0.05), []
    for i, micro in enumerate(plan[:steps]):
        for g in opt.param_groups:
            g["lr"] = cfg["lr"] * f(i)
        n = sum(e.n_target for mb in micro for e in mb)
        opt.zero_grad()
        tot = 0.0
        for mb in micro:
            b = D.collate(mb, tok.eot_token)
            loss = -M.target_logprobs(m, b.input_ids, b.targets).sum() / n
            loss.backward()
            tot += float(loss.detach())
        torch.nn.utils.clip_grad_norm_(ps, 1.0)
        opt.step()
        out.append(tot)
    return m, out


def test_dealing_out_micro_batches():
    from sfttrain.train_fsdp import my_micro_batches
    for n_micro in range(1, 9):
        micro = [[f"{i}a", f"{i}b"] for i in range(n_micro)]
        for n in range(1, 9):
            got = [my_micro_batches(micro, r, n) for r in range(n)]
            assert len({len(g) for g in got}) == 1                       # lockstep
            real = [mb for g in got for mb, counts in g if counts]
            assert sorted(real) == micro                                 # each exactly once


@pytest.mark.parametrize("n", [1, 2, 3])
def test_sharded_training_equals_plain_training(tmp_path, vocab, n):
    """Losses and weights after every kind of step, for 1, 2 and 3 processes."""
    launch(tmp_path, n, [dict(out=str(tmp_path / "a"), stop_after_steps=6)], vocab=vocab)
    d = run_dir(tmp_path / "a")
    m, want = reference(vocab, 6)
    assert losses(d) == pytest.approx(want, rel=1e-5)
    assert want[-1] < want[0]
    got = state(d, tmp_path)["model"]
    start = dict(M.tiny_model(seed=SEED).named_parameters())
    off = total = 0
    for k, p in m.named_parameters():
        g = got["model." + k]
        assert g.dtype == torch.float32
        gap = (g - p.detach()).abs()
        assert gap.max() < 1e-3, k
        off, total = off + int((gap > 2e-5).sum()), total + gap.numel()
        assert not torch.equal(g, start[k]), f"{k} never trained"
    # Averaging over 3 processes rounds (x3, then /3), and Adam magnifies that where a gradient
    # is almost zero: 24 of 8.5M weights. The plain loop with the same x3, /3 differs in the
    # same 24 (checked 2026-12-22). Powers of two divide exactly, so there none may differ.
    assert off <= (total * 1e-5 if n == 3 else 0)


def test_resume_is_bit_for_bit(tmp_path, vocab):
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    kw = dict(compute_dtype="bfloat16", eval_every_epoch=False)
    launch(tmp_path, 2, [dict(out=a, stop_after_steps=5, **kw),
                         dict(out=b, stop_after_steps=2, **kw)], vocab=vocab)
    out = launch(tmp_path, 2, [dict(out=b, stop_after_steps=5, **kw)], vocab=vocab)
    assert "resumed" in out and "at step 2" in out
    assert losses(run_dir(a)) == losses(run_dir(b))
    sa, sb = (flat(state(run_dir(x), tmp_path)) for x in (a, b))
    assert sa.keys() == sb.keys() and any("exp_avg" in k for k in sa)
    for k, v in sa.items():
        assert torch.equal(v, sb[k]) if torch.is_tensor(v) else v == sb[k], k


def test_save_evaluate_and_redo(tmp_path, vocab):
    """The saved bf16 file, loaded alone, scores as the sharded model did in training; a lost
    last evaluation is redone from that file; a finished run does nothing."""
    out = str(tmp_path / "a")
    kw = dict(out=out, compute_dtype="bfloat16", save_models="all", save_state=False)
    launch(tmp_path, 2, [kw], vocab=vocab)
    d = run_dir(out)
    assert not (d / "state").exists() and not (d / "state.json").exists()
    assert json.loads((d / "manifest.json").read_text())["world_size"] == 2
    tok, df = D.load_tokenizer(vocab), small_df()
    ex = D.examples_from_frame(df[df.split == "eval"], tok)
    for e in (1, 2):
        m = M.build_model(M.read_state_dict(d / "ckpt" / f"epoch{e}.safetensors"),
                          config=M.tiny_config(), max_seq_len=1024)
        t = []
        alone = SC.score_examples(SC.talkie_logprob_fn(m), ex, tok.eot_token, max_tokens=600,
                                  tokens=t)
        got = pd.read_parquet(d / "eval" / f"epoch{e}" / "e1_scores.parquet")
        assert list(got.key) == list(alone.key) and len(got) == N_EVAL
        assert list(got.n_tokens) == list(alone.n_tokens)
        assert got.logprob.to_numpy() == pytest.approx(alone.logprob.to_numpy(), rel=1e-4)
        toks, want = pd.read_parquet(d / "eval" / f"epoch{e}" / "e1_tokens.parquet"), SC.token_frame(t)
        assert list(toks.key) == list(want.key) and list(toks.token_id) == list(want.token_id)
        assert toks.logprob.to_numpy() == pytest.approx(want.logprob.to_numpy(), abs=1e-2)
    summ = d / "eval" / "epoch2" / "summary.json"
    want, n_steps = json.loads(summ.read_text()), len(losses(d))
    summ.unlink()
    launch(tmp_path, 2, [kw], vocab=vocab)
    assert json.loads(summ.read_text())["e1"] == pytest.approx(want["e1"], rel=1e-6)
    assert "already finished" in launch(tmp_path, 2, [kw], vocab=vocab)
    assert len(losses(d)) == n_steps


def test_half_written_state_is_not_used(tmp_path, vocab):
    out = str(tmp_path / "a")
    launch(tmp_path, 2, [dict(out=out, stop_after_steps=2)], vocab=vocab)
    (run_dir(out) / "state.json").write_text(json.dumps({"valid": False}))
    assert "resumed" not in launch(tmp_path, 2, [dict(out=out, stop_after_steps=1)], vocab=vocab)
    assert len(losses(run_dir(out))) == 1        # the log of the abandoned attempt is replaced


def test_no_state_flag(tmp_path, monkeypatch):
    """--no-state reaches the config, and does not change the run's identity."""
    from sfttrain import train_fsdp as F
    got = []
    monkeypatch.setattr(F, "init_processes", lambda *a: None)
    monkeypatch.setattr(F, "train", lambda cfg: got.append(cfg))
    monkeypatch.setattr(F, "rank", lambda: 1)
    monkeypatch.setattr(F.dist, "destroy_process_group", lambda: None)
    args = [str(HERE / "configs/sft_full_v1.yaml"), "--set", "full", "--q", "1", "--seed", "0"]
    F.main(args)
    F.main(args + ["--no-state"])
    assert [c["save_state"] for c in got] == [True, False]
    assert F.run_id(got[0]) == F.run_id(got[1])


def test_first_loss_equals_lora(tmp_path, vocab):
    """At step 1 LoRA is still the base model, so both trainers must report the same loss."""
    launch(tmp_path, 2, [dict(out=str(tmp_path / "a"), compute_dtype="bfloat16",
                              stop_after_steps=1)], vocab=vocab)
    cfg = T.load_config(None, set="full", q=1.0, seed=7, epochs=2, batch_size=4,
                        micro_batch_size=2, device="cpu", out_root=str(tmp_path / "l"),
                        eval_every_epoch=False, stop_after_steps=1)
    ld = T.train(cfg, model=M.tiny_model(seed=SEED, dtype=torch.bfloat16),
                 tok=D.load_tokenizer(vocab), df=small_df(), log=lambda *_: None)
    assert losses(run_dir(tmp_path / "a"))[0] == pytest.approx(losses(ld)[0], rel=1e-6)


# ----------------------------------------------------------------------------- GPU (13)

@pytest.mark.skipif(torch.cuda.device_count() < 2 or not os.environ.get("SFTTRAIN_REFERENCE"),
                    reason="needs 2 GPUs and SFTTRAIN_REFERENCE")
def test_real_smoke_run(tmp_path, vocab):
    """13: 20 steps on the real model over 64 examples, stopped and resumed on the way; the
    saved model, loaded on one GPU, scores as it did in training."""
    n = torch.cuda.device_count()
    kw = dict(set="full", q=1.0, seed=0, epochs=10, out_root=str(tmp_path / "a"), eval_e2=False,
              checkpoint=os.environ["SFTTRAIN_REFERENCE"], vocab=vocab, save_state=False)
    # the resume state is written by the simulated stop only, not after every epoch
    print(launch(tmp_path, n, [dict(kw, stop_after_steps=6)], real=True))
    out = launch(tmp_path, n, [kw], real=True)
    print(out)
    assert "at step 6" in out
    d = run_dir(tmp_path / "a")
    ls = losses(d)
    secs = [json.loads(x)["sec"] for x in (d / "train_log.jsonl").read_text().splitlines()]
    print("losses", [round(x, 3) for x in ls], "\nseconds per step", secs)
    assert len(ls) == 20 and ls[-1] < ls[0]
    tok = D.load_tokenizer(vocab)
    df = D.load_instances()
    ex = D.examples_from_frame(df[df.split == "eval"].head(32), tok)
    m = M.load_model(d / "ckpt" / "epoch10.safetensors", "cuda")
    alone = SC.score_examples(SC.talkie_logprob_fn(m), ex, tok.eot_token, "cuda")
    got = pd.read_parquet(d / "eval" / "epoch10" / "e1_scores.parquet")
    assert list(got.key) == list(alone.key)
    # batches are shaped differently, so bf16 rounding differs a little
    assert got.logprob.to_numpy() == pytest.approx(alone.logprob.to_numpy(), rel=2e-2)
    assert got.logprob.sum() == pytest.approx(alone.logprob.sum(), rel=2e-3)


if __name__ == "__main__":
    worker(sys.argv[1])
