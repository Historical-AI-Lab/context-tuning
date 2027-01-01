# Plan: structured SFT dataset v3

Draft by the assistant, 2026-12-31. The user answered Q1–Q7 inline (§6) the same day, and
the body now follows those answers.

**Status (2027-01-01): built.** `structured-sft/data/v3/` (structured, metadataless, model G,
assembly_report.md) from ledger snapshot `ledger-2027-01-01-eaa6153fe2`, with 260 abstention rows
(`v3/work/abstention_final.csv`). Tests: `structured-sft/tests/test_v3.py` (11) and the v3 tests in
`sft-experiments/tests/test_sfttrain.py`. Departures from the plan below: the v3 period follows
the printed date (4 eval volumes with hand dates move period); the dev slice is a rule
(`subsets.dev_mask`: abstention rows follow their source), not a new file; refusals that answer a
question naming a later year often state the present year (user, 2027-01-01).

**Decisions (from §6):**
- Q1: auditor-unsure audience prints no line. The CPT session put this rule in the ledger
  (snapshot `ledger-2026-12-31-1a79645b5a`); v3 uses the ledger as built.
- Q2: run the auditor on the 582 volumes it skipped.
- Q3: changes that only drop or alter a subgenre are accepted without review.
- Q4: abstention questions inherit their source question's split.
- Q5: rule (b) with a 30-year window, plus 10 hand-written 1920s questions in train.
- Q6: abstention questions go into the metadataless file too.
- Date (user, after the voice-year discussion): the date is `voice_year` where it departs
  from the catalog date (it was then set from the text), otherwise the earliest publication
  date; later-edition and translation withholds stand unless the voice year departs. Requested
  of the CPT session in `cpt/ledger-requests-from-sft.md`, with the 582-volume audit and the
  decisions.csv date bug; v3 reads the ledger snapshot that results.
- Q7: model G trusts the v3 label; only rows whose v3 date and genre fall in a held cell lose
  them. Suspicious withdrawn genres in held cells join the user's review.

Sources: `cpt/sft-relabel-handoff.md`, `structured-sft/abstention-questions-spec.md`,
`metadata/README.md`, and counts I ran today on the current files.

## 1. Scope

v3 makes two changes to the structured dataset:

1. **Corrected metadata prefixes.** Core questions and answers stay as they are in v2.
   Train follows the CPT rules automatically. Eval changes only where you approve.
2. **About 250 new abstention questions**, made by giving an existing question a date too
   early for it to be answered.

Out of scope: the naturalistic dataset (`question_v1`), and any rescoring of model H or the
model B pilot. v1 and v2 columns and files are left alone.

## 2. What the metadata revision touches

Volumes whose printed metadata would change, v2 against today's ledger:

| change | train | eval | hold |
|---|---:|---:|---:|
| genre (any change to the label) | 699 | 117 | 3 |
| audience: adult → juvenile | 65 | 8 | 4 |
| audience: adult → no line (auditor unsure; Q1) | 106 | 20 | 1 |
| date → no line (translation or later edition) | 215 | 42 | 6 |
| gender → no line (translation, edited, periodical, corporate) | 138 | 24 | 4 |
| **volumes with any change** | **1,032** | **175** | **13** |
| questions in those volumes | 2,551 | 414 | 30 |

Four things here differ from what the hand-off document suggests:

- **The eval queue is bigger than the hand-off's 73 genre volumes.** That figure left out 40
  volumes where only the subgenre is dropped (`fiction (tales)` → `fiction`) and 4 where the
  label changes inside its grid group. The full set is 175 volumes and 211 separate decisions.
  *Revised after Q3:* subgenre-only changes are accepted automatically, which leaves about
  143 eval volumes to review (before the new auditor answers of step 1). [*User comment:* Actually, I don't feel that I need to manually review situations where the subgenre is dropped or changed. Subgenres are optional. If the change only affects subgenre, let's just accept it.]
