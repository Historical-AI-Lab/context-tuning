# Phase 2 plan: SFT code for Talkie-1930-13B-base

Source task: `preparing-for-sft.md` §2. Phase 1 (grid, holdouts, eval split, training sets) is
frozen; see `assistant-lab-notebook.md`. This document proposes the substeps, the engineering
choices and the costs, and ends with the decisions the user needs to make (§11). **No training
code is written until those are answered.**

Drafted 2026-12-20 by Claude.

---

## 0. Summary

- **Talkie ships inference code only.** Upstream (`talkie-lm/talkie`, checked 2026-12-20) has no
  training code, no loss function and no attention mask. Its `forward` returns logits for the
  last position only. We need a thin layer of our own on top of its `model.py`.
- **Other people have already fine-tuned the base model.** `ricdomolm/talkie-1930-coder` did SFT
  on Talkie-1930-base with TRL on 8×A100, with loss on assistant tokens only. So the
  architecture trains without surprises.
- **Our data is tiny by LLM standards.** The full SFT set is 8,324 pairs and about 1.33M
  tokens (0.99M of them in answers). The longest example is 790 tokens. One epoch of LoRA
  on one H100 takes minutes, not hours.
- **Recommendation** (revised 2026-12-20 for Skipjack's B200s):
  - training runs on Skipjack;
  - the pilot decides between LoRA and full fine-tuning by running both once on the full
    set (D2):
    - LoRA uses a small native-PyTorch trainer around Talkie's own `model.py`;
    - full fine-tuning uses FSDP on an HF port of the base model, after checking that the
      port reproduces Talkie's outputs;
  - a plain-text prompt format that adds no new tokens (§2, decision D1).
- **Cost:** compute is minutes per run on a B200 either way. The practical constraints are
  engineering time and checkpoint storage, not GPUs.
- **Evaluation:** held-out answer likelihood, plus a counterfactual-date version of it,
  built into the training loop and run at every saved checkpoint.

---

## 1. What Talkie gives us, and what it doesn't

Read from `../talkie/src/talkie/` and the upstream repo. The local clone is at 5b65cfe;
upstream main adds one commit raising the default `max_seq_len` from 2048 to 4096.

| Fact | Consequence for SFT |
|---|---|
| `TalkieModel`: 40 layers, d=5120, 40 heads × 128, SwiGLU (hidden 13,696), RoPE base 1e6, QK-RMSNorm, per-head and per-layer gains, embedding skip, untied `lm_head` (a bare `nn.Parameter`). About **13.3B parameters**. | Seven `nn.Linear`s per block are LoRA targets: `attn_query`, `attn_key`, `attn_value`, `attn_resid`, `mlp_gate`, `mlp_linear`, `mlp_resid`. `lm_head` is not a `Linear`, so it stays frozen unless handled specially. |
| `forward(input_ids)` returns `[B, V]` logits **for the last position only**. | Add a full-sequence forward. Subclass it or wrap it; don't edit the `talkie` package. |
| Attention is `F.scaled_dot_product_attention(..., is_causal=True)`, with **no attention mask and no position ids**. | Right-padding is safe: causal attention means real tokens never see the pads, and pads are masked from the loss. Packing several examples into one row is **not** safe without a block-diagonal mask, because examples would condition on each other. For a paper about conditioning, that's a real contamination risk. |
| No KV cache; generation re-runs the full prefix each token (upstream PR #7 is unmerged). | Fine for likelihood evaluation, which is one forward pass. Bulk generation should use a KV-cached path later (an HF port with vLLM, or our own cache). |
| Base checkpoint `final.ckpt` is **fp32, 53 GB**, and is already in the local HF cache. The IT checkpoint `rl-refined.pt` is bf16, 26.5 GB. | Convert once to bf16 safetensors (26.5 GB) for LoRA. Full fine-tuning could start from the true fp32 master weights. |
| Base vocab is 65,536, with `<|endoftext|>` = 65535. The IT format adds 4 tokens (`<|end|>`, `<|user|>`, `<|assistant|>`, `<|system|>` = 65536–65539) that **don't exist in the base model**. `resize_model_embeddings` gives them random embeddings. | Using Talkie's chat template on the base model means training 4 new embedding and `lm_head` rows. The untrained base model, and any CPT-only model, can't be scored fairly in that format. See D1. |
| IT template: `<|system|>…<|end|><|user|>…<|end|><|assistant|>…<|end|>`. Base stop token is `<|endoftext|>`. | Either format can be built with `talkie.chat` / `talkie.tokenizer` directly. |
| Third-party HF ports exist (e.g. `lewtun/talkie-1930-13b-it-hf`, `niklassheth/talkie-1930-13b-base-hf`, and `ricdomolm`'s training-capable `modeling_talkie.py` with FlashAttention varlen). The user points to `xiaoningwang/talkie-{1930,web}-13b-base-hf`: fp32 sharded safetensors (~53 GB). Its attention takes a padding mask (causal ∧ padding), and its `forward` computes a loss from `labels`. It has **no gradient-checkpointing support** and states **no parity check** against `talkie`. | For full fine-tuning, use the xiaoningwang 1930 port with HF/accelerate FSDP. First patch in gradient checkpointing and add a parity test (§8, test 12). Its web port gives the Talkie-web baseline (D8) for free. Not needed for the LoRA path. |

---

## 2. From rows to training examples

**Selection.** Rows of `data/instances.parquet`:

| Set | Rows |
|---|---|
| SFT full | `in_sft_full` (8,324) |
| SFT restricted | `in_sft_restricted` (6,847) |
| SFT matched | `in_sft_matched` (6,847) |
| eval | `split == 'eval'` (1,469) |

`split == 'hold'` rows (54, ChronoLogic) are never loaded. The loader asserts this, and
asserts that no eval `author_group` occurs in a training set.

**Text.** Prompt = `question_v1`. Target = `answer`. Questions already carry their metadata
in natural language or as `{date: …, genre: …}` / `Context: …` headers, so the loader adds
**no extra metadata and no system prompt**. The metadata the model sees is exactly what the
question mentions. Original `sft/` data is read, never written.

**Format (decision D1).** Two candidates:

- **(a) Plain text, no new tokens (recommended):**
  ```
  <|endoftext|>Question: {question_v1}

  Answer: {answer}<|endoftext|>
  ```
  The leading `<|endoftext|>` acts as a document boundary, the way base pretraining saw it.
  The trailing one is the learned stop. Pros:
  - every model in the paper's 3×2 design can be scored in the same format: Talkie-base (A),
    CPT-only models (C, E), and SFT models;
  - nothing is randomly initialized;
  - LoRA stays pure.
- **(b) Talkie's IT template:** `<|user|>{q}<|end|><|assistant|>{a}<|end|>`. It is compatible
  with Talkie-IT and the community tooling. But it needs 4 new token rows: copy them from the
  IT checkpoint, or initialize them to the mean embedding, and train them. And the untrained
  baselines can't use the format.

  Talkie-IT can still be scored as an extra baseline in its own template under either option.

**Loss mask.** Loss falls only on the answer tokens plus the closing terminator. Prompt tokens
get label −100. Every example is tokenized once with `encode_ordinary` (so text that happens
to contain "<|end|>" can't inject special tokens), then cached as token ids with a mask
offset.

**Lengths** (Talkie tokenizer, measured): median 147 tokens per example, 99th percentile 383,
maximum 790. `max_len = 1024` truncates nothing; the loader asserts that rather than silently
truncating.

**Batching.**
- Length-bucketed micro-batches with right padding, so no cross-example attention.
- Padding waste with bucketing is under 10%.
- The batch size is set in examples, not tokens, so a step means the same thing at every
  curve point.

---

## 3. Learning-curve subsets (`curve_u`)

One function, `select(set_name, q)`, implements the rule recorded in the notebook (§7):

- **full / restricted:** rows of the set with `curve_u ≤ q`.
- **matched:** rows with `curve_u ≤ q × m_c`, where `m_c` is cell *c*'s matched share. To
  make the counts strictly equal, the larger of matched and restricted is then trimmed at the
  same *q*, by highest `curve_u`.
- **Unassigned pairs** are ordinary members of every set. They have their own `curve_u` and
  are subsetted like the cells, per (unassigned × period) cell.

**Proposed curve points** (D5): q ∈ {1/8, 1/4, 1/2, 1}.

| Set | q = 1/8 | q = 1/4 | q = 1/2 | q = 1 |
|---|---:|---:|---:|---:|
| full | ≈ 1,040 | ≈ 2,080 | ≈ 4,160 | 8,324 |
| restricted, matched | ≈ 860 | ≈ 1,710 | ≈ 3,420 | 6,847 |

Astra's 500 / 2,000 / 5,000 / 10,000 maps roughly onto this. A point at q = 1/16 (≈ 500) is
cheap to add.

**Schedule across curve points (D5).** Each point is a **separate run from the base model**,
with the same hyperparameters and the **same number of epochs**. The alternative, saving
checkpoints part-way through one run, confounds the subset size with the learning-rate
schedule. Runs are cheap enough that this isn't worth it.

At q = 1/8 with batch 32 and 3 epochs that is about 100 optimizer steps, enough with a 5%
warmup.

---

## 4. Training approach: LoRA vs. full fine-tuning

**Memory** (13.3B parameters; the examples are short, so activations are small):

| | LoRA r=64, all 7 linears, bf16 base | Full fine-tune, AdamW, mixed precision |
|---|---|---|
| Frozen base weights | 26.5 GB | n/a |
| Trainable parameters | 249M (1.9%) | 13.3B |
| Weights + grads + Adam (fp32 master) | ~4 GB | ~210 GB (16 B/param) |
| Activations (gradient checkpointing, ~4k tokens per micro-batch) | ~5–10 GB | ~5–10 GB per GPU |
| **Fits on** | **one 80 GB GPU** (A100/H100); a fraction of one B200 | **4–8 × 80 GB, or 2+ B200s, with FSDP / ZeRO-3**. One B200 (180 GB usable) is just too small without 8-bit Adam or offload. |
| Checkpoint size | ~0.5 GB adapter (bf16) | 26.5 GB model (bf16), ~210 GB with optimizer state for resumption |

**Compute.** A run of 3 epochs over the full set is about 4M tokens:
- training is about 6·N·T ≈ 3.2·10¹⁷ FLOPs, plus about a third more for gradient
  recomputation;
- LoRA saves the weight-gradient matmuls, so it is somewhat cheaper;
- at a realistic 30–40% MFU on one H100, that is **15–30 minutes of training**;
- loading and converting the checkpoint, and evaluation, add 10–20 minutes;
- an A100 takes about 2.5× longer.

| Per run (full set, 3 epochs) | LoRA, 1 × H100 80 GB | Full FT, 8 × H100 |
|---|---|---|
| Wall clock | ~45–60 min including load and eval | ~20–30 min, mostly load, shard and save |
| Rented cost (rough, late-2026 on-demand; check) | ~$2–4 | ~$15–30 |
| Engineering | small: single-process loop + `peft` | larger: FSDP, sharded checkpoints, multi-node failures |

On B200s (Skipjack), a full-set run takes roughly 5–15 minutes of training either way. Most of
the wall clock goes to loading and saving.

**Recommendation (D2, revised for Skipjack): let the pilot decide.** Run LoRA and full
fine-tuning once each on the full set, with one seed and the same data, format and epochs.
Compare E1 and E2 (§6) on the dev slice, and look at the eval split only after the choice is
made.

- **If they agree** within seed noise, use LoRA for the matrix and report the comparison as a
  robustness check.
- **If full fine-tuning is clearly better,** or the two differ in E2 (the conditioning
  signal), use full fine-tuning for the matrix. The difference itself is worth reporting.

Why not just pick one:
1. **Cost no longer decides it.** On B200s neither method is expensive, so the old argument
   for LoRA (one cheap GPU per run) mostly lapses.
2. **The arguments that remain cut both ways.**
   - LoRA's "learns less, forgets less" bias (Biderman et al. 2024) suits *exposing*
     conditioning the base model already has.
   - But the paper asks whether SFT amplifies or overwrites what metadata-conditioned CPT
     instilled, and LoRA's limited capacity biases that answer toward "doesn't overwrite." A
     reviewer could fairly ask whether a result is about SFT or about LoRA.
   - CPT will almost certainly be a full fine-tune, so full-fine-tune SFT keeps the method
     the same at both stages.
3. **What LoRA still buys.**
   - Simpler code: one process, no sharding.
   - Small checkpoints: about 0.5 GB per adapter against 26.5 GB per full model. Eighteen
     runs saved every epoch come to about 1.4 TB for full fine-tuning and under 30 GB for
     LoRA. To keep full fine-tuning manageable, keep only the final and best-dev checkpoints.

**Cost of this route.** The full-fine-tuning path must be built before the pilot rather than
later. It uses HF/accelerate FSDP on the xiaoningwang 1930 port (§1), with gradient
checkpointing patched in and a parity test. Both paths share `data.py`, `subsets.py` and
`score.py`, so the extra work is the model wrapper and the launcher, not a second pipeline.

**Full fine-tuning defaults:**
- LR 1e-5, cosine decay, 5% warmup;
- AdamW (β = 0.9 / 0.95), weight decay 0.1;
- bf16 compute with fp32 master weights, starting from the fp32 checkpoint;
- effective batch 32 examples, 3 epochs.

**LoRA defaults,** to be checked in the pilot (D4):
- r = 64, α = 128, dropout 0.05, on all 7 linears;
- the norm gains and `lm_head` frozen;
- LR 1e-4, cosine decay, 5% warmup, AdamW (β = 0.9 / 0.95, weight decay 0);
- effective batch 32 examples, 3 epochs, bf16, gradient checkpointing per block.

QLoRA (4-bit base) would fit a 24 GB card, but it perturbs the base model's likelihoods,
which are our main measurement. Not recommended.

---

## 5. Where it runs, and checkpointing

**This Mac** (M3 Max, 64 GB). It runs:
- all unit tests, on a tiny randomly initialized `TalkieModel` (2 layers, d=256), on CPU;
- possibly likelihood scoring of the base model in bf16 on MPS (26.5 GB fits), at an
  estimated 1–3 hours per pass over the eval set, which is usable for baseline numbers.

13B training here is impractical (days per run).

**Skipjack (B200), the decided platform** (user, 2026-12-20).
- **Memory:** 183,359 MiB (about 179 GiB) per B200, as `nvidia-smi` reports it on a
  compute node (probe job 3012806, 2026-12-21).
- **Confirmed on Skipjack** (user's probes, 2026-12-20):
  - **Scheduler:** Slurm, with a 3-day limit on every GPU partition. The user's account is
    `ssci-tunder`; its QOS `ssci` lists no wall-time or GPU caps of its own.
  - **`b200` partition:** 16 nodes × 8 B200, 128 CPUs and about 1.5 TB RAM per node. It is
    open to all accounts.
  - **`b300` partition:** 17 nodes × 8 B300 (288 GB each, enough for single-GPU full
    fine-tuning). It is restricted to account `schmidt` and assumed unavailable for now.
    The user may ask the helpdesk.
  - **Other GPUs:** h100, h200 and a100 partitions exist as fallbacks.
  - **CUDA:** modules from 11.8 to 13.0.2, including 12.8.1. No Apptainer or Singularity,
    so a plain `uv` environment.
  - **Storage:**
    - home is 94 GB on Weka;
    - there is no project directory under `/weka/projects`;
    - **scratch** `~/scratch_ssci-tunder` → `/weka/scratch/schmidt/ssci-tunder` is a
      **shared** 19 TB pool, 12 TB free, with no per-user quota visible;
    - the purge policy is unstated, assumed lax (user). Copy final adapters and models
      somewhere durable anyway.
  - **Queue:** a 1-GPU, 15-minute probe on `b200` waited hours (reason: Priority). **Queue
    wait, not GPU time, is the binding constraint.**
- **Confirmed by probe job 3012806** (node gb216, 2026-12-21):
  - **Driver:** 595.71.05, which supports CUDA up to 13.2. Any of the CUDA modules, or a
    PyTorch wheel that bundles its own CUDA runtime (cu128 or newer), will run.
  - **Node-local disk:** `$TMPDIR=/tmp`, on the node's NVMe root filesystem (445 GB, about
    343 GB free). That disk is shared with the OS and any other jobs on the node.
  - **Hugging Face:** compute nodes reach huggingface.co (HTTP 200), so jobs can download.
    Staging in scratch is still better, so that runs never depend on the network.
- **Still to confirm:** NVLink between the GPUs of a node (`nvidia-smi topo -m`), on the
  first multi-GPU job. It matters only for full-fine-tuning speed.
- **Jobs, given the queue:**
  - LoRA: pack several runs into one job. For example, one 8-GPU job runs 8 LoRA runs at
    once, or one GPU runs several runs in sequence. The matrix then takes a few submissions
    rather than 18.
  - Full fine-tuning: FSDP over 2–4 GPUs of one node. That is enough for memory, and
    smaller requests should wait less than a whole node. Use 8 only if the queue allows it.
  - No multi-node runs are needed.
- **Pre-emption:** if Skipjack's queue pre-empts jobs, both trainers save resumable state
  every epoch. Epochs are a few minutes long, so little is lost.

**Fallbacks** (only if Skipjack is unavailable for a stretch):
- a rented single H100 80 GB, roughly $2–4 an hour, is enough for LoRA but not for full
  fine-tuning;
- NCSA Delta / DeltaAI.

**Recommendation (D3, revised): Skipjack for everything,** bring-up included. The Mac runs the
unit tests and, if needed, baseline scoring. Job scripts are the only Skipjack-specific
code.

**Setup on Skipjack:**
1. stage the base weights once in scratch (`~/scratch_ssci-tunder/tunder/`, the directory the user works in):
   - `talkie-lm/talkie-1930-13b-base` `final.ckpt`, the reference for the parity tests;
   - `xiaoningwang/talkie-1930-13b-base-hf`, for full fine-tuning;
   - `xiaoningwang/talkie-web-13b-base-hf`, for the D8 baseline;
2. convert `final.ckpt` once to bf16 safetensors for LoRA, and record every hash;
3. make one environment (`uv`, Python ≥ 3.11, a cu128 PyTorch build) with `talkie`, `peft`,
   `transformers`, `accelerate` and `pyarrow`;
4. at the start of each job, copy the weights it needs from scratch to `$TMPDIR` (node-local
   NVMe, about 343 GB free): the bf16 safetensors (about 27 GB) for LoRA, or the HF port for
   full fine-tuning. Delete them at the end of the job, since the disk is shared.

**Checkpointing:**
- Each run writes to `runs/<run_id>/`:
  - `manifest.json`: git commit, config, data file hashes, row-id list of the training subset,
    seed, base checkpoint hash, library versions;
  - adapter weights at the end of every epoch;
  - optimizer, scheduler and RNG state, so a run resumes bit-for-bit after a pre-emption;
  - the eval outputs per checkpoint.
- **Sizes:**
  - LoRA adapters are about 0.5 GB, so a LoRA matrix is under 100 GB.
  - Full fine-tuning checkpoints are 26.5 GB in bf16, plus about 210 GB of optimizer state.
  - For full fine-tuning, keep the final and best-dev weights; keep optimizer state only
    until the run completes.
- **Where checkpoints live:** Skipjack scratch, a shared pool, so pruning matters. **Not Dropbox**: sync of multi-GB
  files is slow and fragile. Only manifests and eval outputs come back into the repo.
- **Run ids:** `<set>-q<q>-s<seed>-<shorthash>`.

---

## 6. Evaluation hooks

Everything here is forward passes only, with no LLM judge, cheap enough to run at every saved
checkpoint. Scoring lives in one module (`score.py`), used both inside the training loop and
standalone, so the base models are scored by exactly the same code.

**E1. Held-out answer likelihood.**
- **Measure:** for every eval pair, the mean log-probability per answer token given the true
  question. Also the total, so it can be aggregated by token or by example.
- **Breakdown:** by grid cell, by `holdout_class` (none / sft_only / cpt_only / joint), and by
  `response_mode`, `answer_type` and `template`.
- **Size:** 1,469 pairs, 238k tokens, about a minute on an H100.

**E2. Counterfactual date (the steerability signal).**
- **Scope:** about 78% of questions mention a date. The question builder recorded the exact
  phrase (`mention_date`) and its type (`date_phrasing`: exact, around, decade,
  century_part).
- **Variants:** for each eval question we build variants that replace *only that phrase*,
  shifting the stated year to the corresponding position in each of the other four periods.
  For example, "around 1912" becomes "around 1872", and "the 1860s" becomes "the 1900s".
  Century-part phrases ("the late nineteenth century") are coarse; they get a fixed mapping
  per period, or are left out of E2 at first.
- **Undated variant:** a no-date variant drops `{date: …}` headers and `Context:` years where
  that can be done cleanly.
- **Outputs:**
  - Δ(x) = ℓ(answer | true question) − ℓ(answer | altered question), as in
    `paper-inspiration.md` §6A;
  - the actual-period × supplied-period heatmap, which is the "diagonal ridge" figure.
- **Size:** about 5 forward passes per eval pair, so a few minutes per checkpoint.
- **Storage:** the variants are built once, audited, and frozen as
  `data/eval_variants_date_v1.parquet`. Nothing in `instances.parquet` changes.

**E3. Counterfactual genre.**
- Only 43% of questions name a genre, and genre phrasing is varied prose. Swapping it cleanly
  needs a rewrite step (rules plus a hand audit, or an LLM rewrite with checks).
- **Proposal (D7):** defer E3 to phase 3. Build only the header-form swaps (`{genre: …}`) now,
  if they are cheap.

**E4. Compositional difference-in-differences.** E1 and E2 are reported per holdout class.
Then (B − D) − (A − C), with:
- the full-coverage and restricted models as the rows;
- shared cells and S cells as the columns;
- the matched model as the size control.

The S cells are what matter for SFT; C-only cells serve later, after CPT.

**E5. A small generation sample** (one prompt per eval cell × 5 samples at a fixed
temperature), saved for reading and for the later variance analysis. This needs a KV cache to
be fast. Phase 2 builds the hook, and bulk generation waits for phase 3.

**Baselines,** scored once by the same code:
- Talkie-1930-base (model A), in format D1;
- Talkie-IT, in its own template;
- Talkie-web-base, in format D1 (decided, D8). **Its vocabulary differs from the 1930
  model's** (user, 2026-12-21), so it is compared per answer and per character, never per
  token. It loads with Talkie's own code and its own `vocab.txt`, so the HF web port is not
  needed.

**Uncertainty.** Paired comparisons by item, with a bootstrap over `author_group`, matching
the way eval was drawn.

**Model selection** needs data that isn't the permanent eval split. See D4.

---

## 7. Proposed code layout

```
sft-experiments/
  sfttrain/
    data.py        # load instances.parquet, select sets, render format, tokenize, mask
    subsets.py     # select(set, q): curve_u rules incl. matched scaling and trimming
    model_ext.py   # full-sequence forward around talkie.model.TalkieModel; LoRA wiring;
                   #   checkpoint conversion fp32 .ckpt -> bf16 safetensors
    hf_port.py     # full-FT path: load the xiaoningwang 1930 port, patch gradient
                   #   checkpointing, wrap the same batches for HF/accelerate
    train.py       # LoRA: single-GPU loop: bucketing, grad accumulation, ckpt, resume, manifest
    train_fsdp.py  # full FT: accelerate + FSDP launcher, same data, schedule and manifest
    score.py       # E1/E2 scoring, shared by both trainers and standalone baselines;
                   #   takes either model wrapper
    variants.py    # build + audit eval_variants_date_v1.parquet
  configs/sft_lora_v1.yaml, configs/sft_full_v1.yaml
  jobs/            # Skipjack batch scripts (the only cluster-specific code)
  tests/test_sfttrain.py
  runs/            # gitignored; manifests copied into the repo after each run
```

**Dependencies:**
- LoRA path: `talkie` (imported from `../talkie/src` or installed), `torch`, `safetensors`,
  `pyarrow` and `pyyaml`. As built, LoRA is a 60-line `LoRALinear` in `model_ext.py`, not
  `peft`. It is fully under test, and adapters are plain safetensors.
- Full-fine-tuning path: adds `transformers` and `accelerate`.
- TRL is not needed. Our own collator already does the loss masking, and it is short enough
  to test directly.

---

## 8. Tests

On CPU, with a tiny random `TalkieModel`, these run on the Mac in under a minute:

1. **Parity:** the full-sequence forward's last position equals `TalkieModel.forward`
   exactly.
2. **Mask:** label positions are exactly the answer tokens plus the terminator. Decoding the
   masked-in ids reproduces `answer` + terminator. No prompt token has a label.
3. **No leakage across examples:** an example's per-token log-probs are identical (within
   bf16 tolerance) alone and inside a padded batch with other examples.
4. **LoRA identity at init:** the adapter's B = 0, so its initial logits equal the base
   logits. The frozen parameters really have `requires_grad = False`. The optimizer holds only
   adapter parameters.
5. **Special-token safety:** an answer containing the literal text `<|endoftext|>`
   tokenizes as ordinary text.
6. **Subsets:**
   - nesting across q;
   - restricted and matched sizes equal at every q;
   - every cell is represented in full and matched;
   - no S cell in restricted;
   - no eval or hold rows in any training subset;
   - reproducible ids, with a hash recorded.
7. **Date variants:** only the `mention_date` span changes; the new year falls in the target
   period; the phrasing type is preserved; every eval row is accounted for, varied or listed
   as skipped with a reason.
8. **Resume:** train 6 steps; or train 3, stop, and resume for 3. The weights match.
9. **Checkpoint round trip:** save an adapter, reload it, and the logits are identical.

On a GPU (marked, skipped locally):

10. **Smoke run:** 20 steps on the real 13B with 64 examples. The loss falls, memory stays
    under budget, and the E1 score runs.
11. **Real parity:** the bf16 safetensors conversion gives the same logits as `talkie` loading
    `final.ckpt` on a few prompts.
12. **HF port parity:**
    - the xiaoningwang 1930 port and `talkie` give the same full-sequence logits on a padded
      batch of real examples, within bf16 tolerance;
    - per-example scores under `score.py` agree for both wrappers;
    - with gradient checkpointing on, gradients match those with it off.
13. **FSDP smoke run:** 20 steps on 2 GPUs. The loss falls, a sharded checkpoint saves,
    resumes and consolidates, and the consolidated model scores the same as before saving.

---

## 9. Order of work

1. **Data layer and tests:** `data.py`, `subsets.py` and tests 2, 5, 6. All local.
2. **Model layer and tests:** `model_ext.py` and tests 1, 3, 4, 9 on the tiny model. All
   local.
3. **Date variants:** `variants.py`, test 7 and a hand audit of about 50 variants by the
   user. Local.
4. **Trainers:** `train.py` (LoRA) and test 8. Then `hf_port.py` and `train_fsdp.py`, with
   whatever of their tests can run on CPU.
5. **Skipjack bring-up:**
   - stage the weights (§5);
   - run tests 10–13;
   - score the base, IT and web baselines (E1 + E2). These are the first real numbers, and
     they show how steerable untouched Talkie is on our eval set.
6. **Pilot:**
   - the full set, q = 1, one seed, **once with LoRA and once with full fine-tuning**;
   - check the loss curves, E1/E2 per epoch on the dev slice, and samples by eye;
   - settle the method (D2), the number of epochs and the LR (D4).
7. **Matrix:** full / restricted / matched × curve points × seeds (D5, D6), with the chosen
   method.

Then write the notebook entry and the results tables.

Steps 1–4 need no GPU. Steps 5–6 take roughly a day of engineering and a handful of
B200-hours. The FSDP bring-up is the part most likely to take longer than planned.

---

## 10. Risks and open questions

- **Already-seen text.** Talkie pretraining saw much of this text (pre-1931 books). Held-out
  likelihood is partly memorization of the passages themselves. Our comparisons are
  differences between models from the same base, so this cancels to first order, but it
  should be noted. Δ (E2) is far less affected than raw NLL.
- **Teacher-edited answers.** Some answers were edited by the Stage 4 reshaper. No column
  says so, but the answer is a verbatim substring of `source_text` for 45% of pairs (about
  the same in both response modes). The others were changed, some only lightly (OCR fixes,
  joins). `data.py` should derive a provenance flag (verbatim / near-verbatim / edited, by
  character overlap), so that E1/E2 can be broken down by it. That is Astra's provenance
  point.
- **"Performance" mode** answers (2,575 pairs, e.g. verse) differ in kind from "answer" mode.
  They are reported separately but trained together. Training them together is the user's
  standing design, so it isn't reopened here.
- **Overfitting at small q.** 3 epochs over about 1k examples may overfit. Per-epoch eval
  shows it, and fixing epochs across q is a choice, not a law (D5).

---

## 11. Decisions for the user (in order; recommended default first)

**D1. Prompt format.**
- *Recommended:* plain text, `<|endoftext|>Question: …\n\nAnswer: …<|endoftext|>`, no new
  tokens. Every model, including the untouched base and future CPT-only models, can then be
  scored in the same format.
- *Alternative:* Talkie's IT chat template, with 4 new token rows initialized from Talkie-IT.
- *User choice:* accept the recommendation

**D2. Training method** (revised for Skipjack).
- *Recommended:* build both paths, and run LoRA (r = 64, all 7 linears) and full fine-tuning
  (FSDP, xiaoningwang 1930 port) once each in the pilot. Use LoRA for the matrix if the two
  agree on the dev slice; otherwise use full fine-tuning (§4).
- *Alternative A:* LoRA only. Least engineering, but it leaves the "is it SFT or is it
  LoRA?" question open.
- *Alternative B:* full fine-tuning only. The same method as CPT, but every run carries the
  FSDP and storage overhead.
- *User choice:* accept the recommendation

**D3. Hardware** (revised).
- *Decided:* Skipjack B200s for bring-up, the pilot and the matrix (user, 2026-12-20).
- *Confirmed* (§5): Slurm, 8 × B200 nodes (179 GiB each), a 3-day limit, shared Weka
  scratch, driver 595.71 (CUDA ≤ 13.2), about 343 GB of node-local NVMe in `$TMPDIR`, and
  Hugging Face reachable from compute nodes. Only NVLink is unchecked; it affects speed,
  not the plan.

**D4. Data for choosing hyperparameters.** The permanent eval split must not be used for
tuning.
- *Recommended:* carve an author-disjoint dev slice of about 5% of training authors from the
  full set, as a new derived file (the frozen split is not redrawn). Use it in the pilot only
  to pick the epoch count and LR, then train every matrix run on the whole set with those
  settings fixed.
- *Alternative:* no tuning: use the literature defaults in §4 and pick epochs by training
  loss alone.
- *User choice:* accept the recommendation

**D5. Learning-curve points and schedule.**
- *Recommended:* q ∈ {1/8, 1/4, 1/2, 1}, a separate run per point, the same number of epochs
  at every point.
- *Alternatives:* add q = 1/16; or a fixed number of optimizer steps instead of fixed epochs.
- *User choice:* accept the recommendation

**D6. Seeds.**
- *Recommended:* 1 seed for the pilot. Then 3 seeds at q = 1 for full, restricted and matched
  (the compositional comparison), and 1 seed at the smaller q. That is 3 × 3 + 3 × 3 = 18
  runs. That is a few B200-hours with LoRA; with full fine-tuning, mostly checkpoint I/O.
- *Alternative:* 3 seeds everywhere, 36 runs.
- *User choice:* accept the recommendation

**D7. Counterfactual evaluation in phase 2.**
- *Recommended:* date swaps (E2) now, and genre swaps (E3) deferred to phase 3 because they
  need rewriting.
- *Alternative:* build header-form genre swaps now as well.
- *User choice:* accept the recommendation

**D8. Baselines to score.**
- *Recommended:* Talkie-1930-base in our format, plus Talkie-IT in its own template.
- *Optional:* Talkie-web-base, which is cheap since scoring only, and sets up the later
  vintage-vs-modern control.
- *User choice:* score all three models.
- *Decided* (user, 2026-12-21): Talkie-1930-base and Talkie-web-base in format D1, and
  Talkie-IT in its own template.
