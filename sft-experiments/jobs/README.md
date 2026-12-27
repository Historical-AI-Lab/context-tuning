# Skipjack jobs

The only cluster-specific code. Paths and Slurm settings are in `common.sh`.
Everything on Skipjack lives under `~/scratch_ssci-tunder/tunder/`.

## Once

1. Commit, then copy the code and data from the Mac. Some data files are gitignored, so this
   uses rsync, not git:
   ```bash
   bash sft-experiments/jobs/sync_to_skipjack.sh USER@LOGIN-HOST
   ```
   It also writes `SOURCE.json` (the commit ids, and whether tracked files had uncommitted
   edits), which every run manifest records. Run it again after any code change.
2. On the login node: `bash ~/scratch_ssci-tunder/tunder/context-tuning/sft-experiments/jobs/setup_env.sh`
3. `sbatch ~/scratch_ssci-tunder/tunder/context-tuning/sft-experiments/jobs/stage_weights.sbatch`
   This downloads the three models into scratch, writes the bf16 safetensors and records
   SHA256s.

## Bring-up (plan §9, step 5)

- `sbatch jobs/gpu_tests.sbatch`: tests 10–11, the CPU suite, and `nvidia-smi topo -m`
- `sbatch jobs/score_baselines.sbatch`: E1 and E2 for Talkie-1930-base, Talkie-IT and
  Talkie-web
- `sbatch jobs/full_ft_test.sbatch`: test 13, full fine-tuning on 2 GPUs, and the topology

## Runs

**Ask for one GPU at a time unless a run needs more.** Submit independent runs as an array of
one-GPU jobs with a short time limit, like `pilot_1epoch_array.sbatch`. On 2026-12-22 four
tasks in one 4-GPU job were given a start two days away; as an array, the same evening.

- `sbatch jobs/lora_pack.sbatch jobs/runs_pilot.txt`
- `sbatch jobs/pilot_1epoch.sbatch`: the untouched base scored on the dev slice, beside
  one-epoch LoRA at three learning rates (4 GPUs, one task each)
  - `sbatch jobs/pilot_1epoch_array.sbatch`: the same four tasks as separate one-GPU jobs,
    which start sooner when the queue is full. Use one version or the other, never both.
- `sbatch jobs/rescore_tokens.sbatch`: per-token scores for the base and the LoRA pilot
  checkpoints, which were scored before token scores were kept (1 GPU, no training)
- `sbatch jobs/full_ft_array.sbatch jobs/runs_full_pilot.txt`: the full fine-tuning pilot, one
  2-GPU job per line of the list, with no resume state (about 27 GB per run). Prefer this.
- `sbatch jobs/full_ft.sbatch jobs/runs_full_pilot.txt`, after `full_ft_test` passes: one run
  after another, each over all the job's GPUs (4 by default, 2 is enough)
- `sbatch jobs/model_h_array.sbatch`: **Model H** (main plan, phase I). Task 0 scores the
  untouched base on the eval set in H's layout; tasks 1-6 train the six runs of
  `runs_model_h.txt` (`configs/sft_lora_h.yaml`) and score each on the eval set. One GPU each,
  90 minutes. Run ids start `H-`.
- `runs_matrix.txt` (18 runs, with restricted and matched sets) is superseded by the main plan:
  H uses the full set only, and held-out cells move to the structured dataset.

Re-submitting a list resumes unfinished runs. Outputs go to `~/scratch_ssci-tunder/tunder/sft-runs/`.
Each full fine-tuning run leaves about 190 GB there: a 26.5 GB model (`ckpt/`) and ~160 GB of
resume state (`state/`), which is useless once the run has finished. Nothing deletes it for you.
Don't sync code changes while runs are queued: they read the code when they start.
Copy `manifest.json`, `train_log.jsonl` and `eval/` back into the repo; leave the adapters in
scratch.
