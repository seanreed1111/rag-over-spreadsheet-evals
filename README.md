# sheet-rag

An evaluation-first tutorial project. When finished, it will answer questions about counterparty
credit exposure from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a
citation for every answer. The model only routes questions and explains results. Arithmetic,
units, dates, permissions and citations are all handled in code.

The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md).
Progress is tracked in [docs/steps_log.md](docs/steps_log.md), and the choices made along the way,
including where the project departs from the design, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## What it does today

Lessons 1 and 2 are complete. The project loads and validates the spreadsheet data and scores
itself, but it does not answer questions yet.

- **Ingestion (`sheet-rag ingest`).** `sources.toml` maps each logical table (exposures,
  counterparty_map, snapshots, user_desks) to its file. Each file's format is detected from its
  bytes; `.xls`, `.xlsm` and files over 10 MB are rejected. Every CSV record keeps its line
  number and raw text. Values are typed by declared schemas: dates must be ISO, and amounts are
  `Decimal`, never floats. The duplicate `CP-001` mapping row is dropped with its location, and
  a conflicting duplicate would fail the run. `USD_THOUSANDS` is converted to USD in code. The
  validated rows go into DuckDB, each with its provenance (file, line, raw text), and a JSON
  ingestion report goes to `artifacts/reports/`.
- **Independent location check.** `evaluation/citations.py` re-reads each CSV location without
  the project's loaders. After every ingest all 11 loaded rows are checked.
- **`sheet-rag inspect FILE`.** Shows what the loader sees: the header and every record with
  its line number and values.
- **Contracts.** Every piece of data that crosses a boundary is a Pydantic v2 model in
  `src/sheet_rag/contracts/models.py`. An answer that is `answered` or `absent` without a
  citation is rejected.
- **Evaluation (`sheet-rag evaluate`).** Eleven cases: six known answers and five extras. Each
  is scored on ten stages, with counts and denominators and a JSON report of every answer.
  Known wrong totals for KA-1 are labeled by cause.
- **Not yet:** answering questions. A stub harness answers every question with a visible
  `failed`. Lesson 3 adds `lookup_exposures` with citations, lesson 4 policy search, lesson 5 the
  Mistral model, and lesson 6 XLSX through Docling.

## Current eval score

From `sheet-rag evaluate --format csv` on 2026-12-20, after lesson 2 (stub harness, real CSV
ingestion):

| Stage | Passed |
|---|---|
| parse | 11/11 |
| route | 0/11 |
| retrieval | 0/11 |
| status | 1/11 |
| reason | 0/11 |
| value | 8/11 |
| citations | 5/11 |
| citation_verified | 5/11 |
| schema_valid | 11/11 |
| completed | 1/11 |

`parse` passes because the CSV sources now ingest without errors. XLSX scores 0/11 on `parse`
until lesson 6. Some answer stages pass even though the stub answers nothing: an empty answer
matches the cases that expect no value or no sources.
[Decision 7](docs/DECISIONS.md#decision-7-lesson-1-exit-check-cannot-read-011-on-every-stage)
explains each count.

## Setup and commands

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                   # install (editable) with dev and eval groups
uv run sheet-rag ingest                   # load + validate sources.toml into DuckDB
uv run sheet-rag inspect data/exposures.csv   # what the loader sees, line by line
uv run sheet-rag evaluate                 # run the eval: --format csv|xlsx|both
uv run pytest                             # tests live next to the code in src/**/tests/
uv run ruff format . && uv run ruff check . && uv run ty check
```
