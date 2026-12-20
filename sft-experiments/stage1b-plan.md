# 1b. Deciding what to hold out, in advance — plan

Draft, 2026-12-19. Builds on `grid-proposal.md` (grid v1: 12 genre groups × 5 periods = 60
cells) and `data/instances.parquet` (one row per SFT pair, 9,847 rows). Everything below adds
columns to that table; nothing in `sft/` is altered.

## What already exists

- **ChronoLogic volume IDs are already excluded.** Stage 0 gated 99 volumes as `benchmark`
  (`sft/work/benchmark_barcodes.txt`, 216 IDs). None of them are in the SFT set. What remains
  is the author and title cross-check.
- **500 reserved eval volumes.** Stage 0 also set aside `split = eval` (500 volumes chosen by
  seeded hash, never sampled for SFT). They have no questions. They are a ready-made,
  untouched source of passages for the likelihood evaluation (Δ log P under true vs.
  altered metadata), which needs no SFT pairs.
- **Author structure of the SFT set:** 4,005 volumes and 3,310 distinct `author_display`
  values. 310 authors have more than one volume. The largest groups are corporate: "United
  States." 97 volumes, "Great Britain." 27, "Massachusetts." 26, then several states. Only
  53% of volumes have `author_reliable = True`.

## Order of operations

Each step uses only what the steps before it produced, and none looks at model results.

1. ChronoLogic holding cell
2. Author groups
3. Permanent eval split (author-disjoint, stratified by cell)
4. Compositional holdout cells (two sets, designed on cell structure alone)
5. Size-matched full-coverage SFT set
6. Freeze: write the columns, a design file and a report; tests

---

## Step 1. ChronoLogic holding cell

ChronoLogic source metadata lives in `GPT-1914/chronologic/booksample/`:
`primary_metadata.csv` (212 books), `1875-1924/1875-1924_primary_metadata.csv` (117), and
the `source_author` / `source_title` / `source_htid` fields of `chronologic_en_1.0.jsonl`
(866 questions, 193 source volumes). Together that is about 530 author/title records.

**Persons.** Match on normalized surname plus first initial, then confirm with life dates
(birth year within 2 years). A first pass found 48 candidate volumes:

- 15 date-confirmed (e.g. William Gilmore Simms ×3, Orville Dewey ×2, Michael Foster's
  *Physiology*, Henry Van Dyke, Edward Jenks);
- 16 with no date on one side (e.g. Charles Davies ×4, Benjamin Greenleaf ×2, George Ripley;
  three different "Wilson, John" volumes);
- 17 where the dates conflict (namesakes; released).

The 16 undated ones I'll resolve by hand: name form, subject, place and period.

**Corporate authors and anonymous works.** Hold out only on a real title match: the same
report, debate or state paper (normalized title, first ~8 content words, plus a hand check).
For periodicals and serials, follow your rule: a different volume of the same journal is
*not* held out. That covers the 4 *Journal of the Statistical Society* volumes, the
*Proceedings of the American Antiquarian Society*, and the *Journal of the American Chemical
Society*.

**Expected size:** about 30 volumes, 70–90 pairs (under 1%). Effect on any cell: at most a
few pairs.

**Output:** `chrono_hold` (bool) and `chrono_reason` (`author:<name>` / `title:<title>`), plus
`data/chrono_matches.csv` listing every candidate with the decision, so you can review it.
Held pairs stay in the table and are excluded from every training and eval set.

## Step 2. Author groups

The eval split must be disjoint at the level of the people (or institutions and series)
whose prose the model would otherwise have seen. Build groups with union-find over volumes:

- **Persons:** same normalized author (surname, forenames, birth year when known).
  Wikidata QIDs, where the calibration pipeline kept them, override string matching.
