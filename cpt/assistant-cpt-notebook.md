# Assistant lab notebook for the CPT dataset

Claude writes here; the user writes in `human-cpt-notebook.md`, which Claude does not edit.

## 2026-12-28: plan drafted (`plan.md`), awaiting answers to Q1–Q16

- **Pool.** Stage 0 kept volumes, minus the Stage-0 eval 500, minus SFT eval, hold and
  dev-slice authors, with at most 4 volumes per author. That leaves 74.8k volumes, all with
  enriched text on PRO-G40. Corporate authors must be keyed by author + title root. Keying
  them by corporate name cuts the pool to 52k.
- **Estimated supply** (word count × 1.3 × 0.85; both factors unverified): 7.95B tokens whole,
  3.5B at a 64k-token cap per volume. 1831–50 has about 573M whole and 229M capped.
- **New finding: an IDI copyright cliff.** Kept volumes number about 1,750–2,200 a year in
  1916–22 but only 300–365 a year in 1923–29, and 192 in 1930. Date handles for 1923–30 will be
  sparse whatever we do.
- **Main proposals:**
  - budget 260M for 1831–50 and 420–440M for each later period;
  - SFT v2 labels are gold;
  - print a field only when it is confident; withhold liberally for model G (the
    "probable cell");
  - a cheap title-page auditor, scored first against the SFT audit decisions;
  - one window per row with no packing (the current code already cannot leak prefixes);
  - fixed text length per window, so all three variants share identical text.

## 2026-12-30: Q1–Q16 answered; plan revised

- **Where things are:** the user's inline answers stay in `plan.md` §7. A "Decisions" block at
  the top summarises them, and the body now follows them.
- **Supply:**
  - about 40k volumes;
  - per-volume cap of 48 windows in 1831–50 and 1923–30, 32 elsewhere;
  - 6 volumes per author before 1851;
  - budget about 300M for 1831–50 and 420–430M for each later period;
  - no non-IDI text.
- **Genre mix:** ∝ n^0.75 within a period.
- **Labels:**
  - fallback-only genre labels are withheld; the auditor confirms labels and never invents
    them;
  - strong-tier labels are trusted only after a spot-check;
  - translations keep their text but lose date and author fields;
  - edited and compiled volumes lose author fields;
  - `author_prob ≥ 0.5` is kept for now;
  - title-page credentials may supply physician or clergyman as occupation.
- **Auditor pilot:** Haiku 5.5, Sonnet 5.6 and an open-weight model on one or two B200s.
- **Prefixes:** fixed field order, adopted after discussion. Evaluation contrasts change only
  a field's value, and an SFT prefix is a CPT prefix minus its last two lines. The tie between
  position and field gets a reversed-order check at evaluation time.
- **Audience:** inclusion stays at 0.6, unlike the master plan's 0.85 for SFT.
- **Holdout grid:** remixed in another session (`sft-experiments/holdout_cells_v2.yaml`).
  CPT model G strips the 12 `C_held_out_of_cpt` cells of v2. `holdout_cells.yaml` stays as
  the v1 record. The grid table in `main-experimental-plan.md` still shows v1.

## 2026-12-30: steps 1–3 run (pool, ChronoLogic rerun, label ledger v0)

Code is in `cpt/`: `common.py`, `pool.py`, `measure.py`, `chrono_match.py`, `labels.py`,
`tests/test_cpt.py` (28 pass). Run with `/Users/tunder/Dropbox/python/py310hf/bin/python3`.
The outputs are in `cpt/work/`, each with a `*_report.md`.

- **Pool** (`pool.parquet`):
  - Base: Stage 0 kept volumes, minus the Stage-0 eval 500.
  - Minus 728 author groups that hold an SFT eval, hold or dev-slice volume (3,238 volumes).
  - Minus 74 ChronoLogic author groups (345 volumes).
  - Result: **97,651 volumes, 81,996 within the author cap** (4 per group, or 6 before 1851).
  - Author groups use sft-experiments' own `author_key`, joined through work_cluster_id and
    dup_group.
  - The cap is stored as ranks (SFT train volumes first), not applied.
  - 1,911 pool volumes share an author group with a Stage-0 eval volume. They are kept and
    flagged `stage0_eval_author`, so they can be dropped if that set is ever used for
    evaluation.
- **Measurement** (1,000 volumes, 100 per decade):
  - Talkie gives **1.09 tokens per enriched-text word**, not 1.3.
  - Dedup + English + bpb ≤ 2.5 keeps **91%** of middle-matter tokens, not 85%.
  - Net: clean supply is about 10% below the plan's estimate, about 8.3B within the cap.
  - At the 48-window cap, 1831–50 has about 337M clean tokens. The 300M target means taking
    almost everything.
- **ChronoLogic** (`chrono_candidates.csv`): 445 candidate volumes in 130 groups.
  - Automatic verdicts: 264 hold, 132 check, 49 release.
  - `chrono_decisions.csv` holds my drafted calls on the 132 check volumes (64 hold,
    68 release).
  - It also overrides three automatic holds: Lazarus and Westlake are released as
    namesakes; William Wright (b. 1837) is held. **Awaiting the user's approval.**
  - Two rows are marked `ask`: James Wilson of Hawick, and William Wright.
- **Labels** (`labels.parquet`), within the cap, by token share:

  | Status | Genre token share |
  |---|---:|
  | Gold (SFT v2) | 4.0% |
  | Strong-tier, awaiting spot-check | 56% |
  | Awaiting full audit | 13.6% |
  | Withheld (fallback only) | 6.8% |
  | None | 20% |

  - If every candidate and audited label passes, genre is printable on **73.9% of tokens**,
    against a target of ≥ 70%.
  - Audit queue: 6,055 STM candidates, 3,983 government, 1,031 fiction/poetry/drama
    classifier disagreements, and 3,863 unresolved juvenile signals.
- **Decision to confirm:** the STM rule (treatise + LC class SCIENCE/MEDICINE/TECHNOLOGY)
  sends a volume to audit even when its treatise label rests on fallback evidence. SFT did
  the same: all its fallback STM treatises were hand-audited and made assertable. Every
  other fallback-only label is withheld, per Q5.
- **Model G:** probable groups withhold date and genre on 20.0% of volumes (23.8% of
  tokens). The best label alone would withhold 16.1%. The extra 4 points is the price of
  recall.
