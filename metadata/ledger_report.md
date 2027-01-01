# Metadata ledger

Built 2027-01-01; snapshot `metadata/snapshots/ledger-2027-01-01-eaa6153fe2.parquet`.

- Volumes: 98,463 (CPT pool 97,652; SFT 4,005; both 3,194)
- User decisions applied: 194

## Printable share (gold + trusted)

| field | all | CPT pool | SFT |
|---|---:|---:|---:|
| genre | 43.0% | 42.6% | 85.0% |
| audience | 97.2% | 97.2% | 96.5% |
| date | 96.5% | 96.5% | 92.9% |
| gender | 65.3% | 65.2% | 65.0% |
| nationality | 35.2% | 35.2% | 35.6% |
| occupation | 42.2% | 42.2% | 43.0% |

## Tiers

| field | gold | trusted | withheld | none |
|---|---:|---:|---:|---:|
| genre | 688 | 41,657 | 33,412 | 22,706 |
| audience | 218 | 95,477 | 2,748 | 20 |
| date | 2,858 | 92,170 | 3,425 | 10 |
| gender | 8 | 64,244 | 2,420 | 31,791 |
| nationality | 0 | 34,700 | 1,234 | 62,529 |
| occupation | 0 | 41,564 | 1,537 | 55,362 |

## Conflicts between sources (resolved by precedence; listed for review)

- Juvenile, auditor juvenile, rule adult (resolved: juvenile): 678 volumes (CPT selection 549; SFT 92)
- Juvenile, auditor unsure, rule adult (resolved: withheld): 1,043 volumes (CPT selection 827; SFT 144)
- Juvenile, rule juvenile, auditor adult: 19 volumes (CPT selection 14; SFT 0)
- Genre: auditor alternative adopted over the rule label: 7,242
- Occupation: title-page credential contradicts Wikidata (occupation withheld): 30

## Voice-year dates (user decision 2026-12-31)

- 144 volumes dated by voice year: earlier than before 109, later 35, previously withheld 5; in the CPT pool 116
- in the CPT selection 115; change period 47 (2.70M tokens)

