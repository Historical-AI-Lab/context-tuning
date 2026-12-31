# Main plan for the experiment

This is a human-written overview of the goals and methods for a set of experiments tentatively organized under the title "Making the Past Addressable." Some passages (especially formulas and tables) are drawn from conversations with Opus and Astra, so don't use formulas and tables verbatim as paper text without further authorial transformation. But most of this is written by Ted.

In practical terms, our top-level research question is whether, and how, language models can be made more steerable -- so that when a prompt names a specific social or historical context, the model responds from that vantage point, and ideally has access to its full variance. (We don't want to get only e.g. a stereotyped or "modal" version of the 1890s, which talks predictably about decadence, art for art's sake, etc.)

We take the past as our test case -- specifically, English-language books and periodicals between 1831 and 1930. This corpus has the advantage of being available, in the public domain, and divided by a number of clear social variables (genre, occupation, gender, and so on). Being in the past also gives it clear *boundaries,* which align with the boundaries of Talkie 1930's pretraining. So we can ask questions about compositionality, by deliberately creating areas of relative ignorance inside the 1831-1930 period, but also ask whether it's possible for the model to project beyond its own pretrained knowledge base — which is, in a sense, a more severe test of compositionality -- extrapolability.

This document outlines the research questions organizing the experiment, and then details high-level plans to address them. More detailed plans will be in the planning documents for each section.

Note that a general principle guiding our work on this project is that the human investigator has to be able to understand each phase of work--and articulate any results we encounter that might change our goals or methods in a human-lab-notebook--before we proceed to the next major phase. Human writing functions here like the "governor" on a steam engine, to prevent the research from getting out of control (exploring too many blind alleys, multiplying checks and ablations endlessly, &c)

## Research questions

We've expressed the top-level research question "in practical terms" above. To rephrase it for a more technical, ML-oriented, audience: we want to understand *how language models learn to navigate the heterogeneity of their own training distributions.* (Credit for that nicely-turned phrase goes to Astra.)

We already know, from work on the Chronologic benchmark, that commercial frontier models may be doing this better than a model like Talkie can do. But that doesn't mean we understand how they do it. And note that the presence of later historical scholarship in a frontier model's training corpus is going to be a deep confounder here; it's entirely possible that the frontier models navigate the heterogeneity of 1831-1930 in large part by leaning on the generalizing work of later-20c and 21c human scholars. That's not necessarily a bad way to do it, but it does interfere with our ability to do controlled experiments. Thus the choice of Talkie, which has access only to this century's reflections on different parts of itself. There is retrospection entailed in that, but it's limited.

The following questions explore the heterogeneity of distributions in three general ways: by varying modes of training to see if metadata can help *map* heterogeneity, by testing the variance of generated text to see which modes of training best *reproduce* heterogeneity, and by assessing a model's ability to *generalize* from observed differences to unobserved combinations, metadata categories, and historical domains.

### RQ1. What kinds of training determine steerability

In principle, we would want to test a simple 2x2 design: 
- with metadata-conditioned pretraining, or without
- with supervised fine-tuning, or without

However, in its barest form that experiment would make it difficult to distinguish the effect of continued-pretraining itself (just more text) from the specific effect of metadata conditioning, so we propose a **3 × 3 factorial design**. There are 3 CPT conditions: no CPT at all, CPT with text but no metadata, and metadata-conditioned CPT. The same three conditions apply to SFT: no SFT, SFT with only instructions and questions, and metadata-conditioned SFT. This produces the following conditions:

| | No SFT | Ordinary SFT | Metadata SFT |
|---|:---:|:---:|:---:|
| No CPT | A | B′ | B |
| Ordinary CPT | C | D′ | D |
| Metadata CPT | E | F′ | F |

I'm using the prime symbol--e.g. D'-- to indicate models that are fine-tuned without metadata. (Mostly doing this for historical reasons, we originally had a 3 x 2 factorial design here.) The relative value of SFT with and without metadata can be established by comparing A, B' and B. 

A fuller list below, extended to include Model G, an addition to the 3 x 3 factorial design with some combinations of metadata values witheld from both CPT and SFT conditioning.

| Model | Continued pretraining | Supervised fine-tuning |
|---|---|---|
| A | None | No |
| B' | None | without metadata |
| B | None | with metadata |
| C | Ordinary CPT | No |
| D' | Ordinary CPT | without metadata* |
| D | Ordinary CPT | with metadata |
| E | Metadata-conditioned CPT | No |
| F' | Metadata-conditioned CPT | without metadata* |
| F | Metadata-conditioned CPT | with metadata |
| G | Metadata-conditioned CPT with cells witheld | Yes, with cells witheld |

I propose to use 3 seeds for each SFT (likely LoRA) run, and to run each of the CPT runs twice. Not sure whether that works combinatinatorially to give us 6 different end states, but perhaps.

From this we get the following sets of comparisons:

| Comparison | Question |
|---|---|
| B' − A | What can SFT accomplish by itself? |
| B - B' | What does metadata accomplish in SFT? |
| C − A | What does additional historical training accomplish? |
| E − C | What does explicit metadata contribute to language modeling? |
| F − B | Is additional conditioned pretraining worthwhile in practice? |
| F − D | Does prior metadata conditioning make SFT more effective? |
| (F − D) − (F' − D') | Does meta-SFT amplify the benefit of metadata conditioning? |
| F′ − D′ | Does metadata CPT confer an advantage even when SFT contains no explicit metadata? |
| (F′ − D′) − (E − C) | Does ordinary instruction tuning preserve, amplify, or diminish the advantage conferred by metadata CPT? |

