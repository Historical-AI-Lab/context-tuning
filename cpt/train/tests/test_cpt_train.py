"""Tests for the CPT trainer on small synthetic shards: alignment, instance format and loss
masking, the no-shuffle order, no leakage between rows, the token schedule, mismatched prefixes,
the replicate corpus, and whole runs under torchrun (CPU processes, the tiny model): against a
plain training loop, resume, pause, stop at a milestone, cooldown branches, evaluation.

This file is also the program the torchrun launches run: `test_cpt_train.py <job.json>`.
"""

import json
import os
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import cpttrain  # noqa: E402,F401  (puts sfttrain on sys.path)
from cpttrain import data as CD  # noqa: E402
from cpttrain import mismatch as MM  # noqa: E402
from cpttrain import replicate as RP  # noqa: E402
from cpttrain import train as CT  # noqa: E402
from sfttrain import model_ext as M  # noqa: E402
from sfttrain.data import collate, load_tokenizer  # noqa: E402

SEED = 3
WORDS = ("the of and a to in that was he his it with as for had on by at not be but from "
         "which this have all were they one or her an she there been their said would when "
         "parish vestry steam railway sermon orchard turnpike magistrate").split()
FIELD_VALUES = {"genre": ["fiction", "history", "poetry"], "audience": ["adult", "juvenile"],
                "gender": ["female", "male"], "nationality": ["British", "American"],
                "occupation": ["clergyman", "physician", "novelist"]}


# ----------------------------------------------------------------------------- fixtures

def find_vocab():
    try:
        from huggingface_hub import hf_hub_download
        return hf_hub_download("talkie-lm/talkie-1930-13b-base", "vocab.txt",
                               local_files_only=True)
    except Exception:
        w = os.environ.get("WEIGHTS")
        if w and (Path(w) / "vocab.txt").exists():
            return str(Path(w) / "vocab.txt")
        return None


@pytest.fixture(scope="module")
def vocab():
    v = find_vocab()
    if v is None:
        pytest.skip("Talkie vocab.txt not found")
    return v


@pytest.fixture(scope="module")
def tok(vocab):
    return load_tokenizer(vocab)


def prefix_for(rng, variant, year):
    if variant == "metadataless" or rng.random() < 0.15:
        return "Context:\n\n", ""
    fields = [f for f in MM.LABEL if rng.random() < 0.6]
    if variant == "model_g":
        fields = [f for f in fields if f not in ("date", "genre")]
    vals = [str(year) if f == "date" else rng.choice(FIELD_VALUES[f]) for f in fields]
    return MM.render(list(zip(fields, vals))), "|".join(fields)


def make_corpus(root: Path, tok, sizes={"train": [7, 5, 6], "dev": [4, 3]}, seed=0,
                min_words=12, max_words=40):
    """text/ and the three variant folders, row-aligned, with counts from the real tokenizer.
    Instance ids encode the global position (train-0003 is the fourth row of the stream)."""
    rng = random.Random(seed)
    for split, shard_sizes in sizes.items():
        g = 0
        for k, n in enumerate(shard_sizes):
            text_rows, pref = [], {v: [] for v in CD.VARIANTS}
            for _ in range(n):
                iid = f"{split}-{g:04d}"
                words = [rng.choice(WORDS) for _ in range(rng.randint(min_words, max_words))]
                text = " ".join(words).capitalize() + "."
                year = rng.randint(1831, 1930)
                text_rows.append({"instance_id": iid, "barcode": f"B{g // 3}", "window": g % 3,
                                  "text": text, "n_text_tokens": len(tok.encode_ordinary(text)),
                                  "period": ["1831-1850", "1891-1910"][g % 2],
                                  "stratum_group": "fiction"})
                for v in CD.VARIANTS:
                    p, f = prefix_for(random.Random(f"{seed}:{v}:{iid}"), v, year)
                    pref[v].append({"instance_id": iid, "prefix": p,
                                    "n_prefix_tokens": len(tok.encode_ordinary(p)), "fields": f})
                g += 1
            name = f"{split}-{k:05d}.parquet"
            (root / "text").mkdir(parents=True, exist_ok=True)
            pd.DataFrame(text_rows).to_parquet(root / "text" / name)
            for v in CD.VARIANTS:
                (root / v).mkdir(parents=True, exist_ok=True)
                pd.DataFrame(pref[v]).to_parquet(root / v / name)
    (root / "manifest.json").write_text(json.dumps({"synthetic": True}))
    return root


