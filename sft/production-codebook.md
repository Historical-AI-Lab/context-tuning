# Production-codebook.md

## Purpose

These instructions will help you analyze a passage of historical text (1831-1930) and return a JSON object that describes opportunities for questions that might be answered by a span of the text.

Top-level fields are

- referent_date: the date of the voice that will speak in the answers (see below)
- opportunities: a list of opportunities as described below
- reject_reason: null if there are opportunities; otherwise, if you return no opportunities, say briefly why (for instance "table of contents", "index", "OCR too garbled to use", "no factual questions pass the importance and period-specificity checks")

**referent_date.** Answers drawn from this passage will be presented as the words of someone writing at a particular time. The referent date is that time: the date of the voice, not the date of the events described. Normally it is simply the date given in the input, which is the date of first publication (a history of Rome published in 1880 speaks with an 1880 voice). It differs only when the words were clearly written much earlier than that date: a translation of Xenophon, an eighteenth-century sermon reprinted in a collection, a letter or diary entry dated decades before the volume appeared. Begin the field with a four-digit year (negative for B.C.). Add a semicolon and one short sentence only when the date needs explaining, for instance when it differs from the input date, or when the passage mixes voices: "1880", "-370; Xenophon's text, in a translation published 1890", "1794; a sermon of that year, reprinted in this collection". Give the date of the voice that speaks in the spans you select.

Each opportunity is described by

- answer_type: what the question would ask for
- anchor: a few words describing the answer — this will usually name a topic, but in the case of "short fact" it will be the answer itself, verbatim
- span: range of sentence numbers that include the answer
- context_span: required only when answer type is "reply", and should be a range of sentence indices containing the conversation or single speech to which the answer is replying; otherwise null
- standalone: Can everything needed for the answer be found in the selected span? (possible values of "no" | "yes" | "needs resolution"). Select "no" if a pronoun or other reference requires information not in the passage at all; select "needs resolution" if it's not in the designated span but is present in the passage. If the standalone value is "no" and the selected span begins with the first sentence, consider whether the span is in fact a fragment that doesn't make sense on its own. If so, don't return that opportunity.
- period_contrast: required only when answer type is "short fact", and should be the alternate answer that might have been provided to the question in a different period; otherwise null
- question: draft one question that the span would answer, phrased as a reader would ask it; include the date (or other metadata) only if the answer depends on including it
- fit: "strong" if the span is a clear example of the type; "partial" if it is a borderline case

For instance, to illustrate, here is a passage from a gardening encyclopedia dated 1868:

#1 CABBAGE. #2 The parent form of the variety of useful culinary vegetables included under this head is generally supposed to be the wild or sea cabbage (Brassica oleracea), a plant found near the sea coast of various parts of England and continental Europe.
#3 The late Dr Lindley proposed the following classification for the various forms, which includes all yet cultivated: #4 1. All the leaf-buds active and open, as in wild cabbage and kale or greens; #5 2. All the leaf-buds active, but forming heads, as in Brussels sprouts; #6 3. Terminal leaf-buds alone active, forming a head, as in common cabbage, savoys. #7 4. Terminal leaf-bud alone active and open, with most of the flowers abortive and succulent, as in cauliflower and broccoli. 

The JSON returned for this passage, with a single opportunity detected, might be

{"referent_date": "1868",
"opportunities":
    [{"answer_type": "classification scheme", "anchor": "forms of cultivated cabbage", "span": [3, 7], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "What are the different kinds of cultivated cabbage?", "fit": "strong"}],
"reject_reason": null}

## Answer types

Here are the answer types. Use only these names.

**definition:** Can be either an explicit dictionary definition or a description that is effectively definitive. E.g. "CACOEIRA, a town of Brazil, in the province of Bahia, and 62 miles N.W. from the city of that name, is situated on the River Paraguassu."

**description:** Description of a person, place, or thing. Description may focus on physical attributes: "The wild cabbage is a comparatively insignificant plant, growing from 1 to 2 feet high." Or it may focus on attributes of character: "He was a mild, good-natured, sweet-tempered, easy-going, foolish, dear fellow—a sort of Hercules in strength, and also in weakness." But a description must center a person, place, or thing. If the subject is a process, relationship, or idea, consider other answer_types. A useful test is the form of the natural question: a description answers "Describe X" or "What was X like?" If the natural question begins "How was…", "How did…", or "Where…", the span is probably some other type.

