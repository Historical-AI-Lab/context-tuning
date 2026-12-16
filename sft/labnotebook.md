# SFT lab notebook

## 2026-12-11 to 2026-12-13: Stage 1a codebook discovery

This session built Stage 0 and Stage 1a, then ran codebook discovery on four batches (396 passages). The design and code are documented in `stage0-1a-plan.md` (see its implementation-status sections), and the revised plan is in `planning-overview-revised.md`. This entry records what we found and the changes to the prompt made along the way, so later planning doesn't have to reconstruct them.

### Setup

- **Model and API.** Model `claude-opus-5-5`, adaptive thinking, effort `medium`, structured output, Message Batches API (half price). The system prompt is cached (1-hour TTL).
- **Discovery set.** 1,985 passages, two per book from about 1,000 books, in 20 mixed batches of 98–100. In each batch, 15% of passages are sent blind (no type list), and about 5% are drawn from windows that fail the Stage 1c rules.
- **Passages.** About 16 sentences each, cut from IDI `middlematter_gen` text, skipping the first and last 5% of each volume.
- **Record keeping.** Every reply is stored in `work/1a/proposals.jsonl` and stamped with the hash of the prompt that produced it. Per-batch reports are in `work/1a/inspect_batchNN.md`, and they show the latest reply to each passage.
- **Cost.** $3.83 in all, across six batch runs and 498 requests. That is about $0.75 per batch of 100, or about $0.0075 per passage. Mean output was about 430 tokens per reply.

### Prompt versions

| Hash (blind hash) | Change | Used for |
|---|---|---|
| `43d0740f6585` (`627cbeb53f6e`) | Original: codebook plus a separate discovery addendum | batch 1, first run |
| `b767f692c3c0` (`beafe9340e72`) | Codebook and discovery instructions merged into `discovery-codebook.md`; every worked example shows every field in a fixed order; short facts tightened, with a required `period_contrast` | batch 1, full rerun |
| `c45a3849e55a` | Standalone softened (no longer enforced by the validator); fragment instruction added; validator span limit raised to 15 | the 2 batch-1 resends, batches 2–3 |
| `0e66bdd653d2` (`be1ed3266b10`) | Description, argument, narration and the diversity rule revised after the user's hand survey of batch 3 | batch 4 |

#### What changed in the prompt, and why

1. **Merged codebook (after batch 1).** The seam between the codebook and the separate discovery instructions caused confusion. For example, the prompt asked for questions but gave no example questions. In the merged file every example carries all reply fields, with `null` where a field doesn't apply.
   - **Field order:** `answer_type, new, why_not_existing, anchor, span, context_span, standalone, period_contrast, question, fit`.
   - **Short facts** must now be important to a well-informed person of the period and plausibly different at another date. A `period_contrast` names that other answer.
   - **"Fewer than four is better than a weak choice"** was added, along with new examples of reject reasons.
   - **Effect on batch 1:**
     - opportunities fell from 361 to 301;
     - short facts fell from 48 to 8;
     - passages with all four slots filled fell from 69 to 36;
     - 5 passages were rejected with sound reasons.
2. **Validator and standalone (during batch 1 review).**
   - Narration marked "needs resolution" is accepted.
   - Performance types should normally be standalone, but the validator doesn't enforce it.
   - The codebook adds: if a non-standalone span starts at sentence 1, consider whether it is a fragment, and if so, don't return it.
   - The codebook still asks for spans of at most 12 sentences, but the validator rejects only spans longer than 15.
3. **Short facts without a period contrast are dropped, not failed.** The same two batch-1 passages failed twice, each time only because of one hedged short fact with no contrast. Now `prune()` in `stage1a/schema.py` removes such an opportunity, records it under `dropped`, and keeps the rest of the reply. If nothing is left, it supplies a reject reason.
4. **The batch-4 revisions,** which followed the user's survey of 45 batch-3 opportunities (`manual_data/inspection_of_batch3.csv`):
   - **Description** must describe a person, place or thing. A process, relationship or idea is some other type.
   - **Argument** now "supports a conclusion" rather than "establishes a premise", so that mathematical demonstrations count.
   - **Narration** is redefined as causally connected thoughts, actions or speeches, including a character's train of thought. It has a new worked example: Ward's reflection on a boy's death, from passage HN1IQ7_0.
   - **Diversity of types** now only breaks ties: "four rules from a rulebook beat one rule and three miscategorizations." The old wording ("you might sacrifice [a description] for a causal explanation") had pushed rulebooks into recommendation and causal explanation.