@pytest.fixture
def corpus(tmp_path, tok):
    return make_corpus(tmp_path / "data", tok)


# ----------------------------------------------------------------------------- shards

def test_shards_pair_by_name_in_order(corpus):
    sh = CD.shard_list(corpus, "train", "metadata")
    assert [s.name for s in sh] == ["train-00000.parquet", "train-00001.parquet",
                                    "train-00002.parquet"]
    assert [s.n_rows for s in sh] == [7, 5, 6]
    assert all(s.prefix.parent.name == "metadata" for s in sh)


def test_misaligned_instance_ids_are_refused(corpus, tok):
    p = corpus / "model_g" / "train-00001.parquet"
    df = pd.read_parquet(p)
    df.iloc[[1, 2]] = df.iloc[[2, 1]].to_numpy()          # two rows swapped
    df.to_parquet(p)
    st = CD.Stream(CD.shard_list(corpus, "train", "model_g"), "model_g", tok)
    st.example(0)                                          # shard 0 is fine
    with pytest.raises(CD.AlignmentError, match="row 1"):
        st.example(7)
    CD.Stream(CD.shard_list(corpus, "train", "metadata"), "metadata", tok).example(7)


def test_row_counts_and_names_must_match(corpus):
    p = corpus / "metadata" / "train-00002.parquet"
    pd.read_parquet(p).iloc[:-1].to_parquet(p)
    with pytest.raises(CD.AlignmentError, match="6 text rows but 5"):
        CD.shard_list(corpus, "train", "metadata")
    (corpus / "metadataless" / "train-00001.parquet").unlink()
    with pytest.raises(CD.AlignmentError, match="different train shards"):
        CD.shard_list(corpus, "train", "metadataless")
    (corpus / "text" / "train-00001.parquet").unlink()
    with pytest.raises(CD.AlignmentError, match="numbered"):
        CD.shard_list(corpus, "train", "metadataless")


def test_metadataless_prefixes_must_be_empty(corpus, tok):
    p = corpus / "metadataless" / "dev-00000.parquet"
    df = pd.read_parquet(p)
    df.loc[0, "prefix"] = "Context:\nDate: 1850\n\n"
    df.to_parquet(p)
    with pytest.raises(ValueError, match="metadataless prefix"):
        CD.Stream(CD.shard_list(corpus, "dev", "metadataless"), "metadataless", tok).example(0)


# ----------------------------------------------------------------------------- instances

def test_instance_format_and_loss_mask(corpus, tok):
    st = CD.Stream(CD.shard_list(corpus, "train", "metadata"), "metadata", tok)
    t = pd.concat(pd.read_parquet(s.text) for s in st.shards).reset_index(drop=True)
    p = pd.concat(pd.read_parquet(s.prefix) for s in st.shards).reset_index(drop=True)
    exs = st.examples(0, 6)
    for g, e in enumerate(exs):
        want = ([tok.eot_token] + tok.encode_ordinary(p.prefix[g])
                + tok.encode_ordinary(t.text[g]))
        assert list(e.ids) == want                         # no closing EOT
        assert e.n_prompt == 1 + p.n_prefix_tokens[g]
        assert e.n_target == t.n_text_tokens[g]
        assert e.key == t.instance_id[g] == f"train-{g:04d}"
    b = collate(exs, tok.eot_token)
    assert b.input_ids.shape[0] == len(exs)                # one instance per row
    for i, e in enumerate(exs):
        n = len(e.ids) - 1
        assert b.input_ids[i, 0] == tok.eot_token
        assert b.input_ids[i, :n].tolist() == list(e.ids[:-1])
        scored = (b.targets[i] != -100).nonzero().flatten().tolist()
        # loss on exactly the text tokens: position t predicts ids[t+1]
        assert scored == list(range(e.n_prompt - 1, n))
        assert b.targets[i, scored].tolist() == list(e.ids[e.n_prompt:])
        assert b.targets[i, scored].tolist() == tok.encode_ordinary(t.text[i])
        assert (b.targets[i, n:] == -100).all()            # padding carries no loss
    assert b.n_target_tokens == sum(t.n_text_tokens[:6])