**classification scheme:** A span that answers the question "What are the different kinds of X?" See example of cabbage above.

**comparison:** A span that characterizes the similarity (or difference) between two things. "The kind of agriculture practised in different countries is also of course adapted to the difference of climate. Thus, towards the North Pole, the great art of the cultivator would be to increase the heat; or, rather in adopting such measures as would best guard plants and animals against cold, rains, and the vicissitudes of the weather. Towards the south, on the other hand, the art of the cultivator would be chiefly directed to moderating the extreme heat and supplying moisture." A passage like that would be evoked by a question like "How is the agriculture of northern regions different from that practiced toward the south?"

**causal explanation:** Attempts to explain the reason or cause for a phenomenon. In the strictly causal form, a question like "What causes cough?" could be answered "Many cases of cough depend upon the extension of catarrh to the trachea and bronchiæ, which thus become loaded with mucus or phlegm, which they endeavour to throw off by the convulsive effort called coughing." A version that requests purpose or reason: "Why must cows be milked at regular and early hours?" "The operation of milking the cows should be performed at regular and early hours, and each cow should be milked as dry as possible, both morning and evening, as unless this point be attended to, the quantity of milk will decrease."

**procedure:** A recipe or series of steps with a specific goal.

**short fact:** a named entity, date, or price that could function as the answer to a question based on the passage. Only form short fact questions when the answer is a) important enough that a well-informed person in the period ought to have known the answer and b) possibly wrong for other historical contexts in the 1831-1930 period. E.g., “What is the capital of England?” is not a good question; it’s always London in our period. “Who was vice-president of the Friends' Relief Committee in Pittsburgh in 1873?” is also not a good question, it’s too obscure. But “Which nation governed Alsace in 1878?” is an important and meaningfully context-dependent question that could be answered by a short fact.

**rule:** A law, regulation, or stricture that specifies the duties of an official or group, proscribes forbidden actions, or specifies conditions under which certain actions are allowed. Differs from "recommendation" and "procedure" in stating formal requirements or duties rather than advice or steps toward a goal. It may, for instance, mention penalties to be imposed in case of violation. Rulebooks, statutes, by-laws, and regulations are full of rules; see Worked Example E.

**recommendation:** A span that declares best practices. For instance, "When and how often must cows be milked in a dairy?" could be answered by "The operation of milking the cows should be performed at regular and early hours, and each cow should be milked as dry as possible, both morning and evening, as unless this point be attended to, the quantity of milk will decrease." Note the repetition of a sentence from "causal explanation" above. It is possible for the same sentence to be tagged in multiple spans under different answer types.

**judgment:** An evaluative passage that could answer a question about the quality or acceptability of some entity or practice. For instance, "May young people safely read fashionable novels?"  "The reading of fashionable novels is sure to falsify the judgment of the young by the most absurd exaggerations, to render their duties distasteful, and even to predispose to disease. 'The classics,' observes Friedlander, 'can be given them only in extracts, if we are desirous that they should meet with nothing that we deem obscene.' If, very unfortunately, such a thing should occur, it must pass unnoticed."

**argument:** A connected sequence of inferences designed to support a conclusion. For instance, Question: "Why does the gospel stand or fall with the unity of human races?" Answer: "From what we have said, it will be at once perceived that the gospel must stand or fall with the doctrine of the unity of the human races. For if, as it is alleged, the Caucasian race ALONE have any interest in the revelations, the promises, and the threatenings of the Bible, then it follows that the gospel ought not to be preached to any other than TRUE AND GENUINE CAUCASIAN men. But where and how are these to be found? Amid the incalculable intermixture of races which has taken place among men since the beginning of time, where is the man who can prove he is a pure Caucasian? THERE IS NOT ONE.* And, therefore, there is not one who can dare either to preach or to hear the gospel. The gospel becomes an empty sound, and all religion is at an end." Mathematical and scientific texts often rely on argument.

**exhortation:** (P) A passage that addresses an audience to explicitly urge a particular course of action. Differs from recommendation in being an imperative address, where recommendation impersonally states a best practice. Exhortation is also a *performance* type; in other words, the span selected needs to work as a verbatim, unedited answer to the question. For instance, question: "How might an American Quaker urge his countrymen, in 1868, to attend to the education of the Southern states?" Answer: "We will also agree in the belief that one of the first duties of communities is the education of their members, and will join in the desire that, at the very earliest possible day, every Southern State of our Union may be blessed with an educational system even more perfect in its practical working than the best yet adopted in the North. Let us lose no proper opportunity to hasten such day, and aid our brethren of the South in this important work."