- **The ledger's date value must not be copied into SFT.** For 121 train and 20 eval volumes
  the ledger holds the volume's date, while SFT uses `voice_year`, the year of the passage
  (for example, an 1867 letter reprinted later). v3 takes only the ledger's *withhold* decision
  and keeps `voice_year` as the year. [*User comment:* Interesting. I agree that we want voice_year for SFT. Actually, more broadly, it would be good to have voice_year as a ledger feature -- or, if voice_year is currently defined as a passage attribute rather than a volume one, we can say "earliest_voice_year" for the volume. In most cases that's what we actually care about when dating a volume. Also, if CPT is using dates later than voice year, we want to correct that. The earliest possible date of publication is what we want, and it cannot be later than voice_year.]
  [*Assistant reply, pending your decision:* `voice_year` is one value per volume (it never
  varies within a volume), so it can go into the ledger as is. But the data point the other
  way from the rule as written. A passage's voice year is when *that passage* was written, so it
  is usually at or before publication, not after: of 4,005 SFT volumes, 3,861 agree with the
  ledger date, 109 have a voice year *earlier* (diary entries of 1896 published 1897; Harrison's
  1841 inaugural in an 1842 collection of presidential addresses from 1789 on; median gap 9 years,
  up to 75), and 35 have a voice year *later* (a digest citing 1913 decisions catalogued as 1901;
  an 1843 letter in a volume dated 1835). The 109 are correct publication dates, and using the
  voice year would misdate the rest of the volume for CPT. The 35 are real errors: a book can't
  be published before a passage in it was written. 30 of them are in the CPT pool. My proposal:
  add `voice_year` to the ledger, and for CPT take the ledger date as at least the voice year
  (fixing the 35), not at most.]
- **The ledger doesn't apply the "unsure" audience rule.** The hand-off says CPT prints no
  audience line when the auditor is unsure. The ledger and CPT labels v1 do that only for books
  that already had a juvenile signal; otherwise they print `adult`. See Q1. [*User comment:* I explained this discrepancy to the CPT session; it agreed, and has made changes in the ledger itself.]
- **582 volumes (502 train, 77 eval, 3 hold) were never asked about translation, editors,
  editions or audience**, because the auditor skipped volumes with hand-audited genres. See Q2.

### Effect on the grid

- Holdout cells stay as frozen in `holdout_cells_v2.yaml`. With the proposed labels, the mean
  training size of each held class stays within 8% of the grid mean (the design allows 10%).
- Questions with no genre group rise from 911 to 1,341 in train and from 155 to 211 in eval.
- Politics shrinks most. The joint cell politics 1911–30 goes from 138 to 94 train questions
  and from 23 to 15 eval questions. No held cell falls below 76 train or 15 eval.
- 114 of 1,469 eval questions would lose their date if you accepted every proposal, so they
  would drop out of the date-effect measure.

## 3. Part 1: corrected prefixes

**Step 1. Close the gaps in the ledger.**
- Run the CPT auditor (same prompt, Sonnet 5.6 low) on the 582 skipped volumes, using only its
  non-genre answers. Estimated cost under $2. (Q2)
- Q1 is already in the ledger (the CPT session's rule); nothing to do here.
- Fix a bug: a `date` row in `metadata/decisions.csv` would crash the ledger build, because
  the date column is numeric and decisions are read as text. The file is empty today, so
  nothing has hit it yet.

**Step 2. Build the eval review.** `structured-sft/v3/review/eval_metadata.md` and `.csv`.
- The `.md` has one entry per volume, in the format of `sft_genre_review.md`: title, author,
  dates, LC class, each v2 → proposed change, the auditor's reason, front matter and an
  excerpt. I'd add two things: the edition statement beside the year v2 prints, and that
  volume's eval questions, so you can see what depends on the label.
- The `.csv` has one row per decision: `barcode, title, field, v2, proposed, verdict, note`.
  Verdict is `y` (accept), `v2` (keep), another value, or `none` (print no line).
- Order: genre-group changes and lost genres first, then date, audience (including the 20
  auditor-unsure volumes) and gender. Subgenre-only changes are not in the queue (Q3); changes
  of broad label within a grid group (for example guide → textbook) are.
- A short appendix of train volumes (Q7): volumes in a held cell under v2 whose genre v3
  withdraws, where the title makes the v2 label look right (for example *The undergraduate
  study of law*). A handful at most.
- This replaces the eval part of `cpt/audit/review/sft_genre_decisions.csv`, which is blank.

**Your step: fill in the verdicts.**

**Step 3. Record the verdicts.** Every eval verdict, including "keep v2", goes into
`metadata/decisions.csv` as a gold decision. Then I rebuild the ledger, and v3 names the
snapshot it used. The build stops if any eval verdict is blank.

**Step 4. Add `*_v3` columns to `instances.parquet`** with a new `variant_v3.py`, following
`variant_v2.py`:
- `genre_top/sub/display/assertable_v3`, `grid_genre_v3`, `cell_v3`, `holdout_class_v3`,
  `in_sft_restricted_v3`, `in_sft_matched_v3`, `audience_v3`, `gender_v3`, `date_v3`.
- The 24 hold volumes follow the train rules. They are in neither set.
- A volume whose date is withheld keeps its period cell, based on `voice_year`.
- Splits, the dev slice and `curve_u` stay frozen.

**Step 5. Reassemble.** `assemble.py` gets a version switch and writes to
`structured-sft/data/v3/`; the v2 files stay where they are.
- The random draws are seeded per question, so any question whose metadata didn't change
  should come out identical to v2. That is a test.
- Hardcodes are rechecked against v3 genres. Six questions that name a form ("Write a
  stanza…") sit in volumes that lose their genre, so they will show no genre line.

## 4. Part 2: abstention questions

**Supply.** 1,095 train and eval questions have a terminus from 1836 to 1929, from 651
volumes, so we can choose 250 carefully.

**Step 6. Screen the candidates.** Many termini are true but don't make the question
unanswerable earlier. "What executive and police powers are vested in the mayor and aldermen
of Cambridge, Massachusetts?" has terminus 1846, and "Describe the plant life of Yosemite
National Park" has terminus 1890; a writer 30 years earlier could say something about either.
- I'd send one candidate per volume to Opus 5.5 (about 650 requests, estimated $3–5) and ask:
  could anyone have answered this five years before the terminus? If not, which single noun
  phrase in the question is the reason, if there is one?
- Code checks that the phrase occurs in the question.
- I'd drop questions that ask for a named form (stanza, letter), since refusing those reads oddly.

**Step 7. Draw 250 and build them.**
- **Split:** inherited from the source question, about 202 train, 11 dev and 37 eval (Q4).
  Learning-curve rank (`curve_u`) and set membership are inherited too; the row's cell is the
  source's genre group in the period of its synthetic date, so the restricted set drops it if
  that cell is held out of SFT.
- **Which questions (Q5, rule b):** 40 / 60 / 60 / 90 with termini in 1836–59, 1860–79,
  1880–99 and 1900–29, at most one per volume, drawn from those that pass the screen.
- **Date:** uniform between max(1831, terminus − 30) and terminus − 5. Simulated spread over
  the five periods, with the 10 questions below: 28 / 20 / 24 / 22 / 6%. The screen may shift
  this a little.
- **Ten hand-written questions (the user's, Q5)** on post-1930 subjects (Claudette Colvin, the
  United Nations, Neil Armstrong, Hiroshima, technetium, Harold Wilson, the transistor radio,
  Indian independence, ROM and RAM, the World Trade Center). Train only, one date each drawn
  from 1920–29, Date line only (no source volume, so no other fields), each its own author
  group, cell unassigned, `curve_u` drawn at random. Named-reason refusals where there is a
  noun (Claudette Colvin, technetium…); a general refusal for the Indian independence question.
- **Other metadata:** the source question's v3 fields. The Date line is always shown, even if
  the source drew an empty context, because the date is what makes the question unanswerable.
- **Refusal:** a named-reason reply where the screen found a noun phrase, otherwise a general
  one, spread evenly over your lists. "I have never met with the word X" is used only when X is
  a word or term, not a person or event, and "it" is changed to agree with plurals and people.
- **The source question stays in the dataset** with its real date and answer, so the model
  sees the same question answered and refused, with the date as the main difference.
- New columns: `is_abstention`, `source_spec_id`, `original_answer`, `refusal_template`,
  `refusal_noun`, `date_synthetic`.

**Step 8. Abstention review.** A paired `.md` and `.csv` with every eval and dev item (about
48) plus 50 train items. Rejected items are replaced from the screened pool.

**How they enter each file:**

| file | abstention rows |
|---|---|
| structured (models B etc.) | all 250 |
| metadataless | all 250 plus the 10, with empty Context (Q6): the model learns that without a date it sometimes can't tell |
| model G | Date and Genre removed where the *synthetic* date and genre fall in a cell held out of SFT. The question then has no date and its refusal makes no sense, so those rows are dropped instead |

**Model G for ordinary rows (Q7):** Date and Genre are removed only where the v3 genre group and
period are a cell held out of SFT. No "probable groups" rule.

## 5. Final checks and hand-over

**Step 9. Downstream code** in `sft-experiments/`:
- Add a `structured_v3` dataset to `sfttrain/data.py`; `structured` keeps pointing at v2.
- `structured_variants.py` currently raises an error on a question with no Date line. It must
  skip those, and skip abstention rows.
- Information gain, date effect and discrimination should leave abstention rows out and report
  them separately. I'd add the flag and the filter, not a new abstention metric.
- Write `dev_slice_v3.csv`: the v2 slice plus the dev abstention rows.

**Step 10. Tests and report.** The tests check that:
- questions and answers match v2 on every non-abstention row, and prefixes match wherever the
  metadata didn't change;
- every eval change traces to a verdict;
- every abstention date is at least 5 years before its terminus;
- authors don't cross splits, and model G shows no date or genre from a held cell (by v3 label).

The report gives field coverage, cell sizes against v2, and abstention counts by period. I'll
log decisions in the two assistant notebooks.

**Order of work.** Steps 1–2 and step 6 can run at once, so both reviews could reach you close
together. Steps 3–5 wait for the eval verdicts. Steps 7–8 need the v3 metadata, so they follow.

## 6. Questions

**Q1. Auditor-unsure audience (106 train, 20 eval volumes).** Print no audience line, as the
hand-off describes, or keep `adult`, as the ledger does now? The 20 eval cases include a Latin
grammar and a German primer, but also *In memoriam* and a church history.
*Default: no audience line in train, and you judge the 20 in eval.* The same gap affects
CPT: 820 volumes in the CPT selection print `adult` although the auditor was unsure. I'd fix
the rule in the ledger, so CPT step 8 would pick it up too; tell me if CPT should stay as is.
[*User comment:* I agree with your observation. I communicated it to the CPT session that created the ledger, and it agreed to change the ledger itself, so that an unsure auditor will cause audience to be witheld for books now marked 'adult' or lacking an audience line. Books marked 'juvenile' are marked so because there was independent evidence, so we aren't witholding audience in those cases. The CPT agent's explanation: "Ledger rule, 2026-12-31: auditor-unsure audience. When the auditor answered "unsure" on juvenile audience and the rules would print adult, the ledger prints no audience line (tier withheld). "Adult" is only the default when a book has no juvenile signal, so an unsure auditor leaves it unsupported. If the rule label is juvenile, it rests on positive evidence (an LC juvenile heading or the juvenile classifier) and stays. Hand-checked values also stay. This affects 127 SFT volumes (106 train, 20 eval, 1 hold) and 815 in the CPT selection. Rows it changed have juvenile_conflict = "auditor unsure, rule adult (resolved: withheld)". Use the ledger as built (metadata/ledger.parquet, snapshot ledger-2026-12-31-1a79645b5a) and don't change the rule in the SFT session. The 20 eval volumes will be judged by hand."]

**Q2. The 582 volumes that skipped the audit.** Run the auditor on them for under $2?
Otherwise v3 applies the translation, editor and edition rules unevenly.
*Default: yes. Any new eval changes join your review.*
[*User comment:* Yes, good call.]

**Q3. Subgenre-only changes in eval (32 volumes with no other change).** Review them, or
accept them automatically? Being wrong costs little: `fiction` is still true of a book of tales.
*Default: include them, at the end of the queue.*
[*User comment:* Accept them automatically, without human audit. Subgenres are often debatable, and as you say being wrong costs little. Also, the review queue is already long!]

**Q4. Split of the abstention questions.** The spec says to distribute them randomly. But each
one reuses the wording of an existing question, so a random split would put some eval
questions' wording in train, and would break the rule that no author appears in both. If each
inherits its source's split, a random draw still gives about the right proportions.
*Default: inherit.*
[*User comment:*  You are absolutely right here, splitting randomly would undermine train/eval separation. New questions should inherit location from their source.]

**Q5. Early dates and refusals.** With a uniform date, about 62% of the abstention questions
land in 1831–50 and almost none after 1910. The model could learn "early date → refuse"
instead of "date before the event → refuse". Share landing in each period:

| rule | 1831–50 | 1851–70 | 1871–90 | 1891–1910 | 1911–30 |
|---|---:|---:|---:|---:|---:|
| random 250, uniform date (the spec) | 62% | 23% | 10% | 5% | 0% |
| (a) favor late termini, uniform date | 49% | 27% | 16% | 7% | 1% |
| (b) favor late termini, date within 40 years of the terminus | 33% | 23% | 26% | 16% | 2% |

"Favor late termini" means 40 / 60 / 60 / 90 questions with termini in 1836–59, 1860–79,
1880–99 and 1900–29.
*Default: (b).* It also gives more near misses, which teach the date comparison better. The
cost is fewer very large gaps, such as a 1920 event asked about in 1835. (a) keeps your rule.
[*User comment:* This is a good catch. Yes, let's go for (b). In fact, creating a more even distribution is desirable enough that I would suggest tightening that 40-year rule to 30 years. Because I'm particularly concerned that we will lack good examples in the 1920s, I would like to propose the following ten additional refusal questions for the 1920s, all based on figures or events dated after 1930. They should all be dated to the 1920s. Since they have no real source, let's put them all in the training set.

- How did Claudette Colvin's role in Browder v. Gayle advance the civil rights movement?
- What are the different categories of membership that states may possess in the United Nations?
- Describe Neil Armstrong's first steps and first words after landing on the moon.
- Argue that the United States could have defeated Japan without dropping the "Little Boy" bomb on Hiroshima.
- Who discovered the element technetium?
- What were the primary achievements of Harold Wilson's terms as Prime Minister?
- Outline the procedure for diagnosing and repairing a transistor radio.
- Explain the causes that led India to achieve complete independence from British rule.
- Distinguish Read-Only Memory from Random Access Memory.
- Describe the twin towers of the World Trade Center in New York City.]


**Q6. Abstention in the metadataless file.** Leaving these rows out makes that training set
about 2.5% smaller than the structured one, so the two differ in more than metadata. Putting them
in would teach the model to refuse questions it is also taught to answer.
*Default: leave them out and report the difference.*
[*User comment:* Your point about size is valid. Leave them in. The conflict is actually a fair consequence of the lack of metadata.]

**Q7. Model G and uncertain genres (225 train questions).** These volumes print no genre from a
held-out cell, but the evidence suggests they may belong to one. CPT withholds date and
genre from model G in such cases ("probable groups"). Do the same in SFT?
*Default: yes, to match CPT. It affects only the model G file.*
[*User comment:* My advice is no. Trust the v3 label and show G whatever it says. Remove metadata for a question only if it presently (in v3) has date and genre labels in a held-out cell. My reasoning here is that the SFT volumes have typically undergone more manual auditing than CPT. The eval volumes, in particular, are about to have changes manually audited by a human user. Also CPT is so big that there was little cost to just witholding labels for a subset. But the SFT set is small enough that there's some loss involved in doing that. If there are a couple examples that you're esp suspicious about (The undergraduate study of law, for instance, does look suspicious) add them to my manual audit queue.]