def test_literal_eot_in_text_is_ordinary_text(tok):
    ids, n_prompt = CD.encode_instance(tok, "Context:\n\n", "a <|endoftext|> b")
    assert ids[0] == tok.eot_token and tok.eot_token not in ids[1:].tolist()


def test_overlong_instance_and_wrong_counts_are_refused(corpus, tok):
    sh = CD.shard_list(corpus, "train", "metadata")
    with pytest.raises(ValueError, match="refusing to truncate"):
        CD.Stream(sh, "metadata", tok, max_len=20).examples(0, 7)
    p = sh[0].text
    df = pd.read_parquet(p)
    df.loc[3, "n_text_tokens"] += 1
    df.to_parquet(p)
    with pytest.raises(ValueError, match="wrong tokenizer"):
        CD.Stream(sh, "metadata", tok).example(3)
    CD.Stream(sh, "metadata", tok, verify_counts=False).example(3)


# ----------------------------------------------------------------------------- order

def test_steps_take_the_stream_in_order(corpus, tok):
    sh = CD.shard_list(corpus, "train", "metadata")
    counts = CD.text_token_counts(sh)
    assert len(counts) == 18
    plan = CD.plan_steps(counts, 4)
    assert plan.n_steps == 5 and plan.rows(4) == (16, 18)  # a short last step, nothing dropped
    st = CD.Stream(sh, "metadata", tok)
    seen = []
    for s in range(plan.n_steps):
        for a, b in CD.micro_batches(plan.rows(s), 3):
            seen += [st.instance_id(g) for g in range(a, b)]
        assert plan.tokens[s] == counts[slice(*plan.rows(s))].sum()
    assert seen == [f"train-{g:04d}" for g in range(18)]   # shard 0, then 1, then 2; no shuffle


def test_a_token_budget_is_a_prefix_of_the_stream():
    counts = np.array([10, 20, 30, 40, 50, 60, 70], dtype=np.int64)
    full = CD.plan_steps(counts, 2)
    assert full.tokens.tolist() == [30, 70, 110, 70]
    short = CD.plan_steps(counts, 2, total_tokens=90)      # reached inside step 2
    assert short.n_steps == 2 and short.rows(1) == (2, 4)
    assert np.array_equal(short.starts, full.starts[:3])
    assert CD.plan_steps(counts, 2, total_tokens=10**9).n_steps == 4
    assert full.step_at_tokens(100) == 2 and full.step_at_tokens(101) == 3
    assert full.step_at_tokens(281) is None
    assert CT.milestone_steps(full, [30, 100, 280, 500]) == {1: "tok30", 2: "tok100",
                                                              4: "final"}
    assert CD.milestone_label(0) == "tok0000M" and CD.milestone_label(50_000_000) == "tok0050M"


def test_drop_last_and_halves():
    counts = np.array([10, 20, 30, 40, 50, 60, 70], dtype=np.int64)
    plan = CD.plan_steps(counts, 2, drop_last=True)
    assert plan.n_steps == 3 and plan.starts[-1] == 6       # the short seventh row is left out
    assert CD.half_rows(counts, 2, half_tokens=31) == 4      # reached in step 2: X is rows 0-3
    assert CD.half_rows(counts, 2, half_tokens=30) == 2
    with pytest.raises(ValueError):
        CD.half_rows(counts, 2, half_tokens=101)             # would leave no Y
    assert CT.milestone_steps(plan, [30, "half"], half=2) == {1: "tok30", 2: "half", 3: "final"}


