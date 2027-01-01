# Assistant lab notebook for sft experiments

Claude writes here; the user writes in `human-lab-notebook.md`, which Claude does not edit.
Each entry records the decisions made in a session, who made them, and why, with pointers
to the files holding the detail. Plans (`grid-proposal.md`, `stage1b-plan.md`) keep the
working argument. This notebook keeps the outcome, so that a later session, or a methods
section, can start here.

---

## 2026-12-19 to 2026-12-20: the genre × period grid and the holdouts (tasks 1a, 1b)

Source tasks: `preparing-for-sft.md` §1. Input: 9,847 instruction/answer pairs from
`sft/work/4/pairs.jsonl`.

### 1. The grid: 12 genre groups × 5 twenty-year periods

- **Periods:** 1831–50, 1851–70, 1871–90, 1891–1910, 1911–30. The SFT sample was drawn flat
  by decade, so periods are nearly equal (about 1,800–2,150 pairs each). Thin coverage early
  in the century is a problem for the CPT corpus, not for SFT.
- **Genres:** `sft/`'s 21 `genre_top` labels range from 1,359 pairs (treatise) down to 71
  (diary). They are grouped as follows (user decisions; detail in `grid-proposal.md`):

  | Group | Members |
  |---|---|
  | scientific & technical treatise | treatise, STM part only (see §2) |
  | instruction | textbook, guide, reference |
  | politics | politics |
  | law | law |
  | life writing & travel | biography, letters, diary, travel |
  | essays & oratory | essays, lectures, speeches, miscellany |
  | government | government |
  | poetry & drama | poetry, drama |
  | religion | religion |
  | fiction | fiction |
  | history | history |
  | periodical | periodical |
  | *(unassigned)* | none, tie, rump treatise |

  - Drama joined poetry because much of it is verse.
  - Travel joined life writing rather than history: first-person narrative.
  - Speeches stayed with essays and lectures.
  - Law and government stayed separate.
- **Balance:** groups range from 531 pairs (periodical) to 848 (instruction). The smallest
  cell is periodical 1871–90, at about 100 pairs and 41 volumes.
- **Unassigned pairs** (1,039) are part of no cell. They are trained on in every run, never
  held out, and still serve date conditioning.
- **Caveat for the paper:** only 43% of questions name a genre in their metadata, while 78%
  name a date. A cell is a design category, not always a handle the model sees.

### 2. Splitting "treatise"

**Why** (user): "treatise" as a whole would sound unacceptably diffuse when describing the
grid in a paper. Size was not the problem.

**Rule** (`treatise_split.py`):
- **Basis:** a treatise is scientific, technical or medical (STM) if its predicted LC class
  (`genre/metadata_slim.parquet`, `topic_or_subject_gen`, median confidence 0.998) is
  SCIENCE, MEDICINE or TECHNOLOGY.
- **Vetoed:** 43 volumes, mostly travel and exploration narratives filed as SCIENCE, plus
  biographies and religious tracts.
- **Excluded from TECHNOLOGY:** 9 volumes (economics, business, exhibitions).
- **Added:** 5 misfiled science or engineering volumes (a porpoise paper, glassmaking,
  telegraph signals, ordnance, an experimental psychology study).
- **Agriculture** stays out (user).
- **Form of the lists:** every list is barcodes, audited by hand on the 539 treatise
  volumes in this set. They don't carry over to the CPT corpus.

Title keywords alone were tried first and failed: specialist titles name a taxon, not a
discipline.

**Result:** STM treatise has 796 pairs from 326 volumes. The rump, 563 pairs, becomes
unassigned.

**Genre labels are never altered; only what a question mentions changes** (user). The
reason: if non-science books keep being called "treatises" in prompts, a model trained
with STM cells held out would learn that "treatise" does *not* mean science. So the rump
loses the word:
- 129 questions edited, recorded old-and-new in `data/question_edits_v1.csv`;
- 25 had `genre: treatise` deleted from a `{…}` header (7 headers then emptied and were
  dropped);