- **Corporate authors** ("United States.", "Great Britain.", societies, states): *not* one
  group per corporate name. Treating "United States." as one author would put 97 government
  volumes on one side of the split. Instead, group by series or title root (all volumes of
  one journal together; one report's parts together).
- **Union with** `work_cluster_id` and `dup_group`, so editions and duplicates of one work
  never straddle the split.

**Output:** `author_group` (a stable string ID). Report the group-size distribution and the
largest groups for a hand check.

## Step 3. Permanent eval split

**Size.** I'd recommend **15%**, not 10%. The grid analyses are cell-level, and the smallest
cells hold about 100 pairs. At 15%, the smallest cells get about 15 eval pairs and the median
cell about 22. At 10% that drops to 10 and 15, which is thin for per-cell comparisons. The
compositional comparison is also tight: one holdout set is 12 cells × ~22 = about 260 eval
pairs. Losing 5% more training data costs little, because the size-matched control (Step 5)
absorbs data-quantity effects anyway. Total eval: about 1,470 pairs.

**Assignment.** A seeded greedy draw over author groups: add whole groups to eval, preferring
the cell furthest below its 15% target, until every cell is within ±3 pairs of target. The
unassigned pairs (none/tie/rump treatise) are split by the same rule. They give date-only eval
items, and their authors must also be disjoint. Repeat with 20 seeds and keep the draw with
the smallest maximum cell deviation. Record the seed.

**Output:** `split` ∈ {`train`, `eval`, `hold`}. Permanent: later variants never redraw it.

**Checks:** no `author_group` on both sides; eval counts per cell and per margin
(nationality, gender, response mode, answer type, template) against train.

## Step 4. Compositional holdout cells

Two sets of cells: **S** (held out of SFT) and **C** (held out of CPT). Each covers 12 of the
60 cells (20%), and they share 6, so together they cover 18 (30%). That gives four classes:

| Class | Cells | In SFT | In CPT |
|---|---:|---|---|
| joint (S∩C) | 6 | no | no |
| SFT-only (S∖C) | 6 | no | yes |
| CPT-only (C∖S) | 6 | yes | no |
| neither | 42 | yes | yes |

**Proposed constraints**, chosen so that every class is balanced by construction:

- **Exactly one S cell per genre** (12 genres → 12 cells). Every genre then keeps 4 of its 5
  periods in SFT, and no genre is disproportionately affected. The same goes for C.
- **Periods:** S has 2 or 3 cells in each period; so does C. The 6 joint cells cover at
  least 4 different periods, and so do SFT-only and CPT-only.
- **Pairing within a genre.** A genre's S cell and C cell are either the same cell (joint: 6
  genres), or in different periods (the other 6 genres, each contributing one SFT-only and
  one CPT-only cell).
- **Size balance:** the mean training size of held-out cells in each class is within ±10%
  of the grid mean, so no class is made only of small cells.

Edge periods (1831–50, 1911–30) are allowed. Holding out (fiction, 1831–50) still tests
composition, not extrapolation, because the model sees 1831–50 in other genres and fiction
in other periods. Within the constraints, choose by seeded random search: enumerate many
designs and pick at random among those satisfying all constraints. That keeps the choice
blind to anything but structure.

**Referent dates** (superseded by the D4 finding: cells use the voice year). 1.4% of pairs have a referent year in a different period from their
publication date, and a question's date mention can therefore point into a held-out cell. In
restricted SFT, drop a pair if its genre group plus *either* its publication period *or* its
mentioned-date period lands in an S cell. That removes leaks in both directions, at the cost
of a few dozen extra pairs.

**CPT side.** C is defined on the same grid, but CPT draws on the full corpus, where the
treatise split's hand lists weren't audited. For CPT, apply the LC-class rule without the
barcode lists, and accept slightly lower precision. To decide when CPT is planned, not now.

**Output:** `holdout_cells.yaml` (the 18 cells by class, the seed and the constraint
report), plus per-pair columns `holdout_class` and `in_sft_restricted`.

## Step 5. Size-matched full-coverage SFT set

The restricted SFT training set is train minus the S cells (and their referent leaks). The
matched control keeps every cell but is the same size:

