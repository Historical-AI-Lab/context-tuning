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

## Runs

- `sbatch jobs/lora_pack.sbatch jobs/runs_pilot.txt`
- `sbatch jobs/lora_pack.sbatch jobs/runs_matrix.txt`, after the pilot fixes epochs and LR

Re-submitting a list resumes unfinished runs. Outputs go to `~/scratch_ssci-tunder/tunder/sft-runs/`.
Copy `manifest.json`, `train_log.jsonl` and `eval/` back into the repo; leave the adapters in
scratch.
