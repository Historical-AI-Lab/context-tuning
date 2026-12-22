# Skipjack jobs

The only cluster-specific code. Paths and Slurm settings are in `common.sh`.

## Once

1. Copy the code and data from the Mac. `instances.parquet` is gitignored, so use rsync,
   not git:
   ```bash
   rsync -av --exclude runs/ --exclude __pycache__ sft-experiments/ skipjack:context-tuning/sft-experiments/
   rsync -av --exclude .git ../talkie/ skipjack:talkie/
   ```
2. On the login node: `bash ~/context-tuning/sft-experiments/jobs/setup_env.sh`
3. `sbatch ~/context-tuning/sft-experiments/jobs/stage_weights.sbatch`
   This downloads the three models into scratch, writes the bf16 safetensors and records
   SHA256s.

## Bring-up (plan §9, step 5)

- `sbatch jobs/gpu_tests.sbatch`: tests 10–11, the CPU suite, and `nvidia-smi topo -m`
- `sbatch jobs/score_baselines.sbatch`: E1 and E2 for Talkie-1930-base, Talkie-IT and
  Talkie-web

## Runs

- `sbatch jobs/lora_pack.sbatch jobs/runs_pilot.txt`
- `sbatch jobs/lora_pack.sbatch jobs/runs_matrix.txt`, after the pilot fixes epochs and LR

Re-submitting a list resumes unfinished runs. Outputs go to `~/scratch_ssci-tunder/sft-runs/`.
Copy `manifest.json`, `train_log.jsonl` and `eval/` back into the repo; leave the adapters in
scratch.
