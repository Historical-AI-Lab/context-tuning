# Plan: the continued-pretraining (CPT) dataset (phase VI)

Written 2026-12-28. This plan covers only the dataset. It does not cover CPT training code or jobs.
Inputs: `main-experimental-plan.md` ("The CPT dataset" and "Tasks yet to complete"), the
structured-SFT record (`structured-sft/assistant-lab-notebook.md`, `plan.md`,
`genre_strings.csv`), the SFT grid and splits (`sft-experiments/assistant-lab-notebook.md` §1–8,
`holdout_cells_v2.yaml`), and the volume table from `sft/` Stage 0 (`sft/work/volumes.parquet`).

Unless stated otherwise, the figures below were measured today. Token counts are
**estimates**: the enriched-text word count × 1.3 tokens per word (Stage 0's factor, never
checked against Talkie's tokenizer) × 0.85 (my guess at what survives front/back-matter
removal, duplicate-paragraph removal and quality filtering). Step 1 replaces both factors
with measured values.

### Decisions (2026-12-30)

The user answered Q1–Q16 inline (§7). The body of the plan now follows those answers:

- **Supply (Q1, Q2, Q12).**
  - About 40k volumes.
  - A higher per-volume cap before 1851 and after 1922.
  - Up to 6 volumes per author before 1851.
  - No non-IDI text.
- **Genre mix (Q3).** Lightly tempered proportions, ∝ n^0.75.
- **Auditor (Q4, §4.1 comment).**
  - The pilot adds an open-weight model, run on one or two B200s.
  - Strong-tier labels are also spot-checked with the auditor.
- **Genre labels (Q5, Q6).** Fallback-only labels are withheld. The auditor confirms labels and
  never invents them.
- **Translations (Q7).** Keep the text. Blank the date and the author fields.
- **Edited and compiled volumes (Q8).** Blank the author fields.
- **Author gate (Q9).** Keep `author_prob ≥ 0.5` for now. The title-page audit will show how
  reliable it is.
- **Occupation from credentials (Q10).** Title-page credentials may supply an occupation for
  physicians and clergy.
- **Prefixes (Q11, Q13).**
  - Fields are drawn per window.
  - The codebook's field names are used.
  - The field order is fixed. Reason: evaluation contrasts should differ only in field
    values, and an SFT prefix should be a CPT prefix minus its last two lines.
  - The position effect gets a cheap check at evaluation time: score a sample with the order
    reversed.
- **Uncertain audience (Q14).** Unresolved juvenile signals print no audience line.
- **Cleaning (Q15).** Thresholds are set by reading about 40 samples.
- **Holdout grid (Q16).** The grid was remixed in another session. CPT uses
  `holdout_cells_v2.yaml`. `holdout_cells.yaml` is kept unchanged as the record of v1.
- **Audience inclusion rate.** It stays at **0.6**. This deliberately differs from the master
  plan's 0.85, which was raised for SFT, where juvenile examples were scarce in absolute
  numbers. CPT will have enough.

---

## 1. What we are building

Instances are about 2,048 tokens each. Each one is a metadata prefix followed by a contiguous
run of a volume's text:

    <|endoftext|>Context:
    Date: 1874
    Genre: scientific, technical, or medical treatise
    Audience: adult
    Author gender: male
    Author nationality: British
    Author occupation: physician

    The disease is most frequently observed in patients who ...

- Fields follow the structured-SFT codebook. The two extra CPT fields use the codebook's own
  names ("Author nationality", "Author occupation").
- **Field order is fixed**, as shown above, whichever fields are drawn:
  - work fields first, then author fields;
  - SFT's four fields keep their SFT order, so an SFT prefix is a CPT prefix minus its last
    two lines.
- Field values are strings already approved for SFT: four-digit dates, the 51
  `genre_strings.csv` prefaces, `adult` / `juvenile`, `male` / `female`, the Stage 0 demonyms
  and occupation displays.