- **Fixes found on the way:**
  - Stage 0's "religion (holy)" is aliased to the approved "religion (holy text)".
  - chrono_match's CORPORATE regex counts any name ending in "." as corporate, which would
    have blanked author fields on about 17k persons. labels.py uses its own test instead.
  - Serial status alone no longer blanks author fields.
- **Not yet done:** step 4 (the auditor pilot) and everything after it.

## 2026-12-30: ChronoLogic decisions approved

- The user approved every drafted call in `chrono_decisions.csv` (conf now `approved`).
- The two `ask` rows were decided by the user (conf `user`):
  - James Wilson's Hawick memoir is **released**; the user has confirmation it is a
    different James Wilson.
  - *The power behind the Pope* stays **held**, since it is unclear whether its author is
    William Burnet Wright.
- After the rebuild: 73 author groups held (344 volumes). The pool is **97,652 volumes,
  81,997 within the author cap**. Labels rebuilt; 28 tests pass.

## 2026-12-30: step 4, auditor pilot

Code is in `cpt/audit/`: `draw_pilot.py`, `codebook.md` (system prompt), `auditor.py`
(Batches API, structured output, cached prompt) and `pilot_report.py`. The scores are in
`pilot_report.md`.

- **Pilot set:** 753 SFT volumes with audited v2 labels.
  - All 302 genre-audit (fallback) decisions, 189 juvenile decisions, and all 52 STM
    vetoes, exclusions and additions.
  - Plus 60 kept STM treatises and 150 random volumes.
  - The proposed label is what CPT's rules give from Stage 0 metadata.
- **Runs:** Haiku 5.5 at low and medium effort, Sonnet 5.6 at low. Total cost **$1.99**;
  no failed requests.
- **Scoring fix:** a proposed broad label ("government") counts as right when the audited
  label is one of its subtypes ("government (report)"). Printing the broad label is true.
  Exact matching had made it look as if every auditor confirmed 25–56 errors.
- **Results on the hard strata** (fallback + stm_hard + juvenile):

  | Auditor | Confirm precision | Error catch | Keep rate (correct labels confirmed) | $ per 10k volumes |
  |---|---:|---:|---:|---:|
  | Haiku 5.5, low | 96.4% | 96.7% | 59% | 1.14 |
  | Haiku 5.5, medium | 97.1% | 97.2% | 65% | 1.61 |
  | Sonnet 5.6, low | 96.0% | 95.8% | 69% | 23.66 |

  - All three clear the 95% bar, but the Wilson lower bounds are about 93%.
  - All 52 STM vetoes and additions were rejected by every model.
  - Alternative labels match the gold label only about 40% of the time. Per the plan, they
    feed the probable cell and are not printed.
- **Juvenile (candidates):** precision of `y` is 96–97% for all three. **Recall: Sonnet 93%,
  Haiku 77–79%.** Haiku leaves more books `unsure`.
- **Keep rate is the real cost.** 25–40% of correct labels come back `reject` or `unsure`.
  Reading them, many are defensible quarrels with the gold label:
  - teachers' manuals labelled "history";
  - schoolbooks labelled STM;
  - "Operas every child should know" labelled fiction.
  - The biggest single pattern is STM → `textbook`. My codebook's rule S1 (an elementary
    science schoolbook is a textbook) is stricter than SFT's STM convention.
- **Consequences for the plan:**
  - **Coverage:** audited classes keep about 2/3 of their labels, so the potential genre
    coverage falls from 73.9% to about 69%.
  - **Spot-checks can't use the auditor's verdict as the precision measure.** Its rejection
    rate on correct labels would fail every label. Disagreements in a spot-check need a
    person to read them, or a looser test.
- **Open-weight:** not worth testing.
  - Haiku would audit every selected volume (~40k) for about $6.
  - Sonnet would cost about $23 for the scoped audit, or about $95 for every volume.
  - Sonnet's measured output is 243 tokens, a third of my guess, which halves its estimate.

## 2026-12-30: Sonnet chosen for the scoped audit; rule S1 loosened

- **Decision (user):** Sonnet 5.6 at low effort runs the scoped audit. Haiku with gentler
  instructions (flag only very clear errors) on the remaining volumes may follow; to be
  decided after the scoped audit.
- **Rule S1 loosened.** Level and audience no longer matter: a book that teaches a science
  is `treatise (STM)`, schoolbooks included, and `textbook` is also accepted for a science
  schoolbook. SFT's own gold labels use both for school science books.
- **Pilot rerun (Sonnet, low, new codebook hash), hard strata:**

  | Metric | Before | After |
  |---|---:|---:|
  | Confirm precision | 96.0% | 96.2% |
  | Error catch | 95.8% | 95.3% |
  | Keep rate | 69% | **81%** |
  | Kept STM treatises confirmed | 70% | 85% |
  | Juvenile stratum, genre kept | 52% | 75% |

  - All 52 STM vetoes and additions are still rejected.
  - Cost $1.77.
- **Scoped set** (`audit/build_scope.py` → `audit/scoped/sample.parquet`): 16,505
  within-cap volumes.
  - Purposes: genre 11,069, audience 3,863, spot 1,773 (40 per strong-tier label, spread
    by period), author 200.
  - The audit comes before selection (plan step order), so this covers every within-cap
    volume, not only the ~40k that selection will take.
  - Measured cost: **$39**, against my earlier $23, which assumed selection came first.
- `auditor.py` now takes `--set pilot|scoped`. Replies carry their set.

## 2026-12-30: scoped audit collected

- **Run:** 16,505 volumes, Sonnet 5.6 low, four batches; no failed requests; **$37.87**.
- **Genre audits (11,069 volumes):** 70% confirm overall.

  | Class | Confirmed |
  |---|---:|
  | STM candidates | 74% |
  | Government | 70% |
  | Fic/poe/dra classifier disagreements | 53% |

- **Audience audits (3,863 volumes):** juvenile 1,607, adult 1,464, unsure 792.
- **Title-page flags across all audited volumes:**
  - roles on 995 volumes (edited 366, anthology 364, translated 287, compiled 219);
  - credentials on 3,585;
  - edition statements on 955.