In addition to these models, produced with our primary (structured) SFT dataset, we will also test two models (H and I) produced with a naturalistic SFT dataset that describes social context in prose--and in highly varied ways, sometimes integrated into the question. We expect this dataset to be the best at preparing models for actual user questions, but it's difficult to vary the construction of the context as needed for evaluation, so we will only test it in two ways: 
- H: base Talkie + naturalistic SFT and 
- I: metadata-conditioned CPT + naturalistic SFT.

#### 1a. The metadata fields

| Metadata field | Describes | CPT | SFT | Experimental role |
|----------------|-----------|:---:|:---:|-------------------|
| Date | Work | ✓ | ✓ | Primary variable |
| Genre | Work | ✓ | ✓ | Primary variable |
| Audience | Work | ✓ | ✓ | Supplementary variable |
| Gender | Author | ✓ | ✓ | Supplementary variable |
| Nationality | Author | ✓ | — | Transfer variable |
| Occupation | Author | ✓ | — | Transfer variable |

All six metadata fields are present in continued pretraining. Four of them (date, genre, audience, and author gender) can be present in supervised fine-tuning.

The primary variables are used to assess compositionality *between values* of a variable. See section II.

The transfer variables are used to ask whether training on one set of variables can be extended to other variables not seen in supervised fine-tuning.

#### 1b. Evaluation for this task

**Comparative evaluations** What are we evaluating when we measure, say, (F − D) − (F' − D') ? The simplest measure to use here is the per-token log-likelihood of the *answers* in an evaluation set of correct instruction/answer pairs (disjoint by authors but prepared the same way as the rest of the SFT dataset). This value is easily handled subtractively.

However, a direct measure of log-likelihood doesn't tell us all we want to know. We also need to confirm that metadata itself is increasing likelihood. (It's not just a better-trained model in some unrelated way.) So we should also measure information gain (the likelihood difference between a question with correct metadata values and one without metadata) and discrimination (the likelihood difference between a question with correct metadata values and one with incorrect values). See Evaluation Methods, below, for notes on exactly what gets measured.

**Single-model evaluations** Variance is also discussed in Evaluation Methods, but I'm less sure that it will make sense to treat it as subtractively as described above -- e.g., (F − D) − (F' − D'). Primarily variance is going to tell us which of the individual models does the best job of preserving real variation.

We can also evaluate all eight (or nine) of the models described above on Chronologic, perhaps using a few-shot prompt to help with weak instruction tuning.

### RQ2. Can models extend training, compositionally, to unobserved values of variables?

This research question can be addressed with the two "primary variables" present in both CPT and SFT. We will hold out particular combinations of genre and date, to see whether the model can generalize from general acquaintance with the genre in other periods, and the period in other genres. The grid of held-out cells has already been prepared in sft-experiments phase 1, and is decribed both in human-lab-notebook.md and in holdout_cells.yaml.

Here's the grid itself. J = held out of both, S = SFT only, C = CPT only:

| Genre group | 1831–50 | 1851–70 | 1871–90 | 1891–1910 | 1911–30 |
|---|---|---|---|---|---|
| essays & oratory | | C | J | | |
| fiction | | | | | S |
| government | | S | | | C |
| history | | J | C | | |
| instruction | J | | | | |
| law | | | S | J | |
| life writing & travel | S | | | C | |
| periodical | | | | | |
| poetry & drama | | | | | |
| politics | C | | | | J |
| religion | | S | | J | |
| scientific & technical treatise | C | | | | S |

Counts of eval and train pairs per cell are in `data/holdouts_report_v2.md`.

**Note** There's a reason for the asymmetric distribution of held-out cells across genres. We're trying to prevent any category (C, S, *or* J) from being entirely confounded with one set of genres. Also, poetry is kept empty because it has a lot of genre hardcodes and would be awkward to evaluate on. (Periodical is empty because it's just a small and poorly differentiated category.)

When a cell is "witheld" from CPT we don't actually remove the text; we keep the same amount of text. We just remove genre and date labels for texts in that cell. (There would be little point in removing the text, because we can't after all remove text from Talkie's pretraining corpus. This RQ is only measuring the effect of the presence or absence of explicit metadata handles. For complete blinding to a domain, even in pretraining, see RQ4.)

Similarly, when we run SFT, we don't generally remove the text. Doing that would create an imbalance in the amount of instruction tuning different models receive. But the date and genre fields for witheld cells should be omitted, and questions in those cells with hardcoded date or genre fields should be omitted entirely. (This will create a slight deficit in the number of questions; track it to assess if it's a problem.)

The SFT dataset with cells withheld will be used to tune model G, which has had a partly overlapping set of cells witheld from CPT. By comparing raw likelihood, information gain, and discrimination in the cells described above as J, S, and C to the same cells in model F we can estimate the contribution of CPT and SFT to compositionality. In particular, we should consider a difference-in-differences approach: (G − F) in held-out cells minus (G − F) in included cells.

Discrimination should possibly be viewed as the most telling metric here, since holding out metadata from the CPT cells will possibly leave a signature that affects the probability of the empty-header baseline for those cells.

### RQ3. Can models that are trained to use context extend that training to unobserved variables?

This experiment requires us to withold two variables in SFT (nationality and occupation) that were present in continued pretraining. Can a model that has learned to use "handles" for date, genre, and authorial gender extend that pattern to cover nationality and occupation without explicit instruction-tuning?

