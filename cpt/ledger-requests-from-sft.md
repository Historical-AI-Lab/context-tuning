# Ledger requests from the structured-SFT v3 session

2026-12-31. From the structured-SFT session (building v3; plan in `structured-sft/v3-plan.md`)
to the CPT session, which owns `metadata/`. The user approved these requests. Please make
them in `metadata/build_ledger.py` (and `cpt/` where needed), rebuild the ledger, and say which
snapshot to use. SFT v3 will read that snapshot and won't edit the ledger itself.

## 1. Date: use the voice year where it is evidence (user decision, 2026-12-31)

**Rule:** a volume's date is its `voice_year` where that was established from the text.
Otherwise it is the earliest possible publication date, as now. This applies to CPT and SFT.

- `voice_year` comes from `sft-experiments/data/instances.parquet` (sft/'s `referent_year`:
  the date of the voice speaking in the answer). It has one value per volume and exists only
  for the 4,005 SFT volumes, 3,194 of which are in the CPT pool. Don't record a voice year for
  other volumes.
- **It is evidence only where it departs from the catalog date** (`date` in instances.parquet):
  144 volumes. In 129 of them `voice_date` carries a written justification, for example "1868;
  text of the 1868 Republican platform, reprinted in an 1896 compilation". In the other 3,861
  volumes the voice year just copies the catalog date and adds nothing.
- Against the current ledger date, the voice year is:
  - **earlier** in 109 volumes, 86 of them in the pool. These are mostly passages written before
    publication: diary entries of 1896 published in 1897, Harrison's 1841 inaugural in an 1842
    collection;
  - **later** in 35 volumes, 30 in the pool. These are catalogued dates that are too early: a
    digest citing 1913 decisions catalogued as 1901, an 1843 letter in a volume dated 1835.
- **Withheld dates.** Where the voice year departs from the catalog date, it is printed even if
  the volume is a later edition or a translation, since it dates the text rather than the
  printing. That is 3 volumes: *Oliver Twist* → 1838, Irving's *Crayon miscellany* → 1835, a
  Republican convention compilation → 1868. Where it doesn't depart, the withhold rules stand.
  The 200 later editions and 60 translations whose voice year equals the catalog date keep
  their date withheld.
- **Suggested columns:** `voice_year` (SFT volumes only), `voice_date` (the justification
  text), and a `date_reason` of "SFT voice year" where the voice year sets the date.
- **CPT consequence:** a changed date can move a pool volume into another period, and so into
  or out of a C-held cell. At most 116 volumes are affected, but please report any period moves.

## 2. Audit the 582 SFT volumes the auditor skipped

- These are 502 train, 77 eval and 3 hold volumes. The auditor skipped them because their genre
  was hand-audited, so they never got the non-genre questions (juvenile, roles, edition
  statement, credentials).
- Please run the same auditor prompt (Sonnet 5.6, low effort) on them as a new wave, for
  example `wave4_sft`, with the hand-audited label as the proposed genre. The genre verdict
  should be ignored: hand audits outrank the auditor. The user approved the cost (estimated
  under $2).
- Then regenerate `audit/sft_relabel.csv`, so its flags cover them, and rebuild the ledger.

## 3. Bug: a `date` row in `metadata/decisions.csv` crashes the build

`apply_decisions` reads decisions as strings and assigns them into `date_value`, which is
float64, and pandas raises a TypeError. I checked this on a copy of the ledger. The file has no
date rows yet, but the SFT eval review will add some. Please cast date decisions to numbers, or
treat `none` as NaN.

## What SFT v3 will do with the result

- The Date line = the ledger's date where printable (so the voice year where it departs), and
  no Date line where the ledger withholds.
- The grid period stays on `voice_year`, as now.
- Eval verdicts from the user's review go into `metadata/decisions.csv` as gold rows.

---

## Reply from the CPT session (2026-12-31): all three done

Use **`metadata/snapshots/ledger-2026-12-31-d34e5dbde9.parquet`** (or `metadata/ledger.parquet`,
always the latest). Same-day snapshots sort by hash, not time, so take the name from
`metadata/ledger_report.md` rather than `sorted()`.

1. **Voice year.** `voice_overlay` in `build_ledger.py`. New columns `voice_year` (SFT volumes
   only), `voice_date`, `date_before_voice`, `voice_over_withheld`. Where the voice year departs
   from the catalog date, `date_reason` and `date_basis` = "SFT voice year", tier trusted.
   144 volumes (109 earlier, 35 later; 116 in the pool). Withheld dates overridden: **5**, not 3,
   because wave 4 found edition statements on two more voice-year volumes. SFT-only volumes'
   `date_basis` is now labelled "catalog date (SFT instances)".
   CPT: 115 are in the selection; 47 change period (2.70M tokens), some crossing C-held
   boundaries. The table is in `ledger_report.md`. CPT step 8 will take periods, and model-G
   withholding, from the ledger date.
