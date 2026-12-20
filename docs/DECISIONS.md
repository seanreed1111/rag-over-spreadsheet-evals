# Decisions

A running log of design decisions: where the coding agent helped, where it was overridden, and
why. Each decision is marked `resolved` or `unresolved` on the first line under its heading.
Its **Resolution** section gives the outcome, or `None` while it is still open. New decisions are
added at the end, numbered in order. The contents list below links to every decision and shows
its status; it is updated whenever a decision is added or resolved.

<!-- toc:start -->
## Contents

- [Decision 1: Dependency versions](#decision-1-dependency-versions) (resolved)
- [Decision 2: Minimum Python version](#decision-2-minimum-python-version) (resolved)
- [Decision 3: Keep the beads folder out of the sdist](#decision-3-keep-the-beads-folder-out-of-the-sdist) (resolved)
- [Decision 4: CLI before its commands exist](#decision-4-cli-before-its-commands-exist) (resolved)
- [Decision 5: Tool config from agent-setup/pyproject-small.toml](#decision-5-tool-config-from-agent-setuppyproject-smalltoml) (resolved)
- [Decision 6: Bring the architecture doc in line with the project](#decision-6-bring-the-architecture-doc-in-line-with-the-project) (resolved)
- [Decision 7: Lesson 1 exit check cannot read 0/11 on every stage](#decision-7-lesson-1-exit-check-cannot-read-011-on-every-stage) (resolved)
- [Decision 8: Contract details beyond section 7](#decision-8-contract-details-beyond-section-7) (resolved)
- [Decision 9: What the lesson 1 stub reports](#decision-9-what-the-lesson-1-stub-reports) (resolved)
- [Decision 10: Lesson 1 scope of the eval report](#decision-10-lesson-1-scope-of-the-eval-report) (resolved)
- [Decision 11: Rows read and rows loaded in the ingestion report](#decision-11-rows-read-and-rows-loaded-in-the-ingestion-report) (resolved)
- [Decision 12: Module and command layout for lesson 2](#decision-12-module-and-command-layout-for-lesson-2) (resolved)
- [Decision 13: What lesson 2 leaves for later](#decision-13-what-lesson-2-leaves-for-later) (resolved)
- [Decision 14: Step size and commit limits](#decision-14-step-size-and-commit-limits) (resolved)
- [Decision 15: Do the bookkeeping files count toward the 5-file limit?](#decision-15-do-the-bookkeeping-files-count-toward-the-5-file-limit) (resolved)
- [Decision 16: XLSX provenance waits for lesson 6](#decision-16-xlsx-provenance-waits-for-lesson-6) (resolved)
- [Decision 17: An async model interface with a repair argument](#decision-17-an-async-model-interface-with-a-repair-argument) (resolved)
- [Decision 18: How to run the eval for a format whose ingestion failed](#decision-18-how-to-run-the-eval-for-a-format-whose-ingestion-failed) (resolved)
- [Decision 19: Where KA-6's scripted timeout happens](#decision-19-where-ka-6s-scripted-timeout-happens) (resolved)
- [Decision 20: The line range of a sentence that shares a line with another](#decision-20-the-line-range-of-a-sentence-that-shares-a-line-with-another) (resolved)
- [Decision 21: How KA-5's policy citations map to its expected location](#decision-21-how-ka-5s-policy-citations-map-to-its-expected-location) (resolved)
- [Decision 22: Whether answer validation shares the eval's number checker](#decision-22-whether-answer-validation-shares-the-evals-number-checker) (resolved)
- [Decision 23: How the project gets the Mistral key](#decision-23-how-the-project-gets-the-mistral-key) (resolved)
- [Decision 24: Which structured-output mode the client asks for](#decision-24-which-structured-output-mode-the-client-asks-for) (resolved)
- [Decision 25: Keep `mistral-medium-3-5` although Mistral's documentation marks it deprecated](#decision-25-keep-mistral-medium-3-5-although-mistrals-documentation-marks-it-deprecated) (resolved)
- [Decision 26: How to catch a formula with no cached value](#decision-26-how-to-catch-a-formula-with-no-cached-value) (unresolved)
- [Decision 27: Blank rows inside a table split it in Docling](#decision-27-blank-rows-inside-a-table-split-it-in-docling) (unresolved)
- [Decision 28: How the store keeps XLSX provenance](#decision-28-how-the-store-keeps-xlsx-provenance) (resolved)
- [Decision 29: Whether ingest and evaluate build `practice.xlsx` when it is missing](#decision-29-whether-ingest-and-evaluate-build-practicexlsx-when-it-is-missing) (resolved)
- [Decision 30: XLSX cell ranges are marked `verified`](#decision-30-xlsx-cell-ranges-are-marked-verified) (resolved)
- [Decision 31: Skip Steps 59 to 69 and go on from Step 70](#decision-31-skip-steps-59-to-69-and-go-on-from-step-70) (resolved)
- [Decision 32: How embedding vectors are stored and compared](#decision-32-how-embedding-vectors-are-stored-and-compared) (resolved)
- [Decision 33: Keep both BM25 and vector search, without an eval to choose](#decision-33-keep-both-bm25-and-vector-search-without-an-eval-to-choose) (resolved)
<!-- toc:end -->

<!--
Template for a new decision:

## Decision N: Short title

**Status:** unresolved

Date, context, and the options being weighed.

**Resolution:** None
-->

## Decision 1: Dependency versions

**Status:** resolved

2026-12-20, Step 1. The install date was taken from `date +%F` (2026-12-20), and every
dependency was added with `uv add` at the latest version available on that date. The question
was whether any package needed a pin or a cap.

**Resolution:** No pins or caps; the resolved versions are recorded in `uv.lock`. The main
ones: docling 2.159.1, duckdb 2.0.1, pydantic 2.14.4, pydantic-settings 2.16.4, httpx 0.29.0,
typer 0.27.3, rank-bm25 0.2.2, torch 2.16.0+cpu, torchvision 0.29.2+cpu, pytest 9.2.0,
pytest-bdd 9.0.1, ruff 0.17.8 and ty 1.5.0, plus openpyxl 3.1.5 in the `eval` group.

## Decision 2: Minimum Python version

**Status:** resolved

2026-12-20, Step 1. `uv init` set `requires-python = ">=3.13"` from the local default
interpreter. Your rules require 3.12 or newer, and `agent-setup/pyproject-small.toml` targets 3.12.

**Resolution:** Set `requires-python = ">=3.12"`, matching ty's `python-version = "3.12"` and
ruff's `target-version = "py312"`. The local interpreter (`.python-version`) stays at 3.13.

## Decision 3: Keep the beads folder out of the sdist

**Status:** resolved

2026-12-20, Step 1. Hatch's sdist includes every file that is not gitignored, so `.beads/` (the
issue tracker's files) was being packaged. Section 5 of the architecture does not cover this.

**Resolution:** Added `/.beads` to `exclude` under `[tool.hatch.build.targets.sdist]`. The sdist
now has no `.beads/` or `tests/` folders.

## Decision 4: CLI before its commands exist

**Status:** resolved

2026-12-20, Step 1. The `sheet-rag` script entry needs a Typer app, but no command is due until
lesson 1's `evaluate`.

**Resolution:** `cli.py` holds only the Typer app and its callback. Each command is added with the
lesson that needs it.

## Decision 5: Tool config from agent-setup/pyproject-small.toml

**Status:** resolved

2026-12-20. Asked to switch the `[tool.*]` sections from section 5 of the architecture to
`agent-setup/pyproject-small.toml`. That file differs from the global rules and the architecture
in places, so each difference needed a choice.

**Resolution:** Adopted these settings from pyproject-small:

- ruff: `select = ["ALL"]` with that file's ignores, line length 100, target `py312`, Google
  docstrings, and `typing.cast` banned.
- ty: `all = "error"` instead of listing 164 rules one by one. A probe confirmed that a rule that
  is off by default (`possibly-unresolved-reference`) now errors. `# type: ignore` is not
  honored, and warnings fail the run.
- pytest: the native `[tool.pytest]` table, with `strict = true`, `--import-mode=importlib` and
  `filterwarnings = ["error"]`.
- torch and torchvision from the CPU-only PyTorch index. They were added as direct dependencies
  with `uv add`, because uv applies a custom index only to direct dependencies. This removed the
  CUDA packages and triton, and `.venv` is now 1.7 GB.

These were kept from the global rules and the architecture, where pyproject-small differs:

- Hatchling instead of `uv_build`.
- Tests in `src/**/tests/` packages instead of a top-level `tests/`. So `testpaths = ["src"]`, and
  there is no `INP001` ignore.
- ruff and ty limited to `src/`.
- pytest, ruff and ty in the `dev` group, not runtime dependencies.
- The openpyxl and pandas bans, with `TID251` allowed in `evaluation/` and in tests.
- The hatch exclusions.

## Decision 6: Bring the architecture doc in line with the project

**Status:** resolved

2026-12-20. `docs/spreadsheet-rag-architecture-v2.md` no longer matches the project in two
places. Section 5 still shows the original tool config, which Decision 5 replaced. Sections 5,
6, 21, 22 and 23 still place `DECISIONS.md` at the project root, but it now lives in `docs/`
next to `steps_log.md`. The choice is between editing the architecture doc to match, or leaving
it as written and treating this log as the record of where the project departs from it.

**Resolution:** Leave the architecture doc as written; this log records where the project
departs from it. Read the architecture together with this log: where they disagree, the newest
resolved decision here wins.

Exception: section 21's lesson 1 exit check was edited on 2026-12-20, by request (Decision 7).

## Decision 7: Lesson 1 exit check cannot read 0/11 on every stage

**Status:** resolved

2026-12-20, Step 2. Section 21 says lesson 1 ends when `sheet-rag evaluate` reports `0/11` on
every stage except `completed`, where KA-6 passes. With honest scoring that cannot happen. The
stub answers `failed` with no value, no citations and no routing, and an empty answer meets an
empty expectation: KA-6 also passes `status`, eight cases expect no value, and five expect no
sources or locations. The actual counts, worked out by hand and asserted in
`src/sheet_rag/tests/test_cli.py`, are: parse 0/11, route 0/11, retrieval 0/11, status 1/11,
reason 0/11, value 8/11, citations 5/11, citation_verified 5/11, schema_valid 11/11 and
completed 1/11. Route and retrieval are 0/11 because a stage the run never reached fails. The
options are to accept these counts as the lesson 1 exit check, or to have every stage fail when
the run never reached it, which would give 0/11 everywhere except completed but would also
change how real `failed` runs such as KA-6 are scored.

**Resolution:** Accepted the actual counts as the lesson 1 exit check; scoring is unchanged. The
exit check in section 21 of `docs/spreadsheet-rag-architecture-v2.md` was rewritten to list these
counts, with a dated note giving the old wording and the reason. This is an exception to
Decision 6, made by request.

## Decision 8: Contract details beyond section 7

**Status:** resolved

2026-12-20, Step 2. Section 7 leaves some details open, and scoring needed a few things it does
not define.

**Resolution:**

- Added `RunRecord`: the answer, plus the tool call, tool result, model call count,
  schema-validity flag and latency that scoring needs for `route`, `retrieval` and
  `schema_valid`. Section 7.6 has no model for what a run returns besides the `Answer`.
- Added `Stage`, `StageCount` and the `ToolName`, `SourceFormat`, `TableName` and `Fault`
  aliases, so stage names and literals are defined once.
- Every contract inherits from one `Frozen` base, with `extra="forbid", frozen=True`. Section 7
  asks for that on input and evidence models only; nothing needs to mutate the others.
- `Citation.location_label` uses each location's `file` field as given, so policy labels read
  `data/policies/POL-001.md:3-4`, not the section's example `POL-001.md:3-4`. The CSV example
  already uses the full path.
- `PolicyLocation` rejects `line_end` before `line_start`, and `Case` rejects a status that
  disagrees with its reason or value. These catch typos in the case files.

## Decision 9: What the lesson 1 stub reports

**Status:** resolved

2026-12-20, Step 2. The stub has to return `failed` with a reason, and the `Reason` enum has no
"not implemented".

**Resolution:** `run_question` returns `failed` with reason `model_error` and the explanation
"The harness is not implemented yet (lesson 1 stub)." It ignores the case's `fault`, so KA-6 does
not get its expected `model_timeout`. Lesson 3 replaces the stub.

## Decision 10: Lesson 1 scope of the eval report

**Status:** resolved

2026-12-20, Step 2. Section 15.7 lists more than lesson 1 can fill in.

**Resolution:** The report has the timestamp, project version, git commit (read from `.git`
without running git), Docling, DuckDB and Pydantic versions, a SHA-256 of `data/` and `evals/`,
the format run, stage counts and every case with its full answer. Not yet included: the
model id (no model until lesson 5); retrieval settings and budgets (lessons 4 and 5);
must-not-ship checks (section 15.5, which needs the index and the section 13.1 rules); and
parity (lesson 6). `citation_verified` passes only when nothing is cited and nothing is
expected, because the independent verifier arrives in lesson 2.

## Decision 11: Rows read and rows loaded in the ingestion report

**Status:** resolved

2026-12-20, Step 3. Lesson 2's exit check asks for "4/4/2/2 rows loaded, one duplicate dropped".
`counterparty_map.csv` has 4 data rows, and one of them is an exact duplicate, so 4 rows can be
read but only 3 can be kept.

**Resolution:** `IngestionReport` records both `rows_read` (4/4/2/2) and `rows_loaded`
(4/3/2/2), and the exit check is read as rows read. The report also gained `blank_lines`,
`unit_conversions` and `created_at`, and the single `row_counts` field was replaced by the two
counts.

## Decision 12: Module and command layout for lesson 2

**Status:** resolved

2026-12-20, Step 3. Section 6's layout does not say where shared source errors or the step that
runs a whole ingestion should live, or how `evaluate` finds its inputs.

**Resolution:**

- `sources/errors.py` holds `SourceError`, shared by the manifest, detection and the CSV loader.
- `ingest/pipeline.py` runs one ingestion (manifest, detection, loading, validation) and returns
  the report and the tables. Storing in DuckDB stays a separate step in `ingest/store.py`.
- `ingest/report.py` writes the ingestion report JSON and its text summary.
- `sheet-rag ingest` also runs the independent location check on every loaded row and prints
  "row locations verified: n/m". It exits with code 1 on any ingestion error or failed check.
- `sheet-rag evaluate` takes `--root` (the project folder with `data/`, `evals/` and the
  manifests) in place of separate path options. It ingests each format's manifest to score
  `parse`, but does not write DuckDB yet; lesson 3's tools will need that.
- The DuckDB load replaces the business tables in one transaction. `ingestion_runs` keeps every
  run, loaded or failed.

## Decision 13: What lesson 2 leaves for later

**Status:** resolved

2026-12-20, Step 3. Section 9.5 and section 13.2 ask for more than lesson 2's exit check needs.

**Resolution:** Deferred, each to the lesson that first needs it:

- "Re-ingesting unchanged files is a no-op" (section 9.5). Every ingest reloads for now; the
  file hashes needed for the no-op are already in the report.
- The XLSX loader and its checks (lesson 6). An XLSX source gives an ingestion error that names
  lesson 6.
- The policy location check (lesson 4).
- Using the verifier in the `citation_verified` stage. That needs the citations that arrive with
  lesson 3, along with mapping logical locations such as `exposures:EXP-002` to file lines.

## Decision 14: Step size and commit limits

**Status:** resolved

2026-12-20, after Step 3. Step 3's commit changed 26 files (1,725 lines added, 59 deleted),
because each lesson was treated as one step and a lesson crosses four or five modules. A commit
that size is hard to review.

**Resolution:** From Step 4 on, a step is, as a rule, one module and its tests, with its own exit
check. Each step's commit has a hard limit of 5 files and 500 changed lines. The next steps are
written out in the steps log, with their files and estimated size, before any code is written.
`git diff --shortstat` is watched during the work. A step that heads over the limit is split at a
responsibility boundary. It is never kept under the limit by merging modules, dropping tests or
crowding logic together, because clean code and sound architecture come before the count.

## Decision 15: Do the bookkeeping files count toward the 5-file limit?

**Status:** resolved

2026-12-20. Every step changes three bookkeeping files: `docs/steps_log.md` (status),
`docs/DECISIONS.md` (when a decision is made) and `.beads/issues.jsonl` (the issue export).
Counting them would leave two files for code and tests in most steps, so a module with its tests
and one shared builder would already break the limit. The options:

1. Count every file in the commit.
2. Count code, tests and config. The three bookkeeping files are excluded, but their changes
   are kept to the step's own entries. README updates before a push go in their own commit.
3. Commit the bookkeeping changes separately, right after each step's code commit.

Option 2 is recommended: each step stays in one commit that someone can read on its own, and the
limit still applies to everything that is not bookkeeping.

**Resolution:** Option 2. The 5-file and 500-line limit counts code, tests and config. The three
bookkeeping files (`docs/steps_log.md`, `docs/DECISIONS.md`, `.beads/issues.jsonl`) do not count,
and their changes in a step stay limited to that step's own entries. README updates before a push
go in their own commit.

**Clarified 2026-12-20:** the 5-file limit counts only Python (`.py`) files, empty `__init__.py`
files included. Data, docs, config (`pyproject.toml`, `sources.toml`), lock files and `.gitkeep`
files do not count toward the 5. The 500-line limit is unchanged: it counts every file except the
three bookkeeping files.

## Decision 16: XLSX provenance waits for lesson 6

**Status:** resolved

2026-12-20, found while starting Step 4. Step 4 planned to turn a stored XLSX row into a
table-level `XlsxLocation`. Two things make that impossible without inventing data. First, the
store writes `src_range` only once a range is verified, but `XlsxLocation.cell_range` is required.
Second, the store joins the cell values with commas and does not escape them, so a value that
contains a comma cannot be split back into `cell_values` correctly. The options:

1. Change the contract (make `cell_range` optional for unverified rows) and the store (keep the
   cells in a form that reads back exactly) now, inside Step 4.
2. Map CSV rows now, refuse XLSX rows with a clear error, and fix the store and contract in
   lesson 6, when the XLSX loader first produces such rows.

Option 1 would push Step 4 past one module and its tests, all for rows no loader can yet produce.

**Resolution:** Option 2. `citation_from_provenance` raises `ProvenanceError` for an XLSX row,
naming lesson 6. Lesson 6 has to settle how an unverified cell range and the cell values are
stored, so that a citation can be rebuilt from the store exactly.

## Decision 17: An async model interface with a repair argument

**Status:** resolved

2026-12-20, made while writing Step 6. Section 12.1 builds the Mistral client on
`httpx.AsyncClient`, and section 12.2 has the harness re-ask once, with the validation error,
after invalid model output. The options for the interface:

1. A synchronous interface. The Mistral client would then need a sync wrapper around its async
   HTTP calls, or a switch to the sync `httpx.Client`.
2. An async interface (`async def route`, `async def explain`). The harness becomes async, the
   CLI calls it with `asyncio.run`, and the run timeout can use `asyncio.timeout`.

Separately, the re-ask could be a third method, or an optional argument on both calls.

**Resolution:** Option 2, with an optional keyword argument `repair: Repair | None` on both calls,
carrying the rejected output and the error. This keeps the interface stable when the run loop
adds repairs. Tests call the scripted model with `asyncio.run`, so no new test dependency is
needed. A call past the end of a script raises `ScriptExhaustedError`, a `ModelError`, so the
CLI's empty script still fails every run with `model_error` and the scores do not change.

## Decision 18: How to run the eval for a format whose ingestion failed

**Status:** resolved

2026-12-20, found while building Step 9. `sheet-rag evaluate --format both` runs all 11 cases
once per format. For each format it first ingests that format's manifest, and the cases then
query the tables that ingestion produced. XLSX has no manifest (`sources.xlsx.toml`) until
lesson 6, so XLSX ingestion produces no tables, and `parse` is scored 0/11. The cases still run,
because every stage must be scored for every case.

Today this is harmless: the model script is empty, so every run fails at the routing call before
any tool runs. Once the eval gives each case its real script, the scripted model will route
KA-1 to `lookup_exposures`, and the tool will query `exposures` in an empty in-memory database.
DuckDB raises "table does not exist", and since the run loop raises tool errors rather than
hiding them, the whole `evaluate` command would crash on the first XLSX case. The options:

1. Do not run the cases for a format whose ingestion failed. Each case gets a `failed` answer
   saying ingestion failed, and every stage after `parse` fails as "not reached". The report
   still has all 11 cases with their counts. This is honest: nothing was loaded, so nothing was
   answered.
2. Create the business tables empty, so the tools run and return `unknown_user` or
   `unknown_counterparty`. The XLSX report would then show answers that look like data findings
   but only reflect a load that never happened.
3. Have the run loop turn any tool error into a `failed` answer. There is no reason in section
   7.1 for this, so the contract would need a new one (such as `tool_error`), and real bugs in
   a tool would be scored instead of surfacing.

Option 1 is recommended.

**Resolution:** Option 1, chosen by the user on 2026-12-20 and built in Step 11. A format whose
ingestion did not produce tables is not run. Each case gets a `failed` answer with a new reason,
`ingestion_failed`, added to `Reason` because section 7.1 has none that fits; this is a
departure from the architecture's reason list. Every stage of such a case fails with the detail
"not reached: ingestion failed", including the stages an empty answer would otherwise pass, so
the XLSX report reads 0/11 on every stage until lesson 6.

## Decision 19: Where KA-6's scripted timeout happens

**Status:** resolved

2026-12-20, found while building Step 12. KA-6 asks the same question as KA-1, "but the model
API times out". Its expectations say the router chooses `lookup_exposures`, and it expects no
sources, so `retrieval` passes only if the tool ran. A timeout at the routing call would leave
no routing decision and no tool run, so KA-6 could never pass `route` or `retrieval`, even with
a perfect harness. The options:

1. Time out the routing call.
2. Route as for KA-1, let the tool run, and time out the explainer call.

**Resolution:** Option 2, decided while building Step 12, because it is the only reading under
which the case's own expectations can all be met. A case's `fault` is injected as the model call
after its scripted outputs. KA-6 then ends `failed` with `model_timeout` after 2 model calls,
with no value and no citations, and passes every stage.

## Decision 20: The line range of a sentence that shares a line with another

**Status:** resolved

2026-12-20, found while building Step 17. Section 8.5 says POL-003 gives two chunks, "lines 3–4
each, since both sentences touch both lines", and X-5 expects the location `POL-003:3-4`. But
the first sentence, `Collateral haircuts apply to the watchlist only.`, lies wholly on line 3;
only the second sentence runs across the break into line 4. Taking each sentence's exact span
would cite POL-003's first sentence as `3-3`, against both the architecture and the case. The
options:

1. Cite the exact lines each sentence spans, and change X-5's expected location to
   `POL-003:3-3`.
2. Group lines into blocks: lines joined by a sentence that runs across a line break form one
   block, and every sentence in a block cites the whole block. POL-001 (one sentence per line)
   still gives lines 3 and 4, POL-002 gives 3-4, and both POL-003 sentences give 3-4.

**Resolution:** Option 2, decided while building Step 17, because it matches both section 8.5 and
the case expectations without changing either, and a citation still names whole lines that
contain its quote, which is what the independent check (section 13.2) reads. The cost is a range
one line wider than the sentence in a case like POL-003's first sentence. The quote stays the
single sentence, so the injected text is still never quoted.

## Decision 21: How KA-5's policy citations map to its expected location

**Status:** resolved

2026-12-20, found while building Step 18. KA-5's query finds both sentences of POL-001: the
thousands sentence on line 4 (BM25 score 3.65) and the reporting sentence on line 3 (0.57, just
above the 0.5 threshold). Mapped one citation at a time they are `POL-001:3-3` and `POL-001:4-4`,
but KA-5 expects `POL-001:3-4`, so it would fail `citation_verified`. The options:

1. Merge per document: map all of an answer's citations to one document to a single line range,
   from the first cited line to the last (`POL-001:3-4`).
2. Change KA-5's expectation to `POL-001:3-3;POL-001:4-4`.
3. Raise the threshold so only the thousands sentence comes back; the expectation would still
   need changing to `POL-001:4-4`.

**Resolution:** Option 1, chosen by the user on 2026-12-20 and built in Step 21 as
`CitationChecker.logical_locations`. The possible
gap: the merged range runs from the first cited line to the last, so if a document's cited
sentences were not next to each other (say lines 3 and 7), the logical location `3-7` would also
cover lines 4 to 6, which no citation names, and `citation_verified` could not tell. Today every
cited range in the sample data touches the next, so nothing is hidden. Each citation is still
checked on its own by the independent verifier, so a wrong quote or line fails whatever the
merge does; only the comparison with `expected_locations` uses the merged range.

## Decision 22: Whether answer validation shares the eval's number checker

**Status:** resolved

2026-12-20, while planning Step 23. Section 13.1 rules 2 and 3 (no number in an exposure
explanation that code did not compute, no stated zero unless the total is zero) are already
applied by the eval's must-not-ship checks in `evaluation/must_not_ship.py`. The run now needs
them too. The options:

1. Move the number parsing into one shared module that both the run and the eval call.
2. Give the run its own module, `harness/explanation_numbers.py`, and leave the eval's copy as
   it is.

**Resolution:** Option 2. The must-not-ship module says it applies the rule on its own because
the eval must not trust the code it grades, the same reason the citation verifier re-reads files
without the project's loaders (section 13.2). If both called one module, a bug in it would let a
bad explanation through the run and past the eval together. The cost is two small parsers of the
same number formats, and each has its own tests.

## Decision 23: How the project gets the Mistral key

**Status:** resolved

2026-12-20, while planning lesson 5. Section 18 of the architecture reads `MISTRAL_API_KEY`
inside the one `Settings` class with `env_file=".env"`, and ships a `.env.example` with an empty
key line. The user keeps API keys out of every shell on purpose: a wrapper,
`~/.local/bin/with-mistral`, sets the key for one command only, as described in
`agent-setup/skills/running-commands-with-the-mistral-api-key`. That setup only works if the
code reads the key from the environment and nowhere else, because a `.env` fallback would let a
command run without the wrapper.

**Resolution:** Follow the wrapper setup, for this project only, as the user asked on
2026-12-20. The key gets its own module, `mistral_settings.py`, adapted from the skill:
`require_mistral_key()` reads only the environment and exits with a message naming
`with-mistral` when the key is missing. `config.py` keeps the other settings under the
`SHEET_RAG_` prefix with no `.env` file. `.env.example` stays, as the user asked, but lists the
key only as a comment pointing at `with-mistral`. Every command that needs
the model (`ask`, `evaluate --live`, `pytest -m live`) runs behind
`~/.local/bin/with-mistral`, and the README lists each one with that prefix. The architecture
document stays as written (Decision 6); this entry records the departure. Only the Mistral key
is needed: nothing in the design calls OpenAI, and even lesson 8's optional judge and embeddings
use Mistral.

## Decision 24: Which structured-output mode the client asks for

**Status:** resolved

2026-12-20, from Step 28's findings. Mistral offers JSON mode (`json_object`) and a JSON schema
(`json_schema`, optionally strict).

**Resolution:** Strict `json_schema`, with the schema generated from the contract models
(`ToolCall` for routing, `DraftAnswer` for explaining), so the prompt and the validator cannot
drift apart. A live probe showed strict mode accepting both schemas. The run loop still
validates every reply with Pydantic, and a reply that fails gets the usual repair.

## Decision 25: Keep `mistral-medium-3-5` although Mistral's documentation marks it deprecated

**Status:** resolved

2026-12-20, from Step 28's findings. The architecture names `mistral-medium-3-5`. Mistral's
model page says it has been deprecated since 2026-10-31, will retire on 2027-04-30, and that new
work should use Mistral Large 4. The live API does not mark it deprecated (`deprecation: null`)
and serves it as an alias of `mistral-medium-latest`. The options:

1. Keep `mistral-medium-3-5` as the default, as the architecture says, and switch before
   2027-04-30.
2. Move the default to Mistral Large 4 now, at a higher price per token.
3. Use `mistral-medium-latest`, which follows Mistral's current medium model but makes runs
   harder to compare over time.

The model is a setting (`SHEET_RAG_MODEL`), so any choice is a one-line change, and lesson 5
goes ahead with option 1 meanwhile.

**Resolution:** Option 1, chosen by you on 2026-12-20: keep `mistral-medium-3-5` as the
default. It must be switched before it retires on 2027-04-30.

## Decision 26: How to catch a formula with no cached value

**Status:** unresolved

2026-12-20, from Step 43's findings. Docling reads workbooks with openpyxl's `data_only=True`.
A formula with no cached value comes through as an empty cell, so it looks exactly like a blank
cell. Section 15.4 expects `formula_uncached.xlsx` to fail ingestion with the cell named. The
options:

1. The XLSX loader opens the workbook once with openpyxl (`data_only=False`) to list formula
   cells, and fails on any formula cell inside a loaded range whose Docling text is empty. That
   gives `sources` its first use of openpyxl, which the TID251 rule currently forbids.
2. The check runs in `evaluation` after ingestion, next to the openpyxl citation check. Ingestion
   would then store an empty value, and only the eval would fail.
3. Accept the limit. The uncached cell is an empty value, which the typed schemas already reject
   (`<column> is empty`), but the error would not say it was a formula.

This matters only for lesson 7's trap, so lesson 6 goes ahead without it.

**Resolution:** None.

## Decision 27: Blank rows inside a table split it in Docling

**Status:** unresolved

2026-12-20, from Step 43's findings. Docling ends a table at a fully blank row, so a sheet whose
table has a blank row inside it arrives as two or more tables. The rows below the gap become a
separate table whose first row is flagged as a header. Section 15.4 expects `blank_rows.xlsx` to
load with the blank rows reported, not loaded. The options:

1. When the manifest names a sheet with no `range`, the loader joins tables in the sheet that
   line up: same columns (`bbox.l` and `bbox.r`), separated only by blank rows. It reports the
   blank rows between them.
2. Require a `range` for such sheets and join every table inside it. This is more explicit, but
   the manifest has to know about the gap.
3. Fail with a clear error naming the sheet and the gap.

This matters only for lesson 7's trap. `practice.xlsx` has no blank rows, so lesson 6 goes ahead
without it.

**Resolution:** None.

## Decision 28: How the store keeps XLSX provenance

**Status:** resolved

2026-12-20, Step 46. This settles what Decision 16 left for lesson 6. The store wrote an XLSX
row's cell range only once it was verified, and joined the cells with unescaped commas. A
table-level row therefore had no range to give `XlsxLocation`, and a cell holding a comma could
not be split back. The options:

1. Add a `src_status` column (null for CSV rows). Always write `src_range` for XLSX rows, and
   write the cell values to `src_text` as a JSON array.
2. Keep section 10's six columns, and pack the status and cells into `src_text` as a JSON
   object.
3. Escape commas in the joined text, and work out the status from the loader's version.

Option 1 adds a seventh provenance column to section 10's list, so it departs from the
architecture. Each column still holds one plain fact, and the CSV rows are unchanged apart from
a null status.

**Resolution:** Option 1. Every business table has `src_status`. An XLSX row stores its range
whatever its status, and stores its cells as a JSON array (non-ASCII kept as is). Step 47 reads
the new column back into the citation. The cited quote is the cells joined with commas, as the
CSV line would read; it is display text, never parsed back.

## Decision 29: Whether ingest and evaluate build `practice.xlsx` when it is missing

**Status:** resolved

2026-12-20, Step 48. `sources.xlsx.toml` points at `artifacts/fixtures/xlsx/practice.xlsx`.
That workbook is generated from `data/` into the gitignored `artifacts/` folder, so a fresh clone
does not have it. Until `sheet-rag fixtures build` has run, XLSX ingestion fails with "file not
found" for every table, and the XLSX eval scores 0/11 (Decision 18). The options:

1. `ingest` and `evaluate` build any missing fixture that a manifest names before loading it,
   and say so in their output. The XLSX eval then works on a fresh clone with one command.
2. Keep building by hand. The README tells readers to run `sheet-rag fixtures build` first, and
   the "file not found" error says what to run.
3. Commit `practice.xlsx` to the repository, outside `artifacts/`. It could then drift from
   `data/`, which option 1 rules out by construction.

Option 1 means a command quietly writes a file the user did not ask for, though only into
`artifacts/`, from read-only data. Until this is settled, Step 48 keeps option 2's behavior and
the tests build the workbook themselves.

**Resolution:** Option 1, chosen by you on 2026-12-20. `ingest` and `evaluate` build a
missing known fixture that the manifest names, from `data/` next to the manifest, and print
what they built. An existing workbook is never rebuilt. This is Step 49.


## Decision 30: XLSX cell ranges are marked `verified`

**Status:** resolved

2026-12-20, Step 51. Section 7.2 allows `provenance_status="verified"` only once the loader's
cell ranges match the openpyxl oracle for every row. The evidence: `test_xlsx_oracle.py` ingests
`practice.xlsx` and re-reads every row read, the 11 loaded and the dropped duplicate, with
openpyxl through the citation check (`verify_location`). All 12 match cell by cell. Because every
practice table starts at A1, where an offset error would not show, a second workbook puts a
title on row 1 and two tables at C3 and G3 with a blank column between. Both tables' ranges
match too. That confirms Step 43's coordinate rule (worksheet row = `bbox.t` + row offset + 1,
column = `bbox.l` + column offset + 1). The options were to mark the ranges `verified` now, or
keep `table_level` until lesson 7's traps have run.

**Resolution:** Mark them `verified` now. The oracle test stays in the suite, so a change in
Docling's coordinates or in the loader fails it rather than silently mislabeling rows. Lesson
7's trap scenarios check their own ranges against openpyxl as well. An XLSX label now names its
range (`practice.xlsx!exposures!A3:E3`).

## Decision 31: Skip Steps 59 to 69 and go on from Step 70

**Status:** resolved

2026-12-20, after Step 58. You asked to skip everything before Step 70 and go on from there.
That skips the rest of lesson 7's trap workbooks (Steps 59 to 67), and two of lesson 8's
optional steps: the comparison of Docling's CSV input with the native loader (Step 68) and the
hold-out cases (Step 69). Steps 70 to 81 need nothing from them: they build only on the eval, the
reports, Step 56's `report` command, and each other. Step 78 would have judged vector search on
the labeled policy cases KA-5 and X-5 (it was later skipped by Decision 33). Hold-out cases would
have added cases the prompts were not tuned on, so without them that judgment would rest on two
tuned cases. Step 82 checks section 22's list, which
includes "every XLSX trap passes or fails explicitly as expected", so that item cannot pass
while the traps are skipped. No reordering step is needed.

**Resolution:** Steps 59 to 69 stay in the log as `not-started`, each with a note pointing here,
and can be picked up later in any order (Steps 61 and 64 still wait on Decisions 27 and 26). Work
goes on from Step 70. Step 82 reports the trap item, lesson 7's findings and the hold-out cases as
deferred, not as passing, and the README's limitations say lesson 7 is incomplete. The trap
harness from Step 58 stays in the suite with its one trap.

## Decision 32: How embedding vectors are stored and compared

**Status:** resolved

2026-12-20, Step 70. Lesson 8's vector search needs a store for the policy-passage vectors and a
way to rank passages by similarity. The probe of the live API found that `mistral-embed` returns
1024-dimension vectors of unit length, so cosine similarity is an inner product. The corpus is
the policy sentences: a few dozen at most. The options:

1. Plain Python: a JSON cache of vectors under the gitignored `artifacts/`, and a dot product in
   a generator. No new dependency.
2. DuckDB: a `FLOAT[1024]` column and `array_cosine_similarity`. No new dependency, but it ties
   the policy index to the database, which holds only the spreadsheet tables.
3. FAISS: an `IndexFlatIP` over normalized vectors, saved as files, following
   `agent-setup/vectorstore.py`. Two dependencies (`faiss-cpu`, and numpy made direct).

I first resolved this as option 1, for the corpus size. You then asked for FAISS, with the
vectors saved in the repository, like `agent-setup/vectorstore.py`.

**Resolution:** Option 3, chosen by you on 2026-12-20. The index is saved as `index.faiss` and
`chunks.json` under `indexes/policies/<model>/` and committed, so a fresh clone needs no API call
to embed the passages. The store is adapted from `vectorstore.py`, not imported from it, because
the package must be self-contained. It drops the LangChain base class (LangChain is not a
dependency) and takes vectors rather than texts, so the Mistral call stays in the client.
`chunks.json` holds citations, text hashes, the model id and the dimension, but no text. Loading
refuses an index that no longer matches the policies or the model, and a test fails when the
committed index is stale (Steps 71 to 73). Query texts are embedded at search time and not
cached: one small call per live query.

## Decision 33: Keep both BM25 and vector search, without an eval to choose

**Status:** resolved

2026-12-20, after Step 71. Section 21 says to add `mistral-embed` vector search next to BM25 and
"keep it only if the eval report shows a retrieval gain on labeled cases". Step 78 (numbered 75
when you asked) was planned to run that comparison and keep or drop the vector code. You asked to
skip it and keep both
BM25 and vector search, for demonstration. This departs from the architecture, which is left as
written (Decision 6).

**Resolution:** Step 78 is skipped. Steps 74 to 77 keep all three retrieval settings (`bm25`,
`vector`, `hybrid`), with `bm25` as the default, so the scripted eval and the recorded scores
are unchanged. Each report records the retrieval it used, so a run of each setting can still be
compared with `sheet-rag report` as a demonstration, without deciding anything. The README does
not claim that vector search improves retrieval, because no eval has measured it.
