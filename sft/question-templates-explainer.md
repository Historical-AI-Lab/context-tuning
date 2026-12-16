# How the SFT questions are framed: an explainer with examples

This note explains how we write the questions in our supervised fine-tuning (SFT) data, and why we vary them so deliberately. It illustrates each of the sixteen answer types with one question written by hand, and those sixteen examples cover all six question templates.

## What the data is

Each training pair is a **question** and an **answer**. The answer is a span of real text from a book or periodical published between 1831 and 1930, lightly reshaped so that it reads as a reply. The question is newly written. Training is masked on the question: the model learns to produce the answer, not the question. So an awkward question costs little, while anything modern that creeps into an answer costs a lot.

The project's aim is to **situate** a model: when a question says it comes from an 1850s sermon, or a 1920s government report, the model should answer as that source would, not as a present-day assistant would. The question is where that situation is stated.

The pipeline so far:

1. **Passages.** 4,340 passages of about 16 sentences, one per volume, from a sample stratified by genre, decade and audience.
2. **Tagging.** A model read each passage and marked spans that could answer a question. Each span is labelled with an **answer type** (definition, judgment, verse, and so on) and comes with a rough draft question. That gave 12,003 usable spans.
3. **Specs.** Code, with no model involved, drew 10,000 of these and decided, for each one, *how its question would be framed*: which facts about the source to state, how to phrase the date, and which template to use.
4. **Questions.** We wrote 148 questions by hand, at least one for each template × answer type combination. A model then wrote the other ~9,850 from the specs, using the hand-written ones as examples.

## Why diversify the questions?

If every question in the data began "In 1872, …", the model would learn a narrow trick: answer in a period voice when a four-digit year appears in that position. Real users don't ask like that. They say "a Victorian doctor", "around 1890", "the late nineteenth century", or "You are a botanist writing in the 1830s". Sometimes they give no context at all. We want the model to learn the *dependency* (answers change with the date, the genre and the author's position) rather than one surface cue. So we vary every dimension of the question that could otherwise become a cue.

The variation is **sampled in code** from probability tables, not left to a model. A model left to vary its own phrasing falls back on a few habits ("In the context of …"), and we can neither audit nor reweight what it did. Sampled choices are recorded in each spec, so we can count them and change the rates later.

**1. Which facts about the source are stated.** For each question, code flips a coin for each metadata field the volume has. At most three are kept.

| Field | Chance of being stated |
|---|---|
| date | 75% |
| genre | 40% (90% for performance types, since "write a stanza" already implies poetry) |
| author's occupation | 20% |
| audience | 80% if the book was written for young readers; never otherwise |
| author's nationality | 20% (30% for politics and travel) |
| author's gender | 5% |

About 7.5% of questions state **nothing** about the source. That keeps a sensible default mode: without context, the model should still give a reasonable answer.

**2. How the date is phrased.** A year of 1887 might appear as "1887" (50% of the time), "around 1889" (10%; the year is shifted two or three years at random, so "around" means something), "the 1880s" (25%), or "the late nineteenth century" (15%). Otherwise the model would learn that only exact years carry meaning.

The stated date is the date of the **voice** that speaks in the answer. A Xenophon translation published in 1890 speaks with Xenophon's voice, not an 1890 one. Passages whose voice falls outside 1831–1930 were dropped.

**3. The framing template.** There are six templates:

| Template | What it looks like |
|---|---|
| integrated present | one present-tense question, with the facts worked into it |
| header, past | a context header, then a question in the past tense |
| header, present | a context header, then a question in the present tense |
| persona | "You are a …", built from the facts, then the question |
| period-voiced | the question as someone at the time might have asked it; never states the date |
| source-attributed | "How would an 1846 guide explain …?", "According to a 1904 report, …?" |

Headers themselves come in two styles, chosen at random for each spec. One is a line of prose beginning "Context:". The other is a bare list such as `{date: 1852}`, which code adds to the question. Using two styles keeps the model from learning that one exact string means "context follows".

**4. What kind of answer is wanted.** The answer types come from the passages, not from sampling. Eleven are **answers**: the span is reshaped slightly so that it reads as a reply. Five are **performances** (exhortation, reply, narration, verse, letter): the span is reproduced verbatim, and the question asks for a piece of writing ("Write a stanza …").

**5. How much the question gives away.** We keep questions short, and they don't preview every point of the answer. A question needs to *elicit* the span, not summarize it. "What is a newly hatched salmon alevin like?" is better than "…, and how well does it survive?", because a remark about survival comes naturally in a description of hatchlings. Leaving the details out also makes the model supply them from the period's knowledge instead of copying them from the prompt.

## Sixteen examples, one per answer type

Each entry gives the answer type, the template, and the facts the spec allowed the question to state ("none" means the question must say nothing about the source). Then come the hand-written question and an excerpt of the answer span. Line breaks in a question are shown as they appear to the model. The sixteen cover all six templates, both header styles, and one question with no facts stated.

