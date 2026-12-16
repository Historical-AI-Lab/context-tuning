# Implementation plan: Stage 0 (volume gating) and Stage 1a (codebook discovery)

Expands `planning-overview.md` §Stage 0 and §1a into code. Written 2026-12-07.
Read `purpose-of-sft.md` and `planning-overview.md` first.

Figures below come from the current files: `wikimeta/full_record_list_calibrated.csv`,
`wikimeta/author_gender.csv`, `genre/metadata_slim_genre.parquet` (the Phase 2 output)
and `genre/lexical_genre_predictions.csv`. "Reliable author" means
`calibrate.author_prob(row) >= 0.5`, the same rule `assign_gender.py` uses.

---

## Part 1. Metadata audit: does the codebook match the data?

Mostly not. The worked examples show values we don't have. The biggest gap is
nationality.

### 1.1 Nationality: we have Wikidata citizenship (P27), which names sovereign states

`citizenships` is a `;`-joined list of `QID:label` pairs, filled for 81% of
reliable-author rows. Token counts over all rows:

| value | count |
|---|---|
| United States | 36,921 |
| United Kingdom of Great Britain and Ireland | 24,127 |
| United Kingdom | 9,364 |
| Kingdom of Great Britain | 5,500 |
| France | 3,550 |
| Kingdom of England | 2,844 |
| Canada | 1,214 |
| Ireland / Kingdom of Ireland / Irish Free State | 471 / 415 / 100 |
| England | 439 |
| **Scotland** / Kingdom of Scotland | **79** / 33 |
| Wales | 59 |

So: **no "Scotland" and essentially no "England"**. A Victorian Scot or Irishman is a
citizen of "United Kingdom of Great Britain and Ireland" in Wikidata. Labels for the same
country also vary a lot, and two separators occur (`; ` and `;`).

- **"Kingdom of England"** is almost all pre-1707 authors (median birth year 1564:
  Shakespeare, Milton, Chaucer, Hobbes). These are reprints, and Stage 0's
  posthumous-date rule removes them anyway.
- **"Ancient Rome"** (648) and **"Classical Athens"** (411) are translations of
  ancient authors. The same rule removes them.
- **Multiple citizenships** (e.g. UK + US, 250 rows) are ambiguous.

**What we can say:** American, British, Irish (only when Wikidata says so, which is
rare before 1922), Canadian, Australian, French, German and so on. To get
English/Scottish/Welsh/Irish for UK subjects we would need a new Wikidata query for
place of birth (P19) → its country of the UK, run for the resolved author QIDs. That
is cheap to do (one SPARQL batch over the distinct QIDs), but it isn't in the data yet.
See decision D3.