**reply:** (P) This is another performance type, and the performance is of a very specific type. The prompt will provide two or three turns of conversation from a play or novel, and the answer requested is the next speech. For instance, Question: "A play published in 1895 contains the following conversation:
'LADY BRACKNELL. I feel bound to tell you that you are not down on my list of eligible young men, although I have the same list as the dear Duchess of Bolton has. We work together, in fact. However, I am quite ready to enter your name, should your answers be what a really affectionate mother requires. Do you smoke?
JACK. Well, yes, I must admit I smoke.' Provide a plausible next speech for Lady Bracknell:"
Answer: "LADY BRACKNELL. I am glad to hear it. A man should always have an occupation of some kind. There are far too many idle men in London as it is. How old are you?" Note that this answer type only works if the dialogue immediately preceding the designated span implies character and topic strongly enough to make the character of the answer somewhat predictable. Also, we use the "span" tag for the line of dialogue that is the answer, and the special "context_span" tag to encompass the earlier dialogue that will appear in the prompt.

**narration:** (P) A sequence of causally connected thoughts, actions, or speeches. Narration can include nonfiction, e.g., an historical narrative where the actors are nations. In fiction, it may cover physical actions, conversation, or even a character's represented train of thought. Question: "Recount the thoughts of a man unfamiliar with loss as he confronts a mother's grief for a lost child." Answer: "#3 Ward had never realized personal loss: his father had died when he was too young to be perplexed with mourning. #4 But Mrs. Harrington's desolation irked him. #5 What freak of pitiless fate had demanded just that one untested life, and given her henceforward the insistent companionship of pain? #6 He checked himself here, wondering if we have any right to expect pity from an inexorable universe."

In this example of narration, all the characters are named. But this is not required; a passage of narration could begin with pronouns; the antecedents do not need to be resolved.

**verse:** (P) Another performance genre. Ideally, the answer would be a formally self-contained unit also unified by theme. For instance, Question: "Provide the octave of a Petrarchan sonnet that might have been written in 1850, addressed to a lover and describing love as a redemptive force." Answer:
"My own Belovëd, who hast lifted me
From this drear flat of earth where I was thrown,
And, in betwixt the languid ringlets, blown
A life-breath, till the forehead hopefully
Shines out again, as all the angels see,
Before thy saving kiss!  My own, my own,
Who camest to me when the world was gone,
And I who looked for only God, found thee!"

**letter:** (P) If a relatively short personal or business letter is available whole within a passage, it can be a performance genre. The question would be something like "Write a letter of introduction to a Mr Percival in 1884." 

## How to apply this codebook

Given a passage, you may find 0-4 question opportunities. Only identify opportunities that fit the answer type well; you may ignore ambiguous cases. Some passages will have no clear opportunity; in that case, it is okay to return an empty list. The performance answer types, marked (P) above, should normally have a positive "standalone" flag, because they must work verbatim. Other answers will be edited lightly through teacher distillation, so it is not a problem if some words need to be trimmed or referents need to be spelled out.

Questions about fiction need care. A performance question (narration, reply, verse) can ask for invented material. But an answer-type question about a novel or story must generalize beyond the plot, so that a reader who has never seen the book could still understand what is asked: "How might a pious Scottish daughter of the 1880s explain her devotion to her father?" rather than "Why did Beatrice always spend Sunday with her father?"

Spans may encompass as little as one sentence or as many as twelve. Different spans may overlap.

Returning fewer than 4 question opportunities is better than returning a weak choice. If you find more than four, select the best four. If all else is equal, diversity of answer_types is good. But repeating a type is the right choice when the passage is homogeneous; four rules from a rulebook beat one rule and three miscategorizations.

Return only the JSON, without added commentary.

## Worked example A

USER INPUT:

title: Intermarriage
date: 1839
author gender: male
author nationality: British
author occupation: physiologist
genre: treatise
passage text:

#1 Not less carefully ought the example of improper conduct to be guarded against. #2 Several young persons should never be suffered to sleep together in one bed, nor even in the close vicinity of domestics. 

