# Genre/period grid: survey and proposal (task 1a)

Settled 2026-12-19 (decisions at the end). Survey of `sft/work/4/pairs.jsonl` (9,847 pairs), joined to
`sft/work/2/specs.jsonl` (`genre_top`, `publication_date`) and `sft/work/1b/volumes.csv`
(author, title). Period uses the volume's publication date. The question's referent year
falls in a different 20-year period for only 1.4% of pairs.

## Periods: not a problem

The sample was stratified flat by decade (`sft/config/targets.yaml`), so the five
twenty-year periods are almost equal:

| Period | Pairs | Volumes |
|---|---:|---:|
| 1831–50 | 2,121 | 844 |
| 1851–70 | 1,993 | 808 |
| 1871–90 | 1,933 | 792 |
| 1891–1910 | 1,942 | 796 |
| 1911–30 | 1,858 | 765 |

Low coverage early in the century is a fact about the CPT corpus, not about the SFT set.

## Genres as they stand

There are 21 `genre_top` labels plus `none` (353 pairs) and `tie` (123). Sizes run from
treatise (1,359 pairs, 539 volumes) down to diary (71 pairs, 31 volumes): a 19x spread. Diary,
miscellany, drama, reference, speeches, letters, lectures and travel all have fewer than 20
volumes per period, so they cannot stand alone.

Only 43% of pairs name a genre in the question's metadata (treatise 16%, religion 30%; poetry,
drama and fiction about 80%). Date is named in 78%. The grid is a design category; it is not
always the handle the model sees.

## Proposal: 12 genre groups × 5 periods = 60 cells

| Group | Members | Pairs | Volumes | Smallest cell (pairs / vols) |
|---|---|---:|---:|---|
| treatise | treatise | 1,359 | 539 | 250 / 104 |
| life writing & travel | biography, letters, diary, travel | 814 | 339 | 152 / 64 |
| instruction | textbook, guide, reference | 848 | 335 | 154 / 63 |
| politics | politics (incl. economics, social question, etiquette) | 843 | 322 | 159 / 62 |
| law | law (cases, statutes) | 830 | 305 | 151 / 57 |
| essays & oratory | essays, lectures, speeches, miscellany | 743 | 293 | 139 / 56 |
| government | government (reports, statistics, journals) | 699 | 282 | 121 / 51 |
| poetry & drama | poetry, drama | 692 | 295 | 117 / 53 |
| religion | religion (incl. sermons, scripture) | 674 | 280 | 124 / 54 |
| fiction | fiction | 671 | 320 | 113 / 58 |
| history | history | 667 | 280 | 117 / 52 |
| periodical | periodical (mostly scientific and society journals) | 531 | 223 | 98 / 41 |
| *(unassigned)* | none, tie | 476 | 192 | — |

- Largest/smallest group: 2.6x. Largest/smallest cell: 3.1x (treatise 1831–50, 301 pairs;
  periodical 1871–90, 98 pairs).
- Every cell has at least 41 volumes and 98 pairs before the eval split. After a 12%
  author-disjoint eval split, the smallest cells keep about 85 training pairs and roughly 12
  eval pairs.
- Unassigned pairs (none/tie): train on them in every run, but they belong to no cell and are
  never held out. They still serve date conditioning.

### Choices where I'm unsure

1. **Drama.** With poetry (much drama is verse) or with fiction (later prose plays)? *We decided with poetry.*
2. **Travel.** With history (place and past) or with life writing (first-person narrative)? *We decided life writing.*
3. **Speeches.** With essays and lectures (oratory as a mode) or with politics (subject)? *I think we decided essays and lectures.*
4. **Treatise.** Keep it whole (largest group, 2.6x) or split science and medicine from the
   rest? The volumes table has no subject field, so a split needs a title-based rule. *We initially decided to keep it whole, but I would consider revisiting this; can you generate title-based rules that produce a roughly even split?*
