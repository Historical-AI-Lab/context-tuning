# Hand-off: SFT genre relabeling (variant v3)

From the CPT session (`cpt/`), 2026-12-30. For the sft-experiments session.

## What happened

While building CPT labels, the CPT auditor checked every SFT volume's v2 genre label. It used
Sonnet 5.6 at low effort, with the codebook in `cpt/audit/codebook.md`. Hand-audited labels
from `structured-sft/genre_audit` were left as they were.

- `confirm`: the v2 label stands.
- `reject` with an alternative in the same broad genre: the broad label is printed (for
  example `fiction (tales)` becomes `fiction`).
- `reject` with an alternative in another grid group: **the alternative's broad label is
  adopted** (`treatise (STM)` is kept whole).
  - User decision, 2026-12-30.
  - Calibration on the pilot's hand-audited fallback volumes, read by the user, put these
    suggestions at about 92% right (131/142). See `cpt/assistant-cpt-notebook.md` and
    `cpt/audit/review/calibration_errors.csv`.
- `unsure`, or `reject` with no alternative: no genre line.
- Psychology books count as `treatise (STM)` (user decision, recorded during calibration).

## The file

`cpt/audit/sft_relabel.csv` has one row per SFT volume (4,005). Columns:

- `barcode`, `split`, `cell_v2`, `title`;
- `genre_display_v2`, `grid_genre_v2`;
- `genre_display_v3`, `grid_genre_v3` (empty means no genre line);
- `outcome` (why), `auditor_reason`;
- `group_changed`.

| | train | eval | hold |
|---|---:|---:|---:|
| volumes | 3,378 | 603 | 24 |
| genre group changes | 370 | 53 | 0 |
| genre lost | 143 | 20 | 2 |

Overall, genre coverage goes from 88.7% to 84.5%. Every v2 label has now been audited or was
hand-audited.

The 126 train volumes outside the CPT pool were audited separately (`audit/waves/wave3_sft.parquet`)
and are included.

## Beyond genre: other audit findings (added 2026-12-31)

The auditor answered every question for every book it saw: 3,423 SFT volumes. Hand-audited
genre volumes were not sent. Extra columns in `sft_relabel.csv`:

- `audience_v2` (`adult` where v2 has no audience), `audience_hand_audited`;
- `gender_v2`, `is_translation_v2`;
- `auditor_juvenile`, `auditor_roles`, `edition_statement`;
- flags: `juvenile_addition`, `juvenile_unsure`, `translation_new`, `editor_gender_blank`,
  `later_edition`.

Counts updated 2026-12-31 after `wave4_sft`: the 582 SFT volumes whose genre was hand-audited
got the non-genre questions too (genre verdict ignored), so every SFT volume now has auditor
answers. Dates now follow the SFT voice year where it departs from the catalog date (see
`metadata/README.md`). Use ledger snapshot `metadata/snapshots/ledger-2026-12-31-d34e5dbde9.parquet`.

| flag | train | eval | hold | what it means | suggested v3 handling |
|---|---:|---:|---:|---|---|
| `juvenile_addition` | 77 | 11 | 4 | auditor says juvenile; v2 says adult; not hand-audited | **decided 2026-12-31: juvenile.** The user read a 20-volume sample (`cpt/review/schoolbook_sample.md`: schoolbooks, Sunday-school hymnals, advice to the young) and ruled that audited books the auditor calls juvenile are juvenile. The ledger already applies this |
| `juvenile_unsure` | 120 | 22 | 2 | auditor unsure; v2 prints adult | **decided 2026-12-31: no audience line.** Adult is only the default when no juvenile signal exists, so an unsure auditor leaves it unsupported. A rule "juvenile" (LC heading or classifier) and hand-audited values are kept. The ledger applies this; the user judges the 20 eval volumes by hand |
| `translation_new` | 57 | 9 | 2 | translator credited on the title page; v2 not flagged | blank date and author fields (CPT rule Q7) |
| `editor_gender_blank` | 115 | 16 | 2 | edited, compiled or anthology volume with an author gender printed | blank author gender (CPT rule Q8) |
| `later_edition` | 220 | 36 | 5 | title page states a later edition | **user decides**: CPT withholds the date; for SFT it depends on whether the date means the passage's composition date |

Hand-audited audience decisions are never overridden: 4 auditor "y" answers on hand-audited
"n" volumes are excluded from `juvenile_addition`.

Occupation and nationality aren't printed in SFT, so the auditor's title-page credentials don't
apply. In 3 volumes a credential contradicts the Wikidata occupation, a possible wrong-person
match; their gender may be suspect.

If the user hand-reviews eval volumes, the eval rows of these flags (8 + 20 + 9 + 14 + 32) can
join the 73-volume genre queue.

## Suggested steps

1. **Eval volumes: likely human review.** The user expects to judge by hand the eval volumes
   that would change genre group or lose their genre: 53 + 20 = 73.
   - Build that queue from the CSV (`split == "eval"` and (`group_changed`, or v2 genre
     present and v3 empty)).
   - Show the title, both labels and `auditor_reason`.
   - Apply the user's decisions in place of v3 for those volumes.
   - Ask the user before assuming this; it is not yet decided.
2. **Add `*_v3` columns** following the variant convention (`variant_v2.py`):
   - `genre_display_v3`, `genre_top_v3`, `genre_sub_v3`, `genre_assertable_v3`,
     `grid_genre_v3`, `cell_v3`, and the holdout class and in-SFT flags derived from them.
   - Audience, date and gender: v2, changed only as the user decides from the section above.
   - Leave v1 and v2 untouched.
3. **Recheck cells.** A group change moves a volume to another grid cell, including possibly into
   or out of the 12 `C_held_out_of_cpt` cells in `holdout_cells_v2.yaml`.
   - Recount cell sizes and the eval/train balance with `holdouts_v2.py` logic.
   - Report any cell that falls below its minimum.
   - The eval groups that change most: life writing & travel 1871–90 (5);
     politics 1911–30, instruction 1871–90 (3 each); a scatter of 1–2 elsewhere.
4. **Rescore** the eval runs that are compared with v2 results, once eval labels change.
5. **Log** the change in `sft-experiments/assistant-lab-notebook.md`. Don't edit the human
   notebook.

## Where things live

- **`metadata/ledger.parquet`**: the project's current best-available metadata for every
  volume, SFT included, with fixed precedence and a decisions log (`metadata/README.md`).
  Build v3 from a named ledger snapshot (`metadata/snapshots/`). Record the user's decisions
  on the flagged volumes in `metadata/decisions.csv`, so the ledger and v3 stay in step;
  `metadata/ledger_report.md` lists any drift between v3 and the ledger.

- `cpt/labels_v1.py`: the `genre_v1` rules and `sft_relabel` builder.
- `cpt/audit/work/replies.jsonl`: the auditor's raw replies; use the latest Sonnet reply per
  barcode on the current prompt hash.
- `cpt/work/labels_v1_report.md`: coverage summary, CPT and SFT.
