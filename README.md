# sheet-rag

An evaluation-first tutorial project. When finished, it will answer questions about counterparty
credit exposure from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a
citation for every answer. The model only routes questions and explains results. Arithmetic,
units, dates, permissions and citations are all handled in code.

The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md).
Progress is tracked in [docs/steps_log.md](docs/steps_log.md), and the choices made along the way,
including where the project departs from the design, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## What it does today

Lessons 1 and 2 are complete, and lesson 3 is under way. The project loads and validates the
spreadsheet data, and has a complete run loop: a model routes the question, code runs the tool and
builds a cited answer. It is tested end to end with scripted models. The eval does not give the
cases their scripts yet, so its scores still come from runs that fail at the first model call.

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
- **Citations from stored rows.** `tools/provenance.py` turns a DuckDB row's provenance
  columns into a citation (file, line and the raw line as the quote) that the independent check
  confirms. XLSX rows are refused until lesson 6 rather than given a guessed location.
- **The `lookup_exposures` tool.** `tools/exposures.py` follows the architecture's order:
  resolve the user, find the counterparty by exact name or id (no fuzzy matching), check the
  user's desk before reading any exposure row, check the snapshot date, then run one fixed
  parameterized query. It returns a `Decimal` total with one cited piece of evidence per row
  (KA-1: 1,750,000 USD from EXP-002 and EXP-003), `absent` with the snapshot as evidence
  (KA-2), or `unanswered` with a reason: `no_snapshot`, `access_denied`, `unknown_counterparty`,
  `ambiguous_counterparty` or `unknown_user`.
- **`search_policy`, stubbed.** Until the policy index arrives in lesson 4, it always returns
  `unanswered` with `no_supporting_passage`, which is what the real tool returns when no passage
  matches.
- **Tool registry.** `tools/registry.py` is the allowlist that runs the tool the model chose,
  and checks that a cited source exists in the database.
- **Model interface.** `model/base.py` defines the async `ChatModel` protocol (route a request,
  explain a tool result, with an optional repair re-ask). `model/scripted.py` is a scripted model
  that plays back outputs and faults such as a timeout and records each call, for tests and evals.
- **Answer validation.** `harness/validate_answer.py` builds the final answer. Status, value,
  unit and citations come from the tool result; the model's draft supplies only the explanation.
  A draft that cites a source outside the evidence, or a citation whose source is not in the
  database, fails the run as `validation_failed`, naming the rule.
- **Run loop.** `harness/run.py` routes, runs the tool, explains and validates, with one re-ask
  after invalid model output and the bounds of the design (4 model calls, 60 seconds). Model
  timeouts, model errors, invalid output and exceeded budgets each end as a `failed` answer with
  their own reason. With scripted models, KA-1 to KA-4, X-1 to X-4 and the KA-6 timeout end with
  the expected status, reason, value and citations.
- **Evaluation (`sheet-rag evaluate`).** Eleven cases: six known answers and five extras. Each
  is scored on ten stages, with counts and denominators and a JSON report of every answer.
  Known wrong totals for KA-1 are labeled by cause. A format whose sources did not load is not
  run: its cases fail every stage with reason `ingestion_failed`.
- **Not yet:** the eval runs every case with an empty model script, so each run fails with
  `model_error`. The rest of lesson 3 gives each case its script and checks citations
  independently in the eval. Lesson 4 adds policy search, lesson 5 the Mistral model (and the
  `ask` command), and lesson 6 XLSX through Docling.

## Current eval score

From `sheet-rag evaluate --format csv` on 2026-12-20, after Step 11 (lesson 3 in progress). The
run loop is real, but every case still gets an empty model script, so the counts are the same as
after lesson 2:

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

`parse` passes because the CSV sources ingest without errors. Some answer stages pass even though
no case is answered: an empty answer matches the cases that expect no value or no sources. XLSX
scores 0/11 on every stage until lesson 6, because its sources do not load yet and its cases are
not run ([Decision 18](docs/DECISIONS.md#decision-18-how-to-run-the-eval-for-a-format-whose-ingestion-failed)).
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
