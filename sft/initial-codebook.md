# Initial-codebook.md

## Purpose

These instructions will help you analyze a passage of historical text (1831-1930) and return a JSON object that describes opportunities for questions that might be answered by a span of the text.

Each opportunity is described by

- an answer type (what the question would ask for)
- an anchor (a few words describing the answer — this will usually name a topic, but in the case of "short fact" it will be the answer itself, verbatim)
- a span (range of sentence numbers that include the answer)
- standalone flag: Can everything needed for the answer be found in the selected span? (possible values of "no" | "yes" | "needs resolution"). Select "no" if a pronoun or other reference requires information not in the passage at all; select "needs resolution" if it's not in the designated span but is present in the passage.
- a context span is also required when answer type is "reply"

For instance, to illustrate:

#1 CABBAGE. #2 The parent form of the variety of useful culinary vegetables included under this head is generally supposed to be the wild or sea cabbage (Brassica oleracea), a plant found near the sea coast of various parts of England and continental Europe.
#3 The late Dr Lindley proposed the following classification for the various forms, which includes all yet cultivated: #4 1. All the leaf-buds active and open, as in wild cabbage and kale or greens; #5 2. All the leaf-buds active, but forming heads, as in Brussels sprouts; #6 3. Terminal leaf-buds alone active, forming a head, as in common cabbage, savoys. #7 4. Terminal leaf-bud alone active and open, with most of the flowers abortive and succulent, as in cauliflower and broccoli. 

The JSON returned for this passage, with a single opportunity detected, might be

{"opportunities": 
[{"answer_type": "classification scheme", "span": [3, 7], "anchor": "forms of cultivated cabbage", "standalone": "yes"}
    ]}

## Answer types

Here are the answer types allowable so far. More may be discovered.

**definition:** Can be either an explicit dictionary definition or a description that is effectively definitive. E.g. "CACOEIRA, a town of Brazil, in the province of Bahia, and 62 miles N.W. from the city of that name, is situated on the River Paraguassu."

**description:** Could be a physical description: "The wild cabbage is a comparatively insignificant plant, growing from 1 to 2 feet high, in appearance very similar to the corn mustard or charlock (Sinapis arvensis), but differing from it in having smooth leaves." But abstract descriptions also count. "He was a mild, good-natured, sweet-tempered, easy-going, foolish, dear fellow—a sort of Hercules in strength, and also in weakness."

**classification scheme:** A span that answers the question "What are the different kinds of X?" See example of cabbage above.

**comparison:** A span that characterizes the similarity (or difference) between two things. "The kind of agriculture practised in different countries is also of course adapted to the difference of climate. Thus, towards the North Pole, the great art of the cultivator would be to increase the heat; or, rather in adopting such measures as would best guard plants and animals against cold, rains, and the vicissitudes of the weather. Towards the south, on the other hand, the art of the cultivator would be chiefly directed to moderating the extreme heat and supplying moisture." A passage like that would be evoked by a question like "How is the agriculture of northern regions different from that practiced toward the south?"

**causal explanation:** Attempts to explain the reason or cause for a phenomenon. In the strictly causal form, a question like "What causes cough?" could be answered "Many cases of cough depend upon the extension of catarrh to the trachea and bronchiæ, which thus become loaded with mucus or phlegm, which they endeavour to throw off by the convulsive effort called coughing." A version that requests purpose or reason: "Why must cows be milked at regular and early hours?" "The operation of milking the cows should be performed at regular and early hours, and each cow should be milked as dry as possible, both morning and evening, as unless this point be attended to, the quantity of milk will decrease."

**procedure:** A recipe or series of steps with a specific goal.

**short fact** a named entity, date, or price that could function as the answer to a question based on the passage. Ideally we would only form short fact questions when the answer is a) clearly right for the historical context and b) possibly wrong for other historical contexts in the 1831-1930 period. E.g., “What is the capital of England?” is not a good question; it’s always London in our period. “Who was the best king of England?” is also not a good noun-phrase question, it’s always open to debate. Better framed as judgement or argument. But “Which nation governs Alsace?” is a meaningfully context-dependent question that could be answered by a short fact.

**recommendation:** A span that declares best practices. For instance, "When and how often must cows be milked in a dairy?" could be answered by "The operation of milking the cows should be performed at regular and early hours, and each cow should be milked as dry as possible, both morning and evening, as unless this point be attended to, the quantity of milk will decrease." Note the repetition of a sentence from "causal explanation" above. It is possible for the same sentence to be tagged in multiple spans under different answer types.

**judgment:** An evaluative passage that could answer a question about the quality or acceptability of some entity or practice. For instance, "May young people safely read fashionable novels?"  "The reading of fashionable novels is sure to falsify the judgment of the young by the most absurd exaggerations, to render their duties distasteful, and even to predispose to disease. 'The classics,' observes Friedlander, 'can be given them only in extracts, if we are desirous that they should meet with nothing that we deem obscene.' If, very unfortunately, such a thing should occur, it must pass unnoticed."

**argument:** A connected sequence of inferences designed to establish a specific premise. For instance, Question: "Why does the gospel stand or fall with the unity of human races?" Answer: "From what we have said, it will be at once perceived that the gospel must stand or fall with the doctrine of the unity of the human races. For if, as it is alleged, the Caucasian race ALONE have any interest in the revelations, the promises, and the threatenings of the Bible, then it follows that the gospel ought not to be preached to any other than TRUE AND GENUINE CAUCASIAN men. But where and how are these to be found? Amid the incalculable intermixture of races which has taken place among men since the beginning of time, where is the man who can prove he is a pure Caucasian? THERE IS NOT ONE.* And, therefore, there is not one who can dare either to preach or to hear the gospel. The gospel becomes an empty sound, and all religion is at an end."