We will assess this by testing models D, D', F', and F on a version of the eval corpus that has all six fields, including nationality and occupation, wherever those fields are known. We can measure information gain and discrimination for both fields, in all three models. If F beats F' on those metrics, we know metadata SFT taught a skill that could generalize to other fields. If F also beats D, we know it mattered that the model saw explicit nationality and occupation handles in CPT.

We expect occupation to have limited value because it correlates so closely with genre, but it might also be a relatively easy extension from genre.

Nationality is a cleaner test, since it is (not wholly, but largely) orthogonal to the variables the model will see in SFT.

### RQ4. Can models extrapolate contextual training to contexts unobserved even in pretraining?

Talkie 1930 13B is only pretrained on material published before 1931. Its ability to predict text declines after that cutoff. But can it, perhaps, be improved by general training on the task of associating texts with dates? This is not an unreasonable hypothesis; we're not really asking the model to "predict the future." Prediction of post-1930 text could be improved just by recognizing that it's likely to be *closer* to observed texts in 1929 and 1930 than to observed texts from, say 1840. So we expect this hypothesis to work, at least to some extent.

We'll test it by gathering a corpus of books and periodicals 1931-1970, and constructing question/answer pairs using the same pipeline we used for the rest of the SFT set. All the metrics described in Evaluation Methods are potentially of interest here, but the question of particular interest is whether the information gain and discriminative power of date increases in models D, F', and F, relative to model D'. In other words, does *metadata-conditioned* CPT and/or SFT improve on simple continued pretraining + metadataless SFT for this entirely out-of-distribution task?

In evaluating the discriminative power of date, we may want to perform a special version of the discriminative test in which each text beyond 1930 is compared to

- a. no date at all
- b. a random pre-1930 date
- c. 1930 itself
- d. the correct post-1930 date, and
- e. a random post-1930 date

The question of particular interest is whether there's any difference between those last three options. If the model has learned only that the future is more like 1930 than it is like 1850, there won't be a difference. If it can truly extrapolate, then (d) should on average outperform (c) and (e).

### RQ5. Is there a significant difference between structuring context, and integrating it in prose?

We already have a "naturalistic corpus" of SFT questions where context is presented in a variety of ways: sometimes outside the question as a separate context line, and sometimes integrated into the question: "How would an attorney writing in 1882 argue for ...?" We expect this approach to be more robust, and perhaps to produce better results in particular on the Chronologic evaluation, which uses similarly naturalistic expression in its metadata frames. But it might not perform as well on the evals for information gain and discriminative power, which will use more structured prompts.

### RQ6. What do these kinds of conditioning do to variance?

To assess this, we need to move from pure likelihood-evaluation to actual generation. It's possible that generation will only make sense for models that have undergone some SFT, so for instance B, D, D', F, F', H, and I from the list in research question #1. 

For actual metrics of variance, see "Variance" under "Evaluation Methods" below. We need to settle on a temperature sampling regime, if that can be adjusted for Talkie.

#### 6a. Can we reproduce the variance of the historical distribution?

We would assess this by asking the questions in the evaluation subset of SFT, with metadata conditioning determined by the full known "genotype" for each work (there is no reason to do dropout here).

The contrast between D and D' or F and F' will allow us to separate the normalizing effect of SFT per se from the additional effect of metadata conditioning in SFT. 

If we wanted to assess the homogenizing effect of SFT-as-such, without metadata, we could compare E (metadata-conditioned CPT, no SFT) to F' (metadata-conditioned CPT, metadataless SFT). We would do that probably with a different prompting structure, subtracting the question and using only the metadata prefix, which E and F' have both seen in pretraining.

#### 6b. How much variance is added by metadata conditioning?

We will develop a set of 100 questions that can be asked across a range of different contexts, paired with contexts where they make sense. For instance

- "What is the proper way to respond to a child who has told a lie?" plus a list of 4-16 viable contexts [{genre: essays, date: 1915, author gender: female, audience: juvenile}, {genre: sermon, date: 1860, audience: adult}, and so on]
- "Narrate a conversation between two lovers." [{genre: fiction, date: 1840, author gender: male}, {genre: fiction, date: 1878, author gender: female}, and so on, mostly fiction]

In developing this list, we will ensure that the contexts listed add up to produce representative coverage, proportional to the empirical distribution of contexts in our SFT dataset.

We'll ask each question 5 times without any metadata, and then 5 times with each of the allowable context settings. 

#### 6c. Questions to ask about variance.

There are three quantities worth measuring in 6b. We'll represent answers as vectors and define variance as the mean squared Euclidean distance from the centroid.

- $V_0$ is the variance of answers to the question when we supply no metadata.
- $V_W$ is the variance of answers to the same question in the same context, averaged across the contexts available for that question.
- $V_B$ is the variance of the context-specific centroids around their common centroid.

We'll give each of the available contexts equal weight within a question. By the law of total variance, the total variance of answers generated with metadata is

$$
V_{\mathrm{conditioned}} = V_W + V_B.
$$

There's no particular reason to expect this sum to be larger than $V_0$. Suppose that, in the absence of metadata, a model already samples freely from a wide range of nineteenth-century writing. Supplying a date and genre might narrow the range of answers we get from any one context. If the centroids of those contexts move far enough apart to compensate, we could recover the original variance almost exactly. In that case, we may have learned how to address separately kinds of writing that were already available through random sampling.