| barcode | title | group | old period | new period | C-held old → new |
|---|---|---|---|---|---|
| 32044004349577 | Public and parlor readings : for the use of dramat | poetry & drama | 1871-1890 | 1851-1870 | False → False |
| 32044004381117 | All the Republican National Conventions from Phila | politics | 1891-1910 | 1851-1870 | False → False |
| 32044009952425 | The moral history of America's life-struggle | fiction | 1871-1890 | 1851-1870 | False → False |
| 32044010546638 | In the war : memoirs of V. Veresáev | unassigned | 1911-1930 | 1891-1910 | False → False |
| 32044018083493 | Dissertations and discussions: political, philosop | essays & oratory | 1851-1870 | 1831-1850 | True → False |
| 32044020536728 | Life of Amelia Wilhelmina Sieveking | unassigned | 1851-1870 | 1831-1850 | False → False |
| 32044020696704 | The creeds of Christendom : with a history and cri | religion | 1871-1890 | 1851-1870 | False → False |
| 32044021138730 | Letters of Charles Eliot Norton | life writing & travel | 1891-1910 | 1851-1870 | True → False |
| 32044025690785 | The essays of "George Eliot." | essays & oratory | 1871-1890 | 1851-1870 | True → True |
| 32044031962509 | Cases on the law of personal property | law | 1911-1930 | 1891-1910 | False → True |
| 32044038420626 | Speeches, addresses, and occasional sermons | essays & oratory | 1851-1870 | 1831-1850 | True → False |
| 32044043126945 | The last journals of David Livingstone in Central  | life writing & travel | 1871-1890 | 1851-1870 | False → False |
| 32044050801398 | The diary of a journalist : later entries | life writing & travel | 1911-1930 | 1891-1910 | False → True |
| 32044053482741 | Digest of the decisions of the Supreme Court of th | law | 1891-1910 | 1911-1930 | True → False |
| 32044079751822 | Convocation addresses | essays & oratory | 1911-1930 | 1851-1870 | False → True |
| 32044080913023 | The crayon miscellany | life writing & travel | 1851-1870 | 1831-1850 | False → False |
| 32044080929904 | Darius Green and his flying-machine | unassigned | 1891-1910 | 1851-1870 | False → False |
| 32044081821936 | A noted mother and daughter | life writing & travel | 1891-1910 | 1871-1890 | True → False |
| 32044081825168 | Recollections of our dear Carrie : who went, Octob | life writing & travel | 1871-1890 | 1851-1870 | False → False |
| 32044086269214 | Letters to the London "Times", and New York "Couri | life writing & travel | 1851-1870 | 1831-1850 | False → False |
| 32044088979711 | Mirror of intemperance and history of the temperan | politics | 1851-1870 | 1831-1850 | False → True |
| 32044098883077 | The autobiography of T. Jefferson Coolidge, 1831-1 | life writing & travel | 1911-1930 | 1891-1910 | False → True |
| 32044102845617 | Atlantic prose and poetry : for junior high school | instruction | 1911-1930 | 1871-1890 | False → False |
| 32044103243473 | American and Mexican Commission. Herman Sturm vers | law | 1871-1890 | 1851-1870 | False → False |
| 32044107197154 | The mason-bees | scientific & technical treatise | 1911-1930 | 1871-1890 | False → False |
| 32044107270654 | Letters of Asa Gray | life writing & travel | 1871-1890 | 1831-1850 | False → False |
| HL3AXU | The statutes of California and amendments to the c | law | 1871-1890 | 1891-1910 | False → True |
| HL3P3G | Decisions, North Western Provinces. Vol. 1-11, 184 | law | 1831-1850 | 1851-1870 | False → False |
| HN1V74 | An address of the representatives of the religious | politics | 1871-1890 | 1891-1910 | False → False |
| HN1WZT | The old curiosity shop; Hard times; and The Holly  | fiction | 1831-1850 | 1851-1870 | False → False |
| HN3HG3 | Critical and miscellaneous essays : collected and  | essays & oratory | 1851-1870 | 1831-1850 | True → False |
| HN4Y8Y | Letters of Lord Acton to Mary, daughter of the Rig | life writing & travel | 1891-1910 | 1871-1890 | True → False |
| HN6JCA | Various types of the short story : for use in firs | fiction | 1911-1930 | 1831-1850 | False → False |
| HN6MZ9 | Autobiography | life writing & travel | 1911-1930 | 1851-1870 | False → False |
| HNCC9A | Report upon the finances and internal improvements | government | 1831-1850 | 1911-1930 | False → True |
| HNSR5N | Letters of Henrik Ibsen | life writing & travel | 1891-1910 | 1851-1870 | True → False |
| HNTC6Y | Annual report ... to the secretary of the interior | government | 1871-1890 | 1851-1870 | False → False |
| HW3E4W | My diary during the last great war | life writing & travel | 1871-1890 | 1851-1870 | False → False |
| HW3JLM | Letters of Rowland Gibson Hazard | life writing & travel | 1911-1930 | 1891-1910 | False → True |
| HWBISV | Dickens's dictionary of the Thames, from its sourc | life writing & travel | 1891-1910 | 1871-1890 | True → False |
| HWKN5A | The southern poets : selected poems of Sidney Lani | poetry & drama | 1891-1910 | 1851-1870 | False → False |
| HWKNI7 | A Moosehead journal; My garden acquaintance; A goo | unassigned | 1871-1890 | 1891-1910 | False → False |
| HWNKDW | The life of Henry John Temple, viscount Palmerston | life writing & travel | 1871-1890 | 1831-1850 | False → False |
| HWXM9N | Documentary source book of American history, 1606- | history | 1891-1910 | 1851-1870 | False → True |
| HX2WVI | Address of Hon. Norris S. Barratt at the John Cham | essays & oratory | 1911-1930 | 1851-1870 | False → True |
| HX4YS2 | Annual report of the Minnesota Historical Society, | periodical | 1831-1850 | 1851-1870 | False → False |
| HXDGV2 | Patriotic addresses in America and England from 18 | essays & oratory | 1871-1890 | 1851-1870 | True → True |

## Drift: dataset snapshots vs the ledger

**CPT labels v1** (pool volumes), printable value differs:

- genre: 10
- audience: 1,688
- date: 116
- gender: 0
- nationality: 0
- occupation: 0

**SFT** (4,005 volumes):

- genre, ledger vs the proposed v3 (`sft_relabel.csv`): 22
- genre, ledger vs v2 (what SFT prints now): 808
- audience, ledger vs v2: 232 (ledger withholds 142; changes value 90)
- gender, ledger vs v2: 186
- date withheld by the ledger, printed by v2: 284 (basis: CPT first publication, v2 voice year; values differ on 159)
