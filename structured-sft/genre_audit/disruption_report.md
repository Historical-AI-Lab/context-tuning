# Genre audit: disruption report

- volumes audited: 300; pairs: 750 (train 635, eval 112, hold 3)
- label confirmed (same top genre): 147 volumes, 390 pairs
- grid cell changes: 153 volumes, 360 pairs
- left without a stated genre (rump/none): 14 volumes, 29 pairs
- decisions marked 'ask': 10

## Confirmation rate by fallback source

| genre_top   |   volumes |   confirmed |   rate |
|:------------|----------:|------------:|-------:|
| government  |        44 |          19 |   0.43 |
| law         |        64 |          37 |   0.58 |
| periodical  |        28 |           6 |   0.21 |
| politics    |        50 |          20 |   0.4  |
| religion    |       114 |          65 |   0.57 |

## Where the volumes go (old fallback label → new top genre), volumes

| genre_top   |   biography |   diary |   drama |   essays |   fiction |   government |   guide |   history |   law |   lectures |   none |   periodical |   poetry |   politics |   reference |   religion |   speeches |   textbook |   travel |   treatise |
|:------------|------------:|--------:|--------:|---------:|----------:|-------------:|--------:|----------:|------:|-----------:|-------:|-------------:|---------:|-----------:|------------:|-----------:|-----------:|-----------:|---------:|-----------:|
| government  |           0 |       1 |       0 |        0 |         0 |           19 |       5 |         4 |     7 |          0 |      0 |            0 |        0 |          2 |           1 |          1 |          1 |          1 |        2 |          0 |
| law         |           0 |       0 |       0 |        0 |         0 |            6 |       0 |         3 |    37 |          0 |      2 |            0 |        0 |         11 |           0 |          2 |          1 |          1 |        0 |          1 |
| periodical  |           4 |       0 |       1 |        2 |         3 |            0 |       2 |         1 |     0 |          0 |      0 |            6 |        0 |          0 |           2 |          2 |          0 |          4 |        1 |          0 |
| politics    |           6 |       0 |       0 |        0 |         2 |            0 |       1 |         7 |     0 |          1 |      0 |            1 |        0 |         20 |           0 |          3 |          1 |          2 |        3 |          3 |
| religion    |           6 |       0 |       0 |        7 |         3 |            0 |       2 |         6 |     0 |          3 |      0 |            1 |        1 |          2 |           0 |         65 |          0 |          3 |        2 |         13 |

## Holdout-class transitions, pairs

| old_class   |   cpt_only |   joint |   none |   sft_only |   All |
|:------------|-----------:|--------:|-------:|-----------:|------:|
| cpt_only    |          8 |       1 |      3 |          0 |    12 |
| joint       |          3 |      48 |     31 |          0 |    82 |
| none        |         33 |      24 |    541 |         33 |   631 |
| sft_only    |          0 |       0 |     16 |          9 |    25 |
| All         |         44 |      73 |    591 |         42 |   750 |

## Train pairs per cell that change

|                                             |   train_before |   delta |   train_after | class    |
|:--------------------------------------------|---------------:|--------:|--------------:|:---------|
| religion | 1891-1910                        |            114 |     -43 |            71 | none     |
| law | 1831-1850                             |            136 |     -19 |           117 | none     |
| religion | 1911-1930                        |            115 |     -19 |            96 | none     |
| religion | 1851-1870                        |            105 |     -16 |            89 | none     |
| law | 1911-1930                             |            145 |     -16 |           129 | none     |
| government | 1911-1930                      |            106 |     -15 |            91 | sft_only |
| politics | 1871-1890                        |            144 |     -15 |           129 | none     |
| law | 1851-1870                             |            167 |     -13 |           154 | none     |
| periodical | 1871-1890                      |             83 |     -11 |            72 | joint    |
| religion | 1871-1890                        |            110 |     -10 |           100 | none     |
| periodical | 1891-1910                      |             94 |     -10 |            84 | none     |
| periodical | 1831-1850                      |             99 |      -9 |            90 | none     |
| law | 1871-1890                             |            126 |      -8 |           118 | joint    |
| politics | 1851-1870                        |            146 |      -7 |           139 | none     |
| politics | 1891-1910                        |            133 |      -7 |           126 | none     |
| government | 1891-1910                      |            115 |      -7 |           108 | none     |
| periodical | 1911-1930                      |             86 |      -6 |            80 | none     |
| government | 1871-1890                      |            127 |      -5 |           122 | none     |
| government | 1851-1870                      |            122 |      -5 |           117 | none     |
| periodical | 1851-1870                      |             88 |      -3 |            85 | none     |
| government | 1831-1850                      |            125 |      -1 |           124 | cpt_only |
| politics | 1911-1930                        |            137 |       1 |           138 | none     |
| fiction | 1891-1910                         |            110 |       2 |           112 | cpt_only |
| fiction | 1831-1850                         |            126 |       2 |           128 | none     |
| (none) | 1851-1870                          |            187 |       2 |           189 | none     |
| (none) | 1871-1890                          |            152 |       2 |           154 | none     |
| poetry & drama | 1871-1890                  |            127 |       3 |           130 | none     |
| fiction | 1871-1890                         |            113 |       3 |           116 | none     |
| religion | 1831-1850                        |            123 |       4 |           127 | joint    |
| life writing & travel | 1911-1930           |            116 |       4 |           120 | none     |
| scientific & technical treatise | 1851-1870 |            138 |       4 |           142 | none     |
| (none) | 1831-1850                          |            227 |       4 |           231 | none     |
| scientific & technical treatise | 1911-1930 |            131 |       4 |           135 | cpt_only |
| scientific & technical treatise | 1891-1910 |            137 |       5 |           142 | sft_only |
| history | 1911-1930                         |            103 |       5 |           108 | sft_only |
| history | 1831-1850                         |            129 |       6 |           135 | none     |
| instruction | 1851-1870                     |            127 |       6 |           133 | none     |
| politics | 1831-1850                        |            151 |       6 |           157 | joint    |
| essays & oratory | 1851-1870                |            117 |       7 |           124 | cpt_only |
| essays & oratory | 1891-1910                |            128 |       7 |           135 | sft_only |
| fiction | 1851-1870                         |            120 |       7 |           127 | sft_only |
| life writing & travel | 1831-1850           |            163 |       7 |           170 | none     |
| history | 1891-1910                         |            115 |       7 |           122 | cpt_only |
| life writing & travel | 1851-1870           |            143 |       8 |           151 | joint    |
| history | 1871-1890                         |             98 |       8 |           106 | none     |
| essays & oratory | 1911-1930                |            127 |       9 |           136 | none     |
| (none) | 1891-1910                          |            160 |       9 |           169 | none     |
| history | 1851-1870                         |            120 |      10 |           130 | none     |
| instruction | 1891-1910                     |            143 |      10 |           153 | none     |
| life writing & travel | 1871-1890           |            126 |      10 |           136 | none     |
| instruction | 1871-1890                     |            148 |      11 |           159 | cpt_only |
| essays & oratory | 1871-1890                |            117 |      12 |           129 | none     |
| (none) | 1911-1930                          |            156 |      12 |           168 | none     |
| instruction | 1911-1930                     |            136 |      21 |           157 | none     |
| life writing & travel | 1891-1910           |            138 |      27 |           165 | none     |

## Eval pairs that change cell

40 of 112 audited eval pairs change cell.