- 4 bare `Context: a treatise.` lines dropped;
- 97 had "treatise" → "book" in prose (user's choice of word);
- 3 reworded by hand;
- 1 kept, where the word is the question's subject ("How do a treatise, an essay, a
  tract… differ?").

Questions in other genres that say "legal treatise" etc. were left alone (user).

This is the first **variant** of the mention layer, `v1`. Later variants add their own
`question_<v>` / `mentioned_<v>` / `grid_genre_<v>` columns and edits file, and never touch
the originals.

### 3. `referent_date` is renamed `voice_date`

In `sft/` (`production-codebook.md`), `referent_date` is "the date of the voice, not the date
of the events described". It defaults to first publication and differs only when the words
were written at another time: translations, reprinted essays, quoted letters and
dispatches. Stage 2 states this year in the question; the model never sees the
publication date.

The user suspected that "referent" was a misnomer, and it is: it suggests the date of what
is *referred to*, which is the opposite. So:
- **Renaming:** in `sft-experiments` the columns are `voice_date` / `voice_year`. "Composition
  date" was rejected because, for quoted material, the date belongs to the passage quoted,
  not the book. Files in `sft/` keep the old name; the glossary is in `build_instances.py`.
- **Periods:** `period` is the bin of `voice_year` everywhere (grid, eval stratification,
  holdouts), not of publication date. 337 pairs (144 volumes) have a voice year that
  differs from publication; 142 of them change period.
- **Holding out by volume:** no volume has passages in two voice periods, so holding out by
  volume agrees with holding out by voice period.
- **Accepted fuzz:** "around 1892"-style phrasing moves 85 pairs' stated year into the
  neighbouring period. We accept it, since near a boundary that blur is what the model
  should learn.

### 4. ChronoLogic overlap: a holding cell, not a deletion

- **Already done in `sft/` Stage 0:** volume-ID overlap was removed there (99 volumes gated
  `benchmark`).
- **Checked here:** author and title overlap against about 530 ChronoLogic source records
  (`GPT-1914/chronologic/booksample/`: both primary-metadata files plus
  `chronologic_en_1.0.jsonl`).
- **Rules** (user, D5):
  - persons match on surname, compatible forenames and birth year within 2;
  - corporate and anonymous works match on title only;
  - a different volume of the same serial is not held (the *Appletons'* principle).
- **Decisions:** `chrono_match.py` lists 34 candidates; the hand decisions in
  `data/chrono_decisions.csv` were approved by the user.
- **Result:** 24 volumes and 54 pairs held (`split = hold`), kept in the table but in no
  training or eval set. Another author's volumes are held too if that author is held.

### 5. Permanent eval split: author-disjoint, 15%

- **Size:** 15% rather than 10% (user agreed). At 10%, the smallest cells would have about 10
  eval pairs.
- **Author groups** (3,657):
  - persons are keyed by name and birth year;
  - corporate and anonymous works by author plus title root, *not* one group per corporate
    name, or "United States." (97 volumes) would be one block;
  - editions and duplicates are joined through `work_cluster_id` / `dup_group`.
- **Draw:** whole author groups, by seeded greedy draw plus local search toward 15% in
  every cell (unassigned cells included). The best of 20 seeds is seed 4, which leaves every
  cell within 0.7 pairs of target.
- **Result:** 1,469 eval pairs. Margins (response mode, template, answer type, nationality,
  gender) match train within a few points.
- **The 500 Stage-0 eval volumes:** these have no questions. They remain an untouched source
  of passages for the likelihood test.

### 6. Compositional holdout cells

- **S** = held out of SFT; **C** = held out of continued pretraining. Each is 12 of the 60
  cells (20%), and they share 6, so together they cover 30%.
- **Constraints** (user, D2–D3):
  - exactly one S cell and one C cell per genre;
  - 2–3 cells per period in each set;
  - each class spans at least 4 periods;
  - each class's mean cell size is within 10% of the grid mean;
  - edge periods are allowed. Holding out (fiction, 1831–50) still tests composition,
    since 1831–50 and fiction are both seen elsewhere.
- **Selection:** at random (seed 20261220) among 500 valid designs, so the choice reflects
  structure only.
- **Balance:** class means are 120–126 training pairs against a grid mean of 124.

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

### 7. Training sets and the learning curve

| Set | Pairs | Definition |
|---|---:|---|
| eval | 1,469 | permanent, author-disjoint, all cells |
| SFT full | 8,324 | every training pair |
| SFT restricted | 6,847 | full minus the S cells |
| SFT matched | 6,847 | every cell, ~79% of each grid cell; equal in size to restricted |

Unassigned training pairs (1,002) are in all three. The restricted–matched contrast isolates
coverage from quantity: the two differ only in *which* grid pairs are missing.

**Learning curve** (user, D6):
- **Ranks:** every training pair has one `curve_u`, a seeded rank spread evenly from 0 to 1
  *within its cell*. It is the same value in every set.
- **Subsets:** a set's subset at fraction *q* is its pairs with `curve_u ≤ q`. Subsets of
  increasing size therefore nest, and each stays stratified by cell.
- **The matched set** is defined the same way: the lowest-ranked pairs in each cell, about
  79% of each.
- **Subsetting the matched set:** the matched set's subset at fraction *q* is its pairs with
  `curve_u ≤ q × m_c`, where *m_c* is cell *c*'s matched share. That keeps it nested and,
  to within rounding, the same size as the restricted subset at every *q*. For strictly
  equal counts at a curve point, trim the larger subset by highest `curve_u`.

### 8. Where things are

- **Builders:** `build_instances.py` → `data/instances.parquet` / `.csv`, one row per pair:
  volume metadata, LC class, the original and v1 mentioned tags and questions, and the 1b
  columns.
- **The frozen split:** `holdouts.py` → `data/splits_1b.parquet`, `holdout_cells.yaml` and
  `data/holdouts_report.md`. The split is permanent; `holdouts.py` refuses to overwrite it
  without `--force`, and every seed is recorded.
- **Tests:** `tests/test_holdouts.py` (9 checks: disjointness, set definitions, design
  shape, nesting, reproducibility).
- **Not yet done:** the C side for continued pretraining (applying the treatise rule to the
  CPT corpus without the hand lists) waits for CPT planning. Phase 2 (SFT code for
  Talkie-base) is next.

---

## 2026-12-20: phase 2 planned (SFT code for Talkie-base); decisions pending

Source task: `preparing-for-sft.md` §2. The plan is in `phase2-plan.md`. No training code yet;
the user is answering decisions D1–D8 (§11 there).

### Findings that shape the plan

**Talkie** (local clone at 5b65cfe; upstream adds only `max_seq_len` 2048 → 4096):
- The repo is inference-only. It has no training code, and its `forward` returns logits for
  the last position only.
- Attention is causal SDPA with no mask, so examples must not be packed without a
  block-diagonal mask. Right padding is safe.
- The base checkpoint is fp32 (53 GB, already in the local HF cache).
- The base vocabulary lacks the 4 IT chat tokens, so Talkie's chat template would need new,
  trained token rows.

**Precedent:** `ricdomolm/talkie-1930-coder` ran SFT on the base model with TRL, 8×A100,
completion-only loss.

**Data size** (Talkie tokenizer):
- SFT full is 1.33M tokens, 0.99M of them in answers;
- restricted and matched are about 1.09M each;
- eval is 238k;
- the median example is 147 tokens and the longest is 790.

**Run cost:** about 15–30 min on one H100 per 3-epoch LoRA run.

**Provenance:** the answer is a verbatim substring of `source_text` for 45% of pairs. No
column records edits, so a provenance flag will be derived.

### Recommended defaults put to the user

| Decision | Recommended default |
|---|---|
| D1 format | plain-text `Question:/Answer:` with `<|endoftext|>`, no new tokens |
| D2 method | LoRA r=64 on all linears |
| D3 hardware | rented H100 for the pilot, institutional GPUs for the matrix |
| D4 tuning | author-disjoint dev slice of about 5% of training authors |
| D5 curve | q ∈ {1/8, 1/4, 1/2, 1}, separate runs, fixed epochs |
| D6 seeds | 3 seeds at q=1, 1 below |
| D7 evaluation | date counterfactuals now, genre later |
| D8 baselines | Talkie-base and Talkie-IT |

### Revision, same day: Skipjack B200s (D2, D3)

The user will train on **Skipjack** (B200s, about 180 GB usable per GPU). That settles D3. Its
node layout, scheduler and storage are still to be confirmed (`phase2-plan.md` §5).

**Why D2 changed.** Cheap compute removes the cost argument for LoRA. What remains cuts both
ways:
- LoRA's limited capacity could bias the "does SFT overwrite CPT-instilled conditioning?"
  result;
- CPT will be a full fine-tune;
- full fine-tuning makes checkpoints about 50× larger.

**New D2 default:** build both paths. Run LoRA and full fine-tuning once each in the pilot,
judged on the dev slice. Use LoRA for the matrix only if the two agree.

**Full-fine-tuning path:** FSDP on `xiaoningwang/talkie-1930-13b-base-hf` (fp32, padding-mask
attention, `labels` loss). It needs gradient checkpointing patched in and parity tests
against `talkie` (tests 12–13). The user's link was the web port; its 1930 sibling is the one
we train. The web port serves the D8 baseline.

## 2026-12-21: phase 2 decisions made; Skipjack confirmed

**Skipjack, confirmed** (user's probes, 2026-12-20/21; details in `phase2-plan.md` §5):
- Slurm, 3-day limit; account `ssci-tunder`;
- `b200` partition: 16 nodes × 8 B200, 179 GiB per GPU, driver 595.71 (CUDA ≤ 13.2);
- `b300` restricted to account `schmidt`, assumed unavailable;
- shared 19 TB Weka scratch at `~/scratch_ssci-tunder`, purge policy assumed lax;
- about 343 GB of node-local NVMe at `$TMPDIR=/tmp`; compute nodes reach Hugging Face;
- queue wait, not GPU time, is the constraint, so LoRA runs are packed into shared jobs;
- NVLink unchecked (speed only).

**Decisions** (user's in-line answers in `phase2-plan.md` §11): every recommendation
accepted except D8.

| Decision | Outcome |
|---|---|
| D1 format | plain-text `Question:/Answer:` with `<\|endoftext\|>`, no new tokens |
| D2 method | build LoRA and full fine-tuning; pilot both on the dev slice; LoRA for the matrix only if they agree |
| D3 hardware | Skipjack B200s for everything |
| D4 tuning | author-disjoint dev slice, about 5% of training authors, new derived file |
| D5 curve | q ∈ {1/8, 1/4, 1/2, 1}, separate runs, fixed epochs |
| D6 seeds | 1 for the pilot; 3 at q = 1, 1 below; 18 matrix runs |
| D7 evaluation | date counterfactuals (E2) now, genre (E3) in phase 3 |
| D8 baselines | **all three:** Talkie-1930-base and Talkie-web-base in format D1, Talkie-IT in its own template |

Talkie-web-base must share the 1930 model's tokenizer for token NLLs to be comparable; check
the `vocab.txt` hashes before scoring, and fall back to per-character NLL if they differ.

Next: implementation, in the order of `phase2-plan.md` §9.

## 2026-12-21: phase 2 implementation, steps 1–4 (LoRA path)

Code in `sfttrain/`; tests in `tests/test_sfttrain.py` (21 pass on the Mac; GPU tests
10–11 and the IT-format test skip). Nothing has run on Skipjack yet.

**Built:**
- `data.py`: loading, with invariants asserted (no hold rows; eval and train
  author-disjoint); format D1; answer-only loss mask; batching by length. Also a provenance
  flag (verbatim 4,399 / near-verbatim 1,936 / edited 3,458 of all non-hold pairs).
- `subsets.py`: `select(set, q)` per the curve rules. Sizes are full 1,013 / 2,053 / 4,145 /
  8,324, and restricted = matched at 824 / 1,685 / 3,406 / 6,847. Also the dev slice (D4).
- `model_ext.py`: a full-sequence forward (equal to Talkie's last-position logits), log-probs
  at scored positions only, per-block gradient checkpointing, a self-contained LoRA in place
  of `peft`, a meta-device loader, and fp32 → bf16 safetensors conversion.
- `score.py`: E1 and E2, per answer and per character; Δ, the ridge table, and an
  author-group bootstrap. Also a CLI for the three baselines.
- `variants.py`: E2 date variants.
- `train.py`: the LoRA trainer, with manifest, per-epoch adapters, atomic `state.pt`,
  bit-for-bit resume (tested), and per-epoch evaluation (dev slice in `--pilot`).
- `configs/sft_lora_v1.yaml`; `jobs/` (environment setup, weight staging, GPU tests,
  baselines, packed LoRA runs, pilot and matrix run lists).

**New derived files** (frozen; rebuilding needs `--force`):
- `data/dev_slice_v1.csv`: 418 pairs, 164 whole author groups, 58 cells, seed 20261221.
  The pilot trains on 7,906 pairs.
- `data/eval_variants_date_v1.parquet` (+ `_skipped.csv`, `_audit.md`): 1,136 of 1,469
  eval items varied, 5,641 rows. 332 have no date mention; 1 uses "early nineteenth
  century", which has no alternative phrase.
  - Years and decades shift by 20 years per period, keeping their position in the period.
  - "The first decade of the twentieth century" (153 rows over all splits) becomes a numeric
    decade, flagged `rephrased`.
  - Century phrases have only three values (mid-19th, late-19th, early-20th), so those rows
    swap phrase for phrase and stay out of the period ridge.
  - An `undated` variant exists for 251 items with `{date: …}` headers.

**Decisions taken in building:**
- No `peft`, for the reasons noted under `model_ext.py`.
- Talkie-web has a different vocabulary (user), so baselines are compared per character.
- The pilot run list sweeps LR at 5e-5, 1e-4 and 2e-4 for LoRA.

**Still to do:**
- The full-fine-tuning path: `hf_port.py` and `train_fsdp.py` (plan §9, step 4).
- Skipjack bring-up.

### E2 date variants approved (user, after the 50-item audit)

`data/eval_variants_date_v1.parquet` is now final; don't rebuild it. SHA256
`ece2e663cd7a62611e339ff76e9a103f871b3407ff1140208400ecb9f8e62879`.

During the audit, header-form questions (`{date: …}`, 251 of 1,136 items) looked unchanged,
probably because the Markdown viewer hid the braces. The data was right: none of the 4,505
altered questions equals its original. The audit sheet now shows questions in fenced blocks.

## 2026-12-22: Skipjack bring-up, first jobs

- **Weights staged** (job 3060503). SHA256s are in `talkie-weights/SHA256.json`; the bf16
  conversion is `c25f32ea…82afb3`. Talkie-IT has the same `vocab.txt` as the 1930 base, so
  those two can be compared per token. Talkie-web's differs, as expected.
- **GPU tests** (job 3060512): the 23 CPU tests passed on Skipjack. The two real-model tests
  failed because the node's local disk was full and the weights copied there were cut short;
  the script did not notice. This says nothing about the model code.
- **Fix:** jobs now read weights from scratch and keep temp files there. No job uses
  node-local disk.
- **Uploads from the Mac** froze twice at full speed and worked at 200 KB/s, now the default
  in `jobs/sync_to_skipjack.sh`. Cause unknown.
- **GPU tests rerun** (job 3060817, gb213): all 25 passed in 4:38. The real bf16 conversion
  matches Talkie's own forward, and the 20-step LoRA smoke run on the real 13B model
  completed. Peak memory was 57 GB on one GPU. NVLink is still unchecked (one-GPU job).
- **Baselines** (job 3060526), on all 1,469 eval items for E1 and 1,136 varied items for E2.
  Point estimates only; no confidence intervals or per-period breakdown yet.

| Model | Format | NLL/token | NLL/char | bits/char | E2 mean Δ/char |
|---|---|---|---|---|---|
| Talkie-1930 base | plain | 2.276 | 0.4849 | 0.700 | 0.00280 |
| Talkie-1930 IT | its own chat template | 2.984 | 0.6360 | 0.918 | 0.00343 |
| Talkie-web base | plain | 2.508 | 0.5430 | 0.783 | 0.00257 |

  - NLL is in nats. NLL/token is not comparable for Talkie-web (different vocabulary).
  - Δ is positive for all three: on average the true date makes the answer more likely than an
    altered one. The effect is about 0.6% of base's NLL/char, or very roughly 1.6 nats over a
    typical 570-character answer.
  - The mean pools year, decade, century-phrase and undated variants, and items with more
    variants count more. Break it down before quoting it.
  - IT differs from base in both weights and template, so its gap can't be assigned to either.
  - Base's lead over web on E1 may partly be memorized passages (plan §10).

### Full fine-tuning path built (`sfttrain/train_fsdp.py`)

- **Change from the plan:** no Hugging Face port. The trainer shards Talkie's own model code
  with PyTorch's FSDP2. Our forward is already checked against Talkie on the real weights and
  the port is not, and this way LoRA and full fine-tuning share one forward pass. `hf_port.py`,
  `transformers`, `accelerate` and test 12 are dropped.
- **Same as LoRA:** rows, order, optimizer steps, micro-batches, schedule shape, loss, scoring.
- **Different:** all 13.3B weights train, from the fp32 checkpoint, with fp32 master weights and
  bf16 compute; LR 1e-5; weight decay 0.1, on the matrices but not on the gains (decay would
  pull those toward 0, and a neutral gain is 1).
- **Pilot list** (`jobs/runs_full_pilot.txt`): LR 5e-6, 1e-5, 2e-5, matching LoRA's three-point
  sweep, so each method is judged at its own best LR on the dev slice.
- **Tests** (`tests/test_fsdp.py`), on the tiny model with real multi-process launches: sharded
  training equals a plain one-process loop; resume is bit-for-bit; the saved bf16 model scores
  as it did in training; the first loss equals LoRA's. Not yet run on the real model or on GPUs.
  - With 3 processes, 24 of 8.5M weights differ by up to 3e-4. This is rounding from averaging
    over 3, magnified by Adam where gradients are near zero; a plain loop with the same rounding
    differs in the same number. Use 2, 4 or 8 GPUs.
- **Storage:** about 190 GB per finished run, of which ~160 GB is resume state. Nothing is
  deleted automatically. Decide on this before any full-fine-tuning matrix (18 runs = 3.4 TB).
- **Manifest gap fixed:** `checkpoint_sha256` was always null in LoRA manifests. It is now read
  from `SHA256.json`. LoRA pilot runs started from the earlier sync still have null; their
  `config.checkpoint` path identifies the file.

## 2026-12-22: Date dose-response in the baselines; LoRA pilot results

Script: `analysis/date_effect.py` (reads `runs/`). Date effect = log-prob of the answer given the
true date minus given an altered date, in **nats per 100 characters**; 95% bootstrap intervals
over authors; year and decade swaps only.

**Dose-response** (all shifts are multiples of 20 years):

| Shift | 1930 base (eval, 991 answers) | Talkie-IT | Talkie-web | LoRA 1e-4, epoch 1 (dev, 281 answers) |
|---|---|---|---|---|
| 20 yr | 0.13 [0.10, 0.15] | 0.07 [-0.01, 0.14] | 0.08 [0.06, 0.09] | 0.29 [0.25, 0.33] |
| 40 yr | 0.33 [0.29, 0.38] | 0.37 [0.28, 0.46] | 0.23 [0.20, 0.26] | 0.79 [0.70, 0.90] |
| 60 yr | 0.51 [0.45, 0.59] | 0.67 [0.54, 0.81] | 0.45 [0.40, 0.50] | 1.25 [1.09, 1.41] |
| 80 yr | 0.62 [0.51, 0.75] | 0.85 [0.66, 1.04] | 0.67 [0.58, 0.76] | 1.70 [1.44, 1.98] |
| Slope per 20 yr, within answer | 0.17 [0.15, 0.20] | 0.17 [0.13, 0.20] | 0.19 [0.17, 0.21] | 0.43 [0.37, 0.50] |

- Only end-period answers reach 80 years. The slope compares each answer with itself, so it is
  free of that; end-period answers alone give the same rise for base, web and LoRA, but not IT.
- **Base is lopsided:** dates too late cost 0.49, too early 0.12. A 1911-1930 answer loses only
  0.24 when dated 1831-1850; the reverse swap costs 0.91. After LoRA the first is 2.13.
- **IT is irregular:** it favors 1911-1930 dates (1891-1910 answers score *better* with them,
  by 0.63).
- Web's mean effect is slightly below base's (paired -0.06 [-0.10, -0.02]); slopes don't differ.
- Not explained by dates inside answers (dropping those: base 0.32, LoRA 0.82), nor by the dev
  slice's mix of periods (base reweighted to it: 0.32).

**LoRA pilot** (job 3079191; dev slice, 418 answers; one seed; ~30 min of training per run):

| LR | NLL/char, epoch 1 / 2 / 3 | Date effect, epoch 1 / 2 / 3 |
|---|---|---|
| 5e-5 | 0.4681 / 0.4726 / 0.4805 | 0.75 / 0.81 / 0.85 |
| 1e-4 | 0.4678 / 0.4778 / 0.4975 | 0.78 / 0.85 / 0.93 |
| 2e-4 | 0.4685 / 0.4896 / 0.5371 | 0.84 / 0.89 / 0.99 |

- **Overfitting after epoch 1** at every LR (all intervals for the rise exclude zero), while
  training loss keeps falling (1e-4: 2.15, 1.91, 1.66 per token). Three epochs is too many.
- The three LRs are practically tied at epoch 1.
- The date effect keeps growing as held-out prediction worsens, so a bigger date effect alone
  can't be the criterion for choosing a run: later epochs may just be more extreme.
- **Limits:** the untouched base has not been scored on the dev slice, so base vs LoRA compares
  different questions, and the NLLs (0.485 vs 0.468) shouldn't be compared at all. Epoch 1 here
  is a third of a 3-epoch LR schedule, not a real 1-epoch run.

## 2026-12-22: Dev-slice baseline and one-epoch LoRA pilot (prepared, not yet run)

- **Gap:** baselines were scored only on the eval set and the pilot only on the dev slice, so
  LoRA had no matched "before". This was an oversight in the plan. The eval set stays reserved
  for final results; the base is scored on the dev slice instead.
- **Job** `jobs/pilot_1epoch.sbatch`, 4 GPUs: (1) untouched 1930 base on the dev slice, E1 + E2;
  (2-4) LoRA for exactly one epoch at LR 5e-5, 1e-4, 2e-4 (`jobs/runs_pilot_1epoch.txt`), so
  the learning rate decays to zero within the epoch. Ted approved all three rates.
- **Code:** `sfttrain.score --on dev`, using the same rows and date variants as the trainer's
  pilot evaluation. A test checks that the two give identical score tables on the tiny model.
  The base is read from the same bf16 file that LoRA starts from.
- **Will answer:** did LoRA improve held-out prediction, how much did it add to the date effect
  on the same questions, and does a full one-epoch schedule beat epoch 1 of three?
- **Queue (2026-12-22):** the 4-GPU job was estimated to start on 12-24, because it needs four
  free GPUs on one node, and nearly all were busy. `jobs/pilot_1epoch_array.sbatch` runs the
  same tasks as four one-GPU jobs (8 CPUs, 80 GB, 59 minutes each).
- **Rule from this (Ted):** don't ask for several GPUs at once unless a run needs them. The array's
  estimated start was 19:59 the same evening, against 12-24 13:09 for the 4-GPU job. So the
  LoRA matrix should be a one-GPU array, not `lora_pack.sbatch` on 8 GPUs. Full fine-tuning
  does need at least 2 GPUs on one node.

## 2026-12-22: Base vs LoRA on the same dev questions; true one-epoch runs

Array job 3103826, tasks 0-2 (task 3, LR 2e-4, still queued). Script:
`analysis/pilot_before_after.py`. Paired by question; 95% bootstraps over authors; one seed;
nats per 100 characters.

| | NLL | Date effect | Slope per 20 yr |
|---|---|---|---|
| Base | 50.17 | 0.28 [0.23, 0.34] | 0.16 [0.12, 0.19] |
| LoRA 5e-5, one epoch | 46.86 | 0.73 | base + 0.24 [0.18, 0.30] |
| LoRA 1e-4, one epoch | 46.79 | 0.74 | base + 0.24 [0.19, 0.30] |
| LoRA 1e-4, epoch 1 of 3 | 46.78 | 0.78 | base + 0.28 [0.21, 0.34] |

- **LoRA predicts held-out answers better:** NLL falls 3.38 [3.15, 3.63] (6.7%), on all 418.
- **But most of that looks like a fixed gain per answer**, about 16 of 19 nats at epoch 1 whatever
  the length (regression of gain on length). This suggests format, openings and the end marker
  rather than better prose throughout. Untested: we save no per-token scores.
- **Overfitting eats the length-proportional part first:** at 1e-4 it goes 0.61, -0.29, -1.99 per
  100 characters over epochs 1-3, while the fixed part barely moves (15.9, 15.3, 13.7).
- **The date effect rises 2.6-fold** (+0.45 [0.36, 0.56]), at every distance: 0.12 -> 0.27,
  0.28 -> 0.75, 0.43 -> 1.16, 0.61 -> 1.58. Same without answers that contain dates.
- It comes from gaining less under wrong dates, not from getting worse: answers gain 4.4 under
  the true date and 3.4 when it is 80 years off.
- **Dates too early now matter:** 0.11 -> 0.89; too late: 0.43 -> 0.60. The base's lopsidedness
  has reversed.
- True date vs no date (61 questions): base -0.02 [-0.22, 0.21], LoRA 0.26 [0.12, 0.43].
- **A true one-epoch run is no better than epoch 1 of three:** at 1e-4, NLL differs by 0.006
  [-0.025, 0.035], and the date effect is slightly smaller (-0.05 [-0.07, -0.03]).
- 1e-4 beats 5e-5 by 0.08 [0.06, 0.09]: consistent but tiny.
- `date_effect.py` now skips one-epoch runs, which it would have confused with epoch 1 of three.
- **2026-12-23, confirmed (Ted):** same number of epochs at every curve size (D5 stands). For this
  study we don't need to separate "too little data" from "too little training" at small sizes.

## 2026-12-23: 2e-4 one-epoch run; full fine-tuning test on GPUs

- **LoRA 2e-4, one epoch** (job 3103826, task 3): NLL 3.42 [3.18, 3.68] below base, date effect 0.77.
  The best of the three one-epoch runs, by a very small margin (`pilot_before_after.py` prints the
  paired differences). It is at the top of the range we tried, so the best rate may be higher.
- **Correction to 2026-12-22:** a true one-epoch run *is* slightly better than epoch 1 of three at
  2e-4 (NLL -0.10 [-0.13, -0.06]); at 1e-4 they tie, and at 5e-5 it is slightly worse (+0.05).
  At every rate its date effect is slightly smaller (-0.02 to -0.06).
- **Full fine-tuning works on the real model** (job 3114920, 2 B200s, 9 of 9 tests passed): 20
  steps, stopped at step 6 and resumed there; the saved model scores as it did in training. Loss
  2.31 -> 0.015 on 64 examples, i.e. it memorizes them, as a tiny set should allow. Its eval scores
  (32 questions, 64 training pairs) say nothing about LoRA vs full.
- Peak memory 112.5 GB per GPU of about 179, so **2 GPUs are enough**. The two are joined by NVLink
  (NV18). Steps took 4-7 s, so a 3-epoch pilot run (744 steps) should take roughly 1-1.5 hours of
  training on 2 GPUs.

## 2026-12-23: Per-token scores (built, rescoring job not yet run)

- **Why:** about 16 of LoRA's 19 nats of gain per answer don't depend on the answer's length, which
  suggests the end marker and opening words. Ted agreed to test this before the full-FT pilot, which
  keeps only its final model.
- **Saved:** every answer token's log-prob, in `e1_tokens.parquet` and `e2_tokens.parquet` beside
  the per-answer scores (key, pos, token_id, logprob). Both trainers and `score.py` now do this.
  They sum to the answer's score.
- **Older models:** `sfttrain/rescore.py` (`jobs/rescore_tokens.sbatch`, 1 GPU) scores the base and
  the 12 saved LoRA pilot checkpoints again. It refuses to write tokens for a model that doesn't
  reproduce the scores on file to within 0.5 nats per answer, and leaves those scores untouched.
- **Analysis** (`analysis/token_gains.py`): opening / body / end marker, which sum to the total, and
  finer position bins, for both the gain over base and the date effect. The opening's length is
  provisionally 10 tokens; fix it from the dev slice, then leave it alone for the eval set. Gains by
  token type are exploratory only.

## 2026-12-23: Full fine-tuning pilot as three 2-GPU jobs (prepared, not yet run)

- `jobs/full_ft_array.sbatch` runs each line of `runs_full_pilot.txt` (LR 1e-5, 5e-6, 2e-5) as its
  own 2-GPU job, instead of one 4-GPU job for all three. The GPU test showed 2 are enough.
- Three epochs, evaluated after each, so it can be compared with the 3-epoch LoRA runs epoch by
  epoch. Token scores are saved every epoch; the model itself only at the end.
- **No resume state** (`--no-state`, new): it would have been ~160 GB per run for a run of 1-2
  hours. An interrupted run starts over. Each run leaves about 27 GB.
- Fixed: a full-FT run that starts over now replaces its old training log instead of adding to it.

## 2026-12-23: Full fine-tuning vs LoRA, and token scores (both jobs done)

Jobs 3148879 (full FT, tasks 0-2) and 3148802 (rescoring; every model reproduced its scores to
0.0001 nats). Same 7,906 training rows throughout. Dev slice, one seed; `analysis/ft_vs_lora.py`.

NLL per 100 characters minus base (negative is better), by epoch of three:

| | epoch 1 | epoch 2 | epoch 3 | date effect, epoch 1 |
|---|---|---|---|---|
| full FT 5e-6 | -3.14 | -1.37 | +1.37 | 0.75 |
| full FT 1e-5 | -2.69 | +0.58 | +6.61 | 0.77 |
| full FT 2e-5 | -1.40 | +3.37 | +13.43 | 0.79 |
| LoRA 5e-5 | -3.36 | -2.91 | -2.12 | 0.75 |
| LoRA 1e-4 | -3.39 | -2.39 | -0.42 | 0.78 |
| LoRA 2e-4 | -3.33 | -1.21 | +3.54 | 0.84 |
| LoRA 2e-4, one-epoch run | -3.42 | | | 0.77 |

- **Best full FT (5e-6, epoch 1) vs best LoRA (2e-4, one-epoch run):** full FT is slightly worse, by
  0.28 [0.24, 0.33] per 100 characters (about 8% of LoRA's gain); better on 24% of questions. Date
  effect -0.03 [-0.06, 0.01], slope -0.00 [-0.02, 0.01]: no detectable difference.
- **They agree question by question:** correlation 0.99 for the gain, 0.94 for the date effect. Two
  LoRA learning rates correlate at 0.99 and 0.96.
- **Limits:** full FT did best at the lowest rate tried and had no true one-epoch run, so it may be
  under-tuned and the 0.28 gap may shrink. One seed: seed noise, which the plan's rule for D2
  refers to, has not been measured. Compared at the full training size only.
- **Overfitting:** full FT overfits faster. In every run the date effect keeps growing in later
  epochs while NLL gets worse, so a bigger date effect alone is not a sign of a better model. Choose
  epochs by NLL and report the two together.
- **Recommendation (awaiting Ted):** LoRA for the matrix, 2e-4, one epoch.

Token scores (`analysis/token_gains.py`), best LoRA vs base:

- **Gain of 19.5 nats per answer:** end marker 26% (5.1 nats, one token), first 10 tokens 29%, body
  45%. So over half comes from 11 of about 122 tokens, but the body gain is real: 0.079
  [0.073, 0.086] nats per token.
- **It fades with position:** 1.12 nats at token 1, 0.44 at 6-10, 0.20 at 11-20, 0.02 after 160. This
  is why most of the gain looked independent of length; the end marker and opening are only
  part of that (10.7 of the ~16 nats), and the early body supplies the rest.
- **The date effect is not a formatting effect:** 84% of it is in the body, 16% in the opening, none
  at the end marker. Per 100 body tokens it goes from 1.16 [0.95, 1.39] to 2.86 [2.48, 3.28].
- **Opening length fixed at 10 tokens.** Gain per token halves right after it. Don't change it for
  the eval set.
- Best full FT has nearly the same profile: 31% opening, 42% body, 27% end marker.

## 2026-12-27: Model H prepared (main plan, phase I)

The main plan is now `../main-experimental-plan.md`. In it, LoRA on the naturalistic SFT set is
**Model H**. Held-out cells and compositionality move to the structured dataset (phase II).

- **Runs:** full set only, as 3 seeds at full size plus 1 seed each at 1/8, 1/4, 1/2
  (`jobs/runs_model_h.txt`). This makes 6 runs, not 18; the restricted and matched sets are dropped.
- **Settings** from the pilot: LoRA, LR 2e-4, one epoch (`configs/sft_lora_h.yaml`). Ted skipped
  a dev run to confirm them after the layout change, which adds a few constant words.
- **New layout, `context`:** `<|endoftext|>Context:\n\nQuestion:\n{q}\n\nAnswer:\n{a}<|endoftext|>`,
  the main plan's layout with an empty Context header, since H's context stays in the question.
  Otherwise B - H (RQ5), scored on structured prompts, would mix up how context is given with
  unfamiliarity with the layout. Questions with `{date: ...}` headers stay as they are (Ted).
  - The newline after "Answer:" is in the prompt; the answer's own tokens and the end marker
    are scored. A test checks, for every row, that the split tokenizes exactly as the whole text.
  - Adapters now record their layout, and `score.py --adapter` uses it; `--format` overrides.
  - Pilot scores (layout `plain`) aren't directly comparable with H's.
- **Base in H's layout:** task 0 of `jobs/model_h_array.sbatch` scores the untouched base on the
  eval set in the new layout, so H can be paired with it. The eval-set baselines from 12-22 used
  `plain`.
- **Runs are tagged:** run ids start `H-` (new `tag` key in the config; old run ids unchanged).
- These are the first fine-tuned models scored on the eval set. Phase V's evaluation code
  (information gain, discrimination) will score the saved adapters again later.

## 2026-12-27: variant v2, genre and audience corrected by audit

- The user decided (structured-sft/plan.md, Q3) that miscategorized volumes should move in
  the grid, even though the naturalistic questions will then drift out of step. This is
  the first variant that relabels genres. v1 columns are unchanged.
- `variant_v2.py`, called from `build_instances.py` after the splits_1b merge, reads
  `structured-sft/genre_audit/decisions.csv` (300 volumes) and
  `structured-sft/audience_audit/decisions.csv` (205 volumes). It adds genre_top/sub/
  display/assertable_v2, grid_genre_v2, cell_v2, holdout_class_v2, in_sft_restricted_v2,
  in_sft_matched_v2, juvenile_v2 and audience_v2.
- Frozen: split, in_sft_full, curve_u and the holdout cells in holdout_cells.yaml. A pair
  that changes cell keeps its curve_u. The matched set is redrawn with the holdouts.py
  quota rule over the v2 cells.
- Result: 360 pairs change grid cell. Assertable pairs go from 7,648 to 8,700 (STM treatise
  and audited volumes). Juvenile pairs go from 542 to 430. Restricted/matched sets: 6,847 →
  6,839 pairs; 52 pairs change matched membership. Smallest v2 training cells: religion
  1891–1910 (71), periodical 1871–90 (72). The rebuilt v1 columns match the old file
  exactly (only the key order of the mention dicts differs). test_holdouts passes.

## 2026-12-27: Model H results (eval set, Context layout)

`analysis/model_h.py`. Six runs from job `model_h_array` plus the base in the Context layout,
all paired by question on the 1,469 eval pairs; nats per 100 characters, author-group bootstraps.

- **Layout costs nothing:** base NLL 48.44 in Context vs 48.49 in plain (difference −0.05
  [−0.11, 0.01]). Base date effect 0.32 [0.27, 0.36].
- **Full set (3 seeds):** NLL 45.32, 3.12 below base (seeds −3.14, −3.12, −3.11; sd 0.017);
  better than base on 99–100% of questions. Date effect 0.73, up 0.41 (seeds 0.37, 0.41, 0.45;
  sd 0.039). Close to the dev-slice pilot at 2e-4 (3.42 and 0.77 in plain layout).
- **Seeds matter for the date effect, not for NLL.** Within-run bootstraps are too narrow for
  date-effect comparisons: seed 1 minus seed 2 is −0.079 [−0.095, −0.063]. Comparisons between
  models on E2 should use several seeds (or pool seed variance), not one run's interval.
  Agreement between seeds question by question: r = 0.94–0.97 for both measures.
- **Learning curve (seed 0):** gain 2.59 / 2.84 / 2.97 / 3.12 at 1/8, 1/4, 1/2, full. Each
  doubling still helps (0.25, 0.13, 0.15), so H is not saturated. The date effect reaches its
  level by 1/4 (0.33, 0.46, 0.42, 0.41); differences after 1/4 are within seed spread.
- **Where the gain falls:** similar for answers and performances (3.14 vs 3.09). Largest for
  short facts (5.9) and replies (4.7), smallest for arguments (2.5) and descriptions (2.7).
  No difference by v1 holdout class (expected: H trains on every cell).
- **Date effect grows with distance** (change 0.14, 0.45, 0.69, 0.79 at ~20–80 years). Most of
  the new sensitivity is to dates that are **too early** for the answer (base 0.13, change +0.71);
  the base already penalized dates too late (0.48, change +0.15).

## 2026-12-28: v2 genre corrections, rows 301–302

Two more v2 genre corrections, found in the structured-SFT review (details in
structured-sft/assistant-lab-notebook.md): Weld's *Parsing book* and H. N. Coleridge's
*Introductions to the study of the Greek classic poets* change from poetry to textbook.
4 train pairs move into instruction 1831–50 (SFT-only), so the restricted and matched
sets go from 6,839 to 6,835. No other column changed.

## 2026-12-28: Model B pilot on the structured SFT set (prepared, not yet run)

Purpose: choose LoRA learning rate and epochs for SFT on the structured dataset
(structured-sft/), the way the 12-22/23 pilot did for the naturalistic set, without
assuming its answer (one epoch, 2e-4) carries over. Same answers, different prompts: the
context now sits in a Context block, and 10% of prompts have none.

- **Data path.** `data.DATASETS["structured"]` reads
  `structured-sft/data/structured_instances.parquet` (instances.parquet's rows plus the
  structured columns). Training uses `question_structured`, the sampled Context with dropout,
  as the training sets will. Scoring uses the new `question_full`: every known field shown,
  the main plan's evaluation layout. The new layout `structured` is
  `<|endoftext|>{Context block}\n\nQuestion:\n{q}\n\nAnswer:\n{a}<|endoftext|>`. With an
  empty Context it is token for token Model H's `context` layout (tested).
- **E2 here** (`sfttrain/structured_variants.py`) changes only the `Date:` line: four
  period shifts, as in variants.py (20 years per period, keeping the year's place in the
  period), plus "undated" (Date line removed). Every dev question gets all six versions,
  against 61% of dev questions with a date in the naturalistic pilot. Variant names and
  shift kinds match variants.py, so date_effect.py reads both.
- **Config** `data: structured` in `configs/sft_lora_b_pilot.yaml`. Runs without the key
  keep their ids, so H's runs are unaffected. `train_fsdp.py` refuses structured data.
  `score.py --data structured` scores the base the same way; a test checks that it matches
  the pilot evaluation row for row.
- **Runs** (`jobs/runs_structured_pilot.txt`): 3-epoch runs at 1e-4, 2e-4 and 4e-4 (evaluated
  after each epoch, to see where overfitting begins) and true one-epoch runs at the same
  rates. 5e-5 is dropped; 4e-4 is added because 2e-4 was best and at the top of the range
  last time. One seed, dev slice, LoRA r 64 as before.
- **Job** `jobs/structured_pilot_array.sbatch`: 7 one-GPU tasks, 105 minutes each (task 0 is
  the base on the dev slice in the structured layout). The naturalistic runs took ~19 minutes
  per epoch; eval takes under a minute. The sync script now also copies
  structured-sft/data/.
- **Reading the results:** `analysis/structured_pilot.py`. Choose by dev NLL, as before.
  Report the date effect beside it, not as the criterion: it grew with overfitting last
  time, and its seed spread (sd ~0.04 in H) is larger than the LR differences seen so far.
- Tests: 35 passed, 3 GPU tests skipped (5 new structured tests).

## 2026-12-28: Chronologic for A and H; a scoring bug in Chronologic-EN

- **Bug in Chronologic-EN's likelihood scoring** (`evalcode/benchmark_evaluation.py`,
  `_score_answer_ll_hf`, since ec972e2). The prompt ends "ANSWER: " (trailing space); the
  answer is taken to start after the prompt's own tokens. BPE joins that space to the answer's
  first word (`" Burgundy"`), so the count is off by one: the first answer token is never scored
  but is conditioned on (for "Pythagoras" only `agoras` after `" Pyth"`), and a one-token answer
  has no tokens left and gets the sentinel 0.0, the best possible score. Answers starting with a
  digit are unaffected. Talkie tokenizer, 4,743 answers: 222 scored correctly, 4,446 lose their
  first token, 75 get 0.0 (13 ground truths, 62 distractors). Confirmed in the published
  `prob_08` results: Talkie base has exactly 75 answers at 0.0 in 37 questions, and a 0.0 answer
  is its top choice in all 37 (13 "correct"). Same pattern for Qwen (30 questions), Gemma 4
  (40), Talkie web (33); not Talkie IT (its chat template separates prompt and answer).
  Ted will rescore everything for Chronologic's camera-ready; Chronologic-EN is not edited here.
- **`sfttrain/chronologic.py`** runs Chronologic's own `full_eval_hf` with the bf16 base (and a
  merged LoRA adapter for H). Three scorings, each its own report: `published` (Chronologic
  unchanged, comparable with the leaderboard), `fixed` (trailing space moved to the answer, every
  answer token scored), `sft` (H's training layout: leading end-of-text, empty Context, question
  block = frame + abstention reminder + question; answer tokens scored, end marker not).
  No `--verbose-report`, so the reports carry no question text. Tests: `tests/test_chronologic.py`
  (tiny model; pins the bug and checks the fix against full-logit references).
- **`jobs/chronologic_array.sbatch`**: task 0 = A, tasks 1-3 = H full set, seeds 0-2. Model A is
  rescored here rather than reusing the Delta run (fp32, older code) so A and H pair exactly.

## 2026-12-29: Model B pilot results (structured data, dev slice)

Output of `analysis/structured_pilot.py`, 418 dev answers, one seed. NLL in nats/100 chars;
brackets are paired bootstrap intervals over answers (they leave out seed noise).

- **Base, structured layout:** NLL 49.79; date effect 0.348, slope 0.160. The true Date line beats
  no Date line by 0.50. The structured prompt is 0.38 better than the naturalistic one on the
  same answers.
- **Epochs:** overfitting starts after epoch 1 at every LR, as in the naturalistic pilot.
  dNLL vs base by epoch (1/2/3): 1e-4 −3.01/−1.99/−0.05; 2e-4 −2.95/−0.84/+3.90;
  4e-4 −2.32/+1.12/+10.56. The date effect keeps growing as NLL worsens (2e-4: 0.90, 0.99,
  1.15), so again it cannot serve as the criterion.
- **One-epoch runs:** 1e-4 −3.001, 2e-4 −3.024, 4e-4 −2.910. 2e-4 minus 1e-4 is −0.023
  [−0.044, −0.002], about 1.4× H's seed sd (0.017), so the two are tied. 4e-4 is clearly worse
  (+0.11 vs 2e-4). With a true one-epoch schedule (the LR decays within the epoch), 2e-4 gains
  0.08 over epoch 1 of the 3-epoch run and 4e-4 gains 0.59.
- **Date effect** for one-epoch runs: 0.82 / 0.85 / 0.87 (change over base +0.47 / +0.51 /
  +0.52), rising with LR by less than H's seed sd (0.04).
- **Decision (approved by Ted 2026-12-29):** one epoch at 2e-4, the same as H. The optimum is now bracketed (4e-4 is
  worse) rather than at the edge of the range, and keeping H's settings means B and H differ
  only in data and layout.

## 2026-12-29: Chronologic results for A and H

`analysis/chronologic_ah.py` on `runs/chronologic/` (job 3706112 failed on a missing `httpx`; rerun succeeded). The script recomputes per-question calibrated Brier as Chronologic does (sigmoid per option, Platt with 5-fold CV, unit weights), pairs models by question, and bootstraps over the 193 source books.

- A, published scoring: Brier 0.1572, accuracy 0.366, matching the leaderboard's 0.1574. The best constant predictor (p=0.214 for every option) gets Brier 0.1634; chance accuracy is 0.187. Brier differences between models are therefore small in absolute terms.
- Fixing the scoring bug costs A 2.5 points of accuracy (0.366 to 0.341) and leaves Brier about the same (+0.0024, CI spans 0).
- H minus A, mean of three seeds (seed sd of dBrier 0.0001-0.0003):
  - published: dBrier -0.0013 [-0.0022, -0.0003], dAcc +0.025 [+0.006, +0.046]
  - fixed: dBrier +0.0001 [-0.0006, +0.0008], dAcc +0.024 [+0.006, +0.043]
  - sft layout: dBrier -0.0010 [-0.0024, +0.0009], dAcc +0.032 [+0.010, +0.056]
- Accuracy gain is consistent across scorings and seeds; the Brier gain is not. Under sft scoring H improves Brier on book- and passage-context questions (about -0.0023, tight CIs) and on every reasoning type except abstention and inference.
- Abstention questions (62) offset the gain: A is already far worse than the constant there (0.241 vs 0.186, accuracy 0.11), and H is worse still (+0.015 under sft). Knowledge questions show the biggest accuracy gain (0.43 to 0.55).
- The sft layout helps both models' Brier relative to the fixed Chronologic prompt (A -0.0021, H -0.0033).

## 2026-12-29: Chronologic without abstention questions; the bug and abstention

`analysis/chronologic_ah.py --no-abstention` drops the 62 abstention questions (804 left, 191 books) and refits Platt calibration on the rest. H minus A, mean of three seeds (seed sd 0.0001-0.0003):

- published: dBrier -0.0010 [-0.0019, -0.0001], dAcc +0.027 [+0.007, +0.048]
- fixed: dBrier -0.0019 [-0.0027, -0.0012], dAcc +0.026 [+0.005, +0.046]; A 0.1504, H 0.1484-0.1486, constant 0.1617
- sft layout: dBrier -0.0032 [-0.0041, -0.0022], dAcc +0.036 [+0.013, +0.060]

Correction to the previous entry: H is not "less willing to abstain" than A. Under fixed scoring neither model abstains: both pick "insufficient information" on 0.1-0.2% of all questions and get 5% of abstention questions right. Under published scoring both pick it on about 14% of questions and get 90% of abstention questions right. The bug drops the first answer token, so the abstention option is scored as " information" after "insufficient", an easy continuation. Chronologic's published abstention results for base models are largely produced by the bug; this matters for the camera-ready rescoring.

H was trained on 8,324 question-answer instances (the full set, one epoch, 261 steps of 32; 1.39M tokens, 0.99M of them answer tokens), drawn from 3,378 source volumes.

## 2026-12-30: Holdout cells v2 (joint class no longer confounded with genre)

The v1 design (holdouts.py) put exactly one S and one C cell in every genre, so six genres
held only a J cell and six only S + C: any J-vs-S or J-vs-C contrast was also a genre
contrast (the note under the RQ2 grid in main-experimental-plan.md). Ted's decisions:

- **Poetry & drama and periodical hold no cells.** Poetry & drama names its form in 70% of its
  questions (no other genre exceeds 2% for date or genre hardcodes), so its held eval would be
  small; periodical is the smallest genre (411 train / 75 eval pairs; smallest cell 72 / 14).
- **Ten genres mix classes, six cells per class.** Genre types J+C ×2, J+S ×3, C+S ×3, lone C,
  lone J, or the mirror image (J+C ×3, J+S ×2, lone S). Either gives J 6, S-only 6, C-only 6.
  (A first version of my arithmetic assumed every genre but the lone J held a pair, which
  forces 6/6/5; Ted pointed out the J's old partner can stay as a singleton.)
- v1 constraints kept: two cells in one genre differ in period; S cells and C cells 2–3 per
  period; each class covers ≥4 periods; class mean training size within ±10% of the grid mean
  (v2 cells). Seeded search (seed 20261230), 500 valid designs (247 lone-C, 253 lone-S), one
  picked at random.

`holdouts_v2.py` → `holdout_cells_v2.yaml`. Result (lone-S variant; class means 127 / 121 / 126
train pairs vs grid mean 124; eval pairs J 143, S 129, C 127):

| Genre group | 1831–1850 | 1851–1870 | 1871–1890 | 1891–1910 | 1911–1930 |
|---|:---:|:---:|:---:|:---:|:---:|
| essays & oratory |  | C | J |  |  |
| fiction |  |  |  |  | S |
| government |  | S |  |  | C |
| history |  | J | C |  |  |
| instruction | J |  |  |  |  |
| law |  |  | S | J |  |
| life writing & travel | S |  |  | C |  |
| periodical |  |  |  |  |  |
| poetry & drama |  |  |  |  |  |
| politics | C |  |  |  | J |
| religion |  | S |  | J |  |
| scientific & technical treatise | C |  |  |  | S |

- `variant_v2.py` now reads holdout_cells_v2.yaml, so `holdout_class_v2`, `in_sft_restricted_v2`
  and `in_sft_matched_v2` follow the new design (restricted/matched: 6,838 pairs, was 6,835).
  The v1 columns and holdout_cells.yaml are untouched (the record of v1). split, eval, dev slice,
  in_sft_full and curve_u are unchanged; rebuilt instances differ from the old file only in those
  three columns (checked).
- structured-sft/assemble.py rerun: structured and metadataless contexts unchanged; the model-G
  file now drops 4 rows for hardcodes (was 94, 86 of them poetry & drama 1911–30) and has 9,843 rows.
  The known model-G issue of 2026-12-28 is gone with poetry & drama's held cell.
- CPT must strip labels from the C cells of holdout_cells_v2.yaml, not v1.
- Tests: test_holdouts.py 12 passed (3 new v2 checks: shape and mixing, columns follow the
  design, search reproduces the file); test_sfttrain.py 35 passed, 3 skipped.
- Counts per v2 cell, class totals and training-set sizes: `data/holdouts_v2_report.md`
  (`holdouts_v2.py --report-only` rewrites it from the yaml). `data/holdouts_report.md` is v1.
  Ted updated the grid table in main-experimental-plan.md. Smallest held cell: religion
  1891–1910 (J), 71 train / 20 eval pairs.

## 2027-01-01 — structured-sft v3 wired in

- `variant_v3.py` (from build_instances.py): *_v3 metadata columns from ledger snapshot
  `ledger-2027-01-01-eaa6153fe2` (see structured-sft/assistant-lab-notebook.md). instances.parquet
  rebuilt; every earlier column unchanged.
- sfttrain: datasets `structured_v3`, `metadataless_v3`, `model_g_v3` (data.py, with
  `is_structured()`); `is_abstention` column (False for other data), provenance "refusal",
  carried in score META; train.evaluate reports `e1` without abstention rows and
  `e1_abstention` apart; structured_variants skips abstention rows and v3 rows with no Date line
  and uses period_v3; `subsets.dev_mask()` puts an abstention row in the dev slice when its
  source is (10 rows), replacing direct uses of load_dev_slice in train.py and score.py.
- Not done: training sets and cells in sfttrain still come from the v1 columns (in_sft_*,
  grid_genre_v1 + period), for every dataset. The v2 and v3 holdout columns exist but no code
  selects on them yet.
- Tests: test_sfttrain.py + test_holdouts.py 49 passed, 3 skipped (needs safetensors in the env).
- Follow-up (same day, user): the v3 datasets now select on the v3 grid. `data.GRID` maps
  structured_v3 / metadataless_v3 / model_g_v3 to "v3"; `load_instances` then replaces
  in_sft_restricted, in_sft_matched, holdout_class and period with their _v3 values (originals
  kept as *_v1) and builds cells from grid_genre_v3 + period_v3; `df.attrs["grid"]` says which.
  Naturalistic and structured (v2) stay on v1, so earlier runs reproduce. Sizes at q = .125 /
  .25 / .5 / 1, structured_v3: full 1,034 / 2,105 / 4,251 / 8,542; restricted = matched
  842 / 1,731 / 3,487 / 6,967 (177 abstention rows in restricted at q = 1). Tests 50 passed.
