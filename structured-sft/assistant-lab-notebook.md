# Assistant lab notebook for structured SFT data generation

This is a notebook the assistant can use to record milestones, and important memoranda, in a way that will be accessible and intelligible for the user. (Model "memory," for instance, may not be user-accessible.)
## 2026-12-27: plan and codebook drafted (awaiting user decisions)

- `plan.md`: the conversion is one model call per pair that writes a metadata-free core
  question, reports hardcodes, `form_named` and a terminus post quem. Code then samples the
  Context preface from the genotype. Answers stay frozen. Pilot of 150 rows on Sonnet 5.6
  vs Opus 5.5, then batch production, rule checks, assembly of the structured, metadataless
  and model-G variants.
- `codebook.md`: the prompt, with 21 worked examples taken from real rows of
  `sft-experiments/data/instances.parquet` (`question_v1`).
- Findings: 577 of 782 STM-treatise pairs have `genre_assertable = False`. The sampling
  mock-up gives 0–4 fields at 11/11/32/35/12%, and only about 290 juvenile expressions.
- Ten open questions (plan §6, Q1–Q10). The ones that matter most: Q1 (short-fact anchors),
  Q3 (genre strings and STM assertability), Q4 (performance-form hardcodes).

## 2026-12-27: what `genre_assertable` means (backstory for plan Q3)

- Origin: Stage 0 of `sft/` (`sft/stage0/rules.py: genre_confidence`; plan in
  `sft/stage0-1a-plan.md` §1.5, §2.3, D4). The genre rules in `genre/phase2-plan.md` produce
  no confidence score, so Stage 0 built an ordinal 0–3 score. Genre is "assertable" if that
  score reaches `assert_min_conf`. This started at 2 (D4), and the user lowered it to 1 on
  2026-12-10, because at 2 only 19% of volumes could state a genre.
- At threshold 1, the only labels that fail are none/tie and winners resting **only on
  fallback evidence**. The fallback tier (`genre/phase2-plan.md`, "Evidence tiers") votes
  only when no title, 655, 650, note or lexical rule has fired: an LC class (SCIENCE / MEDICINE /
  TECHNOLOGY / AGRICULTURE → treatise, LAW → law, RELIGION → religion, SOCIAL / POLITICAL
  SCIENCE → politics), a government author, serial status, or a bare "works" title. Its
  measured precision was about 56%, against 92% for the strong tier.
- Its effect in `sft/`: a non-assertable genre was never given to the tagger and never
  stated in a question. But `genre_top` still placed the volume in a grid cell.
- In this set, 1,713 pairs (676 volumes) have a real label that is not assertable:
  treatise 887, religion 271, law 193, politics 131, government 90, miscellany 79 (that genre
  is fallback-only by design), periodical 62. All of them rest on fallback evidence only.
- STM treatise: all 577 non-assertable STM pairs got "treatise" solely from the LC-class
  fallback. The STM split then used that same LC class, but audited every treatise volume
  by hand (vetoes, additions). The hand audit supersedes the confidence gate there.

## 2026-12-27: genre audit of fallback-labelled volumes (plan Q3)

- Scope: the 300 volumes (750 pairs) whose law, religion, politics, government or periodical
  label rests only on fallback evidence. Files are in `genre_audit/`: `build_audit_list.py`
  (writes the sheet), `audit_sheet.md`, `decisions.csv` (assistant's calls, with conf
  sure/likely/ask), `disruption.py` and `disruption_report.md`. Nothing upstream has changed.
- Result: 147 volumes keep their label, and 153 volumes (360 pairs) change grid cell.
  Confirmation rate by source: periodical (serial status) 21%, politics 40%, government
  43%, religion 57%, law 58%. 14 volumes / 29 pairs end with no stated genre.
- Policies applied, pending the user's approval: P1, government-issued works take the genre
  of their content (sailing directions → guide, battle histories → history);
  P2, philosophy and psychology filed under the PHILOSOPHY. PSYCHOLOGY. RELIGION class are
  rump treatise (no stated genre), but medicine and animal psychology are STM; P3, church
  history → history.
- 10 decisions are marked "ask".
- 2026-12-27, later: the user approved rules P1–P3 and all ten edge cases (the user checked
  Hird online: effectively fiction). The "ask" rows in decisions.csv are now "approved".
  The rump treatise volumes will not be audited, since false negatives do little harm.

## 2026-12-27: audit of the juvenile flag

