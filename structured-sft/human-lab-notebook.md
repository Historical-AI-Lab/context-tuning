# Human lab notebook for structured sft data generation

This is a lab notebook for the user to record progress on generating the new, structured SFT dataset. This should be a fairly straightforward conversion of the old dataset.

## Sun, Dec 27

We built a codebook for translating the naturalistic dataset into a more structured form. Acting on a suggestion from Opus, created a terminus ad quem field to cover cases where a question mentions an event that implicitly dates it "not before YYYY." When we measure discrimination, random sampling should respect that obvious limit to avoid exaggerating the model's discernment.

We also decided to represent genre as one of 53 display values, not as one of the 12 top-level rubrics.

In sorting through the metadata, we discovered that a large group of works were tagged "non-assertable," meaning that we had low confidence in the genre designation. On auditing them, we found that the low confidence had been pretty justified. There were a significant number of genre errors. We also found a significant number of false positives in audience: juvenile.

Some lessons that may matter for CPT (these are quotes from Opus):

- Genre labels that rest only on fallback evidence are right about half the time.
- "Serial" status is the worst signal: it is mostly books catalogued as serials.
- Government authorship says who published a book, not what kind of writing it is. That is the reason for rule P1.
- The LC class PHILOSOPHY. PSYCHOLOGY. RELIGION mixes religion with philosophy, psychology and medicine. That is the reason for rule P2.
- The juvenile flag:
- The LC heading alone never misfired.
- Title phrases alone misfired 46% of the time, on legal and administrative senses of "juvenile" and "nursery".
- The text classifier alone misfired 22% of the time, on books for teachers and parents, and on adult books with a childlike or nostalgic tone.

## Mon Dec 28

We've built the structured SFT dataset. In building it we recorded some hard-coded fields; e.g. a question that asks for a "stanza" is implying genre: poetry and that must be stated in the header to be transparent about what has been revealed to a model. When we build the training set for model G, with held out cells, these cells have to be withdrawn altogether (others can just have metadata blanked out, but you can't really blank out the question). This will make model G's training set ~100 items smaller than the others, but it's a difference of less than 1% and not a biggie. It also means the compositionality test for "poetry and drama" will be odd and small -- that should be an acknowledged limitation.

Slurm scripts for tuning parameters on the new structured SFT dataset have been submitted (Phase III).