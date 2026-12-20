# sheet-rag

An evaluation-first tutorial project. When finished, it will answer questions about counterparty
credit exposure from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a
citation for every answer. The model only routes questions and explains results. Arithmetic,
units, dates, permissions and citations are all handled in code.

The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md).
Progress is tracked in [docs/steps_log.md](docs/steps_log.md), and the choices made along the way,
including where the project departs from the design, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## What it does today

Lessons 1 to 3 are complete. The project loads and validates the spreadsheet data, and has a
complete run loop: a model routes the question, code runs the tool and builds a cited answer. The
eval runs every case through that loop with a scripted model, and nine of the eleven cases pass
every stage, with no must-not-ship hits. The two policy cases wait for policy search in lesson 4.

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
  runs with a script of what a correct model would say (`evaluation/scripts.py`); the values,
  statuses and citations still come from the code. Each case is scored on ten stages, with
  counts and denominators and a JSON report of every answer. `citation_verified` re-reads every
  cited line from the source file and checks that the citations land exactly on the case's
  expected locations.
  Known wrong totals for KA-1 are labeled by cause. A format whose sources did not load is not
  run: its cases fail every stage with reason `ingestion_failed`.
- **Must-not-ship checks.** `evaluation/must_not_ship.py` fails the eval run, whatever the stage
  scores, on any of these: an answered or absent answer without citations, a citation not in the
  index, a value of 0, a failed answer with a value, an access-denied answer that leaks an amount,
  citation or row id, or an exposure explanation stating a number or date that no tool produced.
  `evaluate` prints the hits, writes them into the report and exits 1 if there are any.
- **Answer-contract scenarios.** `harness/tests/bdd/features/answer_contract.feature` states
  the contract for each exposure case (KA-1 to KA-4, X-1 to X-3) in Gherkin: status, reason,
  value, independently verified citations and where they point.
- **Not yet:** a real model. Lesson 4 adds policy search, lesson 5 the Mistral model (and the
  `ask` command), and lesson 6 XLSX through Docling.

## Current eval score

From `sheet-rag evaluate --format csv` on 2026-12-20, after Step 16 (lesson 3 complete), with
the per-case scripts. Must-not-ship hits: 0.

| Stage | Passed |
|---|---|
| parse | 11/11 |
| route | 11/11 |
| retrieval | 9/11 |
| status | 9/11 |
| reason | 9/11 |
| value | 11/11 |
| citations | 9/11 |
| citation_verified | 9/11 |
| schema_valid | 11/11 |
| completed | 11/11 |

KA-1 to KA-4, KA-6 and X-1 to X-4 pass every stage. KA-5 and X-5 route correctly to
`search_policy`, but its stub finds no passage until lesson 4, so they miss retrieval, status,
reason and citations. KA-6 passes by failing visibly: its scripted model times out, and the
answer is `failed` with `model_timeout`, as the case expects.

XLSX scores 0/11 on every stage until lesson 6, because its sources do not load yet and its cases
are not run ([Decision 18](docs/DECISIONS.md#decision-18-how-to-run-the-eval-for-a-format-whose-ingestion-failed)).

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