- **Spot-checks fail broadly** (`audit/scoped/spot_by_label.md`). Only 6 of 46 strong-tier
  labels reach 93% confirm: drama, debates, fiction (novel), poetry, sermons, lectures.
  - **Subtype errors:** some labels are right at the broad level but wrong in the subtype.
    - fiction (tales) 20% → 98% broad; fiction (stories) 28% → 90%;
    - religion (holy text) 0% → 90% (they are Bible commentaries, not Bibles);
    - periodical (scientific journal) 28% → 92%; poetry (songs) 62% → 90%.
    - For these, printing the broad label is the obvious fix.
  - **Genuine genre errors:** guide 50%, the politics family 30–65%, religion 68%,
    letters, diary, essays. Reading the disagreements, most rejections are real errors, not
    auditor strictness:
    - "Manual of applied mechanics" labelled guide;
    - "Life of Christian Daniel Rauch" labelled religion;
    - "Studies in East Christian and Roman art" labelled religion.
  - The pilot's keep rate on correct labels (~80% on the random stratum) explains part of
    the gap for labels near 80% (history, law), but not for those at 30–60%.
- **Consequence:** the strong tier is less precise per label than the overall 92% suggested.
  Under the plan's rule (a failing label → audit all its volumes), nearly every candidate
  volume needs the auditor: 37,162 not yet audited.
  - Sonnet would cost about $88; Haiku about $6.
  - Awaiting the user's decision. labels v1 is not built yet.

## 2026-12-30: stopping rule for the strong-tier audit (`audit/stopping.py`)

- **User's request:** don't audit all 37k remaining candidates. Stop per genre once selection
  has enough confirmed volumes, and audit SFT volumes first ("two birds, one stone": SFT's
  strong-tier v2 labels were never hand-audited either).
- **Rule:**
  - Each period × grid-group cell gets its selection allocation A: the period budget split
    ∝ supply^0.75, water-filled, with "unassigned" competing.
  - Supply is capped clean tokens (measured tokens per word; 96k cap before 1851 and after
    1922, 64k elsewhere).
  - A cell stops once its confirmed tokens reach fill × A.
  - "Confirmed" means one of:
    - an auditor confirm;
    - a reject whose alternative is in the same grid group (the broad label is printable);
    - a label that passed its spot-check outright (drama, fiction (novel), speeches
      (debates));
    - an SFT label that was hand-audited.
  - Queue order inside a cell: unaudited SFT strong-tier volumes first, then candidates in
    seeded order.
  - Expected yield per label comes from the spot-checks. Each wave audits 1.15 × the expected
    need; later waves top up.
- **Estimate:**

  | Fill | Audits | Cost | Cells short even if fully audited |
  |---|---:|---:|---:|
  | 1.0 | 25.7k of 37.9k | ~$61 | 29 of 60 (mostly 1831–1890) |
  | 0.8 | 21.3k | ~$50 | 15 |

  - Auditing everything would cost $88.
  - The savings come almost entirely from 1891–1930, where supply exceeds allocation.
  - The early periods have to be audited in full either way.
- 2,108 SFT train volumes are in the first wave. Another 431 SFT eval/hold volumes with
  unaudited strong-tier labels (outside the CPT pool) cost about $1 more and would check
  SFT's eval labels.
- Nothing in SFT is edited from here; findings go back to sft-experiments.

## 2026-12-30: strong-tier audit done (waves 1–2)

- **Waves:**
  - Wave 1: 26,152 volumes (23,724 candidates, 1,997 SFT train, 431 SFT eval/hold).
  - Wave 1b: the 111 SFT train volumes in cells needing no audit.
  - Wave 2: 63 top-ups in two instruction cells.
  - Cost **$62.0**; no failed requests. One refusal, retried once: HC1H91, *Pathogenic
    microörganisms*. It gets no genre line.
- **Stopping rule outcome:** 12,012 candidates were never audited. All cells whose supply
  exceeds their allocation are now full of confirmed volumes. Allocation filled by confirmed
  tokens, excluding unassigned:

  | Period | Filled |
  |---|---:|
  | 1831–50 | 194/244M (80%) |
  | 1851–70 | 251/341M (74%) |
  | 1871–90 | 339/355M |
  | 1891–1910 | 349/349M |
  | 1911–30 | 336/344M |

  - 28 cells are short even after a full audit, mostly before 1871 (politics, religion,
    government, law). Selection fills them with unconfirmed text that prints no genre line,
    or passes the shortfall to other groups.
- **Total auditor spend so far:** pilot $3.76 + scoped $37.87 + waves $61.97 ≈ **$104**.
- **SFT findings** (`audit/sft_findings.csv`, for the sft-experiments session; nothing edited
  here):
  - 2,539 SFT volumes whose strong-tier v2 labels were never hand-audited: confirm 1,815
    (71%), reject 619, unsure 105.
  - Eval split: 308 confirm, 94 reject, 16 unsure.
  - **367 rejections move the volume to another grid group.** Commonest moves:
    - politics → essays & oratory (30);
    - instruction → STM (25);
    - periodical → government (15);
    - instruction → life writing & travel (12);
    - politics → history (12);
    - government → STM (12).
  - This bears on SFT holdout cells, since group membership defines cells, and on SFT
    genre labels generally.
- **Next:** labels v1 (apply verdicts, the broad-label fallback, audience, roles and
  credentials), then selection.

## 2026-12-30: what the audit does to SFT genre labels (`audit/work/sft_outcomes.parquet`)

- SFT has 4,005 volumes (9,847 pairs). 3,551 volumes (88.7%) and 8,700 pairs (88.4%) carry a
  v2 genre.
- **Outcomes if the audit is applied:**

  | Outcome | Volumes | Pairs | Share of genre-bearing volumes |
  |---|---:|---:|---:|
  | Kept as is (incl. 611 hand-audited) | 2,636 | 6,477 | 74% |
  | Coarsened to the broad label | 186 | 424 | 5% |
  | Changed group (other-group alternative offered) | 409 | 1,024 | 11.5% |
  | Lost: unsure | 117 | 297 | |
  | Lost: rejected, no alternative | 42 | 105 | |
  | Lost: same-group alternative but a different genre | 35 | 87 | |
  | Not audited (outside the pool, or beyond the author cap) | 126 | 286 | |

  The three loss rows total 194 volumes and 489 pairs, 5.5% of genre-bearing volumes.
- **Coverage:** genre on 88.7% of volumes now.
  - **70.5%** if every rejection without a same-genre alternative is withheld.
  - **About 81.6%** if the other-group alternatives were adopted.
  - Pairs: 88.4% → 70.1% / 81.4%.
- **Alternatives are ~80% right at group level.** The only valid test is the pilot's
  fallback stratum, which has independent hand-audited gold: 114 of 142 other-group
  alternatives matched the gold group.
  - That is below the 90% bar for printing alternatives directly.
  - Caveat: in the pilot's random, juvenile and stm_ok strata the "gold" genre is itself an
    unaudited strong-tier label. Their 0/88 agreement says nothing about alternatives, and
    the pilot's keep rate on those strata was measured against labels that may be wrong.
