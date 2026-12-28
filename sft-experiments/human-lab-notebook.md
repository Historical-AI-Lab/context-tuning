# Human lab notebook for sft experiments

We want to test whether it's possible to produce models that can be steered to have a specific persona or vantage point. The domain we explore is English-language writing between 1831 and 1930, with primary metadata categories of "genre" and "period." We also consider audience (juvenile or adult), authorial occupation, nationality, and gender as secondary categories.

The plan is to test two different ways of making models more steerable: continued pretraining and supervised fine-tuning. We are interested in assessing not only whether these approaches reduce bias, but how they affect variance within and between categories.

Our overall experimental plan, at this early stage, is in paper-inspiration.md.

## Sat Dec 19

Created sft-experiments, and wrote preparing-for-sft.md, which details the a process we're going through today to plan an initial sft experiment. Some back-and-forth conversation with Claude about this is also preserved in grid-proposal.md.

In particular, we decided on a grid of 5 periods and 12 top-level genre groups, creating 60 cells that can be trained on or held out.

An important decision was to split the "treatise" genre into two groups. The larger is composed of scientific, medical, and engineering treatises. These we keep in the grid, and hold out. There's also a "rump" group of treatises too miscellaneous to clearly characterize. These we will not consider part of the experimental "grid." They'll be included in training for all experiments, along with other miscellaneous works.

Here's the grid itself, copied over from the assistant lab notebook:

The cells (also in `holdout_cells.yaml`; J = held out of both, S = SFT only, C = CPT only):

| Genre group | 1831–50 | 1851–70 | 1871–90 | 1891–1910 | 1911–30 |
|---|---|---|---|---|---|
| essays & oratory | | C | | S | |
| fiction | | S | | C | |
| government | C | | | | S |
| history | | | | C | S |
| instruction | S | | C | | |
| law | | | J | | |
| life writing & travel | | J | | | |
| periodical | | | J | | |
| poetry & drama | | | | | J |
| politics | J | | | | |
| religion | J | | | | |
| scientific & technical treatise | | | | S | C |

Counts of eval and train pairs per cell are in `data/holdouts_report.md`.

## Sun Dec 20

In order to write the SFT training code, we had to gather information about Skipjack:

Slurm, 8 × B200 nodes (179 GiB each), a 3-day limit, shared Weka scratch, driver 595.71 (CUDA ≤ 13.2), about 343 GB of node-local NVMe in `$TMPDIR`, and Hugging Face reachable from compute nodes.

Other decisions are recorded in phase2-plan.md. Most importantly, we're doing counterfactual evaluation as well as regular loss. In other words, we will test versions of the instruction that have the wrong date. So as we train we will know whether the model is just learning question format or learning the specific sort of metadata dependencies we're trying to teach.

## Mon Dec 21 - Wed Dec 23

My recording gets spotty here, but on Dec 22 we learned that the base models already respond to dates: the correct answer gets less probable as an incorrect prefixed date gets further away.

On Dec 23, we learned that LoRA increases this dose-response effect, and also makes correct answers generally more probable. Basically, the experiment does seem to work. But we are testing this on the dev set so far, we have not yet stabilized the learning rare and moved to the eval set. A couple of bullet points from Opus:

- "Compared with the base on the same dev questions, it predicted all 418 answers better, and the date effect rose about 2.6-fold.
- "More than one epoch overfits. The date effect keeps growing even as prediction gets worse, so it can't be used alone to pick a model."

We made the decision to stick with one epoch, for all sizes of training data. One epoch worked best for the whole dataset, and we are not attempting to separately optimize each stage. The point of doing that would be to separate "how much data" and "how much training," but that distinction is not a research question we are pursuing; the only real point of the learning curve is to know whether we hit a ceiling early, or whether more (of something: either training or data) might continue to help.

I decided to use LoRA for SFT on the naturalistic dataset. There is evidence that it actually works better.

## Thurs - Sat, Dec 24 - 26

Instead of proceeding to do the actual SFT matrix, I paused to rethink the larger context of this experiment and write situate/main-experimental-plan.md. We might still eventually proceed with naturalistic SFT, but it would be understood in a larger context and parts of it might need to wait for eval code to get written.

## Sun, Dec 27

We resume work with the new master plan.

Submitted a grid of seven jobs to train model H across the learning curve, with three seeds at the largest size.
