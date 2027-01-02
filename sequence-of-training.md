# Proposed sequence of work, Phase VII

In our overall plan (which you don't have to read right now), Phase VII calls for an inventory of model training runs to be written.

We're at that stage now. We have 2 billion tokens ready for continued pre-training and 10,000 instruction/response pairs ready for supervised fine-tuning. Now we have to plan training runs.

## CPT runs

We're going to start with these, because they might take a while to get through the queue.

I want to address questions about uncertainty and robustness. But this project is not actually seeking to make historical claims about English-language writing 1831-1930. It's mostly taking a fixed sample of that archive, and making claims about the effects of different training methods. So we're not going to try to construct, for instance, multiple author-disjoint training samples. Doing that would be appropriate, if we wanted to assess uncertainty about our representation of the period. But if we're interested in uncertainty about the effects of methods on a given sample, shuffling the order of training instances or constructing instance-disjoint samples should be adequate.

We also aren't quite sure how many full 2-billion token CPT runs on a 13B model we're going to be able to get through Skipjack's queue. We need to do at least three:

1. One on the full dataset, with all metadata (E).
2. One on the full dataset, without metadata (C).
3. And one for model G, which has metadata witheld for the "J" and "C" cells only.

Assuming we're able to get all three of those through the Skipjack queue, what do we do next? Here I consulted Astra 6.3 for advice, which follows. Sections by Astra are marked (Astra)

### Allocating the fourth run (Astra)

Our first priority is to complete three runs of 2B tokens apiece. If we can get the equivalent of a fourth run through Skipjack's queue, we'll divide it between E and C. What we most want to replicate is **the difference between E and C**. It's quite possible that both models fluctuate appreciably across training runs while the difference between them remains stable.

We'll shuffle the corpus and divide it at a passage boundary as close as possible to 1B tokens, calling the two halves X and Y. We'll count only authentic text tokens toward the budget, so that differences in prefix length don't change the passages included in a checkpoint.

| Run | CPT condition | First 1B tokens | Second 1B tokens |
|---|---|---|---|
| 1 | E, metadata conditioning | X | Y |
| 2 | C, empty context header | X | Y |
| 3 | CPT for G, date and genre withheld in J and C cells | X | Y |
| 4a | E, metadata conditioning | Y | X if extended |
| 4b | C, empty context header | Y | X if extended |

For 4a and 4b we'll reverse the order of the halves and give each half a fresh shuffle. We'll use exactly the same passage order within each pair of E and C runs. In run 3, we'll use the same metadata as in run 1 except for the deliberate omissions in the holdout cells.

**As implemented (2027-01-01).** See `cpt/train/README.md` for details.
- **The corpus is already shuffled.** The stored CPT stream is in a seeded stratified order: every prefix of it is a stratified sample of period × genre group. So X and Y are cut from it directly rather than from a new shuffle.
  - X is the stream up to the step boundary where 1.0B text tokens have been seen: 540,416 passages, 1,000.4M tokens.
  - Y is the rest: 540,160 passages, 1,000.0M tokens. The last 170 passages make a short batch and are dropped from every run.
  - So runs 1–3 need no new data.
- **The halves are passage-disjoint, not volume-disjoint.** The stratified order spreads each volume's windows across the stream, so most volumes appear in both halves. That fits the inference target above, but the write-up should say "passage-disjoint."
- **The "fresh shuffle" for 4a/4b** is a new stratified order within each half, built the same way with a new seed. It is written out as a reordered copy of the corpus (`cpt/data_rep/`, about 3.7 GB), which 4a and 4b both read.
  - Simply reversing the stored order would also put Y first, but it would keep neighbouring passages together. 4a/4b would then see mostly the same batches, only in the opposite sequence, which is less variation than intended.
- **Every passage keeps its metadata prefix**, including which fields are printed, in every run.
- **The halfway checkpoint is labelled `half`** in all five runs: the end of X in runs 1–3, the end of Y in 4a/4b.
  - 4a and 4b are first submitted to stop there, saving model and optimizer state.
  - Submitted again, they finish on the same schedule, bit for bit as if uninterrupted.

At 1B tokens we'll compare E − C on X (runs 1 and 2) with E − C on Y (runs 4a and 4b), using the same held-out evaluation examples. This gives us a check on the joint effects of passage selection and order. It won't tell us how much variability to expect across independent archives.

If the two estimates differ enough to change our interpretation, or if compute permits, we'll resume 4a and 4b and finish both. At 2B tokens the two pairs will have seen the same passages in different orders. We'll give replication of this comparison priority over a second run for G.

### Choosing a learning rate (Astra)

[Talkie's original announcement](https://talkie-lm.com/introducing-talkie) reports 260B tokens of pretraining. Our 2B tokens add about 0.77% to that total. The model is already familiar with the historical material in broad terms. The principal novelty is the metadata prefix.

We haven't established Talkie's final learning rate from the public release materials. We can inspect the top-level keys and any hyperparameter dictionaries in the original [final.ckpt](https://huggingface.co/talkie-lm/talkie-1930-13b-base/blob/main/final.ckpt). It would also be worth asking the Talkie team about the original optimizer, peak and terminal learning rates, decay schedule, global token batch size, and their recommendation for a short CPT run. Since we'll be initializing a fresh optimizer, even a known terminal learning rate would have limited value on its own.

There are several useful precedents. [Ibrahim et al.](https://arxiv.org/abs/2403.08763) studied rewarming and then decaying the learning rate at scales up to 10B parameters, with considerably larger training budgets than ours. [BioMistral](https://arxiv.org/html/2402.10373v1) used AdamW and a learning rate of 2e-5 to adapt a 7B model on a 3B-token medical corpus. [Databricks](https://www.databricks.com/blog/characterizing-datasets-and-building-better-models-continued-pre-training) experimented with linear warmup, a constant learning rate, and a final cooldown on Llama 2 models, including 13B. Their results suggest that the best learning rate depends on the dataset.

### Provisional schedule for full-parameter CPT (Astra)

| Hyperparameter | Starting value |
|---|---|
| Optimizer | AdamW |
| Peak learning rate | 1e-5, subject to pilot |
| Adam betas | 0.9, 0.95 |
| Weight decay | 0.01 |
| Gradient clipping, maximum norm | 1.0 |
| Global batch size | Approximately 250K–500K tokens per optimizer step |

We'll use a warmup–stable–decay schedule. The values below assume the provisional peak learning rate.

| Authentic tokens processed | Learning rate and checkpoints |
|---|---|
| 0–40M | Warm up linearly from 0 to 1e-5. Save at 40M. |
| 40M–1.8B | Hold at 1e-5. Save at 100M, 200M, 500M, 1B, and 1.8B. |
| 1.8B–2B | Decay linearly to one-tenth of the peak rate. Save at 2B. |

This gives most passages the same learning rate and lets us pause 4a and 4b halfway through the full schedule. **We won't start a cooldown as we approach 1B.** The halfway comparison uses intermediate checkpoints on both sides. Saving at 1.8B also lets us see how discrimination changes over the final cooldown.

For any run we might resume, we'll save the model, optimizer, scheduler, random-number generator states, and position in the passage sequence.

**As implemented (2027-01-01).**
- **Batch.** 256 passages per optimizer step, about 474K authentic tokens. The 2.0B-token stream is 4,221 steps.
- **Warmup and decay.** Warmup takes 85 steps. The peak holds through step 3799 (1.8B tokens). The decay to 0.1× is linear over the last 422 steps.
  - A square-root-shaped decay has been reported to beat a linear one. It would be an easy change, but isn't needed for this plan.
- **Saves.** Models are saved at steps 85 (40M), 211 (100M), 422 (200M), 1056 (500M), 2111 (`half`; 2110 in 4a/4b), 3799 (1.8B) and 4221 (2.0B), each about 26.5 GB in bf16.
- **Resume state.** Full state (about 160 GB) is saved every 200M tokens, at the 12-hour job limit, and at a requested stop.
  - Nothing in the CPT runs is random (no dropout, a fixed passage order), so the position in the stream and the optimizer state are all a resume needs.
- **Disk.** Each full run leaves about 185 GB of models.

### Learning-rate pilot (Astra)

We'll start run 1 by training three candidates from the same Talkie checkpoint on the same first 100M tokens of X, with peak rates of 5e-6, 1e-5, and 2e-5. We'll hold passage order, metadata sampling, warmup duration, and other optimizer settings constant.

We'll check three things on the dev set using direct passage prediction.

1. **Unconditioned log likelihood.** Is the model losing its ability to predict historical prose with an empty context header?
2. **Correctly conditioned log likelihood.** Is it getting better at predicting the prose when supplied with the right metadata?
3. **Discrimination.** Does the correct prefix improve prediction relative to a mismatched prefix?

Selecting solely on discrimination could favor E in the subsequent comparison with C. We'll look for stable training, satisfactory language modeling with an empty header, and evidence that the model is learning to use the prefix. A short pilot should help us rule out unsuitable rates even if it can't establish the optimum at 2B tokens.

We'll resume the selected candidate at 100M and use the same schedule across all CPT conditions.

**Throwaway cooldowns (added 2027-01-01).** At 100M all three candidates are still at their peak rate. While the rate is held, a higher rate tends to show higher loss, and the benefit appears only once it decays, so comparing the candidates there would favour the lowest rate.
- From each candidate's saved state at 100M, we'll run a short linear decay to 0.1× its peak over the next 20M tokens (43 steps). We'll score it on the dev set and then discard it.
- We'll compare the candidates on both the 100M scores and the cooldown scores, giving more weight to the cooldown.
- The selected candidate then resumes from its untouched 100M state.

**Mismatched prefixes (added 2027-01-01).** For check 3, each dev passage's metadata prefix keeps the fields it prints, and every printed value is replaced by a wrong one.
- A date moves to a year in a different period (1831–50, 1851–70, …), drawn from the dev years in proportion to how often each is printed.
- Every other field gets a different value drawn from the dev values, weighted by frequency. Audience and gender have two values, so they simply flip.
- Passages with an empty prefix are left out of discrimination.
- A wrong date can be as little as a year away if it crosses a period boundary (1890 → 1891). That makes date discrimination conservative. A minimum gap could be added later if needed.
- All five runs score the dev set under the correct, empty and mismatched prefixes at every save. Run 3 also scores its own prefixes, with Date and Genre withheld in the holdout cells.

**Budget.** The two unused candidates add 200M tokens and the three cooldowns 60M, together about 4.3% of the minimum 6B-token budget. Including the pilot, the three main runs cost 6.26B tokens, the paired halfway replication brings us to 8.26B, and completing both replications brings us to 10.26B.
- Disk is tighter than compute. Until the two unused candidates are deleted, the pilot holds three resume states and six models, about 640 GB.

## SFT runs (Astra, and outside scope for CPT agent)

Our preliminary results favor one epoch of LoRA. We'll keep subset membership fixed at each point on the learning curve and use three seeds for the full-size runs. We'll verify which sources of randomness the training code actually varies, including LoRA initialization, dropout if enabled, and example order within each interval between checkpoints. For metadata-conditioned runs we'll also vary which fields are expressed across seeds, matching those choices across comparable conditions within a seed.

For the comparison after SFT, we'll apply the same three seeds to C and E, producing D′ and D from C and F′ and F from E. If we complete both CPT replications, each resulting SFT condition will have six models in **two groups of three**. We'll report variation within each CPT checkpoint separately from differences between the two checkpoints.

## Training authorship embeddings (Astra, and outside scope for CPT agent)

While the first CPT run is in the queue, we'll develop the contrastive authorship embeddings for RQ6. Positive pairs will come from the same author, preferably from different works. Negative pairs will mix random passages by different authors with more difficult pairs matched on period, genre, or proximity in semantic embedding space.

Before training, we'll reserve authors for a validation task. Given two passages matched for period and genre, can the embedding model distinguish passages drawn from different works by the same author from passages by different authors? We'll also try a stricter version matched for topic. This will help us judge how much confidence to place in the embedding model as a measure of individual variation in RQ6.
