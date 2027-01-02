# CPT training (phase VI)

This code continues pretraining Talkie 13B on the corpus in `../data/` (see `../data/README.md`
and `../plan.md`). It does full fine-tuning with FSDP over several GPUs of one node. The sequence
of runs, the schedule and the pilot follow `../../sequence-of-training.md`.

The model, the FSDP2 sharding, AdamW, the bf16 model files, the resume state and the sharded
scoring all come from `sft-experiments/sfttrain/` (`train_fsdp.py`, `model_ext.py`, `data.py`).
That code is imported, not copied. The package finds it through `$SFT_ROOT`, or else at
`../../sft-experiments`.

## Runs

| Run | Config | Variant | Data | Models | Dev scored under |
|---|---|---|---|---|---|
| 1 | `configs/cpt_metadata.yaml` | metadata | X, then Y | E, F, F′, I | metadata, metadataless, mismatched |
| 2 | `configs/cpt_metadataless.yaml` | metadataless | X, then Y | C, D, D′ | metadataless, metadata, mismatched |
| 3 | `configs/cpt_model_g.yaml` | model_g | X, then Y | G | model_g, metadata, metadataless, mismatched |
| 4a | `configs/cpt_metadata_rep.yaml` | metadata | Y, then X | replicate of E | metadata, metadataless, mismatched |
| 4b | `configs/cpt_metadataless_rep.yaml` | metadataless | Y, then X | replicate of C | metadataless, metadata, mismatched |
| – | `configs/cpt_smoke.yaml` | metadata | 3.8M tokens | bring-up only | metadata, metadataless, mismatched |

D, D′, F, F′, G and I are SFT runs on top of these. Each run's `ckpt/final.safetensors` becomes
the `checkpoint:` of those SFT configs.

- **X and Y.** X is the stored stream up to the step boundary where 1.0B text tokens have been
  seen (540,416 instances, 1,000.4M tokens, step 2111). Y is the rest (540,160 instances,
  1,000.0M tokens), less the last 170 instances, which make a short batch and are dropped from
  every run. The two halves are passage-disjoint, not volume-disjoint: the stratified order
  spreads each volume's windows across the stream.
- **The replicate corpus** (`../data_rep/`, built by `cpttrain/replicate.py`) holds Y then X,
  each half in a fresh stratified order (seed `cpt-order-replicate-20270101`). Every instance
  keeps its prefix from `../data/`. Runs 4a and 4b read the same files, so they see the same
  passages in the same order. Its manifest records where the first half ends. The build takes
  about 2 minutes and 24 GB of memory. Built from the current `../data/`, the order hash is
  `46e0ec368249180e1ec7805308e5dd969c05f52106cc06fbbc231af613f4a6f4`.
- **Runs 4a and 4b** are first submitted with `--stop-at-half`, which saves the model and the
  full state at the end of Y and exits. Submitted again without it, they finish from there.

## What a run does

- **Instances.** Each instance is `[EOT] + encode_ordinary(prefix) + encode_ordinary(text)`.
  - The loss falls on the text tokens only (`n_prompt = 1 + n_prefix_tokens`).
  - There is no closing EOT.
  - Each instance is one row, right-padded. Instances are never packed.
- **Leakage.** Attention is causal within a row, so no instance can see another's prefix
  (plan §5.4). A test checks that a row's scores are the same alone as in a mixed batch.
- **Alignment.** Text shards and prefix shards are paired by file name.
  - They must hold the same contiguous shard numbers and the same row counts.
  - Every row's `instance_id` must match.
  - Every instance's token counts must equal the stored `n_prefix_tokens` and `n_text_tokens`,
    which catches a wrong tokenizer.
- **Order.** Nothing shuffles.
  - Step *s* takes rows `[s·256, (s+1)·256)` of the shards concatenated in file order.
  - `--total-tokens N` stops at the first step that reaches N text tokens. A shorter run is
    therefore a prefix of the stream, but its id and learning-rate schedule are its own.
  - `train_log.jsonl` records each step's rows and its first and last `instance_id`.