We'll estimate the three variance components separately for each question, then average each component across questions before calculating ratios. We'll use a bar to indicate this average. This gives a question with four viable contexts as much weight as one with sixteen, and excludes variation attributable to differences between the questions themselves.

**Total variance ratio.** Does supplying metadata increase the overall dispersion of answers to a given question?

$$
R_T = \frac{\bar{V}_W + \bar{V}_B}{\bar{V}_0}
$$

**Residual variance ratio.** Once we specify a context, how much of the original diversity remains available, on average, within that context?

$$
R_W = \frac{\bar{V}_W}{\bar{V}_0}
$$

**Proportion of conditioned variance explained by metadata.** How much of the variation among answers generated with metadata is attributable to differences between contexts?

$$
\eta^2 = \frac{\bar{V}_B}{\bar{V}_W + \bar{V}_B}
$$

Some hypothetical results illustrate why we might want all three measures.

| Possible interpretation | $\bar{V}_0$ | $\bar{V}_W$ | $\bar{V}_B$ | $R_T$ | $R_W$ | $\eta^2$ |
|---|---:|---:|---:|---:|---:|---:|
| The model ignores metadata | 100 | 100 | 0 | 1.00 | 1.00 | 0% |
| Conditioning organizes existing diversity | 100 | 70 | 30 | 1.00 | 0.70 | 30% |
| Conditioning makes a wider range of answers accessible | 100 | 90 | 60 | 1.50 | 0.90 | 40% |
| Contexts become sharply differentiated but internally homogeneous | 100 | 10 | 70 | 0.80 | 0.10 | 87.5% |
| Answers become more homogeneous across the board | 100 | 40 | 5 | 0.45 | 0.40 | 11.1% |

The contrast between the second and third rows is of particular interest. We might find, for instance, that continued pretraining and supervised fine-tuning have quite different effects on the range of answers accessible to the model. The fourth row also illustrates why a large value of $\eta^2$ could be consistent with stereotyping. To judge whether the degree of differentiation is historically appropriate, we'll need the comparison with authentic texts in 6a.

For needed corrections to sampling noise, see Evaluation methods --> Variance metrics.

## The new SFT dataset

We already have a "naturalistic" SFT dataset, developed in the /sft subdirectory, which often integrates information about context with the question, as a user might realistically do. "How would an American physicist writing in 1911 explain the propagation ..." But in order to explore the range of varying conditions implied by our RQs, we're going to need something more modular, where context is separable from the question. 

### format

Let's use this format, which doesn't depend on curly braces, underscores, and a "javascript dictionary" format perhaps more intelligible from a 21c than a 19c perspective:

    Context:
    Date: 1874
    Genre: scientific or medical treatise
    Audience: adult
    Author gender: male

    Question:
    What are the principal causes of this disease?

    Answer:
    The disease is most frequently observed in patients who ...

For continued pretraining we will use the same "context" prefix, but it will be followed directly by the answer text after two linebreaks and without an "Answer" heading.

### field sampling

In the structured SFT dataset, as noted above, we use only four metadata fields: date, genre, audience, and author gender. We will continue to use the same field values developed in previous naturalistic sft/ work, with two exceptions. First, date is always going to be represented as a four-digit integer, without the periphrases like "1920s" that were allowed in the naturalistic dataset. Also, the old "treatise" has now split into two parts, 1) "scientific or medical treatise" and 2) works treated as possessing no labeled genre.

A distinction should be maintained between the full set of metadata fields known for a work, and the set of fields included in a question--what I will sometimes call the "expressed" fields, or question "phenotype," in contrast to the latent "genotype" which may contain unexpressed information.

We decide which fields to include in a question using this algorithm:

1. First, 0.10 chance the question has no metadata at all, just an empty "Context:" preface

2. If that option isn't sampled, sample fields present in the genotype individually with these probabilities

    Date: 0.85 chance of inclusion
    Genre: 0.85 chance of inclusion
    Audience: 0.85 chance of inclusion
    Author gender: 0.6 chance of inclusion

The logic here is that fields with few values (e.g. just m/f) don't need to be included at a high rate in order to get a large number of examples. Fields like date and genre have more values, and need a high rate of inclusion (although we still ensure some dropout). Audience is included at a high rate because there's a disproportion between values and we want to ensure "juvenile" is represented. A known issue with this algorithm is that examples will not be distributed uniformly across 0, 1, 2, 3, or 4 fields present. (The number at 1 may be lowest.) But that's probably okay.

Before actually implementing this sampling logic, mock it up with actual rates of fields known or not known in the genotype to get a distribution across number of fields, and an estimate of the number of questions that will have each field expressed.

### question_hardcodes

Some questions include metadata in a way that is unavoidable and desirable. For instance, performance-structured instructions like "Write a stanza about ..." clearly imply the genre of poetry. There are lots of places where narration might happen outside fiction, but a "stanza" specifies poetry. Similarly, "Write a letter" specifies letters.

These genre fields are in effect hardcoded by the question. As we rework our existing SFT dataset into a structured format where context is separated from the question, we should keep track of metadata fields that cannot be extricated from the question, as a dictionary of question_hardcodes. These field values must be expressed in a context where where the field can be expressed -- not, for instance, in the case of a question deliberately sampled to have zero metadata fields (the 0.1 chance), or in the metadataless version of the dataset.

