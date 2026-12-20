# sheet-rag

An evaluation-first tutorial project. When finished, it will answer questions about counterparty
credit exposure from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a
citation for every answer. The model only routes questions and explains results. Arithmetic,
units, dates, permissions and citations are all handled in code.

The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md).
Progress is tracked in [docs/steps_log.md](docs/steps_log.md), and the choices made along the way,
including where the project departs from the design, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## What it does today

Lesson 1 is complete. The project has its contracts and its evaluation loop, but no question
answering yet.

- **Contracts.** Every piece of data that crosses a boundary is a Pydantic v2 model in
  `src/sheet_rag/contracts/models.py`: requests, tool calls (a closed allowlist), evidence,
  citations with CSV, XLSX or policy locations, answers, eval cases and reports. An answer that
  is `answered` or `absent` without a citation is rejected.
- **Evaluation cases.** Eleven cases: six known answers in `data/known_answers.csv` and five
  extra cases in `evals/extra_cases.csv`. Each has an expected tool, reason and source location
  in `evals/case_expectations.csv`.
- **Scoring.** Each case is scored on ten stages (parse, route, retrieval, status, reason,
  value, citations, citation_verified, schema_valid, completed), and the counts are reported
  with denominators. Known wrong totals for KA-1 are labeled by cause, for example
  `units_ignored`.
- **`sheet-rag evaluate`.** Runs every case and prints the stage counts. It writes a JSON report
  with every answer and its citations to `artifacts/reports/`.
- **A stub harness.** For now every question gets a visible `failed` answer. Lesson 2 loads and
  validates the CSVs, and lesson 3 adds the first real tool with citations.

## Current eval score

From `sheet-rag evaluate --format csv` on 2026-12-20, with the lesson 1 stub harness:

| Stage | Passed |
|---|---|
| parse | 0/11 |
| route | 0/11 |
| retrieval | 0/11 |
| status | 1/11 |
| reason | 0/11 |
| value | 8/11 |
| citations | 5/11 |
| citation_verified | 5/11 |
| schema_valid | 11/11 |
| completed | 1/11 |

Some stages pass even though the stub answers nothing: an empty answer matches the cases that
expect no value or no sources. [Decision 7](docs/DECISIONS.md#decision-7-lesson-1-exit-check-cannot-read-011-on-every-stage)
explains each count.

## Setup and commands

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                   # install (editable) with dev and eval groups
uv run sheet-rag evaluate                 # run the eval: --format csv|xlsx|both
uv run pytest                             # tests live next to the code in src/**/tests/
uv run ruff format . && uv run ruff check . && uv run ty check
```
