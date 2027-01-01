# Holdout cells v2: counts (2026-12-30)

Design: holdout_cells_v2.yaml (holdouts_v2.py). The v1 report is data/holdouts_report.md.
Excluded genres (no held cells): periodical, poetry & drama. Variant lone_s; seed 20261230.

## Training sets

| set | pairs |
|---|---:|
| eval | 1469 |
| SFT full | 8324 |
| SFT restricted (minus S cells) | 6838 |
| SFT matched (same size, proportional) | 6838 |
| of SFT full, in grid cells | 7413 |

## Classes

| class | cells | train pairs | mean per cell | eval pairs |
|---|---:|---:|---:|---:|
| joint | 6 | 763 | 127.2 | 143 |
| sft_only | 6 | 723 | 120.5 | 129 |
| cpt_only | 6 | 757 | 126.2 | 127 |
| grid (all 60 cells) | 60 | 7413 | 123.5 | 1314 |

Held out of SFT (S = J + S-only): 1486 train, 272 eval pairs. Held out of CPT (C = J + C-only): 1520 train, 270 eval pairs.

## Eval pairs by cell (train in parentheses)

| genre | 1831-1850 | 1851-1870 | 1871-1890 | 1891-1910 | 1911-1930 | type |
|---|---:|---:|---:|---:|---:|---|
| essays & oratory | 25 (143) | 22 (124) **C** | 24 (129) **J** | 24 (135) | 25 (136) | JC |
| fiction | 22 (128) | 23 (127) | 20 (116) | 19 (112) | 16 (94) **S** | S |
| government | 22 (124) | 20 (117) **S** | 21 (122) | 20 (108) | 19 (91) **C** | CS |
| history | 28 (135) | 23 (130) **J** | 17 (106) **C** | 21 (122) | 20 (108) | JC |
| instruction | 30 (164) **J** | 22 (133) | 27 (159) | 28 (153) | 25 (157) | J |
| law | 24 (117) | 30 (154) | 22 (118) **S** | 23 (131) **J** | 26 (129) | JS |
| life writing & travel | 32 (170) **S** | 25 (151) | 23 (136) | 27 (165) **C** | 21 (120) | CS |
| periodical | 16 (90) | 15 (85) | 15 (72) | 14 (84) | 15 (80) | — |
| poetry & drama | 21 (114) | 21 (121) | 22 (130) | 22 (126) | 17 (97) | — |
| politics | 22 (157) **C** | 26 (139) | 25 (129) | 20 (126) | 23 (138) **J** | JC |
| religion | 19 (127) | 16 (89) **S** | 16 (100) | 20 (71) **J** | 16 (96) | JS |
| scientific & technical treatise | 20 (114) **C** | 24 (142) | 26 (145) | 24 (142) | 23 (135) **S** | CS |

J = held out of both SFT and CPT; S = SFT only; C = CPT only. Type: the genre's held cells (JC, JS, CS, or a lone J/S/C).