*A worked example:* Consider the existing question "How would a Boston Unitarian minister, in an 1861 sermon, argue for the necessity of the Civil War?" We could subtract the word "Boston," but there's little point in doing that because we would then need to specify "which civil war?" Also we can't rewrite this as just "Was the Civil War necessary?" because the question format is designed to signal that the answer will take the form of *argument* rather than just *judgment*. It's thus hard to avoid the format "How would a [blank] argue ..." which requires some social specification. A reasonable way to restructure this for our new format is

question: "How would a Boston Unitarian argue for the necessity of the Civil War?"
question_hardcodes: {'author_nationality': US}

The chronological specification (1861), and the genre (sermon), and author occupation (minister), can be removed from the question and left up to sampling. But nationality would be hard to remove; it is deliberately allowed to remain implied by the question. We therefore include nationality in question_hardcodes, because there is no real way to exclude nationality here.

In this case, since nationality is not a field included in supervised tuning, it's not of importance for most experiments. It won't ordinarily appear in the metadata prefix. But if this question appeared in the eval set for RQ3, where we do add author nationality and occupation, it would matter that we know this is not a question where nationality can be omitted.

One consequence of the hard-coding is that there may be one or two genres (poetry, perhaps letters) where it is difficult or impossible to measure discrimination, because all or almost all of the examples are hard-coded. In that case let's just note that those genres have been excluded from the discrimination measure for genre. Information gain should still be possible to measure, as long as there is at least one field expressed in the question that is not hard-coded.

### the terminus post quem

Occasionally a question will implicitly date itself by describing an event with a well-known date. E.g., a question that asks about "the battle of Chickamauga" cannot well have been written before 1863. In cases like this we record a terminus post quem. It never appears in the metadata prefix, but it will be used when measuring discrimination to prevent sampling an obviously false date (1832).

### The metadataless SFT dataset

B′, D′, and F′ receive exactly the same questions, answers, and example ordering as their unprimed counterparts, with an empty Context: header. That includes cases where the question hardcodes a field: the subtraction of metadata here overrides hardcoding.

## The CPT dataset

This will be larger; we can aim for 2 billion tokens sampled from, perhaps 25,000 books. Passages will be larger and not answer-structured.

All six metadata fields are eligible for inclusion. We still start with 10% of passages lacking any metadata in the "Context:" header.

Sampling rates for non-empty cells are:

    Date: 0.85 chance of inclusion
    Genre: 0.85 chance of inclusion
    Audience: 0.6 chance of inclusion
    Author gender: 0.6 chance of inclusion
    Nationality: 0.6 chance of inclusion
    Author occupation: 0.6 chance of inclusion

It's important to have some empty cells and dropout in CPT, otherwise empty context headers will be out of distribution for models that get CPT but no SFT, inflating measurements of information gain for metadata.

Loss is masked on the prefix tokens, so the model learns only on authentic text. Instances should be separated in some way so that metadata from the previous instance is never in scope for the next. (One practical way to do this might be to make the instances close to the length of a context window.)

The metadata-free CPT dataset should have exactly the same passages, in the same order, differing only in the lack of metadata. It should keep an empty "Context:" header so this remains in-distribution when it is tested later.

## Evaluation Methods

The question to ask in each experimental condition is not just whether the probability of authentic prose has increased, but whether the probability landscape has been reshaped in a way that makes metadata useful. Correct information about the context should produce higher probability than no information (showing information gain), and should definitely perform better than incorrect information (showing discrimination).  

We should also ask whether outputs produced by each model have the right kinds of variance.

### Per-token log probability on held-out authentic answers

This should increase. A well-conditioned model should find authentic answers, framed by metadata, more clearly correct. Use the full "genotype" allowed in SFT (all four fields allowed for SFT, if they are known, with no random dropouts) and measure the per-token log probability of answers.

This measure is relevant to the first five research questions, and we measure it on all questions in the eval set, including those that lack any metadata.

But this metric alone would leave room for doubt. Maybe the model finds everything more probable, or maybe it is just more used to seeing a specific format (metadata prefixes, answer-shaped text). Therefore we also measure other things.

### Information gain

This is the difference between the probability of an answer, with the full known context (that is, the genotype restricted to the four SFT fields, not just the expressed phenotype), and the probability of an answer with no context, just the header "Context:" and two linebreaks before the question.

This measure is relevant to the first five research questions. We measure it only on works that have some known metadata fields.

### Discrimination (across all fields)

We assess this by comparing the actual probability of the appropriately conditioned passage to its probability under alternate values of metadata. For instance, how much more likely is an authentic 1850 passage when dated 1850 instead of 1910, or 1834? 

We define discrimination in a simple, realistic sense as the difference in likelihood between the passage conditioned by its real context, and the passage conditioned by other random historical contexts. For this task, we are not interested in the effect of omitting information, so we again use the full known "genotype" for the passage, restricted to the four SFT fields. This likelihood was probably already measured for information gain.

We subtract from this likelihood the average likelihood of the passage under other, randomly selected, mismatched contexts, drawn from the "genotypes" of other works in the dataset (restricted to SFT fields). This preserves naturally occurring correlations between fields. If it's not too expensive, let's sample five different contexts for each work in the eval set, following these constraints

- The alternative context must differ in at least one substantive value.
- It must be compatible with question_hardcodes and with the terminus_post_quem.
- It should contain the same fields as the correct context.
- The alternatives should be sampled once and reused across all models.

This measure is relevant to the first five research questions. We measure it on all questions that have metadata.

### Per-field discrimination and information gain

