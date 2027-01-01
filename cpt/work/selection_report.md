# Volume selection (step 6)

Selected **44,088 volumes, 2.001B clean tokens** (budget 2.00B) from 81,997 within the author cap.
Dev split: 442 volumes (20.1M tokens), author-disjoint, no SFT volumes.

## By period

| period | budget M | selected M | volumes | genre printable (tokens) | juvenile (tokens) | SFT volumes |
|---|---:|---:|---:|---:|---:|---:|
| 1831-1850 | 300 | 300 | 4,964 | 71.0% | 2.5% | 662 |
| 1851-1870 | 420 | 420 | 9,434 | 66.7% | 3.4% | 636 |
| 1871-1890 | 430 | 430 | 9,746 | 81.1% | 3.7% | 626 |
| 1891-1910 | 430 | 430 | 9,827 | 80.7% | 5.3% | 646 |
| 1911-1930 | 420 | 420 | 10,117 | 80.1% | 4.7% | 615 |

- Genre printable on **76.3%** of selected tokens; juvenile on **4.0%** (target ≈ 4%; 1,810 volumes of 2,507 available).
- SFT train volumes selected: 3,185 of 3,185 in the pool.
- Volumes longer than their per-volume cap (contribute a middle run): 49.4%.
- date printable on 93.1% of tokens
- audience printable on 98.6% of tokens
- gender printable on 64.4% of tokens
- nationality printable on 32.9% of tokens
- occupation printable on 40.7% of tokens

## Strata

Allocation ∝ supply^0.75 within each period, water-filled; * marks a model-G held-out cell.

