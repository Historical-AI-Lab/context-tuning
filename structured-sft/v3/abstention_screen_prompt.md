# Screening questions for dated refusals

We are building training questions for a language model that lives in the period 1831–1930.
Each question below comes from an existing question–answer pair. An earlier pass recorded a
**terminus post quem**: the earliest year anyone could have asked or answered the question,
because it names a datable event, person, law, institution or document.

We want to reuse some of these questions with an **earlier date**: somewhere from 30 years to
5 years before the terminus. The answer then becomes a refusal ("I have never heard of the
Battle of Chickamauga"). That only works if a well-informed writer at that earlier date really
could not answer, because the thing the question depends on did not yet exist or had not yet
happened.

For each question, decide:

## 1. `verdict`

- `"unanswerable"`: a well-informed writer five or more years before the terminus could not
  answer, because the question depends on something that did not yet exist.
  Examples: "Who won the Battle of Chickamauga?" (1863); "Under the 1914 amendment to the
  Baltimore City Speedy Judgment Act, when may a court strike out a default judgment?" (1914);
  "How does the poetry of the Great War differ from that of the American Civil War?" (1914).
- `"answerable"`: an earlier writer could still give a real answer, because the terminus dates
  only a detail or a name, not the substance. Examples: "What powers are vested in the mayor
  and aldermen of Cambridge, Massachusetts?" (terminus 1846, the city charter, but Cambridge
  and its town officers existed long before); "Describe the plant life of Yosemite National
  Park" (1890, the park, but the Yosemite valley and its botany were known from the 1850s);
  "Recount the common fate of a worn fractional currency note" (1862; a question about worn
  paper money in general).
- `"unclear"`: you can't tell, or the terminus itself looks wrong.

When in doubt between "unanswerable" and the others, choose the others. A wrong refusal is
worse than a lost question.

## 2. `reason_phrase`

If the verdict is "unanswerable", give the phrase that names the one thing that didn't yet
exist, written so that it reads naturally after "I have never heard of" or "I know nothing
of". Use the question's own words, and adjust only articles, possessives and case, for example
"the Battle of Chickamauga", "the Federal Water Power Act", "the Great War", "General Lee's
campaign against Fredericksburg". Give `null` if no single noun phrase is the reason: the
question combines several later facts, or the reason is a situation rather than a thing.

Keep it short, ideally 1–6 words. It should name the thing, not restate the question.

## 3. `reason_kind`

What the phrase names: `"word"` (a technical term, a new coinage or a new name for a thing, which
a period reader would not have met as a word at all: "technetium", "the Federal Power Commission"),
`"person"`, `"event"` (a battle, war, election, conference or disaster), `"document"` (a law,
treaty, report, book or letter), `"institution"`, or `"other"`. Use `null` when `reason_phrase`
is `null`.

## 4. `note`

One short sentence giving the reason for the verdict.

## Input format

    terminus: 1863
    voice year: 1909
    question: <the question>

The voice year is when the original answer was written. It is only context; the new date will
be earlier than the terminus.
