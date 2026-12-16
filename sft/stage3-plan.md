# Implementation plan: Stage 3 (writing the questions)

This plan covers Stage 3 of `planning-overview-revised.md`. It starts from the Stage 2 outputs
described in `stage1b-2-plan.md` (implementation status, 2026-12-14):

- `work/2/cells.jsonl`: 91 specs, one per (template × answer type) cell;
- `work/2/specs.jsonl`: 10,000 specs;
- `work/1b/passages.jsonl`: frozen passages, looked up by `passage_id`. Every stage checks the
  hash with `check_frozen()`.

The end product is `work/3c/questions.jsonl`: one question per spec, ready for Stage 4.
Decisions the plan needs from the user are listed at the end.

| Stage | Kind | Output | Size |
|---|---|---|---|
| 3a | human | `work/3a/examples.jsonl` | ~150–200 questions over 91 cells |
| 3b | human + me | `question-codebook.md`, rendered system prompt | one prompt version |
| 3c | M → human → M | `work/3c/questions.jsonl` | 10,000 questions |

### Layout

```
sft/
  question-codebook.md     # 3b: the question writer's instructions (system prompt)
  stage3/
    write_examples.py      # 3a: present cells, record hand-written questions (written)
    common3.py             # paths, cfg(), shared display code (moved out of write_examples)
    fewshot.py             # choose few-shot examples for a spec
    checks3.py             # rule checks on a written question
    run_questions.py       # 3c: show / dry-run / submit / status / collect, like run_tagging.py
    review_questions.py    # approve, edit or reject 3c questions; approved ones join the pool
    report.py              # -> work/3c/report.md
  config/stage3.yaml
  tests/test_stage3.py
```

---

## Part 1. Stage 3a: few-shot examples by hand

### 1.1 The tool (written: `stage3/write_examples.py`)

```bash
python stage3/write_examples.py              # cells with no question yet, in order
python stage3/write_examples.py --status     # table: specs per cell, suggestion, written
python stage3/write_examples.py --cell 12    # revisit one cell ("persona:verse" also works)
python stage3/write_examples.py --all        # step through every cell
```

For each cell it prints only:

- the cell, response mode, and **how many of the 10,000 specs fall in the cell**, with a
  suggested number of questions (1 below 60 specs, 2 below 200, 3 below 450, 4 above).
  Counts are exact, not estimates; they range from 3 (`period_voiced × letter`) to 615;
- a one-line reminder of what the template means;
- the metadata the question may state (the date already phrased);
- a dim source line: title and publication year, and the voice year if it differs;
- the proposed question from 1d;
- the context span (reply) or period contrast (short fact), when there is one;
- the answer span's text.

**Entering questions.** A question may run over several lines, so that header templates can
put the header on its own line. A blank line ends a question; a blank line at an empty `q>`
prompt ends the cell. Commands typed at the start of a question:

| Command | Effect |
|---|---|
| `:p` | show the whole passage, with the span marked |
| `:n` | swap to another spec from the same cell (fixed random order) |
| `:u` | drop the last question entered in this cell |
| `:s` | skip the cell |
| `:q` | save this cell and quit |
| `:x` | exclude this passage everywhere (e.g. a misdated reprint), with an optional reason (`:x really 1973`), and swap to another spec |

`:n` matters for busy cells. Three questions on one spec teach three wordings of one set of
metadata. Three questions on three specs also vary the metadata and the subject. Questions
entered after `:n` are recorded against the new spec.

### 1.2 What is stored

Each cell's questions are appended to `work/3a/examples.jsonl` when the cell is finished, so
re-running resumes. One row per question:

```json
{"template": "header_past", "answer_type": "argument", "response_mode": "answer",
 "question": "Context: an astronomical treatise of the 1870s.\nWhy did Lockyer doubt ...",
 "metadata": {"date": "the 1870s"}, "date_phrasing": "decade",
 "spec_id": "32044024174229_p:1", "passage_id": "32044024174229_p", "span": [14, 16],
 "alt_spec": false, "source": "3a", "written": "2026-12-14T17:27:11"}
```

### 1.3 Coverage to check before 3c

- **No-metadata examples.** 3c needs at least one in every no-metadata spec's prompt. Nine
  sampled cells already have no metadata, all under `integrated_present` or `period_voiced`,
  the only templates allowed with none. `--status` counts them. Aim for 10 or more.
- **Every cell has at least one question**, or is deliberately skipped. Skipped cells still
  get examples through their template and answer type.

---

## Part 2. Stage 3b: the question-writing codebook

`question-codebook.md` becomes the cached system prompt. **Drafted 2026-12-15** from the 148
3a examples; the user edits it before the pilot. I draft it after 3a, so that it can
describe the conventions the hand-written examples actually follow (header format, persona
phrasing, how period voice sounds), rather than conventions the examples might contradict.