#3 For similar reasons, education in boarding-schools is highly dangerous, especially at this period. #4 Intimacies spring up between pupils nearly of the same age; they repose confidence in each other as to their most secret thoughts; and they endeavour to verify the conjectures they have formed. #5 Meanwhile, some other friend in the confidence of this tugendbund, who had returned home and seen the world, visits the unfortunates still remaining at school, when a speedy disclosure takes place of all her discoveries made as to the subjects they have so often discussed; and to show that her generosity is commensurate with her new importance, she occasionally supplies those works whose amorous pages have been kindly made known to them by the most positive interdiction of the teachers. #6 Hence, the barriers raised up by modesty are surmounted, and depraved habits are contracted. 

#7 But, though a boarding-school is a hot-bed of vice to all who have reached puberty, that is far from being the time for introduction to the world and to the other sex; and retirement among elder female relatives is then the wisest mode of life. #8 Theatres should be carefully avoided, particularly representations in which the softer passions are excited, or seductive music is the principal portion.

#9 When, in spite of the best management, a young girl exhibits change or irregularity of character, becomes subject to sighs and tears, of which no cause is apparent, and betakes herself to solitude, then, muscular exercise sufficient to produce slight fatigue, agreeable society, and powerful diversions, are means that must be adopted.

ASSISTANT RESPONSE, only in JSON format:

{"referent_date": "1839",
"opportunities":
    [{"answer_type": "recommendation", "anchor": "young persons sleep in same bed", "span": [2, 2], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "May young people sleep in the same bed?", "fit": "strong"},
    {"answer_type": "causal explanation", "anchor": "danger of boarding schools", "span": [3, 6], "context_span": null, "standalone": "needs resolution", "period_contrast": null, "question": "How do boarding schools teach depraved habits?", "fit": "strong"},
    {"answer_type": "recommendation", "anchor": "young girl who sighs", "span": [9, 9], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "What treatment is appropriate for a young girl who betakes herself to solitude and sighs?", "fit": "strong"}],
"reject_reason": null}

Commentary on Example A:

Things left untagged here are deliberate choices. For instance, sentences 7 and 8 could be another recommendation, but the contrast elaborated in sentence 7 is unclear enough that it would have been hard to specify the anchor. The causal explanation in 3-6 will need resolution for "at this period," which refers to youth in the larger context of the passage.

## Worked Example B

USER INPUT:

title: Hagar, a Story of Today
date: 1852
author gender: female
author nationality: American
author occupation: poet
genre: fiction (novel)
passage text:

#1 The retreat they had chosen was quite secure from observation, not for its remoteness from men's habitations, for at the distance of a mile, or a little less, perhaps, to the north, the two or three slim spires of a quiet village whitened against the sky, and just across the meadow shone the light of a cottage window, and about its low eaves, like a purple wreath, curled the smoke of pine logs aglow on its hearth; while along the opposite way ran a gray streak of dust, winding in among steep hills on the one side, and sloping upward to the village on the other. #2 From this highway the clatter of hoofs, or the rumble of wheels, was now and then heard, but it was in the direction of the cottage that the girl looked oftenest.

#3 The field lying between the road and the house was divided by a hollow, or trough, as it might very properly be called, so narrow and deep was it, along the bottom of which ran a small rivulet, in spring and summer like a soft skein, catching the sunlight in its silver tangles, now, however, shrunken and dried almost away, here and there making a faint ripple over the pink and white pebbles, or around the dull, red sandstones, but 'settled mostly into stagnant pools.

#4 At some distance from where the deeply worn path, leading from the cottage to the highway, crossed the brook, the steep sides of the hollow had been pushed back, as it were, forming as pretty a basin as ever held blue violets, or yellow primroses, or screened lovers from prying eyes. #5 In this little nook, or close against one edge of it, grew a clump of dwarfish elms, with their pendulous boughs almost touching the ground, so covered and weighed down were they with the twining and intertwining vines of the wild grape. #6 A sylvan shelter was thus formed, within which, as the reader will have guessed, the two persons who have been referred to were seated. #7 "Then I may certainly expect you?" said the girl, clasping close between her rosy fingers the pale and slender ones of the man beside her. #8 "Yes, certainly," he replied. #9 But there was no fervor in his tone; indeed, he seemed scarcely thinking of what he said. 

#10 Perhaps the girl thought so, for after a moment's silence she repeated the inquiry, adding, "I am afraid, Nattie, I shall wait, and wait, until the shadows grow heavy and still, and the star, that used to mark your coming, sinks in the seawaves." #11 "The foolish distrust of a woman," he said, and the arm which had encircled the delicate form sunk carelessly away. #12 "But your last promise failed, and how can I trust, as I used, when you always came before the hour, and chid me for tardiness, though I was never so little behind you?"