- Sampling follows the master plan. There is a 0.10 chance of an empty `Context:`. Otherwise
  each known field is drawn on its own: date 0.85, genre 0.85, audience 0.6, gender 0.6,
  nationality 0.6, occupation 0.6. [**User comment:** I believe 'audience' has been adjusted to 0.85 in the current master plan, but keep this at 0.6. We're going to have enough examples, and not-enough-examples, as an absolute number, was the motivation to raise it. Just note for the record to avoid confusion that this is different from the main experimental plan.] *(Noted: CPT audience stays at 0.6. The master plan's 0.85 is the SFT rate.)* The draw is seeded per instance (sha256 of seed:instance_id,
  as in `structured-sft/assemble.py`), so different windows of one volume get different
  prefixes.
- **Three files, with the same windows in the same order:**
  - *metadata* (models E, F, F′, I);
  - *metadataless*, with an empty `Context:` header (models C, D, D′);
  - *model G*, with date and genre lines removed for volumes in the 12 cells listed under
    `C_held_out_of_cpt` in `holdout_cells_v2.yaml`. These are the 6 C-only cells plus the
    6 J cells. In v2, periodical and poetry & drama have no held cells.
- **Size:** about 2B tokens, so about 1M instances, from about 40k volumes (Q2). That is more
  than the 25k the master plan guessed, because volumes are capped (§3.3).

## 2. The supply problem, quantified

**The pool.** Start from Stage 0's kept volumes (101,734, all dated). Remove:
- the 500 Stage-0 eval volumes;
- every author in the SFT eval split, the ChronoLogic hold, or the SFT dev slice;
- authors beyond 4 volumes each. Persons are keyed by name + birth year. Corporate and
  anonymous works are keyed by author + title root, as in the SFT eval draw. Keying them by
  corporate name alone would cap "United States." at 4 volumes and cut the pool to 52k.

That leaves **74.8k volumes**. All of them have text in the enriched-text release on
PRO-G40 (`IDI-enriched`, 100% coverage of kept volumes).

| Period | Volumes | Est. tokens, whole volumes | Capped at 64k/volume | Capped at 96k/volume |
|---|---:|---:|---:|---:|
| 1831–50 | 4,656 | 573M | 229M | 307M |
| 1851–70 | 8,743 | 1,057M | 423M | 565M |
| 1871–90 | 14,599 | 1,668M | 695M | 921M |
| 1891–1910 | 27,074 | 2,809M | 1,281M | 1,681M |
| 1911–30 | 19,739 | 1,844M | 876M | 1,128M |
| **Total** | 74,811 | 7.95B | 3.50B | 4.60B |

**Two scarcity problems, not one:**

1. **1831–50 is thin, as expected.** A flat 400M per period would mean taking almost every
   eligible volume nearly whole. The 1830s alone have 1,886 eligible volumes.
2. **1923–30 falls off a cliff.** This is new. Kept volumes per year:
   - 1916–22: about 1,750–2,200 each year;
   - 1923–29: 300–365 each year;
   - 1930: 192.

   This is the copyright line in the IDI release. The 1911–30 period has plenty of tokens, but
   they come almost entirely from 1911–22. Date handles for 1923–30 will be sparse in CPT,
   whatever we do.

**Budget** (Q1, decided): 1831–50 **about 300M**, 1851–70 **420M**, 1871–90 **430M**,
1891–1910 **430M**, 1911–30 **420M**. That totals 2.0B.
- **1831–50 gets more than first proposed**, through two levers:
  - a higher per-volume cap (48 windows, §3.3);
  - up to 6 volumes per author before 1851.

  Step 1 measures how close this gets to 300M. If it falls short, the remainder goes to
  1851–70.
- **1911–30:** take essentially all usable 1923–30 text, also under the higher cap. 1911–22
  fills the rest of the period.
- **Other periods:** spread tokens evenly across decades within each period.