### Findings

#### Empty passages and the rule filter

Across batches 1–4, using the latest reply per passage:
- **17 of 396 passages (4.3%) came back empty.** Another 19 (4.8%) had only partial fits.
- Passages average **2.9 opportunities, 2.0 of them strong**.

| | Passages | Empty |
|---|---|---|
| Pass the Stage 1c rules | 378 | 9 (2.4%) |
| Fail the Stage 1c rules | 18 | 8 (44%) |

By rule:
- **digit density:** 8 of the 10 passages it flagged came back empty;
- **caps share:** 4 of 7;
- **dictionary rate:** 1 of 1;
- **bits per byte:** 1 of 6, so it barely predicts emptiness.

The rules also cost something: 10 of the 18 rule-failing passages did produce opportunities.

Why passages came back empty:
- tables, indexes and accounts, often garbled by OCR (the bulk);
- newspaper columns interleaved by OCR;
- garbled Greek;
- verse or dialogue fragments;
- comic dialect verse;
- a legislative journal;
- an experimental log.

**Conclusion:** a suitability classifier isn't needed. The digit and caps rules suffice; the remaining 2–3% of empty passages cost less to send than to catch.

**Sizing:**
- 8,000–10,000 questions need about 3,000–3,500 passages if every opportunity is kept, or about 4,000–5,000 if only strong fits are kept.
- At $0.0075 per passage, tagging 4,000 passages costs about $30.

#### Distribution of answer types

**Batches 1–3: 252 codebook passages, 736 opportunities.** Share of opportunities, and the share of each type marked partial:

| Type | Share | Partial |
|---|---|---|
| description | 18.2% | 31% |
| causal explanation | 14.1% | 32% |
| narration | 11.7% | 43% |
| judgment | 9.6% | 32% |
| argument | 9.4% | 33% |
| verse | 5.7% | 19% |
| comparison | 5.6% | 22% |
| rule | 4.8% | 14% |
| recommendation | 4.5% | 21% |
| procedure | 3.5% | 38% |
| short fact | 3.5% | 85% |
| definition | 2.9% | 24% |
| classification scheme | 2.2% | 50% |
| exhortation | 1.8% | 31% |
| reply | 1.2% | 33% |
| letter | 0.5% | (n=4) |

Rare new types: liturgical text (2), prayer, epitaph, prediction and advertisement (1 each). The overall partial rate was 33%.

**Batch 4: 84 codebook passages, 241 opportunities.**
- Description 21.2% (43% partial), causal explanation 12.9%, narration 12.0%, argument 11.2%, judgment 10.0%, rule 5.8%.
- Reply rose to 3.7%; procedure fell to 0.8%; short facts fell to 1.7%.
- "rule" was the only new type proposed (14 times).

**The user's reading:** facts and performance types may stay rare. The natural distribution is acceptable for the proof of concept.

**Blind passages** (30 in batches 1–2, 15 in batch 3) scattered their proposals: about 100 one-off types. The few repeats map onto existing types: picture description and process description onto description, sonnet and poem excerpt onto verse. "Picture description" was checked by the user and judged to be description.

#### Description after the batch-4 revision

The share didn't fall (21.2%), partly because batch 4 happened to include a lot of descriptive material: a Swiss travel book, an Edinburgh guide, a British Museum mummy catalogue, species descriptions, and Philadelphia's City Hall. The subjects did become concrete, though.

- About 12 of the 51 descriptions are still processes, relationships or institutions. Most of these are marked partial. Strong-fit exceptions include a turbine governor, the verb *seoir* and a relief fund.
- **A strong-only filter keeps about 29 descriptions,** nearly all with a concrete subject. Stage 1d of the revised plan adopts it: partial descriptions are discarded.
- **A tell for the misfits is the form of the question.** Misfits start with "How was…", "How did…" or "Where…" rather than "Describe X" or "What was X like?". This could go into the production codebook.

#### Homogeneous passages

After the diversity revision, repeated types fall where they should: rulebooks (`rule ×4`), descriptive guides (`description ×4`), fiction (`narration ×3`) and dialogue (`reply ×3`). The overall repeat rate barely moved (39% to 37% of passages).

#### Hand survey of batch 3 (`manual_data/inspection_of_batch3.csv`, 45 opportunities)