### 1. Definition: header (past), list style
*Facts stated:* author's occupation = botanist; nationality = American. *Source:* An Introduction to the Study of Botany (1832).

> {author occupation: botanist, author nationality: American}
> What is a panicle, and how does it differ from a raceme?

*Answer span:* "A panicle bears its flowers in a loose, irregularly divided raceme, or cluster, but differs from it in the subdivisions of its foot stalks."

The date wasn't sampled, so the list header gives none. The second clause is kept because a definition of a panicle is naturally given by contrast with a raceme.

### 2. Description: persona
*Facts stated:* date = the 1830s; audience = young readers. *Source:* The Vegetable World (1833).

> You are writing a book about plants for young people in the 1830s.
> Describe the cedar of Lebanon and the qualities of its wood.

*Answer span (excerpt):* "It is a beautiful evergreen, possessing leaves something like those of the rosemary, and distils a kind of gum, to which various qualities are attributed…"

Description asks what a person, place or thing *is like*: "Describe …" or "What was … like?"

### 3. Classification scheme: period-voiced, with no facts stated
*Facts stated:* none. *Source:* The History of Ancient Philosophy (1838).

> How did Plato divide virtue in the Protagoras and the Republic, apart from the usual four cardinal virtues?

*Answer span (excerpt):* "…such as that in the Protagoras into five parts, where piety is added to the usual four virtues, or that in the Republic, where two otherwise unnoticed virtues, nobleness of sentiment and magnanimity, are placed by Plato along side of temperance and valour."

With no date, genre or author stated, the question still has to make sense on its own. Naming real works and people is fine.

### 4. Comparison: header (past), prose style
*Facts stated:* date = 1915. *Source:* The Ductless Glandular Diseases (1915).

> Context: A book published in 1915.
> How were the oxygen requirements of severe diabetics thought to differ from those of normal individuals?

*Answer span (excerpt):* "Now as concerns the oxygen requirements, this in severe cases of diabetes is undoubtedly increased…"

When only a date is stated, the prose header names a generic source ("a book"), never a genre that wasn't sampled. The past tense ("were … thought") is what the past-header template asks for.

### 5. Causal explanation: source-attributed
*Facts stated:* date = 1846; genre = guide. *Source:* a companion to a glossary of Gothic architecture (1846).

> How would a guide published in 1846 explain the adoption of the arch-buttress of two arches set one above the other?

*Answer span (excerpt):* "This design was apparently adopted by the architect to support the weight of the lofty and heavy tower on the four tall arches which separate the nave, choir, and transepts…"

### 6. Procedure: header (present), list style
*Facts stated:* date = 1852. *Source:* Examinations of Drugs, Medicines, Chemicals, &c. (1852).

> {date: 1852}
> How can powdered orpiment be tested for excess white arsenic or adulteration with ochre or brick-dust?

*Answer span:* "When orpiment contains an excess of white arsenic, this may be determined by extracting it with boiling water, in which pure orpiment is nearly insoluble. Orpiment in powder is often adulterated with yellow ochre or brick-dust, which may be easily determined, as orpiment entirely sublimes on the application of heat…"

### 7. Short fact: header (past), list style
*Facts stated:* genre = diary. *Source:* An Occasional Diary (1924).

> {genre: diary}
> In 1923, which nation was widely regarded as having taken the position of world leadership?

*Answer span:* "Beyond question, the United States has swung into the position of world leadership."

A short fact is only asked when the answer would have been different at another time. Here the tagger recorded Great Britain as the answer at another time. That contrast is never put in the question. Short facts may anchor the fact in time ("In 1923") even when the date wasn't sampled, because the answer depends on it.

### 8. Recommendation: source-attributed
*Facts stated:* date = the 1860s. *Source:* The Horse, in the Stable and the Field (1869).

> How would a writer of the 1860s recommend treating a horse's chronic stomach cough?

*Answer span (excerpt):* "…the only plan of proceeding likely to be attended with success, is to look for the cause of the irritation, and remove it. Sometimes this will be found in a hot stable…"

A decade stays a decade: "the 1860s" is never sharpened to "1869".

### 9. Judgment: header (present), prose style
*Facts stated:* date = the 1860s. *Source:* Pennsylvania State Reports (1866).

> Context: a legal opinion from the 1860s.
> Is it lawful to run street railway cars on Sundays in Pennsylvania?

*Answer span:* "I am fully persuaded and do hold: 1st. That running Sunday cars is worldly employment in violation of the Act of 22d of April 1794… 2d. That it is not authorized by the charter of the incorporation defendant, and is ultra vires."

The present tense invites the answer in the voice of its own moment: the judge ruling, not a historian reporting the ruling.

### 10. Argument: persona
*Facts stated:* date = 1877; genre = lectures. *Source:* A Lecture on the Winds, Ocean Currents and Tides (1877).