def test_token_schedule():
    counts = np.full(100, 10, dtype=np.int64)               # 50 steps of 20 tokens
    plan = CD.plan_steps(counts, 2)
    cfg = CT.load_config(None, variant="metadata", warmup_tokens=100, decay_start_tokens=800,
                         min_lr_frac=0.1)
    warm, decay = CT.schedule_steps(plan, cfg)
    assert (warm, decay) == (5, 40)
    f = CT.lr_schedule(plan.n_steps, cfg, warm, decay)
    assert [f(i) for i in range(5)] == pytest.approx([0.2, 0.4, 0.6, 0.8, 1.0])
    assert f(5) == 1.0 and f(39) == 1.0                       # held through 800 tokens
    assert f(40) < 1.0 and f(49) == pytest.approx(0.1)        # linear decay, last step at 0.1
    assert all(f(i) > f(i + 1) for i in range(40, 49))


def test_lr_schedules():
    base = dict(warmup_frac=0.1, min_lr_frac=0.1, decay_frac=0.2)
    cos = CT.lr_schedule(100, {**base, "schedule": "cosine"})
    assert cos(0) == pytest.approx(0.1) and cos(9) == pytest.approx(1.0)
    assert cos(10) == pytest.approx(1.0) and cos(99) == pytest.approx(0.1)
    assert all(cos(i) >= cos(i + 1) for i in range(10, 99))
    wsd = CT.lr_schedule(100, {**base, "schedule": "wsd"})
    assert wsd(50) == 1.0 and wsd(79) == 1.0 and wsd(99) == pytest.approx(0.1)


# ----------------------------------------------------------------------------- leakage

def test_no_row_sees_another_row(corpus, tok):
    """Plan §5.4: a row's scores depend on that row alone, whatever shares its batch."""
    m = M.tiny_model(seed=SEED)
    st = CD.Stream(CD.shard_list(corpus, "train", "metadata"), "metadata", tok)
    exs = st.examples(0, 4)

    def scores(batch):
        b = collate(batch, tok.eot_token)
        with torch.no_grad():
            return M.per_row_sums(M.target_logprobs(m, b.input_ids, b.targets), b.targets)[0]
    together = scores(exs)
    alone = [scores([e])[0] for e in exs]
    assert together == pytest.approx(alone, rel=1e-5, abs=1e-4)
    other = CD.Stream(CD.shard_list(corpus, "train", "model_g"), "model_g", tok).examples(0, 4)
    mixed = scores([exs[0], other[1], other[2], exs[3]])   # neighbours' prefixes changed
    assert mixed[0] == pytest.approx(together[0], rel=1e-5)
    assert mixed[3] == pytest.approx(together[3], rel=1e-5)


def test_summarize_information_gain():
    rows = []
    for v, lp in (("metadataless", -20.0), ("metadata", -18.0)):
        for i, f in enumerate(["date|genre", "", "gender"]):
            rows.append({"instance_id": f"x{i}", "variant": v, "logprob": lp, "n_tokens": 5,
                         "n_chars": 10, "period": "1831-1850",
                         "fields": "" if v == "metadataless" else f})
    s = CT.summarize(pd.DataFrame(rows))
    assert s["variants"]["metadataless"]["bits_per_char"] == pytest.approx(2 / np.log(2))
    ig = s["info_gain_bpc"]["metadata"]
    assert ig["all"] == pytest.approx(0.2 / np.log(2))
    assert ig["by_field"]["date"] == pytest.approx(0.2 / np.log(2))
    assert ig["by_field"]["occupation"] is None
    assert "discrimination_bpc" not in s
    mis = [dict(r, variant="mismatched", logprob=-21.0) for r in rows if r["variant"] == "metadata"]
    s = CT.summarize(pd.DataFrame(rows + mis))
    d = s["discrimination_bpc"]
    assert d["n"] == 2                                        # the empty prefix is left out
    assert d["all"] == pytest.approx(0.3 / np.log(2))
    assert d["by_field"]["gender"] == pytest.approx(0.3 / np.log(2))
    assert "mismatched" not in s["info_gain_bpc"]