- **Holdout cells:** the 409 group changes include 52 volumes in cpt_only cells, 48 in joint
  and 22 in sft_only.
- **Option:** a second-opinion pass. Send each other-group alternative back to the auditor as
  the proposed label, in a fresh request, and adopt it only if confirmed. Confirm precision on
  proposed labels is ~96%, though agreement with its own earlier answer may inflate that.
  - SFT: 409 volumes, about $1. CPT: 7,781, about $18.
  - The 126 unaudited SFT volumes cost about $0.30.

## 2026-12-30: second opinion on other-group alternatives is uninformative

- **Run** (`audit/second_opinion.py`, Sonnet medium, the alternative sent back as the
  proposed label in a fresh request): 1,939 volumes (SFT 409, CPT pre-1871 1,530), $4.82.
  - Confirm 1,892 (97.6%); unsure 46; reject 1.
  - SFT human queue: 13 (`audit/review/second_opinion_queue.md`).
- **Calibration** on the pilot's fallback stratum, the only set with independent hand-audited
  gold: 142 other-group alternatives, 114 right at group level. The second opinion confirmed
  141 of 142, including 28 of the 28 wrong ones. Precision of adopted alternatives stays at
  **80%**. Cost $0.35.
  - So a confirm here adds no information. The model agrees with its own suggestion.
- Several of the 28 "wrong" ones are boundary cases where both labels are defensible:
  - *Seekers after God*: biography vs gold religion;
  - *Robert Owen and his social philosophy*: biography vs political theory;
  - *Psychology*: STM vs textbook.
  - So 80% is a floor on usefulness, not a measure of nonsense.
- **Nothing applied.** Options are for the user to decide.

## 2026-12-30: choice test also fails to discriminate; human review sheet for SFT

- **Design** (`audit/choice.py`, Sonnet medium): the auditor sees both labels (the v2 or first
  label and the suggestion) as A and B, in seeded random order, and answers A, B, both or
  neither. Label definitions and rules P1 and S1 come from codebook.md.
- **Calibration** on the 142 pilot fallback volumes, $0.29:
  - The suggestion won 128, both 14, the first label 0, neither 0.
  - Adopting the suggestion when it wins: 82.8% right at group level (106/128), against 80%
    adopting all.
  - It never chose the first label, even in the 11 cases where gold agrees with it.
  - In 17 cases gold is a third label.
- **Conclusion:** automatic checks top out around 80–83% on other-group suggestions. That is
  far better than the first labels they replace (in this set, which is fallback labels), but
  below the bar.
- **SFT:** human review of all 409. Sheet: `audit/review/sft_genre_review.md`; decisions go in
  `audit/review/sft_genre_decisions.csv`.
- **CPT pre-1871:** the 1,496 suggestions await the user's call: adopt at ~80%, or withhold.

## 2026-12-30: user's reading of the 28 calibration "errors" (`audit/review/calibration_errors.csv`)

- The user marked each of the 28 pilot fallback volumes where the auditor's other-group
  suggestion disagreed with the hand-audited gold.
- **Suggestion acceptable: 17.**
  - 15 outright: the user's label is in the suggestion's group, or "both".
  - 2 noted as acceptable though not preferred: *Elements necessary to the formation of
    business character* (guide), *Papers read before the Jews College Literary Society*
    (society journal).
  - Gold was itself wrong in some: *Victor Emmanuel's political work* is a volume of the
    Atlantic Monthly, miscatalogued.
- **Suggestion wrong: 11.** *Genius and degeneration* is counted wrong: better left without
  genre, though defensible.
- **Recomputed precision of other-group suggestions** on the calibration set:
  - **131/142 = 92.3%** (Wilson lower bound 86.6%);
  - 129/142 = 90.8% (lower bound 85.0%) if the two "acceptable" ones count as wrong.
  - Before the user's reading: 80%.
- **Decision (user note): psychology counts as STM.** The hand audit had kept it out, but the
  user now accepts treatise (STM) for psychology books (*Psychology*, *Fundamentals of
  psychology*, *Psycho-analysis*, *Scientific mental healing* "defensibly medical", *The
  emotions and the will*). This agrees with codebook rule S1.
- **Caveat:** the calibration volumes are fallback labels. The SFT 409 and the CPT suggestions
  are rejects of strong-tier labels, which may differ.

## 2026-12-30: labels v1 built (`labels_v1.py`, `work/labels_v1.parquet`, `work/labels_v1_report.md`)

- **User decision:** adopt the auditor's other-group alternatives for both CPT and SFT ("remaining
  errors are not mission-critical"). Precision after the user's reading is ~92%.
- **Genre rules:**
  - confirm → the label;
  - reject with a same-broad alternative → the broad label;
  - reject with another alternative → that alternative's broad label (treatise (STM) kept whole);
  - unsure, or reject with no alternative → withheld;
  - unaudited candidates → printable only for the three spot-check-trusted labels, otherwise
    withheld.
  - Second-opinion and choice-test replies are ignored when building labels.
- **Within-cap pool (81,997 volumes):**
  - genre printable on 50.1% of volumes and 55.9% of tokens;
  - adopted alternatives 7,223 volumes (8.7% of tokens).
  - After the plan §3.3 allocation, genre should print on about **78% of selected tokens**:
    1831–50 74%, 1851–70 71%, later periods 81–82%. That sits within the 10–15 point allowance
    below SFT.
- **Other fields:**
  - Audience: audited juvenile candidates y → juvenile, n → adult, unsure → withheld. 2,507
    juvenile volumes printable.
  - Date: withheld for translations (1,005) and for later editions stated on the title page
    (2,256). The regex covers ordinals, new, revised, enlarged, corrected and "revision of";
    "Author's edition", "Copyright edition" and similar stay dated.
  - Author fields blanked: corporate 12,179; edited, compiled or anthology 1,843;
    translation 972; periodical (final group) 264.
  - Title-page credentials fill an empty occupation (physician or clergyman) on 835 volumes. A
    credential that contradicts the Wikidata occupation class withholds occupation (32 of 651).
- Model G withholds 21.4% of volumes (v0: 20.0%); probable groups now include adopted
  alternatives.