- Remove a uniform fraction *f* of the training pairs in every grid cell, where *f* is the
  share of grid training pairs that the S cells removed (about 20%; the exact value is
  computed). Sample within each cell, seeded.
- Unassigned pairs are kept whole in full, restricted and matched sets alike, so the three
  differ only in grid pairs.
- **Assert** that the matched and restricted sets are equal in size, within 1 pair.

**Output:** `in_sft_matched` (bool).

**Optional, cheap:** a seeded `curve_rank` per training pair, stratified by cell, so that
nested learning-curve subsets (e.g. 500 / 2,000 / 5,000 / all) are defined now and not
chosen later.

## Step 6. Freeze

- **Code:** `sft-experiments/holdouts.py` adds all columns to `data/instances.parquet`.
  Hand decisions stay in files (`chrono_matches.csv` decisions, `holdout_cells.yaml`), and
  the build reads them; nothing is chosen inside the code at build time except by recorded
  seed.
- **Report:** `data/holdouts_report.md` with counts per cell × split × class, and the four
  training-set sizes (full, restricted, matched, and the eval set).
- **Tests:** author-disjointness; no held-out-cell pair (incl. referent leaks) in restricted
  training; matched = restricted in size; chrono-held pairs in no set; rebuild with the same
  seeds reproduces the same assignment.

## Decisions for you

- **D1. Eval size:** 15% (recommended) or 10%? User decision: *Okay, 15% is good.*
- **D2. Holdout structure:** one S cell and one C cell per genre, with 6 genres overlapping
  (recommended)? The alternative is unconstrained random cells, which would leave some
  genres held out twice and others never. User decision: *this plan is good.*
- **D3. Edge periods:** allow in holdouts (recommended), or restrict holdouts to the three
  interior periods? User decision: *yes, allow.*
- **D4. Referent-date leaks:** drop pairs that point into a held-out cell by either date
  (recommended)? User decision: *No, and the reason here is important; I want to make sure we're talking about the same thing. In /sft I believe we defined the referent date as the date of the voice speaking. So, for instance, an 1890 book about 1850 has a referent-date of 1890. An 1890 book is referent-dated to 1850 only if written in 1850. The phrase "referent date" may now actually be a misnomer for the way we're treating this; if I understand the situation correctly, it's closer to a date of actual composition. If I'm right about this, we should only be holding volumes out by referent date, not date of publication; if it's later, the book is likely just reprinted. But check that I am correct and advise whether to correct the term.*

  **Finding (2026-12-20).** You're right. `sft/production-codebook.md` defines `referent_date`
  as "the date of the voice, not the date of the events described". It defaults to the
  volume's first-publication date and differs only when the span's words were written at
  another time: translations, reprinted essays, quoted letters and dispatches. Stage 2
  (D2 of `stage1b-2-plan.md`) states this year in the question, so the model is told the
  voice date, never the publication date.
  - 337 pairs (144 volumes) have a voice year different from the publication date. 253
    are earlier (e.g. Irving's 1835 text in an 1859 edition; an 1845 letter quoted in a
    1919 biography). 84 are later, mostly where the publication date is wrong or the text
    is a later edition. 142 pairs change period.
  - No volume has passages in two voice periods, so holding out by volume and by voice
    period agree.
  - **Proposal:** use the voice-year period everywhere in sft-experiments (grid cells, eval
    stratification, holdouts), and drop the either-date rule. Rename the columns in
    `instances.parquet` to `voice_date` / `voice_year`. "Referent" suggests the date of what
    is referred to, which is the opposite. "Composition date" is close but wrong for quoted
    material: the date belongs to the voice in the span, not to the book. Files in `sft/`
    keep the old name; a glossary line in `sft-experiments` records the mapping.
  - **A residual fuzz, not a leak:** "around" phrasing shifts the stated year by 2–3, which
    moves 85 pairs' stated year into an adjacent period (9 of them outside 1831–1930).
    Century-part phrases ("the middle of the nineteenth century") span periods by design.
    I'd assign cells by voice year only and accept this fuzz, since near a boundary it is
    what the model should learn anyway.

