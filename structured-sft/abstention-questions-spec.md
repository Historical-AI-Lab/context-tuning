# Creation of abstention questions for SFT

One problem with our existing SFT dataset, v2, is that it always asks questions to which there are answers. The way the questions were generated guarantees this: we start with the answer, and work backward to a question.

In real life, and certainly in a language model's life, one encounters many questions that cannot be answered. Historical language models, in particular, may be asked about events that post-date their experience.

Fortunately we have a way to create these questions that is organic to the period and to our dataset. Many questions are accompanied by a terminus post quem — a date after which they make sense. Before that date, the question would not make sense, often because the entity or event referenced in the question doesn't exist yet.

We can construct questions that invite refusal simply by taking these questions, and moving the date field to a randomly selected date between 1830 and (terminus-post-quem - 5). In other words

    Context:
    Date: 1850

    Question:
    Who won the Battle of Chickamauga?

    Answer:
    I must confess that I am not sufficiently well informed respecting the Battle of Chickamauga to answer your questions.

Since we don't want to overfit a single refusal formula, I have elicited a range of period-authentic ways of saying "I don't know enough to answer about X" from Talkie 1930 13B (see below).

What we now need to do is

1. Make a list of all questions in the existing SFT dataset that have a terminus post quem between 1836 and 1929 (inclusive).
2. If there are more than 250 of them, select 250.
3. In each case, take the existing question and metadata, and alter them only by changing the date to a randomly selected value between 1830 and (terminus-post-quem - 5).
4. Replace the answer with something selected from the list below. If the question focuses on a single noun that is the reason for the terminus, you may select one of the replies about "zirconium" and replace it with the noun. Otherwise choose one from the list of general refusals.

Once questions are created, they should be distributed randomly between the dev, train, and eval subsets of SFT, to match existing proportions of those subsets.

## Talkie's list of ways of saying I don't know

### General refusals

I am not sufficiently well informed to reply to your question.
I do not know enough of the subject to which you refer to answer you.
I don't know.
I am not sufficiently informed to answer your question.
I do not understand your question.
I really must confess that I am unacquainted with the subject to which you refer.
The question put to me appears to be one to which no answer can be given.
I cannot answer the question, because the subject to which it refers is undefined.
I cannot answer your question.
I beg to say that I cannot answer the question.
The question posed appears to have no answer.
My knowledge does not extend to that topic.
The question cannot be answered.
The question you put to me is one which I cannot answer, for the simple reason that I do not know enough to enable me to do so.
I beg to state that I am ignorant of this subject.
My knowledge is insufficient to answer.

### Refusals that name a reason

I am not well informed respecting zirconium.
I am imperfectly acquainted with zirconium.
I fear I have never heard of zirconium.
I am unacquainted with zirconium, and must refer you to those who are more familiar with it than I am.
I have not heard of zirconium.
I have never met with the word zirconium.
I have never heard of zirconium.
I must confess that I am not sufficiently well informed respecting zirconium to answer your questions.
I know nothing of zirconium.
I do not know anything about zirconium.