- **SFT:** `audit/sft_relabel.csv`, one row per SFT volume with v2 and v3 labels and the
  outcome, for the sft-experiments session to apply as a v3 variant. Not applied from here.
  - Genre coverage goes from 88.7% to 84.7%; the group changes on 409 volumes.
  - The 126 SFT volumes outside the CPT pool keep their v2 label (not audited).
- Tests: 41 pass, including 6 new tests for v1.
- **Next:** step 6, selection.

## 2026-12-30: last 126 SFT volumes audited; hand-off written

- The 126 SFT train volumes outside the CPT pool were audited (wave3_sft, Sonnet low, $0.29).
  Every SFT v2 label is now audited or hand-audited.
- `labels_v1.audit_replies` now reads every wave file except the second-opinion and
  calibration sets.
- **SFT totals:**
  - genre group changes 423 (train 370, eval 53);
  - genre lost 165 (train 143, eval 20, hold 2);
  - coverage goes from 88.7% to 84.5%.
- **Hand-off** for the sft-experiments session: `cpt/sft-relabel-handoff.md`. It notes that
  the user will likely hand-judge the 73 eval volumes that change group or lose their genre.
- Total auditor spend to date: about $115.

## 2026-12-30: step 6, volume selection (`selection.py`, `work/selection.parquet`, `work/selection_report.md`)

- The file is named `selection.py`, not `select.py`, which would shadow the stdlib `select` module.
- **Method** (plan §3.3):
  - Strata: period × grid group. The group comes from the printable v1 genre, else the v0 rule
    label's group, else unassigned.
  - Allocation: ∝ supply^0.75, water-filled.
  - Fill order within a stratum: SFT train, then a seeded 15% of printable juveniles, then
    printable genre, then the rest; seeded order within each tier.
  - Dev split: 1% of volumes by author group, no SFT volumes.
- **Result:** 41,620 volumes and 2.002B clean tokens, from 81,997 within the author cap. Every
  period is on budget and every stratum is filled (fill 1.00).
  - Every SFT train volume in the pool is selected (3,185).
  - Dev: 417 volumes, 19.8M tokens.
- **Genre printable on 77.7% of tokens:** 1831–50 73.4%, 1851–70 70.7%, later periods 80–82%.
  - Unassigned strata are ~18% of tokens and print no genre, by construction.
- **Juvenile 4.1% of tokens.**
  - Giving every juvenile priority overshot to 5.9% (9.3% in 1891–1910); with no priority the
    share was 3.8%. The 15% priority share was tuned to the plan's ~4%.
  - Before 1851, juvenile supply limits the share to 2.4%.
- **Other fields printable on tokens:** date 92.9%, audience 98.7%, gender 64%, nationality
  33%, occupation 41%.
- **Model G:**
  - Volumes touching a held-out cell are 22% of tokens (date and genre withheld).
  - Each held-out cell gets 13–41M selected tokens, mostly genre-printable. The smallest is
    politics 1831–50 (13.4M, of which 8.9M printable).
- 46.7% of selected volumes exceed their per-volume cap and will contribute a middle run (step 7).
- Tests: 46 pass.
- **Next:** step 7, text extraction and windows.

## 2026-12-30: step 7 started: windows.py and the Q15 cleaning sample

- **`windows.py`**:
  - Cleaning: drop `<aside>` duplicates (the representative copy stays inline); drop
    paragraphs with bpb > 2.5 or in a section with bpb > 3.5; drop languages other than `eng`
    (`UNKNOWN` counts as other).
  - SFT 8-gram shingle exclusion (≥ 3 hits), applied to SFT volumes only.
  - Greedy paragraph packing into windows of at most TEXT_BUDGET tokens; re-tokenized, then
    trimmed if seams merge.
  - Windows under 1,000 tokens dropped; per-volume cap 48/32, keeping a single centred run.
- **Budget:** the longest prefix any selected volume can get is 47 tokens (plan guessed 60–80).
  TEXT_BUDGET = 1968, with a 32-token margin for step-8 wording.
- **Test on six volumes:** windows average about 1,880 tokens. SFT overlap removes 300–450
  words per SFT volume.
  - Title-page debris sits at the start of the middle matter and gets into the first window.
- **Finding for Q15:** in bpb 2.0–2.5, the kept paragraphs are almost all tables, indexes and
  lists. Elizabethan verse also scores 2.0–2.35, so lowering the bpb threshold would cut
  poetry.
- **Proposed digit rule:** drop paragraphs of ≥ 6 words where > 30% of words contain a digit.
  - On a 300-volume sample, it removes about 2.1% more words, mostly in bpb 1.5–2.5, where
    25–38% of words are in such paragraphs.
  - It touches 1.9% of poetry & drama words (verse with line numbers).
- **Review sheet:** `review/cleaning_sample.md`, 40 volumes stratified to poetry, government,
  periodical, STM and unassigned. Struck-through text is dropped. It ends with 60 borderline
  paragraphs (bpb 2.0–3.2).
- **Token budget:** the digit rule and real windowing will put actual tokens a few percent
  under the selection estimates; to be checked after the run (possible top-up).

## 2026-12-30: first full window run (thresholds approved by the user; within-selection dedup)