**Contents:**

1. **The task.** Given a passage, a span, a proposed question and a spec, write one question
   that the span answers, in the framing the template asks for. The question will be shown
   to a model *without the passage*, so it must not presuppose the passage: it must not
   assume names, events or referents introduced only there.
2. **The six templates**, each with a definition and two examples (one answer type, one
   performance type where allowed). Header templates use one of two styles, assigned to
   each spec by its seed (D2; `header_style()` in `write_examples.py`, which 3c reuses):
   a prose line beginning "Context:", or a metadata dictionary without quotation marks,
   `{date: 1870s, genre: treatise, author gender: female}`, which code renders. The
   codebook shows both, and the model writes only the question under a dict header.
3. **Answer and performance modes.** Answer types are asked as questions. Performance types
   are asked as imperatives ("Write a stanza…", "Continue the scene…"). For reply, the
   context span goes into the question verbatim, as the line being replied to.
4. **Common provisos**, from the overview:
   - state only the metadata in the spec. If the proposed question names a date but date
     is not in the spec, the date stays out;
   - characterizations of the author's standpoint that the proposed question needed
     ("a Catholic controversialist") are allowed, because they come from the passage, not
     from unsampled metadata;
   - use the date phrasing exactly as given ("the 1870s", not "1870s" turned into "1874");
   - period voice uses plain phrasing, not ornament;
   - gender through pronouns where possible; "a woman writer" only if no pronoun can carry
     it.
5. **Short facts:** the period contrast is there to explain why the question matters. It
   must not appear in the question.
6. **Fiction:** answer-type questions generalize beyond the plot (the 1c rule, repeated
   here, because the proposed questions still sometimes ask about invented specifics).
7. **Output:** structured, `{"question": "..."}`. A header and its question go in one string,
   separated by a newline.

**Prompt hash.** `render.py` gains a `question` target. Every reply is stamped with the hash of
the prompt that produced it, as in 1a and 1d.

---

## Part 3. Stage 3c: writing the questions

### 3.1 The request

- **System (cached, 1-hour TTL):** `question-codebook.md`.
- **User message:** the few-shot examples, then the spec, then the passage.
  - the spec fields: answer type, response mode, template, metadata to state (already
    phrased), proposed question, span, context span (reply), period contrast (short fact);
  - `publication_date` and `referent_date`, labelled as background the question must not
    state unless date is in the metadata;
  - the passage, sentence-numbered as in 1d, with the span marked.
- **Model:** `claude-opus-5-5`, adaptive thinking, effort `medium`, structured output,
  Message Batches API. The overview proposes medium and a cost check; D4 offers `low` as a
  pilot comparison.

**Excluded passages.** Passages flagged with `:x` in 3a (`work/3a/excluded_passages.jsonl`)
are dropped before 3c: their specs get no question, and the report counts them. The specs are
not replaced, so the total falls slightly below 10,000.

### 3.2 Few-shot selection (`fewshot.py`)

The pool is `work/3a/examples.jsonl` only (2026-12-16: the user decided not to add pilot
questions to it). For each spec, using
the spec's own seed:

1. Draw 3 examples with the same answer type and 3 with the same template.
2. Exclude examples from the same passage (otherwise the model copies the hand-written
   question). Draw each example only once: if an example matches both, it fills one slot,
   and the other slot is drawn again.
3. If the spec has no metadata and none of the six does, add one no-metadata example.
4. If a stratum has fewer than 3 candidates (letter, for instance, may have only 6–8
   examples across all templates), take what there is.

Each example is shown as its template, answer type, metadata and question, with no passage,
as the overview says. Labelling the template and answer type is a small addition: it tells
the model why each example is there.

### 3.3 Rule checks at collect (`checks3.py`)

Cheap checks that would otherwise wait for Stage 5. A failing question is resent once, as
in 1d. If it fails again, it is listed for review.

- the question is non-empty, and at most 80 words, except for reply, which quotes its
  context;
- **date leakage** (revised after 3a, to match `question-codebook.md`). Subject dates are
  allowed ("the 1848 court martial"), so a blanket ban on years would reject good questions.
  - If date is not in the metadata: no year within 3 of the referent or publication year,
    and no decade or century phrase containing either. Short facts are exempt, since they
    may anchor the fact in time. Performance types only warn: a particular letter, speech or
    named work may keep its date (codebook, "A particular document or occasion"). In 3a,
    7 of 17 undated performance specs got such a date; 0 of 26 answer-type specs did.
  - If date is in the metadata: the spec's phrase must appear (allowing grammatical
    variants: "the 1870s" / "1870s", "late nineteenth" / "late-nineteenth"), and no year
    within 3 of the referent year may appear unless the phrase is an exact year. This
    catches a decade sharpened into a year ("the 1910s" → "1910");