# ----------------------------------------------------------------------------- mismatched

def test_mismatched_prefixes(corpus, tok):
    MM.build(corpus, tok)
    for sh in CD.shard_list(corpus, "dev", "mismatched"):
        meta = pd.read_parquet(corpus / "metadata" / sh.name)
        mis = pd.read_parquet(sh.prefix)
        assert (mis.instance_id == meta.instance_id).all() and (mis.fields == meta.fields).all()
        for a, b, n in zip(meta.prefix, mis.prefix, mis.n_prefix_tokens):
            pa_, pb = MM.parse(a), MM.parse(b)
            assert [f for f, _ in pa_] == [f for f, _ in pb]   # same fields, same order
            for (f, va), (_, vb) in zip(pa_, pb):
                assert va != vb
                if f == "date":
                    assert MM.period_of(int(va)) != MM.period_of(int(vb))
            if not pa_:
                assert b == CD.EMPTY_PREFIX
            assert n == len(tok.encode_ordinary(b))
    first = [pd.read_parquet(s.prefix).prefix.tolist() for s in CD.shard_list(corpus, "dev",
                                                                               "mismatched")]
    MM.build(corpus, tok)                                     # reproducible
    assert first == [pd.read_parquet(s.prefix).prefix.tolist()
                     for s in CD.shard_list(corpus, "dev", "mismatched")]
    CD.Stream(CD.shard_list(corpus, "dev", "mismatched"), "mismatched", tok).examples(0, 7)
    with pytest.raises(ValueError):
        CD.shard_list(corpus, "train", "mismatched")


# ----------------------------------------------------------------------------- replicate

def half_tokens_for(corpus, rows):
    return int(CD.text_token_counts(CD.shard_list(corpus, "train", "metadata"))[:rows].sum())


def test_replicate_corpus(corpus, tok, tmp_path):
    MM.build(corpus, tok)
    ht = half_tokens_for(corpus, 8)                           # X = rows 0-7 (two steps of 4)
    man = RP.build(corpus, tmp_path / "rep", batch_size=4, half_tokens=ht, say=lambda *_: None)
    assert (man["first_half_rows"], man["second_half_rows"]) == (8, 8)
    assert man["dropped_instances"] == ["train-0016", "train-0017"]
    ids = {}
    for v in ("metadata", "metadataless"):
        st = CD.Stream(CD.shard_list(tmp_path / "rep", "train", v), v, tok)
        ids[v] = [st.instance_id(g) for g in range(len(st))]
        orig = CD.Stream(CD.shard_list(corpus, "train", v), v, tok)
        want = {orig.instance_id(g): orig.example(g) for g in range(18)}
        for g in range(len(st)):                              # every instance keeps its prefix
            e = st.example(g)
            assert list(e.ids) == list(want[e.key].ids)
    assert ids["metadata"] == ids["metadataless"]             # 4a and 4b: the same order
    assert set(ids["metadata"][:8]) == {f"train-{g:04d}" for g in range(8, 16)}   # Y first
    assert set(ids["metadata"][8:]) == {f"train-{g:04d}" for g in range(8)}       # then X
    assert ids["metadata"] != [f"train-{g:04d}" for g in list(range(8, 16)) + list(range(8))]
    for v in ("text", "metadata", "metadataless", "mismatched"):
        assert sorted(p.name for p in (tmp_path / "rep" / v).glob("dev-*")) == \
            ["dev-00000.parquet", "dev-00001.parquet"]
    again = RP.build(corpus, tmp_path / "rep2", batch_size=4, half_tokens=ht, say=lambda *_: None)
    assert again["order_sha256"] == man["order_sha256"]
    with pytest.raises(FileExistsError):
        RP.build(corpus, tmp_path / "rep", batch_size=4, half_tokens=ht, say=lambda *_: None)


# ----------------------------------------------------------------------------- whole runs

