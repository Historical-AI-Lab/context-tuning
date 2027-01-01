# CPT pool report (step 1a)

Stage 0 volumes 160,133; kept 101,734. Author groups excluded for SFT eval/hold/dev: 728. ChronoLogic: 73 author groups held.

| removed because | volumes |
|---|---:|
| Stage-0 eval volume | 500 |
| author group has SFT eval/hold/dev volume | 3,238 |
| benchmark_excluded in enriched-text selection | 0 |
| no enriched text | 0 |
| ChronoLogic author/title hold (step 2) | 344 |

**Pool: 97,652 volumes; 81,997 within the author cap** (4 per group, 6 before 1851).

SFT train volumes in pool: 3,194 (3,185 within cap). Volumes whose author group also has a Stage-0 eval volume (kept, flagged `stage0_eval_author`): 1,911.

Estimated tokens use word count × 1.3; `measure.py` replaces this factor.

| decade | volumes | within cap | est. tokens within cap (M) |
|---|---:|---:|---:|
| 1831–1840 | 2,262 | 2,107 | 293 |
| 1841–1850 | 3,443 | 3,119 | 505 |
| 1851–1860 | 5,470 | 4,629 | 677 |
| 1861–1870 | 5,922 | 4,874 | 717 |
| 1871–1880 | 8,108 | 6,548 | 963 |
| 1881–1890 | 11,627 | 9,360 | 1,301 |
| 1891–1900 | 15,946 | 12,759 | 1,652 |
| 1901–1910 | 19,876 | 16,559 | 2,088 |
| 1911–1920 | 18,689 | 16,229 | 1,990 |
| 1921–1930 | 6,309 | 5,813 | 628 |

1923–30 by year (within cap): 1921: 1620, 1922: 1849, 1923: 274, 1924: 285, 1925: 287, 1926: 332, 1927: 333, 1928: 315, 1929: 340, 1930: 178
