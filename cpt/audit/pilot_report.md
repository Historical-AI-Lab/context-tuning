# Auditor pilot (step 4)

Pilot set: 753 SFT volumes with audited v2 labels (fallback 302, juvenile 189, random 150, stm_ok 60, stm_hard 52). Known genre errors: 213 (a proposed label counts as right if it equals the audited label or is its broad genre; 267 by exact match).
Hard strata = fallback, stm_hard, juvenile. Bar: confirm precision ≥ 95% on the hard strata.

## Genre

| auditor | strata | n | confirm precision (Wilson lo) | error catch (reject only) | keep rate | alternative exact / broad |
|---|---|---:|---|---|---|---|
| sonnet-5-6 low | hard | 543 | 96.2% (253/263) (93.1%) | 95.3% (202/212) (193) | 81.1% (253/312) | 45.1% (111/246) / 48% |
| sonnet-5-6 low | stm_ok + random | 210 | 100.0% (155/155) (97.6%) | 100.0% (1/1) (1) | 80.3% (155/193) | 0.0% (0/45) / 11% |
| sonnet-5-6 low | all | 753 | 97.6% (408/418) (95.7%) | 95.3% (203/213) (194) | 80.8% (408/505) | 38.1% (111/291) / 42% |

### By stratum

| auditor | stratum | n | known errors | confirmed errors | correct labels confirmed |
|---|---|---:|---:|---:|---|
| sonnet-5-6 low | fallback | 302 | 155 | 10 | 87.8% (129/147) |
| sonnet-5-6 low | juvenile | 189 | 5 | 0 | 75.2% (124/165) |
| sonnet-5-6 low | random | 150 | 1 | 0 | 78.2% (104/133) |
| sonnet-5-6 low | stm_hard | 52 | 52 | 0 | — |
| sonnet-5-6 low | stm_ok | 60 | 0 | 0 | 85.0% (51/60) |

## Juvenile

| auditor | candidates | gold y | said y | precision of y | recall of y | unsure | false y among non-candidates |
|---|---:|---:|---:|---|---|---:|---:|
| sonnet-5-6 low | 205 | 163 | 156 | 97.4% (152/156) | 93.3% (152/163) | 17 | 8 |

## Cost (measured)

| auditor | replies | mean in (uncached) | mean cache read | mean cache write | mean out | batch $/volume | $/10k volumes |
|---|---:|---:|---:|---:|---:|---:|---:|
| sonnet-5-6 low | 753 | 982 | 3,302 | 4 | 240 | $0.00236 | $23.57 |
