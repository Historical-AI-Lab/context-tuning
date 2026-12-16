# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

`situate` is a data-preparation pipeline for continued pretraining of language models on historical English text. The goal is to produce training corpora that situate a model in a specific social and discursive context — increasing its ability to give answers appropriate to, say, Victorian literary culture rather than the generic present. The project was formerly named `hathiretriever`; old log files may still reference that name.

The pipeline has three main stages:

1. **Extract** — pull raw HathiTrust volumes out of bulk tar archives (`retrieve_workset.py`)
2. **Enrich** — resolve author/title metadata against Wikidata to add structured facts (`wikimeta/`)
3. **Filter & format** — select and clean text for training (genre filtering in `genre/`, author data in `authordata/`); the design of the genre/subject classification system is documented in `genre/genre-ontology.md`, which defines genre categories, a subject hierarchy, and rule sketches for inferring both from bibliographic metadata

Current tools:

- **`retrieve_workset.py`** — Extracts a subset of HathiTrust volumes from the PRO-G40 external drive (a set of 30 `eng*.tar` archives). Given a CSV of target volume IDs, it scans the tars to record matches and then copies the matched files into three date-bucketed output tars. Designed for very large inputs: each source tar may contain millions of members; the script streams rather than seeks.

- **`wikimeta/wikidata_resolver_0.2.py`** — Resolves HathiTrust author/title metadata against the live Wikidata API and SPARQL endpoint to enrich records with author birth/death years, occupations, citizenships, gender, and book-level facts (first publication year, original language, translation flag). The resolver uses LC-format name strings as input.

## Running the workset retriever

```bash
# Stage 1: scan all source tars and build matches.jsonl (header-only, resumable)
python retrieve_workset.py index

# Stage 1: single-tar dry run
python retrieve_workset.py index --only-tars eng1801to30.tar

# Stage 2: copy matched files into three output tars
python retrieve_workset.py pack

# Override defaults (source drive, output location, workset CSV)
python retrieve_workset.py index \
    --csv /path/to/Victorian_workset-trip.csv \
    --tar-dir /Volumes/PRO-G40 \
    --out-dir /Volumes/PRO-G40/victorian_out
```

Defaults: CSV = `Victorian_workset-trip.csv` in the script directory; tar-dir = `/Volumes/PRO-G40`; out-dir = `/Volumes/PRO-G40/victorian_out`.

Both stages write checkpoint files and are fully resumable by re-running the same command.

## Running the Wikidata resolver's self-tests

```bash
python wikimeta/wikidata_resolver_0.2.py
```

This runs `_selftest()`, which exercises all pure logic (name parsing, scoring, title matching, date extraction) without network calls.

## Architecture: retrieve_workset.py

Two-stage pipeline with checkpoint files stored in `--out-dir`:

- **Stage 1 (`index`)**: streams through each source tar header-only (no file extraction), matches member paths against the workset lookup dict using `(namespace, token)` keys derived from HathiTrust pairtree paths. Writes `matches.jsonl` (one record per matched member). Checkpoint: `index_done.json` (list of completed source tar names).

- **Stage 2 (`pack`)**: re-reads `matches.jsonl`, groups records by source tar, then streams each source tar again — this time extracting the matched members and writing them to one of three output tars bucketed by publication year (`victorian_to1850.tar`, `victorian_1851to1880.tar`, `victorian_1881on.tar`). Output tars are managed via raw file objects (not `tarfile` append mode) to support seek/truncate resumption. Checkpoint: `pack_done.json` (completed source tars + byte offsets for each output tar).

HathiTrust pairtree path decoding: member paths like `eng<range>/<namespace>/pairtree_root/…/<token>/<token>.zip` are parsed by `member_token_and_ns()`. The token is the object ID with `/`→`=`, `:`→`+`, `.`→`,` substitutions (`clean_token()`).

Each HathiTrust volume has two files: a `.zip` (page images/OCR) and a `.mets.xml` (metadata). Both are extracted in `pack`; the `index` stage counts each file separately but deduplicates by book.

## Architecture: wikidata_resolver_0.2.py

`WikidataResolver` class with two main entry points:
- `resolve_author(raw_name, *, dob_hint, pub_year, title)` — returns `AuthorFacts`
- `resolve_book(author_qid, title)` — returns `BookFacts`
- `resolve(*, author, title, pub_year, ...)` — calls both and returns `ResolvedRecord`

Resolution is author-first: the author must be resolved to a Wikidata QID before book lookup. Book matching is always scoped to the resolved author's works (never a global title search).

Name parsing (`parse_lc_name`) handles LC-format strings like `"Wells, H. G."` or `"Street, Cecil J. C. (Cecil John Charles), 1884-1964"`, preserving initials and parenthetical expansions to build multiple search forms tried in order.

Candidate scoring (`score_candidate` + `work_score`) combines: birth/death year match from name string or supplied hint, publication-date plausibility, writer occupation signal, and a strong fuzzy title-match-to-authored-works bump. The title match (`work_score`) is occupation-agnostic and dominates when present, so an explorer who authored the book beats a writer-namesake who didn't.

Controlled-vocabulary fields (occupations, citizenships, gender, language) are returned as `(QID, english_label)` pairs — never as raw prose — to allow downstream period-aware remapping.

Two tunable thresholds at the top of the file: `TITLE_MATCH_THRESHOLD` (default 0.55) and `WRITER_OCCUPATIONS` (set of QIDs).

## Key data file

`Victorian_workset-trip.csv` (~274k rows): columns `id, title, year, language, authors`. The `id` column holds HathiTrust volume IDs in the form `<namespace>.<object_id>` (e.g. `uc2.ark:/13960/t78s4kt4c`).