- Files are in `audience_audit/`: `build_juvenile_list.py`, `audit_sheet.md` and `decisions.csv`
  (one row per volume: juvenile y/n, conf, note). 42 of the 205 volumes (112 of 542
  pairs) are not for children. The juv.title source misfires most often (46%: juvenile
  courts, asylum statutes, forest nurseries, "juvenile poems"). Next is juv.lex (22%:
  teachers' manuals and adult books by children's authors). juv.lc alone never misfires.
- Rule applied: books addressed to the adults who teach or raise children (teachers'
  manuals, child-rearing, catechists' aids) are not juvenile.
- The juvenile flag is not a grid dimension, so the grid and the holdouts are unaffected.
  It changes only the audience line of the preface.
- 2026-12-27: the user approved the audience rule (books for teachers and parents are not
  juvenile). Both audits are written into instances.parquet as *_v2 columns by
  `sft-experiments/variant_v2.py` (see that notebook). The structured conversion should
  read genre_*_v2, genre_assertable_v2 and audience_v2, plus genre_strings.csv for the Genre line once it is approved.

## 2026-12-27: codebook revised to match plan decisions

- All [OPEN] markers and both user queries in `codebook.md` are resolved. Q1: present-time
  anchors are stripped (examples G, H). Q2: nationality/occupation hardcodes are recorded,
  never shown in the ordinary preface; plain demonyms. Q4: `dialogue` implies no genre.
  Q6: tense rule stands. Q9: terminus kept. Q10: some second person may remain; rhetorical
  variety is not to be smoothed out.
- User queries: the intro preface now shows all six fields, with a note that most prefaces
  show fewer. Example I adds `nationality: American` (state governor + House of
  Representatives).
- Character roles ("an ailing father") keep their pronouns, since the work's author may
  be someone else.
- Pre-revision copy: scratchpad `codebook_before_resolve.md` (not durable).

## 2026-12-27: draft genre preface strings (plan Q3)

- `genre_strings.csv` maps each of the 51 genre_display_v2 values the structured
  data can state to a preface string, with pair counts and notes. Coverage is complete and
  no two values share a string. It awaits the user's check.
- Principles: a plain noun phrase that reads after "Genre:"; the subgenre alone when it is
  self-explanatory ("novel", "sermons"); never expose the taxonomy's parent where it
  misleads (manners and etiquette sit under politics); prefer period-true words
  ("political economy", "the woman question", "travel narrative" over "travelogue").
- Fix to variant_v2.py found while drafting: audited volumes with no subgenre showed
  "(nan)", and STM treatises had two spellings. Now every STM treatise is
  genre_sub_v2 "STM", display "treatise (STM)". Rebuilt; counts unchanged (8,700
  assertable, 360 grid moves).
- 2026-12-27: the user approved the strings unchanged ("should all be intelligible to
  Talkie"). The file is renamed `genre_strings.csv`; it is the source for the Genre line.

## 2026-12-27: pilot built, not yet run

- `draw_pilot.py` → `pilot/sample.csv`: 150 rows (seed 20261227). 12 each of the five
  performance types, 10 short facts, 8 each of the other types. Persona rows are weighted
  ×3, source_attributed ×2, and rows mentioning occupation/nationality/audience/gender ×2.
  The sample has 10 eval rows and excludes the codebook's own example questions. Result:
  59 source_attributed, 25 header_past, 23 persona, 20 header_present, 16
  integrated_present, 7 period_voiced; 49 rows mention a rare field.
- `convert.py`: one request per pair. System prompt = codebook.md (cached 1h); the user
  message carries the example-style fields plus a 300-char answer excerpt. Adaptive
  thinking, effort medium, structured output. Commands: show / try / dry-run / submit /
  status / collect; replies go to `work/replies.jsonl`. There is no refusal fallback, so
  the comparison isn't contaminated by a third model.
- `checks.py`: the plan's step-4 rules, split into problems (resend) and warnings
  (review). `pilot_report.py` writes `pilot/report.md`: per-model rates, warnings by
  kind, hardcode rate by answer type, and a side-by-side of every disagreement.
- Estimated cost: Sonnet 5.6 ~$1.2–2.4, Opus 5.5 ~$2.5–4.9.
- Blockers: (1) an old `brotli` breaks httpx2 decoding, so run with
  `--with 'brotli>=1.2'`; (2) the `ant` sign-in's refresh token is invalid, and the user
  must run `ant auth login`.

## 2026-12-27: pilot results (codebook hash ec53b8ec06, effort medium)

- Batches msgbatch_015BzBiFFvgkcVbW67jVg8Bm (Sonnet 5.6) and msgbatch_01WArSxEpvGDShoKuDDsDDW7
  (Opus 5.5): 150/150 succeeded each. No rule-check problems for either model. Warnings
  on 28 and 29 rows, mostly "source words" false alarms (work, legal, reports). Cost
  $0.42 (Sonnet) and $0.58 (Opus): Opus writes far fewer output tokens (205 vs 373 mean),
  so it costs only ~40% more. Full-run estimate: ~$28 Sonnet, ~$38 Opus.
- The models give the same core question on 114/150 rows. My read of the 36
  disagreements:
  - **Opus better (6):** Opus removes the second person left over from metadata-only
    personas ("What do you mean…", "What do you make of…" where the persona was only an
    engineer or diplomatist). It also hardcodes a document-identifying date as the
    codebook says (Reichsbank letter, June 1929), recasts a short fact into the voice's
    present ("Whom have two conventions nominated…", terminus 1869), and doesn't add
    subject detail that reintroduces the removed nationality (Sonnet: "at the side of
    France").
  - **Sonnet better (2):** Sonnet keeps the subject context, where Opus drops "under the
    public land laws" and turns "how do school reformers regard…" into an impersonal
    question.
  - **Sonnet error (1):** a "sixteenth-century" subject given terminus 1601.
  - **The rest:** equivalent stylistic choices (imperative vs. "How might a poem…").
- Errors both models made: neither hardcodes audience for a "nursery lullaby" request
  (codebook question). Second-person phrasing that belongs to the scene (a witness being
  questioned, characters' dialogue) is correctly kept.
- Recommendation: Opus 5.5 at medium. It follows the codebook better on the rare,
  tricky cases, and the extra cost is ~$10.

## 2026-12-27: production submitted (Opus 5.5, effort medium, codebook hash 3b278c8e47)

- The user approved Opus 5.5 and two codebook edits: a requested form addressed to children
  ("nursery lullaby", "nursery rhyme") hardcodes audience: juvenile; a century or other
  broad period sets no terminus.
- convert.py now splits a set into batches of 2,000 (each request repeats the ~28 KB
  codebook, so the full set would exceed the 256 MB batch limit). status/collect handle
  every open batch.
- All 9,847 rows submitted in five batches (msgbatch_01VrjLUC…, 01JnGpKG…, 0156x78b…,
  0114sGbe…, 01WFyKNR…). The pilot rows are included under the new codebook hash.
  Estimated cost ~$32 (the pilot hit the cache on 149/150 requests).

## 2026-12-27: production collected

- All 9,847 requests succeeded across five batches. Cost $35.13.
- Rule checks: 1 problem, a false alarm (HXHJI2_p:1, 1888 and 1890 are past events for an
  1891 voice), recorded in `work/accepted.jsonl`. Warnings: source words 1,072 (nearly all
  subject uses), second person 190 (scene roles and kept personas), pronoun with gender
  mentioned 82, juvenile wording 60, mentioned genre 31, novel wording 30, year 27 (all
  past subject events given as terminus), gender noun 22, volume occupation 11, century
  phrase 8.
- Sampled five of each warning type and five subject_ambiguous flags (39 in all): no
  errors except one. In "the beginning of this century", the deictic phrase became
  "the twentieth century", which states the date. That is fixed in
  `work/manual_edits.jsonl`. The other 12 deictic phrases ("the present day", "our
  generation") are correctly kept.
- 72 rows carry hardcodes: nationality 49, audience 10, occupation 9, genre 5, date 3,
  gender 1. 1,772 rows have a terminus post quem. The new rules work: the nursery lullaby
  hardcodes audience, and the sixteenth-century question has no terminus.
- Next: step 5 (assemble the prefaces, write the metadataless twin and the model-G
  variant), then step 6 (the user's review of ~100 pairs).

## 2026-12-27: assembly (step 5) and review sample

- `assemble.py` builds three files in `data/`, all in instances.parquet order:
  `structured_instances.parquet` (9,847), `metadataless_instances.parquet` (same rows,
  empty Context), `model_g_instances.parquet` (9,753). `data/assembly_report.md` has the
  counts. Format: "Context:" with one "Field: value" line per expressed field (Date,
  Genre, Audience, Author gender), a blank line, then "Question:" and the core. Sampling
  is seeded per row (sha256 of 20261227:spec_id), so it is reproducible and independent
  of row order.
- Expressed fields (non-hold rows): 0 = 10.5%, 1 = 4.1%, 2 = 21.8%, 3 = 42.9%, 4 = 20.6%.
  Date 76.7%, genre 68.5%, audience 76.1%, gender 37.7%. 313 questions show
  "Audience: juvenile" (265 train). Genre is higher than the plan's mock-up (57%) because
  v2 made 88% of rows assertable.
- Hardcodes. Shown values always come from the genotype, never the model's wording.
  Decisions I made:
  - A named form that agrees with the volume's genre (a poem in a poetry volume, a
    letter in a letters volume; FORM_GENRE in the script) counts as a genre hardcode.
    That adds 502 rows; the model listed only 5 genre hardcodes itself, since the
    codebook asks it to report the form in form_named. 513 rows have a shown hardcode;
    the empty draw overrides 59 of them, as the plan says.
  - In 6 rows the model hardcoded audience: juvenile but the book is for adults (a
    passage addressed to children inside an adult book, e.g. "as a father might explain
    it to his child"). For these I withhold the audience line rather than contradict
    either the question or the book.
- Model G: date and genre lines removed in the 1,761 rows of SFT-held cells (joint or
  sft_only). 94 rows dropped for a date or genre hardcode (80 train, 14 eval): 86 from
  poetry & drama 1911–30, where almost every question asks for a poem, so that cell
  falls from 114 to 28 rows. The master plan anticipated this ("track it").
- Review sample for step 6: `review/review_sample.md` (readable) and
  `review/review_sample.csv` (verdict column), 111 pairs: six per answer type (one per
  template first), plus 15 rare-path rows (hardcodes, nationality/occupation records,
  subject_ambiguous flags, termini). Drawn by `draw_review.py`, seed 20261228.

## 2026-12-28: two poetry volumes relabeled as textbooks (from the step-6 review)

- The user flagged review row 28. Weld's *Parsing book* (1847, 32044081497067) is a
  grammar textbook that uses poems as parsing exercises, but it was labeled poetry with
  high confidence, so the fallback-only audit never saw it. A title search of the 297
  poetry/drama volumes for school-book words found one more: H. N. Coleridge's
  *Introductions to the study of the Greek classic poets* (32044019570415), which is
  criticism written for schoolboys. The other five hits are hymnbooks, a book of readings
  and a songbook, all correctly labeled.
- With the user's approval, both were added to genre_audit/decisions.csv as rows 301–302
  (genre textbook, conf "user"; the variant_v2.py docstring notes rows 301+).
  instances.parquet was rebuilt. Only 4 pairs changed in real values, all train: they move
  from poetry & drama 1831–50 to instruction 1831–50. That is an SFT-only holdout cell,
  so they leave the restricted and matched training sets (6,839 → 6,835) and lose
  date/genre in the model-G file. test_holdouts.py: 9 passed. Backup:
  scratchpad/instances_before_textbook.parquet.
- assemble.py and draw_review.py rerun. Same 111 review rows; row 28 now shows
  "Genre: textbook".
- Row 33 (Cutter, *Beginner's anatomy*, 1887) is correctly juvenile: it was the
  entry-level book of a graded school physiology series. Its genre (STM treatise rather
  than textbook) is defensible. It is unchecked how consistently school science books
  fall on either side of that line.

## 2026-12-28: step 6 review done; assembly decisions approved

- The user read the 111-pair review sample. Apart from the Weld poetry label (fixed
  above), it all looks good. Steps 1–6 of plan.md §3 are complete.
- The user approved the three assembly decisions logged on 2026-12-27:
  (1) a named form that agrees with the volume's genre counts as a genre hardcode;
  (2) an audience hardcode that contradicts the genotype withholds the audience line;
  (3) model-G rows with a date or genre hardcode in SFT-held cells are dropped.
- **Known issue (model G, poetry & drama 1911–30):** the drop removes 94 rows (~1% of the
  set), which the user judges insignificant overall. But it guts this one joint cell.
  Its training pairs go from 77 poetry + 20 drama to 6 poetry + 19 drama, so model G
  learns the cell almost entirely through drama. Note that the cell has no drama
  eval pairs: all 17 eval pairs are poetry, and 14 of them hardcode the genre by asking
  for a poem. For those eval items genre is not a free variable, so the cell can support
  date measures (information gain, discrimination) but hardly genre discrimination. The
  master plan already expects poetry to drop out of the genre-discrimination measure.
  Dropping eval rows from the model-G SFT file changes no training; the cell's eval items
  stay available for evaluation.