- **Schedule** (warmup, stable, decay). All token counts are text tokens.
  - The stream is 2,000.4M text tokens in 4,221 steps of 256 instances (about 474k tokens).
  - Peak lr 1e-5 until the pilot chooses. Linear warmup from 0 over 40M tokens (85 steps).
    The peak holds to 1.8B (step 3799), then decays linearly to 0.1× the peak at the last step.
  - AdamW (0.9, 0.95), weight decay 0.01 on matrices only, gradient clipping at 1.0.
- **Saves.** A bf16 model (26.5 GB) at each milestone, with a `.json` beside it giving its step
  and tokens:

  | Label | Step | Text tokens |
  |---|---|---|
  | `tok0040M` | 85 | 40.3M (end of warmup) |
  | `tok0100M` | 211 | 100.0M (where the pilot stops) |
  | `tok0200M` | 422 | 200.0M |
  | `tok0500M` | 1056 | 500.4M |
  | `half` | 2111 (runs 1–3), 2110 (4a, 4b) | end of the first half: 1,000.4M (X) or 1,000.0M (Y) |
  | `tok1800M` | 3799 | 1,800.4M (last model before the decay) |
  | `final` | 4221 | 2,000.4M |

  Sharded fp32 state (about 160 GB) is written every 200M tokens, when `--max-minutes` runs
  out, and at a stop.
- **Stopping and resuming.** `--stop-at-tokens N` (or `--stop-at-half`) saves the model and the
  state at that milestone and exits. The learning-rate schedule is still the full run's, and the
  stop point does not enter the run id. So re-running without the flag continues the same run,
  bit for bit as if it had never stopped (tested).
- **Cooldown branches.** `--cooldown-tokens N` loads the run's saved state and trains on the
  next N tokens of the stream with the lr falling linearly from its current value to 0.1× the
  peak. It writes only a log and dev scores, to `<run id>-cool<N>/`, and leaves the run's own
  folder untouched. It exists for the pilot.
- **Dev evaluation.** The run scores all 10,985 dev instances at the start (`tok0000M`) and at
  every save, under each variant in the table above.
  - `mismatched` is the metadata prefix with every printed value replaced by a wrong one
    (`cpttrain/mismatch.py`, written to `../data/mismatched/`). A date moves to a year in a
    different period, drawn from the dev years. Every other field gets a different value drawn
    from the dev values, weighted by frequency. Empty prefixes stay empty.
  - `eval/<label>/dev_scores.parquet` has one row per instance and variant.
  - `summary.json` gives loss per token and bits per character for each variant. It also gives
    the information gain of each prefix over the empty one, and the discrimination: the metadata
    prefix against the mismatched one, leaving out empty prefixes. Both are in bits per
    character (positive means the right prefix helped), overall, by period and by printed field.

## The learning-rate pilot

`jobs/cpt_pilot.sbatch` (an array of three 4-GPU jobs) trains run 1 with peak rates 5e-6, 1e-5
and 2e-5.
- Each candidate follows the production schedule and stops at 100M tokens (step 211) with its
  state saved.
- It then runs a throwaway 20M-token cooldown from that state (43 steps) and scores dev.
- Compare at `eval/tok0100M/` and at `<run>-cool20000000/eval/final/`:
  - metadataless bpc against `tok0000M`, to check for forgetting;
  - metadata bpc;
  - `discrimination_bpc`.
- A candidate scored at the peak rate looks worse the higher its rate. The cooldown scores
  compare them fairly.
- Then set `lr:` in the five production configs to the chosen rate and submit run 1. A stopped
  run has the same id as the full run, so run 1 resumes from the chosen candidate's state at
  100M. Delete the other two candidates' folders.

## Tests and dry run

```bash
cd cpt/train
/Users/tunder/Dropbox/python/py310hf/bin/python3 -m pytest tests -q
```

There are 21 tests. They use synthetic shards, the real tokenizer and the tiny model, run under
torchrun with 1 or 2 CPU processes, and take about a minute. They cover:
- alignment failures;
- the instance format and loss mask;
- the no-shuffle order, token budgets, the dropped last batch and the halves;
- the token-based schedule;
- leakage between rows;
- mismatched prefixes;
- the replicate corpus: halves swapped, the same order for both variants, prefixes kept;
- agreement with a plain training loop;
- resume and pause, bit for bit;
- stopping at a milestone and continuing, bit for bit, with the schedule unchanged;
- a cooldown branch, which leaves its source untouched;
- the `half` save on the replicate corpus;
- saves, dev evaluation and discrimination.