5. **Fewer, larger groups.** Merging law + government (1,529) or folding periodical into
   treatise would give 10 groups with larger cells. With 60 cells, each 20% holdout set is 12
   cells. *We decided 10 groups but let's review the treatise decision.*

## Notes for 1b

- Corporate authors concentrate in government ("United States." is 20% of its pairs; top five
  authors 34%) and law (17%). An author-disjoint split must not treat "United States." as one
  author, or the eval split for government will be lumpy. Possible fix: group corporate-author
  volumes by title or series instead. User: *yes, let's explore that fix.*
- 542 pairs come from juvenile volumes; they could be a stratification variable in the eval
  split without being a grid dimension. User: *This is a very good point.*

## Decisions (user, 2026-12-19)

- Drama joins poetry.
- Travel joins life writing (biography, letters, diary, travel), not history. The table above
  reflects this.
- Treatise stays whole. *But see review instructions above.*
- Twelve groups; speeches stay with essays and lectures; law and government stay separate.

Final grid: 12 groups × 5 periods = 60 cells, 9,371 assigned pairs plus 476 unassigned.
Smallest cell periodical 1871–90 (98 pairs, 41 volumes); largest treatise 1831–50 (301 pairs);
3.1x.

## Revisiting treatise: a science & medicine split (2026-12-19, proposed)

Title keywords alone work poorly. A list of about 120 science and medicine stems catches only
235 of the 539 treatise volumes. It misses most specialist titles, which name a taxon (*The
Coccidae of Ohio*, *On the Conanthereae*) rather than a discipline.

A better signal is already in the catalog: `topic_or_subject_gen` in
`genre/metadata_slim.parquet`, a predicted LC top-level class. It is present for every volume,
with a median confidence of 0.998. Among treatise volumes, SCIENCE and MEDICINE cover 329
volumes and 815 pairs.

That class has one systematic error: travel and exploration narratives filed as SCIENCE (Arctic
journals, *Two happy years in Ceylon*), plus a few biographies and religious tracts. A title veto
fixes it.

**Rule.** A treatise volume is *science & medicine* if:

1. its predicted LC class is SCIENCE or MEDICINE, **and** its title doesn't match a veto
   (narrative, journey, travels, tours, voyage, adventures, "years/months in", visit, journal,
   expedition to, life of, obituary, memoir, plus about 20 title-specific entries from the
   audit); **or**
2. its class is TECHNOLOGY and its title names pure physics (heat, mechanics, electricity,
   conservation of energy, telegraphic science). This adds five volumes.

The veto removes 43 volumes (104 pairs) and adds back 5. Its title-specific entries were tuned
on this fixed set of 539 volumes, so they act as a hand-audited override list. If adopted, they
should be written down as barcodes, not regexes.

| Group | Pairs | Volumes | Cells by period (pairs) | Smallest cell (vols) |
|---|---:|---:|---|---:|
| science & medicine | 723 | ~291 | 126 / 147 / 166 / 141 / 143 | 50 |
| treatise (other) | 636 | ~248 | 175 / 133 / 103 / 109 / 116 | 37 |
| periodical (unchanged) | 531 | 223 | 115 / 106 / 98 / 111 / 101 | 41 |

The split gives 13 groups and 65 cells. The largest group is now politics (843), so the spread
between groups narrows from 2.6x to 1.6x. The smallest cell is still periodical 1871–90 (98
pairs). Treatise (other) 1871–90 has the fewest volumes of any cell (37).

**What remains in treatise (other):** agriculture and husbandry (214 pairs), the vetoed
narratives (about 94 pairs still classed SCIENCE), technology and engineering (89), and
philosophy and logic (80). The rest is small amounts of language, social science, education
and law. It is coherent enough as "applied arts and other treatises", but it is a residual
category.

**Option.** The vetoed travel and exploration narratives (about 40 volumes) are genre errors.
They could move to life writing & travel instead of staying in treatise (other).

## User decision on the treatise category

