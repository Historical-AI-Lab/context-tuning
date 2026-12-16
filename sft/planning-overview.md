## Overview of development process for SFT dataset

The design choices that matter most come first, then the stages, each marked **\[R\]** for rule-driven code or **\[M\]** for a model call.

### **Four principles**

1. **Sample every choice in code; the model only writes the wording.** Question type, which metadata to show, how the date is phrased, framing template and tense should all be drawn from probability tables you write by hand. If an LLM chooses, it falls back on a few habits ("In the context of…"), and you can neither audit nor reweight what it did. This makes nearly all of your item 2 rule logic.  
2. **Where the output should be source text, the model returns pointers and edits, not prose.** The reshaper returns sentence indices, a rewritten opening and a short list of substitutions, and code assembles the answer. "Alter as little as possible" is then guaranteed by the structure, not left to an instruction. Teacher models do ignore that instruction, mostly by modernizing spelling (to-day, connexion, shew).  
3. **The main threat to your goal is the model learning topic → era instead of metadata → register.** If every bicycle question comes from the 1890s, the date string adds nothing and the model will ignore it. Contrastive sets fix this (Stage 5): the same question asked with different metadata, each with its own answer.  
4. **The loss is masked on the question; the passage is the target.** An anachronistic or slightly awkward question costs little. Contamination in the answer costs a lot. Spend frontier money and review effort on the answer side.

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
* short fact (a place, person, thing, or date that answers the question). Ideally we would only form noun phrase questions when the answer is a) clearly right for the historical context and b) possibly wrong for other historical contexts. E.g., “What is the capital of England?” is not a good question; it’s always London in our period. “Who was the best king of England?” is also not a good noun-phrase question, it’s always open to debate. Better framed as judgment or argument. But “Which nation governs Alsace?” is a meaningfully context-dependent question that could be answered by a noun phrase.  
* recommendation (e.g. what is the best way to treat dropsy)  
* judgement  
* argument  
* exhortation (P)  
* reply (to a provided line of verbatim dialogue) (P)  
* narration (P)  
* or verse (P)

