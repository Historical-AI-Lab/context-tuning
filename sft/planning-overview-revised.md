## Overview of development process for SFT dataset

The design choices that matter most come first, then the stages, each marked **\[R\]** for rule-driven code or **\[M\]** for a model call.

### **Four principles**

1. **Key choices are sampled in code; the model only writes the wording.** Which metadata to show, how the date is phrased, framing template and tense should all be drawn from probability tables you write by hand. If an LLM chooses, it falls back on a few habits ("In the context of…"), and you can neither audit nor reweight what it did.  
2. **We have decided not to sweat small wording changes.** Changes like modernizing spelling (to-day, connexion, shew) are not actually disastrous for the end goal of this project. We will check to make sure teacher models don't entirely rewrite passages, but this kind of stylistic imperfection can be tolerated if it happens.   
3. **The loss is masked on the question; the passage is the target.** An anachronistic or slightly awkward question costs little. Contamination in the answer costs a lot. Spend frontier money and review effort on the answer side.
4. **Right now we're just producing a proof of concept.** At a later stage we'll explore refinements like contrastive sets (Appendix B): the same question asked with different metadata, each with its own answer. We can also think, later, about how to weight answer types. For now, we accept the natural distribution from tagging.

### **Pipeline**

#### **Stage 0: Volume gating and metadata hygiene \[R\]**

* **Dates.** Use first-publication date from your Open Library pipeline, not the edition date. Blank the date, or drop the volume, when the author died long before the publication date and no first-publication date resolves. An 1890 Austen reprint labeled 1890 teaches exactly the wrong dependency.  
* **Genre.** Your weak-supervision genre labels should carry a confidence score. Only state genre in the question above a threshold. Below it, genre can still steer which question type you pick, but don't assert it.  
* **Duplicates and caps.** Remove near-duplicates across reprints and anthologies with MinHash at the passage level. Cap pairs per volume (roughly 3–8, growing sublinearly with length) so encyclopedias and long periodical runs don't dominate.  
* **Stratified targets.** Set target proportions over genre × decade × audience now. The corpus skews late and toward periodicals and reference. If you want date steering to work across 1831–1930, upweight the early decades.

#### **Stage 1: Codebook and candidate passages \[R → M\]**

The general goal here is to select appropriate passages and then return, for each passage that could support questions, a list of question opportunities that would be answered by spans within the passage. These opportunities are defined in the first instance by the *answer types* they would ask a model to provide. For instance, questions may ask for a

* definition  
* description  
* classification scheme  
* comparison  
* causal explanation  
* short fact: a named entity, date, or price that could function as the answer to a question based on the passage. Only form short fact questions when the answer is a) important enough that a well-informed person in the period ought to have known the answer and b) possibly wrong for other historical contexts in the 1831-1930 period. E.g., “What is the capital of England?” is not a good question; it’s always London in our period. “Who was vice-president of the Friends' Relief Committee in Pittsburgh in 1873?” is also not a good question, it’s too obscure. But “Which nation governed Alsace in 1878?” is an important and meaningfully context-dependent question that could be answered by a short fact. Each short fact names a period_contrast: the answer at another time.  
* recommendation (e.g. what is the best way to treat dropsy)  
* judgement  
* argument  
* exhortation (P)  
* reply (to a provided line of verbatim dialogue) (P)  
* narration (P)  
* verse (P)
* letter (P)
* rule (proposed during discovery; to be regularized in 1c)

That is not an exhaustive list. Treat [discovery-codebook.md](discovery-codebook.md) (and the production codebook derived from it in 1c) as the bible for answer types; it documents some details not provided here. As well as an answer type, each opportunity will be associated with a span (of sentence numbers), an anchor (brief description of the implied response), and a few other fields defined in the codebook. Before actually gathering these opportunities from the full corpus, we will run a codebook discovery process to ensure we have a list of answer types that is full enough, and illustrated by realistic examples.

The answer types marked (P) above are *performance*s; questions will always be phrased as direct requests to produce a specified form (e.g. a quatrain, or a paragraph of narration), and the response will be created through back-translation. Other answer types are implicitly (A) *answers.* Questions will be phrased as inquiries and the response will be adjusted, through teacher distillation, so that it looks like an answer to the question. 

**1a. Codebook discovery \[M, frontier, run once\] — done (2026-12-11 to 2026-12-13)**

Details are in `stage0-1a-plan.md` and `labnotebook.md`; this is the summary.