The early shortfall is now about 30% below the other periods. The master plan says this is
acceptable ("some shrinkage in the very earliest period … would not do much harm"). The levers
considered were, in order of preference:
- raise the per-volume cap for 1831–50 only; [**User comment:** I would support doing this both before 1850 and after 1922.]
- allow 6 volumes per author before 1851;
- bring in non-IDI HathiTrust text (the Victorian workset tars on PRO-G40). This last one
  needs the whole metadata pipeline run again, so I'd avoid it. *(Decided: the first two are
  adopted, the third is not.)*

## 3. Selecting volumes

### 3.1 Start from the SFT volumes

- Every SFT **train** volume outside the dev slice goes in, about 3.2k volumes and roughly
  0.3B tokens before caps. Their v2 genre and audience labels are the most reliable we have.
- They contribute only text that does not overlap their SFT passages (§5.3).
- No SFT eval, hold or dev-slice volumes go in. Nor does any other volume by those authors or
  in their work clusters (`work_cluster_id` / `dup_group`), since another edition of an eval
  work is the same text.

### 3.2 ChronoLogic: rerun the author/title match on the whole pool

Stage 0 removed ChronoLogic volumes by ID only (99 volumes). The author and title match
(`sft-experiments/chrono_match.py`, rules D5) was run only on the 4k SFT volumes. It now
has to be run on the 75k pool:
- persons: surname, compatible forenames, birth year within 2;
- corporate and anonymous works: title only;
- the *Appletons'* principle still applies (another volume of the same serial is not held).

Expect a few hundred candidates, for the same kind of hand decisions as
`chrono_decisions.csv`.

### 3.3 Stratified draw

- **Strata:** period × grid genre group, with the 12 groups plus "unassigned" (§4.2).
- **Within a period:** lightly tempered proportional allocation, **∝ n^0.75** (Q3).
  - Each group's share of a period's budget is proportional to its available supply raised
    to the 0.75 power.
  - A group that can't fill its share gives the rest to the others by the same rule.
  - This trims law, government and periodicals a little and keeps the period's natural mix
    recognisable.
  - Step 6 checks that every held-out cell still gets enough tokens for withholding to be a
    real intervention.
- **Per-volume cap:** 48 windows (about 96k tokens) in 1831–50 and 1923–30. 32 windows (about
  64k tokens) everywhere else.
  - A volume longer than its cap contributes one or two contiguous runs from its middle
    matter, not scattered windows.
  - This is the main knob trading diversity (more volumes) against validation effort (more
    volumes to check). Q2 settled on about 40k volumes.
- **Author cap:** 4 volumes per author, or 6 for volumes published before 1851.
- **Volume order:** SFT volumes first, then volumes by label tier (§4.1), so that clean labels
  fill each stratum before uncertain ones. Text never depends on whether a label survives:
  a volume whose genre is blanked still contributes its text, with no genre line.

## 4. Metadata validation: the core of the plan

### 4.1 Principles

1. **Precision for expression.** A field is printed only when we are confident in it. A
   missing field costs us little: the master plan allows genre coverage 10–15 points below
   SFT. A wrong field teaches the wrong association.