> You are a lecturer, delivering a lecture on winds and ocean currents in 1877. Why do you reject Dr. Carpenter's theory that Antarctic cold drives ocean circulation?

*Answer span (excerpt):* "Dr. Carpenter's theory… may be very good as a theory; but that it is not the cause of the existing circulation is rendered evident by the clearly-established fact that the surface of the ocean flows northwards…"

The persona may include the occasion ("delivering a lecture on winds and ocean currents"), because that comes from the passage, not from unsampled facts about the book.

### 11. Rule: header (present), list style
*Facts stated:* date = 1839. *Source:* Catalogue of the Library of the Portland Athenæum (1839).

> {date: 1839}
> What is the penalty for violating the library regulations of the Portland Athenæum?

*Answer span (excerpt):* "…every person violating any of the rules and regulations thus prescribed…"

A rule is a law, regulation or duty that is formally binding. A recommendation is only advice.

### 12. Exhortation: header (present), prose style, as a question
*Facts stated:* date = around 1873; genre = sermons. *Source:* Sermons on National Subjects (1875).

> Context: a sermon published around 1873.
> May the children of light sometimes have reasons to do works of darkness?

*Answer span:* "Plenty of people will tell you so, and try to deceive you with vain words… to prove that sin is not sin, and that the children of light may do the works of darkness. But do not believe them, says St. Paul. They are deceivers, and their words are vain."

Performance types are usually asked as requests ("Exhort …"). This example shows that the boundary is a guideline: the question the preacher is answering also draws out the exhortation. "Around 1873" (for an 1875 book) shows the jittered "around" phrasing.

### 13. Reply: integrated present
*Facts stated:* date = 1832; genre = tales. *Source:* Woodstock (1832).

> In a historical novel of 1832, an old knight asks his daughter, "What of thy uncle Everard?" His daughter replies "Nay, sir. God knows I would rather be silent for ever, than speak what might, as you would take it, add to your present distemperature." The knight exclaims "Distemperature!" How might he continue?

*Answer span:* "Oh, thou art a sweet-lipped physician, and wouldst, I warrant me, drop nought but sweet balm, and honey, and oil, on my distemperature—if that is the phrase for an old man's aliment, when he is wellnigh heart-broken.—Once more, what of thy uncle Everard?"

For reply, the question sets the scene in a clause or two and quotes the lines being answered verbatim. The answer is the next speech.

### 14. Narration: header (present), prose style
*Facts stated:* date = 1836; genre = travelogue. *Source:* A Year in Spain (1836).

> Context: a passage from a travelogue published in 1836.
> Recount the end of a supper shared with Spanish companions at a country inn, and their leave-taking for the night.

*Answer span (excerpt):* "Having eaten of the eggs, the stew, and the bacon, and found all excellent, we amused ourselves a while with the olives, and in circulating the borracho. Presently after our companions asked if we should take chocolate in the morning…"

### 15. Verse: persona
*Facts stated:* date = 1878; genre = poetry. *Source:* Sunshine (1878), a book of devotional verse.

> You are writing a devotional hymn in 1878.
> Write a stanza praying to Christ as the soul's Restorer.

*Answer span:* "My soul's Restorer, let me learn / In Thy deep love to live and rest! / Let me the precious thing discern / Of which I am indeed possessed…"

The request names the form ("a stanza") and the subject, and nothing more. The model has to supply the hymn's diction itself.

### 16. Letter: period-voiced
*Facts stated:* genre = legislative journal (not stated in the question). *Source:* Journal of the Senate of the State of Vermont (1839).

> Write a brief message from a state governor in 1839 transmitting the annual militia return to the House of Representatives.

*Answer span:* "To the House of Representatives: I herewith transmit to the House of Representatives the annual return of the Adjutant and Inspector General of the condition of the Vermont Militia. S. H. JENISON. Executive Chamber, October 21, 1839."

This shows a deliberate exception. Date wasn't sampled, yet the question says "1839". When a request asks for **one particular document or occasion** (a dated letter, a speech at a known event, a named poem), its date is part of identifying it, like the writer's name. Answer-type questions never state an unsampled date about their source.

## Rules that hold across all templates

- **State the sampled facts and nothing else about the source.** A field may be left out only if it plainly contradicts the passage. Example 16 leaves out "legislative journal", in favour of naming the document itself.
- **Dates:**
  - a sampled date keeps its precision;
  - an unsampled date never describes the source;
  - dates that belong to the subject ("when he visited it in 1503") are fine;
  - so are the exceptions above: a time anchor for a short fact, and the date of a particular document.
- **Don't presuppose the passage.** Real people, places and works can be named. Don't refer to things only the passage introduces ("the commissioners", "the second method").
- **Fiction:** answer-type questions about fiction must generalize beyond the plot. Performance requests may name the characters, as in example 13, because they supply the scene.
- **Gender** is stated through pronouns where possible, not with "a woman writer".