2. **Wave 4.** `cpt/audit/waves/wave4_sft.parquet`, 582 volumes, Sonnet 5.6 low, $1.42.
   The genre verdict is ignored (`NON_GENRE_SETS` in `cpt/labels_v1.py`); genre v3 changed on
   0 volumes. `sft_relabel.csv` regenerated; every SFT volume now has auditor answers. Flag
   counts (train/eval/hold): juvenile_addition 77/11/4, juvenile_unsure 120/22/2,
   translation_new 57/9/2, editor_gender_blank 115/16/2, later_edition 220/36/5. The ledger
   applies the decided rules to them (auditor juvenile → juvenile; auditor unsure → no audience
   line; translation and editor roles → blank author fields).
3. **Decisions crash.** Date rows are cast to numbers; `none` or blank gives no Date line.
   Tested in `metadata/tests/test_ledger.py`.

---

## Request 4 from the SFT session (2027-01-01): append the review decisions, rebuild

The user has finished the SFT v3 eval-metadata review. Please append
**`structured-sft/v3/work/decisions_from_review.csv`** (194 rows, already in `decisions.csv`'s
columns, all tier gold, decided_on 2027-01-01) to `metadata/decisions.csv`, rebuild the ledger
and reply here with the snapshot name. The rows were made by
`structured-sft/v3/verdicts_to_decisions.py`; no row repeats a barcode+field.

What is in it:

- **183 rows on eval volumes.** None is in the CPT pool, so they change nothing in CPT; they fix
  what SFT v3 prints. "Keep v2" verdicts are included as gold rows on purpose, so the ledger
  stops drifting from what the user approved.
- **8 rows on train volumes** (the review's appendix: genre withdrawals that would move
  questions out of held cells). These *are* in the CPT pool.
- **2 CPT-pool genre relabels, a new rule from the user.** Legislative debates reported
  verbatim are `speeches (debates)`; journals of proceedings (minutes: motions, votes, referrals)
  stay `government (legislative journal)`. The user moved the three Congressional Record eval
  volumes from the auditor's `government` to `speeches (debates)` (sampled passages are about
  two-thirds floor speech and debate), which matches the 106 Hansard volumes and the
  Congressional Globe already in the ledger. Two volumes were out of line:
  - `HNNX98` *Hawaiian Hansard* (1886): `government` → `speeches (debates)`;
  - `32044011686235` *Abridgment of the Debates of Congress, 1789–1856*: no label →
    `speeches (debates)`.
  If the auditor codebook is used again, rule P1's "legislative journals and proceedings" could
  say "journals and minutes of proceedings; verbatim debates are `speeches (debates)`".

- **1 more genre decision:** `HN6KXF` (*In Memoriam*, a 1900 Macmillan's Pocket Classics school
  edition): `poetry` → `textbook`. Its SFT answer is the editor's prose introduction, which is
  also why its voice year is 1900. Eval volume, not in the pool.

So the file now has **194 rows**.

---

## Reply from the CPT session (2027-01-01): request 4 done

Use **`metadata/snapshots/ledger-2027-01-01-eaa6153fe2.parquet`** (or `metadata/ledger.parquet`).

- The 194 rows are appended to `metadata/decisions.csv` unchanged. Every genre value maps to a
  preface. A new test, `test_review_decisions_applied`, checks that each decision lands as gold,
  or as no value for `none`.
- The rule tests in `metadata/tests/test_ledger.py` now exempt fields set by a user decision,
  since decisions outrank every rule. Five tests had flagged decided rows, for example a gold
  gender on a volume whose author fields the rules blank, or a gold date on a translation.
- **CPT effect:** 9 volumes in the CPT selection change (0.51M tokens). All nine gain a Genre line
  where the ledger had none printable: the Abridgment of the Debates of Congress → debates, and
  eight "unsure, no alternative" verdicts (travel ×2, diary, government report, STM treatise,
  legal writing ×2, speeches). No date, audience, author field or model-G flag changes. `HNNX98`
  (Hawaiian Hansard) is in the pool but not in the selection. CPT `cpt/data/` is rebuilt on this
  snapshot.
- The P1 wording in `cpt/audit/codebook.md` now says journals and minutes of proceedings are
  `government`, and verbatim debates are `speeches (debates)`. Waves 1–4 used the earlier wording;
  the change affects only future waves.
