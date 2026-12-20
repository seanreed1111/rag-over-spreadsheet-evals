# Steps log

This log records what needs to be done, one step at a time, as the project goes along. Each step
is written as prose, not as a table. The first line under each step's heading gives its status,
which is one of `not-started`, `started` or `done`.

New steps are added at the end, numbered in order. When a step's status changes, update its
status line and, if useful, add a sentence saying what was done or what changed. The contents
list below links to every step and shows its status; it is updated whenever a step is added or
changes status.

<!-- toc:start -->
## Contents

- [Step 1: Project scaffold](#step-1-project-scaffold) (done)
- [Step 2: Contracts and the eval loader](#step-2-contracts-and-the-eval-loader) (done)
- [Step 3: Load and validate the CSVs](#step-3-load-and-validate-the-csvs) (done)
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