That is not an exhaustive list. Treat the [initial-codebook.md](http://initial-codebook.md) as the bible for answer types; it documents some details not provided here. As well as an answer type, each opportunity will be associated with a span (of sentence numbers), an anchor (brief description of the implied response), and a couple other tags explained in 1f. Before actually gathering these opportunities from the full corpus, we will run a codebook discovery process to ensure we have a list of answer types that is full enough, and illustrated by realistic examples.

The answer types marked (P) above are *performance*s; questions will always be phrased as direct requests to produce a specified form (e.g. a quatrain, or a paragraph of narration), and the response will be created through back-translation. Other answer types are implicitly (A) *answers.* Questions will be phrased as inquiries and the response will be adjusted, through teacher distillation, so that it looks like an answer tot he question. 

**1a. Codebook discovery \[M, frontier, run once\]**

* **Sample.** About 2,000 passages from about 1,000 books, stratified by genre × decade. Oversample rare and odd genres, and include about 5% of passages the suitability filter rejected. Shuffle so every batch of about 100 is mixed.  
* **Each batch.** The frontier model sees the approved moves with their definitions, and proposes opportunities: `{answer_type, new, span, question, primary/oblique, fit, why_not_existing}`. See 1f for explanations of these fields. Show about 15% of each batch *no* list (the blind control).  
* **Between batches.** A frontier reviewer clusters the new proposals and drafts codebook entries for the strongest: definition, inclusion and exclusion criteria, two examples, response mode (*performance* or *answer*) and compatible forms. Human user approves them. In the first couple of batches, the user may also want to inspect all proposed opportunities to make sure they are sufficiently rigorous. There’s some danger, e.g., of generating “noun phrase” opportunities indiscriminately. Keep every raw proposal with its book ID. A term earns its place by recurring across distinct books, not by surviving one review.  
* **Admission rules.** Terms are answer \*types\* only. Topic-specific terms are rejected. Performance moves need a stated reason, and you approve that list yourself.  
* **Stop** when newly approved terms per batch levels off. In later rounds, switch to purposive sampling: pull more passages from the genres still generating the most proposals.

**1b. Re-code and build the gold set \[M, frontier\]**

* Re-run all the discovery passages against the final codebook, using the production schema below. Early batches may have been coded against a thinner list.  
* This produces three things:  
  * the gold set for validating the production tagger  
  * answer-type frequencies by genre and decade, which give you starting values for the Stage 2 P(move \| genre, affordances) tables  
  * a sample for measuring how well your own labels agree with the model's

**1c. Rule filters on raw text \[R\]**

* Segment at paragraph boundaries into coarse windows of 1–6 paragraphs (80–600 words). Skip the first and last \~5% of each volume.  
* Reject on:  
  * digit density  
  * share of short lines (exempt verse by genre)  
  * share of capitals  
  * dictionary-hit rate (on raw OCR; its job is to drop passages too damaged to fix)

**1d. Suitability classifier on raw text \[M, encoder\]**

* A DeBERTa or ModernBERT classifier predicts "has at least one question opportunity". Train it on the 1b labels plus 32B-tagger labels (see 1g), using the *raw* text of those passages, since raw text is what it will see in production.  
* Sample survivors to your stratified targets, at about 2–3× final need to allow for attrition downstream.

**1e. Cleanup and segmentation \[R, plus ByT5 where needed\]**

* Over-extract each survivor with about one paragraph of padding on each side, keeping page boundaries attached.  
* Strip headers and footers from the 2–3 lines at each page edge the window touches, using the rule cascade and then the RoBERTa detector for what's left. Skip this step if IDI's text already strips them.  
* Rejoin paragraphs split across page breaks, and remove line-end hyphens.  
* Run ByT5 only on passages below a cleanliness threshold, on overlapping chunks, keeping the centre of each.  
* Split into sentences **once**. Every sentence index from here through Stage 4 refers to this numbering. Trim the padding at paragraph boundaries.

**1f. Tagging \[M\]**

* **Input:** genre, date, and other metadata, the sentence-numbered passage, and the codebook. The codebook will be long. vLLM's prefix caching makes that cheap if the codebook sits at the start of the prompt.  
* **Passage-level fields:**  
  * `reject_reason`: only when there are no instances  
  * `referent_date`: if it differs from the publication date  
  * `keywords` (3–6) and `gist` (one line)  
  * `content_flags`: each with a span, so a pair inherits a flag only if its span overlaps the flagged text. Tag, don't filter.  
* **Instance-level fields**, as a list of 0-4 items:  
  json

```json
{"answer_type": "classification scheme", "span": [8, 9], "anchor": "forms of cultivated cabbage", "standalone": "yes"}
```

* `anchor`: a few words naming what the span answers. Stage 3 builds the question from it, and Stage 5 clusters on it. It isn't a full question, so wording choices stay with code and Stage 3\. Note that for the "short fact" answer type the anchor is typically the intended answer to the question, verbatim.  
* `standalone`: `yes` / `needs resolution` / `no`. This replaces the old passage-level `self_contained_from`. Performance moves require `yes`, because their answers are verbatim. Answer moves accept `needs resolution`, since the reshaper can fix pronouns and references.  
* `context_span`: for moves whose prompt contains source text. For **reply**, this points to the earlier speech or speeches.  
* **Not returned by the model:** response mode. Code looks it up from the codebook. Code also post-checks each move against its compatible forms, and drops overlapping instances of the same move.

**1g. Production tagger \[M, open\]**

* **Model:** a 32B-class open model with JSON-constrained decoding and the codebook in the prompt.  
* **Validation against the gold set, per move:**  
  * precision and recall of the move label  
  * span agreement, measured as sentence-level overlap (IoU), between the tagger's span and the gold span  
  * agreement on `standalone`, which matters most for performance moves  
* **If it falls short:** have the frontier model label 5–10k more passages and LoRA-tune the 32B on them. The task is narrow and the schema fixed, so fine-tuning should close most of the gap. If only a few moves are failing, add targeted examples for those moves to the training set rather than retraining across the board.  
* 

#### **Stage 2: Question spec \[R, entirely\]**

This stage outputs a spec object, not text. Given a list of question opportunities associated with a volume, it samples opportunities, combines them with volume metadata, and proposes a question template for each sampled.

* **Selecting opportunities.** The human user should write a requested distribution of answer\_types. In sampling from a volume, adjust the distribution so it contains only the types actually present in the volume, then randomly select an answer\_type and a question\_opportunity of that type.  
* **Response mode.** Follows from type: *performance* (verbatim) or *answer* (reshaped).  
* **Metadata subset.** One independent coin-flip per field at conditional rates, capped at 3 fields. Suggested rates:

| Field | Rate |
| ----- | ----- |
| Date | 0.8 |
| Genre | 0.4 (0.9 for performance types, since "write a sermon" names the genre) |
| Occupation | 0.15, raised to 0.5 when occupation and genre go together (clergyman \+ religion) |
| Audience | 0.8 if juvenile, about 0 otherwise |
| Nationality | 0.1 (0.3 for politics and travel) |
| Gender | 0.05 (0.3 for woman question and manners) |

* 

   Leave about 10% with no explicit metadata, so the model keeps a sensible default mode.  
* **Date phrasing.** Sample the granularity: exact year, "around 1890" (jittered ±2–3 years), a decade, "late nineteenth century", event-anchored ("shortly after the Civil War"), or regime-anchored ("late-Victorian England"), using a small lookup table. Otherwise the model learns that only four-digit years mean anything.  
* **Writer's date vs. content date.** The date in the prompt refers to when the writer was writing, unless the type is historical fact. Then use `referent_date` and make the framing say so.  
* **Framing template.** Sample with weights conditioned on type:  
  * present tense, context implicit except the date  
  * past tense, explicit historical framing  
  * context header separated from a present-tense question  
  * persona ("You are a physician in Ohio in 1875\. A patient asks…")  
  * period-voiced (the question as someone at the time would ask it)  
  * source-attributed ("How would an 1872 medical encyclopedia…")  
  * imperative performance ("Write a poem about…")  
  * for the modern-framed templates, a register setting: terse and search-like, or a full sentence  
* **Generalizing vs. attributing.** "Was bicycling fit for ladies in the 1890s?" treats one conduct-book author as the decade's consensus. That's fine for steering, but keep a solid share of attributed framings so the model doesn't learn that each era speaks with one voice.

#### **Stage 3: Writing the question \[M\]**

* **Input and output.** Passage, gist and spec go in. A question plus the answering span (start and end sentence indices) come out.  
* **Constraints in the prompt:**  
  * A knowledgeable writer of that time and genre could answer it *without seeing this passage*. No presupposing names or details found only in the passage ("Why did Dr. Hale prefer calomel?").  
  * State only the metadata in the spec.  
  * Prefer the shortest span that answers.  
  * Even for period-voiced templates, use plain period phrasing over ornament. Your list of LLM pastiche tells is directly useful as negative instructions here.  
* **Fighting boilerplate.** Rotate 3–4 few-shot examples per template, drawn at random from a hand-written pool of about 20 per template.  
* **Model.** A 30–70B open model (Qwen3-32B or Llama-3.3-70B class, or whatever is current). Sample 2–3 candidates and pick one using the Stage 6 rule checks, rather than relying on a single try.

#### **Stage 4: Building the answer \[R routing; M edits\]**

* **Performance types \[R\].** Extract verbatim, extended to complete units: a whole poem or whole stanzas, a letter from salutation to close or to a paragraph break, a dialogue to a natural pause. No model call.  
* **Answer types \[M → R\].** The model returns an edit script, given the question and the sentence-numbered passage plus some preceding context so pronouns resolve:

json

```json
{"start": 7, "end": 9, "drop": [8],
 "opening": "The treatment which has proved most successful is…",
 "replace": [{"sent": 9, "old": "this disorder", "new": "cholera"}]}
```

Code applies it, then checks the diff:

* outside the opening sentence, at most \~5% of tokens change  
* replacements are limited to resolving references and fixing connectives  
* the opening overlaps the original first sentence substantially (looser threshold)  
* no spelling modernization, checked against a period-spelling list, with \-ise/-ize sensitive to nationality

On a violation, retry once, then drop the pair.

* **OCR.** Fix it upstream with your ByT5 pipeline, not here. A teacher "correcting" OCR drifts toward modern spelling.  
* **Model.** This is the step that needs the most taste.  
  * Pilot about 2–3k with a frontier model and review them.  
  * Then either run the frontier model at scale through a batch API, or LoRA-tune a 32B open model on the approved edit scripts and run it on your own compute.  
  * Batch is affordable because outputs are tiny under the edit-script design, so cost is mostly input tokens.  
  * The LoRA route is attractive because the task is narrow and fully specified. Check it against the frontier model on held-out passages with the judge before relying on it.

#### **Stage 5: Contrastive sets \[R \+ embeddings \+ small M\]**

* **Mining from existing questions.** Embed the Stage 3 questions with the metadata stripped out, and cluster them. Where a cluster spans two or more decades, genres or audiences, a small model rewrites the near-duplicates as one shared question. Each source keeps its own metadata and answer. Result: "Is it proper for a woman to ride a bicycle?" × {1875 etiquette manual, 1898 conduct book, 1925 magazine}, with three different answers.  
* **Targeted mining.** Pick about 200 topics that changed over the period (electricity, evolution, germ theory, suffrage, temperance, dress, the telephone) and retrieve passages on each by decade.  
* **How much.** My guess is that 10–15% of the dataset in contrastive form does more for metadata sensitivity than the same volume of unpaired data. The pilot comparison below tests that.  
* **Bonus.** These sets also give you a clean eval split.

#### **Stage 6: Review \[R → detector → M judge → human calibration\]**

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

### **The reshaper prompt (the one worth getting right)**

> You are a copy-editor preparing a passage from a book published in {year} so that it reads as a reply to the question below. You are not rewriting it.  
>  Select the **shortest contiguous run of sentences** that fully answers the question; stop as soon as it is answered. You may drop sentences inside that run that digress.  
>  Adjust the first selected sentence so it reads as a reply, keeping as much of its original wording as possible. Resolve pronouns or references that depend on omitted text ("this disorder" → "cholera").  
>  Change nothing else. Preserve spelling, hyphenation, punctuation, capitalization and diction exactly, including forms that look archaic or wrong to you. Do not correct, modernize or smooth.  
>  Return JSON only: {schema}.

The tagger and question-writer prompts are mostly their schemas plus the constraints listed in their stages.

### **Model team**

| Stage | Rules | Model |
| ----- | ----- | ----- |
| 0 Gating, metadata | All | none |
| 1 Selection, tagging | Heuristic filters | 14–32B open (or a distilled encoder classifier for suitability) |
| 2 Question spec | All | none |
| 3 Question writing | Candidate selection | 30–70B open, 2–3 samples |
| 4 Answer | Routing, verbatim extraction, applying and checking edits | Frontier pilot → frontier batch or LoRA-tuned 32B |
| 5 Contrastive sets | Clustering logic | Any embedder \+ small open model |
| 6 Review | Rule checks | E2 detector; judge (frontier on samples, open at scale if it calibrates); human labels |

### **Sequencing**

1. Build Stages 0–2 and write the probability table by hand.  
2. Run about 2k pairs end to end, with a frontier model on Stages 3 and 4, and review them yourself.  
3. **Test steerability before scaling.** Fine-tune on 5–10k pairs. Generate from held-out prompts with varied metadata. Score outputs with E1 (requested vs. predicted date) and a genre classifier (requested vs. predicted genre). Compare three conditions: the base model with metadata in the prompt; the tuned model without contrastive sets; the tuned model with them. This tells you whether the pipeline moves the metric you care about, and whether Stage 5 pays for itself. E1 is already validated, so the eval is nearly free.  
4. Scale up. Re-run step 3 whenever you change a probability table.

One small point: whatever delimiter you use between question and answer in fine-tuning becomes the inference interface. Pick it deliberately, or vary it a little.