- **form.** Not checked: the question/request boundary is a guideline in the codebook;
- **dict headers:** the reply must not begin with "{" or "Context:" (code adds the header);
  prose headers must begin with "Context:";
- the period contrast's distinctive words must not appear in a short-fact question.

Genre, occupation and nationality leakage is hard to catch with rules. It is left to the
Stage 5 judge.

### 3.4 Order of runs

1. **Pilot, 100 specs (chunk 0):** one spec from each of the 91 cells (not the one used in
   3a), plus 9 with no metadata, run at both medium and low effort (D4). The user reviews 50
   of them (3.5).
2. If the review leads to codebook edits, change the prompt and rerun only the pilot.
3. **First 900** of the remaining specs, at random. Check cost and the reject rate of the
   rule checks. No further manual review (D5).
4. **The rest**, in chunks of 2,000, each after a go-ahead.

**Cost.** 1d tagging cost $0.0073 per passage, with the same passage and a cached codebook. 3c
adds six short examples to the input and probably writes less output. Estimate:
**$0.006–0.009 per spec, $60–90 for 10,000**, settled at the first-1,000 check.

### 3.5 Review (`review_questions.py`)

Revised 2026-12-16: the user reviews 50 pilot specs, and pilot questions do **not** join the
few-shot pool. The 50 are drawn round-robin over templates. For each, the tool shows the same
terse display as 3a, then the medium and low questions as A and B in random order (shown once
if identical). The user rates each g (good), m (minor flaw) or b (bad), with an optional note,
in one line. Ratings are stored by effort in `work/3c/review.jsonl`; `--summary` tallies them.
The ratings settle D4, and the notes are the evidence for codebook edits.

### 3.6 Output

**No four-word opening cap (user, 2026-12-16).** The overview's Stage 5 rule (no 4-gram opening
on more than ~0.5% of questions) is dropped: frames such as "How would a writer…" are required
by the source_attributed template, and chunk 1 already showed enough variety. The top openers
are reported for inspection only.


`work/3c/replies.jsonl`: every reply, stamped with the prompt hash and the few-shot example
IDs. `work/3c/questions.jsonl`: one row per spec, the latest valid question, with `source`
(`3a` or `3c`). `report.md`: cost, failures by check, the top 20 four-word openers, as written
and after any header or persona line (`stage3/report3.py`; all openers in `work/3c/openers.tsv`), question length and two-part count, and counts by template.

---

## Tests

- `fewshot.py`: same-passage exclusion; no duplicates; the no-metadata rule; deterministic
  by seed; behaviour on thin strata.
- `checks3.py`: date-leakage cases for each phrasing (exact, around, decade, century part,
  absent); the reply exemption on length; performance imperatives.
- the request builder: unsampled metadata never reaches the prompt as something to state.
- the 3a tool's record format (one test with piped input).

---

## Order of work

1. **You:** 3a with `write_examples.py`. I can write `fewshot.py`, `checks3.py` and the
   runner meanwhile, since they don't depend on the examples' content.
2. **Me:** draft `question-codebook.md` from your examples; you edit it; I freeze the hash.
3. Pilot of 100 (~$1); you review it with `review_questions.py`.
4. First 900, then a cost check and a go-ahead; then the rest in chunks.

---

## Decisions needed from the user

- **D1. Specs used in 3a.** Your hand-written question becomes that spec's question, and 3c
  skips it. Where you wrote several for one spec, keep the first. *Default: yes.* User decision: Yes, good idea.
- **D2. Header format.** Decide before writing the header cells, so that the 3a examples
  agree. Options: one fixed label (`Context: an 1872 treatise on astronomy.`), a bracketed
  line (`[1870s; treatise]`), or free variation that the codebook then describes. *Default:
  a small set of 2–3 label styles, chosen in code per spec, so that the model doesn't learn
  that one string marks a header.* User decision: yeah, it's a good idea to have both of the two formats you just illustrated. A connected prose version that begins "Context:" and a list of metadata attributes, maybe as a dictionary without quotation marks: {date: 1877, genre: treatise, author gender: female}
- **D3. Few-shot labels.** Show each example's template and answer type alongside its
  metadata and question? *Default: yes.* User: Yes.
- **D4. Effort.** `medium` as the overview says, or compare `low` on the pilot? Question
  writing is shorter work than tagging. *Default: medium for the pilot; try `low` on the same
  100 (another ~$0.50) and compare.* User: Yes, good plan.
- **D5. Pilot review size.** Review all 100 pilot questions, then about 50 of the first 900?
  *Default: yes.* User: No, to be honest I'm going to be exhausted after reviewing 100. Let's stop there. I'm not that much of a perfectionist.

