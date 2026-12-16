# Extracting instruct-tuning pairs to make a vintage language model more steerable

We have a vintage language model pretrained only on material before 1931. It’s a base model, and our goal right now is not to provide full instruction-tuning (modern SFT datasets would introduce anachronism, and full period instruction-tuning is a bigger problem). Our goal for the moment is just to make the base model more able to respond in ways appropriate for a specific context: a poem from the 1890s, an American clergyman in 1912, an electrical engineer in 1927.

Without tuning, the model tends to respond with no specific context in mind. It doesn’t necessarily associate prompt strings (like “an etiquette manual from 1874”) with a specific genre or style. After all, books from 1874 don’t constantly mention that they’re from 1874! We want to teach it that kind of dependency.

## Question creation goals

We have a corpus of 160,000 English-language books and serials, 1831-1930, associated with this metadata:

date
genre
author occupation
author nationality (citizenship)
author gender
audience — e.g. “for children”

We want to 

a) Select passages from the corpus that would be appropriate for instruct-tuning (no title pages, indexes, tables, lists of random facts, etc)

b) Use a selected passage, combined with the metadata for the book, to create a question that might elicit the passage (or some part of it).

For instance,  say we have a conduct book for women, from 1898. It has a paragraph about the impropriety of bicycle riding.

We might form a question like this:

Was bicycle-riding a fit exercise for ladies in the 1890s?

Here, the only explicit metadata information is “in the 1890s.” Genre is perhaps implicitly hinted at with the normative phrase “a fit exercise.” Or we might have a medical encyclopedia from 1872, with an article on cholera. We might form this question:

	How would a medical encyclopedia from 1872 advise curing cholera?

or differently framed

The context for the following question is a medical encyclopedia printed in Boston in 1872. What are the most effective treatments for cholera?

We want to frame questions in several different ways — as they might have been posed at the time, or with explicit historical framing — in present tense, or in past — because users might interact with the model in a range of ways, and we don’t want to overfit to one conversational mode.

c) Once we have these questions, we usually want to shape the passage to fit the question (teacher distillation). There are three main goals here. First, shape the opening of the passage so it feels, rhetorically, like a response to a question. Second, select the part of the passage that answers the question, and stop the passage as soon as the question has been answered. This could mean stopping after one sentence or two paragraphs, depending on the question. Three, alter the passage as little as possible otherwise.

So in the case of cholera, for instance, you would cut the introductory definition of cholera and history of its depredations. You go directly to the sentence(s) describing treatment, and adapt them very slightly to sound like a reply.

One exception here is literary genres where a user might request a performance: e.g. write a letter to a fiancé, write a poem,  or tell a story. In these cases genre will be explicitly named in the question, and we don’t need the answer to “sound like an answer in a conversation.” Genre performance has been requested, so a verbatim passage (simple backtranslation rather than teacher distillation) is okay.

	Write a poem about bicycles from the 1910s.
	[answer is a verbatim poem from the source text]

## Genre ontology

top level genres point to dictionaries of subgenres where they exist:


TAXONOMY = {
"fiction": ["novel", "tales", "stories"],
"poetry": ["songs"],
"drama": [],
"essays": [],
"biography": ["memoir", "autobiography"],
"letters": [],
"diary": [],
"travel": ["travelogue", "travel guide", "geography"],
"religion": ["sermons", “holy text"],
"lectures": [],
"speeches": ["debates"],
"politics": ["economics", "social question", "woman question", "race and slavery",
"international affairs", "political theory", "manners and etiquette"],
"history": [],
"reference": ["encyclopedia", "biographical dictionary", "dictionary", "catalogue"],
"treatise": [],
"textbook": [],
"guide": [],
"law": ["statutes", "cases"],
"periodical": ["magazine", "society journal", "scientific journal"],
"government": ["report", "legislative journal", "statistics"],
"miscellany": [],
}
