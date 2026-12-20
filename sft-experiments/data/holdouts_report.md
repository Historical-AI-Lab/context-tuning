# Stage 1b holdouts report

Pairs 9847; held (ChronoLogic) 54 pairs, 24 volumes; author groups 3657.

| set | pairs |
|---|---:|
| eval | 1469 |
| SFT full | 8324 |
| SFT restricted (minus S) | 6847 |
| SFT matched | 6847 |

## Eval pairs by cell (train in parentheses)

| genre | 1831-1850 | 1851-1870 | 1871-1890 | 1891-1910 | 1911-1930 |
|---|---:|---:|---:|---:|---:|
| (unassigned) | 40 (227) | 33 (187) | 27 (152) | 28 (160) | 27 (156) |
| essays & oratory | 25 (143) | 21 (117) **C** | 21 (117) | 22 (128) **S** | 22 (127) |
| fiction | 22 (126) | 21 (120) **S** | 20 (113) | 19 (110) **C** | 16 (94) |
| government | 22 (125) **C** | 21 (122) | 22 (127) | 20 (115) | 19 (106) **S** |
| history | 23 (129) | 21 (120) | 17 (98) | 21 (115) **C** | 18 (103) **S** |
| instruction | 28 (160) **S** | 22 (127) | 26 (148) **C** | 25 (143) | 24 (136) |
| law | 24 (136) | 30 (167) | 22 (126) **J** | 23 (131) | 26 (145) |
| life writing & travel | 29 (163) | 25 (143) **J** | 22 (126) | 25 (138) | 21 (116) |
| periodical | 18 (99) | 16 (88) | 15 (83) **J** | 17 (94) | 15 (86) |
| poetry & drama | 21 (118) | 21 (121) | 22 (127) | 22 (126) | 17 (97) **J** |
| politics | 27 (151) **J** | 26 (146) | 26 (144) | 24 (133) | 25 (137) |
| religion | 22 (123) **J** | 19 (105) | 19 (110) | 20 (114) | 20 (115) |
| scientific & technical treatise | 20 (114) | 24 (138) | 26 (145) | 24 (137) **S** | 23 (131) **C** |

J = held out of both SFT and CPT; S = SFT only; C = CPT only.

## Eval vs train margins (share of pairs)

**response_mode**

| value | train | eval |
|---|---:|---:|
| answer | 0.739 | 0.732 |
| performance | 0.261 | 0.268 |

**template**

| value | train | eval |
|---|---:|---:|
| source_attributed | 0.307 | 0.302 |
| header_past | 0.208 | 0.217 |
| integrated_present | 0.188 | 0.189 |
| header_present | 0.164 | 0.140 |
| persona | 0.071 | 0.079 |
| period_voiced | 0.062 | 0.074 |

**answer_type**

| value | train | eval |
|---|---:|---:|
| narration | 0.156 | 0.163 |
| causal explanation | 0.119 | 0.118 |
| description | 0.114 | 0.117 |
| argument | 0.113 | 0.111 |
| judgment | 0.104 | 0.097 |
| rule | 0.086 | 0.084 |
| comparison | 0.060 | 0.059 |
| verse | 0.058 | 0.067 |

**nationality_demonym**

| value | train | eval |
|---|---:|---:|
|  | 0.616 | 0.624 |
| American | 0.180 | 0.187 |
| British | 0.162 | 0.154 |
| French | 0.012 | 0.003 |
| German | 0.007 | 0.011 |
| Canadian | 0.004 | 0.003 |
| Irish | 0.004 | 0.003 |
| Italian | 0.002 | 0.001 |

**gender**

| value | train | eval |
|---|---:|---:|
| male | 0.622 | 0.617 |
|  | 0.308 | 0.318 |
| female | 0.070 | 0.065 |

## Largest author groups

- person:dickens|charles|1812: 10 volumes
- person:goodrich|samuel griswold|1793: 9 volumes
- person:tennyson|alfred|1809: 7 volumes
- person:abbott|jacob|1803: 6 volumes
- person:cooper|james fenimore|1789: 5 volumes
- work:american association for the advancement of science|proceedings american association advancement science: 5 volumes
- work:arkansas|arkansas reports+5: 5 volumes
- person:thackeray|william makepeace|1811: 5 volumes
- person:yonge|charlotte mary|1823: 4 volumes
- person:carpenter|william benjamin|1813: 4 volumes
- person:arnold|matthew|1822: 4 volumes
- person:curtis|george william|1824: 4 volumes
- work:statistical society great britain|journal statistical society london: 4 volumes
- person:martin|robert montgomery|1803: 4 volumes
- person:wallace|alfred russel|1823: 4 volumes
