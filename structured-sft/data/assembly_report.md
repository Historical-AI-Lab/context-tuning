# Assembly report

9847 rows (8324 train, 1469 eval, 54 hold). Shares below exclude hold rows.

## Fields expressed per question

|   expressed_fields |   questions |   share |
|-------------------:|------------:|--------:|
|                  0 |        1033 |    10.5 |
|                  1 |         402 |     4.1 |
|                  2 |        2138 |    21.8 |
|                  3 |        4201 |    42.9 |
|                  4 |        2019 |    20.6 |

## Each field

|          |   known in genotype % |   expressed % |
|:---------|----------------------:|--------------:|
| date     |                 100   |          76.7 |
| genre    |                  88.3 |          68.5 |
| audience |                  99.9 |          76   |
| gender   |                  69   |          37.7 |

Questions expressing Audience: juvenile: 313 (265 train).

Most common Genre lines: scientific, technical, or medical treatise (597), history (543), government report (498), poetry (414), fiction (333), religious writing (314), textbook (304), practical guide (278)

## Hardcodes

Rows with a shown hardcode: 513; by field: {'genre': 507, 'gender': 1, 'date': 3, 'audience': 4}.
Rows where the empty draw overrode a hardcode: 59.

- genre hardcode from named form: 502
- audience hardcode disagrees with genotype (audience withheld): 6

## Model G

Rows in SFT-held cells (joint or sft_only): 1765. Dropped for a date or genre hardcode: 94 (80 train, 14 eval); by cell: {'poetry & drama | 1911-1930': 86, 'religion | 1831-1850': 5, 'life writing & travel | 1851-1870': 3}.

Model G file: 9753 rows.

## Examples

```
Context:
Audience: adult

Question:
Why did a wealthy, clever seducer fail to deceive an innocent but quick-witted country beauty he courted only in passing?
```

```
Context:
Genre: journal of a learned society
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