* **Sample.** Stage 0 drew 1,985 passages (two per book from about 1,000 books, stratified by genre × decade, with about 5% deliberately drawn from windows that fail the rule filters), split into 20 mixed batches of 98–100. About 15% of each batch was sent *blind* (no list of types). We ran only batches 1–4 (396 passages), not the 2,000 planned.
* **Each batch.** Opus 5.5 at medium effort, through the Message Batches API, with structured output. The model proposed up to four opportunities per passage, each with `{answer_type, new, why_not_existing, anchor, span, context_span, standalone, period_contrast, question, fit}`, or an empty list with a `reject_reason`. Cost was about $0.75 per batch of 100, $3.83 in all.
* **Between batches.** No frontier reviewer was used. The user read every batch's report (`work/1a/inspect_batchNN.md`), hand-annotated 45 opportunities from batch 3, and edited the codebook directly. The codebook and the discovery instructions were merged into `discovery-codebook.md`, and its guidance was revised several times to remove advice with unintended consequences: too many weak short facts, description used as a catch-all, and forced variety of types in homogeneous passages. Batch 1 was rerun under the merged codebook.
* **Outcome.** No new type was admitted. "rule" (a binding law, regulation, or duty) recurred across many books and will be regularized in 1c. It was deliberately left unapproved during discovery because worked example E shows how a new type is proposed. Rare fixed-form performance types (liturgical text, prayer, epitaph) and one-offs (prediction, advertisement) were not admitted. Types proposed blind mostly mapped onto existing ones.
* **Stop.** The distribution of types was stable across batches, and only about 4% of passages came back empty, so discovery ended after four batches.

**1b. Passage preparation using rule filters on raw text \[R\]**

In an earlier stage of this process we contemplated building a "suitability" classifier to filter passages. It's not really necessary, because only a small fraction of passages lack opportunities.

* We can prepare passages for processing the same way we did in discovery: aiming for roughly 16-sentence chunks, or more if there are fewer words-per-sentence than usual. If a paragraph break is just 1-3 sentences before or after the 16-sentence boundary, adjust the cut to align with the paragraph break. Skip the first and last \~5% of each volume, as we did in discovery. 

* Strip headers and footers from the 2–3 lines at each page edge the window touches, using rules like "similarity to header/footer lines 2 pages in either direction," and "mostly caps." Test the thresholds. Skip this step if IDI's text already strips them.

* Reject passages on:  
  * digit density  
  * share of capitals  

Use the blank passages discovered during discovery to craft a cautious threshold.

* Split into sentences **once**. Every sentence index from here through Stage 4 refers to this numbering.

That will filter out perhaps 2% of definitely unsuitable passages, leaving us with 2-3% that still come back blank. Very acceptable error rate.

**1c. Develop production codebook. \[M\]**

The production codebook can be produced by editing the development codebook. Main changes

* We need to regularize the "rule" answer type. Something like "- **rule:** A law, regulation, or stricture that specifies the duties of an official or group, proscribes forbidden actions, or specifies conditions under which certain actions are allowed. Differs from 'recommendation' and 'procedure' in detailing formal requirements or duties. It may, for instance, mention penalties to be imposed in case of violation."
* Remove instructions that have allowed the discovery workers to invent new answer types. The "new" and "why_not_existing" fields will vanish. Example E will need to be rewritten.
* Add a required passage-level field, "referent_date", that defines *the date of the voice* that will be speaking in answers. Normally this is the first date of publication given by the input, but in some cases a work is clearly reprinted from an earlier period. Do not require this to be an integer; there may be cases where referent_date could vary depending on how questions are posed and a short prose explanation of that here would be okay.

**1d. Tagging \[M\]**

In an earlier stage of this plan we proposed to develop a "production tagger" that would use a 32B model. That's likely not necessary. We only need about 8,000 question-answer pairs right now, and that's small enough to achieve running (say) 4,000 passages (from 4,000 different volumes) through Opus 5.5 on "medium" effort.

* **Input:** genre, date, and other metadata, the sentence-numbered passage, and the codebook. The codebook will be long. Anthropic's prompt caching makes that cheap if the codebook sits at the start of the prompt.  
* **Output:** see the production codebook developed in step 1c for the format.
* **Subsequent filtering:** Discard all "description" opportunities tagged with a "partial" fit. Keep the "partial" opportunities for other answer types; our empirical survey suggests "partial" is often okay. Discard all passages where referent_date is before 1831 or after 1930.


#### **Stage 2: Question spec \[R, entirely\]**