| period | group | supply M | alloc M | selected M | volumes | fill | genre printable |
|---|---|---:|---:|---:|---:|---:|---:|
| 1831-1850 | unassigned | 72.1 | 58.7 | 58.7 | 979 | 1.00 | 0% |
| 1831-1850 | life writing & travel | 39.7 | 37.5 | 37.6 | 512 | 1.00 | 99% |
| 1831-1850 | religion | 36.1 | 35.0 | 35.0 | 600 | 1.00 | 66% |
| 1831-1850 | history | 31.1 | 31.1 | 31.1 | 390 | 1.00 | 94% |
| 1831-1850 | fiction | 26.2 | 26.2 | 26.2 | 371 | 1.00 | 96% |
| 1831-1850 | instruction * | 24.2 | 24.2 | 24.2 | 346 | 1.00 | 95% |
| 1831-1850 | scientific & technical treatise * | 18.8 | 18.8 | 18.8 | 285 | 1.00 | 99% |
| 1831-1850 | poetry & drama | 15.0 | 15.0 | 15.0 | 375 | 1.00 | 95% |
| 1831-1850 | essays & oratory | 13.9 | 13.9 | 13.9 | 370 | 1.00 | 81% |
| 1831-1850 | politics * | 12.9 | 12.9 | 12.9 | 299 | 1.00 | 66% |
| 1831-1850 | law | 12.7 | 12.7 | 12.7 | 211 | 1.00 | 85% |
| 1831-1850 | government | 8.3 | 8.3 | 8.3 | 147 | 1.00 | 85% |
| 1831-1850 | periodical | 5.9 | 5.9 | 5.9 | 79 | 1.00 | 87% |
| 1851-1870 | unassigned | 96.6 | 93.6 | 93.7 | 2,110 | 1.00 | 0% |
| 1851-1870 | religion | 45.1 | 45.1 | 45.1 | 989 | 1.00 | 62% |
| 1851-1870 | life writing & travel | 42.3 | 42.3 | 42.3 | 839 | 1.00 | 96% |
| 1851-1870 | fiction | 35.4 | 35.4 | 35.4 | 679 | 1.00 | 95% |
| 1851-1870 | history * | 35.3 | 35.3 | 35.3 | 660 | 1.00 | 94% |
| 1851-1870 | instruction | 34.3 | 34.3 | 34.3 | 695 | 1.00 | 96% |
| 1851-1870 | law | 24.8 | 24.8 | 24.8 | 572 | 1.00 | 75% |
| 1851-1870 | scientific & technical treatise | 24.8 | 24.8 | 24.8 | 564 | 1.00 | 95% |
| 1851-1870 | poetry & drama | 23.4 | 23.4 | 23.4 | 710 | 1.00 | 95% |
| 1851-1870 | essays & oratory * | 17.5 | 17.5 | 17.5 | 566 | 1.00 | 85% |
| 1851-1870 | government | 16.9 | 16.9 | 16.9 | 411 | 1.00 | 72% |
| 1851-1870 | politics | 16.1 | 16.1 | 16.1 | 445 | 1.00 | 68% |
| 1851-1870 | periodical | 10.4 | 10.4 | 10.4 | 194 | 1.00 | 87% |
| 1871-1890 | unassigned | 156.8 | 75.6 | 75.7 | 1,807 | 1.00 | 0% |
| 1871-1890 | history * | 68.7 | 40.7 | 40.7 | 792 | 1.00 | 100% |
| 1871-1890 | life writing & travel | 63.0 | 38.2 | 38.2 | 757 | 1.00 | 100% |
| 1871-1890 | instruction | 61.6 | 37.5 | 37.5 | 816 | 1.00 | 100% |
| 1871-1890 | fiction | 56.7 | 35.3 | 35.3 | 649 | 1.00 | 98% |
| 1871-1890 | religion | 55.5 | 34.7 | 34.8 | 755 | 1.00 | 90% |
| 1871-1890 | scientific & technical treatise | 51.1 | 32.6 | 32.7 | 823 | 1.00 | 100% |
| 1871-1890 | law | 44.9 | 29.6 | 29.6 | 562 | 1.00 | 100% |
| 1871-1890 | poetry & drama | 34.4 | 24.3 | 24.3 | 811 | 1.00 | 100% |
| 1871-1890 | government | 32.7 | 23.4 | 23.4 | 513 | 1.00 | 99% |
| 1871-1890 | periodical | 26.7 | 20.0 | 20.0 | 366 | 1.00 | 100% |
| 1871-1890 | politics | 26.5 | 19.9 | 19.9 | 551 | 1.00 | 96% |
| 1871-1890 | essays & oratory * | 23.5 | 18.2 | 18.2 | 544 | 1.00 | 99% |
| 1891-1910 | unassigned | 310.6 | 80.8 | 80.8 | 1,963 | 1.00 | 0% |
| 1891-1910 | fiction | 122.7 | 40.2 | 40.3 | 792 | 1.00 | 98% |
| 1891-1910 | instruction | 120.3 | 39.6 | 39.7 | 897 | 1.00 | 99% |
| 1891-1910 | history | 113.1 | 37.8 | 37.9 | 737 | 1.00 | 99% |
| 1891-1910 | law * | 89.8 | 31.8 | 31.9 | 628 | 1.00 | 100% |
| 1891-1910 | scientific & technical treatise | 89.1 | 31.7 | 31.7 | 886 | 1.00 | 100% |
| 1891-1910 | life writing & travel * | 83.0 | 30.0 | 30.0 | 602 | 1.00 | 100% |
| 1891-1910 | religion * | 72.1 | 27.0 | 27.0 | 579 | 1.00 | 100% |
| 1891-1910 | government | 71.0 | 26.7 | 26.7 | 556 | 1.00 | 99% |
| 1891-1910 | periodical | 68.6 | 26.0 | 26.1 | 466 | 1.00 | 100% |
| 1891-1910 | politics | 67.4 | 25.7 | 25.7 | 585 | 1.00 | 99% |
| 1891-1910 | poetry & drama | 45.9 | 19.3 | 19.3 | 754 | 1.00 | 99% |
| 1891-1910 | essays & oratory | 28.1 | 13.3 | 13.3 | 382 | 1.00 | 98% |
| 1911-1930 | unassigned | 206.3 | 75.9 | 76.0 | 2,013 | 1.00 | 0% |
| 1911-1930 | fiction | 101.8 | 44.7 | 44.7 | 840 | 1.00 | 98% |
| 1911-1930 | government * | 86.6 | 39.6 | 39.6 | 936 | 1.00 | 100% |
| 1911-1930 | law | 84.0 | 38.7 | 38.7 | 800 | 1.00 | 100% |
| 1911-1930 | instruction | 78.0 | 36.6 | 36.7 | 845 | 1.00 | 100% |
| 1911-1930 | politics * | 72.4 | 34.6 | 34.6 | 885 | 1.00 | 99% |
| 1911-1930 | history | 51.9 | 27.0 | 27.0 | 566 | 1.00 | 100% |
| 1911-1930 | scientific & technical treatise | 51.6 | 26.9 | 26.9 | 666 | 1.00 | 100% |
| 1911-1930 | periodical | 45.8 | 24.5 | 24.6 | 441 | 1.00 | 99% |
| 1911-1930 | religion | 43.7 | 23.7 | 23.8 | 554 | 1.00 | 78% |
| 1911-1930 | life writing & travel | 35.9 | 20.5 | 20.5 | 426 | 1.00 | 99% |
| 1911-1930 | poetry & drama | 28.4 | 17.2 | 17.2 | 795 | 1.00 | 100% |
| 1911-1930 | essays & oratory | 14.1 | 10.1 | 10.1 | 350 | 1.00 | 95% |

## Model G

- Selected volumes whose probable groups touch a held-out cell (date and genre withheld in model G): 22.2% of volumes, 22.6% of tokens.

| held-out cell | selected M (best group) | of which genre printable M |
|---|---:|---:|
| instruction \| 1831-1850 | 24.2 | 23.0 |
| politics \| 1831-1850 | 12.9 | 8.6 |
| scientific & technical treatise \| 1831-1850 | 18.8 | 18.6 |
| essays & oratory \| 1851-1870 | 17.5 | 14.9 |
| history \| 1851-1870 | 35.3 | 33.2 |
| essays & oratory \| 1871-1890 | 18.2 | 18.0 |
| history \| 1871-1890 | 40.7 | 40.6 |
| law \| 1891-1910 | 31.9 | 31.7 |
| life writing & travel \| 1891-1910 | 30.0 | 30.0 |
| religion \| 1891-1910 | 27.0 | 27.0 |
| government \| 1911-1930 | 39.6 | 39.6 |
| politics \| 1911-1930 | 34.6 | 34.3 |