On 2027-01-01 a dry run with the tiny model on the real shards completed for all three
variants: 3 steps, a mid-run save, a final save, and dev scores at all three points. The same
day, an audit found all 111 shards aligned in every variant, with the longest instance at
2,007 tokens.

## Skipjack (nothing submitted yet; needs the user's go-ahead)

1. Sync the code. `sft-experiments/jobs/sync_to_skipjack.sh` copies sfttrain and talkie. Then
   copy this folder, adding `--data` for the 3.7 GB corpus (which now includes
   `mismatched/`):
   ```bash
   bash cpt/train/jobs/sync_to_skipjack.sh ssci-tunder@login01.schmidtsciences.jhu.edu --data
   ```
   The venv and staged weights are the SFT ones (`jobs/setup_env.sh`, `stage_weights.sbatch`).
2. `sbatch jobs/cpt_tests.sbatch`: runs the test suite and counts the uploaded shards
   (1 GPU, 30 min).
3. `sbatch jobs/cpt_smoke.sbatch`: runs 8 real steps on 4 GPUs with saves and dev scores.
   It repeats them stopped at the mid-run save, branched into a cooldown and resumed, and the
   resumed run must match exactly. It reports seconds per step and peak memory. Delete
   `$CPT_RUNS/smoke*` afterwards (about 270 GB).
4. After the smoke job, adjust `micro_batch_size`, the number of GPUs or `MAX_MINUTES` if
   needed, then run the pilot:
   ```bash
   sbatch --array=0-2 jobs/cpt_pilot.sbatch
   ```
5. Choose the rate (see "The learning-rate pilot"), set `lr:` in the five production configs,
   sync again, and submit runs 1–3, each as a chain of 12-hour jobs:
   ```bash
   sbatch --array=0-3%1 -J cpt-E jobs/cpt_run.sbatch configs/cpt_metadata.yaml
   sbatch --array=0-3%1 -J cpt-C jobs/cpt_run.sbatch configs/cpt_metadataless.yaml
   sbatch --array=0-3%1 -J cpt-G jobs/cpt_run.sbatch configs/cpt_model_g.yaml
   ```
6. If there is room for a fourth run, build the replicate corpus on Skipjack and check that it
   prints the order hash above. Then run 4a and 4b to the half:
   ```bash
   sbatch jobs/cpt_build_replicate.sbatch
   sbatch --array=0-2%1 -J cpt-E-rep jobs/cpt_run.sbatch configs/cpt_metadata_rep.yaml --stop-at-half
   sbatch --array=0-2%1 -J cpt-C-rep jobs/cpt_run.sbatch configs/cpt_metadataless_rep.yaml --stop-at-half
   ```
   To finish them later, submit the same lines without `--stop-at-half`.

**Cost.** This is an estimate; the smoke job will replace it.
- One full run processes about 2.0B training tokens. Dev scoring adds the equivalent of about
  0.1–0.15B more: 8 evaluations of 3–4 prefix variants, forward passes only.
- At 6 × 13B FLOPs per token, plus recomputation, that is about 2.3e20 FLOPs.
- At about 40% of a B200's bf16 peak, that is about 70 GPU-hours.
- So each run takes 18 hours or more on 4 GPUs: two or three 12-hour jobs.
- The pilot adds 3 × 120M tokens: about 13 GPU-hours.
- Runs 4a and 4b cost half a run each to the half, and half again to finish.

**Disk** (in `~/scratch_ssci-tunder/tunder/cpt-runs/`).
- Each full run writes 7 models (185 GB) and 160 GB of state.
- The pilot holds three states and six models (about 640 GB) until the two rejected candidates
  are deleted.
- Runs 4a and 4b keep their state at the half (160 GB each) until they are finished.
- The state is useless once a run has finished, but nothing deletes it.
- Copy `manifest.json`, `train_log.jsonl` and `eval/` back into the repo.