This stage outputs a spec object, not text. Given a list of question opportunities associated with a volume, it samples opportunities, combines them with volume metadata, and proposes a question template for each sampled.

* **Selecting opportunities.** An earlier spec suggested developing a requested distribution of answer\_types. In reality, I think the distribution naturally produced by the tagging and filtering in 1d above will be fine. So sample opportunities randomly up to a cap of 10,000 (or however many we have, if fewer than 10k).

* **Fields to be included** when each opportunity is sent to the question-writing model later:
  * **Answer_type**
  * **the whole passage** that was originally tagged
  * **Selected answer span:** sentence indices
  * **The proposed question:** even though it needs to be rewritten
  * **Context_span** (sentence indices) for replies and **period_contrast** for short facts.
  * **Response mode.** Follows from type: *performance* (verbatim) or *answer* (reshaped).  
  * **Metadata subset to mention.** One independent coin-flip per field at conditional rates, capped at 3 fields (select randomly from the set selected if more than 3 are selected). Suggested rates:

| Field | Rate |
| ----- | ----- |
| Date | 0.75 |
| Genre | 0.4 (0.9 for performance types, since "write a stanza" implies the genre) |
| Occupation | 0.2 |
| Audience | 0.8 if juvenile, 0 otherwise |
| Nationality | 0.2 (0.3 for politics and travel) |
| Gender | 0.05 (in addition to some implicit leakage via gendered occupation labels) |

* Leave 5-10% with no explicit metadata, so the model keeps a sensible default mode. 
* **Date phrasing.** Sample the granularity: exact year, "around 1890" (jittered ±2–3 years), a decade, "early/middle/late nineteenth century / early twentieth century", using a small lookup table. Otherwise the model learns that only four-digit years mean anything.  
* **publication_date** & **referent_date:** Drawn from metadata, and provided even if date is not in the metadata subset to mention. 
* **Framing template.** Sample with weights as below. Framing is generally interrogatory for answer types, imperative for performance types. 
  * present tense, with metadata integrated in the question [weight 1]
  * context header separated from a past-tense question or imperative  [weight 2, or 0 for performance types]
  * context header separated from a present-tense question or imperative [weight 1]
  * persona ("You are a physician in Ohio in 1875\. A patient asks…") [weight 1, or 0 if there are fewer than 2 metadata items]
  * period-voiced (the question as someone at the time would ask it) [weight 1 if date is absent, 0 if present]  
  * source-attributed ("How would an 1872 medical encyclopedia…") [weight 2 if any metadata is present, 0 if there is no metadata]

#### **Stage 3: Writing the question \[M\]**

**3a. Manual construction of few-shot examples.** 

We have 6 template formats described in stage 2, and 16 distinct answer_types. Write code that randomly selects one spec object from stage 2 for each intersection of template and answer-type (producing 96 specs overall, or 91 since performance types are barred from one template) and passes these to the user who can manually write one or more questions appropriate for each intersection. Store all the questions tagged by template and answer_type, and also include a record of the metadata selected for inclusion in each case.

**3b. Construct the codebook needed in 3c.**

**3c. Actually writing the questions.**

* **Constraints in the prompt:**  A codebook should be written to describe this task, including the constraints described below. Start with provisos that are common to all answer types.
  * State only metadata provided in the spec. But characterizations of the author's perspective provided in the question proposed by tagging in 1d are also fair game. Sometimes for instance, "How might a Catholic controversialist have responded ..." is necessary in order to clarify the question. This does not mean that all metadata mentioned in the question are fair game. If the proposed question mentions date, but it's left out of the "selected metadata," leave it out of the question.
  * Even for period-voiced templates, use plain period phrasing over ornament.
  * Reveal gender implicitly through pronouns when possible; state "a man" or "a female writer" only if there are no natural opportunities to use a pronoun in the question, or in the persona template.
* **Special provisos**:
  * Use imperative format for performance types.
  * For "reply," the context span goes in the question.
* **Input.** All the fields selected in stage 2 go in.
* **Answer_type examples.** Randomly select 3 sample questions from all the questions 3a produced for this answer_type. Provide just the metadata that were specified, and the question.
* **Template examples.** Randomly select 3 sample questions from all the questions 3a produced for this template. Again, provide the metadata and the question. If the spec for which we're writing a question specifies no metadata, one of the six questions selected should be a no-metadata example. If one doesn't exist in the six selected, add an additional no-metadata example.
* **Model.** Let's try using Opus 5.5 at 'medium' and see how expensive it is. Pause after the first 1000 questions for a cost check.
* **Output:** A question comes out.

