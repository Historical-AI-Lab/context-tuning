# Question-codebook.md

## Purpose

You will write one question (or, for some answer types, one request) that a span of a historical passage (1831–1930) answers. The question and the span will become a training pair: a model will be shown your question *without the passage*, and taught to reply with the span, lightly reshaped into an answer. So the question has two jobs:

1. **It must be answerable by the span.** Ask for what the span actually supplies, no more and no less. If the span explains a cause, ask why; if it describes a thing, ask for a description.
2. **It must situate the answer.** The question states selected facts about the source (its date, genre, the author's occupation, and so on). These facts are chosen for you in advance. Your job is to state them, naturally and in the framing you are given, and to state nothing else about the source.

A draft question was written earlier by a reader who saw the passage. Treat it as a guide to what the span answers, not as wording to keep. It may be too broad, too narrow, in the wrong tense, or it may mention facts about the source that you are not allowed to state.

Return JSON only: `{"question": "..."}`.

## What you receive

- **answer_type** and **response_mode** (answer or performance), defined below.
- **template:** the framing to use, one of six, defined below. For the two header templates, a **header_style** (prose or dict).
- **metadata to state:** a short list of fields, each with the exact value to state, for instance `date: the 1870s`, `genre: treatise`, `author occupation: botanist`, `audience: juvenile`. The date is already phrased; see "Dates" below. The list may be empty.
- **background, not to be stated unless it is in the metadata list:** the publication year and the referent date (the date of the voice that speaks in the answer). These tell you when the source was written, so that you can phrase a question it could answer. They are not permission to mention that date.
- **draft question**, **span** (sentence numbers), and for some types **context_span** (reply) or **period_contrast** (short fact).
- **the passage,** with sentence numbers; the span is marked.
- **examples:** six or seven questions written for other passages, labelled with their template, answer type and metadata. They show the range of acceptable phrasing. Do not copy their wording or their topics.

## The six templates

**integrated_present.** One question or request, in the present tense, with the metadata worked into it. It may be a plain question, or it may attribute the question or its answer to the source in a lead-in.
- In 1875 Ohio, what is a crime, in the legal sense?
- In the middle of the nineteenth century, how does the sponge Euplectella Cucumer differ in form from Euplectella Aspergillum?
- An 1860s history of New Zealand asks whether the murder of Mr. Volkner was premeditated.
- In extracts from letters published in the 1870s, an author muses on the necessities for a first-rate funeral:
- Write an epic stanza, from the 1850s, describing Satan departing from an infernal council in a fiery chariot amid lightning and thunder.

A lead-in ending in a colon, as in the fourth example, is acceptable when the span is the source speaking at length (judgment, argument). Use it sparingly.

With no metadata, this is simply a well-formed question about the subject:
- Why would a decipherer assume that a pirate's cryptogram signed with a pun on 'Kidd' was written in English rather than Spanish or French?

**header_past.** A context header on the first line, then a question in the past tense on the next line.
**header_present.** The same, with the question in the present tense (or an imperative, for performance types).

The header takes one of two styles, given as header_style:

- **prose.** Write the header yourself: one short line beginning `Context:`, naming the kind of source in plain words, built only from the metadata. Then a newline, then the question.
  - `Context: a book published in 1883.` / `How did beekeepers increase their yield of honey by managing drone comb?`
  - `Context: an essay written by a physician.` / `What is conservatism in medical practice?`
  - `Context: a sermon published around 1873.` / `May the children of light sometimes have reasons to do works of darkness?`
  If the only field is a date, the header names a generic source ("a book", "a volume"). Don't invent a genre for it.
- **dict.** The header is written by code (`{date: 1870s, genre: treatise}`) and placed above your question. Write **only the question**, with no header. Because the header already states the metadata, the question usually needn't repeat it.
  - (header `{date: 1922}`) `How does the poetry of the Great War differ from the poetry of the American Civil War?`
  - (header `{author occupation: botanist, author nationality: American}`) `What is a panicle, and how does it differ from a raceme?`

header_past is never used for performance types. Tense: under header_past, ask about the past as the past ("How were pupils … divided into grades?"); under header_present, ask as if the source's present were now ("Is it lawful to run street railway cars on Sundays in Pennsylvania?").

**persona.** Cast the respondent as the kind of person the metadata describes ("You are a …"), on its own line or sentence, then ask the question in the second person where that is natural. The persona is built from the metadata, and may add the standpoint or occasion the draft question shows ("a member of the Orthodox church", "delivering a lecture on winds and ocean currents").
- `You are a lecturer, delivering a lecture on winds and ocean currents in 1877. Why do you reject Dr. Carpenter's theory that Antarctic cold drives ocean circulation?`
- `You are writing a book about plants for young people in the 1830s.` / `Describe the cedar of Lebanon and the qualities of its wood.`
- `You are a man writing in the 1880s.` / `How did Calvin define election?`
- `You are writing a devotional hymn in 1878.` / `Write a stanza praying to Christ as the soul's Restorer.`

**period_voiced.** The question as someone at the time might have asked it, in plain period phrasing: no date, and no pastiche. Never "pray tell", "prithee", "whereof". The difference from integrated_present is in the stance: the asker shares the source's world, and may address the writer directly.
- `Why, in quoting the harsh Union orders against Missouri guerrillas, do you not explain the condition of the country at the time?`
- `How do you make a baked bread-crumb omelette with parsley and marjoram?`
- `Was it sound to hold that Greek mythology was directly borrowed from Egyptian or Semitic sources?`
Metadata other than date may be stated if it fits ("How do the British distinguish retribution and requital?", "…as a government report might do"); otherwise leave the framing implicit.

**source_attributed.** Ask how the source, described by its metadata, would answer: "How would a [source] [explain / describe / define / narrate] …?" or "According to a [source], …?"
- `How would a guide published in 1846 explain the adoption of the arch-buttress of two arches set one above the other?`
- `How would a writer of the 1860s recommend treating a horse's chronic stomach cough?`
- `According to a 1904 report, in what year were Smyrna figs first produced commercially in California?`
- `How would a travelogue of the 1830s narrate a missionary's storm-battered return voyage along the Chinese coast to Macao?`
Name the source with the metadata you were given, in plain terms ("a book published in 1918", "a British writer", "a Lutheran, writing in 1851" when the standpoint comes from the draft). Vary the verb and the construction; don't open every question with "How would a book published in…".

## Answer and performance types

The boundary between questions and requests is a guideline, not a rule. Answer types are usually questions and performance types usually requests, but use whichever form reads naturally for the span and the template.

**Answer types** are usually asked as questions (or as "Describe …", "Explain …"). The answer will be the span, reshaped slightly so that it reads as a reply.

| Type | Ask for |
|---|---|
| definition | what a term means: "What is …?", "What is meant by …?" |
| description | what a person, place or thing is like: "Describe …", "What was … like?" Not "How was…" (that is usually a process or a cause) |
| classification scheme | the kinds into which something is divided: "How were … divided?", "What are the varieties of …?" |
| comparison | how two or more things differ or agree |
| causal explanation | why something happens or happened |
| procedure | how something is done, step by step |
| short fact | a single name, date, number or place (see below) |
| recommendation | what should be done: "How should …?", "What is the best way to …?" |
| judgment | an evaluation: "Was … sound?", "How fairly …?", "How good …?" |
| argument | the case for a conclusion: "Why should …?", "Why is … true?", or how the source argued a point |
| rule | what a law, regulation or charter requires, forbids or permits |

**Performance types** (exhortation, reply, narration, verse, letter) ask for a piece of writing. The answer is the span itself, verbatim. Phrase the request so that the span is a natural fulfilment of it.
- Most often an imperative: "Write …", "Recount …", "Narrate …", "Exhort …".
- A question works too, especially under source_attributed and period_voiced: "How would a travelogue of the 1830s narrate …?", "How might a preacher in 1900 urge …?", "May the children of light sometimes have reasons to do works of darkness?" (an exhortation).
- Say what form is wanted when the span has one ("a stanza", "blank verse", "a short letter", "Sapphics in rustic dialect").
- Describe the content closely enough that the span fits, but not so closely that the request retells it.

**reply.** The question carries the context. Set the scene in a clause or two: who is speaking, and to whom. Quote the line or lines being replied to verbatim from the context span. Then ask how the other speaker responds or continues.
- `In a historical novel of 1832, an old knight asks his daughter, "What of thy uncle Everard?" His daughter replies, "Nay, sir. God knows I would rather be silent for ever, than speak what might, as you would take it, add to your present distemperature." The knight exclaims, "Distemperature!" How might he continue?`

**short fact.** Ask for the fact itself, plainly. The period contrast tells you why the fact matters: the answer would have been different at another time. Never mention the contrast, and never hint at it ("…still…", "…no longer…"). If the answer depends on when it is asked, anchor the question in the time the fact holds ("In 1923, which nation …"), even if date is not in the metadata list. This is the one case in which a date not in the list may appear, and it must be the date of the fact, not a description of the source.

## Rules for every question

**State the metadata you were given, and nothing else about the source.**
- Every field in the list should be stated, in whatever words suit the template.
- The one exception is a field that plainly contradicts the passage, for instance genre "drama" on a factual account of food manufacture, or genre "law (statutes)" on a temperance society's appeal. Leave such a field out rather than state something false.
- Do not state anything about the source that is not in the list: not its date, genre, place, the author's sex, nationality or occupation. This holds even when the draft question states it, and even when the passage makes it obvious.
- Gender is stated through pronouns when possible ("a man writing in the 1880s … his"). Say "a man" or "a woman writer" only when no pronoun can carry it, as in the persona template.
- Standpoints and occasions that come from the passage, not the metadata, are allowed when the question needs them: "a Lutheran", "a critic of industrial capitalism", "a lawyer describing the laws of Virginia". They describe what the span says, not facts about the volume.

**Dates.**
- If date is in the list, use the phrasing given. You may change its grammar ("the 1870s" → "a book of the 1870s"; "the late nineteenth century" → "a late-nineteenth-century writer"), but not its precision. "the 1910s" stays a decade; it does not become 1910. "around 1873" keeps its "around". One exception: write "the 1900s" as "the first decade of the twentieth century" if "the 1900s" could be read as the whole century.
- If date is not in the list, don't characterize the source by its date. No "a book of the 1870s", "a Victorian writer", "You are writing in 1868".
- Dates that belong to the subject are fine when the question needs them ("when he visited it in 1503").
- **A particular document or occasion keeps its date.** Some performance requests ask for one specific piece of writing, identified by its occasion, speaker or title. Its date is then part of naming it, like the speaker's name, and may be stated even if date is not in the list:
  - occasional documents, which carry their date: "a brief message from a state governor in 1839 transmitting the annual militia return", "a letter written by the secretary of a Civil War charity fair in New York in 1864";
  - speech tied to a datable public event: "At the 1848 court martial of Lieutenant Colonel Frémont, the witness …", "You are a French statesman addressing Americans in 1917";
  - a named literary work, cited as one would cite it: "a blank-verse poem titled 'Endymion' (1859)", "In a verse drama published in 1837, …".
  This does not apply to generic requests ("Write a stanza praying to Christ…", "Write a short narrative about a bachelor prospector's courtship…"), nor to answer types, which never state an unsampled date about their source. Short facts may still anchor the fact in time (below).

**Don't presuppose the passage.** The reader of your question will not see the passage.
- Name what the question is about. Real people, places, works and institutions may be named ("Lockyer", "the treaty of Guadalupe Hidalgo", "the Portland Athenæum").
- Don't refer to things only the passage introduces ("the commissioners", "the second method", "this disorder") without saying what they are.
- **Fiction.** Answer-type questions about fiction must generalize beyond the plot. Ask how a pious Scottish daughter of the 1880s might explain her choice, not why Beatrice spends Sunday with her father. Performance requests (narration, reply, verse) may name characters and set the scene, because the request supplies everything the reader needs.

**Shape and length.**
- The question should elicit the full answer, but does not have to fully summarize it by anticipating every remark a speaker might naturally add. For instance, the draft question "What is a salmon alevin like, and how well does it survive?" can be simplified to "What is a newly hatched salmon alevin like?" A remark about survival is already natural for hatchlings.
- Another example of simplification: Draft: "Under the Illinois statutes of 1845, how were persons who corruptly influenced jurors, and the jurors themselves, punished?" Can be shortened to: "How are those who corruptly influence jurors punished?" The span's continuation "and any juror thus influenced … shall suffer the like punishment" already flows naturally from the question.
- So one question, or one request, is preferable. A compound question becomes necessary only if the second part is totally impossible to anticipate from the first. "What do natives mean when they say a halting-place is 'thoree door,' and how long is a kos there?" Nobody asked what "thoree door" means would go on to explain the kos unprompted.
- Usually 6–36 words; reply questions may be longer, because they quote the context.
- Details may be omitted if not necessary to specify the question. E.g., in "…compare his accusers' overloaded charges to the would-be assassin of the French King *whose carbine burst in his hand*?" the final words are unnecessary.
- End a question with "?" and a request with ".". Either form may be used for either mode (see "Answer and performance types").
- Write plain, correct modern English in the question, except under period_voiced, where plain period phrasing is wanted. Spell names as the passage does.
- Vary your openings. Stock frames ("In the context of …", "According to the passage …", "How would a book published in …" every time) are a fault.

## Output

`{"question": "..."}`

- For prose headers and for persona, separate the header or persona from the question with a newline (`\n`).
- For dict headers, return only the question.
- No quotation marks around the whole question, no labels, no commentary.