def make_cfg(data_root, out, **kw):
    base = dict(variant="metadata", tag="t", data_root=str(data_root), out_root=str(out),
                batch_size=4, micro_batch_size=2, lr=3e-3, warmup_frac=0.2,
                warmup_tokens=None, decay_start_tokens=None, drop_last=False,
                compute_dtype="float32", device="cpu", max_seq_len=128,
                milestones=[150], save_state_every_tokens=10**9, eval_micro_batch_size=2,
                checkpoint="unused")
    merged = {**base, **kw}
    cfg = CT.load_config(None, **merged)
    cfg.update({k: v for k, v in merged.items() if v is None})   # load_config skips Nones
    return cfg


def worker(job_path):
    from sfttrain import train_fsdp as F
    job = json.loads(Path(job_path).read_text())
    F.init_processes("cpu")
    tok = load_tokenizer(job["vocab"])
    for kw in job["runs"]:
        m = M.tiny_model(seed=SEED)
        CT.train(make_cfg(**kw), state_dict=m.state_dict(), config=M.tiny_config(), tok=tok)
    torch.distributed.destroy_process_group()


def launch(tmp, n, runs, vocab):
    p = tmp / f"job{len(list(tmp.glob('job*.json')))}.json"
    p.write_text(json.dumps({"runs": runs, "vocab": vocab}))
    r = subprocess.run([sys.executable, "-m", "torch.distributed.run", "--nproc-per-node", str(n),
                        "--rdzv-backend=c10d", "--rdzv-endpoint=127.0.0.1:0",
                        "--local-addr=127.0.0.1", __file__, str(p)],
                       capture_output=True, text=True,
                       env={**os.environ, "OMP_NUM_THREADS": "1"}, timeout=900)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-6000:]
    return r.stdout


def run_dir(out):
    (d,) = Path(out).glob("cpt-*")
    return d


def log(d):
    return [json.loads(x) for x in (d / "train_log.jsonl").read_text().splitlines()]


def reference_losses(corpus, tok, steps):
    """The same training written plainly: one process, no FSDP, no trainer loop."""
    cfg = make_cfg(corpus, "unused")
    sh = CD.shard_list(corpus, "train", "metadata")
    plan = CD.plan_steps(CD.text_token_counts(sh), 4)
    st = CD.Stream(sh, "metadata", tok)
    m = M.tiny_model(seed=SEED)
    ps = list(m.parameters())
    opt = torch.optim.AdamW([{"params": [p for p in ps if p.ndim >= 2],
                              "weight_decay": cfg["weight_decay"]},
                             {"params": [p for p in ps if p.ndim < 2], "weight_decay": 0.0}],
                            lr=cfg["lr"], betas=(0.9, 0.95))
    f, out = CT.lr_schedule(plan.n_steps, cfg), []
    for s in range(steps):
        for g in opt.param_groups:
            g["lr"] = cfg["lr"] * f(s)
        a, b = plan.rows(s)
        n = sum(e.n_target for e in st.examples(a, b))
        opt.zero_grad()
        tot = 0.0
        for x, y in CD.micro_batches((a, b), 2):
            bt = collate(st.examples(x, y), tok.eot_token)
            loss = -M.target_logprobs(m, bt.input_ids, bt.targets).sum() / n
            loss.backward()
            tot += float(loss.detach())
        torch.nn.utils.clip_grad_norm_(ps, 1.0)
        opt.step()
        out.append(tot)
    return out


