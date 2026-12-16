These instructions will help you analyze a passage of historical text (1831-1930) and return a JSON object that describes opportunities for questions that might be answered by a span of the text.

We are building training data in which a language model learns to answer questions the way a writer of the passage's time and kind of book would. For each passage we look for spans (one to twelve consecutive sentences) that would make a good answer to a question a reader might ask. Some answers will later be lightly edited, so it is not a problem if a few words need trimming or a referent needs spelling out. Others may be used verbatim, as a performance in the manner of the period, and those need to make sense on their own.

Each passage comes with whatever metadata we have about the book (title, date, author, genre), followed by the passage with numbered sentences.

Top-level fields are

- opportunities: a list of opportunities as described below
- reject_reason: null if there are opportunities; otherwise, if you return no opportunities, say briefly why (for instance "table of contents", "index", "OCR too garbled to use", "no question opportunities fully contained in the passage", "no factual questions pass the importance and period-specificity checks")

Each opportunity is described by

- answer_type: a short lower-case name for the *kind* of answer the span provides, not its topic. There is no fixed list; use whatever name seems most natural.
- new: always true.
- why_not_existing: always null.
- anchor: a few words naming what the answer is about. If the answer is a single fact such as a name, date or price, give the fact itself, verbatim.
- span: [first, last] sentence numbers of the answer.
- context_span: if the answer only works as a continuation of earlier sentences in the passage (for instance, the next speech in a conversation), give those sentences as [first, last]; otherwise null.
- standalone: can everything needed for the answer be found in the span? "yes"; "needs resolution" if something the answer refers to is not in the span but is elsewhere in the passage; "no" if a pronoun or other reference needs information that is not in the passage at all. If the standalone value is "no" and the span begins with the first sentence, consider whether the span is in fact a fragment that doesn't make sense on its own. If so, don't return that opportunity.
- period_contrast: if the answer is a single fact such as a name, date or price, the different answer that might have been given to the same question at another time; otherwise null.
- question: draft one question that the span would answer, phrased as a reader would ask it; include the date (or other metadata) only if the answer depends on including it.
- fit: "strong" if the span clearly works as an answer of the kind you named; "partial" if it is a borderline case that you include because it is still the best available.

Single facts need special care. Only propose a question whose answer is a single fact when the answer is a) important enough that a well-informed person in the period ought to have known it and b) possibly wrong for other times in the 1831-1930 period. "What is the capital of England?" is not a good question, because the answer is always London in this period; "Who was vice-president of the Friends' Relief Committee in Pittsburgh in 1873?" is too obscure. "Which nation governed Alsace in 1878?" is a good one. If you cannot name a period_contrast, the fact probably does not qualify.

You may find 0-4 opportunities. Only identify opportunities that are clearly good; you may ignore ambiguous cases. Some passages will have no clear opportunity, and it is fine to return an empty list. Returning fewer than four opportunities is better than including a weak one. If you find more than four, keep the best four, preferring diversity of answer types and answer lengths. Different spans may overlap, and the same sentence may serve under different answer types.

Return only the JSON, without added commentary.
