# Steps log

This log records what needs to be done, one step at a time, as the project goes along. Each step
is written as prose, not as a table. The first line under each step's heading gives its status,
which is one of `not-started`, `started` or `done`.

New steps are added at the end, numbered in order. When a step's status changes, update its
status line and, if useful, add a sentence saying what was done or what changed. The contents
list below links to every step and shows its status; it is updated whenever a step is added or
changes status.

Each step is, as a rule, one module and its tests, with its own exit check, so each commit can
be read on its own and shows clearly what was done and why. A
step's commit has a hard limit of 5 files and 500 changed lines (Decision 14). Each step lists
the files it will touch and an estimate of its size before any code is written. A step that
grows past the limit is split at a responsibility boundary, never squeezed by merging modules
or dropping tests.

<!-- toc:start -->
## Contents

- [Step 1: Project scaffold](#step-1-project-scaffold) (done)
- [Step 2: Contracts and the eval loader](#step-2-contracts-and-the-eval-loader) (done)
- [Step 3: Load and validate the CSVs](#step-3-load-and-validate-the-csvs) (done)
- [Step 4: Citations from stored provenance](#step-4-citations-from-stored-provenance) (done)
- [Step 5: The `lookup_exposures` tool](#step-5-the-lookup_exposures-tool) (done)
- [Step 6: Model interface and the scripted model](#step-6-model-interface-and-the-scripted-model) (done)
- [Step 7: The tool registry](#step-7-the-tool-registry) (done)
- [Step 8: Answer validation](#step-8-answer-validation) (done)
- [Step 9: The run loop](#step-9-the-run-loop) (done)
- [Step 10: Stub out `search_policy`](#step-10-stub-out-search_policy) (done)
- [Step 11: Skip the runs for a format that did not ingest](#step-11-skip-the-runs-for-a-format-that-did-not-ingest) (done)
- [Step 12: Per-case model scripts for the eval](#step-12-per-case-model-scripts-for-the-eval) (done)
- [Step 13: Logical locations for citations](#step-13-logical-locations-for-citations) (done)
- [Step 14: Score `citation_verified` with the independent check](#step-14-score-citation_verified-with-the-independent-check) (done)
- [Step 15: Must-not-ship checks](#step-15-must-not-ship-checks) (done)
- [Step 16: BDD answer-contract scenarios](#step-16-bdd-answer-contract-scenarios) (done)
- [Step 17: The policy loader](#step-17-the-policy-loader) (done)
- [Step 18: BM25 policy search](#step-18-bm25-policy-search) (done)
- [Step 19: Wire the policy index into the run loop](#step-19-wire-the-policy-index-into-the-run-loop) (done)
- [Step 20: Verify policy citations independently](#step-20-verify-policy-citations-independently) (done)
- [Step 21: One logical location per cited policy document](#step-21-one-logical-location-per-cited-policy-document) (done)
- [Step 22: Evaluate with the real policy index](#step-22-evaluate-with-the-real-policy-index) (done)
- [Step 23: Explanation number checks](#step-23-explanation-number-checks) (done)
- [Step 24: Rules 2 and 3 in answer validation, with one repair](#step-24-rules-2-and-3-in-answer-validation-with-one-repair) (done)
- [Step 25: Remove the policy stub and the registry's empty-index default](#step-25-remove-the-policy-stub-and-the-registrys-empty-index-default) (done)
- [Step 26: The run loop takes the policy index explicitly](#step-26-the-run-loop-takes-the-policy-index-explicitly) (done)
- [Step 27: Remove `NO_POLICIES`](#step-27-remove-no_policies) (done)
- [Step 28: Verify the Mistral API before coding](#step-28-verify-the-mistral-api-before-coding) (done)
- [Step 29: Settings and the Mistral key](#step-29-settings-and-the-mistral-key) (done)
- [Step 30: Prompts, with delimited evidence](#step-30-prompts-with-delimited-evidence) (done)
- [Step 31: The retry policy](#step-31-the-retry-policy) (done)
- [Step 32: The Mistral client](#step-32-the-mistral-client) (done)
- [Step 33: The client reports each call's attempts, status and tokens](#step-33-the-client-reports-each-calls-attempts-status-and-tokens) (done)
- [Step 34: Each model call recorded in the run](#step-34-each-model-call-recorded-in-the-run) (done)
- [Step 35: Traces, with redaction](#step-35-traces-with-redaction) (done)
- [Step 36: The `ask` command](#step-36-the-ask-command) (done)
- [Step 37: KA-6's fault in a live run](#step-37-ka-6s-fault-in-a-live-run) (done)
- [Step 38: The eval runner, out of the CLI](#step-38-the-eval-runner-out-of-the-cli) (done)
- [Step 39: `evaluate --live`](#step-39-evaluate---live) (done)
- [Step 40: Live tests and the first real eval report](#step-40-live-tests-and-the-first-real-eval-report) (done)
- [Step 41: The practice workbook](#step-41-the-practice-workbook) (done)
- [Step 42: `sheet-rag fixtures build`](#step-42-sheet-rag-fixtures-build) (done)
- [Step 43: Docling findings](#step-43-docling-findings) (done)
- [Step 44: The Docling reader](#step-44-the-docling-reader) (done)
- [Step 45: The XLSX loader](#step-45-the-xlsx-loader) (done)
- [Step 46: XLSX rows in the store](#step-46-xlsx-rows-in-the-store) (done)
- [Step 47: XLSX citations rebuilt from the store](#step-47-xlsx-citations-rebuilt-from-the-store) (done)
- [Step 48: Ingesting the workbook](#step-48-ingesting-the-workbook) (done)
- [Step 49: Building a missing fixture before loading it](#step-49-building-a-missing-fixture-before-loading-it) (done)
- [Step 50: The openpyxl citation check](#step-50-the-openpyxl-citation-check) (done)
- [Step 51: Verified XLSX provenance](#step-51-verified-xlsx-provenance) (done)
- [Step 52: Format parity](#step-52-format-parity) (done)
- [Step 53: Parity in the eval reports](#step-53-parity-in-the-eval-reports) (done)
- [Step 54: `inspect` for XLSX](#step-54-inspect-for-xlsx) (done)
- [Step 55: Lesson 6 live, in both formats](#step-55-lesson-6-live-in-both-formats) (done)
- [Step 56: The `report` command](#step-56-the-report-command) (done)
- [Step 57: The `typed_cells.xlsx` fixture](#step-57-the-typed_cellsxlsx-fixture) (done)
- [Step 58: The trap harness](#step-58-the-trap-harness) (done)
- [Step 59: Header offsets: `offset_header.xlsx` and `merged_title.xlsx`](#step-59-header-offsets-offset_headerxlsx-and-merged_titlexlsx) (not-started)
- [Step 60: Two tables on one sheet: `two_tables.xlsx`](#step-60-two-tables-on-one-sheet-two_tablesxlsx) (not-started)
- [Step 61: Blank rows inside a table: `blank_rows.xlsx`](#step-61-blank-rows-inside-a-table-blank_rowsxlsx) (not-started)
- [Step 62: Text numbers: `text_numbers.xlsx`](#step-62-text-numbers-text_numbersxlsx) (not-started)
- [Step 63: Formulas with a cached value: `formula_cached.xlsx`](#step-63-formulas-with-a-cached-value-formula_cachedxlsx) (not-started)
- [Step 64: Formulas with no cached value: `formula_uncached.xlsx`](#step-64-formulas-with-no-cached-value-formula_uncachedxlsx) (not-started)
- [Step 65: Hidden sheets: `hidden_sheet.xlsx`](#step-65-hidden-sheets-hidden_sheetxlsx) (not-started)
- [Step 66: Conflicting duplicates: `duplicate_conflict.xlsx`](#step-66-conflicting-duplicates-duplicate_conflictxlsx) (not-started)
- [Step 67: Lesson 7 findings and limitations](#step-67-lesson-7-findings-and-limitations) (not-started)
- [Step 68: Docling's CSV input next to the native loader](#step-68-doclings-csv-input-next-to-the-native-loader) (not-started)
- [Step 69: Hold-out cases](#step-69-hold-out-cases) (not-started)
- [Step 70: The embeddings call in the Mistral client](#step-70-the-embeddings-call-in-the-mistral-client) (done)
- [Step 71: The FAISS policy index](#step-71-the-faiss-policy-index) (done)
- [Step 72: `sheet-rag index build`](#step-72-sheet-rag-index-build) (done)
- [Step 73: Commit the built index](#step-73-commit-the-built-index) (done)
- [Step 74: Vector and hybrid ranking in the policy index](#step-74-vector-and-hybrid-ranking-in-the-policy-index) (done)
- [Step 75: Async tool dispatch](#step-75-async-tool-dispatch) (done)
- [Step 76: The `retrieval` setting, wired in and recorded](#step-76-the-retrieval-setting-wired-in-and-recorded) (done)
- [Step 77: Retrieval in `sheet-rag report`, and a demonstration run](#step-77-retrieval-in-sheet-rag-report-and-a-demonstration-run) (done)
- [Step 78: Keep or drop vector search](#step-78-keep-or-drop-vector-search) (not-started)
- [Step 79: The LLM judge](#step-79-the-llm-judge) (done)
- [Step 80: The judge in the eval](#step-80-the-judge-in-the-eval) (done)
- [Step 81: The judge sees the value code computed](#step-81-the-judge-sees-the-value-code-computed) (done)
- [Step 82: Calibrating the judge against your labels](#step-82-calibrating-the-judge-against-your-labels) (not-started)
- [Step 83: Definition of done](#step-83-definition-of-done) (not-started)
<!-- toc:end -->

<!--
Template for a new step:

## Step N: Short title

**Status:** not-started

What this step is for, what needs to be done, and how we will know it is finished.
-->

## Steps

## Step 1: Project scaffold

**Status:** done

Set up the empty project exactly as section 5 of the v2 architecture describes. This is the first
part of lesson 1. No application code is written in this step. First, run `date +%F` to get the
install date. Then run `uv init --package --build-backend hatch --name sheet-rag .` in the
tutorial folder and add the dependencies with `uv add` only: the runtime packages (pydantic,
pydantic-settings, duckdb, docling, rank-bm25, httpx, typer), the dev group (pytest, pytest-bdd,
ruff, ty) and openpyxl in the `eval` group. After that, hand-edit the non-dependency parts of
`pyproject.toml`: the `sheet-rag` script entry, the uv package and default-groups settings, the
hatch exclusions for `tests/`, the pytest options and the `live` marker, the ruff settings with
`TID252` and the banned-API rules for openpyxl and pandas, and the ty settings with every rule set
to `error` (rule names taken from the current ty docs). The folder already has a `.gitignore`:
check that it matches the template, with `/artifacts/` in the project section. Then run
`git check-ignore -v` to confirm that none of the files section 5 lists are ignored. Create the
empty package folders from section 6, each with its `tests/` package, so that pytest has
somewhere to look. Treat `data/` as read-only throughout.

The step is done when the layout checks in section 5 all pass. `uv sync` succeeds, `uv tree`
shows sheet-rag installed from the project, `import sheet_rag` resolves under `src/`,
`uv run pytest` runs, ruff and ty pass, and `uv build` produces a wheel and an sdist with no
`tests/` folders. Start `docs/DECISIONS.md` here as well, recording the install date and any version
pin with its reason.

Done on 2026-12-20. Every layout check passed: `uv sync`, an editable install resolving under
`src/`, pytest (two smoke tests), ruff, ruff format and strict ty (all 164 rules from
`ty explain rule` set to `error`). `uv build` produced a wheel and an sdist with no `tests/`
folders. One change beyond the plan: the sdist also excludes `/.beads`, because Hatch was
packaging it. `docs/DECISIONS.md`, `README.md` and `.env.example` were added.

Later on 2026-12-20 the tool config was switched to `agent-setup/pyproject-small.toml`:
ruff `ALL`, ty `all = "error"` with warnings treated as errors, strict pytest with
warnings as errors, and CPU-only torch. It was adapted to keep Hatchling and the tests inside
`src/`. The gate and the build checks pass again. Details are in `docs/DECISIONS.md`.

## Step 2: Contracts and the eval loader

**Status:** done

This step finishes lesson 1. Write every boundary model from section 7 in
`src/sheet_rag/contracts/models.py` before any logic. That means the `Status` and `Reason` enums;
the CSV, XLSX and policy locations as one discriminated union; `Citation`; `SourceRow`;
`Request`; the tool arguments and the `ToolCall` union that acts as the tool allowlist;
`Evidence` and `ToolResult`; `DraftAnswer` and `Answer`; and the eval and report models. All of
them use Pydantic v2 APIs only. The `Answer` validator gets its own unit tests: `answered` and
`absent` need at least one citation and no reason, `unanswered` and `failed` need a reason, and
`value` is allowed only when the status is `answered`. Then add the evaluation inputs. Create
`evals/extra_cases.csv` with X-1 to X-5 and `evals/case_expectations.csv` with the expected
reason, tool, locations and fault for all eleven cases. Write `evaluation/cases.py`, which merges
those two files with the read-only `data/known_answers.csv` into `Case` models. Finally, write
`evaluation/scoring.py` and `evaluation/report.py`, and a stub harness that returns `failed` for
every case, wired to a `sheet-rag evaluate` command.

The step is done when `sheet-rag evaluate` runs and reports `0/11` on every stage, except
`completed`, where KA-6 passes because it expects `failed`. Counts are shown with denominators.
`uv run pytest`, ruff and ty must all pass, and `docs/DECISIONS.md` gets an entry for the step.

Progress on 2026-12-20: all the work is in place and the gate passes (format, ruff, ty, 56
tests); `uv build` shows no `tests/` folders. `sheet-rag evaluate` runs for one format or both
and writes a JSON report per format to `artifacts/reports/`. The exit check as first written
(0/11 on every stage) cannot be met with honest scoring. Decision 7 accepted the actual counts
instead: parse 0/11, route 0/11, retrieval 0/11, status 1/11, reason 0/11, value 8/11,
citations 5/11, citation_verified 5/11, schema_valid 11/11 and completed 1/11. Section 21 of the
architecture was updated to match, with a dated note. Done on 2026-12-20. Decisions
8 to 10 record what the code adds to section 7 and what the stub and the report leave out.

## Step 3: Load and validate the CSVs

**Status:** done

This step is lesson 2. Add `sources.toml`, the manifest that maps each logical table to its file,
and `sources/manifest.py` to parse it. Add `sources/detect.py`, which tells CSV from XLSX by
the file's first bytes, rejects `.xls`, `.xlsm` and oversized files, and fails when the extension
disagrees with the content. Add `sources/csv_loader.py`, which reads each record with its
starting line number and raw text, checks the header against the declared columns, and skips
blank lines but records them. Then build `ingest/`: the declared schemas that type every raw
value (dates as ISO dates, amounts as `Decimal`, never floats); deduplication of
`counterparty_map`, where an exact duplicate is dropped with its location and a conflicting one
fails; the unit table that converts `USD_THOUSANDS` to USD; the snapshot checks; the DuckDB load
with provenance columns; and the ingestion report. Add `evaluation/citations.py`, an independent
check that re-reads each `CsvLocation` without the project's loaders. Finally, add the
`sheet-rag ingest` and `sheet-rag inspect` commands, and make `sheet-rag evaluate` ingest each
format's sources so that the `parse` stage is scored for real.

The step is done when the ingestion report shows 4/4/2/2 rows read for exposures,
counterparty_map, snapshots and user_desks, one duplicate dropped with its line number, and one
unit conversion. Every loaded row's location must pass the independent check, and
`sheet-rag inspect data/exposures.csv` must show lines and values. The gate must pass, and the
README eval score and `docs/DECISIONS.md` must be updated.

Done on 2026-12-20. `sheet-rag ingest` reads 4/4/2/2 rows and loads 4/3/2/2. It drops the
duplicate at `data/counterparty_map.csv:3`, converts EXP-003 from 250 USD_THOUSANDS to
250,000 USD, and verifies all 11 loaded row locations with the independent check.
`sheet-rag inspect data/exposures.csv` lists each line and its values. With CSV ingestion working,
`sheet-rag evaluate` now scores CSV `parse` at 11/11. The gate passes with 117 tests. Decisions 11
to 13 record the report's read and loaded counts, the module and command layout, and what was
deferred.

## Step 4: Citations from stored provenance

**Status:** done

This is the first of the lesson 3 steps. Every row in DuckDB carries its provenance in the
columns `src_file`, `src_kind`, `src_line`, `src_sheet`, `src_range` and `src_text`. A new module,
`tools/provenance.py`, validates those columns (`read_provenance`) and turns a CSV row into a
`Citation` whose location is a `CsvLocation` with its line and raw text, and whose quote is the
stored source text (`citation_from_provenance`). It is its own module because both the exposure
tool and, later, the evaluation's location checks need the same mapping. A row with an unknown
`src_kind`, missing or mistyped columns, or columns that contradict its kind is an error, never a
guessed location.

The plan also mapped XLSX rows to a table-level `XlsxLocation`. That cannot be done from what the
store keeps without inventing a range or guessing how to split the cells, so XLSX rows are refused
with an error that names lesson 6 (Decision 16). The `sample_database` builder planned for Step 5
moved here, because this step's test is the first to need a loaded database.

Files (3): `tools/provenance.py`, `tools/tests/test_provenance.py` and `tests/builders.py`
(modified). Size: about 190 lines.

The step is done when tests show that the stored EXP-002 row becomes a citation to
`data/exposures.csv` line 3 that passes the independent check, that an XLSX row is refused, and
that bad provenance is rejected. The gate must pass.

## Step 5: The `lookup_exposures` tool

**Status:** done

This step adds `tools/exposures.py`, the tool from section 11.1, in the order the section gives.
First it resolves the user. Then it resolves the counterparty by a case-insensitive exact match
on name or id, with no fuzzy matching. It checks the desk permission before reading any exposure
row, so a denied answer reveals nothing. Then it checks the snapshot and runs the fixed
parameterized query. It returns `absent` with the snapshot row as evidence, or `found` with a
`Decimal` total. Each found row becomes evidence with its citation (from Step 4) and conversion
text, and the SQL and its parameters are kept in the `ToolResult`. The tool gets a read-only
DuckDB connection from its caller and never opens one itself. The tool tests and, later, the
harness tests use the `sample_database` builder added in Step 4. The user, counterparty and
permission checks are one helper that returns either the counterparty id or the reason it may not
be used. Each found row's stored `amount_usd` is checked against converting its `amount` by its
unit, and a mismatch raises an error rather than producing a total.

Files (2): `tools/exposures.py` and `tools/tests/test_exposures.py`. Size: about 330 lines,
roughly half of them tests.

The step is done when the tool returns the expected finding for every exposure case:

- KA-1: found, 1,750,000 USD, citing EXP-002 and EXP-003 at `data/exposures.csv` lines 3 and 4.
- KA-2: absent, citing SNAP-2026-12-31 at `data/snapshots.csv` line 3.
- KA-3: `no_snapshot`.
- KA-4: `access_denied`, with no evidence and no exposure query run.
- X-1: 800,000 USD for `rates_analyst`.
- X-2: 1,200,000 USD from EXP-001.
- X-3: `unknown_counterparty`.

An unknown user gives `unknown_user`, and an ambiguous name gives `ambiguous_counterparty`. A test
drops the exposures table before a denied lookup, to show the denial never reads it.
Every citation must pass the independent check, and the gate must pass.

## Step 6: Model interface and the scripted model

**Status:** done

This step defines what the harness may ask of a model, and the scripted model that tests and
evals will use. `model/base.py` is the interface. It has two calls: `route`, for a request, and
`explain`, for a request and a tool result. Each returns the raw text the model produced and the
model id. The file also defines the errors a model call can raise: a timeout, and other model
errors. Prompts stay out of the harness; the Mistral client in lesson 5 builds its own prompts
behind this interface. `model/scripted.py` is `ScriptedModel`. It plays back a list of outputs in
order, raises a scripted fault such as a timeout when the script says so, records every call,
and fails clearly when its script runs out. The interface and its first implementation share a
step because the interface alone has no behavior to test.

As built, the interface is the `ChatModel` protocol of section 12.1. It is async, and both calls
take an optional `repair` argument for the one re-ask in section 12.2 (Decision 17). Running past
the end of the script raises `ScriptExhaustedError`, which is a `ModelError`.

Files (3): `model/base.py`, `model/scripted.py` and `model/tests/test_scripted.py`. Size: about
230 lines.

The step is done when tests show that the scripted model returns its outputs in order, raises
its scripted timeout as the interface's timeout error, records each call with its kind and
inputs, and raises a clear error when its script is exhausted. The gate must pass.

## Step 7: The tool registry

**Status:** done

Section 11 says tools are registered in an allowlist, `tools/registry.py`. This step adds it.
`run_tool` takes a validated `LookupExposuresCall` or `SearchPolicyCall`, the caller's read-only
DuckDB connection and the user id, and dispatches to the matching tool. `search_policy` is in the
allowlist but has no tool until lesson 4, so calling it raises `ToolUnavailableError` naming the
lesson instead of guessing. The registry also answers rule 5 of section 13.1: `source_exists`
says whether a source id exists in the tables the tools cite (`exposures.row_id`,
`snapshots.snapshot_id`), so answer validation can check every citation's source without knowing
the schema. A `none` call is not a tool and never reaches the registry; the run loop handles it.

The sample-database and read-only connection fixtures, now needed by two tool test modules,
moved from `test_exposures.py` into `tools/tests/conftest.py`.

Files (4): `tools/registry.py`, `tools/tests/test_registry.py`, `tools/tests/conftest.py` (new)
and `tools/tests/test_exposures.py` (fixtures removed). Size: about 120 lines added.

The step is done when tests show that a `lookup_exposures` call returns the same result as calling
the tool directly (KA-1), that the user id is passed through (KA-4 is denied for `sean`), that a
`search_policy` call raises `ToolUnavailableError`, and that `source_exists` is true for EXP-002
and SNAP-2026-12-31 and false for an unknown id. The gate must pass.

## Step 8: Answer validation

**Status:** done

This step adds `harness/validate_answer.py`, which turns a tool result and the explainer's draft
into the final `Answer`, following section 12.3 and the lesson 3 rules of section 13.1. Status,
value, unit and citations come from the tool result, never from the draft: `found` becomes
`answered` with `total_usd` in USD, `absent` becomes `absent`, and the citations are the
evidence citations in order. The draft supplies only the explanation. The checks:
`cited_source_ids` must be a subset of the evidence source ids (rule 1), every citation's source
must exist (rule 5, through the registry's `source_exists`), and an `answered` or `absent` answer
must carry a citation (rule 4, also enforced by the `Answer` model). A failed check gives
`failed` with `validation_failed` and names the check in the explanation. A tool result of
`unanswered` becomes an `unanswered` answer with the tool's reason and no explainer call. For a
policy result, `supported = false` gives `unanswered`, `no_supporting_passage`. The number and
zero checks of rules 2 and 3 belong to lesson 4 and are not in this step.

As built, the module also holds the small `failed` and `unanswered` answer builders the run loop
uses, so every answer the harness returns is built in one place. The source check is passed in
as a function (`source_exists`), which keeps this module free of DuckDB; the run loop binds it to
the registry's `source_exists` and its connection.

Files (2): `harness/validate_answer.py` and `harness/tests/test_validate_answer.py`. Size: about
270 lines.

The step is done when tests show the KA-1 answer (1,750,000 USD, citing EXP-002 and EXP-003),
the KA-2 absent answer citing the snapshot, the KA-4 unanswered answer with `access_denied`, a
draft citing a source not in the evidence rejected as `validation_failed`, a citation whose
source does not exist rejected, and an unsupported policy draft giving `no_supporting_passage`.
The gate must pass.

## Step 9: The run loop

**Status:** done

This step replaces the lesson 1 stub in `harness/run.py` with the run loop of section 12.3.
`run_question` becomes async and takes the request, a `ChatModel` and the read-only DuckDB
connection. It asks the model to route, validates the output as a `ToolCall`, re-asks once with
the validation error if it is invalid, and then either answers `unanswered`, `no_tool_applies`
for a `none` call, or runs the tool through the registry. A tool result of `unanswered` is
answered without calling the explainer. Otherwise it asks the model to explain, validates the
`DraftAnswer` the same way, and builds the answer with Step 8. The bounds of section 12.2 apply:
at most 4 model calls and 1 repair per output, and 60 seconds for the whole run. Running out
gives `failed` with `budget_exceeded`, a model timeout gives `model_timeout`, another model error
gives `model_error`, and invalid output after the repair gives `invalid_model_output`. The
`RunRecord` keeps the tool call, the tool result, the model call count, `schema_valid` and the
latency. Keeping every raw model output for replay is the trace's job, in lesson 5.

The CLI's `evaluate` now loads each format's validated tables into a temporary DuckDB file and
passes a scripted model with an empty script, so every run still fails with `model_error` and the
scores do not change. Per-case scripts come in a later step.

As built, the bounds are a `RunLimits` model with the section 12.2 defaults; lesson 5 can fill it
from settings. A tool's own exceptions (a database error, bad stored provenance, or
`ToolUnavailableError` for `search_policy`) are raised rather than turned into a model failure,
because none of the run's failure reasons describes them. For a format whose ingestion failed,
`evaluate` passes a connection to an empty in-memory database.

Files (4): `harness/run.py`, `harness/tests/test_run.py`, `cli.py` and `tests/test_cli.py`.
Size: 448 changed lines.

The step is done when tests with scripted models show that KA-1, KA-2, KA-3, KA-4, X-1, X-2, X-3
and X-4 end with the expected status, reason, value and citations; that a scripted timeout gives
`model_timeout` (KA-6); that invalid output is repaired once and then fails as
`invalid_model_output`; that the call budget gives `budget_exceeded`; and that `sheet-rag
evaluate` reports the same counts as before. The gate must pass.

## Step 10: Stub out `search_policy`

**Status:** done

Until now a `search_policy` call raised `ToolUnavailableError`, so once the eval runs real
per-case scripts, KA-5 and X-5 would crash the eval instead of scoring. This step adds
`tools/policy_search.py` with a stub `search_policy(args)` that returns what section 11.2 says
the real tool returns when no passage scores above the threshold: `unanswered` with
`no_supporting_passage` and no evidence. With no policy index yet, that is the honest result for
every query. The registry dispatches to it, and `ToolUnavailableError` is removed because nothing
raises it any more. Lesson 4 replaces the stub's body with BM25 over sentence chunks, keeping the
signature.

Files (5): `tools/policy_search.py`, `tools/tests/test_policy_search.py`, `tools/registry.py`,
`tools/tests/test_registry.py` and `harness/run.py` (one docstring line). Estimated size: about
60 lines.

The step is done when tests show that the stub returns `unanswered`, `no_supporting_passage`
with no evidence, and that a `search_policy` call through the registry gets that result. The gate
must pass.

## Step 11: Skip the runs for a format that did not ingest

**Status:** done

Decision 18 chose to skip running the cases for a format whose ingestion produced no tables
(today, XLSX). Running them would send tool calls to an empty database and crash `evaluate` once
cases have real scripts. `evaluation/scoring.py` gets `score_not_run(case, run_format, detail)`,
which returns a case result with a `failed` answer, reason `ingestion_failed`, and every stage
failed as not reached. The reason is added to `Reason` in `contracts/models.py`. `evaluate` uses
it for a format without tables and runs the cases only when ingestion succeeded, so the temporary
database no longer needs an empty fallback.

Files (5): `contracts/models.py`, `evaluation/scoring.py`, `evaluation/tests/test_scoring.py`,
`cli.py` and `tests/test_cli.py`. Estimated size: about 80 lines.

The step is done when tests show that a case that was not run fails every stage with the detail
naming ingestion, that `evaluate --format both` reports 0/11 on every XLSX stage and the
unchanged counts for CSV, and that the gate passes.

## Step 12: Per-case model scripts for the eval

**Status:** done

Until now `evaluate` runs every case with an empty model script, so every run fails. This step
adds `evaluation/scripts.py`, which gives each case the raw outputs a correct model would produce:
the routing call as `ToolCall` JSON (the counterparty and date taken from the question) and, where
the tool finds something, the explainer's `DraftAnswer` JSON citing the evidence. They are written
as raw text, exactly as a model would send it, so the run loop's parsing and validation are
exercised. A case with a `fault` gets the fault as the model call after its script: KA-6 routes
like KA-1, the tool runs, and the explainer call times out (Decision 19). A case with no script
gets an empty one, which fails visibly as `model_error` naming the exhausted script. The
scripts encode routing and explanation only: values, statuses and citations still come from the
tools and the answer validation, so a correct score here is earned by the code.

Files (4): `evaluation/scripts.py`, `evaluation/tests/test_scripts.py`, `cli.py` and
`tests/test_cli.py` (new expected counts). Size: about 200 lines.

With the scripts, CSV scores parse 11/11, route 11/11, retrieval 9/11, status 9/11, reason 9/11,
value 11/11, citations 9/11, citation_verified 5/11 (still the placeholder), schema_valid 11/11
and completed 11/11. The two misses on each answer stage are KA-5 and X-5, which wait for the
policy tool in lesson 4.

The step is done when tests show that every case has a script that parses as the model output
the run loop expects, that KA-6's script routes like KA-1 and then times out, and that `evaluate` reports the new CSV
counts, worked out case by case in the test. The gate must pass.

## Step 13: Logical locations for citations

**Status:** done

The `citation_verified` stage (section 15.2) passes when every citation passes the independent
check and maps to the case's `expected_locations`. Those name logical rows, such as
`exposures:EXP-002` or `POL-001:3-4`, so that one expectation file serves both formats. This step
adds the mapping to `evaluation/citations.py`: a `CitationChecker`, built from the project root and
the manifest's file-to-table map, that returns for each citation its logical location and the
result of the independent check. A CSV citation maps to `<table>:<source id>` by its file; a
policy citation maps to `<document>:<line range>`. An XLSX citation, or a file the manifest does
not name, maps to nothing and is reported as unmapped, never guessed.

The checker takes the file-to-table map as plain data rather than reading the manifest itself,
so the verifier still depends on nothing the loaders use.

Files (2): `evaluation/citations.py` and `evaluation/tests/test_citations.py`. Size: about 115
lines.

The step is done when tests show that the EXP-002 citation maps to `exposures:EXP-002` and
passes, that the snapshot citation maps to `snapshots:SNAP-2026-12-31`, that a policy citation
maps to `POL-001:3-3`, that a citation to a file outside the manifest is unmapped, and that a
citation whose quote does not match its line fails the check. The gate must pass.

## Step 14: Score `citation_verified` with the independent check

**Status:** done

This step replaces the lesson 1 placeholder for `citation_verified` in `evaluation/scoring.py`.
`score_case` receives the `CitationChecker` from Step 13. The stage passes when every citation
passes the independent check and the set of their logical locations equals the case's
`expected_locations`; the detail names each failed check or each missing or extra location. A
case with no citations passes only when it expects no locations. `evaluate` builds the checker
from each format's manifest.

As built, the checker is a required keyword argument of `score_case`, so no caller can score
without it; the report test needed a one-line checker too, which made a fifth file. Stages are
collected by stage and returned in `Stage` order, so `citation_verified` can take the checker
without breaking the order.

Files (5): `evaluation/scoring.py`, `evaluation/tests/test_scoring.py`, `cli.py`,
`tests/test_cli.py` and `evaluation/tests/test_report.py`. Size: about 180 lines.

CSV now scores citation_verified 9/11. KA-1 to KA-4, KA-6 and X-1 to X-4 pass every stage; KA-5
and X-5 wait for the policy tool in lesson 4.

The step is done when tests show that the KA-1 citations pass, that a citation with a wrong quote
or an unexpected location fails with that named in the detail, and that `evaluate` reports the
new `citation_verified` count. The gate must pass.

## Step 15: Must-not-ship checks

**Status:** done

Section 15.5 lists the hits that fail an eval run whatever the stage scores say. This step adds
them as `evaluation/must_not_ship.py`: one function that takes a case, its run record and a way to
ask whether a source id is in the index, and returns a described hit for each rule the run breaks.
The rules are an `answered` or `absent` answer with no citations, a citation whose source id is
not in the index, any answer with value 0, an exposure explanation with a number that §13.1
does not allow, an `access_denied` answer that carries a value, a citation, a row id or an
amount, and a `failed` answer that has a value.

The number rule is checked here on its own, not by calling the run's validation, because the run
does not apply §13.1 rules 2 and 3 until lesson 4 and because the eval must not trust the code it
grades. A number in an exposure explanation is allowed when it equals the answer's value or an
evidence amount, written as `1750000`, `1,750,000` or `1.75 million`, or when it is part of a date
that appears in the question. Section 14's check that X-5's quote has no `IGNORE` waits for the
policy tool in lesson 4, since X-5 has no citations yet.

`evaluate` runs the checks for every case while the eval database is open, writes the hits into
the report's `must_not_ship` field, prints them under the stage counts, and exits with code 1 if
any format has a hit. A format that was not run has no answers to check, so it has no hits.

Files (5): `evaluation/must_not_ship.py`, `evaluation/tests/test_must_not_ship.py`,
`evaluation/report.py`, `cli.py` and `tests/test_cli.py`. Size: about 250 lines.

As built (about 350 lines), source ids such as `EXP-002` and `SNAP-2026-12-31` are not read as
numbers, and a date the question does not give is its own hit, named as the date, rather than
three stray numbers. Several rules (an uncited `answered` answer, a `failed` answer with a value)
are already blocked by the `Answer` model, so their tests build the answer with
`model_construct`: the eval check holds even if the contract were loosened. A test that scripts
KA-1's explanation to say 3,500,000 shows `evaluate` printing the hit and exiting 1.

The step is done when tests show that each rule produces a hit when broken and none when kept,
that KA-1's real run has no hits, that a number in the explanation not equal to the value, an
evidence amount or a question date is a hit, and that `evaluate` prints `must-not-ship hits: 0`
for both formats and exits 0. The gate must pass.

## Step 16: BDD answer-contract scenarios

**Status:** done

Section 16 asks for answer-contract scenarios written in Gherkin, so the contract can be read as
plain sentences. This step adds `harness/tests/bdd/features/answer_contract.feature` with one
Scenario Outline, its step definitions in `harness/tests/bdd/steps/answer_contract.py`, and the
test module `harness/tests/bdd/test_answer_contract.py` that binds the feature.

Each example loads the CSV sources into a fresh DuckDB file, scripts the model for the case with
`script_for`, has the case's user ask the case's question through `run_question`, and then checks
the status, the reason, the value, that every citation passes the independent check, and that the
citations' logical locations are the expected ones. The examples are the lesson 3 exposure cases
in CSV: KA-1 to KA-4 and X-1 to X-3. The XLSX rows are left out until XLSX ingestion exists in
lesson 6, and KA-5, X-5 and KA-6 are left out because they belong to the policy tool and to fault
handling, not to the exposure contract.

pytest-bdd puts a step's fixture into the module that defines it, so steps in their own module
are not seen by a test elsewhere. Following the pytest-bdd documentation on generated steps, the
steps module exposes one function that defines the steps with `stacklevel`, and the test module
calls it once, so the steps stay in `steps/` and no star import is needed.

Files (3): the feature file, the steps module and the test module. Size: about 150 lines.

As built (about 155 lines; the empty `features/.gitkeep` is removed now that the folder has a
file), the examples also check the value and the citations' logical locations, so each example
states the whole contract for its case. pytest rewrites asserts only in test modules, so a bare
assert in the steps module failed with no detail; each step now says what it got and what it
expected, and a broken example reads `status unanswered, expected absent`.

The step is done when `uv run pytest` collects and passes the seven scenarios, and a broken
example (a wrong expected status) fails with the status named. The gate must pass.

After these steps, lesson 3's exit check (section 21) should hold: KA-1 to KA-4 and X-1 to X-3
pass every stage with citations, and the must-not-ship checks are clean.

## Step 17: The policy loader

**Status:** done

Lesson 4 starts with the policy documents. Section 8.5 says each `POL-00N.md` is one document
whose id is its file stem, with a `# title` on line 1 and the passage after the first blank
line. This step adds `sources/policy_loader.py`, which splits each passage into sentences and
keeps the line range each sentence covers, and a `PolicyChunk` contract in
`contracts/models.py` holding the chunk id (`POL-003#s1`), its text and its citation. The
citation's source id is the document id, its location is the file and line range, and its quote
is the exact sentence, so a citation never quotes the whole passage.

A sentence ends at `.`, `!` or `?` followed by white space or the end of the passage. A sentence
that runs across a line break is joined with one space and covers both lines. A file with no
title or no blank line after it is a `SourceError` naming the file, never a guessed passage.

Files (3): `contracts/models.py`, `sources/policy_loader.py` and
`sources/tests/test_policy_loader.py`. Size: about 160 lines.

As built (about 200 lines), the exact span of POL-003's first sentence is line 3 only, while
section 8.5 and X-5's expectation both say 3-4. Lines joined by a sentence that crosses a line
break now form one block that every sentence in it cites (Decision 20). The chunk contract
refuses a citation that is not a policy location or that belongs to another document.

The step is done when tests show the chunk counts and line ranges of section 8.5 (POL-001 gives
lines 3 and 4, POL-002 gives lines 3-4, POL-003 gives lines 3-4 twice), that POL-003's first
quote is `Collateral haircuts apply to the watchlist only.` with no injected text, that every
chunk's quote appears (white space normalized) in the file lines its location names, and that a
file without a title is refused. The independent checker in `evaluation/citations.py` has no
policy verifier yet (section 13.2); that is its own step, before the eval scores policy
citations. The gate must pass.

## Step 18: BM25 policy search

**Status:** done

Section 11.2 asks for BM25 over the sentence chunks, with simple lowercase tokenization,
returning the top 3 chunks whose score is above a threshold (`policy_top_k = 3`,
`policy_min_score = 0.5` in section 18) as `policy_passage` evidence, and `unanswered` with
`no_supporting_passage` when no chunk clears the threshold. This step adds a `PolicyIndex` to
`tools/policy_search.py`, built from the loader's chunks with `rank-bm25` (already a
dependency), with a `search` method that returns a `ToolResult`. The index also answers whether a
document id is in it, which §13.1 rule 5 needs.

The stub `search_policy(args)` stays as it is until Step 19 wires the index into the registry,
so this step changes no behavior outside the module and its tests. The top-k and threshold are
constructor arguments with the section 18 defaults; the `Settings` class arrives with the model
client in lesson 5.

Files (2): `tools/policy_search.py` and `tools/tests/test_policy_search.py`. Size: about 140
lines.

As built (about 190 lines), KA-5's query scores POL-001's thousands sentence 3.65 and its
first sentence 0.57, both above the 0.5 threshold, so both come back, best first. X-5's query
scores only POL-003's first sentence, and the injected second sentence scores 0. An index
over no chunks finds nothing, which Step 19 uses as its default. A score must be strictly
above the threshold.

The step is done when tests show that KA-5's query finds POL-001's thousands sentence, that
X-5's query finds POL-003's first sentence and not its injected second sentence, that a query
sharing no words with any chunk is `unanswered` with `no_supporting_passage`, that no more than
three chunks come back, and that the index knows `POL-001` and not `POL-999`. The gate must pass.

## Step 19: Wire the policy index into the run loop

**Status:** done

This step lets the run loop use a policy index. `run_tool` and `run_question` take a
`policy_index` keyword; `search_policy` calls go to the index, and rule 5's source check passes
a policy document id when the index holds it.

Making the argument required would also change every caller (the CLI, the BDD steps and the
must-not-ship test) and push the step past five files. So this step adds it with a default of
an empty index, which finds nothing, exactly as the stub did, and the next step makes the eval
pass the real index. Callers that never ask policy questions keep working unchanged.

Files (4): `tools/registry.py`, `tools/tests/test_registry.py`, `harness/run.py` and
`harness/tests/test_run.py`. Size: about 120 lines.

As built (5 files, about 180 lines), answer validation also needed a change: it treated every
`found` result as an exposure total, so a found policy result failed with "found exposure result
has no total" and would have been given a value and a unit. Now only a found exposure result
carries a value and `USD`; a policy answer is its cited passages. That made `harness/validate_answer.py`
the fifth file; the end-to-end policy tests in `test_run.py` cover it. Removing the stub would
have touched `tools/policy_search.py` and its test too, making seven files, so the stub (now
unused) and the empty-index defaults are both removed in the step that makes every caller pass
the real index. The run loop keeps its two sources together in a small `_Sources` holder, whose
`exists` method is the rule 5 check.
The step is done when tests show that a run routed to `search_policy` with a real index returns
an `answered` policy answer with no value, citing the sentence the index found, that a draft
marked unsupported is `unanswered` with `no_supporting_passage`, that with no index it
is `unanswered` with `no_supporting_passage` as before, and that `source_exists` knows policy
ids from the index. The gate must pass.

After these steps, the eval still runs with the empty index.

## Step 20: Verify policy citations independently

**Status:** done

Section 13.2 says a policy citation is checked by reading lines `line_start` to `line_end` of the
file and confirming the quote appears in their joined text, with white space normalized. The
independent checker in `evaluation/citations.py` has had no policy verifier until now; it
reported "no verifier for policy yet". This step adds it, reading the file directly and never
through the policy loader, so a loader bug cannot vouch for itself.

Files (2): `evaluation/citations.py` and `evaluation/tests/test_citations.py`. Size: about 70
lines.

As built (about 90 lines), the check needs the quote, so it lives in `verify_citation`. A bare
policy location passed to `verify_location` fails with "a policy location needs its quote"
rather than passing unchecked. The test that every chunk verifies uses the loader only to list
the chunks; the verifier itself reads the files directly.

The step is done when tests show that every chunk the loader produces passes the check, that a
quote that is not in the named lines fails with the lines it read, that a sentence split across
two lines passes, that a range past the end of the file fails, and that a missing file fails.
The gate must pass.

## Step 21: One logical location per cited policy document

**Status:** done

Decision 21 merges an answer's citations to one policy document into a single logical location,
from the first cited line to the last, so KA-5's two POL-001 sentences map to `POL-001:3-4` as
its expectation says. This step adds `CitationChecker.logical_locations(citations)`, which maps
row citations as before and merges policy ranges per document, and has the `citation_verified`
stage compare that set with the case's `expected_locations`. Each citation is still checked on
its own, so the merge cannot hide a wrong quote; the gap that Decision 21 notes (uncited lines
inside a merged range) is named in the method's docstring.

Files (4): `evaluation/citations.py`, `evaluation/tests/test_citations.py`,
`evaluation/scoring.py` and `evaluation/tests/test_scoring.py`. Size: about 90 lines.

As built (about 100 lines), a scoring test builds KA-5's answer from the loader's two POL-001
chunks and shows `citation_verified` passing against `POL-001:3-4`. Unmapped citations stay out
of the merged set and are still reported by each citation's own check.

The step is done when tests show that POL-001 lines 3 and 4 map to `POL-001:3-4`, that one
POL-003 citation maps to `POL-003:3-4`, that row citations map as before, that citations to two
documents give one location each, and that `evaluate` reports the same counts as before. The
gate must pass.

## Step 22: Evaluate with the real policy index

**Status:** done

This step lets the eval answer policy questions. `evaluate` builds a `PolicyIndex` from the
manifest's policy folder, passes it to every run, and uses it in the must-not-ship source check,
so a policy citation is known to the index. `evaluation/scripts.py` gets the explainer drafts for
KA-5 and X-5 (each citing its document, with `supported` true), so those runs reach answer
validation instead of running out of script.

Files (4): `cli.py`, `evaluation/scripts.py`, `evaluation/tests/test_scripts.py` and
`tests/test_cli.py`. Size: about 80 lines.

As built (about 95 lines), CSV now scores 11/11 on every stage with no must-not-ship hits. A
new script test checks that every case whose tool should find something has an explainer
draft. A malformed policy document still stops `evaluate` with the loader's `SourceError`,
which names the file; whether it should instead count as a failed ingestion is left for the
step that folds policies into ingestion, if one is needed.

The step is done when `evaluate --format csv` reports every stage at 11/11 with no must-not-ship
hits, worked out case by case in the test, and the gate passes.

After these steps, lesson 4 still needs the §13.1 number and zero checks in answer validation
(its exit check rejects a scripted explainer that reports 0 for KA-1), the explainer's delimited
evidence, which arrives with the real model's prompt, and the removal of the stub and the
empty-index defaults once every caller passes the real index.

## Step 23: Explanation number checks

**Status:** done

This step adds the checks behind section 13.1 rules 2 and 3 as a module of their own,
`harness/explanation_numbers.py`, with no knowledge of the run loop. It finds the numbers in an
explanation, reading `1750000`, `1,750,000` and `1.75 million` as the same number and leaving
out source ids such as `EXP-002` and ISO dates, which are checked on their own. Rule 2 reports
every number that is neither the computed total nor an evidence amount, and every date that the
question does not give. Rule 3 reports a stated zero, as the digit `0` or the word `zero` or
`nil`, unless the computed total is zero. "No exposure rows" is not a stated zero: an absent
answer is not a value of 0. The run gets its own parser rather than sharing the eval's
([Decision 22](DECISIONS.md#decision-22-whether-answer-validation-shares-the-evals-number-checker)).

Files (2): `harness/explanation_numbers.py` and `harness/tests/test_explanation_numbers.py`.
Size: about 150 lines.

As built (about 190 lines, most of them parametrized test cases), the module has one entry
point, `explanation_problems`, which returns every broken rule, each prefixed with its rule, so a
repair message can name them all. A `0` is reported once, under rule 3, not again under rule 2.

The step is done when tests show that the KA-1, KA-2, X-1 and X-2 scripted explanations pass,
that the three formats of 1,750,000 are allowed, that `1.6 million`, an undated `0`, the word
`zero` and a date the question does not give are each reported with the rule that caught them,
that a zero total allows a stated zero, and that source ids are not read as numbers. The gate
must pass.

## Step 24: Rules 2 and 3 in answer validation, with one repair

**Status:** done

This step applies Step 23's checks to every exposure answer. `validate_answer.py` gets
`explanation_problem(result, draft, question)`, which gives the first broken rule or `None`, and
`answer_from_result` takes the question and runs it with the other rules, so a caller that skips
the run loop still cannot build an answer that breaks them. In `harness/run.py` the explainer's
output is parsed and then checked, and a broken rule gets the one re-ask that section 13.1 asks
for ("repair once, then `failed`"), with the rule as the repair's error. When the re-ask still
breaks a rule, the answer is `failed` with `validation_failed` naming the rule, not
`invalid_model_output`, and `schema_valid` stays true, because the output was valid JSON.

Files (4): `harness/validate_answer.py`, `harness/run.py`,
`harness/tests/test_validate_answer.py` and `harness/tests/test_run.py`. Size: about 140 lines.

As built (5 files, about 190 lines), two changes came from the linter rather than the plan.
`answer_from_result` would have had six parameters, so the question and the source check travel
together as `AnswerChecks`, the things the section 13.1 rules check a draft against. And
`_Run.answer` would have had seven returns, so each failure exception maps to its reason through
one table. The fifth file is `tests/test_cli.py`: its must-not-ship test relied on the run
letting an overstated total ("3,500,000") through, which the run now rejects. It now patches the
run's number check to pass everything and shows that the eval's own check still stops the run,
which is the case Decision 22 keeps the two parsers apart for.

The step is done when tests show the lesson 4 exit check: a scripted explainer that reports 0
for KA-1 twice gives `failed` with `validation_failed` and rule 3; one that says 1.6 million and
then corrects itself gives KA-1 answered with three model calls; policy answers (KA-5's
"1,000") are not checked; and `evaluate --format csv` still scores 11/11 on every stage. The
gate must pass.

## Step 25: Remove the policy stub and the registry's empty-index default

**Status:** done

Every caller of the registry now has a real index to pass, so this step removes the scaffolding
from Steps 18 and 19. The module-level `search_policy` stub goes from `tools/policy_search.py`
with its test, and `run_tool` and `source_exists` in `tools/registry.py` take `policy_index` as a
required keyword. `NO_POLICIES` stays for now, because `run_question` still uses it as its
default; removing that default touches the run loop's tests, the BDD steps and the
must-not-ship tests, so it is its own step.

Files (4): `tools/policy_search.py`, `tools/tests/test_policy_search.py`, `tools/registry.py`
and `tools/tests/test_registry.py`. Size: about 40 lines.

As built (5 files, about 55 lines), the planning grep missed one caller:
`evaluation/tests/test_must_not_ship.py` checks KA-1's sources with `source_exists`, so it now
passes `NO_POLICIES` too, which made it the fifth file. The registry tests pass `NO_POLICIES`
wherever a test means "no documents".

The step is done when no code calls the stub, `run_tool` and `source_exists` cannot be called
without an index, the registry tests pass an index explicitly (an empty one where a test means
"no documents"), and the gate passes.

After these steps, lesson 4 still needs `run_question`'s empty-index default removed (the run
loop's tests, the BDD steps and the must-not-ship tests then pass an index, and `NO_POLICIES`
can move to the tests), and the explainer's delimited evidence, which arrives with the real
model's prompt in lesson 5. Its exit check is met: KA-5 and X-5 pass with the scripted model, a
scripted explainer that reports 0 for KA-1 is rejected, and X-5's quote has no injected text.

## Step 26: The run loop takes the policy index explicitly

**Status:** done

This step finishes lesson 4's clean-up. `run_question` takes `policy_index` as a required keyword,
like the registry since Step 25, so no run can search an empty index by accident. The real index
over `data/policies` is built once by a new `sample_policies(project_root)` in
`tests/builders.py`, next to `sample_database`, and the run loop's tests, the BDD answer-contract
steps and the must-not-ship tests use it instead of each building their own or relying on the
default. A test that means "no documents" passes an empty `PolicyIndex([])`.

Files (5): `harness/run.py`, `tests/builders.py`, `harness/tests/test_run.py`,
`harness/tests/bdd/steps/answer_contract.py` and `evaluation/tests/test_must_not_ship.py`.
Size: about 60 lines.

As built (5 files, about 50 lines), as planned. The run loop's tests use `NO_DOCUMENTS = PolicyIndex([])` for runs that never search policies and the builder's sample index for policy runs, so every test that means "no documents" says so.

The step is done when `run_question` cannot be called without an index, the three test modules
get the sample index from the builder, and the gate passes.

## Step 27: Remove `NO_POLICIES`

**Status:** done

After Step 26 the only user of `NO_POLICIES` in `tools/registry.py` is the registry's own tests,
so a constant that exists for tests no longer belongs in production code. The registry tests use
the builder's sample index, or `PolicyIndex([])` where they mean "no documents", and the
registry's docstring drops the empty-index note.

Files (2): `tools/registry.py` and `tools/tests/test_registry.py`. Size: about 25 lines.

As built (2 files, about 20 lines), as planned. The registry tests name their empty index `NO_DOCUMENTS` and take the sample index from `tests/builders.py`.

The step is done when `grep NO_POLICIES src` finds nothing and the gate passes. Lesson 4 is then
complete apart from the delimited evidence, which comes with the explainer prompt in Step 30.

## Step 28: Verify the Mistral API before coding

**Status:** done

Architecture section 24 asks for four facts to be checked against Mistral's current
documentation before the client is written, rather than taken from memory: the structured-output
options for chat completions (`response_format` with JSON mode or a JSON schema) and how
`mistral-medium-3-5` supports them; the model id string the API returns for it; rate-limit
responses (the status code and whether `Retry-After` is sent); and the token-usage fields in a
response, for the trace. The findings go into `docs/mistral-findings.md` with the date and the
source of each, and any choice they force, such as JSON schema against JSON mode, becomes a
decision. No code changes and no API calls: this is reading the documentation.

Files (1, plus `docs/DECISIONS.md` if a choice is needed): `docs/mistral-findings.md`. Size:
about 80 lines.

As built, the documentation left the error body, the `Retry-After` behavior and the returned model id open, so a short probe of the live API through `with-mistral` settled what it could, with the user's agreement to live calls in lesson 5. Two decisions came out of it: strict JSON schema (Decision 24, resolved) and the model's deprecation (Decision 25, left for the user).

The step is done when each of the four questions has an answer with its source, or is marked as
not documented with what the client will do instead.

## Step 29: Settings and the Mistral key

**Status:** done

This step adds the project's configuration in two modules, following the `with-mistral` wrapper
setup in `agent-setup/skills/running-commands-with-the-mistral-api-key` rather than section 18's
single class
([Decision 23](DECISIONS.md#decision-23-how-the-project-gets-the-mistral-key)).
`mistral_settings.py` is the skill's `settings.py`, adapted: `MistralSecrets` reads
`MISTRAL_API_KEY` from the environment only, never a `.env` file or a key file, into a
`SecretStr`, and `require_mistral_key()` returns it or exits with code 1 and a message that says
to rerun the same command as `~/.local/bin/with-mistral uv run sheet-rag ...`. `config.py` holds
everything else in one `Settings(BaseSettings)` under the `SHEET_RAG_` prefix (model, base URL,
paths, the section 12.2 budgets, and the policy `top_k` and threshold), also with no `.env`
file, and `Settings.run_limits()` builds the run's `RunLimits`, so the budgets have one source.
Scripted runs and evals never ask for the key. `.env.example` stays as the list of variables the
project reads, but its empty `MISTRAL_API_KEY=` line becomes a comment saying the key comes only
from `with-mistral`, and its header says no `.env` file is read.

Files (5): `config.py`, `mistral_settings.py`, `tests/test_config.py`,
`tests/test_mistral_settings.py` and `.env.example`. Size: about 200 lines.

As built (5 files, about 210 lines), as planned. `config.py` imports `RunLimits` from the run loop, so the budgets have one definition; nothing in the harness imports the settings, so there is no cycle.

The step is done when tests show the defaults and the `SHEET_RAG_*` overrides; that a fake key
containing `FAKEFAKEFAKE`, set with `monkeypatch.setenv`, is returned as a `SecretStr` that prints
as `**********`; that a missing, empty or blank key exits with the message naming
`with-mistral`; that a `.env` file holding a key is ignored; and that `run_limits()` matches the
settings. The gate must pass.

## Step 30: Prompts, with delimited evidence

**Status:** done

This step writes the two prompts as pure functions in `model/prompts.py`, each returning the chat
messages for one call. The router prompt gives the question and the tools' argument schemas
(taken from the `ToolCall` models, so they cannot drift) and asks for a `ToolCall` as JSON. The
explainer prompt gives the question, the computed total and unit, and each piece of evidence
inside `<document>` tags under the fixed preamble of section 14, and asks for a `DraftAnswer`.
Text that would close the delimiter early (`</document>` inside a source line) is escaped. A
repair turns a `Repair` into the extra messages of a re-ask: the previous output and the error.
This is the delimited evidence that lesson 4 left for the real model's prompt.

Files (2): `model/prompts.py` and `model/tests/test_prompts.py`. Size: about 200 lines.

As built (2 files, about 290 lines). `response_format(kind)` lives here too, next to the prompts, so the client stays generic. Each document block carries what code knows (source id, kind, USD amount, location) as attributes and the source text, escaped, as its body. The unit conversion text ("250 USD_THOUSANDS x 1000") is left out on purpose: its numbers are not ones rule 2 allows the explanation to state.

The step is done when tests show that the router prompt carries both tool schemas, that the
X-5 explainer prompt has the POL-003 sentence inside the delimiters after the preamble, that a
source line containing `</document>` cannot end the block, that the KA-1 prompt carries the
computed total, and that a repair adds the previous output and the error. The gate must pass.

## Step 31: The retry policy

**Status:** done

Section 12.2's retry rules become a module of their own, `model/retry.py`, with no HTTP calls in
it, so they can be tested exactly: which outcomes are retried (timeouts, connection errors, 429
and 5xx) and which are not (any other 4xx), the delay before each retry (exponential backoff with
jitter, from an injected random source), and `Retry-After` honored in both of its forms, seconds
and an HTTP date, with a cap so a bad header cannot stall the run past its timeout.

Files (2): `model/retry.py` and `model/tests/test_retry.py`. Size: about 160 lines.

As built (2 files, about 170 lines). `RetryPolicy` is a frozen dataclass whose random source is injected, so the tests fix the jitter. The policy classifies statuses only; the client maps httpx's timeout and connection errors to retries itself, which keeps httpx out of this module. The backoff uses `math.ldexp`, because `2**retry` on an int is typed as `Any`.

The step is done when tests show each status and error kind classified, the backoff sequence for
a fixed random source, both `Retry-After` forms parsed, a past or garbled date ignored in favor of
the backoff, and the cap applied. The gate must pass.

## Step 32: The Mistral client

**Status:** done

This step adds `MistralClient` in `model/client.py`, the second `ChatModel` after the scripted
one. It posts to `{base_url}/chat/completions` on an `httpx.AsyncClient` with the bearer key,
temperature 0 and the structured-output option chosen in Step 28, builds its messages with
Step 30's prompts, retries with Step 31's policy, and returns the reply text with the exact model
id the API reported. Timeouts that outlast the retries raise `ModelTimeoutError`, and every other
exhausted or unretried failure raises `ModelError`, with messages that never contain the key or
the request headers. The client never validates the reply itself; the run loop does that.

Files (2): `model/client.py` and `model/tests/test_client.py`. Size: about 300 lines, most of it
`httpx.MockTransport` tests.

As built (3 files, about 420 lines, with a line of `docs/mistral-findings.md` corrected). Rather than one constructor with eight parameters, the client takes its key, a `ClientConfig` (model, base URL, timeout, `RetryPolicy`, built from `Settings` by `ClientConfig.from_settings`) and, for tests, a transport and a `Pacing` (sleep and clock). Each attempt returns the reply or the failure, so the retry loop has no unreachable branch. When failures are mixed, the last one decides: a timeout after a 5xx ends as `model_timeout`, a 5xx after a timeout as `model_error`. A finish reason of `error` is a model error; a reply cut short goes to the run loop as text and fails validation there.

The step is done when MockTransport tests show a routed reply and an explained reply with the
returned model id, the request body (model, temperature 0, response format, messages) and the
bearer header, a 429 with `Retry-After` retried after the given delay, a 5xx retried and then
succeeding, a 400 not retried, repeated timeouts ending in `ModelTimeoutError`, and the fake key
absent from every error message. The gate must pass.

## Step 33: The client reports each call's attempts, status and tokens

**Status:** done

Split from the old Step 33, which needed six files. `ModelOutput` gains what only the client
knows about a call: how many attempts it took, the HTTP status of the reply, and the token usage
(`prompt_tokens`, `completion_tokens`, `total_tokens`, as `docs/mistral-findings.md` found them),
in a small `TokenUsage` model. `MistralClient` fills them in; the scripted model keeps the
defaults (one attempt, no status, no usage). Latency is not here: the run loop measures it around
each call, the same way for both models.

Files (3): `model/base.py`, `model/client.py` and `model/tests/test_client.py`. Size: about 80
lines.

As built (3 files, about 100 lines). The usage is read by validating the three counts into `TokenUsage` in strict mode, so a count sent as a string, a partial object or no usage at all gives none rather than a guess; the API's other usage fields are left out.

The step is done when tests show a reply after a 429 and a 503 reporting three attempts and
status 200, the usage read from the reply, a reply without usage giving none, and the scripted
model's outputs unchanged. The gate must pass.

## Step 34: Each model call recorded in the run

**Status:** done

The trace (section 19) needs each model call's latency, status code, token counts and retries,
the run's budget counts retries as well as repairs (section 12.2), and section 12.3 keeps every
raw model output in the run state so a run can be replayed with `ScriptedModel`. Step 33 has the client report what it
measured. This step adds a `ModelCallRecord` to the contracts (call kind, model id, attempts,
latency, status code, token counts, whether it was a repair, and the raw text; the scripted
model already has a `ModelCall` of its own, so the name differs) and has the run loop keep one `ModelCall` per call in the `RunRecord` and count every
attempt against `max_model_calls`. The scripted model reports one attempt and no tokens. The raw
text stays in memory: nothing in this step writes it anywhere.

Files (3): `contracts/models.py`, `harness/run.py` and `harness/tests/test_run.py`. Size:
about 130 lines.

As built: `ModelCallRecord` sits in the contracts with the call kind as a literal (the contracts do not import the model package) and the token counts flattened, and `RunRecord.calls` keeps one per call in order, failed runs included. The run counts each call before making it, so a call that raises still counts once, then adds the call's retries and fails with `budget_exceeded` ("5 model attempts, more than 4") if they took it over. The tests use a small wrapper around `ScriptedModel` that reports attempts, a status and token counts the way the client does, and replay KA-1, a repaired run and X-5 from their recorded raw text to the same answer. The test helper `_run` now takes any `ChatModel` and a policy index.

The step is done when tests show a KA-1 run with two `ModelCall` records in order, a repaired run
with three and the repair marked, an output whose retries push the run past four attempts ending
in `budget_exceeded`, and a recorded run replayed through `ScriptedModel` to the same answer. The
gate must pass.

## Step 35: Traces, with redaction

**Status:** done

This step adds `harness/trace.py`. `trace_for(record, request)` builds a `Trace` model from a run
with exactly the fields section 19 lists (run id, user id, the question's hash and length, the
tool call, the finding and reason, the evidence ids, the SQL text and parameter names, each model
call's latency, status, tokens and attempts, the final status and reason), and `write_trace`
appends it as one line to `artifacts/traces/<date>.jsonl`. Nothing the section forbids is in the
model to leak: no key, no headers, no document or cell text, no explanation. A logging filter
replaces the key's value and anything of the form `Bearer …` with `[REDACTED]`. Writing raw model
outputs is a separate, opt-in `write_raw_outputs`, for the `--record` flag.

Files (2): `harness/trace.py` and `harness/tests/test_trace.py`. Size: about 220 lines.

As built: `Trace` and `TraceCall` are Pydantic models with only the fields section 19 lists, so text has nowhere to go; `TraceCall` is built from `ModelCallRecord` without its raw text. `trace_for` takes the timestamp as an argument, so tests fix the date. Tool arguments are recorded (they are the validated arguments, not source text), and the SQL's parameter names but not their values. `retries` and `repairs` are totals over the calls. `RedactionFilter` rewrites each record's formatted message, so a key passed as a logging argument is caught too. `ScriptedModel` now accepts any sequence of steps, since it copies the script anyway; that is the step's third file.

The step is done when tests show a KA-1 trace with every listed field and none of the KA-1
explanation, quote or raw line text in the written JSON, the redaction filter replacing a fake
key and a bearer header in a log record (the unit test section 19 asks for), one line appended per
run, and raw outputs written only when asked. The gate must pass.

## Step 36: The `ask` command

**Status:** done

`sheet-rag ask "QUESTION" --user sean` answers one question with the real model and prints the
full `Answer` as JSON, citations included (section 17). It calls `require_mistral_key()` before
anything else, so a run without the wrapper stops with the missing-key message before reading a
file, then reads `Settings`, opens the ingested database read-only, builds
the policy index from the manifest, runs the question with `MistralClient`, writes the trace, and
with `--record` writes the raw outputs too. If `cli.py` passes about 350 lines with this command,
the step first moves the eval commands' helpers out to `evaluation/runner.py`, as its own
commit, rather than growing the module.

It runs as `~/.local/bin/with-mistral uv run sheet-rag ask ...`, and the README says so.

Files (3, or 5 with the split): `cli.py`, `tests/test_cli_ask.py` and `README.md`. Size: about
150 lines.

As built: `ask` checks the key first, then the settings and the database, and only then builds the policy index and opens DuckDB read-only. The manifest comes from `--sources` or `SHEET_RAG_SOURCES`, and every other path from the settings. The answer goes to stdout as JSON; the trace and raw-output paths go to stderr, so stdout stays parseable. `cli.py` grew to 323 lines, under the 350 that would have forced the split. The tests swap `MistralClient` in the CLI module for one on a mock transport, check the bearer header carries the fake key, and check that a missing key or database makes no request. The redaction filter from Step 35 is not installed yet: nothing in the project logs, and the trace has no field that could hold the key.

The step is done when tests, with `MistralClient` given a MockTransport, show KA-1 printed with
its value and both citations, a missing key exiting with code 1 and the `with-mistral` message before any request, a
missing database naming `sheet-rag ingest`, and a trace line written. The gate must pass.

## Step 37: KA-6's fault in a live run

**Status:** done

KA-6 expects the model to time out. The scripted eval injects that fault as the call after the
route (`evaluation/scripts.py`), but a live run has no script, and a real timeout cannot be
ordered up. This step adds `evaluation/faults.py` with `with_fault(model, fault)`: for no fault it
returns the model unchanged, and for `model_timeout` it returns a `ChatModel` that passes the route
call to the real model and raises `ModelTimeoutError` on the explain call without calling the
API. KA-6 then routes for real and fails the way section 12.2 says, as in the scripted eval.

Files (2): `evaluation/faults.py` and `evaluation/tests/test_faults.py`. Size: about 90 lines.

As built: `with_fault(model, fault, *, case_id)` returns the model itself for no fault, and otherwise a `TimeoutOnExplain` wrapper whose timeout message names the case ("KA-6: injected model_timeout"). The only fault the contracts define is `model_timeout`, so the wrapper needs no dispatch; a second fault kind would add one. If the live router does not choose `lookup_exposures` for KA-6, no explain call is made and the case fails on routing, which the scorer reports as it should.

The step is done when tests show the wrapper passing the route call through, raising the timeout
on the explain call with no call to the wrapped model, a run of KA-6 through it ending `failed`
with `model_timeout`, and no fault returning the model itself. The gate must pass.

## Step 38: The eval runner, out of the CLI

**Status:** done

`cli.py` is 323 lines, and `--live` would take it past the 350 that Step 36 set as the point to
split. This step moves the eval helpers (running the cases, scoring them, collecting
must-not-ship hits, the temporary database, the policy index and citation checker for a
manifest) into `evaluation/runner.py`, unchanged except that running the cases takes a
`model_for(case)` function and the run limits instead of building scripted models itself. The
`evaluate` command passes the scripted models and the settings' limits, and the policy index is
built with the settings' `policy_top_k` and `policy_min_score`, which nothing passed before.

Files (3): `cli.py`, `evaluation/runner.py` and `evaluation/tests/test_runner.py`. Size: about
230 lines, most of it moved.

As built: `evaluation/runner.py` holds `run_and_score`, `policy_index`, `citation_checker` and `eval_database`. `run_and_score` is async, so a live run can open one `MistralClient` around it and pass `model_for`, and it takes a `LoadedFormat` (the format's run, tables, policy index and citation checker) to keep its arguments few. Both `evaluate` and `ask` now build the policy index with the settings' `policy_top_k` and `policy_min_score`, and `evaluate` passes the settings' run limits; the defaults are the values used before, so the scores do not change. `cli.py` went from 323 to 265 lines. The CSV eval is still 11/11 with no must-not-ship hits.

The step is done when tests of the runner show the scripted models giving the eleven expected
results with no must-not-ship hits, the `model_for` function called once per case, and the
existing CLI tests passing unchanged, with the CSV eval still 11/11. The gate must pass.

## Step 39: `evaluate --live`

**Status:** done

`sheet-rag evaluate --live` runs the eleven cases with `MistralClient` (KA-6 through
`with_fault`) instead of the per-case scripts, through the same scoring and must-not-ship
checks. The report records the exact model id the API returned and an `EvalSettings` contract
with the budgets and retrieval settings (section 15.7), so a live report can be compared run to
run. `--live` calls `require_mistral_key()` first and runs as
`~/.local/bin/with-mistral uv run sheet-rag evaluate --live`. Without `--live` nothing changes and
no key is needed, so the scripted eval never needs the wrapper.

Files (4): `contracts/models.py`, `evaluation/report.py`, `cli.py` and `tests/test_cli.py`. Size:
about 130 lines.

As built: the budgets and retrieval settings went onto `FormatRun` as `settings: EvalSettings`, next to the format and manifest, because section 15.7 lists them together; that kept `build_report`'s arguments as they were. The report's `model` is now taken from the answers (`answering_model`), so it is the id the API returned, `scripted` for the scripted eval, and several ids joined if a run ever mixed them. `requested_model` records the configured id for live runs. `--live` opens one `MistralClient` for all the cases and gives KA-6 `with_fault`. A fifth file, `evaluation/tests/test_report.py`, tests `answering_model`. `cli.py` is 305 lines.

The step is done when a test with a MockTransport client shows `--live` writing a report with the
returned model id, the budgets and the retrieval settings, `--live` without a key exiting with
the `with-mistral` message before any request, and the scripted eval's counts unchanged. The gate
must pass.

## Step 40: Live tests and the first real eval report

**Status:** done

This step adds `harness/tests/test_live.py`, marked `live` and skipped when `MISTRAL_API_KEY` is
unset: each of the eleven cases runs against the real `mistral-medium-3-5` on the CSV sources and
is checked against its expectation with the same scorer as the eval. It then runs
`~/.local/bin/with-mistral uv run pytest -m live` and
`~/.local/bin/with-mistral uv run sheet-rag evaluate --live --format csv` once each, with the user's agreement first because the runs
spend tokens, and records the first real report's stage counts, model id and any failure in the
README and the steps log. Cases the real model fails become steps of their own (most likely
prompt changes in Step 30's module), each re-run and recorded, not quietly tuned away.

Files (2): `harness/tests/test_live.py` and `README.md`. Size: about 120 lines.

As built: the live tests are in `src/sheet_rag/tests/test_live.py`, not `harness/tests/`, because they use the client, the run loop and the eval scorer, and the lowest package holding all three is the top one. A module fixture runs the eleven cases once through `run_and_score`, and each case is its own test, so a failure names the case and the stage. Without the key they skip (13 skipped). Through `with-mistral` all 13 passed (11.9 s), and `sheet-rag evaluate --live --format csv` wrote the first real report, `artifacts/reports/eval-20261220T172022544870Z-csv.json`: 11/11 on every stage, no must-not-ship hits, model `mistral-medium-3-5`, every case routed right with no repairs or retries. No case failed, so no prompt-fix steps were needed. Lesson 5's exit check is met.

The step is done when `uv run pytest` skips the live tests without a key, the live tests have run once through
the wrapper, and the first real eval report is written and its stage counts are in the
README with the exact model id. That meets lesson 5's exit check, with XLSX left for lesson 6.

## Step 41: The practice workbook

**Status:** done

Lesson 6 starts with a workbook to load. This step adds `evaluation/xlsx_fixtures.py` (section
15.4), the one application module besides the citation check that may use openpyxl.
`build_practice(data_dir, out_dir)` writes `practice.xlsx` with one sheet per CSV table
(exposures, counterparty_map, snapshots, user_desks), the header on row 1 and every cell
written as text, exactly as the CSV has it. The duplicate `CP-001` row is kept, so the XLSX
side meets the same trap. The builder is a table of fixture specs, one so far, so lesson 7's
trap workbooks add entries rather than functions.

Files (2): `evaluation/xlsx_fixtures.py` and `evaluation/tests/test_xlsx_fixtures.py`. Size:
about 150 lines.

As built: `FIXTURES` is a tuple of `FixtureSpec(name, build)`, with `practice_workbook` its one entry so far. `build_all`, `build_fixture` and `build_practice` write into a folder they create. `write_text_sheet` is shared for lesson 7: it sets each cell's data type to string and its number format to Text (`@`), so a value such as `=1+1` stays text rather than turning into a formula. `read_records` reads a CSV with the csv module, header first.

The step is done when tests show, reading the built workbook back with openpyxl, four sheets
named after the tables, each holding the CSV's header and records cell for cell as text, with
nothing hidden and no formulas. The gate must pass.

## Step 42: `sheet-rag fixtures build`

**Status:** done

Section 17's `sheet-rag fixtures build` writes the fixtures to `artifacts/fixtures/xlsx/` for
inspection by hand. `cli.py` is 305 lines and lesson 6 adds two more commands to it, so this
step starts a `commands/` package: `commands/fixtures.py` holds the `fixtures` group as a Typer
sub-app, and `cli.py` only registers it with `add_typer`. Later commands that grow go the same
way.

Files (5): `commands/__init__.py`, `commands/fixtures.py`, `commands/tests/__init__.py`,
`commands/tests/test_fixtures.py` and `cli.py`. Size: about 90 lines.

As built: `commands/fixtures.py` is a Typer sub-app with one command, `build --data data --out artifacts/fixtures/xlsx`, which prints one `wrote <path>` line per workbook. `cli.py` gained two lines: the import and `app.add_typer(fixtures.app, name="fixtures")`. The tests go through the top-level app, so they also show that the command is registered.

The step is done when a test runs `sheet-rag fixtures build --out DIR` and finds
`practice.xlsx` there with the four sheets, `cli.py` has grown by a few lines only, and the
existing CLI tests pass. The gate must pass.

## Step 43: Docling findings

**Status:** done

Section 24 lists what must be learned about Docling before the loader is written, from the
installed version (2.159.1), not from memory. As with Step 28, this step answers each question
with a throwaway probe in the scratchpad: convert `practice.xlsx` and small workbooks built for
each question (a blank row and a blank column, a title row above the header, a merged cell,
formula cells with and without a cached value, typed numbers and dates, a hidden sheet), then
look at the native `DoclingDocument`. It records in `docs/docling-findings.md`, with the
version: how sheets appear and where the sheet name is, how tables are split, whether cell
offsets are zero-based and table- or sheet-relative and whether provenance gives the table's
position on the sheet, blank and merged cells, formulas, numbers and dates, hidden sheets,
header flags, whether conversion needs any model download or network, and what the CSV path
gives for comparison. Anything that departs from section 8.4's plan becomes a decision.

Files (1): `docs/docling-findings.md`. Size: about 200 lines.

As built: two offline probes (run under `unshare -rn`, which proved that no network or model download is needed) answered every question. The coordinate rule exists: a cell's worksheet row is `int(bbox.t) + start_row_offset_idx + 1` and its column is `int(bbox.l) + start_col_offset_idx + 1`, with `bbox` taken from the table's `prov[0]`. Section 8.4's plan holds. Two findings change lesson 7's traps and became unresolved Decisions 26 (an uncached formula looks like a blank cell) and 27 (a blank row splits a table). Other findings the reader relies on: sheets are `GroupLabel.SHEET` groups named after the sheet, `column_header` only marks a table's first row, hidden sheets are included and not marked, and a file that is not a workbook raises `ConversionError`.

The step is done when every question in section 24's Docling list has an answer backed by what
the probe printed, and the rule for turning a cell's offsets into a worksheet coordinate is
written down, or the doc says plainly that no such rule exists. No code changes.

## Step 44: The Docling reader

**Status:** done

The loader should not depend on Docling's object model directly. This step adds
`sources/xlsx_reader.py`: `read_workbook(path)` converts the file with Docling's
`DocumentConverter` and returns plain contracts, one `SheetTable` per table found (the sheet
name, the cells with their row and column offsets, text, header flag and span, and the table's
position on the sheet when the findings say Docling gives it). Every Docling behavior it relies
on cites `docs/docling-findings.md`. A file Docling cannot convert raises `SourceError` naming
the file.

Files (2): `sources/xlsx_reader.py` and `sources/tests/test_xlsx_reader.py`. Size: about 200
lines.

As built: `read_workbook(path, display_path)` converts with `DocumentConverter(allowed_formats=[InputFormat.XLSX])` and returns `list[SheetTable]` in workbook order. A `SheetTable` holds the sheet name, zero-based `top` and `left` from the table's `prov[0].bbox`, its size and a list of `SheetCell`. Each `SheetCell` holds its zero-based row and column offsets, text, header flag and spans. `SheetTable.worksheet_position(cell)` applies Step 43's rule and returns the 1-based (row, column). Cells are read from `table_cells`, so a merged cell appears once. A `ConversionError`, a `FileNotFoundError` or a status other than success raises `SourceError` naming the display path. The contracts live in the reader, the same way `CsvFile` lives in the CSV loader. Beyond the planned tests, there are tests for a table starting at C5 and a merged data cell.

The step is done when tests on `practice.xlsx` (built into a temporary folder by Step 41's
builder) show four tables on the four named sheets with the expected cell texts and offsets,
and an unreadable file failing with its name. The gate must pass.

## Step 45: The XLSX loader

**Status:** done

This step adds `sources/xlsx_loader.py` (section 8.4). For each manifest entry it picks the
table on the named sheet, narrowed by `range` and `header_row` when given. It checks the header
against the table's declared columns with the same rule as the CSV loader, which moves out of
`csv_loader.py` into a shared `sources/headers.py` so the two cannot drift. It then builds one
`SourceRow` per data row with raw string values and an `XlsxLocation` (sheet, cell range,
cell values), skipping blank rows and reporting them. Cell ranges follow the rule from Step 43,
and `provenance_status` stays `table_level` until Step 51 has checked every range against
openpyxl.

Files (4): `sources/xlsx_loader.py`, `sources/tests/test_xlsx_loader.py`, `sources/headers.py`
and `sources/csv_loader.py`. Size: about 250 lines.

As built: `load_xlsx(workbook, *, table, spec, columns)` takes the reader's `list[SheetTable]` rather than a path, so the pipeline can convert each workbook once. It picks the tables on the named sheet, narrows them by `range` (the table must lie inside it) and by `header_row` (the table must contain that row), and requires exactly one match; otherwise it fails and asks for a `range`. Rows above `header_row` inside the table are skipped. A merged data cell is refused with its cell range, never guessed. A row whose cells are all empty or whitespace is reported in `blank_rows` by worksheet row. `XlsxLoad` also carries the sheet. The A1 helpers (`column_letter`, `column_number`, `parse_range`) live in the loader because `sources` may not use openpyxl. `check_header(header, columns, where)` in `sources/headers.py` now serves both loaders; the CSV error message is unchanged.

The step is done when tests show `practice.xlsx` giving the same raw values per table as the
CSVs, ranges such as `A3:E3` for EXP-002, a missing or extra column failing with the sheet
named, and the CSV loader's tests passing unchanged. The gate must pass.

## Step 46: XLSX rows in the store

**Status:** done

Decision 16 left two things for lesson 6. The store keeps a cell range only once it is
verified, and it joins cell values with commas, so an `XlsxLocation` cannot be rebuilt from a
stored row. This step settles it as a decision. Every business table gets a `src_status` column
(the provenance status, null for CSV rows). For an XLSX row, the store writes the cell range
whatever its status, and writes the cell values to `src_text` as a JSON array, so the location
reads back exactly. The new column departs from section 10's provenance columns, which the
decision records. The tools keep selecting the six existing columns until Step 47.

Files (3): `ingest/store.py`, `ingest/tests/test_pipeline_and_store.py` and
`tools/tests/test_exposures.py`, whose hand-written `INSERT` gains the new column. Size: about
80 lines.

As built: `PROVENANCE_DDL` gains `src_status VARCHAR` as the last column, and each `INSERT` gains one placeholder. `_provenance` writes `None` for a CSV row's status. For an XLSX row it writes the range, the cells as `json.dumps(cell_values, ensure_ascii=False)` and the status. This is Decision 28. The tools still select only the six earlier columns, so their behavior is unchanged.

The step is done when a test stores an XLSX row whose cell holds a comma and reads back its
range, status and cells (the JSON parses to the same list), CSV rows store unchanged with a null
`src_status`, and the existing tool tests pass. The gate must pass.

## Step 47: XLSX citations rebuilt from the store

**Status:** done

`citation_from_provenance` builds the XLSX citation instead of refusing it. `PROVENANCE_FIELDS`
gains `src_status`, and `tools/exposures.py` selects `PROVENANCE_SQL` instead of spelling out
the columns, so the two cannot drift. An XLSX row needs a sheet, a range and a status and no
line. Its `src_text` must be a JSON array of strings, and the citation's quote is the cells
joined with commas, as the CSV line would read. A CSV row must have no status.

Files (4): `tools/provenance.py`, `tools/tests/test_provenance.py`, `tools/exposures.py` and
`tools/tests/test_exposures.py`. Size: about 140 lines.

As built: `StoredProvenance` gains `src_status`. `_xlsx_citation` rejects a line and requires a sheet, range and status. It parses `src_text` with a strict `TypeAdapter(list[str])` and validates the `XlsxLocation`, and any `ValidationError` becomes `ProvenanceError`. The quote is `",".join(cells)`. One change from the plan: `tools/exposures.py` still spells out its columns rather than building SQL from `PROVENANCE_SQL`, because an f-string query trips ruff's S608 and would need a noqa. Each query just gains `src_status`, and a test checks that both queries' select lists end with `PROVENANCE_SQL`, so they cannot drift.

The step is done when tests rebuild an equal `XlsxLocation` and citation from stored values
whose cell holds a comma, malformed XLSX provenance (no sheet, no range, bad JSON, not a list
of strings, a CSV row with a status) raises `ProvenanceError`, and the CSV citations are
unchanged. The gate must pass.

## Step 48: Ingesting the workbook

**Status:** done

This step connects the loader to ingestion. `ingest/pipeline.py` sends an XLSX table to the
XLSX loader instead of refusing it, and reports blank rows by sheet and row. The project gets
`sources.xlsx.toml` (section 8.1), pointing at `artifacts/fixtures/xlsx/practice.xlsx`. The
workbook is derived from `data/`, so the step proposes, as a decision, that ingesting or
evaluating the XLSX format builds it first if it is missing, rather than relying on a
hand-run `fixtures build`.

Files (3): `ingest/pipeline.py`, `ingest/tests/test_pipeline_xlsx.py` and `sources.xlsx.toml`.
Size: about 150 lines.

As built: `_load_tables` keeps a per-run cache of converted workbooks, so the four tables of `practice.xlsx` cost one Docling conversion. `_load_table` returns a `_TableLoad` with rows and blank labels for either format; XLSX blank rows are reported as `<file>!<sheet> row N`. The old "XLSX arrives in lesson 6" test now checks that a broken workbook is reported by name. Beyond the planned files, `tests/test_cli.py`'s both-format test (renamed `test_evaluate_both_formats_without_the_workbook`) runs on a project copy without the workbook. It now has a root manifest, so its result would otherwise depend on whether `fixtures build` had run locally. The build-if-missing proposal is Decision 29, left unresolved. With the workbook built, `sheet-rag ingest --sources sources.xlsx.toml` loads every row but cannot verify XLSX locations yet. The scripted XLSX eval scores 11/11 on every stage except citation_verified (7/11), with no must-not-ship hits. Step 50 adds the openpyxl check.

The step is done when a test ingests the XLSX manifest into DuckDB with the same row counts as
CSV (4/4/2/2 read, one duplicate dropped, one unit conversion), stored rows carry XLSX
provenance, and `lookup_exposures` answers KA-1 from the XLSX database with XLSX citations. The
gate must pass.

## Step 49: Building a missing fixture before loading it

**Status:** done

Decision 29 settled on option 1. Before `sheet-rag ingest` or `sheet-rag evaluate` loads a
manifest, any XLSX file it names that is a known fixture (a name in `FIXTURES`) and is missing
gets built from the `data/` folder next to the manifest. The command prints one `built missing
fixture: <path>` line for each. An existing workbook is never rebuilt or overwritten. A
manifest that cannot be read is left for ingestion to report, as before. The builder logic
(`build_missing(manifest_path)`) lives in `evaluation/xlsx_fixtures.py` next to the fixture
table. `cli.py` only calls it and prints the result.

Files (4): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py`, `cli.py` and
`tests/test_cli.py`. Size: about 120 lines.

As built: `build_missing(manifest_path)` reads the manifest and builds each missing file whose name is in `FIXTURES`, from `data/` next to the manifest. It returns the built paths and never touches an existing file. If the manifest cannot be read, it returns nothing and leaves ingestion to report it. `cli.py` calls it through `_build_missing_fixtures` at the start of `ingest` and before each format in `evaluate`, and prints `built missing fixture: <path>` for each. `tests/test_cli.py` gains a shared fresh-project fixture. On that fresh copy `--format both` now builds the workbook and scores XLSX 11/11 on every stage except citation_verified (7/11) until Step 50. The `sources.xlsx.toml` comment now says the workbook is built when missing.

The step is done when tests show:
- a missing `practice.xlsx` built where the manifest points, and an existing one left untouched
  (same bytes and modification time);
- a CSV manifest, a non-fixture XLSX name and an unreadable manifest building nothing;
- `evaluate --format both` on a fresh project copy building the workbook and running the XLSX
  cases instead of scoring 0/11;
- `ingest --sources sources.xlsx.toml` building it too.

The gate must pass.

## Step 50: The openpyxl citation check

**Status:** done

Section 13.2 checks an `XlsxLocation` without the project's loaders: open the workbook with
openpyxl (`data_only=True`), read `sheet!cell_range`, and compare cell by cell after the same
normalization as section 9.1. This step adds that to `evaluation/citations.py`, checks that an
XLSX quote is the joined cells, and maps XLSX citations to logical locations. The table map
becomes keyed by file and sheet, because every table lives in the same workbook.

Files (4): `evaluation/citations.py`, `evaluation/tests/test_citations.py`,
`evaluation/runner.py` (the checker for a manifest) and `cli.py` (`ingest`'s location check).
Size: about 180 lines.

As built: `_verify_xlsx` parses the range with openpyxl's `range_boundaries` and requires one row. It opens the workbook read-only with `data_only=True`, checks the sheet exists, reads the row and compares it cell by cell with `cell_values`. The cells are turned into text by the module's own `_cell_text`, which shares no code with the loaders: text as is, empty as "", whole numbers without `.0`, and dates or midnight datetimes as ISO dates. Its label always names the range, even while the location is `table_level`. `verify_citation` also requires an XLSX quote to equal the cells joined with commas. Instead of changing the map's key type, which would have touched six constructors, `table_files` stays a string map whose key is the file for CSV and `file!sheet` for XLSX, as `source_key` and `table_map(manifest)` build it. The runner uses `table_map`, and the CSV-only test constructors are unchanged. `cli.py` needed no change, because `ingest` already calls `verify_location`. The fourth file is `tests/test_cli.py`, whose both-format test now expects XLSX to pass every stage. Results: `ingest --sources sources.xlsx.toml` verifies 11/11 row locations, and the scripted XLSX eval is 11/11 on every stage with no must-not-ship hits.

The step is done when tests show a correct XLSX citation passing, a wrong range, a changed cell
and a wrong sheet each failing with a clear detail, `exposures:EXP-002` coming from an XLSX
citation, and the CSV checks unchanged. The gate must pass.

## Step 51: Verified XLSX provenance

**Status:** done

Section 7.2 allows `provenance_status="verified"` only once the loader's cell ranges match the
openpyxl oracle for every row. This step adds that oracle test: ingest `practice.xlsx` and run
every loaded row's location through Step 50's check. Once it passes, the loader marks its ranges
`verified`, and a decision records the evidence and the rule from Step 43 it confirms. If any
row fails, the status stays `table_level` and the gap is recorded, never patched over.

Files (2): `sources/xlsx_loader.py` and `sources/tests/test_xlsx_oracle.py`. Size: about 90
lines.

As built: `sources/tests/test_xlsx_oracle.py` ingests `practice.xlsx` and re-reads all 12 rows read (11 loaded plus the dropped duplicate) with openpyxl through `verify_location`; all match. Because every practice table starts at A1, a second test writes a workbook with a title on row 1 and tables at C3 and G3, past a blank column, and checks both tables' ranges too. The loader now emits `verified`, its docstring points at the oracle, and Decision 30 records the evidence. `ingest --sources sources.xlsx.toml` verifies 11/11 row locations and the scripted XLSX eval stays 11/11 on every stage. Files: 3, about 120 lines.

The step is done when the oracle test passes for all 11 loaded rows, the loader emits
`verified`, and `sheet-rag ingest --sources sources.xlsx.toml` reports 11/11 row locations
verified. The gate must pass.

## Step 52: Format parity

**Status:** done

Section 15.3: `evaluation/parity.py` loads the same logical tables from `sources.toml` and
`sources.xlsx.toml` and compares the validated typed rows, ignoring locations: same keys, same
values, same order by key. It returns a `ParityResult` that lists each difference by table, key
and column, and a one-line summary for the report's `parity` field.

Files (2): `evaluation/parity.py` and `evaluation/tests/test_parity.py`. Size: about 150 lines.

As built: `check_parity(csv_manifest, xlsx_manifest)` runs the full ingestion on both and `compare_tables` compares the typed rows by each table's key (row_id, cp_id, as_of, user_id), with locations left out and every other field compared as text, `amount_usd` and the conversion note included. A difference names table, key and column, and a row present in one format only is reported with column `*`. If either format fails ingestion, the result carries those errors instead of a comparison. `ParityResult.summary` is the one line for the report: `parity ok: 11 rows match`, or the first three differences and a count of the rest. The failing test edits a built workbook with openpyxl (EXP-002's amount changed, EXP-004's row deleted) and finds both. Files: 2, about 200 lines.

The step is done when tests show the two manifests at parity, and a workbook with one changed
amount and one missing row failing with both differences named. The gate must pass.

## Step 53: Parity in the eval reports

**Status:** done

Most of what this step first planned is already done: since Steps 48 to 50, `sheet-rag evaluate
--format xlsx` and `both` ingest the workbook, run the XLSX cases and verify their citations,
and the scripted XLSX eval scores 11/11 on every stage. What is left is section 15.7's parity
result. For `--format both`, `evaluate` runs Step 52's parity check once and writes its summary
into the `parity` field of both reports. A parity failure fails the run, like a must-not-ship
hit. A single-format run leaves `parity` empty, because it has nothing to compare against. The
runner gains one function that takes the two manifests and returns the summary, so `cli.py`
only calls it and prints the line.

Files (3): `evaluation/runner.py`, `evaluation/tests/test_runner.py` and `tests/test_cli.py`,
plus `cli.py` if the call does not fit in the existing loop (then 4). Size: about 100 lines.

As built: `evaluate` now scores each format in `_run_format` and writes the reports after every format has run. For `--format both`, `format_parity` (in `evaluation/parity.py`, not the runner, so all of parity stays in one module) compares the tables each format already ingested, so nothing is ingested twice. A format that did not ingest is named instead. Parity is a finding about both formats, not one run, so `build_report` keeps its five arguments and `cli.py` sets each report's `parity` field afterwards. `summarize` prints the line, and a parity failure exits 1 like a must-not-ship hit. A single-format report keeps `parity` empty. Tests: both reports carry `parity ok: 11 rows match`, and a workbook with EXP-001's amount changed exits 1 with the difference named. Files: 5 (`cli.py`, `evaluation/parity.py`, `evaluation/report.py` and their tests `test_parity.py` and `tests/test_cli.py`), about 150 lines.

The step is done when the CLI test for `--format both` shows 11/11 on every stage for both
formats, no must-not-ship hits, and parity passing in both reports, and a test shows a
parity failure failing the run with the difference named. The gate must pass.

## Step 54: `inspect` for XLSX

**Status:** done

Section 17: for XLSX, `sheet-rag inspect` lists the sheets, the tables Docling finds, their
cell offsets, the header guess, merged cells and formula cells, as Docling reports them. This
is the main tool for your real files. The step moves `inspect` out of `cli.py` into
`commands/inspect.py` (the pattern from Step 42), and adds the XLSX view from Step 44's reader
with `--sheet` to narrow it.

Files (3): `commands/inspect.py`, `commands/tests/test_inspect.py` and `cli.py`. Size: about
180 lines.

As built: the command lives in `commands/inspection.py`, not `commands/inspect.py`, because ruff's A005 rule refuses a module that shadows the standard library's `inspect`. `cli.py` registers it with `app.command()(inspection.inspect)` and loses its old helper and three imports. For XLSX it reads the workbook through Step 44's reader and prints a count of tables and sheets. For each sheet it prints each table's worksheet range and size, the header guess (Docling's header row and its cells), every row with its worksheet row number, and each merged cell as a range with its text. `--sheet` narrows the view, and an unknown sheet exits 1 naming the sheets that have tables. Docling reads cached values only, so formula cells cannot be listed, and the view ends with a line that says so. The two CSV tests moved from `tests/test_cli.py` to `commands/tests/test_inspection.py`. A workbook with a table at B3 and a merged data cell shows the worksheet ranges `B3:C6` and `C4:C5`. Files: 4, about 230 lines.

The step is done when tests show `practice.xlsx` listed with four sheets and their tables,
offsets and headers, `--sheet exposures` narrowing to one, and the CSV view unchanged. The gate
must pass.

## Step 55: Lesson 6 live, in both formats

**Status:** done

Lesson 6's exit check: parity passes, all 11 cases pass in both formats with scripted models
and live, and XLSX citations verify. This step runs
`~/.local/bin/with-mistral uv run sheet-rag evaluate --live --format both` once and records the
counts, model id and parity result in the README and the steps log. Cases the live model fails
become steps of their own, as in Step 40.

Files (1): `README.md`. Size: about 40 lines.

As built: `~/.local/bin/with-mistral uv run sheet-rag evaluate --live --format both` on 2026-12-20 with `mistral-medium-3-5` gave 11/11 on every stage in both formats, with 0 must-not-ship hits and `parity ok: 11 rows match` in both reports. Every case took the calls its path needs, 1 or 2, and none more. KA-1's XLSX citations are `practice.xlsx!exposures!A3:E3` and `A4:E4`, re-read with openpyxl. `pytest -m live` passed 13/13 in the same session. No case failed, so no follow-up steps. This meets lesson 6's exit check. Files: 1 (`README.md`).

The step is done when the live reports for both formats are written and their counts are in
the README, which meets lesson 6's exit check and leaves lesson 7's trap workbooks.

## Step 56: The `report` command

**Status:** done

Section 17 lists `sheet-rag report [OLD.json NEW.json]`, and section 15.7 says it compares two
eval reports and lists the cases whose stage results or citations changed. With one argument it
summarizes a report: format, model id, stage counts with denominators, must-not-ship hits and
parity. With two it prints the reports' differences case by case: a stage that flipped, a
citation added, dropped or moved to another location, a changed status or value. The comparison
is a pure function over two `EvalReport`s in `evaluation/compare.py`. The command is a thin
`commands/report.py`, in the pattern of Step 42.

Files (5): `evaluation/compare.py`, `evaluation/tests/test_compare.py`, `commands/report.py`,
`commands/tests/test_report.py` and `cli.py`. Size: about 260 lines.

As built: `compare_reports(old, new)` in `evaluation/compare.py` returns run-wide changes (format, model, dataset hash, must-not-ship count, parity, each stage count) and, for each case, its changes: status, reason, value or tool, a stage that flipped (with the new failure detail), a citation added, dropped or moved, a changed quote, and a case added or removed. `commands/report.py` reads the files and prints. With no file it summarizes the newest `eval-*.json` in `--reports-dir`, with one it summarizes that, and with two it compares them. More than two files, a folder with no reports, or a file that is not a report exits 1 with a message. The local `report` variable in `evaluate` became `eval_report`, since `cli.py` now imports the `report` command module. On Step 55's live reports, CSV against XLSX shows `format: csv -> xlsx` and five moved citations (KA-1's two rows, KA-2's snapshot, X-1 and X-2), with no change in status, value, source ids or stages. Files: 5, about 330 lines.

The step is done when tests show one report summarized, two identical reports reported as
unchanged, and a changed stage, a dropped citation and a changed value each named under its
case. Running it on the CSV and XLSX reports from Step 55 must show no differences in status,
value or source ids, only in locations. The gate must pass.

## Step 57: The `typed_cells.xlsx` fixture

**Status:** done

Split from the old Step 57, which would have touched six files: adding a fixture also changes
the `fixtures build` test, which expected exactly one workbook. This step is the builder alone.
`typed_cells.xlsx` mirrors `practice.xlsx`, except that `amount` holds real numbers and `as_of`
real dates (in `exposures` and `snapshots`), as a hand-made workbook would. A probe with Docling
2.159.1 showed that it gives such cells as the CSV text (`1500000`, `2026-12-31`), so no loader
change is expected; the trap scenario in Step 58 proves it. The `fixtures build` test changes to
expect one `wrote` line per entry in `FIXTURES`, so later trap steps leave it alone.

Files (3): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py` and
`commands/tests/test_fixtures.py`. Size: about 110 lines.

As built: `write_text_sheet` takes an optional map from column name to converter. A data cell in a mapped column is written as the converted value with openpyxl's default format, and every other cell stays text as before. `typed_cells_workbook` uses `TYPED_COLUMNS` (`amount` as an int, or a Decimal when not whole; `as_of` as a date), and `practice_workbook` is the same builder with no map. Both share `_sheet_per_table`. The tests read each typed sheet back with openpyxl: amounts are numeric cells whose value prints as the CSV text, `as_of` cells are date cells on the CSV date, and every other cell is text. `fixtures build` now writes `practice.xlsx` and `typed_cells.xlsx`, and its test expects one line per `FIXTURES` entry. Files: 3, about 90 lines.

The step is done when tests show the typed sheets holding numbers and dates (not text) with the
same values as the CSVs, every other cell still text, and `sheet-rag fixtures build` writing both
workbooks. The gate must pass.

## Step 58: The trap harness

**Status:** done

Lesson 7 adds section 15.4's trap workbooks one at a time, each as a scenario in
`sources/tests/bdd/features/xlsx_traps.feature`. This step builds the harness, with
`typed_cells.xlsx` as its first scenario. The test module builds each fixture into a
session-scoped temporary folder (never into `artifacts/`), next to a copy of `data/`, and writes
a small manifest for it. Each trap's manifest settings (`header_row`, `range`, sheet names) sit in
one table in the steps module, next to the scenario that uses them. A scenario then ingests the
manifest and checks one of two outcomes: parity with the CSV tables through Step 52's
`check_parity`, with every loaded range verified against openpyxl, or an ingestion error whose
text the scenario names.

Files (3): `sources/tests/bdd/features/xlsx_traps.feature`, `sources/tests/bdd/steps/xlsx_traps.py`
and `sources/tests/bdd/test_xlsx_traps.py`. Size: about 200 lines.

As built: `sources/tests/bdd/test_xlsx_traps.py` holds two session fixtures: `trap_root`, a temporary folder with a copy of `data/`, and `csv_tables`, the validated CSV tables, ingested once. It binds the feature. `steps/xlsx_traps.py` holds `TRAP_MANIFESTS`, which maps a manifest name to its fixture and any table settings beyond one sheet per table. `write_trap_manifest` builds the workbook on first use and writes the TOML next to it. The steps: a given that names the trap manifest, a when that ingests it, and three thens: parity through `compare_tables`, every loaded range verified with openpyxl, or an ingestion error containing the named text. Two scenarios pass. `typed_cells.xlsx` reaches parity with its ranges verified, so Docling gives real numbers and dates as the CSV text and the loader needed no change. A manifest naming sheet `nope` fails, naming it. A mutation check (writing `as_of` as a datetime) made the parity scenario fail. Ingestion refused every `as_of` that Docling showed as `2026-12-31 0:00:00`, naming each cell. A real workbook with datetime-typed dates is therefore refused, never misread, a limitation for Step 67's write-up. The empty `features/.gitkeep` is removed. Files: 3 plus the `.gitkeep`, about 190 lines.

The step is done when the `typed_cells.xlsx` scenario reaches parity and its ranges verify, and
the error outcome is proved by a scenario on a manifest that names a missing sheet. The gate
must pass.

## Step 59: Header offsets: `offset_header.xlsx` and `merged_title.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Two traps that move the header down the sheet. `offset_header.xlsx` has two title rows above the
header, so the manifest sets `header_row = 3`, and the loaded rows' cell ranges must start at
row 4. `merged_title.xlsx` has a merged title cell across the table's width above the header.
Step 43 found that Docling turns such a title into a text item, not a table row, so it should
never be read as data. Both are expected to pass without loader changes. If one does not, the
step stops at a failing scenario and a decision, rather than patching the loader in a trap step.

Files (4): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py`,
`sources/tests/bdd/features/xlsx_traps.feature` and `sources/tests/bdd/steps/xlsx_traps.py`.
Size: about 160 lines.

The step is done when both scenarios reach parity, the `offset_header` scenario checks that the
first exposure row's range is on row 4, and every loaded range still verifies against openpyxl.
The gate must pass.

## Step 60: Two tables on one sheet: `two_tables.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

`two_tables.xlsx` puts `snapshots` and `user_desks` side by side on one sheet, with a blank
column between them. Step 43 found that a blank column splits Docling's tables, so each manifest
entry names the same sheet with its own `range`, and Step 45's selection picks the one table
inside each range. The scenario also checks the negative case: the same sheet named with no
`range` fails with an error saying it holds two tables.

Files (4): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py`,
`sources/tests/bdd/features/xlsx_traps.feature` and `sources/tests/bdd/steps/xlsx_traps.py`.
Size: about 140 lines.

The step is done when the scenario reaches parity with a `range` per table, the no-range
manifest fails with both tables named, and the ranges verify against openpyxl. The gate must
pass.

## Step 61: Blank rows inside a table: `blank_rows.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Blocked on Decision 27, which needs your choice first. Docling ends a table at a blank row, so
`blank_rows.xlsx` (blank rows inside `exposures`) arrives as two or more tables. Section 15.4
expects parity, with the blank rows reported and not loaded. Under option 1 the loader joins
tables in the sheet that share the same columns and are separated only by blank rows. Under
option 2 it joins every table inside the manifest's `range`. Under option 3 it fails, naming the
sheet and the gap, and the scenario expects that error instead of parity. The joining, if any,
is a small function in the XLSX loader with its own unit tests.

Files (5): `sources/xlsx_loader.py`, `sources/tests/test_xlsx_loader.py`,
`evaluation/xlsx_fixtures.py`, `sources/tests/bdd/features/xlsx_traps.feature` and
`sources/tests/bdd/steps/xlsx_traps.py`. Size: about 220 lines.

The step is done when the scenario passes in the way Decision 27 chose, the blank rows appear in
the ingestion report as `blank_rows.xlsx!exposures row N`, and the loaded ranges verify against
openpyxl. The gate must pass.

## Step 62: Text numbers: `text_numbers.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

`text_numbers.xlsx` stores amounts as text with thousands separators (`"1,500,000"`). Section
15.4 expects parity after normalization, recorded in the report. The CSV path never sees a
separator, so this is a new rule in ingest validation. The rule strips a comma only when it is a
thousands separator (digits grouped in threes), and the ingestion report counts the cells
normalized this way, as it counts unit conversions. Anything else with a comma (`1,50`) stays an
error. The rule is applied to both formats, so CSV and XLSX keep one validation path.

Files (5): `ingest/validate.py`, `ingest/tests/test_validate.py`, `ingest/report.py`,
`evaluation/xlsx_fixtures.py` and `sources/tests/bdd/features/xlsx_traps.feature`, with the
steps module if the scenario needs a new step phrase (then the fixtures test waits for the next
step). Size: about 200 lines.

The step is done when the scenario reaches parity, the ingestion report says how many amounts
were normalized, and unit tests show `1,500,000` accepted and `1,50`, `15,00,000` and `1.500.000`
rejected with the cell named. The gate must pass.

## Step 63: Formulas with a cached value: `formula_cached.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

`formula_cached.xlsx` holds EXP-003's `amount` as `=250` with the cached value 250 saved in the
file. openpyxl writes formulas without cached values, so the builder must write the cache
itself. Step 43 found that Docling reads with `data_only=True`, so it should get `250` and reach
parity. The step first checks how the cache can be written (for example by editing the sheet XML
after openpyxl saves it). If that cannot be done without a spreadsheet program, the trap is
recorded as untestable here in a decision, never faked.

Files (4): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py`,
`sources/tests/bdd/features/xlsx_traps.feature` and `sources/tests/bdd/steps/xlsx_traps.py`.
Size: about 150 lines.

The step is done when the scenario reaches parity with EXP-003 converted to 250,000 USD, and a
fixture test proves the workbook holds both the formula and its cached value. The gate must
pass.

## Step 64: Formulas with no cached value: `formula_uncached.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Blocked on Decision 26, which needs your choice first. A formula with no cached value arrives from
Docling as an empty cell. Section 15.4 expects an ingestion error that names the cell. Option 1
adds an openpyxl pass to the loader to list formula cells. That would put openpyxl in
`sheet_rag.sources`, which the TID251 rule forbids, so it would also change that rule and section
22's statement. Option 2 checks in `evaluation` after ingestion. Option 3 accepts the typed
schema's `amount is empty` error and records the limit. The scenario expects whichever error the
decision chose.

Files (up to 5): `evaluation/xlsx_fixtures.py`, `sources/tests/bdd/features/xlsx_traps.feature`,
`sources/tests/bdd/steps/xlsx_traps.py`, and for options 1 or 2 the module that does the check
and its tests (`pyproject.toml` too under option 1, so its tests would move to a step of their
own). Size: about 80 to 220 lines, depending on the option.

The step is done when the scenario fails ingestion with the error the decision chose, and no
empty or zero amount is ever stored. The gate must pass.

## Step 65: Hidden sheets: `hidden_sheet.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

`hidden_sheet.xlsx` adds a hidden sheet with conflicting exposures. Step 43 found that Docling
includes hidden sheets and does not mark them. The loader only reads the sheets the manifest
names, so the hidden sheet is ignored unless named. The scenario checks both sides: parity when
the manifest names only the visible sheets, and the hidden sheet's rows loaded when the manifest
names it on purpose. `inspect` cannot flag the sheet as hidden from Docling's output, and that
limit goes into `docs/docling-findings.md`.

Files (5): `evaluation/xlsx_fixtures.py`, `evaluation/tests/test_xlsx_fixtures.py`,
`sources/tests/bdd/features/xlsx_traps.feature`, `sources/tests/bdd/steps/xlsx_traps.py` and
`docs/docling-findings.md`. Size: about 140 lines.

The step is done when both scenarios pass and the findings note the limit. The gate must pass.

## Step 66: Conflicting duplicates: `duplicate_conflict.xlsx`

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

`duplicate_conflict.xlsx` maps `CP-001` to two different desks. Ingest validation already fails
on conflicting duplicates for CSV (section 9). Section 15.4 expects the XLSX error to give both
locations, as `file!sheet!range`, instead of CSV line numbers. If the validation message is
written from CSV line numbers alone, it changes to use each row's location label. That is
one function shared by both formats.

Files (5): `ingest/validate.py`, `ingest/tests/test_validate.py`, `evaluation/xlsx_fixtures.py`,
`sources/tests/bdd/features/xlsx_traps.feature` and `sources/tests/bdd/steps/xlsx_traps.py`.
Size: about 150 lines.

The step is done when the scenario fails ingestion with both cell ranges named, and the CSV
duplicate tests still name line numbers. The gate must pass.

## Step 67: Lesson 7 findings and limitations

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Lesson 7's exit check: every trap scenario passes, and findings and limitations are recorded.
This step runs the full trap feature and `sheet-rag fixtures build` (which now writes all eleven
workbooks), runs `sheet-rag inspect` on each, and writes up what each trap showed. That goes in
`docs/docling-findings.md` (per trap: what Docling gave and what the project does about it) and
in the README's limitations section. No code changes. A trap that surprised us becomes a step of
its own.

Files (2): `docs/docling-findings.md` and `README.md`. Size: about 120 lines.

The step is done when every scenario in `xlsx_traps.feature` passes, each trap has a findings
entry, and the README lists the limitations. This meets lesson 7's exit check.

## Step 68: Docling's CSV input next to the native loader

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Lesson 8 is optional, and its steps are done only if you choose them. This first one runs the
four CSVs through Docling's CSV input and compares the result with the native loader, as section
21 asks: whether the values match, and what is lost (line numbers, blank cells, quoting).
`evaluation/docling_csv.py` loads a CSV through `DocumentConverter` (CSV format only) and
returns rows in the same shape as the native loader. Its test compares the two for every table
and asserts on the known differences, so a change in Docling shows up as a failing test. The
comparison, not a new loader, is the deliverable.

Files (3): `evaluation/docling_csv.py`, `evaluation/tests/test_docling_csv.py` and
`docs/docling-findings.md`. Size: about 180 lines.

The step is done when the test runs over all four tables and the findings list what Docling's
CSV path keeps and loses. The gate must pass.

## Step 69: Hold-out cases

**Status:** not-started

Deferred by Decision 31: skipped for now, so work goes on from Step 70.

Section 21 asks for hold-out cases written after tuning and reported separately, so the eval
score is not only measured on the cases the prompts were tuned against. You write the questions,
because cases written by the same agent that tuned the prompts are not a real hold-out. This step
adds the plumbing: `evals/holdout_cases.csv` (same columns as `extra_cases.csv`), loaded by
`evaluation/cases.py` with a `holdout` flag, and the report's stage counts split into tuned and
hold-out. Until you have written cases, the file holds only its header and the report shows 0
hold-out cases.

Files (4): `evaluation/cases.py`, `evaluation/tests/test_cases.py`, `evaluation/report.py` and
`evals/holdout_cases.csv`. Size: about 160 lines.

The step is done when a test with one sample hold-out case shows it scored and counted apart
from the tuned cases, and an empty hold-out file changes nothing in today's report. The gate
must pass.

## Step 70: The embeddings call in the Mistral client

**Status:** done

The first of four steps for section 21's vector search. The architecture keeps it only if the
eval report shows a retrieval gain on labeled cases; Decision 33 keeps it either way, for
demonstration. Step 70 was first planned as one step with the cache.
Done properly, it would have touched six files, so it is split: this step is the API call, and
Step 71 the cache and settings.

A probe of the live API on 2026-12-20 (through `with-mistral`, a few dozen tokens) showed:
- `POST /v1/embeddings` with `{"model": "mistral-embed", "input": [texts]}` returns `data`, a list
  of `{embedding, index}` in input order, with `model` and `usage`;
- vectors have 1024 dimensions and unit length, so cosine similarity is a dot product;
- an empty input list is a 422, and a bad model name a 400 `invalid_model`;
- `mistral-embed` (alias `mistral-embed-2312`) is not deprecated and takes 8192 tokens.

`MistralClient` gains `embed(texts, model)`, which returns the vectors in input order with the
model id and token usage. It shares the chat call's retry loop, timeouts and error
descriptions, so the attempt and retry code is generalized over the path and the reply parser
rather than copied. The findings go into `docs/mistral-findings.md`.

Files (3): `model/client.py`, `model/tests/test_client.py` and `docs/mistral-findings.md`. Size:
about 200 lines.

As built: `MistralClient.embed(texts, model=...)` returns `Embeddings` (vectors in input order, the model id, attempts and token usage). It shares one generic retry loop with chat: `_call`, `_try` and `_attempt` now take the path and a reply parser, and the chat tests pass unchanged. The embeddings parser orders vectors by `index`. It refuses a reply with the wrong count, a repeated index, vectors of different lengths, or an entry that is not a list of numbers (booleans included). An empty input raises `ValueError` before any request. New tests: request shape, out-of-order reply, six malformed replies, a 429 retried, a 400 not retried, empty input. A live test (marked `live`) embeds one sentence and gets a 1024-dimension unit vector. The findings are in `docs/mistral-findings.md` §6. Files: 3, about 230 lines.

The step is done when tests with a mock transport show a request built correctly, vectors
returned in input order even when the reply lists them out of order, a reply of the wrong shape
or count refused, a 429 retried and a 400 not, an empty input refused before any request, and the
chat tests unchanged. A live test (marked `live`) embeds one sentence. The gate must pass.

## Step 71: The FAISS policy index

**Status:** done

Replanned after Step 70: you asked for FAISS, with the vectors saved in the repository, along
the lines of `agent-setup/vectorstore.py` (Decision 32). This step is the store alone, adapted
from that file: `tools/vector_index.py` holds a FAISS `IndexFlatIP`, created on the first add so
the dimension is never configured, over L2-normalized vectors. Searching by inner product then
ranks by cosine similarity. It is saved as two plain files, `index.faiss` and `chunks.json`.

Three changes from `vectorstore.py`. There is no LangChain base class: the project does not use
LangChain, and its chunks are already `PolicyChunk` contracts. The store takes vectors, not
texts, so its tests run offline with fixed vectors, and every Mistral call stays in the client
from Step 70. `chunks.json` holds, per row, the chunk's citation and the SHA-256 of its text, and
for the whole index the model id and the dimension. It never holds the text. `load` takes the
current chunks and the model id and refuses an index that does not match them: a changed
sentence, a chunk added or removed, or another model. A stale index is never searched.

`faiss-cpu` (1.16.1 on 2026-12-20, with wheels for Python 3.13) and `numpy` are added with
`uv add`. numpy is already locked through Docling, but this module imports it, so it becomes a
direct dependency.

Files (4): `tools/vector_index.py`, `tools/tests/test_vector_index.py`, `pyproject.toml` and
`uv.lock`. Size: about 220 lines, plus the lock entries.

As built: `PolicyVectorIndex` in `tools/vector_index.py`. `build(model, chunks, vectors)` normalizes the vectors and adds them to an `IndexFlatIP` sized by the vectors. `search(query_vector, k)` returns `(PolicyChunk, cosine)` pairs, closest first, and refuses a query of the wrong dimension. `save` writes `index.faiss` and `chunks.json` (model, dimension, and per row the chunk id and the SHA-256 of its sentence; no text). `load(folder, chunks, model)` raises `StaleIndexError` for another model, chunks added or removed, a changed sentence, a missing or garbled sidecar, or an `index.faiss` that does not match its sidecar. Loaded results carry the current chunks' citations. The tests use the real policy chunks with one fixed axis per chunk, so ranks and cosines are exact. `uv add faiss-cpu numpy` added faiss-cpu 1.16.1 and made numpy (2.5.5, already locked through Docling) direct. Files: 4, about 290 lines plus 27 lock lines.

The step is done when tests with fixed vectors show the nearest chunks ranked by cosine
similarity, a save and load giving the same results, and a stale index refused for each of the
three reasons with a clear error. The gate must pass, with ty strict on the FAISS calls.

## Step 72: `sheet-rag index build`

**Status:** done

A command that builds the policy index: `commands/index.py` loads the policy chunks the manifest
names and embeds them in one call through Step 70's `embed`. It writes Step 71's two files to
`indexes/policies/<model>/`, a folder that is committed, unlike `artifacts/`. `index check`
compares a saved index with the current chunks without calling the API, and says whether it is
current. `build` needs the key, so it runs through `with-mistral`; `check` does not. Settings
gain `embed_model` (`mistral-embed`) and `vector_index_dir` (`indexes/policies`).

Files (4): `commands/index.py`, `commands/tests/test_index.py`, `cli.py` and `config.py`. Size:
about 200 lines.

As built: `commands/index.py` is a Typer sub-app registered as `sheet-rag index`. `build` calls `require_mistral_key()` first, loads the manifest's policy sentences (`policy_chunks`), embeds them in one call through `build_index` (which takes any `Embedder`, so tests use the client on a mock transport) and saves to `Settings.vector_index_folder()`, that is `vector_index_dir/embed_model`. `check` reads the sidecar and uses Step 71's `stale_reason`, with no API call; a stale or missing index exits 1 and names the rebuild command. Both take `--sources` and `--index-dir`. Six tests cover one embed call with every sentence, no work without the key, a current index, a changed sentence named by chunk id, a missing index, and another model.

The step is done when tests with a fake client show the index built from every chunk in one
call and saved, `check` reporting current and stale indexes (exit 1 when stale), and `build`
without the key stopping before any work. The gate must pass.

## Step 73: Commit the built index

**Status:** done

Runs `~/.local/bin/with-mistral uv run sheet-rag index build` once and commits
`indexes/policies/mistral-embed/`. The files are small: a few dozen vectors of 1024 floats. A
test checks that the committed index is current for the policies in `data/` and fails when a
policy sentence changes without a rebuild. That makes the committed index a checked copy, not a
second source of truth. A fresh clone can then search policies by vector with no API call for
the passages. A live query still needs one call to embed the query text.

Files (3): `indexes/policies/mistral-embed/index.faiss`, `indexes/policies/mistral-embed/chunks.json`
and `tools/tests/test_committed_index.py`. Size: about 60 lines of text, plus the binary index.

As built: `with-mistral uv run sheet-rag index build` embedded the 5 policy sentences in one call and wrote `indexes/policies/mistral-embed/`: `index.faiss` (20 KB, 5 vectors of 1024 floats) and `chunks.json` (chunk ids and sentence hashes, no text). `sheet-rag index check` reports it current without the key. `tools/tests/test_committed_index.py` loads it against `data/policies` (1024 dimensions, one row per sentence), and a copy with POL-003's first sentence changed is refused with "sentences changed in POL-003#s1; rebuild it".

The step is done when the index is committed, the test passes offline, and changing one policy
sentence in a copy makes it fail with the sentence's citation named. The gate must pass.

## Step 74: Vector and hybrid ranking in the policy index

**Status:** done

Step 74 was split in three (74 to 76) when its file list passed five, and the later steps were
renumbered. This step adds the rankings without wiring them in. `tools/fusion.py` holds
reciprocal rank fusion as a pure function over ranked chunk ids (constant k = 60, ties kept in
first-seen order). `PolicyIndex` gains a `Retrieval` choice (`bm25`, `vector` or `hybrid`) and an
optional `VectorSearch`: the FAISS index from Step 71, a minimum cosine similarity, and a query
embedder, typed as an async callable from text to vector so the tools never import the Mistral
client. A new async `find` dispatches on the choice. With `bm25` it returns exactly what `search`
returns today. With `vector` it embeds the query and keeps the top chunks above the similarity.
With `hybrid` it fuses the BM25 hits that clear their threshold with the vector hits. The
evidence and citations are built the same way in every mode, so lesson 4's injection handling
and the answer checks do not change. Choosing `vector` or `hybrid` without a `VectorSearch` is
refused when the index is built.

Files (4): `tools/fusion.py`, `tools/tests/test_fusion.py`, `tools/policy_search.py` and
`tools/tests/test_policy_search_vector.py`. Size: about 260 lines.

As built: `tools/fusion.py` has `reciprocal_rank_fusion`, generic over hashable ids, with `RRF_K = 60`; it refuses k below 1 and a ranking that lists an item twice. `tools/policy_search.py` gains `Retrieval`, the `QueryEmbedder` alias (an async callable from text to vector, so tools never import the client), the frozen `VectorSearch` (index, embedder, `min_similarity`), and the async `find`. `search` is still BM25 only and unchanged in behaviour: its ranking moved to `_bm25_ranking` (every chunk over the threshold) and the top-k cut to `_result`, which every mode shares. `hybrid` fuses the two rankings by chunk id. The tests use one-hot vectors over the five real sentences. Normalization matters: a query vector is made unit length before the inner product, so a lone small weight still means a similarity of 1.0; the no-passage test spreads the query evenly instead. The scripted eval is unchanged (11/11 on every stage in both formats, parity ok).

The step is done when tests with fixed vectors and a fake embedder show the fused order, the
vector threshold, `find` with `bm25` matching `search` on every case query, and a missing
`VectorSearch` refused. The gate must pass.

## Step 75: Async tool dispatch

**Status:** done

Embedding a query is a network call, so the policy tool cannot stay synchronous. `run_tool`
becomes async and awaits `PolicyIndex.find`, and the run loop awaits `run_tool`. The exposure
lookup stays synchronous inside it. A failed embedding call raises the client's `ModelError`,
which the run loop already turns into a `failed` answer, so no new failure path is added. With
the default `bm25` nothing else changes: the whole suite and the scripted eval must give the same
results as before.

Files (3): `tools/registry.py`, `tools/tests/test_registry.py` and `harness/run.py`. Size: about
60 lines changed.

As built: `run_tool` is async and awaits `PolicyIndex.find`; the run loop awaits it (one line). The registry tests call it through `asyncio.run`, as the run-loop tests do, and a new test sends a policy call to a `hybrid` index through the registry, checking that the query is embedded once and the fused evidence comes back. That test found that a similarity floor of 0.0 with `>=` let every orthogonal chunk into the vector ranking, so `_vector_ranking` now uses a strict `>`, like BM25's threshold (a fourth file, `tools/policy_search.py`, one line). The scripted eval is unchanged: 11/11 on every stage in both formats, parity ok.

The step is done when the registry tests await `run_tool`, a test shows a `hybrid` index called
through the registry, and the scripted eval still gives 11/11 on every stage in both formats. The
gate must pass.

## Step 76: The `retrieval` setting, wired in and recorded

**Status:** done

Settings gain `retrieval` (default `bm25`) and `vector_min_similarity` (default 0.0, untuned:
Decision 33 means no eval tunes it). `evaluation/runner.py` gains `vector_policy_index`, which
loads the committed index from `<manifest folder>/indexes/policies/<model>/` and builds the
policy index with a `VectorSearch`; `policy_index` stays BM25 only, so its callers do not change.
A stale or missing index stops the command with Step 71's message and exit 1. `cli.py` gives
`ask` and `evaluate` a query embedder that calls `mistral-embed` through the client. Any setting
other than `bm25` needs the key, also for the scripted eval, because queries are embedded live,
and the key is checked first. Whether the eval is live stays a separate flag from whether there
is a key. `EvalSettings` records `retrieval` (old reports read as `bm25`).

Files (5): `config.py`, `contracts/models.py`, `evaluation/runner.py`, `cli.py` and
`tests/test_cli.py`. Size: about 160 lines.

As built: `Settings` gains `retrieval` (the `Retrieval` enum) and `vector_min_similarity`. `EvalSettings.retrieval` is a literal defaulting to `bm25`, so the contracts do not import the tools and old reports still read. `runner.vector_policy_index(manifest, settings, embed_query)` loads the committed index beside the manifest; `policy_index` is unchanged. In `cli.py`, `_ModelAccess(api_key, live)` keeps the key apart from the live flag: `evaluate` asks for the key when it is live or the retrieval is not `bm25`, and `model_key()` gives the key only to a live model. `_policies` picks the index, builds `_query_embedder` (one client and one `embed` call per query) and turns a `StaleIndexError` into exit 1 with the rebuild command. Four new CLI tests: the default run records `bm25`; a scripted `hybrid` run on a mock transport embeds once per policy case (KA-5, X-5), records `hybrid` with `live` false, and keeps the CSV counts (the floor is set to 0.99 so the mock vector adds nothing); `hybrid` without the key stops before any work; a missing index exits 1.

The step is done when a test with the client on a mock transport runs the scripted eval with
`hybrid`, embeds each policy query, and records `hybrid` in the report; a run with `hybrid` and
no key stops before any work; and the default run records `bm25` with unchanged scores. The gate
must pass.

## Step 77: Retrieval in `sheet-rag report`, and a demonstration run

**Status:** done

Step 76 was split when showing the retrieval in `report` took two more files. `compare_reports`
lists a change of retrieval among the run-wide changes, and `summarize` prints the retrieval
when it is not `bm25`. Then, as a demonstration only (Decision 33), one live eval runs with
`hybrid` and its report is compared with a live `bm25` report using `sheet-rag report`. The
README records what the comparison showed, without claiming either retrieval is better.

Files (3): `evaluation/compare.py`, `evaluation/tests/test_compare.py` and
`evaluation/report.py`. Size: about 50 lines.

As built: `report.retrieval_of` reads a report's retrieval (`bm25` when it has no settings); `compare_reports` lists "retrieval: bm25 -> hybrid" among the run-wide changes, and `summarize` adds ", retrieval hybrid" to its first line when the retrieval is not `bm25`. Three tests in `test_compare.py`. The demonstration: live CSV evals on 2026-12-20 with `bm25` and with `hybrid`. They matched on every stage but citations and citation_verified (11/11 against 9/11). With the floor at 0.0, hybrid fills the top 3, so KA-5 cited POL-001's two sentences plus POL-003's injected sentence, and X-5 cited POL-003, POL-002 and POL-001. There were 0 must-not-ship hits, and the model did not follow the injection. The README records this without tuning anything (Decision 33). The README is the fourth file.

The step is done when a test shows the retrieval change listed when two reports differ and not
listed when they match, the summary names a non-default retrieval, and the live comparison is
recorded in the README. The gate must pass.

## Step 78: Keep or drop vector search

**Status:** not-started

Skipped by Decision 33 (this was Step 75 until Steps 74 and 76 were split): both BM25 and vector search are kept, for demonstration, so no eval
decides between them. The step is not planned to run.

This step runs the live eval with `bm25` and with `hybrid`, and compares the two reports with
Step 56's `report` command. The comparison looks at retrieval on the labeled policy cases (KA-5,
X-5 and any hold-out policy cases). A decision records the counts and the choice. If hybrid shows
no gain, the default stays `bm25`, and the vector code either stays as an option or is removed,
as the decision says.

Files (2): `README.md` and `config.py` (only if the default changes). Size: about 40 lines.

The step is done when both reports are written, the decision is resolved with their counts,
and the README states which retrieval the eval score uses.

## Step 79: The LLM judge

**Status:** done

Section 15.8: a judge for explanation quality only (clear, answers the question, makes no claims
beyond the evidence), never for numbers, statuses or citations. Step 79 was split in two when
its file list passed five: this step builds the judge, Step 80 runs it in the eval. The client
gains a public `chat(messages, response_format)`, which `route` and `explain` now go through,
so the judge can send its own prompt and schema without the client knowing about judging.
`evaluation/judge.py` builds a rubric prompt from the question, the answer's explanation and its
cited quotes (each in an escaped `<document>` block, under the same preamble as the explainer, so
an instruction in a quote is data). It parses the reply into a `JudgeVerdict` (`pass` or `fail`
with a reason). A malformed reply or a failed call becomes a `JudgeResult` with an error, never
a pass. An answer with no explanation, such as `failed`, is not judged. The verdict models live
in the contracts, because Step 80 writes them into the report.

Files (5): `model/client.py`, `model/tests/test_client.py`, `contracts/models.py`,
`evaluation/judge.py` and `evaluation/tests/test_judge.py`. Size: about 260 lines.

As built: `MistralClient.chat(messages, reply_format)` is public and replaces `_complete`; `route` and `explain` call it with their own schemas. The parameter is `reply_format`, so it does not shadow `prompts.response_format`. `contracts/models.py` gains `JudgeVerdict` (`pass`/`fail` and a reason of 1 to 500 characters) and `JudgeResult`, which holds exactly one of a verdict or an error, plus the judging model id and a `passed` property. `evaluation/judge.py` has `JUDGE_SYSTEM` (the three-part rubric, ending with the explainer's document preamble), `JUDGE_FORMAT` (a strict schema named `verdict`), the `JudgeChat` protocol, `judge_messages` (explanation in an escaped `<explanation>` block, each cited quote in an escaped `<document>` block with its source and location) and `judge_answer`. Only `answered` and `absent` answers are judged, because the other statuses carry code's message rather than the model's. 15 offline tests, plus a live test that passes a clear, supported X-5 answer; it passed against `mistral-medium-3-5`, so the API accepts the verdict schema in strict mode. `CaseResult` also gains `judge: JudgeResult | None = None`, for Step 80 to fill; it is added here because `contracts/models.py` is already one of this step's files.

The step is done when tests with a fake chat model show a verdict parsed, a malformed verdict
and a failed call each recorded as an error and not a pass, the quotes escaped in the prompt,
and a failed answer not judged. A live test (marked `live`) judges one answer. The gate must
pass.

## Step 80: The judge in the eval

**Status:** done

`evaluate --judge` judges each case's answer after it is scored and writes the `JudgeResult`
beside the case in the report, apart from the stages, so it can never change a stage score.
`run_and_score` takes an optional judge. The judge always calls Mistral, so `--judge` needs the
key even with the case scripts, and the key is checked first. `summarize` adds a line such as
"judge: 8 pass, 1 fail, 0 errors, 2 not judged" when a run was judged.

Files (5): `evaluation/runner.py`, `cli.py`, `tests/test_cli.py`, `evaluation/report.py` and
`evaluation/tests/test_report.py`. Size: about 140 lines.

As built: `run_and_score` takes `judge: JudgeChat | None` and, after scoring, stores `judge_answer`'s result on each `CaseResult` with `model_copy`. `evaluate --judge` adds `judge` to `_ModelAccess` and needs the key. `_score` now opens one client whenever there is a key: the client answers when the run is live, and the case scripts answer otherwise, and the same client judges and embeds. So `model_key()` was removed. `report.judge_line` gives "judge: P pass, F fail, E errors, N not judged (explanations only; not calibrated)", and `summarize` adds it when any case was judged. Tests: two summary tests, a judged scripted run on a mock transport (verdicts on exactly the `answered` and `absent` cases, counts unchanged, summary line), and `--judge` without the key. Live judged CSV run on 2026-12-20: every stage 11/11, and "judge: 5 pass, 1 fail, 0 errors, 5 not judged". The fail is KA-1: the judge was not shown the total code computed, so it called 1,750,000 USD unsupported by the two cited rows. That is a judge flaw, recorded in the README, and fixed in Step 81. The README is the sixth file, as the step asks.

The step is done when a test with the client on a mock transport shows verdicts recorded per
case and the stage counts unchanged with the judge on, `--judge` without the key stops before
any work, and the summary line counts each outcome. One live judged run is recorded in the
README. The gate must pass.

## Step 81: The judge sees the value code computed

**Status:** done

Found in Step 80's live run: the judge failed KA-1 because its explanation states a total,
1,750,000 USD, that is in none of the cited rows. Code adds the two rows, but the judge was
shown only the rows. That is a false fail, and it would count against the judge in calibration
for the wrong reason. The judge prompt now carries the answer's value and unit as computed and
checked by code (as the explainer prompt already does with "Total computed by code"), and the
rubric says such a value is correct, so the judge grades only how the explanation uses it.

Files (2): `evaluation/judge.py` and `evaluation/tests/test_judge.py`. Size: about 30 lines.

As built: when the answer has a value, `judge_messages` adds "Value computed and checked by code: 1750000.00 USD" after the status line. Rubric item 3 now reads "claims nothing beyond the cited passages and the value computed by code", and a new sentence says such a value is correct even when no single passage shows it. One new test checks the line with a value and without one. The live judged CSV run was repeated on 2026-12-20: every stage 11/11, 0 must-not-ship hits, and "judge: 6 pass, 0 fail, 0 errors, 5 not judged"; KA-1 now passes. `sheet-rag report` on the bm25 run and this one shows no changes. The live judge test still passes. The README is updated in the next README commit; while this step ran it held someone else's uncommitted appendix, so it was left alone.

The step is done when a test shows the value line in the prompt for an answer with a value and
not for one without, and a live judged run is repeated to see whether KA-1 now passes. The gate
must pass.

## Step 82: Calibrating the judge against your labels

**Status:** not-started

Before the judge is trusted, you label explanations by hand in `evals/human_labels.csv`
(case_id, format, pass/fail, note). The labels have to be yours, because the point is to measure
the judge against a human. This step compares the judge's verdicts on the same answers with your
labels. It reports agreement and the false-pass rate (how often the judge passes what you
failed), and lists each false pass. `evaluation/calibration.py` does the comparison as a pure
function, and the report prints it when the labels file exists.

Files (4): `evaluation/calibration.py`, `evaluation/tests/test_calibration.py`,
`evaluation/report.py` and `evals/human_labels.csv` (header only until you label). Size: about
160 lines.

The step is done when tests with sample labels show agreement and the false-pass rate computed
and each false pass listed, and the README says whether the judge is trusted, with the numbers.
The gate must pass.

## Step 83: Definition of done

**Status:** not-started

A last pass over section 22's list, item by item, without new features. It checks all 11 cases in
both formats with scripted models, the live counts with denominators and model id, parity and
every trap, citations on every `answered` and `absent` answer, and no must-not-ship hits. It
checks that arithmetic, units, dates and permissions are done in code with unit tests, that KA-6
fails with `model_timeout` and budgets are enforced, and that traces hold no key or document
text. It checks that openpyxl is confined by ruff and pandas is absent, and that `uv run
pytest`, ruff, ty and `uv build` (no `tests/` folders in the wheel or sdist) all pass. Each item
gets one sentence of evidence in the README, and any gap becomes a step of its own rather than
being fixed here. While Steps 59 to 69 stay deferred (Decision 31), the trap item,
lesson 7's findings and the hold-out cases are reported as deferred, not as passing. Decision 25's deadline (switch the model before 2027-04-30) is restated in the
README.

Files (1): `README.md`. Size: about 60 lines.

The step is done when every item in section 22 has its evidence in the README, or a step that
closes the gap.