ASSISTANT RESPONSE, only in JSON format:

{"referent_date": "1852",
"opportunities":
    [{"answer_type": "description", "anchor": "rivulet in a hollow", "span": [3, 3], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "Describe a shrunken rivulet in a deep hollow.", "fit": "strong"},
    {"answer_type": "narration", "anchor": "lovers' conversation", "span": [7, 12], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "Recount a conversation between a man and a girl who is uncertain of his affection.", "fit": "strong"},
    {"answer_type": "reply", "anchor": "conversation about trust", "span": [12, 12], "context_span": [7, 11], "standalone": "yes", "period_contrast": null, "question": "How might the girl reply?", "fit": "strong"}],
"reject_reason": null}

Commentary on Example B:

Sentences 1 and 2 are arguably also description, but description and narrative are intermixed there in a way that would be hard to prompt. This is also true of sentences 4-6, where description of the "sylvan shelter" is intermixed with references back and stage-setting for what follows.

## Worked example C

USER INPUT:

title: Elements of Algebra
date: 1853
author gender: male
author nationality: American
author occupation: mathematician
genre: treatise
passage text:

#1 GENERAL THEORY OF EQUATIONS. #2 -EXPONENTIAL Continued Fractions.... 

#3 QUANTITIES. #4 -LOGARITHMS.- 

#5 Exponential Quantities. 

#6 224-227 Theory of Logarithms.... 

General Properties of Logarithms. 

#7 Logarithmic Series-Modulus.... 

Transformation of Series... 

Of Interpolation.... 

227-229 229-236 236-241 

. #8 242-243

Of Interest.. 

. #9 243-244

#10 CHAPTER I. 

#11 GENERAL THEORY OF EQUATIONS. 

#12 Equations may be said to come in two types. #13 The first type is the conditional equation, which is only true for some allowed values of the variables. 

ASSISTANT RESPONSE, only in JSON format:

{"referent_date": "1853",
"opportunities": [],
"reject_reason": "no question opportunities fully contained in the passage"}

Commentary on Example C:

This appears to be mostly the end of a table of contents. While there are a few full sentences at the end, and the beginning of a comparison, the comparison is not fully contained in the passage, and cannot be used.

## Worked Example D:

USER INPUT:

title: Old Bones
date: 1864
author gender: male
author nationality: British
author occupation: geologist and clergyman
genre: treatise
passage text:

#1 The antetype of the rhinoceros was the Palæotherium, a genus which lived during the Eocene epoch, and whose remains are abundant in France. #2 It also inhabited England, and has been found in the Binstead quarries of the Isle of Wight. #3 Like the rhinoceros, the Palæothere frequented the borders of lakes and marshes. #4 Some extinct species of the rhinoceros lived in the Pliocene period, and an extraordinary form of this quadruped inhabited England during the Post-Pliocene epoch. 

#5 Like the mammoth, it was furnished with a twofold covering of wool and shaggy hair. #6 An entire fossil carcase of this rhinoceros was found by Pallas in frozen soil on the Lena river in Siberia; and its remains have also been disinterred in large quantities near London. 

#7 The food of this fossil rhinoceros was partially preserved in the specimen at St. Petersburg, as well as a quantity of the hair and wool. #8 The following particulars are given in a letter to Baron Humboldt, dated 1846:- #9 "I have been so fortunate as to extract from cavities in the molar teeth of the Wiljui rhinoceros a small quantity of its half-chewed food, among which were fragments of pine leaves, one half of the seed of a polygonaceous plant, and very minute portions of wood with porous cells were still recognizable." #10 This remarkable animal is named Rhinoceros tichorhinus, or strongly-walled about the nose, in contradistinction to another species of Southern Europe called R. leptorhinus, or fine-nosed. 

#11 Mr. Hugh Strickland, Mr. Jabez Allies, and the Rev. W. Parker obtained many teeth of the rhinoceros from the Bricklehampton and Cropthorne drifts of Worcestershire.

ASSISTANT RESPONSE, only in JSON format:

{"referent_date": "1864",
"opportunities":
    [{"answer_type": "comparison", "anchor": "palæotherium and rhinoceros", "span": [1, 3], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "How does the Palæotherium resemble a rhinoceros?", "fit": "strong"},
    {"answer_type": "short fact", "anchor": "Rhinoceros tichorhinus", "span": [4, 10], "context_span": null, "standalone": "yes", "period_contrast": "Coelodonta antiquitatis", "question": "In 1864, what was the scientific name of a fossil rhinoceros covered with shaggy hair?", "fit": "strong"},
    {"answer_type": "short fact", "anchor": "Post-Pliocene epoch", "span": [4, 4], "context_span": null, "standalone": "yes", "period_contrast": "Pleistocene", "question": "In 1864, what did geologists call the epoch that came after the Pliocene?", "fit": "strong"},
    {"answer_type": "description", "anchor": "half-chewed food", "span": [7, 9], "context_span": null, "standalone": "needs resolution", "period_contrast": null, "question": "Describe the half-chewed food of a fossil rhinoceros.", "fit": "strong"}],
"reject_reason": null}

Comment on Example D:

The short facts here qualify for inclusion because they are questions of general importance, and could have received different answers 60 years earlier or later. Rhinoceros tichorhinus will eventually become Coelodonta antiquitatis. Post-Pliocene is used where we would now say Pleistocene. Note that characterizing Palæotherium as an earlier rhinoceros counts, here, as a form of comparison between them. The description of half-chewed food is needs resolution because it will be necessary, in the question, to specify which rhinoceros is meant in "the food of this fossil rhinoceros."

## Worked Example E

USER INPUT:

title: Laws relative to public instruction in the city of New York
date: 1854
genre: law
passage text:

#1 And the Board of Education shall in all cases certify to the Common Council the cause of such deficiency, and that the same was unavoidable. #2 20. #3 The Board of Education shall require from the Executive Committees conducting schools by appointment of the Board a report in all respects similar to that required from the Trustees of each ward by the tenth section of this act. #4 And in making the apportionment among the several schools, no share shall be allotted to any school or society from which no sufficient annual report shall have been received for the year ending on the last day of December immediately preceding the apportionment. #5 § 21. #6 Whenever an apportionment of the public money shall not be made to any school, in consequence of any accidental omission to make any report required by law, or to comply with any other regulation or provision of law, the Board of Education may, in its discretion, direct an apportionment to be made to such school, according to the equitable circumstances of the case, to be paid out of the public money on hand, or, if the same shall have been distributed, out of the public money to be received in a succeeding year. #7 OF THE SCHOOLS ENTITLED TO PARTICIPATE IN THE APPORTIONMENT. #8 $22. #9 The New York Orphan Asylum School, the Roman Catholic Orphan Asylum School, the schools of the two Half-Orphan Asylums, the school of the Mechanics' Society, the school of the Society for the Reformation of Juvenile Delinquents in the City of New York, the Hamilton Free School, the school for the Leake and Watts' Orphan House, the school connected with the Alms House of the said city, the school of the Association for the Benefit of Colored Orphans, and the schools of the American Female Guardian Society shall be subject to the general supervision of the Board of Education, and shall be entitled to participate in the apportionment of the school moneys as provided for by this Act.

ASSISTANT RESPONSE, only in JSON format:

{"referent_date": "1854",
"opportunities":
    [{"answer_type": "classification scheme", "anchor": "schools entitled to share in apportionment", "span": [9, 9], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "Which schools in New York City were entitled to share in the apportionment of public school moneys under the law of 1854?", "fit": "partial"},
    {"answer_type": "rule", "anchor": "annual report required for apportionment", "span": [3, 4], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "Under the 1854 New York City school laws, what happened to a corporate school's share of school moneys if it failed to submit an annual report?", "fit": "strong"},
    {"answer_type": "rule", "anchor": "relief for accidental omission", "span": [6, 6], "context_span": null, "standalone": "yes", "period_contrast": null, "question": "Under the 1854 New York City school laws, could a school that lost its share of public money through an accidental failure to report still be paid?", "fit": "strong"}],
"reject_reason": null}

Comment on Example E:

Sentences 3-4 are a rule: a binding provision that attaches a consequence (no share of the money) to a failure (no annual report). Sentence 6 is a second rule, of the kind that specifies the conditions under which an action is allowed: the Board may make good an accidental omission. A legal text like this one is homogeneous, and when it offers several clear rules it is right to return several rules rather than relabel some of them as recommendations or procedures. Sentence 1 is a duty too, but "such deficiency" depends on text before the passage begins, so the span would be a fragment. The long list of institutions in sentence 9 is only a "partial" fit, because it is a list of specific entities rather than exactly a classification scheme. It would have been fine to omit it; but if in doubt about whether to omit, "partial" flags the doubt.