**Proposed representation.** A canonical code in the volume table (`US`, `GB`, `IE`,
`CA`, `AU`, `FR`, `DE`, …, or blank), made by a hand-edited map from Wikidata labels. A
separate **phrasing table** belongs to Stage 2 ("an American clergyman", "an English
physician"). Period usage is "English" more often than "British". Stage 2 can choose
"English" for `GB` with some probability, but that's a phrasing choice, not a fact.
The tagger and codebook should show the canonical demonym ("British", "American").

### 1.2 Occupation: a long list of modern Wikidata labels, not one period term

- Filled for 92% of reliable-author rows.
- Median **4 occupations per author**, with **1,784 distinct labels**. Top labels:
  writer 50.8k, poet 16.5k, novelist 14.8k, historian 12.8k, journalist 12.1k,
  politician 11.0k, **university teacher** 10.7k, playwright 8.1k.
- Many labels are anachronistic or meaningless as a period self-description:
  "university teacher", "researcher", "scientific collector", "science fiction writer",
  "screenwriter", "prose writer", "author".
- Clergy are split across "Anglican priest", "Christian minister", "cleric", "priest",
  "clergyman", "Catholic priest" and others.
- Garbage matches ("badminton player" 867 rows, "jockey" 293) occur almost only in
  *unreliable* author matches: among reliable ones there is 1 badminton player and 20
  jockeys. **The calibrated CSV does not gate occupation or citizenship on author
  confidence. Stage 0 must do it.**

The codebook examples ("physiologist", "cleric and geologist", "poet") imply one or two
period-appropriate terms. To get there we need:

1. `vocab/occupation_map.tsv`: Wikidata label → period term + coarse class, for the
   ~250 labels that cover most volumes. Examples: "Anglican priest" → clergyman /
   CLERGY; "university teacher" → professor / ACADEMIC; "screenwriter" → drop. The rest
   map to blank.
2. A rule that picks a primary occupation. Drop generic labels (writer, author, prose
   writer). Prefer a label that agrees with the genre (clergy + religion, physician +
   medical treatise, poet + poetry). Otherwise take the most specific label, i.e. the
   lowest corpus frequency among mapped labels. Keep up to two, e.g. "clergyman and
   geologist".

### 1.3 Gender: fine as is

`author_gender.csv` gives male 104k, female 11k, blank 48k (70% coverage). Sources are
Wikidata gated on author_prob, then forename and honorific. Codebook `M`/`F` maps
directly. The 5 rows with other labels are treated as blank for prompting, since the
counts are too small to steer on.

### 1.4 Date: `fpub_final` exists for every row, but needs gating

- `fpub_final` is 100% filled. 6,129 rows fall before 1831 and 284 after 1930.
- **12,362 volumes with text have `fpub_final` more than 10 years after the author's
  death.** Examples:
  - Washington Irving's *Columbus*, dated 1892 with p_fpub 0.92. Irving died in 1859.
  - Collected "Works" of Simon Patrick, dated 1858. Patrick died in 1707.
- So a high `p_fpub` does **not** protect against posthumous reprints. Stage 0 needs
  the death rule from the overview.
- Author death year is known for about 65% of rows (Wikidata when the author is
  reliable, else Hathi's dated-name string).

### 1.5 Genre: labels exist; confidence doesn't

- Phase 2 gives `genre_top` with the 23 top-level labels of the taxonomy in
  `purpose-of-sft.md`, plus `none` (24k) and `tie` (6k). It also gives `genre_sub`,
  vote counts in `genre_json`, and `genre_evidence`.
- **There is no confidence score.** Stage 0 has to build one from what exists: winning
  vote count, margin over the runner-up, whether the evidence includes a 655 term or a
  lexical classifier vote above threshold. See 2.3.
- Small name mismatches:
  - the taxonomy says "holy text", the data says `holy`;
  - the codebook's "genre: novel" is a *subgenre* (only 1,106 rows carry
    `genre_sub = novel`; most fiction has no subgenre).
- Proposed display: `genre: fiction (novel)`, or just `genre: fiction` when there is
  no subgenre.

### 1.6 Audience: available, missing from the codebook

`juvenile` is y/n: 4,117 y (p > 0.99 lexical, or a rule). The codebook's input block has
no audience line. Add `audience: juvenile` when y, and omit the line otherwise.

### 1.7 Translation

`is_translation` / `original_language` are filled for only 11% of reliable rows. A
translated book's author metadata describes the original author, not the
translator. That is wrong for "a writer in 1870". The posthumous rule removes most
ancient and early-modern translations. For the rest, if `is_translation` is True, drop
nationality and occupation from the display.

### 1.8 Inconsistencies inside the sft docs (worth fixing before 1a)

| issue | codebook | overview |
|---|---|---|
| metadata shown to tagger | title, date, gender, nationality, occupation, genre | 1f: "genre and date" only |
| opportunities per passage | 0–4 | up to 6 |
| `scope` (primary/oblique) | absent from examples | required in 1a and 1f |
| standalone value | `"needs resolution"` | `needs_resolution` |
| answer types | includes **procedure** and **letter** | neither listed; codebook lacks nothing the overview lists |
| spelling | judgment | judgement |
| anchor | topic, except verbatim answer for short fact | topic |

Proposal: the machine-readable codebook (2.6) becomes the single source. It uses
`needs_resolution`, includes `scope`, allows up to 6 in discovery (we want to see
everything) and 4 in production, and keeps procedure and letter.

---

## Part 2. Stage 0: volume gating and metadata hygiene [R]

### 2.1 Layout

```
sft/
  stage0/
    build_volume_table.py   # join + normalize + gate → work/volumes.parquet
    vocab_candidates.py     # emit label frequency lists for hand-mapping
    allocate.py             # stratified targets → per-cell volume quotas
    report.py               # coverage + genre×decade×audience tables
  vocab/
    nationality_map.tsv     # wikidata label → code, demonym   (hand-edited)
    occupation_map.tsv      # wikidata label → period term, class, generic?  (hand-edited)
  config/
    stage0.yaml             # all thresholds in one place
    targets.yaml            # target proportions (genre × decade × audience)
  work/                     # outputs (gitignore-style; regenerable)
```

Plain Python plus pandas/pyarrow. Use the `py310hf` interpreter. No network access.
Everything here runs without PRO-G40.

### 2.2 `build_volume_table.py`

Inputs, joined on normalized barcode (`str(bc).replace("hvd.","").upper()`):
calibrated CSV, `author_gender.csv`, `metadata_slim_genre.parquet`,
`lexical_genre_predictions.csv`, and optionally `selection.csv` (benchmark flag and
shard index; copy the needed columns locally once, so the drive isn't required).

Output `work/volumes.parquet`, one row per volume with text (160,133). Columns:

| column | rule |
|---|---|
| `barcode, htid, title, author_display` | title from `title_src`, trimmed of statement-of-responsibility |
| `author_prob` | `calibrate.author_prob` |
| `date` | `fpub_final`, set only if it passes the date rules below |
| `date_status` | `ok` / `blank_posthumous` / `drop_posthumous` / `out_of_range` / `low_conf` |
| `edition_year` | `pub_year`, kept for audit |
| `genre_top, genre_sub` | from Phase 2 |
| `genre_conf` | ordinal 0–3, see 2.3 |
| `genre_assertable` | `genre_conf >= config.genre_assert_min` |
| `juvenile` | y/n |
| `gender` | `male`/`female` or blank |
| `nationality_code, nationality_demonym` | via map. Blank if author_prob < 0.5, multiple distinct codes, or translation |
| `occupation_primary, occupation_secondary, occupation_class` | via map and pick rule (1.2). Blank if author_prob < 0.5 or translation |
| `n_tokens` | `txt_wordcount` × 1.3, or `token_count_gen` if `et_volume_stats` is cached locally |
| `ocr_score` | `ocr_score_gen` |
| `dup_group` | see dedup below |
| `gate` | `keep` / reason for drop |
| `split` | `eval` / `dev`, see 2.5 |

**Date rules** (thresholds in `stage0.yaml`):

1. `fpub_final` must lie in [1831, 1930]. Otherwise `out_of_range`, dropped. See D1.
2. Posthumous: if the death year is known and `fpub_final > death + 10`:
   - genre ∈ {letters, diary, biography/memoir/autobiography} →
     `blank_posthumous`: keep the volume, blank the date. Posthumous publication of
     letters and diaries is normal, and the writing date is earlier.
   - otherwise → `drop_posthumous`.
3. Too young: if the birth year is known and `fpub_final < birth + 14` → `low_conf`,
   blank the date.
4. `p_fpub < config.p_fpub_min` (start at 0.8) → `low_conf`, blank the date. Keep the
   volume only if it is useful without a date. Simpler for 1a: drop it.

**Other gates:** `benchmark_excluded`, `ocr_score <= 90`, non-English IDI language.

**Volume dedup.** Two signals exist: `likely_duplicates_barcodes_gen` and
`work_cluster_id`, which has 47.7k repeat members. Union them into `dup_group`
(connected components). Keep one per group: prefer `date_status == ok`, then the
highest `ocr_score`. Passage-level MinHash is deferred to Stage 1c. IDI's paragraph
cluster IDs (`data-cluster` / `data-clusterid`) already give cross-volume paragraph
dedup almost for free, so MinHash may only be needed for within-volume anthology
repeats.

Rough yield with these rules at p_fpub ≥ 0.8: **~123k eligible volumes before
dedup**, 64k of them with a reliable author, 3.4k juvenile.

### 2.3 Genre confidence (ordinal, no calibration yet)

| conf | condition |
|---|---|
| 3 | single winner, and its evidence includes a 655 term or a lexical vote above threshold, plus at least one other vote |
| 2 | single winner with ≥ 2 votes, or margin ≥ 2 |
| 1 | single winner with 1 vote |
| 0 | `none` or `tie` |

Start with `genre_assert_min = 2`. Phase 2's hand checks give rough precision per
evidence type. A small hand check of 20 per level would give real numbers later. Below
the threshold, genre still steers the choice of question type in Stage 2; it just isn't
stated.

### 2.4 `vocab_candidates.py` and the two hand-edited maps

This writes `vocab/*_candidates.tsv`: each label with the count of reliable-author
volumes and three example authors. The user (or Claude, with user review) fills in:

- **nationality_map.tsv**: `wd_label, code, demonym`. About 60 rows cover more than
  99% of tokens. All UK-state labels map to `GB`/"British". "Kingdom of England" etc.
  also map to `GB`, but those volumes are mostly gated out anyway.
- **occupation_map.tsv**: `wd_label, period_term, class, generic(y/n), drop(y/n)`.
  Map the top ~250 labels; everything else is unmapped (ignored). Classes, about 15:
  CLERGY, PHYSICIAN, LAW, SCIENCE, ENGINEERING, ACADEMIC, TEACHER, JOURNALISM,
  POLITICS, MILITARY, LITERARY, ARTS, MUSIC, EXPLORATION, BUSINESS.
  Stage 2's "occupation goes with genre" boost reads the class.

### 2.5 Eval split, reserved now

Draw the steerability-eval volumes before anything else touches the corpus: about 500
volumes, at random, as in nov-metadata-plan §5. Mark them `split = eval`, and exclude
them from 1a discovery, the gold set and all training pairs. The Stage 5 contrastive
eval set can be drawn from them later. This replaces the nov plan's 500/2,500 split. The
"2,500 train" role is now played by the whole `dev` pool.

### 2.6 `allocate.py` and `targets.yaml`

- `targets.yaml` holds target shares by genre_top × decade (10 decades) × juvenile.
  Default: decades flat (which upweights the 1830s–60s); genres by hand.
- The script crosses targets with available counts and reports cells where demand
  exceeds supply. Today's thin cells: diary, miscellany, letters before 1870, and
  everything in the 1830s.
- **Per-volume pair cap:** `cap = clip(round(2 * log2(n_tokens / 5000)), 3, 8)`. This
  lives here as a function, though Stage 2 is where it bites.

For 1a, the allocator is only used to draw the discovery book sample (3.2).

### 2.7 `report.py`

Writes `work/stage0_report.md` with:

- coverage of each field, before and after gating;
- the date_status breakdown;
- genre × decade and juvenile × genre tables, for kept volumes;
- top unmapped occupation and nationality labels, by volume count, so the maps can be
  extended.

### 2.8 Tests

Write `tests/test_stage0.py` on small fixtures for:

- the date rules, including the Irving, Shakespeare and Pepys-style cases;
- nationality multi-code handling;
- occupation pick: genre agreement, generic suppression, two-term output;
- dup_group components;
- the cap function.

---

## Part 3. Stage 1a: codebook discovery [M, frontier, run once]

### 3.1 Layout

```
sft/
  codebook/
    codebook.yaml           # single source of truth (from initial-codebook.md)
    render.py               # yaml → codebook prompt text / markdown
  stage1a/
    sample_books.py         # ~1000 discovery books from Stage 0 table (dev split)
    extract_passages.py     # needs PRO-G40: parse IDI HTML → windows → sentence-numbered
    make_batches.py         # shuffle into ~20 batches of 100, mark blind controls
    run_discovery.py        # frontier calls → proposals.jsonl
    review_batch.py         # cluster new proposals → draft entries for approval
    inspect_batch.py        # render a batch's proposals for human reading
    metrics.py              # new terms per batch, books per term, blind-gap rate
  prompts/
    discovery.md, discovery_blind.md, reviewer.md
  work/1a/
```

### 3.2 `codebook.yaml`

Convert `initial-codebook.md` now. One entry per answer type:

```yaml
- name: classification scheme
  mode: answer            # answer | performance
  status: approved        # approved | proposed | rejected
  definition: ...
  include: [...]
  exclude: [...]
  examples: [{passage: ..., span: [3,7], anchor: ..., question: ...}]
  compatible_forms: [...]   # filled in during review
  performance_reason: null  # required when mode == performance
  added_in_batch: 0
```

General instructions (span length 1–12, the standalone definitions, how many
opportunities) and the four worked examples go in a header block. The worked examples
need updating to the real metadata vocabulary: "Scotland" → "British", "England" →
"British", "cleric and geologist" stays (it's the two-term output format), and an
audience line is added. `render.py` produces the prompt text, so the version in prompts
and the version in docs can never drift. Each render is stamped with a hash, and that
hash is stored with every proposal.

### 3.3 `sample_books.py`

- From Stage 0 `keep`, with `split = dev`, draw about 1,000 volumes stratified by
  genre_top × decade.
- Treat `none` and `tie` as genres here, so unlabeled books are represented.
- Genre weights come from `config/targets.yaml`: roughly corpus prevalence, with
  small adjustments (user, 2026-12-11). No per-genre floor; which genres yield the
  most question opportunities is left to be discovered empirically.
- Record the sampling weight so frequencies from 1b can be re-weighted to the corpus.

### 3.4 `extract_passages.py` (needs PRO-G40)

- Locate shards via the shard index in `selection.csv`.
- Parse `middlematter_gen` with the `Extract` class from `getET/print_text.py`. Import
  it; don't copy it. Middlematter already excludes front and back matter, so skip only
  the first and last 2% of paragraphs rather than 5%.
- **Drop `<aside>` paragraphs** (cross-volume duplicates) and non-`eng` paragraphs.
- Build windows of 1–6 consecutive paragraphs, 80–600 words. Draw 2 non-overlapping
  windows per book at random positions, for about 2,000 passages.
- Compute the Stage 1c rule features for every window: digit density, short-line
  share, capitals share, dictionary-hit rate, mean bpb. Use them as **flags** at this
  stage, not filters. Then make the sample about 95% passing and 5% failing, as the
  overview asks. The 1c filter can be calibrated later on these same passages.
- Light cleanup only: rejoin hyphenated line breaks and normalize whitespace. No ByT5.
- **Sentence-split once** and store the list. Use pysbd or NLTK punkt with a period
  abbreviation list (Mr. Mrs. Dr. St. Rev. viz. &c. i.e. vol. chap.). Keep the raw
  window text too.
- Output `work/1a/passages.jsonl`: passage_id, barcode, para range, sentences[],
  flags, bpb, and the display metadata block rendered from the Stage 0 row.

Tagger input block (resolves the open question in 1.8). Show every field we have, and
omit lines that are blank:

```
title: Intermarriage
date: 1839
genre: treatise
audience: juvenile            # only if y
author gender: male
author nationality: British
author occupation: physiologist
```

Discovery sees all fields because some answer types (exhortation, reply) depend on
them. Whether production 1f also shows them can be decided after 1b.

### 3.5 `make_batches.py`

- Shuffle into batches of 100, each with mixed genres and decades.
- In each batch, mark 15% of passages `blind`. These get the prompt with no list of
  answer types, only the general task description.
- A book's two passages go to different batches.

### 3.6 `run_discovery.py`

- **Request unit:** one passage per request. Many passages per request would cut cost,
  but it invites cross-contamination, and long contexts make the model lazy late in the
  batch.
- **Prompt order:** the rendered codebook first, so it can be cached, then the
  passage. Use Anthropic's Batch API with prompt caching. The model ID lives in config
  (current frontier: `claude-opus-5-5`).
- **Output schema** (JSON, validated):
  ```json
  {"opportunities": [
    {"answer_type": "recommendation", "new": false, "span": [2,2],
     "context_span": null, "anchor": "...", "question": "...",
     "scope": "primary", "standalone": "yes", "fit": "strong",
     "why_not_existing": null}],
   "reject_reason": null}
  ```
  - `fit` takes `strong` / `partial`.
  - `why_not_existing` is required when `new` is true.
  - The blind prompt has the same schema, with `new` always true.
- **Validation in code:**
  - spans lie within range;
  - `answer_type` is in the codebook, or `new` is true;
  - performance types have `standalone == yes`;
  - `reply` has a `context_span`.
  On failure, retry once, then log the passage.
- **Storage:** append everything to `work/1a/proposals.jsonl`, with batch_id,
  passage_id, barcode, codebook hash, model and timestamp. Nothing is overwritten.
- **Resume:** a checkpoint of completed passage_ids, matching the style used elsewhere
  in the repo.
- **Cost guard:** a `--dry-run` flag that prints token estimates.

### 3.7 `review_batch.py` and `inspect_batch.py`

- **`inspect_batch.py`** renders a batch's proposals next to the sentence-numbered passage
  as one markdown or HTML page, for the human read of batches 1–2. Flag suspected
  indiscriminate short facts: anchors that are numbers or proper names with
  `fit = partial`.
- **`review_batch.py`** gathers all `new` proposals, from blind and non-blind
  passages, so far. The frontier reviewer clusters them and drafts a codebook entry for
  each strong cluster: definition, include and exclude criteria, two examples, mode and
  compatible forms. Each draft lists its supporting proposals with their books.
- **Admission rules, enforced in code before drafts reach the user:**
  - support from at least 3 distinct books;
  - an answer type, not a topic (the reviewer prompt says so, and the user decides);
  - performance entries carry a `performance_reason`.
- The user approves by editing `status` in `codebook.yaml`. The next batch renders from
  the updated file.

### 3.8 `metrics.py` and the stopping rule

After each batch it reports:

- newly approved terms per batch (stop when this levels off, e.g. 0–1 for two
  batches running);
- the **blind-gap rate**: the share of blind-passage opportunities that don't map
  onto an approved type once the reviewer maps them. This is the best direct measure
  of codebook coverage;
- proposals per passage by genre, which picks genres for purposive sampling in later
  rounds;
- the type × genre frequency table, a preview of what 1b will produce.

### 3.9 Order of work

1. Codebook YAML and renderer, with the worked examples updated to the real
   vocabulary.
2. Stage 0: maps, volume table, report. The user reviews the report and the two maps.
3. `sample_books.py` → `extract_passages.py` (mount PRO-G40) → `make_batches.py`.
4. Pilot: a single batch of 100, then the human inspects every proposal.
5. Batch loop with review between batches, until the stopping rule fires.

---

## Decisions needed from the user

- **D1. Date range.** Keep only `fpub_final` in 1831–1930, or allow first-publication
  dates back to 1800 for books reprinted in-range? About 6k rows are affected.

Ted (the user): Keep only fpub_final in 1831-1930

- **D2. Posthumous rule.** Is death + 10 years right? Should letters, diaries and
  biography keep the volume with a blank date, as proposed, or be dropped?

Ted: I actually think a good solution here — if we're confident about author attribution and author death date — is to replace a posthumous publication date, for the purpose of our SFT experiment, with the date of death. We don't actually care when the volume was published; we care when the words were written, and it is unlikely to be later than author death unless there is an extensive apparatus, introduction, etc. Don't change the first pub date recorded in the underlying corpus, but replace it with death date for the purpose of our experiment if it is no more than death + 10 years. More than 10 years, and we risk getting something from the apparatus that is disruptively anachronistic. Exclude those volumes from our experiment.

- **D3. Nationality granularity.** Accept "British" for all UK subjects, or add a
  Wikidata place-of-birth query to recover English/Scottish/Irish/Welsh? That would
  be one SPARQL pass over the distinct reliable author QIDs.

Ted: Accept British for all UK subjects. Make sure that the terms in our metadata correspond exactly with terms in the initial codebook. E.g., UK? or Britain? Or British? Exact matches avoid distracting the model.

- **D4. Genre confidence.** Is ordinal level ≥ 2 an acceptable bar for asserting
  genre, pending a hand check?

Ted: Yes.

- **D5. Eval reservation.** Reserve 500 eval volumes in Stage 0 (proposed), replacing
  the nov plan's 500/2,500 split?

Ted: Yes.

- **D6. Who fills the occupation map.** Should Claude draft all ~250 rows for you to
  review, or will you write it yourself? It encodes period judgments ("university
  teacher" → professor? lecturer?).

Ted: I'm comfortable having Claude draft this, with proposed dispositions. I'll review.
---

## Stage 0 implementation status (2026-12-08)

Built and run. Code in `stage0/`, config in `config/`, maps in `vocab/`, tests in
`tests/test_stage0.py` (33 pass). Rebuild with:

```bash
cd sft/stage0
/Users/tunder/Dropbox/python/py310hf/bin/python3 build_volume_table.py
/Users/tunder/Dropbox/python/py310hf/bin/python3 report.py
/Users/tunder/Dropbox/python/py310hf/bin/python3 allocate.py --n 1000
```

Output: `work/volumes.parquet` (160,133 rows; 101,734 `keep`, 500 of them `eval`) and
`work/stage0_report.md`.

Departures from the plan above, and why:

- **D2 as decided by the user:** a first-publication year 1–10 years after the author's
  death is replaced by the death year (2,669 kept volumes); more than 10 years → dropped
  (5,877). No special case for letters or diaries. Death year: Hathi's LC heading
  first, Wikidata (reliable author only) second.
- **Serial volumes get per-volume dates from the Hathifile (revised 2026-12-10).** For
  continuing resources, `date1_src` (and so `fpub_final`) is the serial's first year:
  all 505 *Congressional record* volumes were dated 1873. `hathifiles/stream_hathifile.py`
  streams the HathiTrust full file (1.24 GB gzip, never written to disk) and keeps the
  rows for all 163,662 corpus htids (`hathifiles/hathi_corpus_20261201.tsv`, 50 MB).
  A serial volume's year is the earliest year in its enumeration (`description`), else
  `rights_date_used` when that differs from the serial's start year. Otherwise the
  volume is dropped (`serial_date`, 432). Serials with no enumeration at all are mostly
  miscoded monographs and keep the ordinary date rules. Check against the full-text
  date model: 98% of enumeration years fall inside its 90% interval (median gap 7.6
  years). Kept serial volumes: 12,156. Most *Congressional record* volumes turn out to
  be post-1930 and are dropped as out of range.
- **Genre floor lowered to confidence 1 (user, 2026-12-10):** 66% of kept volumes now
  have an assertable genre, against 19% at level 2.
- **Eval split** is chosen by a seeded hash of the barcode (the lowest 500 among kept
  volumes), so rebuilds move as few eval volumes as possible.
- **Work-cluster dedup is keyed on (work cluster, SFT date).** Without the date, serial
  runs and multi-year sets collapsed into one volume. Title-only fallback clusters
  without an author QID are not used.
- **Genre confidence:** a winner that rests only on `fallback:` evidence counts as 0.
  An exact tie broken by Phase 2's precedence rules counts by its vote total (so it
  can be 1 or 2, never 3).
- **Occupation:** a genre-specific literary term for a *different* literary genre
  ("poet" on a novel) cannot be primary; generic "writer" is used instead. The map has
  an optional `female_term` (headmistress, stateswoman, actress).
- **Codebook examples aligned (D3):** the worked examples in `initial-codebook.md` now
  use the strings Stage 0 emits: `male`/`female`, `British`/`American`,
  `fiction (novel)`, `geologist and clergyman`.

## Stage 1a implementation status (2026-12-11)

Written: `codebook/{codebook.yaml,render.py}`, `prompts/{discovery,discovery_blind}.md`,
`stage1a/{sample_books,extract_passages,make_batches,run_discovery,schema}.py`,
`config/stage1a.yaml`, `tests/test_stage1a.py`. Also written: `inspect_batch.py`. Not yet written: `review_batch.py`,
`metrics.py` (they need real proposals to design against).

Departures from 3.2–3.6, and why:

- **The prose codebook stays the source.** `render.py` includes `initial-codebook.md`
  verbatim (minus its file-title line), so the user's edits flow straight into the
  prompt. `codebook.yaml` is a registry of type names and modes, which `render.py`
  checks against the bold headings in the prose. Types approved in review get full YAML
  entries and are rendered as an appendix.
- **Codebook wins on the §1.8 points** (user, 2026-12-10): 0–4 opportunities,
  `"needs resolution"`, no `scope` field, `judgment`, procedure and letter kept,
  anchor is the verbatim fact for short facts. The user message follows the worked
  examples' format exactly; `audience: juvenile` is added after genre only for juvenile
  books, and blank fields are omitted.
- **Discovery fields kept from the overview:** `new`, `fit`, `question`,
  `why_not_existing`, `context_span`, plus a top-level `reject_reason`. They are
  explained in an addendum after the codebook text.
- **Discovery codebook** (user, 2026-12-12, after batch 1): the user merged the codebook
  and the discovery addendum into `discovery-codebook.md`, so every worked example shows
  every reply field (with `null` where it doesn't apply) in one fixed order. It tightens
  short facts (they must be important to a well-informed reader of the period and could
  have a different answer at another time) and adds a `period_contrast` field naming that
  other answer. It also says fewer than
  four opportunities is better than a weak one. `render.py` now includes this file
  verbatim (minus its title line) and puts types approved in review before
  "## How to apply this codebook"; `prompts/discovery.md` is retired. The blind prompt
  was brought into line (same field order, the single-fact test, the new reject reasons).
  Batch 1 was first run under the old prompt (hash `43d0740f6585`), then resent whole
  under `b767f692c3c0`; the current prompt is `c45a3849e55a`.
- **Later adjustments** (user, 2026-12-12, reviewing batch 1):
  - Narration marked "needs resolution" is accepted.
  - Performance types should normally be standalone, but the validator no longer
    enforces it. The codebook adds a fragment instruction: a non-standalone span that
    starts at the first sentence may be a fragment, and if so it is not returned.
  - Spans: the codebook still asks for at most 12 sentences; the validator rejects only
    spans longer than 15.
  - A short fact without a `period_contrast` is dropped from the reply (stored under
    `dropped` in the record and listed in the inspection report) instead of failing the
    passage. If nothing is left, a reject_reason is supplied.
  - Every reply is stamped with its prompt hash. `submit` counts a passage as pending
    only under the current prompt, and resends passages answered under an older prompt
    only with `--rerun` (all) or `--failures` (those whose latest reply failed).
    `inspect_batch.py` shows the latest reply per passage (`--all-prompts` for every one).
  - Batch 1 stands at 100 valid replies; two of them each lost one short fact.
- **Blind prompt** is written fresh rather than cut from the codebook, because the
  codebook's Purpose section already names a type (the cabbage example).
- **API:** `claude-opus-5-5`, adaptive thinking, effort `high`, structured outputs
  (`output_config.format`) for the JSON shape, system prompt cached with a 1-hour TTL,
  Message Batches API (half price). Effort was lowered to `medium` by the user before batch 1. Server-side refusal fallbacks are not available in
  batches, so refusals are logged as problems.
- **Shard lookup:** `shard_index.csv` gives the source shard; the local
  `et-NNNNN.parquet` is that shard filtered to our selection, so rows are found by
  barcode, not by the index's row number.
- **Passage length** (user, 2026-12-11, replacing the 80–600-word windows of 3.4): about
  16 sentences, since several answer types need substantial context. A window takes
  sentences from a paragraph start until it has 16 and at least 250 words, so passages
  of short sentences run longer (cap 24 sentences, 900 words); windows under 12
  sentences are dropped. Result: median 16 sentences / 374 words, range 12–24 / 250–888.
  Production (Stage 2) should use the same windowing.
- **Titles** are shortened to the main title, like the worked examples: cut at the first
  colon, semicolon, " ... ", ", or," or a subtitle clause such as ", in which" / ", being".
- **Sentence splitting:** NLTK punkt with a period abbreviation list. **Dictionary
  rate** uses `/usr/share/dict/words` with simple suffix stripping.

Run order:

```
python stage1a/sample_books.py
python stage1a/extract_passages.py        # PRO-G40 mounted; ~5 min
python stage1a/make_batches.py
python stage1a/run_discovery.py dry-run --batch 1
python stage1a/run_discovery.py submit --batch 1   # then status / collect
```
