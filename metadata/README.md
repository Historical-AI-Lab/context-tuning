# metadata/: the project's current best-available metadata

`ledger.parquet` (and `ledger.csv`, the same table for browsing) holds one row per volume the
project has touched: the CPT pool plus the SFT volumes, about 98.5k. It is the answer to "what
do we currently believe about this volume?". It **supplements** the versioned dataset
snapshots (SFT `*_v2`/`*_v3` columns, CPT `labels_v1`): those record what a given model saw;
the ledger records what we know now.

## Rules

- **Never edit the ledger by hand.** Rebuild it: `$PY metadata/build_ledger.py`.
- **Hand decisions go in `decisions.csv`**, append-only. Columns: `barcode, field, value, tier,
  decided_on, by, note`.
  - `field` is one of genre, audience, date, gender, nationality, occupation.
  - `value` of `none` means no value; `tier` defaults to gold.
  - A later row for the same barcode and field wins.
- **Precedence**, highest first. A lower source never overrides a higher one:
  1. `decisions.csv`;
  2. hand audits (`structured-sft/genre_audit`, `structured-sft/audience_audit`);
  3. calibrated auditor verdicts (`cpt/audit/work/replies.jsonl`, rules in `cpt/labels_v1.py`);
  4. rule labels (Stage 0 / v0 / v2);
  5. Wikidata and catalog metadata.
- **Each field has `value`, `tier`, `reason`.**
  - Tiers: `gold` (hand-audited or user-decided), `trusted` (printable under project rules),
    `withheld` (known but uncertain, or the evidence conflicts), `none`.
  - Project-wide print rules are built in: translations and later editions withhold the date;
    translations, edited/compiled/anthology volumes, corporate authors and periodicals blank
    the author fields. An auditor "juvenile" outranks a rule "adult" (user ruling
    2026-12-31, schoolbooks and the like); a rule "juvenile" the auditor contradicts is withheld;
    an auditor "unsure" withholds a rule "adult" (user ruling 2026-12-31: adult is only the
    default when no juvenile signal exists), but leaves a rule "juvenile" and gold alone.
  - A dataset can apply its own policy using the flags (`translated`, `later_edition`,
    `auditor_juvenile`, `juvenile_conflict`, `auditor_roles`, `edition_statement`,
    `credential_class`).
- **Dates.** A volume's date is its SFT voice year (`voice_year`, with its justification in
  `voice_date`) where that departs from the catalog date: 144 SFT volumes, 116 of them in the
  CPT pool (user decision 2026-12-31). It dates the text, not the printing, so it prints even
  for later editions and translations (3 volumes). Elsewhere the date is the earliest
  publication date (`fpub_final` for pool volumes, the catalog date for SFT-only volumes) and
  the withhold rules stand. `date_basis` says which; `date_before_voice` keeps the old value.
- **Decisions.** `decisions.csv` rows override everything (precedence 1). A `date` row takes a
  year or `none` (no Date line).
- **Snapshots.** Each build writes `snapshots/ledger-<date>-<hash>.parquet`. A dataset build
  should name the snapshot it used. Several builds on one day sort by hash, not time: take the
  name from `ledger_report.md` (or `ledger.parquet`, always the latest), not from `sorted()`.
- **Disagreements.** `ledger_report.md` lists conflicts between sources (resolved by
  precedence) and drift: where a dataset snapshot (CPT labels v1, SFT v2, the proposed SFT v3)
  prints something different from the ledger. Drift is the to-do list when deciding whether a
  dataset needs a new version.
