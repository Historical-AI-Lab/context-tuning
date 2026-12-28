# Plan: converting the naturalistic SFT dataset into the structured one

Draft by the assistant, 2026-12-27, for the user to edit. The companion prompt is
`codebook.md`. Open questions are collected in §6. Nothing has been built yet.

## 1. What the conversion is

The source is `sft-experiments/data/instances.parquet`: 9,847 pairs (8,324 train, 1,469
eval, 54 Chronologic holds). Each row has the naturalistic question (`question_v1`, which
already includes the treatise→"book" edits), the answer, and the full metadata
"genotype" for its volume.

The structured dataset has exactly the same rows and **exactly the same answers**. Only
the question changes, and it changes in two ways:

1. **A model writes a metadata-free core question.** One call per pair. The model
   deletes whatever the naturalistic question says about the *source* (date, genre,
   audience, author gender, occupation, nationality, and source descriptions such as "a
   handbook of the 1910s" or "You are a lecturer in 1901"), repairs the syntax, and
   otherwise changes as little as possible. It also reports any field the question
   cannot shed (`question_hardcodes`) and a few flags.
2. **Code builds the Context preface.** Code samples which genotype fields to express,
   with the rates in the master plan, and forces in any hardcoded field. The model never
   sees which fields will be expressed.

That split matters. Because the core question is written without knowing the context,
code can pair it with *any* context later: correct, empty, or deliberately wrong (for
discrimination), or with held-out cells stripped (for model G). One model pass serves
every variant. It is the same principle as the naturalistic pipeline: code samples the
key choices, and the model only writes wording.

The final record looks like this:

    Context:
    Date: 1877
    Genre: lectures

    Question:
    Why should Dr. Carpenter's theory, that Antarctic cold drives ocean circulation, be rejected?

    Answer:
    Dr. Carpenter's theory... may be very good as a theory; but ...

## 2. Why this is mostly a deletion task

I read samples across all 16 answer types and 6 templates. Most conversions are short
deletions:

| Naturalistic template | Count | What the conversion does |
|---|---:|---|
| source_attributed | 3,012 | Turn "How would an 1846 guide explain X?" into a direct question or imperative about X. The most rewriting. |
| header_past | 2,066 | Drop the header. Sometimes adjust the historicizing tense ("how were X thought to…"). |
| integrated_present | 1,856 | Cut the metadata phrase ("In a history written in the 1860s, …") and repair syntax. |
| header_present | 1,577 | Drop the header. Usually nothing else. |
| persona | 714 | Remove "You are a [metadata] in [date]". Keep any role that belongs to the scene ("an ailing father writing to his son"). Second person often becomes impersonal. |
| period_voiced | 622 | Usually unchanged. Occasionally "in your lectures" and the like must go. |

So I expect a cheaper model than the Opus 5.5 used for question writing to do this well.
The pilot (§4) compares Sonnet 5.6 with Opus 5.5 rather than assuming.

The hard cases are not the templates but a few recurring situations, and these are what
the codebook's worked examples cover:

- **Performance types** (verse, letter, reply, exhortation, narration): the form named
  in the request can imply a genre.
- **Time anchors in short facts**, and dates that identify one particular document.
- **Gendered pronouns** for the speaker ("How might he put it?"), which leak author
  gender.
- **Source descriptions that also carry the topic** ("a handbook on ancient pottery"):
  the genre must go, but the topic must stay.
- **Words that look like metadata but describe the subject** ("American forests", "the
  American liturgy"): these must stay.
- **Standpoints** ("a Boston Unitarian", "a Catholic controversialist"): these are not
  fields, and the master plan's worked example keeps them.

## 3. Pipeline

Like `sft/`, each step is marked [R] for code and [M] for a model call.

**Step 1. Build inputs [R].** For each pair: `spec_id`, `question_v1`, `answer_type`,
`response_mode`, the first ~300 characters of the answer, and the naturalistic
`mentioned_v1` dict (what the old question was allowed to state). Giving the model the
mentions tells it exactly which strings to hunt for. The answer excerpt lets it check
that the core question still elicits the same answer. It does not get the passage. The
answer is frozen, so the passage adds nothing.

**Step 2. Pilot [M].** About 150 pairs, stratified by template × answer type, with
extra performance types and short facts. Run with both models. The user reviews the
output (I'd produce a side-by-side markdown report, as in Stage 3), edits the codebook,
and we rerun if needed. Approved pilot outputs can join the worked examples.

**Step 3. Production [M].** All 9,847 rows through the Message Batches API, with the
codebook cached at the head of the prompt and structured output. This costs a small
fraction of Stage 3, because inputs and outputs are short and there is no passage.

**Step 4. Rule checks [R].** Flag a core question if:
- it contains a year within ±5 of `voice_year`, or any year in `mentioned_v1`, that is
  not covered by a recorded hardcode;
- it contains a genre word from the genre vocabulary, the `occupation_display` string,
  or the `nationality_demonym`, without a matching hardcode (subject uses like "American
  forests" will set this off; the model's `subject_terms_kept` field lets the check
  ignore them);
- it starts "You are" or contains "your" while the original persona was metadata-only;
- it contains he/she/his/her/man/woman where the original used them for the author;
- it adds too much new wording: more than ~25% of its content tokens are absent from
  `question_v1`, or it is longer than the original.

Flagged items get a second pass with the failure named, then go to manual review if
they still fail.

**Step 5. Assemble [R].** Sample fields per the master plan (10% empty, then date .85,
genre .85, audience .6, gender .6, over fields present in the genotype), force in
hardcodes, and render the Context block. Field values come from fixed lookup tables
(§5), never from the model. Write the following:
- `structured_instances.parquet`: every column of `instances.parquet`, plus
  `question_core`, `question_hardcodes`, `terminus_post_quem`, `flags`,
  `expressed_fields`, `question_structured`, and the seed;
- the metadataless twin (same rows, same order, empty `Context:`);
- the model-G variant, with the date and genre of held-out cells removed and any row
  dropped whose hardcode is a held-out field (and the shortfall counted, as the master
  plan asks).

**Step 6. Review [human].** The user reads a stratified sample of about 100 pairs, as
was done for the first 100 questions of Stage 3. Then come the lab-notebook entries.

## 4. Pilot design

- 150 rows, about 10 per answer type, every template represented. Oversample
  source_attributed, persona and the performance types. Include ~10 eval-split rows so
  that eval items are exercised.
- Both models, same prompt. Report per model: the rule-check failure rate, hardcode
  rate by answer type, the token-novelty distribution, and a side-by-side for every row
  where the two models disagree.
- Decision: use the cheaper model unless its review failure rate is noticeably worse.

## 5. Field values in the Context preface (from the genotype, by code)

| Field | Source column | Values | Known for |
|---|---|---|---|
| Date | `voice_year` | four-digit year | 100% |
| Genre | `genre_display`, gated | see Q3 | ~75% |
| Audience | `juvenile` | adult / juvenile | 100% (542 juvenile) |
| Author gender | `gender` | male / female | 69% |

A mock-up of the master plan's sampling, run on the 9,793 non-hold rows with the rates
above and treating genre as known where `genre_assertable`, excluding none/tie/rump
treatise:

| Fields expressed | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Share of questions | 11.1% | 11.1% | 31.5% | 34.5% | 11.9% |

The share of questions expressing each field would be: date 76%, genre 57%, audience
54%, gender 37%. Only about 290 questions would express "juvenile". That is thin for
the audience field, and it might justify a higher inclusion rate when the value is
juvenile (Q8).

## 6. Questions for the user

**Q1. Short-fact time anchors: strip or hardcode?** The master plan treats "In 1891,
which government controlled Alsace?" as a date hardcode. But "Which government controls
Alsace?" is perfectly intelligible once the Context says `Date: 1891`. Short facts are
the most date-sensitive items in the set, and hardcoding them removes them from date
discrimination. *My recommendation:* strip an anchor that is the voice's own present
(within a couple of years of `voice_year`), and put the question in the present tense.
Keep an anchor that is clearly a past date, as subject matter rather than a hardcode.
Record a hardcode only when the question is unintelligible without the date. The draft
codebook follows this recommendation, so this example diverges from the master plan.

*User decision:* You're right; this is a good call. I will edit the master plan.

**Q2. Nationality and occupation hardcodes in the preface.** The master plan says a
hardcoded nationality "should also always be included explicitly in the metadata
prefix". But the structured SFT uses only four fields, and nationality isn't one of
them. Should hardcoded nationality or occupation become a fifth or sixth line in those
rare rows, or only be recorded (for RQ3 eval) while the prefix stays four-field? *My
recommendation:* record it, but don't express it in SFT training. Then nationality and
occupation remain truly unsupervised for RQ3. The cost is that a few questions (the
Boston Unitarian) imply a nationality the preface never states, which seems harmless.

*User decision:* Yes, exactly. This was my intention in the master plan. I will revise to make it clearer: do record that nationality as a hardcode. But don't express it in the ordinary SFT dataset. Nationality and occupation will only be added when we spin up a version of the eval set for testing RQ3.

**Q3. Genre strings.** Should the preface use the 53 fine-grained `genre_display` values
as written ("government (report)", "politics (race and slavery)"), a cleaned-up
rendering ("government report"), or only the top-level `genre_top`? The master plan's
example uses "scientific or medical treatise". Related questions:
- **STM treatise assertability.** 577 of the 782 STM-treatise pairs have
  `genre_assertable = False` under the old confidence gate. But the STM label now comes
  from hand-audited LC classes. Should STM treatises count as known genre regardless? I
  think yes. Otherwise only about 200 STM questions could ever say "scientific or
  medical treatise".
- **Non-assertable genres elsewhere** (religion 271, law 193, politics 131, government
  90, periodical 62): keep the gate, so these have no genre in their genotype?

*User decision:* Let's use a cleaned-up rendering of the 53 fine-grained genre_display values. I should check the phrases, but you can create them. I'll edit the master plan to use one of the 53 display values we create. The top-level categories are often too broad. 

I asked the assistant to do some deeper sleuthing about this "non-assertable" field, which wasn't familiar to me. What emerged was this set of recommendations:

What I'd suggest for Q3
- STM treatise: count all of them as known genre.
- Rump treatise and miscellany: leave them with no stated genre.
- Law, religion and politics from the LC class, government from author, periodical from serial status: either keep the gate, or have a model or person audit the roughly 300 volumes by title, as was done for treatise. The gate costs about 740 pairs that could otherwise state a genre. [*User preference:* Can I ask you to audit them, making reasonable calls on the basis of both metadata and answer text, and asking me only about a small set of truly difficult cases?]

If we discover cases where a book is miscategorized, we should follow through and change its position in the grid. That will mean rewriting files and may mean that our naturalistic SFT dataset drifts out of alignment, but that's a relatively slight cost. We are still early in this experiment.

**Q4. Genre hardcodes for performance types.** My draft rule: the model reports the form
the question names (stanza, hymn, letter, sermon, speech, dialogue reply…). It is a
genre hardcode **only when** that form implies the genotype genre: "Write a stanza" in a
poetry volume is hardcoded, but a stanza quoted in a history is not, because `Genre:
history` plus "Write a stanza" is coherent. Is that the right test? The practical
consequence: poetry, hymns and letters-genre volumes become mostly hardcoded, and
replies in fiction stay unhardcoded (dialogue occurs in drama, biography, law reports).
Do you want replies hardcoded to fiction?

*User decision:* The rule you've proposed is good. I don't want replied hardcoded to fiction; they could occur in drama, for instance.

**Q5. Hardcodes versus the 10% empty-context draw.** If a question hardcodes genre and
the empty-context draw comes up, does the hardcode override the empty draw (as it
overrides dropout), or does the row stay empty (as in the metadataless twin)? *My
recommendation:* hardcodes override dropout but not the empty draw, so that empty
contexts are drawn uniformly.

*User decision:* Agreed. This too, I'll specify in the in master plan.

**Q6. Tense.** Naturalistic header_past questions are deliberately past-tense ("How were
the oxygen requirements of severe diabetics thought to differ…?"). That phrasing
historicizes, and it reads oddly under a Context that places the respondent *in* 1915.
*My recommendation:* recast historicizing past ("was thought", "did a writer argue") as
the voice's own present tense. Keep the past tense for events that were already past
for the voice (Rosecrans at Chickamauga). This is the one place the conversion is more
than deletion. The alternative is to preserve tense exactly.

*User decision:* Agreed.

**Q7. "How would a [standpoint] argue…" versus imperative.** The master plan keeps "How
would a Boston Unitarian argue for…" to signal argument rather than judgment. An
imperative ("Argue for the necessity of the war against secession.") signals the same
form without any persona. My draft keeps standpoints when the original has one, and
otherwise prefers imperatives or direct questions for source_attributed items, without
inventing a standpoint. OK?

*User decision:* Agreed.

**Q8. Thin audience field.** Do you want a higher inclusion rate when audience is
juvenile? With p = .6, about 290 training questions say "juvenile".

*User decision:* I worry that higher inclusion rate for one value would create a bias and handicap models on eval. I have raised the overall inclusion rate for `audience` to 0.85, so we get more examples without the bias.

**Q9. Terminus post quem.** Many questions mention datable events (Chickamauga, 1863),
which puts a floor under plausible dates. I've added an optional `terminus_post_quem`
output so that the date-discrimination evals can avoid wrong dates that are trivially
anachronistic, or measure them separately. Keep it or drop it? It costs nothing extra
in the call.

*User decision:* That is a very, very nice catch. Yes, let's add that field, and plan to use it in the discrimination eval. I'll mention it in the plan.

**Q10. The persona "you".** When a persona carries a role from the scene ("You are an
ailing father writing to your son, a painter"), my draft keeps the second person. When
it carries only metadata ("You are writing a history for young readers in 1883"), it
goes. Does it bother you that some structured questions remain second-person?

*User decision:* No, that seems okay. We have to iron out a lot of variation in order to extract context, but the *goal* of the exercise is not to iron out rhetorical variation. If some remains that's more than fine.

*Additional user queries*: Note a couple of queries I've written into the codebook in square brackets. E.g., [*User query: should we add "as well as `nationality` with the value `United States` (or whatever our standard phrase for the US is). Mentioning governor of Vermont does imply the nationality of the speaker.*]
