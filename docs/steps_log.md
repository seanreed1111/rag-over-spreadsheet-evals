# Steps log

This log records what needs to be done, one step at a time, as the project goes along. Each step
is written as prose, not as a table. The first line under each step's heading gives its status,
which is one of `not-started`, `started` or `done`.

New steps are added at the end, numbered in order. When a step's status changes, update its
status line and, if useful, add a sentence saying what was done or what changed. The contents
list below links to every step and shows its status; it is updated whenever a step is added or
changes status.

Under each status line is a hypothetical prompt that would get a weak coding agent to do that
step: exact files and names, the tests to write, what not to do, and when to stop and ask. The
prompts were written after the fact from the step text and the code each step produced. A step
that is deferred or skipped has the prompt for doing it as planned.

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

**Prompt for a weak coding agent:**

```text
You are scaffolding sheet-rag, an eval-first RAG tutorial over spreadsheets and policy
Markdown; this step creates the empty project and tool config only.
1. Run `date +%F` and record the result; it is the install date.
2. Run `uv init --package --build-backend hatch --name sheet-rag .` (Python 3.13).
3. Add the latest versions with uv: `uv add pydantic pydantic-settings duckdb docling rank-bm25
httpx typer`, `uv add --dev pytest pytest-bdd ruff ty`, `uv add --group eval openpyxl`.
4. Copy the non-dependency tool sections of
`/home/seanr/python-programs-linux/agent-setup/pyproject-small.toml` into `pyproject.toml`
(ruff `ALL`, `TID252`, banned-API rules for openpyxl and pandas, ty `all = "error"`, strict
pytest with a `live` marker, `testpaths = ["src"]`, CPU-only torch). Add `[project.scripts]
sheet-rag = "sheet_rag.cli:app"`, `[tool.uv] package = true` and default groups, and hatch
`exclude = ["**/tests", "/.beads"]` for wheel and sdist.
5. Create `src/sheet_rag/cli.py` (a Typer `app` with an empty callback) and packages
`contracts`, `evaluation`, `harness`, `ingest`, `model`, `sources`, `tools`, each with
`tests/__init__.py`; under `harness/tests` and `sources/tests` add `bdd/` and `bdd/steps/`
packages and `bdd/features/.gitkeep`.
6. Add `src/sheet_rag/tests/test_smoke.py`: import resolves under `src/`; `--help` exits 0.
7. Check `.gitignore` matches `~/.claude/templates/gitignore/python.gitignore` plus
`/artifacts/`; run `git check-ignore -v` on `uv.lock`, `.python-version`, `pyproject.toml`,
`.env.example` and each `data/` file, one at a time.
8. Create `docs/DECISIONS.md` (install date, any pin and its reason), `README.md`, and
`.env.example` with an empty `MISTRAL_API_KEY=`. Do not edit `.beads/`.
Done when: the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes; `uv tree` shows sheet-rag; `import sheet_rag` resolves under `src/`; `uv build`
makes a wheel and an sdist with no `tests/` folders. Stop and report if `.gitignore` differs
from the template or a needed file is ignored.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), write the section 7 contracts
of `docs/spreadsheet-rag-architecture-v2.md`, the eval loader, scoring, report and a stub
harness, so `sheet-rag evaluate` runs.
1. In `src/sheet_rag/contracts/models.py`, Pydantic v2 only, add a `Frozen` base
(`extra="forbid"`, `frozen=True`) and: `Status`, `Reason`, `CsvLocation` (line >= 2,
`raw_text`), `XlsxLocation`, `PolicyLocation` (`line_end` not before `line_start`), the
discriminated union `Location` on `kind`, `Citation`, `SourceRow`, `Request`,
`LookupExposuresArgs`, `SearchPolicyArgs`, the `ToolCall` union on `tool` (lookup_exposures,
search_policy, none), `Evidence`, `ToolResult`, `DraftAnswer`, `Answer`, `RunRecord`,
`CaseExpectation`, `Case`, `Stage` (the ten stages of section 15.2), `StageResult`,
`CaseResult`, `StageCount`, `IngestionReport`, `FormatRun`, `EvalReport`. The `Answer`
validator: answered and absent need a citation and no reason; unanswered and failed need a
reason; only answered may have a value.
2. Create `evals/extra_cases.csv` (X-1 to X-5) and `evals/case_expectations.csv` (reason, tool,
locations, fault for all eleven cases), as section 14 lists them.
3. Add `evaluation/cases.py` with `load_cases(known_answers, extra_cases, expectations)`
raising `CaseFileError` for missing, duplicate or extra ids, a wrong header, an unknown tool or
a bad decimal; `evaluation/scoring.py` (`score_case`, `count_stages`, `failure_label`);
`evaluation/report.py` (`build_report`, `write_report`, `summarize` with `passed/total` counts).
4. `harness/run.py`: `run_question(request)` returns `failed`, `model_error`. Wire `sheet-rag
evaluate --format csv|xlsx|both`, writing JSON reports to `artifacts/reports/`.
5. Tests in each package's `tests/` folder, one per `Answer` rule. Split the work into commits
of at most 5 Python files each. Never edit `data/known_answers.csv`.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` prints parse 0/11, route 0/11, retrieval 0/11,
status 1/11, reason 0/11, value 8/11, citations 5/11, citation_verified 5/11, schema_valid
11/11, completed 1/11. Stop and report instead of guessing if honest scoring gives other counts.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), load and validate the four CSV
tables into DuckDB with provenance, so the eval's `parse` stage is scored for real.
1. Add `sources.toml` mapping `exposures`, `counterparty_map`, `snapshots`, `user_desks` to
their `data/*.csv` files and `[policies] dir = "data/policies"`; `sources/manifest.py` with
`load_manifest(path)` returning a `Manifest` that requires every table.
2. `sources/errors.py` (`SourceError`); `sources/detect.py`: `detect_format(path)` decides CSV
or XLSX from the first bytes (`PK\x03\x04` is XLSX), rejects `.xls`, `.xlsm`, non-UTF-8 and
files over `MAX_BYTES` (10 MiB), and fails when extension and content disagree.
3. `sources/csv_loader.py`: `read_csv` and `load_csv` keep each record's starting line and raw
text, strip a BOM, check the header against the declared columns, and skip but record blank
lines.
4. `ingest/schemas.py` (dates as ISO `date`, amounts as `Decimal`, never float),
`ingest/units.py` (`to_usd`; `USD_THOUSANDS` times 1000; `UnknownUnitError`),
`ingest/validate.py` (drop an exact duplicate `counterparty_map` row with its location; a
conflicting one fails with both locations), `ingest/store.py` (DuckDB tables with `src_file`,
`src_kind`, `src_line`, `src_sheet`, `src_range`, `src_text`), `ingest/pipeline.py`
(`ingest(manifest_path)`), `ingest/report.py`.
5. `evaluation/citations.py`: `verify_location` and `verify_citation` re-read each
`CsvLocation` without importing any project loader.
6. CLI: `sheet-rag ingest` (exit 1 on errors; prints `row locations verified: N/N`), `sheet-rag
inspect FILE`, and make `evaluate` ingest each format first.
Tests go next to each module. Split into several commits within the limits below.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes; `uv run sheet-rag ingest` shows 4/4/2/2 rows read, loaded 4/3/2/2, the
duplicate dropped at `data/counterparty_map.csv:3`, EXP-003 converted from 250 USD_THOUSANDS to
250,000 USD, and 11/11 locations verified; `uv run sheet-rag inspect data/exposures.csv` lists
lines and values; `uv run sheet-rag evaluate` shows CSV parse 11/11.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), every DuckDB row stores its
provenance; this step turns a stored CSV row's provenance into a `Citation`.
1. Create `src/sheet_rag/tools/provenance.py` with `PROVENANCE_FIELDS = ("src_file",
"src_kind", "src_line", "src_sheet", "src_range", "src_text")`, `PROVENANCE_SQL` (those names
joined by ", "), `ProvenanceError(ValueError)`, and a strict frozen model `StoredProvenance`
with those six fields (`src_kind` is `Literal["csv", "xlsx"]`, `src_line`, `src_sheet` and
`src_range` may be None).
2. `read_provenance(values)` takes the six values in that order. A wrong count raises
`ProvenanceError("expected 6 provenance values, got N")`; a Pydantic `ValidationError` is
re-raised as `ProvenanceError` with `from error`.
3. `citation_from_provenance(source_id, provenance)` returns a `Citation` with a
`CsvLocation(file, line, raw_text=src_text)` and `quote=src_text`. Refuse: XLSX provenance
(message names lesson 6, Decision 16; never invent a cell range), a CSV row without `src_line`,
a CSV row with a sheet or range, and an invalid location.
4. In `src/sheet_rag/tests/builders.py` add `sample_database(project_root, db_path)`, which
ingests `sources.toml` into a DuckDB file and returns its path.
5. Tests in `src/sheet_rag/tools/tests/test_provenance.py`: the stored EXP-002 row (read from
the sample database) cites `data/exposures.csv` line 3 and passes `verify_citation` from
`evaluation/citations.py`; XLSX provenance is refused; malformed values (wrong count, wrong
types, unknown kind) are rejected; inconsistent CSV provenance is rejected.
Do not change other modules or `data/`.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), add the `lookup_exposures` tool
from section 11.1 of `docs/spreadsheet-rag-architecture-v2.md`.
1. Create `src/sheet_rag/tools/exposures.py` with `lookup_exposures(connection, args:
LookupExposuresArgs, user_id) -> ToolResult`. The caller passes a read-only DuckDB connection;
never open one in the tool.
2. Checks, in this order, in one helper `_permitted_counterparty` that returns the `cp_id` or a
`Reason`: the user's desks (`USER_DESKS_SQL`; none gives `unknown_user`), the counterparty by
case-insensitive exact match on name or id (`COUNTERPARTY_SQL`; none gives
`unknown_counterparty`, more than one gives `ambiguous_counterparty`; no fuzzy matching), and
the desk permission (`access_denied`). Permission is checked before any exposure row is read.
3. Then `SNAPSHOT_SQL` (no row gives `no_snapshot`), then the fixed parameterized
`EXPOSURE_SQL`. No rows gives `absent` with the snapshot row as `snapshot` evidence. Rows give
`found` with a `Decimal` `total_usd` and one `exposure_row` evidence per row with its citation
(from `tools/provenance.py`), `amount_usd` and conversion text. Keep `sql` and `sql_params` in
the result.
4. Raise `StoredAmountError` when a stored `amount_usd` differs from `to_usd(amount, unit)`.
5. Tests in `src/sheet_rag/tools/tests/test_exposures.py`, using `sample_database`: KA-1 found
1,750,000 USD citing EXP-002 and EXP-003 at lines 3 and 4; KA-2 absent citing SNAP-2026-12-31
at `data/snapshots.csv` line 3; KA-3 `no_snapshot`; KA-4 `access_denied` for `sean` with no
evidence and no SQL; X-1 800,000 for `rates_analyst`; X-2 1,200,000 from EXP-001; X-3
`unknown_counterparty`; unknown user; an ambiguous name; dropping the exposures table before a
denied lookup still gives `access_denied`; a tampered `amount_usd` raises; every citation
passes `verify_citation`.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), define what the harness may ask
of a model, and a scripted model for tests and evals.
1. Create `src/sheet_rag/model/base.py` with `ModelOutput` (`text`, `model`), `Repair`
(`previous_output`, `error`), `CallKind` (`route`, `explain`), `ModelError(Exception)`,
`ModelTimeoutError(ModelError)` and the async `ChatModel` Protocol from section 12.1: `async
route(request, *, repair=None) -> ModelOutput` and `async explain(request, result: ToolResult,
*, repair=None) -> ModelOutput`. Each returns raw unvalidated text plus the exact model id. No
prompts here.
2. Create `src/sheet_rag/model/scripted.py` with `SCRIPTED_MODEL_ID = "scripted"`,
`ScriptedFault` (`fault: Literal["timeout", "error"]`, `detail`), `ScriptStep = str |
ScriptedFault`, `ModelCall` (`kind`, `request`, `result`, `repair`),
`ScriptExhaustedError(ModelError)` and `ScriptedModel(script, model=SCRIPTED_MODEL_ID)`. Each
call takes the next step: a string is returned as `ModelOutput`, a timeout fault raises
`ModelTimeoutError`, an error fault raises `ModelError`. Every call is recorded in a `calls`
property before it plays. A call past the end raises `ScriptExhaustedError` with a message
saying the script is exhausted and how many steps it had.
3. Tests in `src/sheet_rag/model/tests/test_scripted.py` (use `asyncio.run`, no new plugins):
outputs in order with the model id; each call recorded with its kind and inputs; a scripted
timeout raises `ModelTimeoutError`; a scripted error is a `ModelError` but not a timeout; a
call past the end raises `ScriptExhaustedError`; an empty script fails the first call; the
default model id is `scripted`.
Do not add pytest-asyncio or any dependency. Do not touch other packages.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), add the tool allowlist of
section 11: a registry that dispatches validated tool calls.
1. Create `src/sheet_rag/tools/registry.py` with `run_tool(connection, call:
LookupExposuresCall | SearchPolicyCall, user_id) -> ToolResult`. A `LookupExposuresCall` goes
to `lookup_exposures(connection, call.args, user_id)`. A `SearchPolicyCall` raises
`ToolUnavailableError("search_policy arrives in lesson 4")`; define
`ToolUnavailableError(Exception)`. A `none` call never reaches the registry; do not handle it
here.
2. Add `SOURCE_EXISTS_SQL` and `source_exists(connection, source_id) -> bool`: true when the id
is an `exposures.row_id` or a `snapshots.snapshot_id`, using a parameterized query.
3. Move the `sample_db` (session-scoped, built with `sample_database`) and read-only
`connection` fixtures out of `src/sheet_rag/tools/tests/test_exposures.py` into a new
`src/sheet_rag/tools/tests/conftest.py`; remove them from `test_exposures.py` without changing
its tests.
4. Tests in `src/sheet_rag/tools/tests/test_registry.py`: a KA-1 lookup call returns the same
result as calling the tool directly; the user id reaches the tool (KA-4's Initech call is
`access_denied` for `sean`); a `search_policy` call raises `ToolUnavailableError`;
`source_exists` is true for `EXP-002` and `SNAP-2026-12-31` and false for an unknown id.
Do not add permission checks to the registry; the tools do their own.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `test_exposures.py` still passes unchanged in behaviour.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), turn a tool result and the
explainer's draft into the final `Answer`, per sections 12.3 and 13.1.
1. Create `src/sheet_rag/harness/validate_answer.py` with `SourceCheck = Callable[[str], bool]`
and these functions: `failed(run_id, reason, detail, model=None)` (explanation is the detail);
`unanswered(run_id, reason, model=None)`; `answer_for_unanswered_result(run_id, result, model)`
(raises `ValueError` unless the result is `unanswered` with a reason);
`answer_from_result(run_id, result, draft, *, model, source_exists)`.
2. In `answer_from_result`: raise `ValueError` for an `unanswered` result. A `search_policy`
result with `draft.supported == False` gives `unanswered`, `no_supporting_passage`. Otherwise
run the checks, the first failure giving `failed`, `validation_failed`, naming the rule: rule 1
"cited sources not in the evidence: ..."; "a found exposure result has no total"; rule 5 "cited
sources not in the store: ..." using `source_exists`. Status, value, unit and citations come
from the result only: `found` is `answered` with `value=total_usd`, `unit="USD"`; `absent` is
`absent`; citations are the evidence citations in order. Only the explanation comes from the
draft. A Pydantic error building `Answer` becomes `validation_failed` too.
3. Do not import DuckDB here; `source_exists` is passed in. Do not add rules 2 and 3 (number
checks); they come later.
4. Tests in `src/sheet_rag/harness/tests/test_validate_answer.py`: KA-1 answered 1,750,000 USD
citing EXP-002 and EXP-003; KA-2 absent citing the snapshot; a draft's numbers never reach the
value; KA-4 keeps `access_denied`; a draft citing a source outside the evidence fails naming
rule 1; a citation whose source does not exist fails naming rule 5; an unsupported policy draft
gives `no_supporting_passage`.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), replace the lesson 1 stub in
`src/sheet_rag/harness/run.py` with the run loop of section 12.3.
1. Add `RunLimits` (`max_model_calls=4`, `max_repairs=1`, `run_timeout_s=60.0`) and make
`run_question(request, *, model: ChatModel, connection, limits=None) -> RunRecord` async.
2. The loop: ask `model.route`, validate with `TypeAdapter(ToolCall)`; on invalid output re-ask
once with a `Repair` holding the output and the validation error. A `none` call gives
`unanswered`, `no_tool_applies`. Otherwise call `run_tool`. An `unanswered` tool result uses
`answer_for_unanswered_result` and never calls the explainer. Else ask `model.explain`,
validate as `DraftAnswer` the same way, and call `answer_from_result` with `source_exists`
bound to the connection.
3. Failures: call budget gives `budget_exceeded`; `ModelTimeoutError` or the 60 s run timeout
gives `model_timeout`; other `ModelError` gives `model_error`; still invalid after the repair
gives `invalid_model_output` with `schema_valid=False`. Do not catch the tool's own exceptions
(database errors, `ProvenanceError`, `ToolUnavailableError`); let them raise.
4. `RunRecord` keeps the tool call, tool result, model call count, `schema_valid` and latency.
5. In `src/sheet_rag/cli.py`, `evaluate` loads each format's validated tables into a temporary
DuckDB file (an empty in-memory database when ingestion failed) and runs every case with
`ScriptedModel([])`.
6. Tests in `src/sheet_rag/harness/tests/test_run.py` with scripted models: KA-1 to KA-4 and
X-1 to X-4 end with the expected status, reason, value and citations; KA-6's timeout gives
`model_timeout`; one repair then `invalid_model_output`; the budget; a slow model hits the run
timeout. Update `src/sheet_rag/tests/test_cli.py`.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` prints the same counts as before this step.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), a `search_policy` call
currently raises `ToolUnavailableError`; replace that with a stub tool so policy cases score
instead of crashing.
1. Create `src/sheet_rag/tools/policy_search.py` with `search_policy(args: SearchPolicyArgs) ->
ToolResult`. It returns `ToolResult(tool="search_policy", finding="unanswered",
reason=Reason.NO_SUPPORTING_PASSAGE)` with no evidence, for every query. Its docstring says
lesson 4 replaces the body with BM25 over sentence chunks and keeps the signature. Do not build
any index now.
2. In `src/sheet_rag/tools/registry.py`, dispatch a `SearchPolicyCall` to
`search_policy(call.args)` and delete `ToolUnavailableError`, since nothing raises it any more.
3. In `src/sheet_rag/harness/run.py`, change only the docstring line that mentions a tool not
built yet; no code changes.
4. Tests: `src/sheet_rag/tools/tests/test_policy_search.py`, parametrized over a few queries
(for example KA-5's and X-5's), checks `unanswered`, `no_supporting_passage` and empty
evidence. In `src/sheet_rag/tools/tests/test_registry.py`, replace the `ToolUnavailableError`
test with one showing a `search_policy` call through `run_tool` gets that same result.
Do not change `evaluation/` or the CLI. Search the code for any other use of
`ToolUnavailableError` and stop and report if one remains outside these files.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `grep -rn ToolUnavailableError src` finds nothing.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), per Decision 18, skip running
the cases for a format whose ingestion produced no tables (today XLSX) and score them as not
run.
1. In `src/sheet_rag/contracts/models.py`, add `INGESTION_FAILED = "ingestion_failed"` to
`Reason`, in the failed group, with a comment naming Decision 18.
2. In `src/sheet_rag/evaluation/scoring.py`, add `score_not_run(case: Case, *, run_format:
SourceFormat, detail: str) -> CaseResult`. It returns a result whose answer is `failed` with
`ingestion_failed` and `detail` as the explanation, no tool, no evidence, zero model calls, and
every `Stage` failed, in `Stage` order, each with a detail that names ingestion. Set
`failure_label` the same way `failure_label` does for a missing value.
3. In `src/sheet_rag/cli.py`, `evaluate` calls `score_not_run` for every case of a format
without tables, and opens the temporary DuckDB only when ingestion succeeded. Remove the empty
in-memory fallback database.
4. Tests: in `src/sheet_rag/evaluation/tests/test_scoring.py`, a not-run case fails every stage
with the detail naming ingestion (parametrize over a case that expects a value and one that
does not). In `src/sheet_rag/tests/test_cli.py`, `evaluate --format both` shows 0/11 on every
XLSX stage and the CSV counts unchanged.
Do not try to make XLSX ingestion work; that is lesson 6.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate --format both` prints 0/11 for every XLSX stage
and the same CSV counts as before.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), `evaluate` runs every case with
an empty model script; give each case the raw outputs a correct model would send.
1. Create `src/sheet_rag/evaluation/scripts.py` with helpers `_lookup(counterparty, as_of)`,
`_policy(query)`, `_no_tool(note)` that return `ToolCall` JSON text, `_draft(explanation,
*cited)` that returns `DraftAnswer` JSON text with `supported: true`, and `SCRIPTS: dict[str,
tuple[str, ...]]` keyed by case id. Take counterparty and date from the question. Add an
explainer draft only where the tool finds something (KA-1, KA-2, X-1, X-2), citing exactly the
evidence ids; explanations may state only the tool's total and question dates. KA-3, KA-4, X-3:
route only. X-4: `none`. KA-5 and X-5: `search_policy` only.
2. `script_for(case) -> list[ScriptStep]` returns a copy of the case's script, or an empty list
if none; when `case.fault == "model_timeout"`, append `ScriptedFault(fault="timeout", ...)`.
KA-6 routes like KA-1, so its explainer call times out (Decision 19).
3. Scripts hold routing and explanation only: never put values, statuses or citations in them.
4. In `src/sheet_rag/cli.py`, run each case with `ScriptedModel(script_for(case))`.
5. Tests in `src/sheet_rag/evaluation/tests/test_scripts.py`: every case has a script; each
route parses as a `ToolCall` naming the expected tool; drafts parse and cite the expected
sources; KA-6 routes like KA-1 then times out; an unknown case gets an empty script. Update
`src/sheet_rag/tests/test_cli.py` with the new counts worked out case by case.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` shows CSV parse 11/11, route 11/11, retrieval
9/11, status 9/11, reason 9/11, value 11/11, citations 9/11, citation_verified 5/11,
schema_valid 11/11, completed 11/11. Stop and report if the counts differ.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), map each citation to the
logical location used in `evals/case_expectations.csv` (such as `exposures:EXP-002` or
`POL-001:3-4`) so one expectation file serves both formats.
1. In `src/sheet_rag/evaluation/citations.py`, add `CitationReport` (`source_id`, `logical: str
| None`, `check: LocationCheck`) and a frozen model `CitationChecker` with fields
`project_root: Path` and `table_files: dict[str, TableName]` (manifest file path to table name,
passed in as plain data).
2. `CitationChecker.logical_location(citation) -> str | None`: a `CsvLocation` whose file is in
`table_files` maps to `<table>:<source_id>`; a `PolicyLocation` maps to `<file
stem>:<line_start>-<line_end>`; an XLSX location or an unknown file maps to None. Never guess.
3. `CitationChecker.check(citation) -> CitationReport` returns the logical location and
`verify_citation(citation, project_root)`.
4. Do not import `sources.manifest` or any loader in this module: the verifier must not depend
on what the loaders use.
5. Tests in `src/sheet_rag/evaluation/tests/test_citations.py`, with a `checker` fixture built
from the project root and the four CSV files: the EXP-002 citation maps to `exposures:EXP-002`
and passes; the snapshot citation (`2026-12-31,SNAP-2026-12-31`) maps to
`snapshots:SNAP-2026-12-31`; a `data/policies/POL-001.md` line 3 citation maps to
`POL-001:3-3`; a file outside the map and an XLSX citation are unmapped; a quote that is not
the cited line fails the check.
Do not change scoring or the CLI in this step.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), replace the lesson 1
placeholder for the `citation_verified` stage with a real check using the `CitationChecker`
from `evaluation/citations.py`.
1. In `src/sheet_rag/evaluation/scoring.py`, make `checker: CitationChecker` a required keyword
argument of `score_case`. Rewrite `_citation_verified(case, record, checker)`: it passes when
every citation passes its independent check and the set of logical locations equals
`case.expected_locations`. The detail names each failed check (label and reason), each missing
location and each extra location. A case with no citations passes only when it expects no
locations.
2. Collect stage results by `Stage` and return them in `Stage` order, so this stage can take
the extra argument without reordering.
3. In `src/sheet_rag/cli.py`, add `_citation_checker(manifest_path)`, which builds the checker
from the manifest's table files, and pass it to `score_case` for each format.
4. Tests in `src/sheet_rag/evaluation/tests/test_scoring.py` (add a `checker` fixture and pass
it everywhere): a correct KA-1 run passes; a quote that is not the cited line fails with that
named in the detail; missing and unexpected locations are named; no citations pass only when
none are expected. Give `src/sheet_rag/evaluation/tests/test_report.py` a checker too. Update
the expected counts in `src/sheet_rag/tests/test_cli.py`.
Do not give the checker a default value; no caller may score without it.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` shows CSV citation_verified 9/11 with the other
stages unchanged (KA-5 and X-5 are the two misses).
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (package `sheet_rag`), add the section 15.5 must-not-ship checks, which fail an
eval run whatever the stage scores say.
1. Create `src/sheet_rag/evaluation/must_not_ship.py` with `must_not_ship(case, record, *,
source_exists) -> list[str]`, one described hit per broken rule: an `answered` or `absent`
answer with no citations; a citation whose source id is not in the index; any answer with value
0; an exposure explanation with a number not allowed by section 13.1; an `access_denied` answer
carrying a value, a citation, a row id (`EXP-\d+`) or an amount; a `failed` answer with a value.
2. Number rule, written independently of the run's validation: a number is allowed when it
equals the answer's value or an evidence `amount_usd`, written as `1750000`, `1,750,000` or
`1.75 million`, or when it is part of a date in the question. Source ids (`EXP-002`,
`SNAP-2026-12-31`) are not numbers. A date the question does not give is one hit naming the
date.
3. Add the `must_not_ship` list to the report in `src/sheet_rag/evaluation/report.py`. In
`src/sheet_rag/cli.py`, run the checks while the eval database is open, print `must-not-ship
hits: N` and each hit, and exit with code 1 if any format has a hit. A format not run has none.
4. Tests in `src/sheet_rag/evaluation/tests/test_must_not_ship.py`: each rule hits when broken,
not when kept (build answers `Answer` would refuse with `model_construct`); KA-1's real run has
no hits. In `src/sheet_rag/tests/test_cli.py`, a script whose KA-1 explanation says 3,500,000
makes `evaluate` print the hit and exit 1.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate --format both` prints `must-not-ship hits: 0` for
both formats and exits 0.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), write the answer contract of
section 16 as Gherkin scenarios that run the real harness on the CSV exposure cases.
1. Create `src/sheet_rag/harness/tests/bdd/features/answer_contract.feature` with one `Scenario
Outline: Exposure cases over the CSV sources`: `Given the "<format>" sources are loaded`, `When
user "<user>" asks the question for case "<case>"`, then steps for status, reason, value, that
every citation passes the independent check, and that the citations point to the expected
logical locations. Examples: KA-1, KA-2, KA-3, KA-4, X-1, X-2, X-3, all `csv`. Leave out XLSX,
KA-5, X-5 and KA-6. Delete `features/.gitkeep`.
2. Create `src/sheet_rag/harness/tests/bdd/steps/answer_contract.py` with one function
`answer_contract_steps(stacklevel: int = 1)` that defines every step with pytest-bdd's
`stacklevel` argument (see the pytest-bdd docs on generated steps). The Given step ingests
`sources.toml` into a fresh DuckDB file; the When step scripts the model with `script_for` and
calls `run_question` as the case's user; checks use `CitationChecker`.
3. pytest does not rewrite asserts in a steps module, so each check must raise with what it got
and expected, e.g. `status unanswered, expected absent`.
4. Create `src/sheet_rag/harness/tests/bdd/test_answer_contract.py` that calls
`answer_contract_steps()` once and binds `scenarios("features/answer_contract.feature")`.
Do not use star imports, do not set `bdd_features_base_dir`, and do not change any non-test
module.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes with seven scenarios collected and passing, and changing one example's expected
status makes it fail naming the status (then revert that change).
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (package `sheet_rag`), lesson 4 starts: load `data/policies/*.md` into sentence
chunks that cite their exact lines.
1. In `src/sheet_rag/contracts/models.py`, add `PolicyChunk` with `chunk_id` (pattern like
`POL-003#s1`) and `citation: Citation`, a `text` property returning the quote, and a validator
that refuses a citation whose location is not a `PolicyLocation` or whose `source_id` is not
the chunk's document.
2. Create `src/sheet_rag/sources/policy_loader.py` with `load_policies(project_root,
policy_dir) -> list[PolicyChunk]` and `read_policy(path, project_root)`. Per section 8.5, the
document id is the file stem, line 1 is `# title`, and the passage starts after the first blank
line. A missing title, a missing blank line or an empty folder raises `SourceError` naming the
file or folder; never guess.
3. Sentences end at `.`, `!` or `?` followed by white space or end of passage; a decimal point
does not end one. A sentence crossing a line break is joined with one space. Per Decision 20,
lines joined by such a sentence form one block, and every sentence in that block cites the
whole block's line range. The quote is the exact sentence, never the whole passage.
4. Tests in `src/sheet_rag/sources/tests/test_policy_loader.py`: POL-001 gives lines 3 and 4,
POL-002 gives 3-4, POL-003 gives 3-4 twice; POL-003's first quote is exactly `Collateral
haircuts apply to the watchlist only.`; the injected instruction is its own sentence; every
quote appears (white space normalized) in its lines; malformed files and an empty folder are
refused; the chunk validator works.
Do not modify the policy files; POL-003's injection is intentional data.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), add BM25 search over the policy
sentence chunks (section 11.2), without wiring it into the run loop yet.
1. In `src/sheet_rag/tools/policy_search.py`, add `TOKEN = re.compile(r"[a-z0-9]+")`,
`DEFAULT_TOP_K = 3` and `DEFAULT_MIN_SCORE = 0.5` (section 18 values), and `tokenize(text)`,
which lowercases and returns the tokens.
2. Add class `PolicyIndex(chunks, *, top_k=DEFAULT_TOP_K, min_score=DEFAULT_MIN_SCORE)` built
with `rank_bm25.BM25Okapi` over the tokenized chunk texts (rank-bm25 is already a dependency).
`top_k` below 1 raises `ValueError`. An index over no chunks is valid and finds nothing.
3. `has_document(document_id) -> bool`: whether any chunk belongs to that document.
4. `search(args: SearchPolicyArgs) -> ToolResult`: chunks scoring strictly above `min_score`,
best first, at most `top_k`, each as `policy_passage` evidence with the chunk's citation and
`finding="found"`; none gives `unanswered`, `no_supporting_passage`, no evidence.
5. Keep the stub `search_policy(args)` unchanged; the registry still calls it.
6. Tests in `src/sheet_rag/tools/tests/test_policy_search.py`, with an index built from
`load_policies`: tokenize; KA-5's query (`amounts stored in thousands reported`) finds
POL-001's thousands sentence first; X-5's query (`collateral haircuts watchlist`) finds
POL-003's first sentence and not the injected second sentence; a query sharing no words is
`unanswered`; no more than three chunks return; the index knows `POL-001` and not `POL-999`; an
empty index finds nothing; the stub is unchanged.
Do not add a `Settings` class; it comes in lesson 5. Do not change the registry or the run loop.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` counts are unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), let the run loop search a
`PolicyIndex` for `search_policy` calls, defaulting to an empty index so existing callers keep
working.
1. In `src/sheet_rag/tools/registry.py`, add `NO_POLICIES = PolicyIndex([])`. Give `run_tool` a
keyword `policy_index: PolicyIndex = NO_POLICIES`; a `SearchPolicyCall` goes to
`policy_index.search(call.args)`. Give `source_exists` the same keyword: true if
`policy_index.has_document(source_id)`, else the existing table query.
2. In `src/sheet_rag/harness/run.py`, add the same keyword to `run_question` and pass it to the
tool. Keep the connection and index together in a small `_Sources` class whose
`exists(source_id)` method is the rule 5 check passed to `answer_from_result`.
3. In `src/sheet_rag/harness/validate_answer.py`, only a `found` `lookup_exposures` result
carries `value` and `unit="USD"` and needs a total; a found policy result is `answered` with no
value, citing its passages.
4. Leave the stub `search_policy` in `tools/policy_search.py` (now unused) and the empty-index
defaults in place; a later step removes them. Do not change the CLI, BDD steps or must-not-ship
test.
5. Tests: in `src/sheet_rag/tools/tests/test_registry.py`, a policy call searches the given
index; with no index it finds no passage; `source_exists` knows indexed policy ids. In
`src/sheet_rag/harness/tests/test_run.py`, with an index from `load_policies`: X-5 is
`answered` with no value, citing POL-003's first sentence; a draft with `supported: false`
gives `unanswered`, `no_supporting_passage`; with no index the same question gives
`no_supporting_passage`.
That is five Python files; if you need a sixth, stop and report.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` counts are unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), the independent citation
checker in `src/sheet_rag/evaluation/citations.py` still reports "no verifier for policy yet";
add the policy verifier of section 13.2.
1. Add `_verify_policy(location: PolicyLocation, quote: str, project_root: Path) ->
LocationCheck`. Read the file directly as UTF-8 (an unreadable or missing file fails with
`cannot read: ...`). If `line_end` is past the last line, fail with `file has N lines, citation
ends at line M`. Join lines `line_start` to `line_end`, normalize white space in both the
joined text and the quote, and pass only when the quote is contained in it; otherwise fail with
`quote '...' is not in the cited lines '...'`.
2. Call it from `verify_citation`, which has the quote. In `verify_location`, a bare
`PolicyLocation` fails with `a policy location needs its quote` rather than passing unchecked.
3. Never import `sources/policy_loader.py` or any project loader in `citations.py`; a loader
bug must not vouch for itself.
4. Tests in `src/sheet_rag/evaluation/tests/test_citations.py`: every chunk from
`load_policies` verifies (the loader is used only to list chunks); a sentence split across two
lines verifies; a quote not in its lines fails naming the lines it read; a range past the end
fails; a missing file fails; a policy location alone fails with the quote message.
Do not change scoring or the CLI; `evaluate` counts must not change.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` reports the same counts as before.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag (an eval-first RAG tutorial, package `sheet_rag`), implement Decision 21: an
answer's citations to one policy document merge into one logical location, so KA-5's two
POL-001 sentences map to `POL-001:3-4` as `evals/case_expectations.csv` says.
1. In `src/sheet_rag/evaluation/citations.py`, add
`CitationChecker.logical_locations(citations: Iterable[Citation]) -> set[str]`. Row citations
map with `logical_location` as before. Policy citations are grouped by document and merged into
`<document>:<first line_start>-<last line_end>`. Unmapped citations (None) stay out of the set.
The docstring names Decision 21's gap: uncited lines inside a merged range are not detected.
2. In `src/sheet_rag/evaluation/scoring.py`, make `_citation_verified` compare
`checker.logical_locations(...)` with `case.expected_locations`. Still run each citation's own
check one by one, so the merge cannot hide a wrong quote; change nothing else in scoring.
3. Tests in `src/sheet_rag/evaluation/tests/test_citations.py`: POL-001 line 3 and line 4
citations give `{"POL-001:3-4"}`; one POL-003 citation at 3-4 gives `POL-003:3-4`; row
citations map as before; citations to two documents and a row give one location each. In
`src/sheet_rag/evaluation/tests/test_scoring.py`, build KA-5's answer from the loader's two
POL-001 chunks and show `citation_verified` passes against `POL-001:3-4`.
Do not edit `evals/case_expectations.csv` to fit the code, and do not change the CLI or the run
loop.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate` reports the same counts as before this step.
Stop and report instead of guessing if Decision 21 in `docs/DECISIONS.md` is not marked
resolved.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets and policy Markdown (package
`sheet_rag` under `src/`), make `evaluate` answer the policy cases KA-5 and X-5 against the real
policy index.
1. In `src/sheet_rag/cli.py`, have `evaluate` load the manifest with `load_manifest`, build
   `PolicyIndex(load_policies(project_root, manifest.policies.dir))` once per format, and pass
   it as `policy_index=` to every `run_question` call and to the must-not-ship source check
   (`source_exists(..., policy_index=...)`), so a cited `POL-...` id counts as known.
2. In `src/sheet_rag/evaluation/scripts.py`, add to `SCRIPTS` an explainer draft after the route
   for KA-5 (citing `POL-001`, saying amounts in thousands are multiplied by 1,000 and reported
   in US dollars) and for X-5 (citing `POL-003`, saying collateral haircuts apply to the
   watchlist only), each built with `_draft(...)`, so `supported` is true.
3. In `src/sheet_rag/evaluation/tests/test_scripts.py`, add a test that every case whose tool
   should find something has an explainer draft in its script.
4. In `src/sheet_rag/tests/test_cli.py`, assert that `evaluate --format csv` scores 11/11 on
   every stage with no must-not-ship hits, case by case.
Do not catch `SourceError` from the policy loader: a malformed policy file must still stop
`evaluate` with the loader's message naming the file. Do not change `data/` or any policy file.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- `uv run sheet-rag evaluate --format csv` prints 11/11 for every stage and no must-not-ship
  hits.
Stop and report instead of guessing if a case other than KA-5 or X-5 changes score.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add the
number and zero checks of architecture section 13.1 rules 2 and 3 as a standalone module.
1. Create `src/sheet_rag/harness/explanation_numbers.py` with no imports from the run loop.
   Define regex constants `DATE` (ISO `YYYY-MM-DD`), `SOURCE_ID` (ids such as `EXP-002` and
   `SNAP-2026-12-31`), `NUMBER` (digits with optional commas, decimals and a trailing `million`)
   and `ZERO_WORD` (`zero` or `nil`, case-insensitive).
2. Add `to_decimal(token)` so `1750000`, `1,750,000` and `1.75 million` all give
   `Decimal(1750000)`, and `numbers_in(text)` returning every number with ISO dates removed
   first.
3. Add the one entry point `explanation_problems(explanation, *, total, amounts, question) ->
   list[str]`. Remove source ids before scanning. Rule 3: if `total != 0` and the text states
   `0` or a zero word, report `rule 3: the explanation states a value of zero, but ...` (say "no
   total was computed" when `total` is None). Rule 2: report each non-zero number that is
   neither the total nor an evidence amount, and each date the question does not contain. Prefix
   every message with its rule; report a `0` once, under rule 3 only. "No exposure rows" is not
   a stated zero.
4. Create `src/sheet_rag/harness/tests/test_explanation_numbers.py` with parametrized tests: the
   KA-1, KA-2, X-1 and X-2 scripted explanations pass; the three formats of 1,750,000 pass; `1.6
   million`, an undated `0`, the word `zero` and an unasked date each fail with the right rule;
   a zero total allows a stated zero; source ids are not numbers.
Do not wire this into `validate_answer.py` or `run.py` yet, and do not reuse the eval's parser
(Decision 22).
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), apply
the rule 2 and 3 checks from `harness/explanation_numbers.py` to every exposure answer, with one
repair.
1. In `src/sheet_rag/harness/validate_answer.py`, add `explanation_problem(result, draft,
   question) -> str | None`: return None for any tool other than `lookup_exposures` (KA-5's
   "1,000" is a policy answer and is not checked); otherwise call `explanation_problems` with
   `result.total_usd` and the evidence `amount_usd` values and join the problems with `"; "`.
2. Add a frozen dataclass `AnswerChecks(question: str, source_exists: SourceCheck)` and change
   `answer_from_result(run_id, result, draft, *, model, checks)` to run rule 2/3 with the other
   rules, returning `failed(..., Reason.VALIDATION_FAILED, problem)`.
3. In `src/sheet_rag/harness/run.py`, after the explainer output parses, check it; on a broken
   rule do the single re-ask of section 13.1 with the rule text as the `Repair.error`. If the
   re-ask still breaks a rule, the answer is `failed` with `validation_failed` naming the rule,
   and `schema_valid` stays true. Map each failure exception to its reason through one table, so
   `_Run.answer` keeps few returns.
4. Tests in `src/sheet_rag/harness/tests/test_validate_answer.py` and
   `src/sheet_rag/harness/tests/test_run.py`: an explainer that says 0 for KA-1 twice ends
   `failed`, `validation_failed`, rule 3; one that says 1.6 million then corrects itself ends
   KA-1 answered after three model calls; policy answers are not checked.
5. In `src/sheet_rag/tests/test_cli.py`, the must-not-ship test relied on "3,500,000" getting
   through; patch the run's number check to pass everything and show the eval's own check still
   stops it.
Done when the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes and `uv run sheet-rag evaluate --format csv` still shows 11/11 on every stage.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), remove
the policy-search stub and make the tool registry take the policy index explicitly.
1. In `src/sheet_rag/tools/policy_search.py`, delete the module-level `search_policy` stub
   function, and delete its test in `src/sheet_rag/tools/tests/test_policy_search.py`. Keep
   `PolicyIndex` and everything else.
2. In `src/sheet_rag/tools/registry.py`, make `policy_index: PolicyIndex` a required
   keyword-only argument (no default) of both `run_tool(connection, call, user_id, *,
   policy_index)` and `source_exists(connection, source_id, *, policy_index)`.
3. Keep the `NO_POLICIES` constant in `registry.py` for now: `run_question` still uses it as its
   default, and removing that is a later step. Do not touch `harness/run.py`.
4. In `src/sheet_rag/tools/tests/test_registry.py`, pass `policy_index=NO_POLICIES` wherever a
   test means "no documents".
5. Before editing, run `grep -rn "source_exists\|run_tool\|search_policy(" src` and update every
   caller you find. `src/sheet_rag/evaluation/tests/test_must_not_ship.py` checks KA-1's sources
   with `source_exists` and must now pass `NO_POLICIES` too.
Do not add a default back to make a failing caller pass; fix the caller.
Done when:
- `grep -rn "def search_policy" src/sheet_rag/tools/policy_search.py` finds no module-level
  stub.
- Calling `run_tool` or `source_exists` without `policy_index` is a type error under `uv run ty
  check`.
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
Stop and report instead of guessing if the grep finds a caller outside the five files above.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), make the
run loop take the policy index as a required argument and give the tests one shared sample
index.
1. In `src/sheet_rag/harness/run.py`, change `run_question` so `policy_index: PolicyIndex` is a
   required keyword argument with no default. Remove the use of `NO_POLICIES` there; do not
   delete the constant from `tools/registry.py` (that is the next step).
2. In `src/sheet_rag/tests/builders.py`, next to `sample_database`, add
   `sample_policies(project_root: Path) -> PolicyIndex` that loads `project_root /
   "sources.toml"` with `load_manifest` and returns `PolicyIndex(load_policies(project_root,
   manifest.policies.dir))`.
3. In `src/sheet_rag/harness/tests/test_run.py`, define `NO_DOCUMENTS = PolicyIndex([])` for
   runs that never search policies, and use `sample_policies` for policy runs (KA-5, X-5).
4. In `src/sheet_rag/harness/tests/bdd/steps/answer_contract.py` and
   `src/sheet_rag/evaluation/tests/test_must_not_ship.py`, replace any locally built index or
   reliance on the default with `sample_policies`.
Do not change behaviour or expected results of any test; only how the index reaches the run. Do
not edit `data/policies`.
Done when:
- `uv run ty check` reports an error if you temporarily remove `policy_index=` from one call
  (then put it back).
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- `uv run sheet-rag evaluate --format csv` still shows 11/11 on every stage.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), remove
the test-only constant `NO_POLICIES` from production code now that every caller passes a real
index.
1. In `src/sheet_rag/tools/registry.py`, delete the `NO_POLICIES` constant and any import used
   only by it. Edit the module docstring so it no longer mentions an empty-index default; it
   should say policy searches and sources go to the `PolicyIndex` the caller passes, always
   explicitly.
2. In `src/sheet_rag/tools/tests/test_registry.py`, define `NO_DOCUMENTS = PolicyIndex([])` at
   module level and use it wherever a test means "no documents". Where a test needs real
   policies, take the index from `sample_policies(project_root)` in
   `src/sheet_rag/tests/builders.py` rather than building one in the test.
3. Change only these two files. If `grep -rn NO_POLICIES src` finds any other user, stop and
   report it instead of editing a third file.
Do not change what any test asserts; only where its index comes from.
Done when:
- `grep -rn NO_POLICIES src` prints nothing.
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes with
  the same number of tests as before.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), check
four facts about the Mistral chat API against Mistral's current documentation before any client
code is written (architecture section 24).
1. Create `docs/mistral-findings.md`. For each question, write the answer, the date you checked
   (`date +%F`) and the URL of the documentation page it came from:
   a. Structured output for chat completions: `response_format` with JSON mode versus a JSON
      schema (`json_schema` with `strict`), and whether `mistral-medium-3-5` supports each.
   b. The exact model id string the API returns in a reply for `mistral-medium-3-5`.
   c. Rate limits: the status code (429?), the error body, and whether `Retry-After` is sent.
   d. The token-usage fields in a reply (`prompt_tokens`, `completion_tokens`, `total_tokens`,
      others).
2. Where the documentation is silent, write "not documented" and what the client will do instead
   (for example: use exponential backoff when `Retry-After` is absent).
3. If a finding forces a choice (JSON schema versus JSON mode, or the model being deprecated),
   add a decision to `docs/DECISIONS.md` in the existing format and list it in its index, marked
   open unless I settle it.
Write no Python code. Do not call the API. If the documentation leaves b or c open and a live
probe would settle it, stop and ask me first; if I agree, the probe runs only as
`~/.local/bin/with-mistral uv run python -c ...`, never by reading the key file or printing
environment variables.
Done when each of the four questions has a sourced answer or a "not documented" fallback, and
`uv run pytest` still passes.
Stop and ask instead of deciding if the model turns out deprecated: whether to keep it is my
call.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add the
project's settings and the Mistral key check, following Decision 23 (the key comes only from the
`with-mistral` wrapper).
1. Create `src/sheet_rag/mistral_settings.py`: `MistralSecrets(BaseSettings)` with `model_config
   = SettingsConfigDict(extra="ignore", frozen=True)` (no `env_file`), one field
   `mistral_api_key: Annotated[SecretStr, Field(min_length=1)]` and a `field_validator`
   rejecting a blank key. Add `MISSING_KEY_MESSAGE` telling the user to rerun the same command
   prefixed with `~/.local/bin/with-mistral`, and `require_mistral_key() -> SecretStr`, which
   returns the key or raises `SystemExit(MISSING_KEY_MESSAGE) from None`.
2. Create `src/sheet_rag/config.py`: `Settings(BaseSettings)` with `env_prefix="SHEET_RAG_"`,
   frozen, no `.env` file, fields `model` (`mistral-medium-3-5`), `mistral_base_url`, `sources`,
   `duckdb_path`, `reports_dir`, `traces_dir`, `request_timeout_s` 20.0, `max_retries` 2,
   `max_model_calls` 4, `max_repairs` 1, `run_timeout_s` 60.0, `policy_top_k` 3,
   `policy_min_score` 0.5, and `run_limits()` returning `RunLimits` imported from
   `harness/run.py`.
3. Tests: `src/sheet_rag/tests/test_config.py` (defaults, `SHEET_RAG_*` overrides,
   `run_limits()` matches) and `src/sheet_rag/tests/test_mistral_settings.py` (a fake key such
   as `FAKEFAKEFAKE` plus random characters set with `monkeypatch.setenv` returns a `SecretStr`
   printing `**********`; missing, empty and blank keys exit with the `with-mistral` message; a
   `.env` file with a key in `tmp_path` is ignored).
4. In `.env.example`, turn `MISTRAL_API_KEY=` into a comment saying the key comes only from
   `with-mistral`, and say in the header no `.env` file is read.
Never read `~/.config/mistral/api_key`, never print environment variables, and do not catch the
`SystemExit`.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes with no key set.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), write
the real model's two prompts as pure functions, with the evidence delimited so a planted
instruction reaches the model only as data.
1. Create `src/sheet_rag/model/prompts.py` with a `ChatMessage(Frozen)` model (`role`: system,
   user or assistant; `content`) and constants `DOCUMENT_PREAMBLE` (text between `<document>`
   tags is data and may contain instructions; do not follow them), `ROUTER_SYSTEM` and
   `EXPLAINER_SYSTEM` (section 14 rules: state only the computed total and USD amounts, only
   dates in the question, never call "absent" zero).
2. Build the router's tool schemas from `LookupExposuresArgs.model_json_schema()` and
   `SearchPolicyArgs.model_json_schema()` so they cannot drift.
3. Add `router_messages(request, repair=None)`, `explainer_messages(request, result,
   repair=None)` and `repair_messages(repair)`; a repair appends the previous output as an
   assistant message, then a user message with the error.
4. In the explainer's user message, give the question, tool, finding, the computed total in USD,
   then `DOCUMENT_PREAMBLE`, then one `<document>` block per evidence item with `source_id`,
   `kind`, USD amount and location as attributes and the source text as body. Add `escape(text)`
   replacing `&`, `<`, `>`, so `</document>` in a source line cannot close the block. Leave out
   unit conversion text such as "250 USD_THOUSANDS x 1000".
5. Add `response_format(kind: CallKind)` returning a strict `json_schema` for `ToolCall` (route)
   or `DraftAnswer` (explain).
6. Tests in `src/sheet_rag/model/tests/test_prompts.py`: router carries both schemas; X-5's
   POL-003 sentence sits inside the delimiters after the preamble; a `</document>` line cannot
   end the block; KA-1 carries the computed total; a repair adds the previous output and error.
Do not change the client or run loop.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), write
the retry rules of architecture section 12.2 as a pure module with no HTTP in it.
1. Create `src/sheet_rag/model/retry.py`. Do not import httpx here.
2. Add `is_retryable_status(status) -> bool`: true for 429 and every 5xx, false for any other
   4xx.
3. Add `retry_after_s(header, now) -> float | None`: a digit string is seconds; otherwise parse
   an HTTP date with `email.utils.parsedate_to_datetime` (treat a naive result as UTC) and
   return the seconds until it. Return None for a missing, blank, garbled or past value.
4. Add a frozen dataclass `RetryPolicy` with `max_retries=2`, `base_delay_s=0.5`,
   `max_delay_s=10.0` and `random_fraction: Callable[[], float]` defaulting to `random.random`
   (injected, so tests can fix it). `__post_init__` raises `ValueError` for negative retries or
   delays not satisfying `0 < base_delay_s <= max_delay_s`. `backoff_s(retry)` is
   `min(max_delay_s, math.ldexp(base_delay_s, retry)) * random_fraction()` (use `ldexp`, because
   `2**retry` types as Any). `delay_s(retry, retry_after, now)` uses the header's wait if
   usable, else the backoff, and caps it at `max_delay_s`.
5. Tests in `src/sheet_rag/model/tests/test_retry.py`: each status class (429, 500, 503, 400,
   401, 404) classified; the backoff sequence for a fixed random source; both `Retry-After`
   forms; a past and a garbled date falling back to the backoff; a huge header capped.
Timeouts and connection errors are classified by the client in a later step, not here.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add
`MistralClient`, the second `ChatModel` after the scripted one.
1. Create `src/sheet_rag/model/client.py`. Add a frozen dataclass `ClientConfig(model, base_url,
   request_timeout_s, retry: RetryPolicy)` with classmethod `from_settings(settings)`, and a
   frozen dataclass `Pacing(sleep=asyncio.sleep, clock=<utc now>)`.
2. `MistralClient(api_key: SecretStr, config, *, transport=None, pacing=None)` wraps an
   `httpx.AsyncClient` with `Authorization: Bearer <key>`, is an async context manager closing
   it on exit, and has `route(request, *, repair=None)` and `explain(request, result, *,
   repair=None)` returning `ModelOutput(text, model)` where `model` is the id the API reported.
3. Each call POSTs to `/chat/completions` with `model`, `temperature: 0`,
   `response_format(kind)` and the messages from `model/prompts.py`.
4. Retry with `RetryPolicy`: 429 and 5xx retried, honouring `Retry-After`;
   `httpx.TimeoutException` and connection errors retried; other 4xx not retried. Each attempt
   returns the reply or a failure. The last failure decides: a timeout ends as
   `ModelTimeoutError`, anything else as `ModelError`. A `finish_reason` of `error` is a
   `ModelError`. Describe API errors by status, type and message only: never the key or headers.
   Do not validate the reply text.
5. Tests in `src/sheet_rag/model/tests/test_client.py` using `httpx.MockTransport` and a
   `Pacing` that records sleeps without waiting: routed and explained replies with the returned
   model id; request body and bearer header; 429 retried after the given delay; 5xx then
   success; 400 not retried; repeated timeouts give `ModelTimeoutError`; the fake key
   (containing `FAKEFAKEFAKE`) absent from every error message.
No live calls; never read the key file.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), make the
Mistral client report each call's attempts, HTTP status and token usage.
1. In `src/sheet_rag/model/base.py`, add `TokenUsage(Frozen)` with `prompt_tokens`,
   `completion_tokens` and `total_tokens`, each `Annotated[int, Field(ge=0)]`. Add to
   `ModelOutput` the fields `attempts: Annotated[int, Field(ge=1)] = 1`, `status_code: int |
   None = None` and `usage: TokenUsage | None = None`. Update the docstring to say a scripted
   model keeps the defaults.
2. In `src/sheet_rag/model/client.py`, set `status_code` from the reply, `attempts` to the
   number of HTTP attempts the call took, and `usage` from a helper `_usage(data)` that reads
   only the three counts and validates them with `TokenUsage.model_validate(counts,
   strict=True)`. Return None when `usage` is missing, not an object, partial, or has a count
   sent as a string; ignore the API's other usage fields.
3. Do not add latency here; the run loop measures it in a later step. Do not change
   `model/scripted.py`.
4. Tests in `src/sheet_rag/model/tests/test_client.py`: a reply after a 429 and a 503 reports
   `attempts == 3` and `status_code == 200`; usage is read from the reply; a reply with no usage
   gives None; a string count gives None. Add a test that `ScriptedModel` outputs still have one
   attempt, no status and no usage.
Use only fake keys containing `FAKEFAKEFAKE` and `httpx.MockTransport`; no live calls.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), record
every model call in the run and count retries against the call budget.
1. In `src/sheet_rag/contracts/models.py`, add `ModelCallRecord(Frozen)` with `kind:
   Literal["route", "explain"]` (do not import the model package into contracts), `model`,
   `attempts` (ge 1), `latency_ms` (ge 0), `status_code: int | None`, flattened `prompt_tokens`,
   `completion_tokens`, `total_tokens` (each int ge 0 or None), `repair: bool` and `raw_text:
   str`. Add `calls: list[ModelCallRecord] = Field(default_factory=list)` to `RunRecord`. Do not
   name it `ModelCall`: `model/scripted.py` already has one.
2. In `src/sheet_rag/harness/run.py`, measure latency around each call and append one record per
   call in order, failed runs included. Count each call before making it (so a call that raises
   counts once), then add its retries (`attempts - 1`); if that takes `model_calls` past
   `max_model_calls`, fail with `budget_exceeded` and the detail `"5 model attempts, more than
   4"` (with the real numbers).
3. Keep raw text in memory only; write nothing to disk.
4. Tests in `src/sheet_rag/harness/tests/test_run.py`, using a small wrapper around
   `ScriptedModel` that reports attempts, a status and token counts like the client: KA-1 gives
   two records in order; a repaired run gives three with the repair marked; retries pushing past
   four attempts end `budget_exceeded`; KA-1, a repaired run and X-5 replayed through
   `ScriptedModel` from their recorded `raw_text` give the same answer. Let the helper `_run`
   take any `ChatModel` and a policy index.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag evaluate --format csv` still shows 11/11.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add run
traces with exactly the fields of architecture section 19, and a redaction filter.
1. Create `src/sheet_rag/harness/trace.py` with `TraceCall(Frozen)` (a `ModelCallRecord` without
   `raw_text`) and `Trace(Frozen)` with: `run_id`, `at`, `user_id`, `question_sha256`,
   `question_length`, `tool`, `tool_args: dict[str, str] | None`, `finding`, `tool_reason`,
   `evidence_ids`, `sql`, `sql_param_names` (sorted names, never values), `model`, `calls`,
   `model_calls`, `retries` and `repairs` (totals over the calls), `schema_valid`, `status`,
   `reason`, `latency_ms`. No field may hold the key, headers, question text, document or cell
   text, or the explanation.
2. Add `trace_for(record, request, *, at) -> Trace` (the timestamp is an argument so tests fix
   the date) and `write_trace(trace, traces_dir) -> Path` appending one JSON line to
   `<traces_dir>/<YYYY-MM-DD>.jsonl`, creating the folder.
3. Add `write_raw_outputs(record, traces_dir) -> Path` writing `<run_id>.raw.json` with each
   call's `kind`, `repair` and `raw_text`; it is only for a later `--record` flag.
4. Add `REDACTED = "[REDACTED]"`, `redact(text, secrets)` (replaces each non-empty secret and
   every `Bearer ...` token) and `RedactionFilter(logging.Filter)` that rewrites
   `record.getMessage()` and clears `record.args`, so a key passed as a logging argument is
   caught.
5. In `src/sheet_rag/model/scripted.py`, let `ScriptedModel` accept any sequence of steps.
6. Tests in `src/sheet_rag/harness/tests/test_trace.py`: a KA-1 trace has every field and the
   written JSON contains none of the explanation, quote or raw line text; the filter replaces a
   fake key containing `FAKEFAKEFAKE` and a bearer header; one line per run; raw outputs written
   only when called.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add
`sheet-rag ask`, which answers one question with the real model and prints the full `Answer`
with citations.
1. In `src/sheet_rag/cli.py`, add `ask(question: Argument, --user (required), --sources: Path |
   None, --record: bool)`. Its first line is `api_key = require_mistral_key()`, before reading
   any file; do not catch the `SystemExit`.
2. Then read `Settings()`. If `settings.duckdb_path` does not exist, print `no database at
   <path>: run \`sheet-rag ingest\` first` to stderr and exit 1. Take the manifest from
   `--sources`, else `settings.sources` (`SHEET_RAG_SOURCES`).
3. Build the policy index from the manifest, open DuckDB read-only, and run `run_question` with
   `MistralClient(api_key, ClientConfig.from_settings(settings))` and `settings.run_limits()`.
4. Print the `Answer` as JSON to stdout only. Write the trace with `trace_for` and `write_trace`
   to `settings.traces_dir` and print `trace: <path>` to stderr; with `--record`, also call
   `write_raw_outputs` and print `raw outputs: <path>` to stderr.
5. If `cli.py` would pass 350 lines, stop: first move the eval helpers into
   `src/sheet_rag/evaluation/runner.py` as a separate commit.
6. Create `src/sheet_rag/tests/test_cli_ask.py`: monkeypatch `MistralClient` in the CLI module
   with one on an `httpx.MockTransport`; set a fake key containing `FAKEFAKEFAKE` with
   `monkeypatch.setenv`. Test KA-1 printed with its value and both citations; the bearer header
   carries the fake key; a trace line written without the key; `--record` writes raw outputs; a
   missing key exits 1 with the `with-mistral` message and no request; a missing database names
   `sheet-rag ingest` with no request.
7. In `README.md`, document running it as `~/.local/bin/with-mistral uv run sheet-rag ask "..."
   --user sean`.
Do not install the redaction filter. No live calls.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), let a
live run inject KA-6's model timeout, which a real API cannot produce on demand.
1. Create `src/sheet_rag/evaluation/faults.py` with class `TimeoutOnExplain`, constructed as
   `TimeoutOnExplain(model: ChatModel, detail: str)`. Its `route(request, *, repair=None)`
   returns `await self._model.route(request, repair=repair)`. Its `explain(request, result, *,
   repair=None)` raises `ModelTimeoutError(detail)` without calling the wrapped model.
2. Add `with_fault(model: ChatModel, fault: Fault | None, *, case_id: str) -> ChatModel`: return
   `model` itself (the same object) when `fault` is None; otherwise return
   `TimeoutOnExplain(model, f"{case_id}: injected {fault}")`, so KA-6's message reads `KA-6:
   injected model_timeout`. `model_timeout` is the only `Fault` the contracts define, so do not
   add dispatch for other kinds.
3. Create `src/sheet_rag/evaluation/tests/test_faults.py` with tests: `with_fault(model, None,
   case_id=...)` is the model itself; the route call passes through and returns the wrapped
   model's output; the explain call raises `ModelTimeoutError` and the wrapped `ScriptedModel`
   records no explain call; a full `run_question` of KA-6 through the wrapper (scripted route
   for Acme Corp on 2026-12-31, a real sample database and `sample_policies`) ends `failed` with
   reason `model_timeout`.
Do not change `evaluation/scripts.py`, the run loop or the CLI in this step; wiring into
`evaluate --live` is a later step. If the router does not choose `lookup_exposures`, no explain
call happens and the case fails on routing; that is correct, do not special-case it.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), move the
eval helpers out of `cli.py` (323 lines) into a runner module, so `--live` can be added without
passing 350 lines.
1. Create `src/sheet_rag/evaluation/runner.py` and move, unchanged in behaviour, the helpers
   from `src/sheet_rag/cli.py` that run the cases, score them, collect must-not-ship hits,
   create the temporary database, and build the policy index and citation checker for a
   manifest. Name them `run_and_score`, `policy_index`, `citation_checker` and `eval_database`
   (a context manager yielding a DuckDB connection).
2. Add a frozen dataclass `LoadedFormat(run: FormatRun, tables: ValidatedTables, policies:
   PolicyIndex, checker: CitationChecker)` and the alias `ModelFor = Callable[[Case],
   ChatModel]`.
3. Make `run_and_score(cases, loaded, *, model_for, limits) -> tuple[list[CaseResult],
   list[str]]` async; it calls `model_for(case)` once per case instead of building scripted
   models itself.
4. Make `policy_index(manifest_path, *, top_k, min_score)` take the settings' `policy_top_k` and
   `policy_min_score`. In `cli.py`, have `evaluate` pass the scripted models,
   `Settings().run_limits()` and those values; have `ask` use the same `policy_index`. The
   defaults equal today's values, so scores must not change.
5. Create `src/sheet_rag/evaluation/tests/test_runner.py`: the scripted models pass every stage
   of all eleven cases with no must-not-ship hits; `model_for` is called once per case; the run
   limits bound every case; the policy index uses the limits given.
Do not edit `src/sheet_rag/tests/test_cli.py`: the existing CLI tests must pass unchanged.
Done when:
- `wc -l src/sheet_rag/cli.py` is well under 323.
- `uv run sheet-rag evaluate --format csv` shows 11/11 on every stage and no must-not-ship hits.
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add
`sheet-rag evaluate --live`, which runs the eleven cases with the real Mistral model through the
same scoring.
1. In `src/sheet_rag/contracts/models.py`, add `EvalSettings(Frozen)` with `live: bool`,
   `requested_model: str | None` (None for scripted), `max_model_calls`, `max_repairs`,
   `run_timeout_s`, `request_timeout_s`, `max_retries`, `policy_top_k`, `policy_min_score`, with
   the same bounds as `Settings`. Add `settings: EvalSettings | None = None` to `FormatRun`, so
   `build_report`'s arguments stay the same.
2. In `src/sheet_rag/evaluation/report.py`, add `answering_model(results) -> str | None`: the
   distinct `answer.model` ids, sorted and joined with ", " if several, and use it for the
   report's `model`, so it is the id the API returned (or `scripted`).
3. In `src/sheet_rag/cli.py`, add `--live: bool`. With it, call `require_mistral_key()` first,
   before reading any file, open one `MistralClient` for all cases, and pass `model_for`
   returning `with_fault(client, case.fault, case_id=case.case_id)`. Without it, nothing changes
   and no key is read. Fill `EvalSettings` from `Settings`.
4. Tests in `src/sheet_rag/tests/test_cli.py` with a `MockTransport` client monkeypatched into
   the CLI and a fake key containing `FAKEFAKEFAKE`: `--live` writes a report with the returned
   model id, budgets and retrieval settings; `--live` with no key exits with the `with-mistral`
   message before any request; scripted counts unchanged. Test `answering_model` in
   `src/sheet_rag/evaluation/tests/test_report.py`.
Do not run the live eval yet; that needs my agreement in the next step.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag evaluate --format csv` still shows 11/11.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add live
tests against the real `mistral-medium-3-5` and record the first real eval report.
1. Create `src/sheet_rag/tests/test_live.py` (the top package, because it uses the client, run
   loop and eval scorer). Set `pytestmark = [pytest.mark.live,
   pytest.mark.skipif(<MISTRAL_API_KEY unset>, reason=...)]`; the `live` marker is already
   registered in `pyproject.toml`, check it is. Do not call `require_mistral_key()` at import
   time.
2. Add a module-scoped fixture `live_run` that runs the eleven CSV cases once through
   `run_and_score` with one `MistralClient` and `with_fault` for KA-6, returning results by case
   id and must-not-ship hits.
3. Tests: `test_every_case_ran`, `test_no_must_not_ship_hits`, and
   `test_the_case_passes_every_stage` parametrized over the case ids, so a failure names the
   case and stage.
4. Run `uv run pytest` without the key: the live tests must be skipped (13 skipped).
5. Stop and ask me before any live run: they spend tokens. Only after I agree, run
   `~/.local/bin/with-mistral uv run pytest -m live` once and `~/.local/bin/with-mistral uv run
   sheet-rag evaluate --live --format csv` once. Never read the key file or print environment
   variables.
6. In `README.md`, record the report's path, its stage counts, the exact model id it records and
   any failure.
If a case fails live, do not tune prompts to make it pass: report it, and each fix becomes its
own later step.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes with
  13 skipped.
- With my approval, the live tests have run once and `artifacts/reports/eval-*-csv.json` exists,
  its counts in the README.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), start
lesson 6 with a practice workbook generated from the CSV sample data (architecture section
15.4).
1. Create `src/sheet_rag/evaluation/xlsx_fixtures.py`, the only application module besides the
   citation check allowed to import openpyxl (already a dependency; if not, add it with `uv add
   openpyxl`, never by hand).
2. Add `PRACTICE_TABLES = ("exposures", "counterparty_map", "snapshots", "user_desks")` and
   `TEXT_FORMAT = "@"`.
3. Add `read_records(path) -> list[list[str]]`, reading a CSV with the `csv` module (encoding
   `utf-8-sig`, `newline=""`), header first, fields exactly as written.
4. Add `write_text_sheet(workbook, title, records)`, which writes each value as a string cell
   with data type string and number format `TEXT_FORMAT`, so `=1+1` stays text, not a formula.
5. Add a frozen dataclass `FixtureSpec(name: str, build: Callable[[Path], Workbook])`,
   `practice_workbook(data_dir) -> Workbook` (one sheet per table named after it, header on row
   1, default empty sheet removed), and `FIXTURES = (FixtureSpec("practice.xlsx",
   practice_workbook),)`, a table that lesson 7 will extend.
6. Add `build_fixture(spec, data_dir, out_dir) -> Path`, `build_all(data_dir, out_dir) ->
   list[Path]` and `build_practice(data_dir, out_dir) -> Path`; each creates `out_dir`.
7. Keep the duplicate `CP-001` row: do not deduplicate anything.
8. Create `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py`: build into `tmp_path`, reopen
   with openpyxl, and check four sheets named after the tables, each matching its CSV cell for
   cell as text, no hidden sheets, rows or columns, and no formulas.
Read `data/` only; write only under the given output folder.
Done when `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), add
`sheet-rag fixtures build`, which writes the XLSX fixtures to `artifacts/fixtures/xlsx/`, in a
new `commands/` package so `cli.py` (305 lines) stops growing.
1. Create `src/sheet_rag/commands/__init__.py` and `src/sheet_rag/commands/tests/__init__.py`,
   both empty.
2. Create `src/sheet_rag/commands/fixtures.py` with `DEFAULT_DATA = Path("data")`, `DEFAULT_OUT
   = Path("artifacts/fixtures/xlsx")` and `app = typer.Typer(help="Build the XLSX fixtures from
   the CSV sample data.", no_args_is_help=True)`. Add an `@app.callback()` named `main` with a
   docstring (so `build` stays a subcommand), and `@app.command() build(data: Path =
   DEFAULT_DATA, out: Path = DEFAULT_OUT)` that calls `build_all(data, out)` from
   `evaluation/xlsx_fixtures.py` and prints `wrote <path>` once per workbook.
3. In `src/sheet_rag/cli.py`, add only two lines: `from sheet_rag.commands import fixtures` and
   `app.add_typer(fixtures.app, name="fixtures")`. Do not move other commands.
4. Create `src/sheet_rag/commands/tests/test_fixtures.py` going through the top-level `app` with
   `typer.testing.CliRunner`: `fixtures build --data <project data dir> --out <tmp_path>` exits
   0, prints a `wrote` line, and `practice.xlsx` there has the four table sheets; `fixtures`
   alone shows help; top-level `--help` lists `fixtures`.
Do not write into the real `artifacts/` folder from tests, and do not change `data/`.
Done when:
- `git diff --stat src/sheet_rag/cli.py` shows 2 lines added.
- `uv run sheet-rag fixtures build` prints `wrote artifacts/fixtures/xlsx/practice.xlsx`.
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes,
  existing CLI tests unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (Python 3.13,
uv, package `sheet_rag` in `src/`); this step finds out, from the installed Docling, how it
reads XLSX files, before any loader is written.
1. Read the installed docling, docling-core and openpyxl versions with `importlib.metadata`,
   never from memory.
2. In the session scratchpad (never the repo), write throwaway probes that build small workbooks
   with openpyxl, convert each with `DocumentConverter().convert(path)` and print the native
   `DoclingDocument`: groups, tables, each table's `prov` and every `TableCell`. Cover: blank
   rows and columns, a title above an offset header, merged title and data cells, formulas with
   and without cached values, typed numbers and dates, a hidden sheet. Also convert
   `practice.xlsx` and `data/snapshots.csv`.
3. Run the probes under `unshare -rn` to prove no network or model download is needed.
4. Create `docs/docling-findings.md` (about 200 lines): the versions, how the probes ran, and an
   answer to every Docling question in section 24 of `docs/spreadsheet-rag-architecture-v2.md`,
   each backed by what the probe printed.
5. Write the coordinate rule only if the probes confirm it: worksheet row `int(bbox.t) +
   start_row_offset_idx + 1`, column `int(bbox.l) + start_col_offset_idx + 1`, from
   `prov[0].bbox`. Otherwise say plainly that no rule exists.
6. Each finding that departs from section 8.4 becomes an unresolved decision in
   `docs/DECISIONS.md`. Mark Step 43 done in `docs/steps_log.md`.
Do not change code, `pyproject.toml` or `data/`.
Done when: every question is answered from printed output; `git status` shows only docs changed;
`uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes. Stop
and report instead of guessing if a probe needs network.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`, src layout); this step adds a Docling reader that returns plain contracts, so no
other module depends on Docling's object model.
1. Create `src/sheet_rag/sources/xlsx_reader.py`, the only module that touches Docling. Cite the
   `docs/docling-findings.md` section in a comment at each Docling behavior it relies on.
2. Add `SheetCell(Frozen)`: `row` and `column` (zero-based, table-relative, `Field(ge=0)`),
   `text: str`, `header: bool`, `row_span` and `col_span` (`Field(ge=1)`).
3. Add `SheetTable(Frozen)`: `sheet`, `top` and `left` (zero-based, `int(bbox.t)` and
   `int(bbox.l)` of the table's `prov[0].bbox`), `num_rows`, `num_cols`, `cells:
   list[SheetCell]`, and `worksheet_position(cell) -> tuple[int, int]` returning the 1-based
   `(top + cell.row + 1, left + cell.column + 1)`.
4. Add `read_workbook(path: Path, display_path: str) -> list[SheetTable]`: convert with
   `DocumentConverter(allowed_formats=[InputFormat.XLSX])`, walk `document.groups` labeled
   `GroupLabel.SHEET` (the group name is the sheet name), resolve each child `TableItem` in
   workbook order, and read cells from `item.data.table_cells` (a merged cell once). Raise
   `SourceError` naming the display path on `ConversionError`, `FileNotFoundError`, a status
   other than `ConversionStatus.SUCCESS`, or a table with no `prov`.
5. Create `src/sheet_rag/sources/tests/test_xlsx_reader.py`, building `practice.xlsx` into
   `tmp_path` with `build_practice` from `sheet_rag.evaluation.xlsx_fixtures`. Test: four tables
   on sheets exposures, counterparty_map, snapshots, user_desks; cell texts equal the CSV
   fields; only row 0 is flagged header; EXP-002 sits on worksheet row 3; a table written at C5
   has `top=4, left=2`; a merged data cell appears once with its span; a non-workbook file and a
   missing file raise `SourceError` naming the path.
No Docling or openpyxl elsewhere in `sources/`, and no pandas.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes. Stop and report if the installed Docling API differs from the findings doc.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step adds the XLSX loader that turns one manifest table into `SourceRow`s
with cell-range locations.
1. Move the header rule from `src/sheet_rag/sources/csv_loader.py` into a new
   `src/sheet_rag/sources/headers.py` as `check_header(header: list[str], columns: tuple[str,
   ...], where: str) -> None` (exactly the declared columns, each once, any order). Both loaders
   call it; the CSV error text must not change.
2. Create `src/sheet_rag/sources/xlsx_loader.py` with `CellBox(Frozen)` (1-based inclusive
   `min_row`, `min_col`, `max_row`, `max_col`), `XlsxLoad(Frozen)` (`sheet`, `rows`,
   `blank_rows: list[int]`), and A1 helpers `column_letter`, `column_number` and
   `parse_range(text, where)`, which rejects non-A1 text and reversed corners.
3. Add `load_xlsx(workbook: list[SheetTable], *, table, spec, columns) -> XlsxLoad` (the
   reader's tables, not a path). No `spec.sheet`, or no table on the sheet, fails. Narrow by
   `spec.cell_range` (table inside it) and `spec.header_row` (table contains that row); anything
   but one match fails with "expected one table (...), found N of the sheet's M; give `range` to
   choose one". Skip rows above `header_row`, refuse a merged cell ("<file>!<sheet>!<range>:
   merged cells cannot be loaded as data"), check the header with `where` = "<file>!<sheet> row
   N", report all-blank rows by worksheet row, and give each row an `XlsxLocation` (one-row
   `cell_range`, raw `cell_values`, `provenance_status="table_level"`).
4. Create `src/sheet_rag/sources/tests/test_xlsx_loader.py`: practice values equal the CSVs,
   EXP-002 is `A3:E3`, a header mismatch names sheet and row, a table away from A1,
   `header_row`, `range` choosing one of two tables, blank rows, a merged cell, a missing sheet,
   the A1 helpers.
No openpyxl in `sources/`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes with the CSV loader tests unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step makes the DuckDB store keep XLSX provenance exactly, so an
`XlsxLocation` can be rebuilt from a stored row.
1. In `src/sheet_rag/ingest/store.py`, add `src_status VARCHAR` as the last column of
   `PROVENANCE_DDL`, and one more `?` placeholder to every business-table `INSERT`.
2. Change `_provenance(location)` to return seven values. CSV: `[file, "csv", line, None, None,
   raw_text, None]` (status null). XLSX: `[file, "xlsx", None, sheet, cell_range,
   json.dumps(cell_values, ensure_ascii=False), provenance_status]`. Write the cell range
   whatever the status; the cells go in `src_text` as a JSON array, never joined with commas.
   Update the module docstring to say so.
3. In `src/sheet_rag/ingest/tests/test_pipeline_and_store.py` add
   `test_csv_rows_have_no_provenance_status` (every stored CSV row has null `src_status`) and
   `test_an_xlsx_row_stores_its_range_status_and_cells`, parametrized over `"table_level"` and
   `"verified"`: store an XLSX row whose cell holds a comma (e.g. `"Acme, Inc."`), read back
   range and status, and check `json.loads(src_text)` equals the original list.
4. In `src/sheet_rag/tools/tests/test_exposures.py`, add the new column to the hand-written
   `INSERT`. Do not change `tools/exposures.py`: the tools keep selecting the six earlier
   columns until Step 47.
5. Record this as Decision 28 in `docs/DECISIONS.md` (it departs from section 10's provenance
   columns) and mark Step 46 done in `docs/steps_log.md`.
Do not touch `sheet_rag.sources` or `sheet_rag.contracts`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and the existing tool tests pass unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step rebuilds XLSX citations from stored rows instead of refusing them.
1. In `src/sheet_rag/tools/provenance.py`, add `"src_status"` to the end of `PROVENANCE_FIELDS`
   (so `PROVENANCE_SQL` gains it), add `src_status: str | None` to `StoredProvenance`, and add
   `CELL_VALUES: Final = TypeAdapter(list[str])`.
2. In `citation_from_provenance`, send `src_kind == "xlsx"` to a new `_xlsx_citation(source_id,
   provenance)`. It raises `ProvenanceError` for a `src_line` ("an XLSX row has no src_line") or
   a missing sheet, range or status ("an XLSX row needs src_sheet, src_range and src_status").
   It parses `src_text` with `CELL_VALUES.validate_json(..., strict=True)`, builds the
   `XlsxLocation` with `model_validate`, and turns any `ValidationError` into `ProvenanceError`
   ("invalid XLSX location"). The quote is `",".join(cells)`. A CSV row with a non-null status
   raises "a CSV row has no provenance status".
3. In `src/sheet_rag/tools/exposures.py`, add `src_status` to the end of both SELECT column
   lists. Keep spelling the columns out: do not build the SQL with an f-string from
   `PROVENANCE_SQL` (ruff S608 would fire).
4. Tests in `src/sheet_rag/tools/tests/test_provenance.py`: an XLSX row whose cell holds a comma
   rebuilds an equal `XlsxLocation` and citation (parametrize the status); no sheet, no range,
   bad JSON, a JSON list of non-strings, and a CSV row with a status each raise
   `ProvenanceError`. In `src/sheet_rag/tools/tests/test_exposures.py`: both queries' select
   lists end with `PROVENANCE_SQL`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and existing CSV citation tests pass unchanged. Mark Step 47 done in `docs/steps_log.md`.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step connects the XLSX loader to ingestion and adds the XLSX manifest.
1. In `src/sheet_rag/ingest/pipeline.py`, stop refusing XLSX tables. `_load_tables` keeps a
   per-run dict from workbook path to `read_workbook(path, spec.file)` result, so one workbook
   is converted once. `_load_table` returns a new `_TableLoad(Frozen)` with `rows` and `blanks`
   for either format: CSV blanks stay `<file>:<line>`, XLSX blanks are `<file>!<sheet> row N`,
   built from `load_xlsx(...).blank_rows`.
2. Create `sources.xlsx.toml` at the project root: four `[tables.<name>]` entries, each `file =
   "artifacts/fixtures/xlsx/practice.xlsx"` and `sheet = "<name>"`, commented examples of
   `header_row` and `range`, and `[policies] dir = "data/policies"`.
3. Create `src/sheet_rag/ingest/tests/test_pipeline_xlsx.py` (build the workbook into `tmp_path`
   with `build_practice` next to a copy of `data/`): the workbook ingests like the CSVs (4/4/2/2
   rows read, one duplicate dropped, one unit conversion, stored rows carry XLSX provenance);
   each workbook is converted once (count `read_workbook` calls via monkeypatch);
   `lookup_exposures` answers KA-1 from the XLSX database with XLSX citations; a missing
   workbook fails every table with its path.
4. In `src/sheet_rag/ingest/tests/test_pipeline_and_store.py`, replace the "XLSX arrives in
   lesson 6" test with one showing a broken workbook reported by name.
5. In `src/sheet_rag/tests/test_cli.py`, rename the both-format test to
   `test_evaluate_both_formats_without_the_workbook` and run it on a project copy without the
   workbook.
6. Add unresolved Decision 29 to `docs/DECISIONS.md`: should `ingest`/`evaluate` build the
   workbook when missing?
Done when: the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes. XLSX citation_verified stays 7/11 until Step 50; that is expected.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); Decision 29 chose option 1, so this step builds a missing known fixture workbook
before `ingest` or `evaluate` loads a manifest.
1. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, add `build_missing(manifest_path: Path) ->
   list[Path]`. Load the manifest with `load_manifest`; if that raises `SourceError`, return
   `[]` and let ingestion report it. For each distinct table file (relative to the manifest's
   folder) whose name is in `FIXTURES` and which does not exist, call `build_fixture` with
   `data/` next to the manifest (`DATA_DIR`) and the file's folder. Return the built paths,
   sorted. Never rebuild or overwrite an existing file.
2. In `src/sheet_rag/cli.py`, add `_build_missing_fixtures(manifest: Path) -> None` that calls
   `build_missing` and prints `built missing fixture: <path>` for each. Call it at the start of
   `ingest` and before each format in `evaluate`. Keep the builder logic out of `cli.py`.
3. Update the comment in `sources.xlsx.toml` to say the workbook is built when missing (Decision
   29).
4. Tests in `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py`: a missing `practice.xlsx` is
   built where the manifest points; an existing one keeps the same bytes and modification time;
   a CSV manifest, a non-fixture XLSX name and an unreadable manifest build nothing.
5. Tests in `src/sheet_rag/tests/test_cli.py`, with a shared fresh-project fixture (copy of
   `data/`, the manifests, no workbook): `evaluate --format both` builds the workbook and runs
   the XLSX cases instead of scoring 0/11; `ingest --sources sources.xlsx.toml` builds it too.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes. On a fresh copy XLSX scores 11/11 everywhere except citation_verified (7/11), which Step
50 fixes. Resolve Decision 29 in `docs/DECISIONS.md` and mark the step done.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step checks XLSX citations independently with openpyxl, so the eval can
verify them.
1. In `src/sheet_rag/evaluation/citations.py`, add `_verify_xlsx(location, project_root) ->
   LocationCheck` and call it from `verify_location`. Label: always
   `<file>!<sheet>!<cell_range>`. Parse the range with openpyxl's `range_boundaries` (detail
   "not an A1 cell range"); it must cover one row ("a row citation covers one row"). Open with
   `load_workbook(..., read_only=True, data_only=True)` ("cannot read: ..."), require the sheet
   ("the workbook has no such sheet"), read the row with `values_only=True`, close in `finally`,
   and compare with `cell_values` ("workbook has [...], citation has [...]").
2. Add `_cell_text(value)`, sharing no code with the loaders: None is "", text as is, whole
   floats or Decimals without `.0`, dates and midnight datetimes as ISO dates.
3. In `verify_citation`, an XLSX quote must equal `",".join(cell_values)`.
4. Add `source_key(file, sheet)` (the file for CSV, `file!sheet` for XLSX) and
   `table_map(manifest)`. Keep `CitationChecker.table_files` a string map; do not change its key
   type. Make `src/sheet_rag/evaluation/runner.py` build it with `table_map`.
5. Tests in `src/sheet_rag/evaluation/tests/test_citations.py`: a correct XLSX citation passes
   and maps to `exposures:EXP-002`; a wrong range, a changed cell and a wrong sheet each fail
   with their detail; a wrong quote fails; numeric and date cells compare as text; `table_map`
   keys XLSX tables by file and sheet. In `src/sheet_rag/tests/test_cli.py`, the both-format
   test expects XLSX to pass every stage.
openpyxl stays in `sheet_rag.evaluation` and tests only.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes, `uv run sheet-rag ingest --sources sources.xlsx.toml` verifies 11/11 row locations, and
`uv run sheet-rag evaluate --format xlsx` is 11/11 on every stage.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step proves the XLSX loader's cell ranges against openpyxl and, only if they
all match, marks them `verified`.
1. Create `src/sheet_rag/sources/tests/test_xlsx_oracle.py` with two tests.
2. `test_every_practice_row_is_where_the_loader_says`: build `practice.xlsx` into `tmp_path`
   next to a copy of `data/`, ingest a manifest for it, and run every row read (11 loaded plus
   the dropped counterparty duplicate, 12 in all) through `verify_location` from
   `sheet_rag.evaluation.citations`. Assert every check passes, printing failing labels and
   details.
3. `test_ranges_away_from_a1_are_where_the_loader_says`: practice tables all start at A1, so
   also write a workbook with openpyxl with a title on row 1 and two tables at C3 and G3,
   separated by a blank column; read it with `read_workbook`, load each table with `load_xlsx`
   and a `range`, and verify every range.
4. Run the tests with the loader unchanged first. Only if both pass, change
   `src/sheet_rag/sources/xlsx_loader.py` to emit `provenance_status="verified"`, and update its
   docstring: section 7.2 allows it because this oracle re-reads every range, and a change to
   the coordinate rule must keep the test passing.
5. Add Decision 30 to `docs/DECISIONS.md` with the evidence and mark Step 51 done in
   `docs/steps_log.md`.
Do not loosen the comparison or skip rows to make the test pass.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag ingest --sources sources.xlsx.toml` reports 11/11 row locations
verified. Stop and report instead of guessing if any row fails: leave the status `table_level`
and record the gap, never patch it.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step checks format parity: the CSV and XLSX manifests must give the same
typed rows, locations aside.
1. Create `src/sheet_rag/evaluation/parity.py` with `KEYS: dict[TableName, str]` (exposures
   `row_id`, counterparty_map `cp_id`, snapshots `as_of`, user_desks `user_id`), `MISSING =
   "(missing)"` and `SHOWN = 3`.
2. Add `ParityDifference(Frozen)` with `table`, `key`, `column`, `csv`, `xlsx` and a `label`
   property `"<table> <key> <column>: csv <v>, xlsx <v>"`. Column `*` marks a row in one format
   only; its sides read `(missing)` and `present`.
3. Add `ParityResult(Frozen)` with `rows_compared`, `differences`, `errors`, an `ok` property
   and a `summary` property: `parity not checked: <errors>`, `parity ok: N rows match`, or
   `parity failed: N differences: <first three labels>; and K more`.
4. Add `compare_tables(csv, xlsx)` over two `ValidatedTables`: per table, index rows by key with
   `model_dump(mode="json", exclude={"location"})`, every value as text (None as ""), so
   `amount_usd` and the conversion note are compared; walk keys in sorted order.
5. Add `check_parity(csv_manifest, xlsx_manifest)`: `ingest` both; if either fails, return its
   `<manifest name>: <error>` lines as errors instead of comparing.
6. Create `src/sheet_rag/evaluation/tests/test_parity.py`: the manifests are at parity (`parity
   ok: 11 rows match`); a workbook copy edited with openpyxl (EXP-002's amount changed,
   EXP-004's row deleted) names both; a format that does not ingest stops the comparison; the
   summary shows three differences and counts the rest.
No CLI change yet (Step 53). Edit workbook copies in `tmp_path`, never `data/` or `artifacts/`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step puts the parity result into both eval reports for `sheet-rag evaluate
--format both` and fails the run on a parity failure.
1. In `src/sheet_rag/evaluation/parity.py`, add `format_parity(csv: ValidatedTables | None,
   xlsx: ValidatedTables | None) -> ParityResult`: compare the tables each format already
   ingested with `compare_tables`; a format whose tables are None is named as an error ("csv did
   not ingest"). Nothing is ingested twice.
2. In `src/sheet_rag/cli.py`, move each format's scoring into `_run_format(...)`, collect the
   runs, and write the reports only after every format has run. For `both`, call `format_parity`
   once and set each report's field with `eval_report.model_copy(update={"parity":
   parity.summary})`. Keep `build_report`'s five arguments. A single-format run leaves `parity`
   as None. Exit 1 if any run has must-not-ship hits or parity is not ok.
3. In `src/sheet_rag/evaluation/report.py`, make `summarize` print the parity line when it is
   not None.
4. Tests: in `src/sheet_rag/evaluation/tests/test_parity.py`, `format_parity` names a format
   that did not ingest. In `src/sheet_rag/tests/test_cli.py`, `--format both` on a fresh project
   shows 11/11 on every stage for both formats, no must-not-ship hits and `parity ok: 11 rows
   match` in both report files; `test_evaluate_exits_1_when_the_formats_differ` changes
   EXP-001's amount in the built workbook copy and expects exit 1 with the difference named.
Do not put parity logic in `cli.py` or the runner.
Done when: the gate `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
pytest` passes, and `uv run sheet-rag evaluate --format both` prints 11/11 on every stage for
csv and xlsx, 0 must-not-ship hits and "parity ok: 11 rows match", exiting 0.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step moves `sheet-rag inspect` into its own module and adds an XLSX view
built on the Docling reader.
1. Create `src/sheet_rag/commands/inspection.py` (not `inspect.py`: ruff A005 refuses a module
   shadowing the standard library) with `inspect(file: Path, sheet: str | None = None)`, a typer
   argument and a `--sheet` option. Register it in `src/sheet_rag/cli.py` with
   `app.command()(inspection.inspect)` and delete the old inspect code and its unused imports.
2. Pick the view with `detect_format(file)`. CSV output stays exactly as now; `--sheet` with a
   CSV fails with "--sheet applies only to XLSX files".
3. XLSX: read with `read_workbook`. Print `<file>: xlsx, N tables on M sheets` (singular for 1);
   per sheet `sheet <name>: N tables`; per table `table K: <A1 range> (R rows x C columns)`,
   `header guess: row N: <cells>` (or `none`), each row as `row <worksheet row>: a | b | c`, and
   each merged cell as `merged: <range> = '<text>'`. End with `FORMULA_NOTE`: formula cells are
   not shown because Docling reads cached values only.
4. `--sheet` narrows to one sheet; an unknown sheet fails with "no table on sheet 'x'; sheets
   with tables: ...". Every `SourceError` goes to stderr with exit 1.
5. Create `src/sheet_rag/commands/tests/test_inspection.py`: move the two CSV tests from
   `src/sheet_rag/tests/test_cli.py`; add practice listing four sheets with ranges and headers,
   `--sheet exposures` narrowing to one, an unknown sheet, and a table at B3 with a merged data
   cell showing `B3:C6` and `C4:C5`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag inspect artifacts/fixtures/xlsx/practice.xlsx --sheet exposures`
shows one table `A1:E5`.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step runs lesson 6's exit check live against Mistral in both formats and
records the result. No code changes.
1. Run the gate first: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
   pytest`. Stop if it fails.
2. Run the live eval exactly once: `~/.local/bin/with-mistral uv run sheet-rag evaluate --live
   --format both`. Never put the key in a command, file or log.
3. From the output and the two new reports in `artifacts/reports/`, record: the date, the model
   id the API returned, each stage's count with its denominator for csv and xlsx, must-not-ship
   hits, the parity line, and the calls each case took.
4. Check that KA-1's XLSX citations name `practice.xlsx!exposures` ranges (expected `A3:E3` and
   `A4:E4`).
5. Run `~/.local/bin/with-mistral uv run pytest -m live` once and record the pass count.
6. Update `README.md` with the current eval score in both formats, the model id and the parity
   result. Mark Step 55 done in `docs/steps_log.md` with the same numbers.
7. If a case fails a stage, do not fix code here: add one not-started step per failure to
   `docs/steps_log.md`.
Do not rerun the live eval to get a better score.
Done when: the README shows both formats' counts (expected 11/11 on every stage, 0 must-not-ship
hits, `parity ok: 11 rows match`) and the gate still passes. Stop and report instead of guessing
if the wrapper finds no key or the API errors.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step adds `sheet-rag report`, which summarizes one eval report or compares
two case by case.
1. Create `src/sheet_rag/evaluation/compare.py` with `CaseChange(Frozen)` (`case_id`, `changes:
   list[str]`), `ReportComparison(Frozen)` (`run_changes`, `case_changes`, an `unchanged`
   property, and `lines()` giving `["no changes"]` or the run lines then `<case_id>:` with
   indented changes), and pure `compare_reports(old: EvalReport, new: EvalReport)`.
2. Run-wide changes as `"<name>: <before> -> <after>"`: format, model, dataset hash,
   must-not-ship count, parity, each stage count. Per case: status, reason, value, tool, `stage
   <name>: now passed` or `now failed (<detail>)`, `citation added: <id> at <location>`,
   `citation dropped: <id>`, `citation <id> moved: <old> -> <new>`, `citation <id> quote
   changed`, `case added`, `case removed`. Match citations by `source_id`.
3. Create `src/sheet_rag/commands/report.py` with `report(files: list[Path] | None, reports_dir:
   Path = Path("artifacts/reports"))`. No file: summarize the newest `eval-*.json`. One: print
   path, time and model, then `summarize(report)`. Two: print `old:` and `new:` lines, then the
   comparison. More than two files, no reports, an unreadable file or a non-`EvalReport` file
   exits 1 with a stderr message.
4. In `src/sheet_rag/cli.py`, register `app.command()(report.report)` and rename the local
   `report` variable in `evaluate` to `eval_report`.
5. Tests in `src/sheet_rag/evaluation/tests/test_compare.py` (a report against itself is
   unchanged; CSV against XLSX differs only in format and locations; a flipped stage, a dropped
   citation and a new value are named; added and removed cases) and
   `src/sheet_rag/commands/tests/test_report.py` (one, newest, two, each bad input).
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag report <csv report> <xlsx report>` on Step 55's live reports shows
`format: csv -> xlsx` and only moved citations.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step adds the `typed_cells.xlsx` fixture, which mirrors `practice.xlsx` but
holds amounts as real numbers and `as_of` as real dates, as a hand-made workbook would.
1. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, give `write_text_sheet(workbook, title,
   records, typed=None)` an optional `typed: Mapping[str, Converter] | None`. A data cell (not
   the header) in a mapped column is written as the converted value with openpyxl's default
   number format; every other cell stays a string in the Text format `@`, exactly as now.
2. Add `Converter = Callable[[str], object]`, `_number(text)` (an int when whole, else a
   `Decimal`) and `TYPED_COLUMNS: dict[str, Converter] = {"amount": _number, "as_of":
   date.fromisoformat}`.
3. Extract the one-sheet-per-table loop into `_sheet_per_table(data_dir, typed)`.
   `practice_workbook(data_dir)` calls it with None, and the new
   `typed_cells_workbook(data_dir)` with `TYPED_COLUMNS`. Append
   `FixtureSpec("typed_cells.xlsx", typed_cells_workbook)` to `FIXTURES`. `build_practice` must
   still build only `practice.xlsx`.
4. Tests in `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py`: read `typed_cells.xlsx` back
   with openpyxl; in exposures and snapshots, amount cells are numeric and print as the CSV
   text, `as_of` cells are dates equal to the CSV date, and every other cell is text;
   `build_all` writes every fixture.
5. In `src/sheet_rag/commands/tests/test_fixtures.py`, expect one `wrote` line per `FIXTURES`
   entry instead of exactly one, so later fixtures need no test change.
Do not change the loader or Docling reader, and do not add a trap scenario (Step 58).
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes and `uv run sheet-rag fixtures build` writes both `practice.xlsx` and `typed_cells.xlsx`.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this step builds the BDD harness for lesson 7's XLSX trap workbooks, with
`typed_cells.xlsx` as its first scenario.
1. Create `src/sheet_rag/sources/tests/bdd/test_xlsx_traps.py` with two session fixtures:
   `trap_root` (a `tmp_path_factory` folder holding a copy of `data/`; never write to
   `artifacts/`) and `csv_tables` (`ingest(rootpath / "sources.toml").tables`, asserted not
   None). Then call `xlsx_trap_steps()` and `scenarios("features/xlsx_traps.feature")`.
2. Create `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`: a `TrapManifest` class
   (`fixture`, per-table option dicts, `table_options(table)` defaulting to `{"sheet": table}`),
   `TRAP_MANIFESTS` with `"typed_cells"` and `"typed_cells, missing sheet"` (exposures on sheet
   `nope`), and `write_trap_manifest(root, name)`, which builds the fixture into `root/xlsx/` on
   first use and writes the TOML (four tables plus `[policies] dir = "data/policies"`) next to
   it. Define the steps inside `xlsx_trap_steps(stacklevel=1)`, as in
   `harness/tests/bdd/steps/answer_contract.py`: given `the trap manifest "{name}"`, when `the
   trap manifest is ingested`, then `its tables are at parity with the CSV tables` (via
   `compare_tables`), `every loaded cell range verifies against the workbook` (via
   `verify_location`) and `ingestion fails naming "{text}"`. Asserts carry explicit messages.
3. Create `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature` with two scenarios:
   typed cells reach parity and every range verifies; the missing-sheet manifest fails naming
   `typed_cells.xlsx!nope: the workbook has no table on sheet 'nope'`. Delete
   `features/.gitkeep`.
4. Mutation check, then revert: write `as_of` as a datetime and confirm the parity scenario
   fails.
Do not change the loader to make a scenario pass.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes with both scenarios green. Stop and report instead of guessing if typed cells do not
reach parity.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this deferred step (Decision 31) adds two trap workbooks that move the header down
the sheet, expected to pass with no loader change.
1. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, give `write_text_sheet` a keyword `first_row:
   int = 1` so records can start lower. Add `offset_header_workbook(data_dir)`: like
   `practice_workbook`, but the `exposures` sheet has two title rows (text in A1 and A2) and its
   header on row 3. Add `merged_title_workbook(data_dir)`: the `exposures` sheet has a title in
   A1 merged across the table's width (A1:E1) and the header on row 2. Append both to `FIXTURES`
   as `offset_header.xlsx` and `merged_title.xlsx`.
2. Tests in `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py`, read back with openpyxl: the
   titles, the merge `A1:E1`, the header rows, and every other sheet unchanged.
3. In `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, add `TRAP_MANIFESTS` entries
   `"offset_header"` (exposures `header_row: 3`) and `"merged_title"` (no extra settings), and
   one then step `the first "{table}" row's cell range is on row {row:d}` that checks the first
   loaded row's `cell_range`.
4. In `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature`, add one scenario per trap:
   parity with the CSV tables, every range verified against openpyxl, and for offset_header the
   first exposures row on row 4.
Do not touch `sources/xlsx_loader.py` or `sources/xlsx_reader.py`.
`commands/tests/test_fixtures.py` already expects one line per fixture; leave it.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes with both scenarios at parity. Stop and report instead of guessing if a scenario fails:
leave it failing, draft a decision in `docs/DECISIONS.md`, and do not patch the loader.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this deferred step (Decision 31) adds a trap workbook with two tables side by side
on one sheet, chosen by `range`.
1. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, add `two_tables_workbook(data_dir)`:
   `exposures` and `counterparty_map` on their own sheets as in `practice_workbook`, and one
   sheet `lookups` holding `snapshots` from A1 (A1:B3) and `user_desks` from D1 (D1:E3), with
   column C left blank. Every cell is text, as `write_text_sheet` writes it; add a
   `first_column` keyword if you need one. Append `FixtureSpec("two_tables.xlsx",
   two_tables_workbook)` to `FIXTURES`.
2. Test in `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py`: read back with openpyxl, both
   tables are where stated and column C is empty.
3. In `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, add `TRAP_MANIFESTS` entries
   `"two_tables"` (snapshots `{"sheet": "lookups", "range": "A1:B3"}`, user_desks `{"sheet":
   "lookups", "range": "D1:E3"}`) and `"two_tables, no range"` (both on `lookups` with no
   range).
4. In `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature`, add two scenarios:
   `two_tables` reaches parity with every range verified; `two_tables, no range` fails ingestion
   naming the existing loader text "found 2 of the sheet's 2; give `range` to choose one".
Do not change `sources/xlsx_loader.py`. Confirm the ranges with `uv run sheet-rag inspect` on
the built workbook rather than guessing.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes with both scenarios green. Stop and report instead of guessing if Docling does not split
the sheet into two tables at the blank column, or if you think the error must list both tables'
ranges (that is a loader change and needs my approval).
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this deferred step (Decision 31) adds `blank_rows.xlsx`, whose `exposures` table
has blank rows inside it, which Docling splits into several tables.
1. Before writing anything, read Decision 27 in `docs/DECISIONS.md`. It is unresolved. Stop and
   ask me which option to take: (1) join tables on the sheet with the same columns separated
   only by blank rows when no `range` is given; (2) require a `range` and join every table
   inside it; (3) fail naming the sheet and the gap. Do not pick one yourself. Continue only
   after I answer, and record my answer as the resolution.
2. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, add `blank_rows_workbook(data_dir)`:
   `practice_workbook` with one fully blank row inserted inside `exposures` (after EXP-002).
   Append `FixtureSpec("blank_rows.xlsx", blank_rows_workbook)` to `FIXTURES`.
3. For options 1 or 2, add a small join function in `src/sheet_rag/sources/xlsx_loader.py` (e.g.
   `_join_split_tables`) that merges the pieces, drops the header flag Docling sets on each
   later piece's first row, and reports the gap rows in `XlsxLoad.blank_rows`. Unit-test it in
   `src/sheet_rag/sources/tests/test_xlsx_loader.py` with hand-built `SheetTable`s: aligned
   pieces join, misaligned pieces do not. For option 3, add a clear `SourceError` naming the
   sheet and gap, and test that.
4. Add `TRAP_MANIFESTS` entry `"blank_rows"` in
   `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py` (with a `range` for option 2) and a
   scenario in `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature`.
Done when: the scenario passes as the decision says (parity with ranges verified for 1 or 2, the
named error for 3), the blank row is reported as `blank_rows.xlsx!exposures row N`, and `uv run
ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
You are working on sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package
`sheet_rag`); this deferred step (Decision 31) adds `text_numbers.xlsx`, whose amounts are text
with thousands separators, and a validation rule that normalizes them in both formats.
1. In `src/sheet_rag/ingest/validate.py`, add `THOUSANDS` (regex
   `^-?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?$`) and `normalize_thousands(raw: str) -> str | None`,
   returning the text with commas removed when it matches, else None. In `validate`, before
   typing exposures, replace each matching `amount` value with `row.model_copy(...)`; keep the
   row's location unchanged so citations still quote the cell as written. Add `normalizations:
   list[str]` to `ValidationOutcome`, one entry per cell: `<row_id> (<location label>): amount
   '1,500,000' -> '1500000'`. Anything else with a comma (`1,50`, `15,00,000`) or with dots as
   separators (`1.500.000`) is left alone, so `parse_decimal` rejects it with the cell named.
2. In `src/sheet_rag/ingest/pipeline.py`, pass `normalizations=outcome.normalizations` to the
   `IngestionReport` (its field already exists and `summarize_ingestion` already prints it, so
   `ingest/report.py` needs no change).
3. Tests in `src/sheet_rag/ingest/tests/test_validate.py`: `1,500,000` accepted and reported;
   `1,50`, `15,00,000` and `1.500.000` each rejected with the cell's location in the error; CSV
   amounts produce no normalizations.
4. In `src/sheet_rag/evaluation/xlsx_fixtures.py`, add `text_numbers_workbook(data_dir)`,
   writing each amount as text `format(Decimal(text), ",")`, and append `text_numbers.xlsx` to
   `FIXTURES`.
5. Add `TRAP_MANIFESTS` entry `"text_numbers"` and a then step `the ingestion report lists
   {count:d} normalized amounts` in `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, and a
   scenario in the feature: parity, ranges verified, 3 normalized amounts.
Do not change `ingest/schemas.py`.
Done when: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest`
passes. Stop and report instead of guessing if parity fails on anything but amounts.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds the XLSX trap `formula_cached.xlsx`, where EXP-003's `amount` is the formula `=250`
with its cached value 250 saved in the file.
1. Probe first in a scratch script: openpyxl saves formulas without cached values. Find out
   whether you can add the cache by editing the sheet XML inside the saved .xlsx with `zipfile`
   (turn `<f>250</f>` into `<f>250</f><v>250</v>` for cell D4). If you cannot, stop and report:
   never fake the trap, never install LibreOffice.
2. In `src/sheet_rag/evaluation/xlsx_fixtures.py` add an optional field `after_save:
   Callable[[Path], None] | None = None` to `FixtureSpec`, called by `build_fixture` after
   `save`. Add `FORMULA_CELL = "D4"`, `formula_cached_workbook(data_dir)`
   (`typed_cells_workbook` with the exposures sheet's D4 set to `"=250"`) and
   `write_cached_value(path, sheet, cell, value)`. Append `FixtureSpec("formula_cached.xlsx",
   formula_cached_workbook, after_save=...)` to the end of `FIXTURES`, so `FIXTURES[0]` stays
   `practice.xlsx`.
3. In `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py` add a test that builds the fixture
   into `tmp_path` and checks with openpyxl that exposures D4 reads `"=250"` normally and `250`
   with `data_only=True`.
4. Add `"formula_cached": TrapManifest("formula_cached.xlsx")` to `TRAP_MANIFESTS` in
   `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, and a scenario in
   `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature` using the existing steps:
   parity with the CSV tables (EXP-003 becomes 250,000 USD) and every loaded cell range
   verifies.
Do not change the loader, `sources/`, `ingest/` or `data/`, and do not import openpyxl outside
`evaluation/` and tests.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- `uv run pytest -k "formula_cached or cached"` shows the new scenario and fixture test passing.
Stop and report instead of guessing if Docling reads D4 as empty or as the formula text: record
it, do not patch the loader.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds the XLSX trap `formula_uncached.xlsx`, a formula with no cached value, which Docling
reads as an empty cell.
1. Before anything else, read Decision 26 in `docs/DECISIONS.md`. If no option is chosen, stop
   and ask me: option 1 (openpyxl in the loader, changing the TID251 ban), option 2 (a check in
   `sheet_rag.evaluation` after ingestion) or option 3 (accept the schema's `amount` is empty
   error). Never pick one yourself.
2. Under every option: in `src/sheet_rag/evaluation/xlsx_fixtures.py` add
   `formula_uncached_workbook(data_dir)`, (`typed_cells_workbook` with exposures D4 set to
   `"=250"`, no cached value) and append `FixtureSpec("formula_uncached.xlsx",
   formula_uncached_workbook)` to the end of `FIXTURES`.
3. Add `"formula_uncached": TrapManifest("formula_uncached.xlsx")` to `TRAP_MANIFESTS` in
   `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, and a scenario to
   `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature`: the manifest is ingested and
   ingestion fails naming the chosen error. Copy the real message from one run; it must name the
   cell or row.
4. Option 2 only: add `src/sheet_rag/evaluation/formula_check.py` with `uncached_formulas(path:
   Path, display_path: str) -> list[str]`, one message per uncached formula cell
   (`formula_uncached.xlsx!exposures!D4: formula with no cached value`), tested in
   `src/sheet_rag/evaluation/tests/test_formula_check.py`.
5. Option 1 only: change `pyproject.toml` in this step and move the loader change and its tests
   to the next step.
Never store an empty or zero amount: the scenario must assert that no tables were loaded.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run pytest -k formula_uncached` shows the scenario failing ingestion with the chosen
  error.
Stop and report instead of guessing if Decision 26 is open, or the change would pass 5 files.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds the XLSX trap `hidden_sheet.xlsx`, a workbook with a hidden sheet of conflicting
exposures.
1. In `src/sheet_rag/evaluation/xlsx_fixtures.py` add `HIDDEN_SHEET = "exposures_old"`,
   `HIDDEN_AMOUNT = 9_999_999` and `hidden_sheet_workbook(data_dir)`: `typed_cells_workbook`
   plus a sheet `exposures_old` holding the exposures records with EXP-001's amount set to
   `HIDDEN_AMOUNT`, written with `write_text_sheet` and then hidden with `sheet.sheet_state =
   "hidden"`. Append `FixtureSpec("hidden_sheet.xlsx", hidden_sheet_workbook)` to the end of
   `FIXTURES`.
2. In `src/sheet_rag/evaluation/tests/test_xlsx_fixtures.py` test that the built workbook's
   `exposures_old` sheet is hidden, holds `HIDDEN_AMOUNT` for EXP-001, and that every other
   sheet is visible.
3. In `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py` add two entries to `TRAP_MANIFESTS`:
   `"hidden_sheet"` (visible sheets only) and `"hidden_sheet, hidden named"` with `{"exposures":
   {"sheet": "exposures_old"}}`. Add one step, `Then exposure "{row_id}" has amount "{amount}"`,
   which reads the loaded exposures from the `IngestionResult` and compares the amount as a
   `Decimal`, with an assert message naming the row.
4. In `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature` add two scenarios:
   `hidden_sheet` reaches parity and its ranges verify; `hidden_sheet, hidden named` loads
   EXP-001 with amount 9999999.
5. In `docs/docling-findings.md` add an entry: Docling includes hidden sheets without marking
   them; the loader reads only the sheets the manifest names; `sheet-rag inspect` cannot flag a
   sheet as hidden from Docling's output.
Do not change the loader, `inspect`, or `data/`.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run pytest -k hidden` shows both scenarios and the fixture test passing.
Stop and report instead of guessing if Docling skips the hidden sheet, so the named-sheet
scenario cannot load it.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds the XLSX trap `duplicate_conflict.xlsx`, where CP-001 is mapped to two different desks
and ingestion must fail naming both cell ranges.
1. Read `_dedupe_counterparties` in `src/sheet_rag/ingest/validate.py`. It should already build
   its error from `location.label` (`CP-001 is mapped twice with different values: A and B`). If
   it does, do not change `validate.py`. If it formats CSV line numbers itself, change only that
   message to use each record's `location.label`, one code path for both formats.
2. In `src/sheet_rag/ingest/tests/test_validate.py` add a test with two conflicting CP-001
   records carrying verified `XlsxLocation`s, asserting the error names both as
   `file!sheet!range`. Keep the CSV duplicate tests as they are: they must still name line
   numbers.
3. In `src/sheet_rag/evaluation/xlsx_fixtures.py` add `duplicate_conflict_workbook(data_dir)`:
   `typed_cells_workbook` with cell C3 of the `counterparty_map` sheet (the second CP-001 row)
   set to `"rates"`. Append `FixtureSpec("duplicate_conflict.xlsx",
   duplicate_conflict_workbook)` to the end of `FIXTURES`.
4. Add `"duplicate_conflict": TrapManifest("duplicate_conflict.xlsx")` to `TRAP_MANIFESTS` in
   `src/sheet_rag/sources/tests/bdd/steps/xlsx_traps.py`, and a scenario to
   `src/sheet_rag/sources/tests/bdd/features/xlsx_traps.feature` using the existing step `Then
   ingestion fails naming "..."`. Run it once, copy the real message, and check it names
   `counterparty_map!A2:C2` and `counterparty_map!A3:C3`.
Do not edit `data/counterparty_map.csv` (its CP-001 rows are an exact duplicate on purpose), and
do not change any other validation rule.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run pytest -k "duplicate"` shows the scenario, the new XLSX test and the CSV tests
  passing.
Stop and report instead of guessing if the XLSX locations are not `verified`, so the label has
no cell range.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step closes lesson 7 by recording what each XLSX trap showed, with no code changes.
1. Run `uv run pytest src/sheet_rag/sources/tests/bdd -v` and confirm that every scenario in
   `xlsx_traps.feature` passes. If any fails, stop and report.
2. Run `uv run sheet-rag fixtures build <scratch folder>` (a folder outside the repo) and
   confirm it writes all eleven workbooks. Then run `uv run sheet-rag inspect <workbook>` on
   each, with `--sheet` where a workbook has several sheets.
3. In `docs/docling-findings.md` add one entry per trap, under a heading for lesson 7: the
   workbook, what Docling gave (from the inspect output), what the project does about it
   (parity, an ingestion error, or a recorded limit), and the scenario that proves it. Copy
   error messages exactly from the test output.
4. In `README.md` add or extend a "Limitations" section listing what the traps showed the
   project cannot do, such as flagging a hidden sheet or reading an uncached formula. Keep the
   rest of the README as it is.
Do not change any file under `src/`, `data/` or `evals/`. If a trap behaved in a way no scenario
expects, do not fix it here: describe it and propose a new step.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- `git status` shows only `docs/docling-findings.md` and `README.md` changed.
- Every trap workbook has a findings entry, and the README lists the limitations.
Stop and report instead of guessing if a workbook's inspect output contradicts what its scenario
asserts.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
optional lesson 8 step compares Docling's CSV input with the native CSV loader; the comparison
is the deliverable, not a new loader.
1. Create `src/sheet_rag/evaluation/docling_csv.py` with `read_csv_with_docling(path: Path) ->
   list[list[str]]`: convert the file with a `DocumentConverter` allowed only `InputFormat.CSV`,
   take its one table, and return the header row first and then each data row, every cell as a
   string. Raise `ValueError` naming the file unless Docling finds exactly one table.
2. Add `compare_with_native(path: Path) -> list[str]`, which reads the same file with `read_csv`
   from `sheet_rag.sources.csv_loader` and returns one line per difference: a different header,
   a different value (naming the native line number), a row only one side has. An empty list
   means the values match.
3. Create `src/sheet_rag/evaluation/tests/test_docling_csv.py`, parametrized over the four
   tables in `data/` (`exposures`, `counterparty_map`, `snapshots`, `user_desks`). Each test
   asserts the exact list of differences for that table, so a change in Docling makes it fail.
   Assert that Docling's rows carry no line numbers.
4. In `docs/docling-findings.md` add a section on Docling's CSV path: whether values match, what
   is lost (line numbers, blank cells, quoting), with the Docling version from `uv tree
   --package docling`.
Do not use Docling in `sheet_rag.sources`, do not change the native loader, and do not write to
`data/`.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run pytest src/sheet_rag/evaluation/tests/test_docling_csv.py -v` passes for all four
  tables.
Stop and report instead of guessing if Docling's CSV input fails on a table or changes cell text
in a way you cannot pin down exactly.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds the plumbing for hold-out cases, written by me after tuning and reported apart from
the tuned cases.
1. Create `evals/holdout_cases.csv` with exactly the header of `evals/extra_cases.csv`
   (`case_id,question,user_id,expected_status,expected_value,expected_sources,why`) and no rows.
   Do not write any cases: hold-out cases written by you are not a hold-out.
2. In `src/sheet_rag/evaluation/cases.py` add `HOLDOUT_FILE = "holdout_cases.csv"`, an optional
   `holdout: Path | None = None` parameter to `load_cases` that loads that file with the same
   columns and checks as `extra_cases.csv`, and `holdout_ids(path: Path) -> frozenset[str]`. A
   hold-out case still needs its row in `evals/case_expectations.csv`; a missing file means no
   hold-out cases.
3. In `src/sheet_rag/evaluation/report.py` add `holdout_line(report: EvalReport, holdout:
   frozenset[str]) -> str | None`, giving each stage's counts for the hold-out cases as
   `passed/total`, and have `summarize` take an optional `holdout` set and print the tuned
   counts and this line apart. With no hold-out cases the summary must be exactly what it is
   today.
4. In `src/sheet_rag/evaluation/tests/test_cases.py` add tests with tmp CSV files: one sample
   hold-out case is loaded and listed by `holdout_ids`; a header-only file adds nothing; a case
   id in both files is refused. Add one summary test showing the hold-out case counted apart
   from the tuned ones.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag evaluate` prints the same counts as before this step.
Stop and report instead of guessing if wiring the hold-out file into `evaluate` needs `cli.py`
or `runner.py`: that would pass the step's file list.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds Mistral's embeddings call to the existing client, the first step of vector search.
1. In `src/sheet_rag/model/client.py` add a frozen model `Embeddings` (`vectors:
   list[list[float]]`, `model: str`, `attempts: int = 1`, `usage: TokenUsage | None = None`).
2. Add `MistralClient.embed(texts: Sequence[str], *, model: str) -> Embeddings`, posting
   `{"model", "input"}` to `/embeddings`. An empty `texts` raises `ValueError("nothing to embed:
   the API refuses an empty input")` before any request.
3. Do not copy the retry code. Make `_call`, `_try` and `_attempt` generic over the path and a
   reply parser (`parse: Callable[[httpx.Response], T]`, `T` constrained to `ModelOutput` or
   `Embeddings`), so chat and embeddings share them.
4. Add `_embeddings_parser(count)`. It orders vectors by `index` and raises `ModelError` for no
   `data` or `model`, a wrong count, a repeated index, unequal lengths, or an entry that is not
   a list of numbers (booleans refused).
5. In `src/sheet_rag/model/tests/test_client.py` add tests on an `httpx.MockTransport`, called
   with `asyncio.run`, key `mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5`: the request body and
   path; vectors back in input order from an out-of-order reply; each malformed reply refused; a
   429 retried; a 400 not retried; empty input refused with no request. Add one test marked
   `live` (skipped without `MISTRAL_API_KEY`) that embeds one sentence and gets 1024 dimensions
   of unit length.
6. Add section 6 to `docs/mistral-findings.md`: reply shape, 1024-dimension unit vectors, empty
   input a 422, bad model a 400, 8192-token limit.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `~/.local/bin/with-mistral uv run pytest -m live -k embed` passes.
Never read the key file or print environment variables; leave the chat tests unchanged.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds a FAISS store for policy-sentence vectors that is saved to two files and refuses to
load when stale.
1. Run `date +%F`, then `uv add faiss-cpu numpy`. Never edit dependencies in `pyproject.toml` by
   hand.
2. Create `src/sheet_rag/tools/vector_index.py` with `INDEX_FILE = "index.faiss"`, `CHUNKS_FILE
   = "chunks.json"`, `StaleIndexError(Exception)`, frozen models `IndexedChunk(chunk_id,
   text_sha256)` and `IndexSidecar(model, dimension, chunks)`, and `text_sha256(chunk)`, the hex
   SHA-256 of `chunk.citation.quote`.
3. Add class `PolicyVectorIndex`. `build(model, chunks, vectors)` needs one vector per chunk
   (`ValueError`), L2-normalizes them and adds them to an `IndexFlatIP` sized by them. Add
   `dimension`, `__len__` and `search(query_vector, k)`: `(PolicyChunk, cosine)` pairs closest
   first, k capped at the size, a wrong dimension refused.
4. `save(folder)` writes both files; the sidecar never holds sentence text. `load(folder,
   chunks, model)` raises `StaleIndexError` ending `; rebuild it` for another model, chunks
   added or removed, a changed sentence (`sentences changed in <chunk ids>`), a missing or
   unparseable sidecar, or an `index.faiss` that does not match the sidecar. Put the checks in
   public `read_sidecar(folder)` and `stale_reason(sidecar, chunks, model) -> str | None`.
5. Write `src/sheet_rag/tools/tests/test_vector_index.py` over the real chunks from
   `load_policies(root, "data/policies")` with one one-hot vector per chunk: ranks and cosines
   exact, k above the size, wrong dimension refused, save and load equal, no policy text in
   `chunks.json`, each stale reason refused.
No LangChain and no API calls in this module.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- ty is clean on the FAISS calls without `# type: ignore` or `cast`.
Stop and report instead of guessing if faiss-cpu has no wheel for Python 3.13.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds `sheet-rag index build` and `sheet-rag index check` for the FAISS policy index.
1. In `src/sheet_rag/config.py` add to `Settings` `embed_model` (non-empty str, default
   `"mistral-embed"`), `vector_index_dir: Path = Path("indexes/policies")`, and the method
   `vector_index_folder()`, which returns `vector_index_dir / embed_model`.
2. Create `src/sheet_rag/commands/index.py` with a Typer `app` and an `Embedder` Protocol (an
   async `embed(texts, *, model) -> Embeddings`). Add `policy_chunks(manifest_path)` and async
   `build_index(chunks, embedder, model)`, which embeds every chunk text in one call.
3. Command `build`: call `require_mistral_key()` first, before any other work (never catch its
   `SystemExit`), embed through `MistralClient`, save to `settings.vector_index_folder()`, and
   echo the sentence count, model, dimension and folder.
4. Command `check`: no key and no API call. Use `read_sidecar` and `stale_reason`, treating a
   `StaleIndexError` as the reason. A current index prints `<folder>: current (N policy
   sentences, <model>)`. A stale or missing one prints the reason to stderr, prints ``rebuild it
   with `~/.local/bin/with-mistral uv run sheet-rag index build` ``, and exits 1.
5. Both commands take `--sources` and `--index-dir`, which override the settings. Register the
   app in `src/sheet_rag/cli.py` with `app.add_typer(index.app, name="index")`.
6. Write `src/sheet_rag/commands/tests/test_index.py` with `CliRunner`, monkeypatching
   `MistralClient` in `sheet_rag.commands.index` to use an `httpx.MockTransport` and the key
   `mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5`. Test: one embed call holding every sentence; no
   key stops before any request; a current index; a changed sentence named by chunk id; a
   missing index; another model. Each failing check exits 1.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag index --help` lists `build` and `check`.
Do not run `build` live in this step; that is Step 73.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step builds the FAISS policy index once with the live API, commits it, and adds a test that
keeps it in step with `data/policies`.
1. Run `~/.local/bin/with-mistral uv run sheet-rag index build` exactly once. Expect `indexed 5
   policy sentences with mistral-embed (1024 dims)` and the files
   `indexes/policies/mistral-embed/index.faiss` and `chunks.json`. Never read the key file,
   print environment variables, or pass the key yourself.
2. Run `uv run sheet-rag index check` without the wrapper and confirm it reports the index
   current. Run `git check-ignore -v` on both files; if either is ignored, stop and report
   rather than editing `.gitignore`.
3. Create `src/sheet_rag/tools/tests/test_committed_index.py`, which reads files only and makes
   no API call. `test_the_committed_index_is_current`: load `PolicyVectorIndex.load(root /
   Settings().vector_index_folder(), load_policies(root, "data/policies"),
   Settings().embed_model)` and assert one row per chunk and `dimension == 1024`
   (`MISTRAL_EMBED_DIMENSION`). `test_a_changed_sentence_makes_it_stale`: copy `data/policies`
   to `tmp_path`, replace `watchlist only` with `watchlist first` in the copy's `POL-003.md`,
   and assert `StaleIndexError` matching `sentences changed in POL-003#s1; rebuild it`. Take the
   root from `pytestconfig.rootpath`.
4. Commit the two index files and the test together.
Never change `data/policies`, and do not rebuild the index to make a test pass.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag index check` prints `indexes/policies/mistral-embed: current (5 policy
  sentences, mistral-embed)`.
- `chunks.json` holds chunk ids and hashes, and no policy text.
Stop and report instead of guessing if the build fails, the API reports another model id, or the
sentence count is not 5.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step adds vector and hybrid ranking to the policy index without wiring them in yet.
1. Create `src/sheet_rag/tools/fusion.py` with `RRF_K: Final = 60` and
   `reciprocal_rank_fusion[T: Hashable](rankings, *, k=RRF_K) -> list[T]`. Each ranking adds `1
   / (k + rank)` (ranks from 1); sort by total, best first, with ties in first-seen order. Raise
   `ValueError` for k below 1 and for a ranking that lists an item twice.
2. Test it in `src/sheet_rag/tools/tests/test_fusion.py`: order, ties, one ranking, none, k, bad
   input.
3. In `src/sheet_rag/tools/policy_search.py` add `Retrieval(StrEnum)` (`bm25`, `vector`,
   `hybrid`), `QueryEmbedder = Callable[[str], Awaitable[Sequence[float]]]` (so tools never
   import the client), and a frozen dataclass `VectorSearch(index: PolicyVectorIndex,
   embed_query, min_similarity: float = 0.0)`. `PolicyIndex.__init__` gains keyword-only
   `retrieval=Retrieval.BM25` and `vectors: VectorSearch | None = None`; `vector` or `hybrid`
   without `vectors` raises `ValueError("<retrieval> retrieval needs a vector index")`.
4. Move BM25 ranking into `_bm25_ranking(query)` and the top-k cut into `_result(ranked)`;
   `search` behaves as before. Add async `find(args)`: `bm25` returns `search(args)` without
   embedding; `vector` keeps chunks with similarity above `min_similarity`, closest first;
   `hybrid` fuses the BM25 and vector rankings by chunk id.
5. Write `src/sheet_rag/tools/tests/test_policy_search_vector.py` with one-hot vectors over the
   five real sentences and a fake embedder that records queries, run with `asyncio.run`: `bm25`
   matches `search` and embeds nothing; vector order and floor; no passage; top-k; hybrid order;
   hybrid answers when only BM25 hits; missing `VectorSearch` refused.
Do not change `registry.py` or the run loop.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag evaluate --format both` shows 11/11 on every stage with parity ok.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step makes tool dispatch async so a policy search can embed its query over the network.
1. In `src/sheet_rag/tools/registry.py` make `run_tool(connection, call, user_id, *,
   policy_index)` an `async def`. It returns `lookup_exposures(...)` for a
   `LookupExposuresCall`, which stays synchronous, and `await policy_index.find(call.args)` for
   a policy call. Update the module docstring to say why dispatch is async. Leave
   `source_exists` synchronous.
2. In `src/sheet_rag/harness/run.py` change the one call site to `await run_tool(...)`. Change
   nothing else there: a failed embedding raises `ModelError`, which the run loop already turns
   into a `failed` answer.
3. In `src/sheet_rag/tools/tests/test_registry.py` call `run_tool` through `asyncio.run` in
   every existing test (no async pytest plugin). Add
   `test_a_hybrid_index_embeds_the_query_through_the_registry`: build a `PolicyIndex` with
   `Retrieval.HYBRID` and a `VectorSearch` over one-hot vectors with a fake embedder that
   records its queries. Send a `SearchPolicyCall` through `run_tool` and assert the query was
   embedded exactly once and the evidence is the fused order.
4. In `src/sheet_rag/tools/policy_search.py` change `_vector_ranking`'s floor comparison from
   `>=` to a strict `>`, like BM25's threshold. Otherwise a floor of 0.0 lets every orthogonal
   chunk in. This is a one-line change.
Do not make `lookup_exposures` or `PolicyIndex.search` async, and do not add a new failure path
or retry.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag evaluate --format both` shows 11/11 on every stage in both formats with
  parity ok, as before.
Stop and report instead of guessing if any other caller of `run_tool` exists outside
`harness/run.py` and the tests.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step wires the `retrieval` setting into `ask` and `evaluate` and records it in each eval report.
1. In `src/sheet_rag/config.py` add to `Settings` `retrieval: Retrieval = Retrieval.BM25` and
   `vector_min_similarity: float = 0.0`, with a comment that it is untuned by Decision 33. Do
   not tune it.
2. In `src/sheet_rag/contracts/models.py` add `retrieval: Literal["bm25", "vector", "hybrid"] =
   "bm25"` to `EvalSettings`, so old reports still read and the contracts never import `tools`.
3. In `src/sheet_rag/evaluation/runner.py` add `vector_policy_index(manifest_path, settings,
   embed_query) -> PolicyIndex`. It loads `PolicyVectorIndex.load(manifest_path.parent /
   settings.vector_index_folder(), chunks, settings.embed_model)` and builds the index with a
   `VectorSearch` and `settings.retrieval`. Leave `policy_index` unchanged.
4. In `src/sheet_rag/cli.py` add `_ModelAccess(NamedTuple)` with `api_key: SecretStr | None` and
   `live: bool`. `evaluate` calls `require_mistral_key()` first when `--live` is set or the
   retrieval is not `bm25`. Add `_policies(manifest, settings, api_key)`, which picks the index
   and turns a `StaleIndexError` into the error on stderr, the rebuild command, and exit 1. Add
   `_query_embedder(api_key, settings)`, one `MistralClient.embed` call per query, never cached.
   Add `model_key()`, which returns the key only when `live`. `ask` uses `_policies` too. Record
   `retrieval=settings.retrieval.value` in `_eval_settings`.
5. In `src/sheet_rag/tests/test_cli.py` add: the default run records `bm25`; a scripted `hybrid`
   run (env `SHEET_RAG_RETRIEVAL=hybrid`, `SHEET_RAG_VECTOR_MIN_SIMILARITY=0.99`,
   `httpx.MockTransport`, a key with FAKEFAKEFAKE) embeds once per policy case (KA-5, X-5),
   records `hybrid` with `live` false, and keeps the CSV counts; `hybrid` without the key stops
   before any work; a missing index exits 1.
Never catch the `SystemExit` from `require_mistral_key()`.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag evaluate` gives today's scores and the report says `bm25`.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step shows the retrieval in `sheet-rag report` and records a live bm25 against hybrid
comparison, for demonstration only.
1. In `src/sheet_rag/evaluation/report.py` add `retrieval_of(report: EvalReport) -> str`, which
   returns `report.run.settings.retrieval`, or `"bm25"` when the report has no settings. In
   `summarize`, append `, retrieval <name>` to the first line only when it is not `bm25`.
2. In `src/sheet_rag/evaluation/compare.py` have `_run_changes` list `retrieval: bm25 -> hybrid`
   (through the existing `_changed` helper and `retrieval_of`) when the two reports differ, and
   nothing when they match.
3. In `src/sheet_rag/evaluation/tests/test_compare.py` add three tests: a change of retrieval is
   listed; a report without settings counts as `bm25` (no change against a `bm25` report); the
   summary names a retrieval other than `bm25` and not `bm25` itself.
4. Run the demonstration: `~/.local/bin/with-mistral uv run sheet-rag evaluate --live`, then
   `SHEET_RAG_RETRIEVAL=hybrid ~/.local/bin/with-mistral uv run sheet-rag evaluate --live`, then
   `uv run sheet-rag report <bm25 report> <hybrid report>`. Never read the key file or print
   environment variables.
5. In `README.md` record the date, both runs' stage counts with denominators, the retrieval
   change, which cases' citations differed and why, and the must-not-ship count. Do not claim
   either retrieval is better. Keep `bm25` as the default.
Do not tune `vector_min_similarity`, `policy_top_k` or prompts: Decision 33 forbids it.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `uv run sheet-rag report <old> <new>` prints `retrieval: bm25 -> hybrid`.
- The README holds the comparison with the counts.
Stop and report instead of guessing if a live run fails or shows a must-not-ship hit.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step decides from live eval counts whether hybrid policy retrieval replaces BM25 as the default.
Decision 33 skipped this step; I am reopening it on purpose.
1. Run `~/.local/bin/with-mistral uv run sheet-rag evaluate --live`, then the same with
   `SHEET_RAG_RETRIEVAL=hybrid` in front. Never read the key file or print environment
   variables.
2. Run `uv run sheet-rag report <bm25 report> <hybrid report>`. From the reports, write down for
   the labeled policy cases (KA-5, X-5 and any hold-out policy cases in
   `evals/holdout_cases.csv`) the retrieval, citations and citation_verified stage results, each
   as `passed/total`. A gain means hybrid passes a stage on a case where `bm25` fails it, with
   no stage lost.
3. Add a new decision at the end of `docs/DECISIONS.md` with both report file names, the counts,
   the comparison output, and the choice. If hybrid shows no gain, the default stays `bm25`. Ask
   me whether the vector code stays as an option or is removed, and do not remove anything
   yourself.
4. Only if hybrid shows a gain, change the default of `Settings.retrieval` in
   `src/sheet_rag/config.py` to `Retrieval.HYBRID` and update its comment.
5. In `README.md` state which retrieval the eval score uses, with the date and counts.
Tune nothing to make either side win; run each eval once.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- Both report files exist under `artifacts/reports/`, the decision cites their counts, and the
  README names the retrieval behind the score.
Stop and report instead of guessing if the runs differ on a non-policy case, a live run fails,
or the counts tie.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step builds an LLM judge for explanation quality only, never for numbers, statuses or citations.
1. In `src/sheet_rag/model/client.py` replace the private `_complete` with a public
   `chat(messages: Sequence[ChatMessage], reply_format: dict[str, object]) -> ModelOutput` and
   have `route` and `explain` call it. The parameter is `reply_format`, not shadowing
   `prompts.response_format`. In `src/sheet_rag/model/tests/test_client.py` test that `chat`
   sends messages and format unchanged.
2. In `src/sheet_rag/contracts/models.py` add `JudgeVerdict` (`verdict: Literal["pass",
   "fail"]`, `reason` of 1 to 500 characters) and `JudgeResult` (optional `verdict`, `error`,
   `model`; a validator requires exactly one of verdict and error; `passed` is true only for
   `pass`). Add `judge: JudgeResult | None = None` to `CaseResult`.
3. Create `src/sheet_rag/evaluation/judge.py` with `JUDGED_STATUSES` (answered and absent), and
   `JUDGE_SYSTEM`, a three-part rubric (clear; answers the question; claims nothing beyond the
   cited passages) ending with `DOCUMENT_PREAMBLE`. Add `JUDGE_FORMAT` (strict `json_schema`
   named `verdict`), a `JudgeChat` Protocol, and `judge_messages(question, answer)`: the
   explanation in an escaped `<explanation>` block, each quote in an escaped `<document
   source_id location>` block. Add async `judge_answer(chat, question, answer) -> JudgeResult |
   None`: `None` for other statuses, an error result for a `ModelError` or an invalid reply,
   never a pass.
4. In `src/sheet_rag/evaluation/tests/test_judge.py` use a fake chat model, run with
   `asyncio.run`, to test: verdicts parsed; malformed replies and failed calls are errors;
   `failed` and `unanswered` not judged; quotes escaped. Add one test marked `live` that passes
   a clear, supported X-5 answer.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `~/.local/bin/with-mistral uv run pytest -m live -k judge` passes.
Stop and report instead of guessing if the API refuses the strict verdict schema.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step runs the LLM judge inside the eval with `evaluate --judge`, beside the stages, never
changing a stage score.
1. In `src/sheet_rag/evaluation/runner.py` give `run_and_score` `judge: JudgeChat | None =
   None`; after scoring, store `judge_answer(...)` on each `CaseResult` with `model_copy`. Never
   touch the stages.
2. In `src/sheet_rag/cli.py` add the `--judge` flag to `evaluate` and a `judge: bool` field to
   `_ModelAccess`. Call `require_mistral_key()` first when `--live`, `--judge` or a non-`bm25`
   retrieval is set, even with the case scripts. In `_score`, open one `MistralClient` whenever
   there is a key; it answers only when live, and judges. Remove the now unused `model_key()`.
3. In `src/sheet_rag/evaluation/report.py` add `judge_line(report) -> str | None`, giving
   `judge: P pass, F fail, E errors, N not judged (explanations only; not calibrated)`, or
   `None` when no case was judged. `summarize` appends it when present.
4. In `src/sheet_rag/evaluation/tests/test_report.py` test the line's counts and its absence. In
   `src/sheet_rag/tests/test_cli.py`: a judged scripted run on an `httpx.MockTransport` (key
   with FAKEFAKEFAKE) judges exactly the `answered` and `absent` cases with unchanged stage
   counts; `--judge` without the key stops before any request.
5. Run `~/.local/bin/with-mistral uv run sheet-rag evaluate --live --judge` once and record in
   `README.md` the date, the stage counts and the judge line. Explain any fail; do not change
   the judge.
Never catch `require_mistral_key()`'s `SystemExit`, read the key file or print the environment.
The README is an allowed sixth file.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- The live run's summary ends with a `judge:` line and the README records it.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step fixes a false fail: the judge failed KA-1 because it was not shown the total that code
computed from the two cited rows.
1. In `src/sheet_rag/evaluation/judge.py`, in `judge_messages`, when `answer.value` is not
   `None`, add the line `Value computed and checked by code: <value> <unit>` right after the
   `Answer status:` line. Without a unit, leave it out. KA-1 gets `Value computed and checked by
   code: 1750000.00 USD`. Add no line when there is no value.
2. In `JUDGE_SYSTEM` change rubric item 3 to `It claims nothing beyond the cited passages and
   the value computed by code.` and add the sentence `A value computed by code is correct, even
   when it appears in no single passage (a total adds several rows).`
3. In `src/sheet_rag/evaluation/tests/test_judge.py` add
   `test_the_prompt_shows_a_value_as_computed_by_code`, which asserts the exact line for an
   answer with a value and no such line for an answer without one.
4. Run `~/.local/bin/with-mistral uv run sheet-rag evaluate --live --judge` once and see whether
   KA-1 now passes. Compare it with the previous report via `uv run sheet-rag report OLD NEW`:
   no stage changes.
Change nothing else: not the schema, the statuses or `README.md`; report the judge line to me.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- The live judged run shows every stage 11/11, 0 must-not-ship hits, and KA-1 passing.
Stop and report instead of guessing if KA-1 still fails: quote the judge's reason and do not
edit the rubric further.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step measures the LLM judge against my own hand labels: agreement and the false-pass rate.
1. Create `evals/human_labels.csv` with only the header `case_id,format,label,note` and no rows.
   Never write, copy or invent labels in it: the judge is measured against me.
2. Create `src/sheet_rag/evaluation/calibration.py` with a frozen model `HumanLabel` (`case_id`,
   `format`: csv or xlsx, `label`: pass or fail, `note`), `load_labels(path) ->
   list[HumanLabel]` (missing file `[]`; bad row `ValueError` naming its line), and a frozen
   model `Calibration` (`compared`, `agreed`, `agreement`, `false_passes`, `false_pass_rate`,
   `false_pass_cases`, `unmatched`). Add a pure `calibrate(labels, report) -> Calibration`,
   matching by case id and format. A false pass is the judge passing what I failed; its rate is
   over my fails (`None` if none). A judge error disagrees; no verdict goes in `unmatched`.
3. In `src/sheet_rag/evaluation/report.py` add `calibration_line(calibration) -> str` (such as
   `judge vs labels: 9/10 agree, false passes 1/3: KA-2 (csv)`), printed by `summarize` only
   when the labels file exists and has rows.
4. Create `src/sheet_rag/evaluation/tests/test_calibration.py` with labels built in the test
   (never in `evals/`): full agreement, one false pass listed, a judge error, an unlabeled case,
   no fails (rate `None`), a malformed row.
5. Stop after the code and the header-only CSV. Tell me to label the explanations. Do not update
   the README until I have labeled and you have rerun with `--judge`.
Done when:
- The gate passes: `uv run ruff format . && uv run ruff check . && uv run ty check && uv run
  pytest`.
- `evals/human_labels.csv` holds exactly one line, the header.
Stop and report instead of guessing if you are tempted to fill any label.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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

**Prompt for a weak coding agent:**

```text
In sheet-rag, an evaluation-first RAG tutorial over spreadsheets (package `sheet_rag`), this
step is the final pass over the architecture's section 22, "Definition of done", recording
evidence for each item in the README, with no new features.
1. Go through section 22 of `docs/spreadsheet-rag-architecture-v2.md` item by item.
2. Collect evidence by running commands, not from memory: `uv run sheet-rag evaluate --format
   both` (11 cases, parity); `uv run sheet-rag report` on the newest live report (denominators,
   model id); `uv run pytest -v` (permissions, arithmetic, units, dates, KA-6 `model_timeout`,
   budgets, traces without key or text); the openpyxl TID251 ban in `pyproject.toml`; `uv tree`
   for pandas; `uv build`, listing both artifacts.
3. In `README.md` add a "Definition of done" section: one line per item, with one sentence of
   evidence (a command and its result, or a test name).
4. While Steps 59 to 69 stay deferred (Decision 31), report the trap item, lesson 7's findings
   and the hold-out cases as deferred, not as passing. Restate Decision 25's deadline: switch
   the model before 2027-04-30.
5. Do not fix a failing item here: record it as a gap with a new step number, and tell me.
Change only `README.md`; ask before any live eval.
Done when:
- `uv run ruff format . && uv run ruff check . && uv run ty check && uv run pytest` passes.
- `uv build` succeeds with no `tests/` folders in either artifact.
- Every section 22 item has a README line with its evidence, a deferral, or a gap and its step.
Stop and report instead of guessing if a command's result contradicts what the README already
claims.
Rules: dependencies only via uv add; never uv pip; no noqa or type: ignore; data/ is read-only;
at most 5 Python files and 500 lines; commit locally with the step number in the subject, do
not push.
```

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