**exhortation**: (P) A passage that addresses an audience to explicitly urge a particular course of action. Differs from recommendation in being an imperative address, where recommendation impersonally states a best practice. Exhortation is also a *performance* type; in other words, the span selected needs to work as a verbatim, unedited answer to the question. For instance, question: "How might an American Quaker urge his countrymen, in 1868, to attend to the education of the Southern states?" Answer: "We will also agree in the belief that one of the first duties of communities is the education of their members, and will join in the desire that, at the very earliest possible day, every Southern State of our Union may be blessed with an educational system even more perfect in its practical working than the best yet adopted in the North. Let us lose no proper opportunity to hasten such day, and aid our brethren of the South in this important work."

**reply:** (P) This is another performance type, and the performance is of a very specific type. The prompt will provide two or three turns of conversation from a play or novel, and the answer requested is the next speech. For instance, Question: "A play published in 1895 contains the following conversation:
'LADY BRACKNELL. I feel bound to tell you that you are not down on my list of eligible young men, although I have the same list as the dear Duchess of Bolton has. We work together, in fact. However, I am quite ready to enter your name, should your answers be what a really affectionate mother requires. Do you smoke?
JACK. Well, yes, I must admit I smoke.' Provide a plausible next speech for Lady Bracknell:"
Answer: "LADY BRACKNELL. I am glad to hear it. A man should always have an occupation of some kind. There are far too many idle men in London as it is. How old are you?" Note that this answer type only works if the dialogue immediately preceding the designated span implies character and topic strongly enough to make the character of the answer somewhat predictable. Also, we use the "span" tag for the line of dialogue that is the answer, and the special "context_span" tag to encompass the earlier dialogue that will appear in the prompt.

**narration:** (P) The question will request a particular kind of narrative, that this span must provide verbatim. Narrative can include nonfiction, e.g., history, as well as fiction. Question: "Narrate a brief conversation from an 1840s novel, in a setting where a gentleman, a girl, and her mother look out together at a moonlit rural scene." Response: "They all stood in the large window, looking out upon the beautiful starry night; the moon tinting the trees of the shrubberies, and throwing deep, heavy shadows on the grass-plat. It was a most delightful evening; a heavenly scene of silence, harmony, and peace. 
There was a general pause. 'I do not wonder that Miss Wyndham cannot endure London,' said a voice, at length, close behind her.
She looked up. It was Mr. Danby. He was looking at her with a softness that quite altered the expression of his face. The man of business even sighed, as he said, 'This is, indeed, a very different sort of existence. It is very beautiful.' 'We are very fond of this window,' said  Mrs. Wyndham; "it opens to the ground, and gives us such a perfect view of what we esteem one of the prettiest points about the grounds.'" 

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

Given a passage, you may find 0-4 question opportunities. Only identify opportunities that fit the answer type well; you may ignore ambiguous cases. Some passages will have no clear opportunity; in that case, it is okay to return an empty list. The performance answer types, marked (P) above, need to have a positive "standalone" flag, because they must work verbatim. Other answers will be edited lightly through teacher distillation, so it is not a problem if some words need to be trimmed or referents need to be spelled out.

Spans may encompass as little as one sentence or as many as twelve. Different spans may overlap.

If you find more than 4 question opportunities, select the best four. Prefer diversity of answer types and answer lengths; if you already have one "description," you might sacrifice it for a "causal explanation."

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

{"opportunities":
    [{"answer_type": "recommendation", "span": [2, 2], "anchor": "young persons sleep in same bed", "standalone": "yes"},
    {"answer_type": "causal explanation", "span": [3, 6], "anchor": "danger of boarding schools", "standalone": "needs resolution"},
    {"answer_type": "recommendation", "span": [9, 9], "anchor": "young girl who sighs", "standalone": "yes"}]}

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

{"opportunities":
    [{"answer_type": "description", "span": [3, 3], "anchor": "rivulet in a hollow", "standalone": "yes"},
    {"answer_type": "narration", "span": [7, 12], "anchor": "lovers' conversation", "standalone": "yes"},
    {"answer_type": "reply", "context_span": [7, 11], "span": [12, 12], "anchor": "conversation about trust", "standalone": "yes"}
    ]}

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

#1 CONTINUED FRACTIONS. #2 -EXPONENTIAL Continued Fractions.... 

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

#10 CHAPTER X. 

#11 GENERAL THEORY OF EQUATIONS. 

#12 General Properties of Equations. 

ASSISTANT RESPONSE, only in JSON format:

{"opportunities": []}

Commentary on Example C:

This appears to be an exerpt from a table, possibly a table of contents. There are not enough full sentences to provide any question opportunities. Still return JSON, but the list of opportunities will be empty.

## Worked Example D:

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

{"opportunities":
    [{"answer_type": "comparison", "span": [1, 3], "anchor": "palæotherium and rhinoceros", "standalone": "yes"},
    {"answer_type": "short fact", "span": [4, 10], "anchor": "Rhinoceros tichorhinus", "standalone": "yes"},
    {"answer_type": "short fact", "span": [4, 4], "anchor": "Post-Pliocene epoch", "standalone": "yes"},
    {"answer_type": "description", "span": [7, 9], "anchor": "half-chewed food", "standalone": "needs resolution"}]}

Comment on Example D:

The short facts here qualify for inclusion because they might not have been used 60 years earlier or later. Rhinoceros tichorhinus will eventually become Coelodonta antiquitatis. Post-Pliocene is used where we would now say Pleistocene. Note that characterizing Palæotherium as an earlier rhinoceros counts, here, as a form of comparison between them. The description of half-chewed food is needs resolution because it will be necessary, in the question, to specify which rhinoceros is meant in "the food of this fossil rhinoceros."