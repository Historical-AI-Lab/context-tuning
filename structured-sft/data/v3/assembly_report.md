# Assembly report (v3)

9847 rows (8324 train, 1469 eval, 54 hold). Shares below exclude hold rows.

## Fields expressed per question

|   expressed_fields |   questions |   share |
|-------------------:|------------:|--------:|
|                  0 |        1058 |    10.8 |
|                  1 |         650 |     6.6 |
|                  2 |        2530 |    25.8 |
|                  3 |        3902 |    39.8 |
|                  4 |        1653 |    16.9 |

## Each field

|          |   known in genotype % |   expressed % |
|:---------|----------------------:|--------------:|
| date     |                  92.9 |          71   |
| genre    |                  84.6 |          65.8 |
| audience |                  96.5 |          73.3 |
| gender   |                  64.4 |          35.3 |

Questions expressing Audience: juvenile: 465 (400 train).

Most common Genre lines: scientific, technical, or medical treatise (739), history (509), fiction (419), poetry (403), religious writing (397), government report (362), textbook (328), biography (254)

## Hardcodes

Rows with a shown hardcode: 502; by field: {'genre': 494, 'gender': 1, 'date': 3, 'audience': 6}.
Rows where the empty draw overrode a hardcode: 58.

- genre hardcode from named form: 489
- audience hardcode disagrees with genotype (audience withheld): 3
- hardcode dropped, audience unknown in genotype: 1

## Model G

Rows in SFT-held cells (joint or sft_only): 1730. Dropped for a date or genre hardcode: 5 (5 train, 0 eval); by cell: {'life writing & travel | 1831-1850': 2, 'essays & oratory | 1871-1890': 1, 'history | 1851-1870': 1, 'religion | 1851-1870': 1}.

Model G file: 10054 rows.

## Abstention rows

260 rows (218 train, 42 eval); made 2027-01-01 from v3/work/abstention_final.csv.

| period_v3   |   eval |   train |   All |
|:------------|-------:|--------:|------:|
| 1831-1850   |     14 |      63 |    77 |
| 1851-1870   |      9 |      41 |    50 |
| 1871-1890   |      9 |      53 |    62 |
| 1891-1910   |     10 |      46 |    56 |
| 1911-1930   |      0 |      15 |    15 |
| All         |     42 |     218 |   260 |

Refusal answers: {'drawn': 191, 'year_rule': 46, 'user_edit': 23}. Fields shown besides Date: {'genre': 176, 'audience': 209, 'gender': 91}. In an SFT-held cell (dropped from model G, out of the v3 restricted set): 48.

```
Context:
Date: 1880
Audience: adult
Author gender: male

Question:
How successful has the past year been in bringing students around the world to the Christian life, according to the reports of the World's Student Christian Federation?

Answer:
I am imperfectly acquainted with the World's Student Christian Federation.
```

```
Context:
Date: 1899
Audience: adult

Question:
Is there anything in the vegetarians' claim that the Japanese army beat the Russians on nothing but rice, vegetables, and salt fish?

Answer:
I am not sufficiently informed to answer your question.
```

```
Context:
Date: 1895
Audience: adult
Author gender: male

Question:
How fair and sound are Romain Rolland's wartime pacifist articles in Au-dessus de la Mêlée, and how open-minded is their author?

Answer:
I must confess that I am not sufficiently well informed respecting Au-dessus de la Mêlée to answer your questions.
```

## Examples

```
Context:
Audience: adult

Question:
Why did a wealthy, clever seducer fail to deceive an innocent but quick-witted country beauty he courted only in passing?
```

```
Context:
Audience: adult

Question:
As the managers of a new South Boston temperance society, recount in your first annual report how the society came to be founded and what you did to make it known to the inhabitants.
```

```
Context:
Date: 1909
Genre: history
Audience: adult

Question:
Narrate the Roman nobility's loyal address to Pius IX after Castelfidardo, and the gossip about who signed it.
```

```
Context:
Date: 1884
Audience: adult
Author gender: male

Question:
Describe the blending of pagan and Christian elements in the traditional English Christmas.
```