- Most opportunities are well defined.
- **Description** was the most frequent failure: 4 of 6 were rated wrong. This was fixed in the codebook.
- **Forced diversity** produced misfits in homogeneous passages. HB4COT_0, a railway rulebook, got rules relabeled as recommendation and causal explanation. AH5CSS_1 had the same span tagged as both narration and causal explanation. This was fixed in the codebook.
- **Questions about fiction.** Answer-type questions about fiction ask about invented specifics ("Why did Beatrice always spend Sunday with her father?"), which can't be answered outside the novel.
  - **Fix adopted:** a character's represented thought now counts as narration, a performance.
  - **Rule suggested, not yet written into the codebook:** answer-type questions about fiction must generalize beyond the plot ("How might a pious Scottish daughter in the 1880s explain…").
- **Mathematics.** HN31YC_1 is a demonstration about the constants of a line. It is an argument, but the model hesitated. That was fixed by the new argument wording. OCR damages notation, though: α becomes "a", β becomes "ß". A mathematical span with garbled symbols is a poor answer.
- **Reference dates.** AH51JJ_0, a Xenophon translation, had questions dated to the translation's publication. The revised plan adds a passage-level `referent_date` (1c), defined as **the date of the voice** that speaks in the answer, not the date of the events described. Passages whose referent date falls outside 1831–1930 are discarded.
- **Question wording** was sometimes too broad ("how did a Republican congressman judge…") or should have been a why-question. Question writing is redone in Stage 3 anyway.

#### Verse lineation is missing from the IDI data

- **What the raw HTML shows.** We checked the raw `middlematter_gen` HTML for the psalter (32044069833770), a temperance songbook (32044040847733) and a verse narrative (HN2GKG). There are no `<br>`, `<lg>` or `<l>` tags, and newlines occur only between `<p>` elements.
- **The breaks were removed upstream.** Line joins missing a space show it: "with their wareAll these", "speedily,And heal them".
- **IDI paragraphs don't follow stanzas.** One `<p>` runs from mid-psalm through tune names into the next psalm heading.
- **Our code isn't the cause.** It does flatten whitespace (`parse_paragraphs` in `getET/print_text.py`, `clean()` in `extract_passages.py`), but there is nothing to flatten.
- **Options:**
  1. accept verse as run-on text for the proof of concept (verse is about 5% of opportunities);
  2. let the Stage 4 performance prompt restore line breaks, with a code check that only whitespace changed (the revised plan adopts this);
  3. later, recover lineation from HathiTrust page OCR. Harvard 32044… barcodes usually exist as `hvd.32044…`, but these volumes aren't in `victorian_out`, so this would mean scanning the `eng*.tar` archives and aligning pages to paragraphs.
- **Pending decision:** what to do with verse numbers inside spans ("21", "72 1" in the psalter). They are authentic in a psalter but noise in most poetry. This needs one Stage 4 rule.

### Code changes worth knowing about (`stage1a/`)

- **`schema.py`:**
  - `FIELD_ORDER` and `MAX_SPAN_SENTENCES = 15`;
  - `prune()` drops short facts without a contrast;
  - `validate()` no longer checks that performance types are standalone.
- **`run_discovery.py`:**
  - a passage counts as pending only if it hasn't been answered under the current prompt;
  - `submit --rerun` resends a batch under a new prompt, and `submit --failures` resends only failures;
  - `collect` reports failing, pending and untried passages separately.
- **`inspect_batch.py`:** shows the latest reply per passage (`--all-prompts` for all of them), plus period contrasts and dropped opportunities.
- **`codebook/render.py`:** renders `discovery-codebook.md` verbatim, minus its title line. Types approved in review are inserted before "## How to apply this codebook". `prompts/discovery.md` is retired.
- **Tests:** 47 tests in `tests/` pass.

### Loose ends

- **Two failures were never resent**, each an over-long narration span: 32044086881091_0 (batch 3) and 32044041820895_1 (batch 4). The user is satisfied with the results, so they can stay as they are.
- `review_batch.py` and `metrics.py` from the Stage 1a plan were never written. Discovery ended without a formal review step, so they are probably not needed.
- **Production codebook (1c):**
  - regularize "rule";
  - remove `new` and `why_not_existing`;
  - rewrite example E;
  - add `referent_date`;
  - consider adding the question-form test for description and the rule for answer-type questions about fiction.