---

## Implementation status (2026-12-16): Stage 3 complete

- **3a:** 148 hand-written questions over all 91 cells (`work/3a/examples.jsonl`), written with
  `stage3/write_examples.py`. No passages were excluded.
- **3b:** `question-codebook.md`, final prompt `5f6999abb1aa`. The user's edits after the pilot
  are in "Shape and length": the question elicits the span, it does not summarize it; a second
  clause only if a speaker couldn't be expected to add it unprompted; details may be omitted.
- **3c:** `work/3c/questions.jsonl`, 9,996 questions: 9,841 from the model (`source: "3c"`),
  148 from 3a (`"3a"`), 7 accepted by the user despite a false date flag (`"3c-accepted"`,
  listed in `work/3c/accepted.jsonl`). 4 specs have no question (2 refusals, 1 max_tokens,
  1 sampled date missing). Medium effort (D4, settled by a blind review of 50). $49.29 in all.
  Report: `work/3c/report.md`. Details and the review analysis: `labnotebook.md`, 2026-12-16.
- **Explainer for collaborators:** `question-templates-explainer.md`.
- **Repository:** `github.com/Historical-AI-Lab/context-tuning`, rooted at `situate/`.
  `sft/work/` is git-ignored; hand-made data files there were added with `git add -f`, and any
  new hand-made file there needs the same.

## Handoff to Stage 4 (building the answers)

Stage 4 is specified in `planning-overview-revised.md` (Stage 4 and Appendix A). These Stage 3
decisions change it or constrain it:

1. **Natural continuations stay in the answer (user, 2026-12-16).** The question writer was
   told not to anticipate every remark a speaker would naturally add, so questions are often
   narrower than their spans ("What was a newly hatched salmon alevin like?" for a span that
   goes on to its survival rate). The overview's reshaper instructions must be relaxed
   accordingly:
   - Appendix A says "Select the shortest contiguous run of sentences that fully answers the
     question; stop as soon as it is answered."
   - Stage 4 says "optionally truncating the last sentence once the answer is complete."
   Both would cut exactly the continuations the questions now leave implicit. The answer
   should keep the span's natural continuation of the topic, stopping only where the text
   turns to something a speaker answering this question would not go on to say.
2. **Inputs.** Join `work/3c/questions.jsonl` (one row per spec; `question` is final text) to
   `work/2/specs.jsonl` on `spec_id` for answer type, response mode (7,362 answer, 2,634
   performance), `span`, `context_span` (reply), `period_contrast` (short fact),
   `referent_year`. Passages from `work/1b/passages.jsonl`, hash-checked with
   `common1b.check_frozen()`; spans are 1-based and inclusive (median 3 sentences).
3. **Dict headers are part of the question.** For dict-header specs the `question` field
   already begins with the code-written line (`{date: 1870s, genre: treatise}\n…`). Prose
   headers and persona lines are likewise part of the question text.
4. **The voice date is `referent_year`,** not the publication year (the Appendix A prompt
   says "a book published in {year}"; use the referent year).
5. **Running heads and page numbers** were stripped in 1b with precision-favouring rules;
   leftovers ("… 224 SYRIANS AND ROMAN CATHOLICS …") are expected and are Stage 4's to remove,
   as the overview says.
6. **Verse.** IDI text has no line breaks; the performance prompt restores lineation, and the
   diff check must allow only whitespace changes. **Still undecided** (labnotebook): what to do
   with verse numbers inside spans ("21", "72 1" in a psalter) — authentic there, noise in most
   poetry. Needs one rule before the Stage 4 prompt is written.
7. **Reply.** The question already quotes the context lines; the answer is the span (the next
   speech) verbatim.
8. **Reuse.** `stage3/run_questions.py` is the template for a batch runner (chunks drawn once,
   prompt-hash and effort stamping, one resend on failed checks, `assemble`, an accepted-
   overrides file). Name new modules uniquely (`common4`, `checks4`, `report4`): tests share
   one pytest process. Interpreter: `/Users/tunder/Dropbox/python/py310hf/bin/python3`.
9. **Working habits the user has confirmed.** Pilot about 100, then ask before each larger
   spend. The user reviews about 50 items, not 100. Rule checks favour precision. For any blind
   A/B review, balance the order: the 3c review showed a strong first-position preference
   (21–9), and an unbalanced random order (medium shown first in only 18 of 48) partly hid the
   real difference.
10. **Stage 5 note.** The four-word opener cap is dropped (3.6), and the date-leakage check in
    `stage3/checks3.py` flags subject dates that equal the voice year (7 false positives in
    10,000); reuse it with that in mind.
