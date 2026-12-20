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