@pytest.mark.parametrize("n", [1, 2])
def test_whole_run(tmp_path, vocab, tok, n):
    corpus = make_corpus(tmp_path / "data", tok)
    out = tmp_path / "runs"
    launch(tmp_path, n, [dict(data_root=str(corpus), out=str(out))], vocab)
    d = run_dir(out)
    recs = log(d)
    # order: steps take consecutive rows from the start of the stream
    assert [r["rows"] for r in recs] == [[0, 4], [4, 8], [8, 12], [12, 16], [16, 18]]
    assert [r["first"] for r in recs] == [f"train-{g:04d}" for g in (0, 4, 8, 12, 16)]
    assert recs[-1]["last"] == "train-0017"
    # the trainer's losses are those of a plain loop
    assert [r["loss"] for r in recs] == pytest.approx(reference_losses(corpus, tok, 5), rel=1e-5)
    # milestone at 150 tokens, then final; dev scored at the start and at both saves
    man = json.loads((d / "manifest.json").read_text())
    assert man["n_steps"] == 5 and man["first_instance"] == "train-0000"
    assert set(man["saves"].values()) == {"tok150", "final"}
    labels = sorted(p.stem for p in (d / "ckpt").glob("*.safetensors"))
    assert labels == ["final", "tok150"]
    evs = sorted(p.name for p in (d / "eval").iterdir())
    assert evs == ["final", "tok0000M", "tok150"]
    sc = pd.read_parquet(d / "eval" / "final" / "dev_scores.parquet")
    assert sorted(sc.variant.unique()) == ["metadata", "metadataless"]
    assert len(sc) == 2 * 7 and set(sc.instance_id) == {f"dev-{g:04d}" for g in range(7)}
    s = json.loads((d / "eval" / "final" / "summary.json").read_text())
    assert "metadata" in s["info_gain_bpc"]
    assert s["variants"]["metadata"]["n_tokens"] == sc[sc.variant == "metadata"].n_tokens.sum()
    # the sharded evaluation of the starting model equals the tiny model scored directly
    m = M.tiny_model(seed=SEED)
    start = pd.read_parquet(d / "eval" / "tok0000M" / "dev_scores.parquet")
    for v in ("metadata", "metadataless"):
        dev = CD.Stream(CD.shard_list(corpus, "dev", v), v, tok).examples(0, 7)
        b = collate(dev, tok.eot_token)
        with torch.no_grad():
            sums = M.per_row_sums(M.target_logprobs(m, b.input_ids, b.targets), b.targets)[0]
        want = start[start.variant == v].set_index("instance_id").logprob
        assert sums == pytest.approx([want[e.key] for e in dev], rel=1e-5)
    # training lowered the dev loss
    fin = pd.read_parquet(d / "eval" / "final" / "dev_scores.parquet")
    assert fin.logprob.sum() > start.logprob.sum()
    assert "already finished" in launch(tmp_path, n, [dict(data_root=str(corpus),
                                                          out=str(out))], vocab)


def test_resume_and_pause_are_bit_for_bit(tmp_path, vocab, tok):
    corpus = make_corpus(tmp_path / "data", tok)
    a, b, c = (str(tmp_path / x) for x in "abc")
    kw = dict(data_root=str(corpus), compute_dtype="bfloat16", eval_at_checkpoints=False,
              milestones=[])
    launch(tmp_path, 2, [dict(out=a, **kw), dict(out=b, stop_after_steps=2, **kw),
                         dict(out=c, max_minutes=1e-9, **kw)], vocab)
    assert len(log(run_dir(b))) == 2 and len(log(run_dir(c))) == 1      # paused after 1 step
    out = launch(tmp_path, 2, [dict(out=b, **kw)], vocab)
    assert "resumed" in out and "at step 2 of 5" in out
    for _ in range(4):                                     # one step per job, four more jobs
        launch(tmp_path, 2, [dict(out=c, max_minutes=1e-9, **kw)], vocab)
    want = [(r["rows"], r["loss"]) for r in log(run_dir(a))]
    assert [(r["rows"], r["loss"]) for r in log(run_dir(b))] == want
    assert [(r["rows"], r["loss"]) for r in log(run_dir(c))] == want
    fa, fb = (Path(x) for x in (run_dir(a), run_dir(c)))
    assert (fa / "ckpt" / "final.safetensors").read_bytes() == \
        (fb / "ckpt" / "final.safetensors").read_bytes()


