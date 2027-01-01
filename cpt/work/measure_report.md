# Token measurement (step 1b)

Sample: 1000 within-cap pool volumes, up to 100 per decade. Talkie tokenizer; middle matter only.

- **Talkie tokens per enriched-text word: 1.086** (Stage 0 assumed 1.3). Per-volume median 1.060.
- Survival after dedup: 93.4%; + English only: 92.0%; + bpb ≤ 2.5: **91.1%** (plan guessed 85%).

| decade | vols | tokens/word | dedup | +eng | +bpb | clean tokens/vol (median) |
|---|---:|---:|---:|---:|---:|---:|
| 1831–1840 | 100 | 1.097 | 90.1% | 88.3% | 87.4% | 85,944 |
| 1841–1850 | 100 | 1.075 | 95.1% | 93.6% | 93.0% | 76,322 |
| 1851–1860 | 100 | 1.078 | 95.4% | 93.8% | 92.8% | 69,218 |
| 1861–1870 | 100 | 1.089 | 94.9% | 92.7% | 91.8% | 68,768 |
| 1871–1880 | 100 | 1.064 | 96.5% | 96.0% | 95.2% | 80,167 |
| 1881–1890 | 100 | 1.102 | 94.7% | 92.5% | 91.3% | 57,538 |
| 1891–1900 | 100 | 1.095 | 93.8% | 92.6% | 91.7% | 53,647 |
| 1901–1910 | 100 | 1.094 | 94.5% | 93.0% | 91.7% | 54,149 |
| 1911–1920 | 100 | 1.098 | 87.5% | 86.6% | 85.7% | 57,894 |
| 1921–1930 | 100 | 1.077 | 91.7% | 91.3% | 90.9% | 48,412 |

Extrapolated clean supply within the author cap (M tokens), using each decade's measured clean tokens per word:

| decade | whole volumes | cap 32 windows (64k) | cap 48 windows (96k) |
|---|---:|---:|---:|
| 1831–1840 | 220 | 101 | 134 |
| 1841–1850 | 388 | 151 | 202 |
| 1851–1860 | 521 | 221 | 294 |
| 1861–1870 | 550 | 228 | 301 |
| 1871–1880 | 753 | 310 | 411 |
| 1881–1890 | 1,010 | 436 | 571 |
| 1891–1900 | 1,254 | 597 | 774 |
| 1901–1910 | 1,649 | 764 | 996 |
| 1911–1920 | 1,470 | 714 | 909 |
| 1921–1930 | 484 | 228 | 287 |

Total whole volumes: 8.30B.