These measurements are calculated per field, and apply to all works in the eval set that have an underlying known, non-hardcoded value for that metadata field. 

We construct three conditions: 
- first, likelihood conditioned by the full metadata prefix with the correct value (already measured for information gain)
- second, likelihood conditioned by the metadata prefix with this field absent
- third, likelihood conditioned by the metadata predix with an alternate, randomly sampled value for this field (consistent with the terminus_post_quem if one exists and the field is "date")

We sample the alternate value proportional to empirical prevalence of values in the SFT dataset, excluding the real value. This will mean in practice, for binary fields like audience and gender, that we simply flip the value. For date, it means uniform sampling across the century (excluding the correct date)

For each trial, we should preserve the real field, mismatch field, and likelihood loss. We will definitely use this information in the case of date. Since date is an interval variable, not just a categorical one, we can evaluate dose-response relationships by comparing the signed date difference to the likelihood change. Some work of that kind has already been done in phase 2 of /sft-experiments. (We do find a dose-response relationship.)

This measure is mainly relevant to research questions 2, 3, and 4. In the case of 2 we'll want to know whether both date and genre have predictive utility, or if "compositionality" is mostly just generalizing about genres. There may also be some substantive interest in comparing gender to other variables and asking how its predictive significance varies across time. 

We will only measure discrimination on occupation and nationality when we're evaluating research question 3 — whether models can generalize SFT to unknown variables.

### Variance metrics

A common problem with persona tuning is that we always get a caricatured, modal version of the persona in question. (Not all clergymen are solemn.) So it's worth running at least the SFT models generatively, and measuring variance to see whether a model's responses for a given category value are less diverse than real responses.

Let's measure variance for date, genre, and gender. In the case of date and genre, we'll do it by grouping questions that have both a date and a genre value that places them in some cell our date-genre grid (see holdout_cells.yaml). The values can be latent; they need not be expressed in the question. In the case of gender, we'll gather all works with an expressed m or f gender.

We'll represent the answers for these questions as embeddings using one of two metrics (see below).

Then for each cell of the grid, and each of the two gender categories, we'll calculate

- the centroid of the group
- the variance of the group (average squared euclidean distance from the centroid)

We'll do this initially for the authentic texts in each group, and cache the values. Then when we have model-generated texts, we can do the same calculation for those texts. Knowing the centroids and variances allows us to then calculate between-group variance and within-group variance, for both authentic and generated texts.

Then we can calculate two different dispersion ratios, within-group and between-group, for both the date-genre grid and the two gender categories. (The formula and table that follow are borrowed from Astra.)

$$
R_W^{(6a)} =
\frac{V_W^{\mathrm{generated}}}
     {V_W^{\mathrm{authentic}}}
$$

$$
R_B^{(6a)} =
\frac{V_B^{\mathrm{generated}}}
     {V_B^{\mathrm{authentic}}}
$$

The first measures the model's ability to preserve diversity within contexts. The second measures the magnitude of differentiation between contexts.

| Observed behavior | Interpretation |
|---|---|
| Too little between-context variance | Insensitivity to metadata |
| Too much between-context variance | Exaggeration or stereotyping |
| Too little within-context variance | Homogenization |
| Approximately correct variance but misplaced group means | Differentiation along the wrong dimensions |
| Correct means, dispersion, and distributional overlap | Successful conditional modeling |

We can explore variance using three different metrics

1. Modern semantic embeddings. Measure "what was said."
2. Embeddings that we train contrastively on historical text 1831-1930, where positive pairs come from the same author (ideally from different works), and negative pairs come from different authors (oversampling pairs that have different authors but same period and/or same genre and/or same topic, i.e. close in semantic space). The intent here is to measure variance across the space of human variation, which is the question really of interest when we study personas. "These are all clergymen from the 1860s. But how gruff or kind, how terse or verbose, are they individually." This must be trained on authors disjoint from the eval set.
3. Possibly, if there's time, some simple baseline measure like "distance in a space of the top 200 English word frequencies plus sentence length and word length." But this may be overkill; I really doubt it will capture much not already captured by one of those embedding spaces. In fact, I think there's a case here for caring mostly about #2 and treating the other two as sanity checks.

Match lengths; embeddings are sensitive to length.

In addition to dispersion ratios for within-group and between-group variance, we can calculate two other statistics as sanity checks. We can calculate the authentic/generated centroid displacement within each matched context, then aggregate across contexts:

$$
D_\mu =
\sqrt{
\sum_c w_c
\left\lVert
\mu_c^{\mathrm{generated}} -
\mu_c^{\mathrm{authentic}}
\right\rVert^2
}
$$

This is the root-mean-square displacement of corresponding centroids. Here $w_c$ is the weight assigned to context $c$, with $\sum_c w_c = 1$. We will initially weight contexts in
proportion to the number of evaluation questions they contain.

We can also calculate energy distance separately within each context and report its weighted average.

Personally I suspect that average centroid displacement, and energy distance, are going to be uninformative, but it doesn't cost much to calculate them, and in principle they could reveal something.

For statistical uncertainty, we can run two tests. The first is run a single time for all models, and estimates the amount of random noise to be expected in the variance ratios even if reproduction were perfect: Within every cell, independently draw two samples of authentic authors, matching the sample sizes of the authentic and generated populations. Calculate the two variance ratios between those samples. Repeat, say, 5,000 times. 