- **Decide on verse numbers;** HathiTrust lineation is a later improvement.

## 2026-12-14: Stages 1b–2 built; 1c pilot

The plan is in `stage1b-2-plan.md`, with the user's decisions D1–D8 and an implementation
status section.

- **IDI does not strip running heads.** About 150 of the 1,985 discovery passages carry a
  "page number + capitals" head, often mid-sentence ("Vicar Apo- 224 SYRIANS AND ROMAN
  CATHOLICS… stolic"). IDI has no page boundaries, so `passages/heads.py` removes heads
  from running text with three rules: recurrence in the volume, interruption of a
  sentence, and stray page numbers inside hyphenated words. The rules have only been
  audited on passages so far; the volume-level audit needs PRO-G40.
- **Reject rules confirmed** with heads stripped: digits > 0.05 rejects 10 of 396 tagged
  passages, 8 of them empty, losing 1 strong opportunity. Caps > 0.20 adds nothing on this
  sample but is kept as a guard.
- **The 1c pilot** (production prompt `113bd5266b7b`; batch 4 plus 7 referent-date cases;
  $0.87) returned no failures and one empty passage.
  - `referent_date` behaves as intended: Sherman's letters get 1859 and an 1847 diary 1847
    (both kept). Plato, Isaiah, Pope's *Iliad* (1720) and Burr's journal (1811) fall
    outside the range and are dropped.
  - 3.08 opportunities per passage; 2.73 kept after dropping partial descriptions (23) and
    out-of-range passages. That projects to about 11k opportunities from 4,400 volumes.
  - Rule rose to 6.7% of opportunities. Verse rose too, but mostly because passages that
    were blind in discovery now get proper types.

### 2026-12-14 (later): production tagging and specs

- **Head rules tightened for precision** after a whole-volume audit (user's preference:
  whatever is missed can be removed in Stage 4).
- **Passages frozen:** 4,340 from 4,400 volumes.
- **Tagging:** $31.6; 12,003 opportunities kept.
  - Kept shares: narration 15.6%, causal explanation 11.9%, description 11.3%, argument
    11.1%, judgment 10.2%, rule 8.7%, verse 6.2%, comparison 6.0%; the rest are below 5%.
  - Referent dates moved 263 passages off their publication date and dropped 107.
  - One referent date exposed a metadata error: a governor's message about 1838 events in
    a volume dated 1831.
- **Stage 2:** 10,000 specs, with all 91 template × type cells filled for Stage 3a.

## 2026-12-16: Stage 3 built; 3c pilot

Plan: `stage3-plan.md`. 3a: 148 hand-written questions over all 91 cells
(`work/3a/examples.jsonl`); codebook `question-codebook.md`, prompt `71e65b973455`.

- **Conventions from 3a written into the codebook:** a particular letter, speech or named work
  may keep its date even when date was not sampled (7 of 17 undated performance specs did; 0 of
  26 answer-type specs); question vs. request is a guideline, not a rule; a sampled field may be
  dropped only if it contradicts the passage.
- **Pilot (chunk 0, 100 specs, all 91 cells + 9 no-metadata), run at medium and at low:**
  $0.48 and $0.49; 100% cache hits; ~80 output tokens per question. Projected ~$48 for all
  9,852 specs at medium. 99/100 pass the rule checks at each effort; the one failure (same spec
  in both) is a subject date equal to the voice year ("the 1882 congressional election").
- **First reading (30 medium questions):** questions are well formed and mostly state the
  metadata correctly, but run long (median 32 words vs. 19 in 3a; 8 of 100 over 45) and often
  enumerate the span's contents. Other things seen: a letter request retelling names and dates
  from the span; persona built literally from genre labels ("a writer … whose letters will later
  appear in a biographical memoir"); an "around 1847" date (jittered in Stage 2) placed before
  the 1850 events the question asks about. Only 3 of 100 questions are identical across efforts.
- **Next:** the user reviews 50 pilot specs blind (`stage3/review_questions.py`), which settles
  D4 and any codebook edits.
- **Review of 50 pilot specs (blind A/B, user, 2026-12-16):** no question rated bad. Medium:
  38 good, 12 minor; low: 32 good, 18 minor. 48 pairs differed; medium better 18, low better
  12, tie 18 (sign test p = 0.36).
  - **Position effect:** the question shown first (A) was preferred 21 to 9 (p = 0.04), and the
    effect was concentrated in the first 24 pairs (14–4; last 24: 7–5). By chance medium was A
    in only 18 of 48 pairs, which hid part of its advantage: when shown second, medium won 9
    and lost 0 decided pairs (p ≈ 0.015 under no effort effect). Read as: medium modestly
    better; same cost. Keep medium (D4).
  - **Notes (27)** are about style, not correctness: too long, or two questions where one
    would do (8); syntax or word order (5); an odd specific detail; restating the metadata
    under a dict header; imperative should open with its verb; quotation marks.
- **Rerun under the user's "Shape and length" edit** (prompt `ae591acd80d5`, medium, $0.51):
  two-part questions 33 → 24 of 95 non-reply questions; median length 31 → 28 words; over 36
  words 20 → 12. (3a: 8 two-part, median 19.) The codebook's own example (salmon alevin) is
  now followed exactly; the other two-part drafts mostly keep their second part (Lord's Supper
  "and why", Iô "and must either have been borrowed"). The remaining length is mostly detail
  copied from the span into noun phrases and relative clauses ("the would-be assassin … whose
  carbine burst in his hand"), which the two-part rule doesn't address. Prose headers with no
  sampled genre still sometimes invent one ("a church document", "a science book"); 2 of 12.
  Checks: 99/100 pass; the same 1882 false positive.
- **Second rerun** (prompt `5f6999abb1aa`: juror-rule example, "totally impossible to
  anticipate", a detail-omission example; $0.51). On the 92 non-reply specs that are not
  worked examples: two-part questions 31 → 25 → 21 across the three runs; median 31 → 28 →
  27.5 words. Against the previous run, 16 questions shortened by ≥5 words, 8 lengthened.
  The shortened ones are mostly real simplifications beyond the worked examples (dropped
  second parts: mineral "salt", flower-garden compartments; dropped details: the width of
  winrows, the arbitration conference's enforcement problem). One went too far: the British
  India agency rule lost "British India", leaving the jurisdiction unstated. The user's bar
  ("one more simplification beyond the worked examples") is met.
- **Chunk 1** (900 specs, prompt `5f6999abb1aa`, medium): $4.52 ($0.0050 per spec; 100% cache
  hits). 894 pass the checks. Problems: 3 refusals and 1 max_tokens on harmless political and
  historical passages (wheat costs, German railways, the Petersburg mine, "national
  character"; two of them ran 10k–16k output tokens), and 2 "unsampled date" hits that look like
  subject dates in law cases. All 6 get one resend. Median 27 words; 75 of 879 non-reply
  questions over 36 words; 144 two-part. Projection for chunks 2–6 (7,852 specs): ~$39.
  - **Opening phrases:** the most common question opening (header and persona lines
    excluded) is "How would a writer" at 2.8%, five times Stage 5's planned 0.5% cap. It comes
    from the source_attributed template itself (30% of specs), so the cap needs rethinking for
    template-mandated frames. 53 of 167 prose headers begin "Context: a book published", as the
    codebook asks when only a date is sampled.
- **Stage 3c complete (2026-12-16).** `work/3c/questions.jsonl`: 9,989 questions (9,841 model,
  148 hand-written). Cost $49.29 for all 3c batches, pilots included. 11 specs failed twice:
  2 refusals and 1 max_tokens on harmless passages, 1 sampled date not stated, and 7 "unsampled
  date" flags that are subject dates (the Land Act of 1881, the Civil Rights Act of 1866, the
  1884 collision regulations, an 1857 fair, an 1899 price list, the 1882 election) — the check's
  false positives; those questions look fine. Median 25 words (non-reply, after the frame);
  440 over 36; 1,454 of 9,729 two-part. Four-word opener cap dropped (user); top openers in
  `work/3c/report.md`: "Context: a book published" 4.6% as written; after the frame, "How would
  a writer" 1.9%, 6,919 distinct openers. Explainer for collaborators:
  `question-templates-explainer.md`.
- **Accepted despite the date check (user, 2026-12-16):** 7 questions whose only problem was a
  subject date (the six listed above, plus "the liquor law of February 27th, 1873"), recorded in
  `work/3c/accepted.jsonl` and included by `assemble` as `source: "3c-accepted"`.
  `questions.jsonl` now has 9,996 questions; 4 specs have none (2 refusals, 1 max_tokens, 1 sampled
  date not stated).