Making the treatise category more coherent is a definite improvement. The real problem with our earlier system was not that "treatise" was too big, but that it was going to sound unacceptably diffuse when we described the grid in a paper. 

On the other hand, the new miscellaneous "applied arts and other treatises" category reproduces that problem (on a smaller scale.) My vote is to move those works into the genre-uncategorized set, which we include in all training runs, and simply replace the old "treatise" category with a new "scientific treatise" category. I do not think it is a good idea to recategorize travel narratives; as explained below, we want to limit mucking about with the genre designations already assigned. On the other hand, since we're now dividing treatise for the first time, we might want to reflect a little about engineering. If they were kept out of scientific treatise for reasons of balance, that rationale no longer applies. We don't need the miscellaneous treatise category to be large if we're not holding it out. Probably engineering should move to "scientific, technical, and medical treatises."

The potential problem here, hinted above, is that we're not making genre designations in a vacuum. Genre categories were already assigned in the data-creation process explained in /sft, and they are already hard-wired into the questions in those instruction/answer pairs. So it's well and good for us to say, over in sft-experiments, that we have split the treatise category. But the problem is that right now "treatise" is used indiscriminately, in the instructions, for scientific treatises and for a wide range of other things. If we hold out the scientific treatises the model will still see things called treatises, and will learn that treatise does *not* mean science. 

So we should do two things. First, to be systematic, we should create a metadata table in sft-experiments that contains everything we know about the instances over in sft, including both all metadata tags originally assigned to a book and the tags actually selected to be *mentioned* in the question, which are a subset. Then we should create a new column that reflects tags to be mentioned after splitting the treatise category. This may be the first of several such revisised subsets; let's think of it as a process where the original genre designations are not altered, but the subset to be mentioned can be altered for various experimental purposes. In the case of this experimental selection, my sense is that the "treatise" genre designation should be *removed* from volumes in the miscellaneous rump set, and kept only for science, medicine and engineering.

Then we need to create a new set of instructions for the subset of questions where a) treatise was mentioned in the original instruction, but b) should not be mentioned in the new set (because it's not science/medicine/engineering). *Probably* this is a fairly simple deletion process? Maybe you can just do it yourself, without rules or API calls? Advise me on what's best.

## Implementation of the treatise decision (2026-12-19)

- **Rule** (`treatise_split.py`): a treatise counts as scientific & technical (STM) if its
  predicted LC class is SCIENCE or MEDICINE, minus 43 vetoed volumes (travel narratives,
  biography, religion), or TECHNOLOGY, minus 9 non-engineering volumes. Five misfiled volumes
  are added by hand: a porpoise paper, glassmaking, telegraph signals, ordnance, and an
  experimental psychology study. Agriculture stays in the rump (user). All lists are
  barcodes, with titles in comments.
- **Result:** STM is 796 pairs from 326 volumes; 56 volumes in its smallest period. The rump
  (563 pairs) joins the unassigned pool, which now holds 1,039 pairs. The grid is 12 groups ×
  5 periods. The smallest cell is still periodical 1871–90.
- **Question edits** (`data/question_edits_v1.csv`, 129 rows, one per rump question that
  named treatise): 25 had `genre: treatise` deleted from a `{…}` header (7 headers then
  emptied and were dropped). 4 bare `Context: a treatise.` lines were dropped. 97 had
  "treatise" → "book" in prose. 3 were reworded by hand ("a law book", "a book on morals",
  "Writing on Stothard's…"). One content use was kept: *How do a treatise, an essay, a
  tract… differ?* Questions in other genres that say "legal treatise" etc. are untouched
  (user).
- **Instance table** (`build_instances.py` → `data/instances.parquet` and `.csv`): one row
  per pair (9,847). It holds full volume metadata, LC class, the original mentioned tags
  (`mentioned_orig`, plus a flattened `mention_*` column per tag), and the v1 columns
  `grid_genre_v1`, `mentioned_v1`, `question_v1` and `edited_v1`. Original genre labels are
  never altered; later variants add their own `_v2` columns and edits file.