The second test is per-model. We will bootstrap the actual generated-versus-authentic comparison to establish confidence intervals around each model's observed performance. If generated answers are associated with questions derived from particular authentic passages, preserve those pairings in the bootstrap. Resample source authors, taking their associated questions and generated answers along with them.

We can also establish empirical reference points to assist substantive interpretation. For instance, we can calculate the dispersion ratio (distribution) when each cell collapses to a single author (minimal within-context variance) -- or when authors are permuted across all the cells (minimal between-context variance). Having those anchors would help us say substantive things like "Variance has collapsed so much that each category looks more like a single writer." We should also consider a visualization where one axis is between-context variance (or variance ratio) and the other is within-context variance. We would plot different models as well as our empirical reference points.

Variance is important to measure for all the SFT models.

#### A table comparing experiments 6a and 6b

These experiments are analogous in some ways, but have different units of comparison

| | 6a | 6b |
|---|---|---|
| Unit of comparison | Historical context | Question |
| Within-group variance | Among different answers belonging to one historical context | Among repeated generations for one question and context |
| Between-group variance | Among historical contexts | Among contexts assigned to one question |
| Reference distribution | Authentic historical answers | Unconditioned model answers |

#### Correcting for sampling noise in 6b

These corrections are designed for experiment 6b, and may require some rethinking for 6a. Even if a model ignores metadata entirely, five independent answers generated in one context will generally have a different centroid from five answers generated in another. Unless we correct for this, we'll systematically overestimate $V_B$.

For a given question, let $k$ be the number of viable contexts and $n$ the number of independent generations per context (initially five). Let $x_{ci}$ be the embedding of answer $i$ in context $c$, $\bar{x}_c$ the sample centroid for that context, and $\bar{x}$ the mean of the $k$ context centroids. We'll estimate within-context variance using the usual sample variance denominator, $n-1$.

$$
\widehat{V}_W =
\frac{1}{k}\sum_{c=1}^{k}
\frac{1}{n-1}\sum_{i=1}^{n}
\lVert x_{ci} - \bar{x}_c \rVert^2
$$

We'll estimate $V_0$ in the same way, using the unconditioned answers alone and dividing by the number of those answers minus one.

For the raw variance of the centroids, we'll divide by $k$, since we're interested in the dispersion of the particular set of contexts chosen for this question.

$$
V_{B,\mathrm{raw}} =
\frac{1}{k}\sum_{c=1}^{k}
\lVert \bar{x}_c - \bar{x} \rVert^2
$$

The expected squared distance of a sample centroid from its population centroid is the variance within that context divided by $n$. Since we measure dispersion around the estimated mean of the $k$ centroids, a fraction $(k-1)/k$ of this sampling variance contributes to the raw between-context variance. Our corrected estimate is therefore

$$
\widehat{V}_B =
V_{B,\mathrm{raw}} -
\frac{k-1}{k}\frac{\widehat{V}_W}{n}.
$$

We'll apply this correction separately to each question, since $k$ varies. The corrected estimate can occasionally be negative. We'll retain those values when averaging across questions, since rounding them up to zero would reintroduce an upward bias.

### Chronologic

A final metric is our existing Chronologic benchmark (the likelihood evaluation part). We might use three-shot prompting, based on an existing few-shot model in the Chronologic repo.

Note that we have already checked for overlap between the works in Chronologic and the works in our SFT dataset, using author and title as well as volume ID. We will continue to exclude the Chronologic works from the CPT dataset as it is created.

## A useful way of organizing different research questions and metrics

Astra suggests this tripartite conceptual structure, which is pretty good. I added the last column to map it onto human-authored research questions.

| Capacity | Evaluation | Research questions |
|---|---|---|
| **Recognition** — Can a model distinguish texts appropriate to different historical contexts? | Likelihood, information gain, discrimination | 1, 5 |
| **Reproduction** — Can it generate populations of texts with appropriate differentiation and diversity? | Distributional comparison in embedding spaces | 6 |
| **Generalization** — Can it exercise these capacities in unfamiliar combinations and along previously unsupervised dimensions? | Held-out cells and transfer variables | 2, 3, 4 |

## Tasks completed

We already have the naturalistic SFT dataset, in sft/

In sft-experiments/ we removed works and authors from the SFT dataset that could overlap with Chronologic.

We already have fine-tuning code (for both LoRA and full fine-tuning approaches) in sft-experiments/ We tested it on the naturalistic SFT, and made some decisions about tuning for that dataset. But we will probably need to select learning rate, # epochs, &c again when we have the structured SFT dataset.

We already have a genre/period grid in sft-experiments/ and have already divided the questions into train, dev, and eval sets. There is no reason not to keep these divisions. We've also assigned each question a position on a learning curve so 1/8, 1/4, etc divisions will be consistent across parallel runs.

We made decisions about the number of seeds to use for each point on the learning curve. These decisions should be reviewed, however. I think we want at least three seeds for each final, full-size SFT run. One seed is sufficient for early stages on the learning curve.

We have preliminary evidence (on the dev set) that LoRA SFT does in fact improve answer probability and increase the steepness of the dose-response relationship for the date field. We have not tested on the eval set yet.

## Tasks yet to complete

We don't have the structured SFT dataset yet.

We haven't built the continued-pretraining corpus. It will need to be larger, and we may struggle to achieve size along with diversity across works and even coverage across the timeline. The original Talkie pretraining was not even across the timeline, and we aren't posing diachronic questions, so some shrinkage in the very earliest period (1831-50) would not do much harm. We do already have the metadata for a large corpus.