- **D5. ChronoLogic matching:** persons by name plus life dates with a hand check of the
  undated cases; corporate works by title only; different volumes of a serial not held out.
  Agreed? User decision: *Agreed.*
- **D6. Learning-curve ranks:** define them now (cheap), or skip? User decision: *Sure, define them. I guess each pair's rank will be different in the different subsets, e.g. full, each held-out set, and the size-matched set?*

---

## Implementation status (2026-12-20): built and frozen

**Voice date.** `referent_date` / `referent_year` are renamed `voice_date` / `voice_year` in
`instances.parquet` (glossary in `build_instances.py`). `period` is now the bin of
`voice_year` everywhere. The either-date rule is gone (D4).

**Files**

| File | What it is |
|---|---|
| `chrono_match.py` → `data/chrono_candidates.csv` | 34 candidate volumes with automatic verdicts |
| `data/chrono_decisions.csv` | hand decisions, one per candidate (read by `holdouts.py`) |
| `holdouts.py` → `data/splits_1b.parquet` | frozen per-pair columns; refuses to overwrite without `--force` |
| `holdout_cells.yaml` | the S and C cells, classes, seeds, balance figures |
| `data/holdouts_report.md` | counts per cell and split, margins, largest author groups |
| `tests/test_holdouts.py` | 9 checks (disjointness, sets, design, reproducibility) |

`build_instances.py` merges `splits_1b.parquet` into `instances.parquet`, adding
`chrono_hold`, `author_group`, `split`, `holdout_class`, `in_sft_full`, `in_sft_restricted`,
`in_sft_matched` and `curve_u`.

**Results**

- **ChronoLogic holding cell:** 24 volumes, 54 pairs.
  - Persons: Simms ×3, Charles Davies ×4, Greenleaf ×2, Dewey ×2, Blake ×2, Michael Foster,
    Packard, Jenks, Bolton, Marsh-Caldwell, Boynton, James Greenwood.
  - Same works: Mansfield, Stephens's *Incidents of travel*, Cossa, Van Dyke.
  - Released 10: five serial volumes (Statistical Society ×4, American Chemical Society),
    three namesakes, Wentworth (birth years differ), and Fulton's *Text book of physiology*
    (generic title).
- **Author groups:** 3,657. Persons are keyed by name and birth year; corporate and
  anonymous works by author plus title root; editions and duplicates are joined through
  `work_cluster_id` / `dup_group`. The largest group is Dickens (10 volumes).
- **Eval split:** 1,469 pairs (15%), seed 4 of 20. Every cell is within 0.7 pairs of its
  target. Margins (response mode, template, answer type, nationality, gender) match train
  within a few points.
- **Holdout cells** (seeded search among 500 valid designs; class means 120–126 training
  pairs vs. a grid mean of 124):
  - joint: law 1871–90, life writing & travel 1851–70, periodical 1871–90, poetry & drama
    1911–30, politics 1831–50, religion 1831–50;
  - SFT-only: essays & oratory 1891–1910, fiction 1851–70, government 1911–30, history
    1911–30, instruction 1831–50, science & technical 1891–1910;
  - CPT-only: essays & oratory 1851–70, fiction 1891–1910, government 1831–50, history
    1891–1910, instruction 1871–90, science & technical 1911–30.
- **Training sets:** full 8,324 pairs; restricted (minus S) 6,847; matched 6,847, which keeps
  every cell and has ~79% of each grid cell's pairs. The unassigned pairs (1,002 train) are
  in all three.
- **Curve ranks (D6):** one `curve_u` per training pair, uniform within its cell. Any set's
  subset at fraction *q* is its pairs with `curve_u ≤ q`, so subsets nest across sizes and
  stay stratified. The matched set is itself the lowest-ranked pairs in each cell.

**Not done here:** the CPT side of C (applying the treatise rule to the CPT corpus without
the hand lists) waits for CPT planning.