2. **Recall for withholding.** Model G must not see date + genre handles on text that really
   belongs to a held-out cell. Assigning volumes to grid cells for withholding therefore uses
   a liberal "probable cell" (§4.2), separate from the strict rule for printing a genre. [**User comment:** This is a nice catch. Yes, we should be cautious, and lower certainty can justify witholding, even when it doesn't justify printing.]
3. **Each field of each volume gets a tier**, kept in a label ledger
   (`cpt/work/labels.parquet`):
   - `gold`: SFT v2 labels;
   - `trusted`: a strong-tier rule label in a class whose precision we have measured as
     high;
   - `audited`: confirmed by the cheap LLM auditor;
   - `withheld`: known but too uncertain to print;
   - `none`: no value.

   Only gold, trusted and audited values are ever printed.
4. **The SFT volumes are the auditor's answer key.** About 4k volumes carry audited v2 labels.
   They include the 300 hard fallback cases (`genre_audit/decisions.csv`) and the 205 juvenile
   candidates (`audience_audit/decisions.csv`). Any cheap auditor is scored against them before
   we trust it on a label class.

**Expected coverage** (the share of instances that print each field) = 0.9 × inclusion rate
× share of tokens with a printable value:

| Field | Printable share (est.) | Expressed in CPT | SFT (structured) |
|---|---:|---:|---:|
| Date | ~100% | ~76% | 76.7% |
| Genre | ≥ 70% target | ≥ ~54% | 68.5% |
| Audience | ~90% | ~49% | 76.1% (0.85 rate) |
| Author gender | ~65% | ~35% | 37.7% |
| Nationality | ~35% | ~19% | — |
| Occupation | ~40% | ~22% | — |

Even at about 19%, nationality appears in about 190k instances, which is plenty for RQ3.
Strong-tier (conf ≥ 1) labels already cover 74% of pool tokens, so the genre target can be
met without rescuing any fallback labels.

[**User comment:** We might audit some of those strong tiers against our cheap LLM auditor. I'm not certain exactly how strong they are :)]

*(Adopted. No strong-tier label is `trusted` until it passes its spot-check (§4.3).
The fiction, poetry and drama labels that pass the classifier-agreement check are spot-checked
too, so that check is itself measured.)*

### 4.2 Genre, by known problem class

Every pool volume has a Stage-0 rule label (`genre_top`/`genre_sub`, `genre_conf`) and,
where available, lexical classifier scores (`genre/lexical_genre_predictions.csv`:
p_fiction, p_poetry, p_drama, p_juvenile). Treatment by class:

| Class | What we learned in SFT | CPT treatment |
|---|---|---|
| SFT train volumes | v2 audited | `gold` |
| Fallback-only labels (conf 0 with a label; about 15k kept volumes) | about 56% precise. Serial status is right 21% of the time, politics 40%, government 43%, religion 57%, law 58% | **withheld** and not audited (Q5); used for probable cell only |
| No label, tie, miscellany | — | `none`. Genres are never invented (Q6) |
| Treatise | The STM split was hand-audited on 539 volumes: 43 vetoes, 9 exclusions, 5 additions (about 10% corrections). The hand lists don't carry over | LC-class rule (SCIENCE/MEDICINE/TECHNOLOGY; agriculture out) proposes STM. The **auditor** confirms or vetoes each candidate. Rump treatise → `none`. This is the "C side" item left open in `sft-experiments` §8 |
| Government (7.4k kept) | Government authorship says who published a book, not what it is (rule P1) | The auditor decides between "government report/statistics/legislative journal" and a content genre (guide, history, STM). If the content genre is unclear, withhold |
| Periodical, strong tier | Serial fallback is bad. Strong-tier periodicals were not checked separately | Spot-check (§4.3). Audit fully if precision is below the bar |
| PHILOSOPHY. PSYCHOLOGY. RELIGION class; church history | Rules P2 and P3 | Apply P2/P3 as code before any audit |
| Fiction, poetry, drama, strong tier | Strong tier is 92% precise overall, but school books slip in (Weld's *Parsing book*) | `trusted` only if the lexical classifier agrees at the conservative thresholds (fic/poe 0.8, drama 0.9) *and* the label passes its spot-check. Disagreements go to the auditor |
| Other strong-tier labels | 92% precise overall, untested per label | Spot-check per label (§4.3) |

**Probable cell for model G.** The grid group comes from the best available label,
including fallback and lexical evidence. Grid group × period of publication date then gives
the cell.
- If that cell is a C or J cell, model G drops date and genre, even when the genre was never
  printable.
- Example: a fallback "politics, 1840" volume loses its date line in G, because
  politics 1831–50 is a C cell in v2.
- This costs a little date coverage in G and closes the leak.

### 4.3 The auditor: a cheap model reads the title page

One request per audited volume, sent through the Batches API with a cached system prompt (the
structured-SFT `convert.py` pattern). The input is:
- the catalog record (title, author, date, LC class, subject headings where present);
- the proposed labels;
- the **front matter** from the enriched release, truncated to the title page;
- two short excerpts from the middle of the volume.

Title pages are rich evidence. They show:
- edition statements ("fourth edition, revised");
- credentials ("M.D.", "Rector of…", "Professor of…");
- "edited by", "compiled by", "translated by";
- the intended reader ("for the use of schools").

That is exactly the evidence the catalog-only Stage 0 rules lacked.

The output is structured:
- `genre_verdict`: confirm / reject / unsure, plus an optional alternative from the 51 labels;
- `juvenile`: y / n / unsure;
- `edition_flag`;
- `role_flags` (edited, compiled, translated, anthology);
- `title_page_credentials`.

**How verdicts are used:**
- Only `confirm` makes a label printable.
- `reject` or `unsure` withholds it.
- The auditor's alternative genre is adopted only in label classes where its alternatives
  matched the gold set at ≥ 90%. Otherwise the alternative only feeds the probable cell.

**Pilot first:**
- Score three auditors (Q4) on about 600 gold volumes:
  - Haiku 5.5;
  - Sonnet 5.6;
  - an open-weight model that fits on one or two B200s on Skipjack, as one-GPU array jobs
    where possible.

  Oversample the hard cases:
  the 300 fallback decisions, the 205 juvenile decisions, all STM vetoes and additions, and
  the two textbooks.
- Metrics:
  - precision of `confirm`;
  - recall of the known errors (did it reject what our audit rejected?);
  - agreement on the alternative label.
- Adopt the cheapest model whose `confirm` precision is ≥ 95% on the hard cases. For the
  open-weight model, "cheapest" includes GPU hours and queue time.
- The open-weight run reads the same prompt and returns the same JSON schema, through
  constrained decoding. Then its answers are comparable to the API models'.
- For cost, the structured-SFT pilot is a scale reference: 150 Sonnet requests with a cached
  28 KB prompt cost $0.42. The CPT requests carry more uncached text, so I expect a few cents
  or less per volume. The pilot measures it.

**Scope:**
- **Full audit** for the risk classes: STM candidates, government, fic/poe/dra disagreements,
  juvenile candidates (§4.4), and any label that fails its spot-check. That should come to
  roughly 12–18k volumes.
- **Spot-check** for every strong-tier label, including the classifier-agreed fiction, poetry
  and drama: 40 volumes per genre display label,
  stratified by period. A label whose measured precision is ≥ 93% (Wilson lower bound ≥ 85%)
  is `trusted` wholesale. Below that, all of that label's selected volumes are audited.
- An all-volume audit is simpler and may be affordable, especially with an open-weight
  model. Whether to do it depends on pilot cost and on how many disagreements a person has to
  read (Q4).

### 4.4 Audience

What SFT taught us:
- The LC juvenile heading alone never misfired.
- The title cue alone misfired 46% of the time (juvenile courts, nurseries).
- The lexical classifier alone misfired 22% of the time (books for teachers and parents;
  nostalgic adult books).

Rules for CPT:
- **juvenile:** printed if the LC juvenile heading fires (`trusted`), or if the auditor
  confirms a juvenile candidate (title cue, lexical ≥ 0.99, or occupation "writer for
  children"). The auditor gets the approved rule that books addressed to teachers and parents
  are adult.
- **adult:** printed when there is no juvenile signal at all. Volumes with an unresolved
  juvenile signal print no audience line (Q14, decided). This also covers the reverse error, children's
  books with no LC heading, since p_juvenile between 0.5 and 0.99 counts as a signal.
- **Oversampling:** juveniles are about 2.9% of kept volumes. I'd draw them up to about 4% of
  tokens so that "Audience: juvenile" appears in some 20k instances.

### 4.5 Date

- Keep Stage 0's gates:
  - `low_conf_date`, `posthumous` and `implausible_date` stay out;
  - `p_fpub` calibration is as integrated earlier (text_pvalue).
- The CPT date is first publication (`fpub_final`), or the volume year for serials
  (`serial_enumcron`). SFT used the voice date, but that differs mostly for quoted passages,
  which CPT windows don't isolate.
- The auditor's `edition_flag` catches reprints the calibration missed. A volume whose title
  page shows a later edition of a work first published more than 10 years earlier gets its
  date withheld (and its probable cell from the earlier date).
- **Translations** (Q7, decided): keep the text and blank the date and the author fields.
  "Translation" means Stage 0's `is_translation` or the auditor's `translated` flag. Genre and
  audience are still printed.

### 4.6 Author fields: gender, nationality, occupation

These were never audited in SFT. Nationality and occupation were never even printed, so their
errors have gone unexamined.
- **Source:** Stage 0 fields, gated on `author_reliable` (`author_prob ≥ 0.5`; Q9 keeps
  this gate for now).
  - Gender comes from Wikidata for 48.6k kept volumes and from the forename for 20.4k.
  - Nationality is `nationality_status == ok` only.
  - Occupation is the Stage 0 period display.
- **Occupation from title-page credentials** (Q10, decided), for physicians and clergy only:
  - **physician:** "M.D." or "Physician to…";
  - **clergyman:** "Rev.", "Rector of", "Vicar of", "Minister of", "Pastor of".
  - The display strings are Stage 0's existing ones, so the vocabulary stays the same.
  - A credential fills occupation only when Wikidata gives none.
  - Where Wikidata gives an occupation that the credential contradicts, the field is
    withheld and the case counts as a possible wrong-person match.
  - Credentials come from the auditor's `title_page_credentials`. Each volume records which
    source supplied its occupation.
- **Blank all three when:**
  - the author is corporate;
  - the volume is a periodical;
  - the auditor flags edited / compiled / anthology (the resolved "author" is then an
    editor);
  - the volume is a translation (Q7);
  - the title page names an editor or compiler (Q8).
- **Spot-check:** 200 volumes stratified by gender source and nationality, with the auditor
  comparing title-page credentials to the resolved person. Wrong-person matches show up as
  contradictions ("M.D." against "badminton player"). If the error rate for forename-based
  gender or for nationality is above about 5%, tighten that field's gate.

## 5. Building instances

### 5.1 Text source and cleaning (enriched release)

- **Middle matter only:** drop `frontmatter_gen` and `backmatter_gen`, which removes indexes,
  advertisements and catalogues.
- **Duplicates:** drop paragraphs wrapped as cross-volume duplicates (`<aside data-cluster>`),
  keeping the representative copy.
- **Quality:** drop paragraphs and sections with extreme `data-bpb` (OCR garbage, tables) or a
  non-English `data-language`. Thresholds are set by reading about 40 sample windows with the
  user (Q15), stratified to include poetry and statistics volumes, with
  `getET/dup_bpb_report.py` as a starting point.
- **Tokenizer:** use Talkie's real tokenizer (`sfttrain.data.load_tokenizer`). It replaces the
  1.3 and 0.85 factors.

### 5.2 Windows

- **Fixed text length:** each window's text is a fixed budget: 2,048 minus the length of the
  *longest possible* prefix (all six fields, about 60–80 tokens).
  - Then the same text fits under every prefix and in all three files, and the master plan's
    "exactly the same passages" holds by construction.
  - The SFT `make_example` refuses to truncate, which is the right failsafe.
- **Paragraph boundaries:** windows start at a paragraph boundary and end at the last
  paragraph boundary before the budget, or mid-paragraph if a single paragraph is longer.
- **Short windows:** a window shorter than about 1,000 text tokens (a volume's tail) is
  dropped.
- **No terminator:** there is no closing `<|endoftext|>`, since windows are cut from running
  text.

### 5.3 Disjointness from SFT passages

- SFT passages were cut from the older `gen_txt`, so their offsets don't transfer to the
  enriched text.
- Exclude by content: build normalized 8-gram shingles of every SFT `source_text` and
  `answer`, and drop any CPT paragraph that shares 3 or more shingles with them.
- Report how much text this removes per SFT volume. It should be small.

### 5.4 Leakage between instances

The current training code cannot leak a prefix from one instance into another:
- `sfttrain/data.py` makes one example per row and right-pads it;
- the batch holds separate sequences;
- Talkie's attention is `scaled_dot_product_attention(..., is_causal=True)` within each row;
- there is no sequence packing.

The CPT instances keep that property simply by being one window per row:
- **Masking:** `Example.n_prompt` = leading EOT + prefix tokens, so loss falls on the text
  only. The existing `collate` already does this.
- **Padding:** because windows fill the context, padding stays under about 5%.
- **Packing:** if packing is ever wanted for throughput, it needs block-diagonal (document)
  masks and position resets. That means changing the attention call inside `talkie/model.py`,
  which `model_ext.py` deliberately never edits. I recommend not packing.

### 5.5 Order, checkpoints, dev split

- **Stratified rank:** every instance gets a seeded rank spread evenly within its period ×
  genre-group stratum (the `curve_u` idea). Then each prefix of the stream (50M, 200M, 500M,
  1B) is itself a stratified sample.
- **One stream:** all three files share this one order.
- **Dev split:** hold out about 1% of selected volumes, author-disjoint, as a CPT dev split
  for loss curves and quick per-field information-gain checks. These are not the SFT eval
  volumes, which stay out of CPT entirely.

## 6. Steps

| Step | Output | Notes |
|---|---|---|
| 1. Pool and measurement | `cpt/work/pool.parquet` | Exclusions, author cap, ET stats, real token counts on a 1% sample, survival rate after cleaning |
| 2. ChronoLogic rerun | `cpt/work/chrono_candidates.csv` → decisions | User decisions, as in D5 |
| 3. Rule labels | `cpt/work/labels.parquet` (v0) | v2 for SFT volumes; P1–P3 and the STM rule as code; tiers; probable cell |
| 4. Auditor pilot | `cpt/audit/pilot_report.md` | Haiku, Sonnet and an open-weight model on about 600 gold volumes; user picks the model and scope |
| 5. Spot-checks and full audits | `cpt/audit/…`, labels v1 | 40 per genre label; risk classes in full; 200 author-field checks |
| 6. Volume selection | `cpt/work/selection.parquet` | Period × group budgets, caps, juvenile oversampling |
| 7. Text extraction and windows | `cpt/work/windows/*.parquet` | Cleaning, SFT shingle exclusion, fixed-length windows |
| 8. Prefixes and variants | `cpt/data/{metadata,metadataless,model_g}/` | Seeded draws, stratified order, dev split |
| 9. Reports and review | `cpt/data/report.md`, `cpt/review/sample.md` | Coverage per field, period and cell; about 100 instances for the user to read |

Steps 1–3 need no API calls and can start at once. Step 4 is the first point where the user
needs to make a decision.

---

## 7. Open questions

*All answered 2026-12-30. The decisions are summarised at the top of the plan and written into
its body. The user's comments below are kept as the record.*

**Q1. Period budgets.** Accept 260M for 1831–50 against 420–440M elsewhere? Or push 1831–50
toward 300M with a higher per-volume cap and 6 volumes per author before 1851? Also, do we
accept that 1923–30 will be thin (about 2k volumes in all), or cap 1911–22 so the period is
less lopsided within itself?

[**User comment:** I would definitely raise the per-volume cap before 1851 and after 1922. 6 volumes per author might also be okay, although I'm not sure how much difference that one will make.]

**Q2. More volumes, or more of each volume?** Is the default about 40k volumes at ≤ 32 windows
each, or about 25k volumes taken nearly whole? More volumes means more authors and more
variety, but more labels to validate.

[**User comment:** Let's go big to start with, and hope that we can keep costs down by using a cheap model. So, yes, about 40k volumes.]

**Q3. Genre mix within a period.** Natural proportions, tempered (∝ n^0.5, my default), or
explicit caps on law, government and periodicals?

[**User comment:** natural proportions, tempered, seems good. But let's not temper much. Let's say n^0.75]

**Q4. Auditor model and scope.** Haiku 5.5 vs Sonnet 5.6 is decided by the pilot. Do you also
want an open-weight model in the pilot? And for scope: risk classes plus spot-checks
(default), or every selected volume?

[**User comment:** Yes, let's definitely try an open-weight model. If I can run inference on a single B200 — or even maybe on two — it's going to be a lot cheaper than Anthropic's API, no offence to present company intended.]

**Q5. Fallback-only genre labels.** Withhold them (default; they still set the probable cell
for model G), or audit them to recover printable genres? Recovery isn't needed for coverage.

[**User comment:** withold them]

**Q6. Volumes with no genre label** (about 20% of the pool). Include them as text with no
genre line (default)? Or let the auditor assign one of the 51 labels? I lean against
assignment: it is a different and harder task than confirmation.

[**User comment:** agreed — we should not try to invent genres, only confirm]

**Q7. Translations.** Stage 0 flags only 221, and the auditor will find more. Exclude them, or
keep the text and blank date-sensitive and author fields? Author fields would otherwise
describe, say, Hugo, while the English prose is the translator's.

[**User comment:** keep the text and blank date-sensitive and author fields. I suspect a lot survives translation, but I don't want to make our experiment contingent on that.]

**Q8. Edited and compiled volumes, anthologies.** I propose blanking author fields whenever
the title page names an editor or compiler. Agree?

[**User comment:** agreed.]

**Q9. Author gate for nationality and occupation.** Keep Stage 0's `author_prob ≥ 0.5`, or use
≥ 0.8 for these two transfer variables? RQ3 depends on their precision.

[**User comment:** Keep 0.5, at least for now. I think we are going to discover how reliable this is from the title page audit.]

**Q10. Occupation from title pages.** Credentials like "M.D." or "Rector of" could supply an
occupation for authors with no Wikidata match. Default no: it would mix two vocabularies and
two error profiles.

[**User comment:** It does mix two error profiles, but this one is more reliable. I think at least in the cases you mention, doctors and clergymen, it makes sense to allow credentials to imply occupation.]

**Q11. Field draws per window or per volume.** Default per window, so a volume's text appears
under varied prefixes. Per volume would make volume-level ablations cleaner.

[**User comment:** Definitely per window.]

**Q12. Non-IDI HathiTrust text** (the Victorian workset) as an early-period supplement? Default
no, unless Q1 calls for more 1831–50 text than IDI can give.

[**User comment:** No. As you point out, we'd have to rerun the metadata pipeline.]

**Q13. Field names.** "Author nationality" and "Author occupation", as in the codebook's
example preface? Fixed field order as in §1?

[**User comment:** Yes to the labels. I want to hear your rationale about fixed field order. Let's discuss. UPDATE: I am persuaded to use fixed order.]

**Q14. Uncertain audience.** For a volume with an unresolved juvenile signal, print no audience
line (default), rather than "adult"?

[**User comment:** Yes, good catch.]

**Q15. Cleaning aggressiveness.** How hard to filter tables, verse-heavy OCR and very short
paragraphs? I'd set bpb thresholds by reading samples with you, since over-cleaning would
remove legitimate text (poetry, tables in statistics volumes).

[**User comment:** Yes, let's audit some samples. Maybe 40? Not a ton.]

**Q16. The holdout grid.** The master plan suggests re-mixing the J cells so they aren't
confounded with genre. The structured-SFT files (including model G) were built on the current
`holdout_cells.yaml`. I assume the grid is frozen and CPT uses it as is. Correct?

[**User comment:** I think the remix has already taken place. If there are now some genres that have both a J cell and some other held-out cell, it has taken place, and we can use the version used in structured-SFT. Otherwise I overlooked something. UPDATE: I had overlooked this, but the remix has *now* taken place.]
