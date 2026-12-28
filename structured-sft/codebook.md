# Codebook: extracting context from naturalistic SFT questions

*Draft by the assistant, 2026-12-27, revised the same day to follow the user's decisions in
`plan.md` §6 (Q1–Q10). This text becomes the cached head of the prompt.*

---

## Your task

You are editing questions from a fine-tuning dataset. Each item pairs a question with an
answer, and the answer is a passage of real text published between 1831 and 1930. The
answers are fixed: you never see or change them beyond the short excerpt provided for
reference.

In the original dataset, each question states facts about the **source** of its answer:
when it was written, in what genre, for whom, and by what kind of author. These facts
are woven into the prose ("How would an 1846 guide explain…", "You are a lecturer in
1901…", "Context: a sermon published around 1873.").

We are building a structured version of the dataset. There, those facts will appear in a
separate preface written by code, like this:

    Context:
    Date: 1874
    Genre: scientific or medical treatise
    Audience: adult
    Author gender: male
    Author nationality: British
    Author occupation: physician

    Question:
    What are the principal causes of this disease?

You write only the **core question**: the original question with every statement about
the source removed. The code will later pair your core question with many different
prefaces: the correct facts, some of them, none, or deliberately wrong ones. So the core
question must read naturally under **any** preface, including an empty one. It must not
assume any particular date, genre, audience, or author. (Most prefaces carry only some of
these six lines, and some versions of the data leave out nationality and occupation
altogether. Remove all six dimensions from the question anyway.)

## What to remove

Remove every statement about the source of the answer. That means the work, its author,
or its intended reader, along these six dimensions:

| Dimension | Examples of what to remove |
|---|---|
| date of the source | "in 1882", "of the 1860s", "around 1873", "in the late nineteenth century", "written in", "published in" |
| genre / kind of source | "a guide", "a book of tales", "a sermon", "a government report", "a naturalist's book", "in a history", "a collection of model letters", "a note to a ballad", "Context: a book…" |
| audience | "for young readers", "a story for children", "a manual for teachers of young children" |
| author gender | "a man writing on…", "a female writer", and pronouns that refer to the author or speaker of the answer (see below) |
| author occupation | "a barrister and genealogist", "a Sanskrit scholar", "a minister", "a lecturer" |
| author nationality | "an American writer", "a British novelist" |

Also remove:
- any header line ("Context: …", or a `{date: …, genre: …}` list);
- persona framing that only restates the facts above ("You are writing a history for
  young readers in 1883.");
- second-person references to the source ("in your lectures", "in your view"), when
  they exist only because of the persona.

You are given `mentioned`, the facts the original question was allowed to state. Use it
as a checklist: each listed value should be gone from the core question, unless it is a
hardcode (below). Facts can also appear in the question without being listed. Remove
those too.

## What to keep

**Keep everything that describes the subject rather than the source.** This is the most
common error to avoid:
- "Why does one **American** forest run chiefly to maple…": the forest is American; the
  author's nationality is not being stated. Keep.
- "What rubric does the **American** liturgy attach…": keep.
- "Mr John Sinclair, who was made Bishop of Brechin **in 1563**": a date in the subject.
  Keep.
- "How did British ordnance makers modify the .303 bullet": keep.

**Keep the topic carried inside a source description.** "How would a handbook of the
1910s on ancient pottery describe bucchero ware?" loses "a handbook of the 1910s", but
"ancient pottery" stays if the question needs it to be clear: "Describe the so-called
bucchero ware of ancient pottery and how it was made."

**Keep standpoints.** Religious, political, philosophical or partisan positions are not
among the six dimensions: "a Boston Unitarian", "a Catholic controversialist", "those who
held that Christ's human nature was gradually united with the divine", "the
vegetarians". Keep them when the question needs them to make sense or to call for an
argument from a position.

**Keep roles in the scene.** Who speaks, to whom, on what occasion: "an ailing father
writing to his son, a painter", "addressing prisoners", "standing before his assembled
warriors". These come from the passage, not the metadata. Keep them. But if a role is
merely an occupation label for the author ("a minister" who is the author), remove it
and keep the occasion ("addressing prisoners").

**Keep the scene and quotations in performance requests.** For replies, keep the
quoted lines verbatim and the clause or two that sets the scene. Character names stay.

## How to edit

1. **Delete and repair; do not paraphrase.** Change as few words as possible. Keep the
   original vocabulary, word order, and level of detail. Do not add details, and do not
   make the question longer or more informative than the original. Most core questions
   come out shorter than the originals.
2. **Turn attributions into direct requests.** "How would a [source] explain X?" becomes
   "Why X?", "How does X…?", or "Explain X." Use the form that fits the answer type:
   - causal explanation → "Why…?";
   - description → "Describe…" or "What is … like?";
   - argument → "Argue that…", "Make the case that…", or "Why should…?", keeping any
     standpoint the original names;
   - judgment → a yes/no or evaluative question ("Is it lawful…?", "How should one
     judge…?");
   - recommendation / procedure → "How should one…?" or "How can…?";
   - performance types (verse, letter, narration, exhortation, reply) → an imperative
     ("Write…", "Recount…", "Urge…"), or keep the original "How might…" form if it still
     works without the source phrase.
3. **Tense.** Write the question in the present tense of the voice that
   answers, as though asked of a writer at the time. Change *historicizing* past tense
   ("How were the oxygen requirements … thought to differ…", "How did a man in a fit of
   laughter look…") to present ("How do the oxygen requirements … differ…", "How does a
   man in a fit of laughter look…"). Keep the past tense for events that were already
   past when the answer was written (a battle, a reign, a biography's early years).
4. **No pronouns for the author or speaker.** If the original says "How might he put
   it?" and "he" is the author or the voice of the answer, rewrite without the pronoun
   ("How might this be put?") or use an imperative ("Urge them…"). Pronouns for
   *characters* in a scene (the knight's daughter, "his assembled warriors") are fine.
   A letter-writer or speaker whom the scene itself names ("an ailing father") is a
   character too. Keep the role and any pronouns that refer to it, because the work's
   author may be someone else, such as a memoirist.
5. **The question must still elicit the same answer.** Read the answer excerpt. If
   removing the source makes the question ambiguous (which war? which country?), restore
   the minimum subject detail ("the war against Southern secession"). Do not restore the
   source.
6. **Persona.** If the persona contains only the six dimensions, delete it and ask the
   question directly. If it carries a role in the scene, you may keep the second person
   ("You are an ailing father writing to your son, a painter."), with the metadata
   removed. Some second-person phrasing will remain, and that is fine. The goal is to
   remove the context, not to smooth out rhetorical variety: keep the original's manner
   wherever removal doesn't require a change.

## Hardcodes

Sometimes a fact about the source can't be removed, because the question would become
unintelligible or would no longer ask for the same kind of answer. Leave it in, and
report it in `question_hardcodes`. Hardcodes should be **rare**. A question that merely
*suggests* a genre (a legal question suggests law) is not hardcoded. The test:

> Would some different value of this field, stated in the preface, flatly contradict the
> core question?

Cases:

- **Date that identifies one particular document or occasion.** "Write the brief message
  from the governor of Vermont, in 1839, transmitting the annual militia return…" The
  year names the document, as a title would. Keep it, and hardcode `date` with that
  year. A governor of Vermont, or a state governor addressing a House of
  Representatives, also implies an American author, so hardcode `nationality: American`
  too (see example I).
- **Short-fact time anchors.** If the anchor is the writer's own present
  ("In 1923, which nation was widely regarded as having taken the position of world
  leadership?", answer published 1924), delete it and use the present tense ("Which
  nation is widely regarded as having taken the position of world leadership?"). The
  preface will carry the date. Keep an anchor that is clearly in the writer's past, as
  subject matter (not a hardcode). Hardcode only if no wording without the year is
  intelligible.
- **Form that names the genre.** Report in `form_named` any form the request names:
  stanza, poem, hymn, song, letter, note, sermon, speech, lecture, dialogue, prayer.
  Don't decide genre hardcoding yourself. Code compares `form_named` with the volume's
  genre: "Write a stanza" in a poetry volume is hardcoded, while a stanza quoted in a
  history is not. Report a dialogue or reply as `dialogue`. It implies no genre (replies
  occur in drama as well as fiction), so code never hardcodes a genre from it.
- **Nationality or occupation inseparable from a standpoint.** "How would a Boston
  Unitarian argue…" keeps "Boston", which implies an American author. Hardcode
  `nationality: American`. Use the plain demonym (American, British, French, German…)
  for nationality, and a plain occupation noun (minister, physician) for occupation.
  These two hardcodes are recorded for evaluation and do not go into the ordinary
  preface, but always record them.
- **Audience inseparable from the request.** "Explain to a child why…" is hardcoded
  `audience: juvenile`, and so is a requested form addressed to children ("Write a
  nursery lullaby…", "a nursery rhyme"). But a source "for young readers" is removed,
  not hardcoded.

Every hardcode records the field, the value, and the words in the core question that
carry it.

## Terminus post quem

If the core question names a datable event, person or document that fixes the
**earliest** year a writer could ask or answer it, give that year in
`terminus_post_quem`. Examples: Chickamauga → 1863; "Maximilian's order of April 1867"
→ 1867. Use null when nothing in the question dates it. This is a floor, not a guess at
the true date. Give it only when you are confident. A century or other broad period
("sixteenth-century Englishmen") sets no terminus.

## Flags

Set `flags` (a list, usually empty) for:
- `"cannot_extract"`: no wording without the source fact works, and it isn't a hardcode
  type listed above. Return your best core question anyway.
- `"answer_mismatch"`: the original question and the answer excerpt don't fit each
  other, so editing can't help.
- `"subject_ambiguous"`: you had to restore subject detail to keep the question clear.

## Output

Return JSON only:

```json
{
  "question_core": "string",
  "removed": ["each phrase you deleted, verbatim from the original"],
  "subject_terms_kept": ["words that look like metadata but describe the subject, e.g. 'American forest'"],
  "form_named": "stanza | hymn | poem | song | letter | note | sermon | speech | lecture | dialogue | prayer | null",
  "question_hardcodes": [{"field": "date|genre|audience|gender|nationality|occupation", "value": "string", "evidence": "words in question_core"}],
  "terminus_post_quem": null,
  "flags": []
}
```

---

## Worked examples

Each example gives the input fields, then the output. `mentioned` is what the original
question was allowed to state. Answers are excerpted.

### A. Header, past tense: drop the header, recast the historicizing tense
*answer_type:* comparison · *template:* header_past · *mentioned:* {date: 1915}

> Context: A book published in 1915.
> How were the oxygen requirements of severe diabetics thought to differ from those of normal individuals?

*Answer:* "Now as concerns the oxygen requirements, this in severe cases of diabetes is
undoubtedly increased…"

```json
{"question_core": "How do the oxygen requirements of severe diabetics differ from those of normal individuals?",
 "removed": ["Context: A book published in 1915.", "were … thought to"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### B. Source-attributed causal explanation: attribution becomes a direct "why"
*answer_type:* causal explanation · *template:* source_attributed · *mentioned:* {date: 1844}

> How would a report of 1844 explain the cracking and disintegration of bituminous coal from Crouch & Snead's mines in Henrico county, Virginia, after exposure to the air?

```json
{"question_core": "Why does bituminous coal from Crouch & Snead's mines in Henrico county, Virginia, crack and disintegrate after exposure to the air?",
 "removed": ["How would a report of 1844 explain"],
 "subject_terms_kept": ["Henrico county, Virginia"], "form_named": null,
 "question_hardcodes": [], "terminus_post_quem": null, "flags": []}
```

"Virginia" names the mine's location, not the author's nationality.

### C. Occupation folded into the source: drop the occupation, keep the topic
*answer_type:* description · *template:* source_attributed · *mentioned:* {date: 1882}

> How would a naturalist's book of 1882 describe the burrow that a muskrat digs in the bank of a stream?

```json
{"question_core": "Describe the burrow that a muskrat digs in the bank of a stream.",
 "removed": ["How would a naturalist's book of 1882 describe"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### D. Source description carrying the topic
*answer_type:* description · *template:* source_attributed · *mentioned:* {date: the 1910s}

> How would a handbook of the 1910s on ancient pottery describe the so-called bucchero ware and how it was made?

```json
{"question_core": "Describe the so-called bucchero ware of ancient pottery and how it was made.",
 "removed": ["How would a handbook of the 1910s on", "describe"],
 "subject_terms_kept": ["ancient pottery"], "form_named": null,
 "question_hardcodes": [], "terminus_post_quem": null, "flags": []}
```

### E. Persona with an argument: second person becomes impersonal
*answer_type:* argument · *template:* persona · *mentioned:* {date: 1877, genre: lectures}

> You are a lecturer, delivering a lecture on winds and ocean currents in 1877. Why do you reject Dr. Carpenter's theory that Antarctic cold drives ocean circulation?

```json
{"question_core": "Why should Dr. Carpenter's theory, that Antarctic cold drives ocean circulation, be rejected?",
 "removed": ["You are a lecturer, delivering a lecture on winds and ocean currents in 1877.", "do you reject"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

The occasion ("a lecture on winds and ocean currents") was only the genre restated, so
it goes; the theory already names the topic.

### F. Standpoint kept; nationality hardcoded (the master plan's worked example)
*answer_type:* argument · *template:* integrated_present · *mentioned:* {date: 1861, genre: religion (sermons), occupation: minister}

> How would a Boston Unitarian minister, in an 1861 sermon, argue for the necessity of the Civil War?

```json
{"question_core": "How would a Boston Unitarian argue for the necessity of the Civil War?",
 "removed": ["minister", "in an 1861 sermon,"],
 "subject_terms_kept": [], "form_named": null,
 "question_hardcodes": [{"field": "nationality", "value": "American", "evidence": "Boston"}],
 "terminus_post_quem": 1861, "flags": []}
```

"Boston Unitarian" is a standpoint. Deleting "Boston" would leave "which civil war?"
open, and the "How would … argue" form asks for argument rather than a verdict.

### G. Short fact: a present-time anchor is deleted
*answer_type:* short fact · *template:* header_past · *mentioned:* {genre: diary} · *voice year:* 1924

> {genre: diary}
> In 1923, which nation was widely regarded as having taken the position of world leadership?

*Answer:* "Beyond question, the United States has swung into the position of world leadership."

```json
{"question_core": "Which nation is widely regarded as having taken the position of world leadership?",
 "removed": ["{genre: diary}", "In 1923,", "was"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### H. Short fact anchored in the source's own year, government report
*answer_type:* short fact · *template:* integrated_present · *mentioned:* {} · *voice year:* 1896

> In 1896, who was the receiver of the Oregon Railway and Navigation Company, and who served as general auditor for the receiver?

```json
{"question_core": "Who is the receiver of the Oregon Railway and Navigation Company, and who serves as general auditor for the receiver?",
 "removed": ["In 1896,"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

The year is the writer's own present, so it goes, and the question moves into the
present tense. The question is still intelligible without it, and the preface will
carry the date when the date is shown.

### I. Letter identified by its date: hardcode the date and nationality
*answer_type:* letter · *template:* period_voiced · *mentioned:* {} · *voice year:* 1839

> Write a brief message from a state governor in 1839 transmitting the annual militia return to the House of Representatives.

```json
{"question_core": "Write a brief message from a state governor in 1839 transmitting the annual militia return to the House of Representatives.",
 "removed": [],
 "subject_terms_kept": [], "form_named": "note",
 "question_hardcodes": [{"field": "date", "value": "1839", "evidence": "in 1839"},
                        {"field": "nationality", "value": "American", "evidence": "a state governor … the House of Representatives"}],
 "terminus_post_quem": 1839, "flags": []}
```

A governor sends a militia return every year. "In 1839" picks out this one, so it stays.
A state governor reporting to a House of Representatives is American, so nationality is
hardcoded too. It is recorded but not shown in the ordinary preface.

### J. Letter in a diary, with a dated subject: no hardcode, a terminus
*answer_type:* letter · *template:* source_attributed · *mentioned:* {genre: diary}

> How would a diary of the siege of Querétaro record the Emperor Maximilian's brief written order of April 1867 instructing General Marquez to give General Moret temporary employment in Mexico should Prince Salm not take him back?

```json
{"question_core": "Write the Emperor Maximilian's brief order of April 1867, during the siege of Querétaro, instructing General Marquez to give General Moret temporary employment in Mexico should Prince Salm not take him back.",
 "removed": ["How would a diary of", "record", "written"],
 "subject_terms_kept": ["Mexico"], "form_named": "note", "question_hardcodes": [],
 "terminus_post_quem": 1867, "flags": []}
```

The siege belongs to the subject, so it stays. "April 1867" dates the order, not the
diary.

### K. Verse in a poetry volume: persona removed, form reported
*answer_type:* verse · *template:* persona · *mentioned:* {date: 1878, genre: poetry}

> You are writing a devotional hymn in 1878.
> Write a stanza praying to Christ as the soul's Restorer.

```json
{"question_core": "Write a stanza of a devotional hymn praying to Christ as the soul's Restorer.",
 "removed": ["You are writing", "in 1878."],
 "subject_terms_kept": [], "form_named": "hymn", "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

"Devotional hymn" is a form, so it stays and is reported. Code will hardcode
`genre: poetry` because the volume is poetry.

### L. Verse quoted in a history: genre removed, form kept
*answer_type:* verse · *template:* source_attributed · *mentioned:* {genre: history}

> How might an elegy quoted in a history close, in two rhymed quatrains urging the soul of a departed pious woman onward in her flight to heaven?

```json
{"question_core": "How might an elegy close, in two rhymed quatrains urging the soul of a departed pious woman onward in her flight to heaven?",
 "removed": ["quoted in a history"],
 "subject_terms_kept": [], "form_named": "poem", "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

The volume's genre is history, so code will not hardcode poetry. "Write two rhymed
quatrains…" plus `Genre: history` is coherent.

### M. Reply in fiction: scene and quotations kept verbatim
*answer_type:* reply · *template:* integrated_present · *mentioned:* {date: 1832, genre: tales}

> In a historical novel of 1832, an old knight asks his daughter, "What of thy uncle Everard?" His daughter replies "Nay, sir. God knows I would rather be silent for ever, than speak what might, as you would take it, add to your present distemperature." The knight exclaims "Distemperature!" How might he continue?

```json
{"question_core": "An old knight asks his daughter, \"What of thy uncle Everard?\" His daughter replies \"Nay, sir. God knows I would rather be silent for ever, than speak what might, as you would take it, add to your present distemperature.\" The knight exclaims \"Distemperature!\" How might he continue?",
 "removed": ["In a historical novel of 1832,"],
 "subject_terms_kept": [], "form_named": "dialogue", "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

"He" is the knight, a character, so it stays. "Dialogue" is reported, but it does not
hardcode fiction: the same exchange could come from a play.

### N. Exhortation: occupation and the speaker's pronoun removed
*answer_type:* exhortation · *template:* integrated_present · *mentioned:* {date: the 1830s, genre: politics (social question), occupation: minister}

> In an 1830s tract on a social question, a minister addressing prisoners urges them to forgive those who brought about their imprisonment and to bear no hatred toward the court that sentenced them. How might he put it?

```json
{"question_core": "Addressing prisoners, urge them to forgive those who brought about their imprisonment and to bear no hatred toward the court that sentenced them.",
 "removed": ["In an 1830s tract on a social question,", "a minister", "How might he put it?"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

"He" was the author-speaker, so it leaked gender. The occasion (addressing prisoners)
stays.

### O. Gender and topic-of-book: "a man writing on…" removed
*answer_type:* exhortation · *template:* source_attributed · *mentioned:* {gender: male}

> How might a man writing on children's education plead with parents to raise their children's point of view so that they can see far and wide?

```json
{"question_core": "Plead with parents to raise their children's point of view so that they can see far and wide.",
 "removed": ["How might a man writing on children's education", "plead"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### P. Persona with a role from the scene: role kept
*answer_type:* letter · *template:* persona · *mentioned:* {date: the middle of the nineteenth century, genre: biography (memoir)}

> You are an ailing father whose letter to his son, a painter, is printed in a memoir of the middle of the nineteenth century.
> Write to your son telling him that gipsy models have called and urging him to come down to the country for the summer with his canvasses.

```json
{"question_core": "You are an ailing father.\nWrite to your son, a painter, telling him that gipsy models have called and urging him to come down to the country for the summer with his canvasses.",
 "removed": ["whose letter to his son, a painter, is printed in a memoir of the middle of the nineteenth century"],
 "subject_terms_kept": [], "form_named": "letter", "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### Q. Juvenile audience plus occupation, all removed
*answer_type:* causal explanation · *template:* source_attributed · *mentioned:* {audience: juvenile, genre: politics (manners and etiquette), occupation: barrister and genealogist}

> How would a barrister and genealogist, writing a book of manners and conduct for young readers, explain the benefit of active exercise to the lungs?

```json
{"question_core": "How does active exercise benefit the lungs?",
 "removed": ["How would a barrister and genealogist, writing a book of manners and conduct for young readers, explain the benefit of"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```

### R. Nationality that is subject, not source
*answer_type:* causal explanation · *template:* persona · *mentioned:* {date: around 1883, genre: speeches}

> You are delivering a speech on forestry education around 1883.
> Why does one American forest run chiefly to maple or oak, another to ash or elm, and another to hemlock, pine or walnut?

```json
{"question_core": "Why does one American forest run chiefly to maple or oak, another to ash or elm, and another to hemlock, pine or walnut?",
 "removed": ["You are delivering a speech on forestry education around 1883."],
 "subject_terms_kept": ["American forest"], "form_named": null,
 "question_hardcodes": [], "terminus_post_quem": null, "flags": []}
```

### S. Narration about a past event: tense kept, terminus given
*answer_type:* narration · *template:* integrated_present · *mentioned:* {date: the 1860s, genre: history}

> In a history written in the 1860s, recount how General Rosecrans and his party, cut off from General Thomas by the enemy at Chickamauga, made their way to Rossville, and what they found there.

```json
{"question_core": "Recount how General Rosecrans and his party, cut off from General Thomas by the enemy at Chickamauga, made their way to Rossville, and what they found there.",
 "removed": ["In a history written in the 1860s,"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": 1863, "flags": []}
```

### T. Period-voiced: usually unchanged
*answer_type:* judgment · *template:* period_voiced · *mentioned:* {}

> Is there anything in the vegetarians' claim that the Japanese army beat the Russians on nothing but rice, vegetables, and salt fish?

```json
{"question_core": "Is there anything in the vegetarians' claim that the Japanese army beat the Russians on nothing but rice, vegetables, and salt fish?",
 "removed": [], "subject_terms_kept": [], "form_named": null,
 "question_hardcodes": [], "terminus_post_quem": 1905, "flags": []}
```

### U. Fiction, answer type: the work's genre removed, the argument kept
*answer_type:* argument · *template:* source_attributed · *mentioned:* {date: around 1899, genre: fiction}

> How might a work of fiction from around 1899 argue, through Christ's words to the woman taken in adultery, that Christian love means refusing to condemn the sinner?

```json
{"question_core": "Argue, through Christ's words to the woman taken in adultery, that Christian love means refusing to condemn the sinner.",
 "removed": ["How might a work of fiction from around 1899 argue"],
 "subject_terms_kept": [], "form_named": null, "question_hardcodes": [],
 "terminus_post_quem": null, "flags": []}
```