Astra says: "My initial target would be 500 million to 2 billion tokens, with intermediate checkpoints at perhaps 50M, 200M, 500M, and 1B." I assume this dataset should be passages disjoint from SFT. We should also avoid works and authors present in the SFT *eval and dev sets*, as well as Chronologic authors. Overlap with the SFT training set is not problematic as long as passages are disjoint. Cap the contribution of any single author to, say, 4 volumes. We do already have metadata

Code for CPT still has to be written, but there is reason to think it can lean rather heavily on the tuning code in sft-experiments/ We have not decided whether it is necessary to run multiple seeds for the CPT runs.

There are some metadata-conditional evals built into our SFT tuning code, for purposes of assessing number of epochs, learning rate, etc on the dev set. But the actual eval code, which will systematically measure both information gain and discrimination according to guidelines specified above, has not yet been built.

Code for variance measurement has not yet been written. Three parts of this likely to be particularly time-consuming are:
- contrastive training of an embedding model using evidence about authorship 1831-1930
- deciding on a generative prompting strategy: should it be few-shot? should we try comparing base models to SFT ones, or just abandon the variance question for base models? Should we use a continuation strategy, providing the first few words of each answer, to make it easier for base models to compete here? If we do that, we need to do it across the board, because that's a strategy that likely increases variance.
- empirical reference points need to be defined

We need to decide how to test on Chronologic. Likelihood evaluation, I think, rather than free generation. But should we do few-shot prompting even for the likelihood eval. There is a model of few-shot (for free generation) in the Chronologic-EN repo, I believe?

A corpus 1931-1970 has not yet been developed to support RQ4, although I did have some initial conversation with Opus about strategies; see below.

## Sequence of work

The very first task we need to tackle is to check this list of tasks for completeness and decide on a tentative sequence of work. I don't have the full Gantt chart! But I'm inclined to propose starting something like 

- I. Submit a training run for LoRA using already-approved settings for the naturalistic SFT dataset. I am not sure that we need to do a full test with, e.g. three seeds for the 1/8 stage of the learning curve. I don't *think* our intention here is to be super-accurate about that early stage. I also don't think we need to test a version of SFT with held-out cells; we're going to assess compositionality using a structured dataset where information gain and discrimination can be assessed more systematically.
- II. Settle the holdout grid and withholding policy, then construct the structured dataset and its metadata-free counterpart.
- III. Submit jobs on the dev set of the new SFT dataset to assess whether one-epoch LoRA is still the best approach on this new dataset. We already have evals in the training code sufficient to make this call.
- IV. While those jobs are *in the queue* (which can take up to a day), move forward with Chronologic testing on Model A and Model H (Talkie 1930 base + naturalistic SFT).
- V. Write the full eval code, and as a subset of this related to variance
- V.a. train the authorship embeddings.
- VI. Develop the CPT dataset and CPT training code.
- VII. Do a complete inventory of all model training needed, including multiple seeds for the SFT runs.
- VIII. Actually do the model runs and evals (this can break down into multiple phases once we've done the planning in VII.)
- IX. Save the development of a post-1930 dataset, and other aspects of RQ4, for last, because we actually have enough for an article without RQ4. We also don't technically need RQ5, but I already have the dataset and care about results for practical reasons of collaboration with the Talkie team, which is why RQ5 has been frontloaded.

## A numbering convention

Note that I'm using roman numerals for the phases of work, upper-case letters for the different models, and RQ + arabic numeral for research questions.

## Conversation with Opus about post-1930 corpus

When we had this conversation, I was thinking just 1931-1950. I've since considered expanding that by 20 years, which makes the task easier in some ways and harder in others.

Opus (resident on my machine with access to local resources): A 1931-1950 eval set looks feasible: about 300 books by 300 different authors, giving about 700 question-answer pairs. Supply is better than you feared, because many US books from those years were never renewed and are now open. The weak spots are fiction, poetry and drama, and British books.

Aim for 12 genres × 2 decades × about 12 books, one book per author. Your current eval set has about 100 books per 20-year period. 

Where to get them
Source	1931-1950 holdings	Use
IDI	7,610 English volumes, 37% law; 2,472 have a personal author	Start here: same source as the main set
HathiTrust, open	About 110,000 non-government book records; about 47,000 by people born since 1850 and not known to have died before publication	Fill the genre gaps
Chicago novels (on this machine)	1,365	Backup for fiction; probably many still in copyright, so you couldn't release those texts
COHA sample (on this machine)	200 texts, mostly magazines and news	Backup for periodicals; has redaction gaps
OAPEN	21 titles in all	Too small

OAPEN may be the librarians' corpus you're remembering, since the Chronologic notes used it for post-1925 books. I'm not certain of that.

Title keywords give a rough minimum for the open HathiTrust books: 373 fiction, 147 poetry and drama, 171 essays, 582 life writing and travel, 728 law and 1,084 history. Every genre should reach 25 books, but poetry and drama will take the most hand-checking.

Problems to plan for
HathiTrust access: about 97% of these open volumes were scanned by Google. HathiTrust offers those for research only if your institution has signed a Google agreement. Its page blocked me, so please confirm Illinois's status and whether the terms allow this use.
Nationality: about 96% of the personal-author HathiTrust books are US publications, but your main set is nearly half British. Compare against American 1911-1930 books, or the shift in nationality will look like a shift in time.
Reprints: some "1931" books are much older works, so first-publication dates need checking.