def test_stop_cooldown_and_replicate_runs(tmp_path, vocab, tok):
    """A pilot stopped at a milestone is the production run, interrupted: same schedule, same
    losses, same final model. A cooldown branch reads its state, decays, scores, and leaves it
    untouched. A run on the replicate corpus saves 'half' at the end of Y."""
    corpus = make_corpus(tmp_path / "data", tok)
    MM.build(corpus, tok)
    ht = half_tokens_for(corpus, 8)
    rep = tmp_path / "rep"
    RP.build(corpus, rep, batch_size=4, half_tokens=ht, say=lambda *_: None)
    a, b, r = (str(tmp_path / x) for x in "abr")
    kw = dict(data_root=str(corpus), drop_last=True, half_tokens=ht, milestones=["half"],
              schedule="wsd", warmup_tokens=1, decay_start_tokens=ht + 1, compute_dtype="bfloat16",
              eval_variants=["metadata", "metadataless", "mismatched"], eval_at_start=False)
    launch(tmp_path, 2, [dict(out=a, **kw),
                         dict(out=b, stop_at_tokens=ht, **kw),
                         dict(out=b, stop_at_tokens=ht, **kw)], vocab)
    da, db = run_dir(a), run_dir(b)
    assert da.name == db.name                                 # stopping is not a different run
    full, part = log(da), log(db)
    assert len(full) == 4 and len(part) == 2                  # drop_last: 16 of 18 rows
    assert full[-1]["rows"] == [12, 16]
    state_before = (db / "state.json").read_text()
    assert json.loads(state_before)["step"] == 2
    assert sorted(p.stem for p in (db / "ckpt").glob("*.safetensors")) == ["half"]
    out = launch(tmp_path, 2, [dict(out=b, stop_at_tokens=ht, **kw),
                               dict(out=b, cooldown_tokens=1, **kw)], vocab)
    assert "already stopped" in out and "cooling down from step 2" in out
    (dc,) = [d for d in Path(b).glob("cpt-*-cool1")]
    cool = log(dc)
    assert [x["rows"] for x in cool] == [[8, 12]]             # the next rows after the stop
    assert cool[0]["lr"] == pytest.approx(3e-3 * 0.1)        # one step: straight to the floor
    assert not (dc / "ckpt").exists() and not (dc / "state.json").exists()
    s = json.loads((dc / "eval" / "final" / "summary.json").read_text())
    assert "discrimination_bpc" in s and s["discrimination_bpc"]["n"] > 0
    assert (db / "state.json").read_text() == state_before  # the source is untouched
    out = launch(tmp_path, 2, [dict(out=b, **kw),
                               dict(out=r, eval_at_checkpoints=False,
                                    **{**kw, "data_root": str(rep)})], vocab)
    assert "resumed" in out and "at step 2 of 4" in out
    assert [(x["rows"], x["loss"], x["lr"]) for x in log(db)] == \
        [(x["rows"], x["loss"], x["lr"]) for x in full]
    assert (da / "ckpt" / "final.safetensors").read_bytes() == \
        (db / "ckpt" / "final.safetensors").read_bytes()
    man = json.loads((run_dir(r) / "manifest.json").read_text())
    assert man["saves"] == {"2": "half", "4": "final"}
    assert json.loads((run_dir(r) / "ckpt" / "half.json").read_text())["tokens_seen"] == \
        json.loads((rep / "manifest.json").read_text())["first_half_tokens"]
    first = [x["first"] for x in log(run_dir(r))]
    assert all(f in {f"train-{g:04d}" for g in range(8, 16)} for f in first[:2])


def test_run_id_ignores_paths_and_time_limits(tmp_path):
    a = make_cfg("x", "y")
    b = make_cfg("z", "w", max_minutes=5, save_state=False, stop_at_tokens=100,
                 cooldown_tokens=20)
    assert CT.run_id(a) == CT.run_id(b)
    assert CT.run_id(a) != CT.run_id(make_cfg("x", "y", lr=1e-5))
    assert CT.run_id(a) != CT.run_id(make_cfg("x", "y", variant="model_g"))
    assert CT.run_id(a).startswith("cpt-t-metadata-")


if __name__ == "__main__":
    worker(sys.argv[1])