- **User decisions (Q15):** keep the provisional thresholds, including the digit rule ("where
  you have it is good"). Change dedup so a copy is dropped only if another copy survives in
  our selection.
- **Run:** 4,048 shards, about 12 minutes (dedup pre-pass, then windows).
  - 1,023,811 windows; **1.895B tokens**, 5% under budget.
  - Mean window 1,851 tokens; 143 volumes produced no window.
- **Dedup:** 90% of duplicate copies in selected volumes have no selected representative, so one
  copy is kept (1.34M clusters, keepers in 18.8k volumes).
  - The share of raw words still dropped as duplicates (3.0%) is dominated by a few huge,
    capped volumes that are mostly duplicates (up to 66%), so it says little about what reaches
    the windows.
  - **Bug:** only the first paragraph of a kept multi-paragraph `<aside>` was kept. Fixed; the
    test now covers it.
- **Shortfall cause:**
  - Uncapped volumes came in at 0.99 of estimate.
  - Capped volumes came in at 0.93: selection assumed 32 × 2,000 tokens, but windows average
    1,851, so a capped volume yields about 59k, not 64k.
  - With the cap corrected to windows × 1,851, re-selection is a strict superset adding 2,468
    volumes (44,088 total).
- **Other drops (share of raw words):** digits 2.3%, bpb 0.8%, language 0.7%, section bpb
  0.01%.

## 2026-12-30: selection topped up; step 7 windows final

- **Selection:** the token estimate now uses windows × 1,851 for capped volumes and × 0.99
  otherwise. 44,088 volumes, a strict superset of v0 (+2,468; v0 kept as
  `work/selection_v0.parquet`). Dev split 442 volumes (6 earlier volumes changed dev status as
  the author-group draw shifted).
  - Genre printable falls to 76.3% of tokens (1851–70: 66.7%), because added volumes come from
    the low-priority end of each stratum.
  - Juvenile 4.0%.
- **Windows (rerun from scratch with the multi-paragraph aside fix):** 1,091,731 windows,
  **2.021B tokens**.
  - Every period is within 0–2.4% over budget.
  - 151 volumes produced no window. 4.9 GB on disk (`work/windows/`).
- **The aside fix mattered more than expected:** duplicate drops fell from 3.0% to 0.68% of raw
  words (0.23× on the common volumes). Most kept clusters span several paragraphs.
  - Tokens on the common volumes +0.7%.
- **Other drops:** digits 2.3%, bpb 0.8%, language 0.75%.
- Tests: 50 pass. The old run's output was deleted after the comparison.
- **Storage:** the user keeps outputs in Dropbox until the final version is uploaded to Skipjack.
  Step 8 will store window text once, plus per-variant prefix tables.
- **Next:** step 8, prefixes and variants.

## 2026-12-31: non-genre audit findings added to the SFT hand-off

- `audit/sft_relabel.csv` gains columns for audience, roles, translations and edition
  statements, with flags (rows):
  - `juvenile_addition` 77: mostly schoolbooks; the user decides;
  - `juvenile_unsure` 127;
  - `translation_new` 57: blank date and author fields (Q7);
  - `editor_gender_blank` 111: blank author fields (Q8);
  - `later_edition` 209: the user decides.
- The rules live in `labels_v1.sft_relabel`. Hand-audited audience decisions are never
  overridden. A new section of `sft-relabel-handoff.md` covers it.
- The user raised the lack of a single "current best metadata" table alongside the versioned
  dataset snapshots. Proposal in chat: a ledger with precedence rules and a conflict report.
  Pending the user's decision.

## 2026-12-31: project metadata ledger (`metadata/`)

- **Why:** the user asked for one current-best-knowledge table alongside the versioned dataset
  snapshots, so SFT and CPT can't drift apart silently.
- **What:**
  - `metadata/build_ledger.py` → `ledger.parquet` / `ledger.csv`: 98,463 volumes, the CPT pool
    plus SFT; 3,194 are in both.
  - Precedence: user decisions (`decisions.csv`, append-only, currently empty) > hand audits >
    auditor > rules > Wikidata and catalog.
  - Each field has value, tier and reason, plus flags. Each build writes a dated, hashed
    snapshot; `ledger_report.md` lists conflicts and drift.
- **Fixed precedence surfaced a CPT inconsistency:**
  - 663 volumes print "Audience: adult" under the rules although the auditor says juvenile
    (mostly schoolbooks): 537 in the CPT selection, 77 in SFT. 19 more are the reverse.
  - The ledger withholds the audience line for all of these until the user rules on
    schoolbooks. Labels v1 had applied the auditor's juvenile answer only to candidates.
  - Fix in passing: v1 marked every SFT train audience "gold"; only the 205 hand-audited ones
    are.
- **Drift:**
  - CPT labels v1 vs ledger: audience 665, otherwise 0.
  - SFT v2 vs ledger: genre 819, audience 77, gender 166, date withheld 263. Proposed v3 genre
    vs ledger: 0.
- Tests: 8 new in `metadata/tests`; 58 in all pass.
- **Next:** step 8 reads a ledger snapshot instead of labels v1.

## 2026-12-31: user ruling: audited schoolbooks are juvenile

- The user read `review/schoolbook_sample.md`: 20 of the 663 volumes the rules call adult but
  the auditor calls juvenile, 4 per period. Arithmetic and other school texts, advanced and
  vocational school texts, Sunday-school hymnals, advice to the young.
- **Ruling:** count them all as juvenile. In `metadata/build_ledger.py`, an auditor "juvenile"
  now outranks a rule "adult" (tier trusted). The 19 reverse cases (rule juvenile, auditor
  adult) stay withheld.
- **Effect on the CPT selection:** juvenile rises from 4.0% to **5.4%** of tokens (by period
  4.4 / 4.9 / 5.0 / 6.4 / 5.9%). The user accepts going above 4%. No re-selection: text is
  unaffected, only the audience line.
- **SFT:** the 77 `juvenile_addition` volumes are marked decided (juvenile) in the hand-off.
  `juvenile_unsure` and `later_edition` are still the user's to decide.

## 2026-12-31 — Auditor-unsure audience: withheld over rule "adult"

The structured-sft session noticed a gap: the hand-off described Q14 as "no audience line when
the auditor is unsure", but labels v1 and the ledger withheld only for books that had a juvenile
signal. Where there was no signal and the auditor said unsure, the rule default `adult` printed:
820 volumes in the CPT selection (2.2% of tokens; mostly textbooks, then history, STM, fiction),
127 in SFT. The sample sat on the school/adult boundary (Latin exercises, elocution readers,
Sunday-school lessons, *The story of Greece*).

User ruling: no audience line. `audit_overlay` in `metadata/build_ledger.py` now withholds a
trusted rule "adult" when the auditor is unsure (`juvenile_conflict` = "auditor unsure, rule
adult (resolved: withheld)"). Rule "juvenile" (42 in the selection, positive evidence) and gold
values are kept. Result: of 1,455 unsure volumes in the selection, 1,408 print no audience,
42 juvenile, 5 adult (gold). Juvenile share of CPT tokens is unchanged at 5.4%; selection is
unchanged. Ledger snapshot `ledger-2026-12-31-1a79645b5a`; tests pass (8). Step 8 will read the
ledger, not labels v1, so CPT picks this up. The SFT session will use the ledger as is.

Note: two same-day snapshots exist and sort by hash; the earlier one (`7bc52c7cb2`, 10:22) is
kept because it may have been cited. Step 8 takes the snapshot name from `ledger_report.md`.

## 2026-12-31 — Ledger requests from structured-SFT: voice year, wave 4, decisions fix

Request in `cpt/ledger-requests-from-sft.md` (user-endorsed); reply appended there.

- **Voice year dates** (user decision): the SFT voice year sets the date where it departs from
  the catalog date, even over later-edition or translation withholds. 144 volumes; 115 in the
  CPT selection, 47 change period (2.70M tokens). Step 8 must take period and model-G
  withholding from the ledger date, not `selection.period`. Selection was not redone: the
  budget effect is about 0.1%.
- **Wave 4:** the 582 SFT volumes with hand-audited genre had never had the non-genre
  questions. Audited (Sonnet low, $1.42), genre verdict ignored via `NON_GENRE_SETS`. Rerunning
  labels v1 changed pool labels on date tier (57), gender tier (25) and occupation (10); genre
  and audience unchanged.
- **Decisions crash fixed** (numeric cast for date rows).
- Ledger snapshot `ledger-2026-12-31-d34e5dbde9`; 60 tests pass (ledger and CPT). Total auditor
  spend now about $117.

## 2026-12-31 — Step 8: prefixes and variants

`cpt/prefixes.py build` → `cpt/data/` (manifest, README). Reads `work/windows`,
`work/selection.parquet` and the ledger (snapshot `ledger-2026-12-31-d34e5dbde9`).

- **Layout:** text once (`text/`, 3.7 GB zstd), plus three prefix tables (about 19 MB each),
  row-aligned in 10k-row shards. Train 1,080,746 instances / 2.001B text tokens / 43,496 volumes
  (109 shards); dev 10,985 / 20.3M / 441 (2 shards).
- **Draws:** seeded per instance; all 7 uniforms drawn always, so fields are independent. Observed
  share of instances printing each field: date 71%, genre 58%, audience 52%, gender 35%,
  nationality 18%, occupation 22%; empty 11.1% (10% drawn plus volumes with nothing printable).
  "Audience: juvenile" appears in 31,426 instances.
- **Fit:** longest prefix 46 tokens (budget assumed 47); longest instance 2,007. Tokenizing
  prefix + text equals the two encodings concatenated (2,000 sampled, 0 mismatches).
- **Model G:** liberal withholding (probable groups × {selection period, ledger-date period});
  9,807 volumes, 19.3% of instances lose Date and Genre. Uses the ledger date, so the 47
  voice-year period moves are accounted for.
- **Order:** stratified ranks per period × group. The first 50M tokens match the full period and
  group shares within 0.03 points and already cover 19,110 volumes; no two adjacent instances
  share a volume.
- `cpt/work/windows/` (4.9 GB) is now redundant with `cpt/data/text/`; kept until the user says.
- Tests: 53 pass in `cpt/tests`.

## 2026-12-31 — Step 9: report and review sample

`cpt/report.py report` → `cpt/data/report.md`; `cpt/report.py sample` → `cpt/review/sample.md`.
Both read the built `cpt/data/` and the ledger snapshot named in the manifest.

- **Report:** totals; tokens by period × group, with the 12 held cells marked; field coverage
  (known, gold, withheld, printing) overall, by period and by group; value distributions; juvenile
  share by period (4.5% → 6.1%, 5.5% overall); model G by stratum (284M of 386M changed tokens
  fall in held strata, the rest from the liberal rule); order drift at 10M–1B tokens; dev period
  shares.
- **Points worth noting:** genre is known for 76% of tokens, and none of the 386M "unassigned"
  tokens print one. Author fields are thin for government and periodical volumes (corporate
  authors). Coverage of author fields falls across the century (occupation 50% → 34% of tokens
  known). No printed date lies outside 1831–1930.
- **Sample:** 101 instances, one per volume, 20 per period, round-robin over groups, topped up
  to ensure 4 juvenile cases (26 model-G differences appeared unforced). Each shows the metadata
  prefix, the model-G prefix where it differs, the full ledger record with tiers and reasons, and
  the first 1,500 characters of the window. Waiting for the user's read.
- 63 tests pass (ledger and CPT).

## 2027-01-01 — SFT review decisions into the ledger; dataset rebuilt

- Appended the 194 rows of `structured-sft/v3/work/decisions_from_review.csv` (user's SFT v3
  eval review, all gold) to `metadata/decisions.csv`; ledger snapshot
  `ledger-2027-01-01-eaa6153fe2`. Rule tests now exempt fields set by a user decision; new test
  `test_review_decisions_applied`. Reply written in `ledger-requests-from-sft.md`.
- Codebook P1: verbatim legislative debates are `speeches (debates)`; journals and minutes stay
  `government`. Affects future waves only.
- CPT effect: 9 selected volumes (0.51M tokens) gain a Genre line; nothing else changes.
  `cpt/prefixes.py build` rerun: exactly 221 instances' metadata prefixes differ (164 in model G,
  since 4 of the 9 are G-withheld), all from those 9 volumes. Report and review sample
  regenerated. 64 tests pass.

## 2027-01-01 — CPT training code (`cpt/train/`)

The trainer is `cpt/train/cpttrain/` (`data.py`, `train.py`). There is one config per variant:
`cpt_metadataless` for C, D and D′; `cpt_metadata` for E, F, F′ and I; `cpt_model_g` for G. There
is also `cpt_smoke`. Skipjack scripts are in `cpt/train/jobs/` and the usage notes in
`cpt/train/README.md`. 16 tests pass. Nothing has been submitted.

- **Where.** The code lives in `cpt/train/` and imports `sfttrain` rather than forking it.
  - It reuses `build_sharded`, `make_optimizer`, `save_model`, `save_state`, `load_state`,
    `my_micro_batches`, `sharded_logprob_fn` and `collate`, so CPT and full-fine-tuning SFT do
    the same arithmetic.
  - The import works through `$SFT_ROOT`, or the relative path `../../sft-experiments`, which
    is the same on Skipjack.
  - The SFT sync script was left alone; `cpt/train/jobs/sync_to_skipjack.sh` copies
    `cpt/train`, and `cpt/data` with `--data`.
- **Full fine-tuning, not LoRA.** This is continued pretraining on 2B tokens, so every weight
  trains, as in `train_fsdp`. Each 13B run needs at least 2 GPUs.
- **Data path.** The corpus is read as a stream, shard by shard, and each process tokenizes only
  its own micro-batches. Nothing is tokenized up front, and there is no shuffle.
  - Step *s* takes rows `[s·B, (s+1)·B)`.
  - Micro-batches are consecutive rows. There is no sort by length within a step: padding is
    only 3.9% without it, and unsorted micro-batches keep the order plain to audit.
  - Every row is checked: its `instance_id` must match across text and prefix, and its token
    counts must match the stored ones.
- **Leakage (§5.4).** Each instance is one right-padded row, never packed. A test checks that
  a row's log-probabilities are the same alone and in a batch whose neighbours have different
  prefixes.
- **Hyperparameters (my defaults; not tuned).**
  - Batch of 256 instances, about 474k text tokens, giving 4,222 steps.
  - lr 2e-5 with 2% warmup, then cosine decay to 10% over the whole run.
  - AdamW (0.9, 0.95), weight decay 0.1 on matrices only, clipping at 1.0.
  - Milestone saves at 50M, 200M, 500M and 1B tokens (steps 106, 422, 1056, 2111), plus final.
- **Dev evaluation.** All 10,985 dev instances are scored at the start and at every save, under
  the run's own prefixes and the empty prefix. G is also scored under the full metadata
  prefixes, and C under the metadata prefixes. The summary reports bits per character, and
  information gain over the empty prefix by period and by field. This is the quick
  per-field check of §5.5.
- **Long runs.** `--max-minutes` saves the sharded state and exits. `cpt_run.sbatch` is meant
  to be submitted as `--array=0-3%1`, a chain of 12-hour jobs that each resume. A test shows
  that resume and pause are bit for bit: the losses and the final model bytes are the same.
- **Verified locally.**
  - The tests pass.
  - A tiny-model dry run on the real shards completed for all three variants (3 steps, saves,
    dev scores).
  - All 3 × 111 shard pairs are aligned, the longest instance is 2,007 tokens, and stored
    counts match the tokenizer on 300 sampled instances per split and variant.
  - Not verified: anything on GPU or with the 13B model. That is the job of `cpt_smoke.sbatch`.

**Open points for the user.**
1. **The schedule and intermediate checkpoints.** The cosine schedule covers the whole 2B run,
   so the 50M–1B checkpoints are taken at high learning rate, before the decay. They are fine
   for loss curves. If they are meant to stand in for "a 200M-token CPT model", separate
   shorter runs (`--total-tokens`), or a `schedule: wsd` with decay branches, would be cleaner.
2. **"Run each CPT twice"** (main plan). With a fixed order and no dropout, a second run with
   another seed would be bit-identical. Two runs mean something only with a different order or
   a different sample. If that is wanted, it needs a second order seed in `prefixes.py`.
3. **Learning rate.** 2e-5 is a guess: Talkie's final pretraining learning rate is not known
   here. The smoke job's loss curve is one cue; a short sweep over the first 50M tokens would
   be better.

## 2027-01-01 — CPT trainer revised to `sequence-of-training.md`

The user settled the run sequence, schedule and pilot in `sequence-of-training.md` (with notes
from Astra). That resolves the three open points above:
1. The schedule is now warmup, stable, decay, so intermediate checkpoints sit at a constant rate.
2. The replication varies the passage sample and order, not a seed.
3. A pilot chooses the learning rate.

The user accepted two additions, both now also recorded in that file:
- a throwaway cooldown for each pilot candidate;
- mismatched prefixes built from the dev set's own values.

**Changes to `cpt/train/`.**
- **Schedule.** The schedule is set in text tokens: warmup to 40M, hold to 1.8B, linear decay to
  0.1× at 2.0B. Peak lr is 1e-5 until the pilot chooses. Weight decay is 0.01.
- **Saves.** Models are saved at 40M, 100M, 200M, 500M, `half`, 1.8B and the end.
- **Dropped batch.** `drop_last` leaves out the short last batch (170 instances), so the stream is
  4,221 full steps and both halves end on step boundaries.
- **Halves.** X is the stored stream up to the step where 1.0B tokens have been seen (step 2111),
  and Y is the rest. The `half` milestone is the end of the first half in either order. The
  replicate corpus records it in its manifest.
- **Stop point.** `--stop-at-tokens` and `--stop-at-half` save the model and the state, then exit.
  The full run's schedule is kept, and the stop point is left out of the run id. So a pilot
  candidate *is* run 1 interrupted at 100M, and 4a/4b continue from the half. Tested bit for bit
  against an uninterrupted run.
- **Cooldown.** `--cooldown-tokens` loads a run's state read-only and decays linearly from the
  current rate to 0.1× over the next N tokens. It writes only a log and dev scores, to
  `<run>-cool<N>/`. The pilot uses 20M tokens (43 steps).
- **Mismatched prefixes.** `cpttrain/mismatch.py` wrote `cpt/data/mismatched/dev-*.parquet`
  (seed `cpt-mismatch-20270101`).
  - Every printed value is replaced: dates by a year in another period, other fields by another
    dev value, frequency-weighted. Empty prefixes stay empty.
  - The dev set offered an alternative for every field, so the builder's fallback to train
    values was not needed.
  - Longest mismatched instance: 2,001 tokens.
  - `summarize` adds `discrimination_bpc` (metadata against mismatched, empty prefixes left out).
    Every run now scores the mismatched prefixes.
- **Replicate corpus.** `cpttrain/replicate.py` builds Y then X, each half in a fresh stratified
  order (seed `cpt-order-replicate-20270101`, same construction as `prefixes.py`), for the
  metadata and metadataless variants. Dev shards are copied unchanged.
  - Built locally into the scratchpad in about 2 minutes, with a 24 GB peak.
  - Checks passed: the halves hold exactly Y and X, both variants are aligned row for row, and
    the first 20k rows match Y's period shares to 0.0002 and its stratum-group shares to
    0.00006.
  - Order sha256 `46e0ec368249…` (full hash in the README).
  - I recommend building it on Skipjack with `jobs/cpt_build_replicate.sbatch` rather than
    uploading it, and checking the hash.
- **Configs and jobs.** New configs `cpt_metadata_rep.yaml` (tag E-rep) and
  `cpt_metadataless_rep.yaml` (C-rep). New jobs `cpt_pilot.sbatch` (array 0–2: stop at 100M,
  then cooldown) and `cpt_build_replicate.sbatch`. The smoke job now exercises the stop, the
  cooldown and the resume. `cpt_run.sbatch` takes the data folder from the config.

**Verified.**
- 21 tests pass.
- A tiny-model dry run on the real shards worked: the pilot stopped at a milestone, the cooldown
  branched from it, the run resumed and finished, and a run on the replicate corpus completed.
- Not verified: anything on GPU or with the 13B model. Nothing has been submitted.

**Notes.**
- The halves are passage-disjoint but not volume-disjoint.
- A mismatched date can cross a period boundary by a single year, so date discrimination is
  conservative.
- Disk is the tightest constraint: about 185 GB of models per run, 160 GB per resume state, and
  about 640 GB while the pilot's three candidates all exist.