The first 100 or so questions produced should pass through manual approval (possibly with slight edits). As they are approved, they can be added to the few-shot examples constructed in 3a to increase diversity of the pool.

#### **Stage 4: Building the answer \[R routing; M edits\]**

* For each question opportunity, construct a package that is
  * the whole passage
  * the question built in stage 3
  * the text defined by the answer_span (text rather than sentence indices, and with sentence numbers stripped)

* Two separate prompts, for performance types and answer types. 
  * The performance prompt should ask the model to extract text verbatim with two categories of minor edits: removing any intrusive gobbledygook produced by page numbers or headers, and (in the case of verse) restoring line breaks.
  * The answer prompt should ask the model to minimally reconstruct the answer_span *as* an answer to the question defined. This may involve reconstructing the opening sentence so that it takes the question for granted, doesn't needlessly restate information specified in the question, and so on. Change the remainder of the span as little as possible except for removing intrusive gobbledygook and optionally truncating the last sentence once the answer is complete.

Code applies it, then checks the diff:

* Outside the opening sentence, the proposed answer should mostly be a subset of the language of the original answer_span. Tokens may be deleted, but no more than 5% of the tokens should be new.
* In performance types, except for added whitespace there should be no new tokens.

#### **Stage 5: Review \[R → detector → M judge → human calibration\]**

* **\[R\] Rule checks:**  
  * span is non-empty and the answer length fits the type  
  * years in the question match the spec  
  * no fields leaked that weren't sampled  
  * no proper nouns that appear only in the passage (a proxy for presupposition)  
  * boilerplate cap: no 4-gram opening phrase on more than \~0.5% of questions  
* **Contamination check with E2.** Score each reshaped answer against its source span with your E2 authenticity detector. If the reshaped version scores clearly less authentic, the teacher contaminated it. This beats asking an LLM judge, which is itself a reader of modern prose.  
* **\[M\] LLM judge.** Use a different model family from the generators. Ask separate binary questions:  
  * Can it be answered without seeing the passage?  
  * Does the response actually answer it?  
  * Does it stop once answered?  
  * Is the framing consistent with the metadata?  
  * Does the opening read as a reply?  
* **Calibration.** Hand-label about 400 pairs stratified by genre × response mode × template. Measure agreement per criterion and set thresholds. Your Rogan-Gladen machinery converts judge pass rates into estimated true rates. If an open model calibrates well, use it as a filter at scale. If not, run a frontier judge on samples to find which stage is failing, and fix that stage.

### **Appendix A.**

**The reshaper prompt (the one worth getting right)**

> You are a copy-editor preparing a passage from a book published in {year} so that it reads as a reply to the question below. You are not rewriting it.  
>  Select the **shortest contiguous run of sentences** that fully answers the question; stop as soon as it is answered. You may drop sentences inside that run that digress.  
>  Adjust the first selected sentence so it reads as a reply, keeping as much of its original wording as possible. Resolve pronouns or references that depend on omitted text ("this disorder" → "cholera"). 
>  Conversely, you may omit information provided in the question where it would be repetitive in the answer, or replace a noun with a pronoun where coreference is clear.
> You may also remove strings that interrupt the syntax if they look likely to be page headers or page numbers.
>  Change nothing else. Preserve spelling, hyphenation, punctuation, capitalization and diction exactly, including forms that look archaic or wrong to you. Do not correct, modernize or smooth.  
>  Return JSON only: {schema}.

The tagger and question-writer prompts are mostly their schemas plus the constraints listed in their stages.

### **Appendix B.**

**For the future: Contrastive sets \[R \+ embeddings \+ small M\]**

* **Mining from existing questions.** Embed the Stage 3 questions with the metadata stripped out, and cluster them. Where a cluster spans two or more decades, genres or audiences, a small model rewrites the near-duplicates as one shared question. Each source keeps its own metadata and answer. Result: "Is it proper for a woman to ride a bicycle?" × {1875 etiquette manual, 1898 conduct book, 1925 magazine}, with three different answers.  
* **Targeted mining.** Pick about 200 topics that changed over the period (electricity, evolution, germ theory, suffrage, temperance, dress, the telephone) and retrieve passages on each by decade.  
* **How much.** My guess is that 10–15% of the dataset in contrastive form does more for metadata sensitivity than the same volume of unpaired data. A pilot comparison (tuning with and without contrastive sets) would test that.  
* **Bonus.** These sets also give you a clean eval split.
