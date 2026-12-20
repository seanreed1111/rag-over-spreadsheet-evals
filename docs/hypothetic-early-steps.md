# Hypothetical early steps: how the first commits could have been split

The first five commits of this repo each changed far more than the step limit adopted later
([Decision 14 and 15](DECISIONS.md), commit `55acff0`): **at most 5 Python files and 500 changed
lines per step**, ideally one module with its tests. This document reviews those commits and shows
a sequence of small steps that would have produced the same code, each under the limit. Each step
starts with a prompt that a weak coding agent could follow to do it.

## Contents

<!-- toc:start -->
- [Counting rules](#counting-rules)
- [The oversized commits](#the-oversized-commits)
- [Patterns that made the commits large](#patterns-that-made-the-commits-large)
- [How to use the prompts](#how-to-use-the-prompts)
- [Commit 05b558a: sample data, architecture docs, .gitignore](#commit-05b558a-sample-data-architecture-docs-gitignore)
  - [Step A1: Project gitignore from the template](#step-a1-project-gitignore-from-the-template)
  - [Step A2: Sample data](#step-a2-sample-data)
  - [Step A3: Architecture v2, sections 1 to 6](#step-a3-architecture-v2-sections-1-to-6)
  - [Step A4: Architecture v2, sections 7 to 10](#step-a4-architecture-v2-sections-7-to-10)
  - [Step A5: Architecture v2, sections 11 to 16](#step-a5-architecture-v2-sections-11-to-16)
  - [Step A6: Architecture v2, sections 17 to 24](#step-a6-architecture-v2-sections-17-to-24)
- [Commit 14ba4d9: project scaffold (step 1)](#commit-14ba4d9-project-scaffold-step-1)
  - [Step B0: Steps log and decisions log](#step-b0-steps-log-and-decisions-log)
  - [Step B1: uv init with Hatchling](#step-b1-uv-init-with-hatchling)
  - [Step B2: Tool config and the smoke test](#step-b2-tool-config-and-the-smoke-test)
  - [Step B3: CLI entry point](#step-b3-cli-entry-point)
- [Commit 06da7a4: contracts, eval loader, stub harness (step 2, lesson 1)](#commit-06da7a4-contracts-eval-loader-stub-harness-step-2-lesson-1)
  - [Step C0: Add pydantic](#step-c0-add-pydantic)
  - [Step C1: Contracts part 1, statuses, locations and citations](#step-c1-contracts-part-1-statuses-locations-and-citations)
  - [Step C2: Contracts part 2, source rows, requests, tool calls and evidence](#step-c2-contracts-part-2-source-rows-requests-tool-calls-and-evidence)
  - [Step C3: Contracts part 3, the draft and final answer](#step-c3-contracts-part-3-the-draft-and-final-answer)
  - [Step C4: Contracts part 4, eval models](#step-c4-contracts-part-4-eval-models)
  - [Step C5: Eval case files and the case loader](#step-c5-eval-case-files-and-the-case-loader)
  - [Step C6: Per-stage scoring](#step-c6-per-stage-scoring)
  - [Step C7: The JSON eval report](#step-c7-the-json-eval-report)
  - [Step C8: Stub harness](#step-c8-stub-harness)
  - [Step C9: The evaluate command](#step-c9-the-evaluate-command)
  - [Step C10: Lesson 1 exit counts in the architecture](#step-c10-lesson-1-exit-counts-in-the-architecture)
  - [Step C11: README for lesson 1](#step-c11-readme-for-lesson-1)
- [Commit 7cb0b31: load and validate the CSVs (step 3, lesson 2)](#commit-7cb0b31-load-and-validate-the-csvs-step-3-lesson-2)
  - [Step D1: Sources manifest](#step-d1-sources-manifest)
  - [Step D2: Format detection](#step-d2-format-detection)
  - [Step D3: CSV loader with line provenance](#step-d3-csv-loader-with-line-provenance)
  - [Step D4a: Unit table](#step-d4a-unit-table)
  - [Step D4b: Typed table schemas](#step-d4b-typed-table-schemas)
  - [Step D5: Ingest validation](#step-d5-ingest-validation)
  - [Step D6a: Add duckdb](#step-d6a-add-duckdb)
  - [Step D6: DuckDB store](#step-d6-duckdb-store)
  - [Step D7: Ingestion pipeline and report](#step-d7-ingestion-pipeline-and-report)
  - [Step D8: Independent CSV citation verifier](#step-d8-independent-csv-citation-verifier)
  - [Step D9: The ingest and inspect commands](#step-d9-the-ingest-and-inspect-commands)
  - [Step D10: Evaluate scores parse from a real ingestion](#step-d10-evaluate-scores-parse-from-a-real-ingestion)
  - [Step D11: README for lesson 2](#step-d11-readme-for-lesson-2)
- [Totals](#totals)
- [Rules this suggests](#rules-this-suggests)
- [Open questions](#open-questions)
<!-- toc:end -->

## Counting rules

- **Files:** only Python (`.py`) files count, empty `__init__.py` files included. Data, docs,
  config (`pyproject.toml`, `sources.toml`), lock files and `.gitkeep` files do not.
- **Lines:** added plus deleted lines from `git show --numstat`, in every file except the three
  bookkeeping files from Decision 15 (`docs/steps_log.md`, `docs/DECISIONS.md`,
  `.beads/issues.jsonl`). Where a file would be split, its share is an estimate (marked `~`).

## The oversized commits

| Commit | Message | Python files | Lines (counted) |
| --- | --- | ---: | ---: |
| `e00f1fe` | bd init: initialize beads issue tracking | 0 | 544 |
| `05b558a` | Add sample data, architecture docs and project .gitignore | 0 | 3,245 |
| `14ba4d9` | feat: scaffold sheet-rag project (step 1) | 23 | 3,192 (204 without `uv.lock`) |
| `06da7a4` | feat: contracts, eval loader and stub harness (step 2, lesson 1) | 13 | 1,590 |
| `7cb0b31` | feat: load and validate the CSVs (step 3, lesson 2) | 21 | 1,695 |

`e00f1fe` is left alone: every file in it was written by `bd init`, not by hand, and it is
reviewed by checking that it matches what `bd init` produces. `05b558a` has no Python files, so
only its line count is over the limit. The other three are over on both counts.

From `55acff0` on, every step stayed under 500 lines, and the same work that took one commit per
lesson took three to six commits per lesson. Lesson 3 alone became Steps 4 to 16.

## Patterns that made the commits large

1. **A whole lesson was treated as one step.** Steps 2 and 3 each covered a full lesson, so each
   commit crossed four or five modules (contracts, evaluation, harness, CLI; or sources, ingest,
   evaluation, CLI).
2. **Dependencies were added before they were needed.** Step 1 ran `uv add` for all nine runtime
   dependencies, including `docling`, `torch` and `torchvision`, which are first used in lesson 6.
   That put a 2,988-line `uv.lock` into the scaffold commit and hid the 204 hand-written lines.
3. **Empty packages were created ahead of their code.** Step 1 created eight subpackages with
   their `tests/`, `bdd/` and `steps/` folders: 19 empty `__init__.py` files that changed nothing
   a reviewer could check, but counted as 19 Python files.
4. **Test files covered more than one module.** `test_schemas_and_units.py` and
   `test_pipeline_and_store.py` tied two modules together, so the modules could not be committed
   apart.
5. **Large documents were added in one piece.** The two architecture documents were 2,794 lines,
   and one of them (v1) was already marked deprecated when it was committed. They count toward
   no file limit, but they are far over the line limit.
6. **README and docs updates rode along with code.** Each feature commit also rewrote the README
   and the architecture document.

## How to use the prompts

Each step below starts with a prompt for a weak coding agent: one that follows instructions
literally, does not plan ahead and fills gaps by guessing. The prompts are written so there is
little to guess. Each one names every file to touch, the names to use, the tests to write, the
commands to run and the commit message. Where the content already exists in the architecture
document, the prompt points to the section instead of restating it, and tells the agent not to add
anything the section does not list.

Paste this common preamble before every prompt. Steps A1 to B1 run before the tooling exists, so
the preamble tells the agent to skip the checks that are not set up yet.

```text
You are working in the repository tutorials/2026-12-20-rag-over-spreadsheet-evals.
The Python package is sheet_rag (distribution name sheet-rag), src layout, built with uv and
Hatchling, Python 3.12 or newer.

Rules:
- Change only the files the task lists. If another file seems to need a change, stop and tell me
  which file and why. Do not change it.
- Add or remove dependencies only with uv: `uv add <pkg>`, `uv add --dev <pkg>`, `uv remove <pkg>`.
  Run `date +%F` first. Never edit dependency lists in pyproject.toml by hand. Never use `uv pip`.
- Imports are absolute and name the package: `from sheet_rag.contracts.models import Citation`.
  No relative imports, no sys.path changes, no running modules by file path.
- Tests go in the `tests/` package next to the module they test (for src/sheet_rag/ingest/x.py:
  src/sheet_rag/ingest/tests/test_x.py). Every tests/ folder has an empty __init__.py.
- Pydantic v2 APIs only: model_validate, model_dump, model_dump_json, ConfigDict,
  field_validator, model_validator. Never .dict(), .json(), parse_obj, class Config, @validator.
- Every function, method and class has type hints and a one-line docstring. Do not use Any,
  `# type: ignore` or `# noqa` unless the task says so.
- Any fake API key or secret must contain FAKEFAKEFAKE.

Before you start:
- Run `bd list --json` and find the open issue whose title starts with this step's id (for
  example "C3:"). Claim it with `bd update <id> --claim`. If there is none, stop and tell me.

When the work is written:
1. If pyproject.toml has [tool.ruff], run `uv run ruff format` and `uv run ruff check`. If it has
   [tool.ty], run `uv run ty check`. If src/sheet_rag has a tests/ folder, run `uv run pytest`.
   Fix every failure in the files you were given. Never turn off a rule to make a check pass.
2. Run `git status --short` and `git diff --shortstat`. Count the .py files you added or changed,
   and the changed lines outside docs/steps_log.md, docs/DECISIONS.md and .beads/issues.jsonl.
   If that is more than 5 .py files or more than 500 lines, stop and tell me. Do not commit.
3. If docs/steps_log.md exists, set this step's status to `done` and update its Contents list.
4. Run `bd close <id> --reason "<one line on what was done>"` and
   `bd export -o .beads/issues.jsonl`.
5. Stage only the files you changed, plus docs/steps_log.md and .beads/issues.jsonl, and commit
   with the message the task gives. End the message with the project's Co-Authored-By line.
6. Reply with: the files you changed, the output of each check, the shortstat, and anything you
   were unsure about.
```

## Commit 05b558a: sample data, architecture docs, .gitignore

No Python files, 3,245 lines. 2,794 of those lines are the two architecture documents, so the
split here is driven by lines alone.

| Step | Contents | Python files | Lines |
| --- | --- | ---: | ---: |
| A1 | `.gitignore` from the Python template | 0 | 302 |
| A2 | The sample data in `data/` | 0 | 149 |
| A3 | Architecture v2, sections 1 to 6 | 0 | ~400 |
| A4 | Architecture v2, sections 7 to 10 | 0 | ~366 |
| A5 | Architecture v2, sections 11 to 16 | 0 | ~335 |
| A6 | Architecture v2, sections 17 to 24 | 0 | ~251 |

**Architecture v1 (1,442 lines) is left out.** It was deprecated before it was committed and
pointed readers to v2. If its history matters, keep it outside the repo, or commit it as a single
verbatim import under an explicit exception (see [Open questions](#open-questions)).

### Step A1: Project gitignore from the template

**Prompt:**

```text
Task A1: replace the project .gitignore with a copy of the Python template.

1. Read the current .gitignore. It holds a few lines that `bd init` appended. Write them down.
2. Copy ~/.claude/templates/gitignore/python.gitignore to .gitignore, byte for byte. If the
   template does not exist, stop and tell me. Do not write one from memory.
3. At the end of the file, below the line "Project-specific entries", add:
   - a heading comment "# beads (added by bd init)" followed by the lines from step 1, unchanged;
   - a heading comment "# Generated eval and ingestion reports" followed by `/artifacts/`.
4. Do not remove or change any template line.
5. Check that none of these is ignored, running one command per path:
   `git check-ignore -v uv.lock`, then the same for .python-version, pyproject.toml,
   .env.example, .vscode/settings.json and .beads/issues.jsonl. Each must print nothing. The files
   do not need to exist yet. If any is ignored, stop and tell me which template line matched.
6. Check that `git check-ignore -v artifacts/reports/x.json` prints the /artifacts/ line.

Commit message: "chore: project .gitignore from the Python template"
```

**Result:** 1 file, 302 lines, no Python files. A reviewer reads it as a diff against the
template, which is about 10 lines.

### Step A2: Sample data

**Prompt:**

```text
Task A2: add the sample data, unchanged.

The ten files are in the staging folder I gave you. Copy them into the repository with these
paths, without editing their contents:
  data/exposures.csv, data/counterparty_map.csv, data/snapshots.csv, data/user_desks.csv,
  data/known_answers.csv, data/policies/POL-001.md, data/policies/POL-002.md,
  data/policies/POL-003.md, data/practice-brief.md, data/README.md

Then check, and report each result:
1. `cmp <staging file> <repo file>` prints nothing for every file.
2. Every CSV opens with Python's csv module and every row has as many fields as its header:
   `uv run --no-project python -c "import csv,sys; [print(p, {len(r) for r in csv.reader(open(p, newline=''))}) for p in sys.argv[1:]]" data/*.csv`
   Each file must print a set with one number in it.
3. Every file named in data/README.md exists.
4. `git check-ignore -v <path>` prints nothing for each of the ten files (one command per path).

Do not fix anything you think is wrong in the data. Some rows are traps on purpose
(data/README.md lists them). Report it instead.

Commit message: "data: synthetic credit-exposure sample data and known answers"
```

**Result:** 10 files, 149 lines, no Python files. The tables, policies and `data/README.md` are
reviewed against each other, so they stay in one commit.

### Step A3: Architecture v2, sections 1 to 6

**Prompt:**

```text
Task A3: start docs/spreadsheet-rag-architecture-v2.md from the draft.

The draft is <staging>/spreadsheet-rag-architecture-v2.md. Create
docs/spreadsheet-rag-architecture-v2.md holding the draft from its first line up to, but not
including, the line that starts with "## 7. Contracts". This covers the title, the Contents list
and sections 1 to 6.

Do not edit the text. Keep the whole Contents list, including entries for sections 7 to 24 that
are not in the file yet.

Check: `diff <(sed -n '1,/^## 7\. Contracts/p' <draft> | sed '$d') docs/spreadsheet-rag-architecture-v2.md`
prints nothing.

Commit message: "docs: architecture v2, sections 1-6 (scope, data, goals, architecture, stack, layout)"
```

**Result:** 1 file, ~400 lines.

### Step A4: Architecture v2, sections 7 to 10

**Prompt:**

```text
Task A4: append sections 7 to 10 to docs/spreadsheet-rag-architecture-v2.md.

From the draft <staging>/spreadsheet-rag-architecture-v2.md, copy the lines from "## 7. Contracts"
up to, but not including, "## 11. Tools", and append them to the end of the file. Do not edit
the text and do not change the lines already in the file.

Check: the file now equals the draft up to the line before "## 11. Tools":
`diff <(sed -n '1,/^## 11\. Tools/p' <draft> | sed '$d') docs/spreadsheet-rag-architecture-v2.md`
prints nothing.

Commit message: "docs: architecture v2, sections 7-10 (contracts, sources, validation, storage)"
```

**Result:** 1 file, ~366 lines.

### Step A5: Architecture v2, sections 11 to 16

**Prompt:**

```text
Task A5: append sections 11 to 16 to docs/spreadsheet-rag-architecture-v2.md.

From the draft, copy the lines from "## 11. Tools" up to, but not including, "## 17. CLI", and
append them. Do not edit the text and do not change the lines already in the file.

Check: `diff <(sed -n '1,/^## 17\. CLI/p' <draft> | sed '$d') docs/spreadsheet-rag-architecture-v2.md`
prints nothing.

Commit message: "docs: architecture v2, sections 11-16 (tools, run loop, validation, injection, eval, testing)"
```

**Result:** 1 file, ~335 lines.

### Step A6: Architecture v2, sections 17 to 24

**Prompt:**

```text
Task A6: append the rest of the draft to docs/spreadsheet-rag-architecture-v2.md.

From the draft, copy the lines from "## 17. CLI" to the end of the file, and append them. Do not
edit the text and do not change the lines already in the file.

Checks:
1. `cmp <draft> docs/spreadsheet-rag-architecture-v2.md` prints nothing.
2. Every link in the Contents list points to a heading that now exists in the file.

Commit message: "docs: architecture v2, sections 17-24 (CLI, config, security, lessons, done)"
```

**Result:** 1 file, ~251 lines.

## Commit 14ba4d9: project scaffold (step 1)

23 Python files, 3,192 lines; without `uv.lock`, 204 lines. The bulk is the lock file and 19
empty `__init__.py` files.

| Step | Contents | Python files | Lines |
| --- | --- | ---: | ---: |
| B0 | Steps log and decisions log | bookkeeping | (~120) |
| B1 | `uv init` with Hatchling | 1 | ~50 |
| B2 | Tool config, dev dependencies, smoke test | 3 | ~140 + lock |
| B3 | CLI entry point | 2 | ~30 + lock |

What moves out of the scaffold:

- **Each runtime dependency is added just before the step that first imports it**, in its own
  small commit (`pyproject.toml` and `uv.lock` only): `pydantic` before C1, `duckdb` before D6,
  `rank-bm25` before Step 18, `pydantic-settings` before Step 29, `httpx` before Step 32, and
  `docling`, `torch`, `torchvision` (with the CPU-only index in `[tool.uv]`) at the start of
  lesson 6. These commits have no Python files, so the file limit never applies to them, but the
  lock diff is kept out of feature commits: a commit whose only change is "add X" is easy to
  review, and the feature commit's line count stays honest.
- **Each subpackage is created with its first module**: `contracts` in C1, `evaluation` in C5,
  `harness` in C8, `sources` in D1, `ingest` in D4a, `tools` in Step 5, `model` in Step 6, and the
  `bdd/`, `steps/` and `features/` folders in Step 16, the first BDD step.
- `.env.example` goes in with the settings step (Step 29), which is where it was kept in
  `f6c269f`.

### Step B0: Steps log and decisions log

**Prompt:**

```text
Task B0: start docs/steps_log.md and docs/DECISIONS.md.

1. Read agent-setup/steps-log-and-decisions-log.md in the parent workspace
   (/home/seanr/python-programs-linux/agent-setup/). Follow its skeletons exactly.
2. Create docs/steps_log.md. Add one "## Step <id>: <title>" entry for each of B1, B2, B3 and
   C0 to C11, in that order, each with "**Status:** not-started". Take the title, the files and
   the estimated lines of each step from docs/hypothetic-early-steps.md (this plan). Write each
   entry as two or three sentences of prose: what the step does, which files it touches, and its
   estimated size. No tables.
3. Create docs/DECISIONS.md from the skeleton, with no decisions yet.
4. Build the Contents list of both files, between <!-- toc:start -->
- [Counting rules](#counting-rules)
- [The oversized commits](#the-oversized-commits)
- [Patterns that made the commits large](#patterns-that-made-the-commits-large)
- [How to use the prompts](#how-to-use-the-prompts)
- [Commit 05b558a: sample data, architecture docs, .gitignore](#commit-05b558a-sample-data-architecture-docs-gitignore)
  - [Step A1: Project gitignore from the template](#step-a1-project-gitignore-from-the-template)
  - [Step A2: Sample data](#step-a2-sample-data)
  - [Step A3: Architecture v2, sections 1 to 6](#step-a3-architecture-v2-sections-1-to-6)
  - [Step A4: Architecture v2, sections 7 to 10](#step-a4-architecture-v2-sections-7-to-10)
  - [Step A5: Architecture v2, sections 11 to 16](#step-a5-architecture-v2-sections-11-to-16)
  - [Step A6: Architecture v2, sections 17 to 24](#step-a6-architecture-v2-sections-17-to-24)
- [Commit 14ba4d9: project scaffold (step 1)](#commit-14ba4d9-project-scaffold-step-1)
  - [Step B0: Steps log and decisions log](#step-b0-steps-log-and-decisions-log)
  - [Step B1: uv init with Hatchling](#step-b1-uv-init-with-hatchling)
  - [Step B2: Tool config and the smoke test](#step-b2-tool-config-and-the-smoke-test)
  - [Step B3: CLI entry point](#step-b3-cli-entry-point)
- [Commit 06da7a4: contracts, eval loader, stub harness (step 2, lesson 1)](#commit-06da7a4-contracts-eval-loader-stub-harness-step-2-lesson-1)
  - [Step C0: Add pydantic](#step-c0-add-pydantic)
  - [Step C1: Contracts part 1, statuses, locations and citations](#step-c1-contracts-part-1-statuses-locations-and-citations)
  - [Step C2: Contracts part 2, source rows, requests, tool calls and evidence](#step-c2-contracts-part-2-source-rows-requests-tool-calls-and-evidence)
  - [Step C3: Contracts part 3, the draft and final answer](#step-c3-contracts-part-3-the-draft-and-final-answer)
  - [Step C4: Contracts part 4, eval models](#step-c4-contracts-part-4-eval-models)
  - [Step C5: Eval case files and the case loader](#step-c5-eval-case-files-and-the-case-loader)
  - [Step C6: Per-stage scoring](#step-c6-per-stage-scoring)
  - [Step C7: The JSON eval report](#step-c7-the-json-eval-report)
  - [Step C8: Stub harness](#step-c8-stub-harness)
  - [Step C9: The evaluate command](#step-c9-the-evaluate-command)
  - [Step C10: Lesson 1 exit counts in the architecture](#step-c10-lesson-1-exit-counts-in-the-architecture)
  - [Step C11: README for lesson 1](#step-c11-readme-for-lesson-1)
- [Commit 7cb0b31: load and validate the CSVs (step 3, lesson 2)](#commit-7cb0b31-load-and-validate-the-csvs-step-3-lesson-2)
  - [Step D1: Sources manifest](#step-d1-sources-manifest)
  - [Step D2: Format detection](#step-d2-format-detection)
  - [Step D3: CSV loader with line provenance](#step-d3-csv-loader-with-line-provenance)
  - [Step D4a: Unit table](#step-d4a-unit-table)
  - [Step D4b: Typed table schemas](#step-d4b-typed-table-schemas)
  - [Step D5: Ingest validation](#step-d5-ingest-validation)
  - [Step D6a: Add duckdb](#step-d6a-add-duckdb)
  - [Step D6: DuckDB store](#step-d6-duckdb-store)
  - [Step D7: Ingestion pipeline and report](#step-d7-ingestion-pipeline-and-report)
  - [Step D8: Independent CSV citation verifier](#step-d8-independent-csv-citation-verifier)
  - [Step D9: The ingest and inspect commands](#step-d9-the-ingest-and-inspect-commands)
  - [Step D10: Evaluate scores parse from a real ingestion](#step-d10-evaluate-scores-parse-from-a-real-ingestion)
  - [Step D11: README for lesson 2](#step-d11-readme-for-lesson-2)
- [Totals](#totals)
- [Rules this suggests](#rules-this-suggests)
- [Open questions](#open-questions)
<!-- toc:end -->, with
   the TOC script that agent-setup/steps-log-and-decisions-log.md names.
5. For each step entry, create a beads issue: `bd create "<id>: <title>" -t task -p 2`.

No code changes, so skip the ruff, ty and pytest checks.

Commit message: "docs: steps log and decisions log, with steps B1 to C11 planned"
```

**Result:** bookkeeping only. It makes the plan reviewable before any code exists.

### Step B1: uv init with Hatchling

**Prompt:**

```text
Task B1: create the Python project with uv.

1. Run `uv init --package --build-backend hatch --name sheet-rag --python 3.12`.
2. In pyproject.toml:
   - set description = "Evaluation-first RAG over spreadsheet (CSV/XLSX) and policy data, with citations";
   - check that requires-python is ">=3.12" and build-backend is "hatchling.build";
   - delete the [project.scripts] entry that uv init generated (step B3 adds the real one).
3. Replace the contents of src/sheet_rag/__init__.py with this single line:
   """Evaluation-first RAG over spreadsheet and policy data, with citations."""
4. Replace README.md with a title "# sheet-rag" and one paragraph saying what the project is,
   taken from section 1 of docs/spreadsheet-rag-architecture-v2.md.
5. Run `uv sync`.
6. Check: `uv run python -c "import sheet_rag; print(sheet_rag.__file__)"` prints a path ending
   in src/sheet_rag/__init__.py.
7. Check: `git status --short` shows only pyproject.toml, .python-version, README.md,
   src/sheet_rag/__init__.py, uv.lock and the bookkeeping files. If uv init created anything
   else (such as a .gitignore or .git), stop and tell me.

Commit message: "build: uv init with Hatchling and the src layout"
```

**Result:** 1 Python file, ~50 lines.

### Step B2: Tool config and the smoke test

**Prompt:**

```text
Task B2: configure ruff, ty and pytest, and add the first test.

1. Run `date +%F`, then `uv add --dev pytest pytest-bdd ruff ty`.
2. Copy these tables from /home/seanr/python-programs-linux/agent-setup/pyproject-small.toml into
   pyproject.toml, unchanged except for the package name: [tool.ruff] and its sub-tables,
   [tool.ty] and its sub-tables, [tool.pytest.ini_options], [tool.hatch.build.targets.wheel],
   [tool.hatch.build.targets.sdist], [tool.uv]. Replace the template's package name with
   sheet_rag wherever it appears (for example in known-first-party).
3. Check that the copied config has: ruff include = ["pyproject.toml", "src/**/*.py"],
   src = ["src"], ban-relative-imports = "all"; ty [tool.ty.src] include = ["src"] and every rule
   set to "error"; pytest testpaths = ["src"] and "--strict-markers"; hatch exclude =
   ["**/tests"] for both wheel and sdist; [tool.uv] package = true. If any is missing, stop and
   tell me. Do not invent values.
4. Create src/sheet_rag/tests/__init__.py (empty) and src/sheet_rag/tests/conftest.py holding
   only the docstring """Shared pytest configuration for sheet_rag tests.""".
5. Create src/sheet_rag/tests/test_smoke.py with one test,
   test_package_is_imported_from_src: it imports sheet_rag and asserts that the parent of the
   parent of sheet_rag.__file__ is a folder named "src".
6. Run the checks from the preamble. Then run `uv build` and check that neither file in dist/
   contains a tests/ folder: `unzip -l dist/*.whl | grep /tests/` and
   `tar tzf dist/*.tar.gz | grep /tests/` must both print nothing.

Commit message: "build: ruff, ty and pytest config with a smoke test"
```

**Result:** 3 Python files, ~140 lines plus the lock diff.

### Step B3: CLI entry point

**Prompt:**

```text
Task B3: add the sheet-rag command.

1. Run `date +%F`, then `uv add typer`.
2. Create src/sheet_rag/cli.py with:
   - a module docstring saying commands are added lesson by lesson;
   - app = typer.Typer(name="sheet-rag",
       help="Evaluation-first RAG over spreadsheet and policy data, with citations.",
       no_args_is_help=True)
   - an @app.callback() function main() -> None with the same text as its docstring, and no body.
3. In pyproject.toml add:
   [project.scripts]
   sheet-rag = "sheet_rag.cli:app"
4. Add test_cli_help_runs to src/sheet_rag/tests/test_smoke.py: invoke app with ["--help"]
   through typer.testing.CliRunner and assert the exit code is 0.
5. Run `uv sync`, then check that `uv run sheet-rag --help` exits 0 and prints the help text.

Commit message: "feat: sheet-rag CLI entry point"
```

**Result:** 2 Python files, ~30 lines plus the lock diff.

## Commit 06da7a4: contracts, eval loader, stub harness (step 2, lesson 1)

13 Python files, 1,590 lines. `contracts/models.py` (401 lines) and its tests (152) were over the
line limit on their own, so the models are split along the architecture document's own sections.

| Step | Contents | Python files | Lines |
| --- | --- | ---: | ---: |
| C0 | `uv add pydantic` | 0 | lock |
| C1 | Contracts part 1: statuses, locations, citations | 4 | ~185 |
| C2 | Contracts part 2: source rows, requests, tool calls, evidence | 2 | ~125 |
| C3 | Contracts part 3: the draft and final answer | 2 | ~75 |
| C4 | Contracts part 4: eval models | 2 | ~170 |
| C5 | Eval case files and the case loader | 4 | 259 |
| C6 | Per-stage scoring and shared test builders | 3 | 356 |
| C7 | The JSON eval report | 2 | 168 |
| C8 | Stub harness | 4 | 43 |
| C9 | The evaluate command | 2 | 130 |
| C10 | Architecture update for lesson 1 exit counts | 0 | 15 |
| C11 | README for lesson 1 | 0 | 66 |

### Step C0: Add pydantic

**Prompt:**

```text
Task C0: add the pydantic dependency.

1. Run `date +%F`.
2. Run `uv add pydantic`. Do not pin or cap the version.
3. Check: `uv tree --depth 1` lists pydantic, and
   `uv run python -c "import pydantic; print(pydantic.VERSION)"` prints a version starting with 2.
4. Only pyproject.toml and uv.lock may change.

Commit message: "build: add pydantic"
```

**Result:** no Python files, lock diff only.

### Step C1: Contracts part 1, statuses, locations and citations

**Prompt:**

```text
Task C1: create the contracts package with the models in architecture sections 7.1 and 7.2.

Read sections 7.1 and 7.2 of docs/spreadsheet-rag-architecture-v2.md first. Use exactly the
names, fields, types and label formats it gives. Do not add fields it does not list.

Create:
- src/sheet_rag/contracts/__init__.py (empty)
- src/sheet_rag/contracts/tests/__init__.py (empty)
- src/sheet_rag/contracts/models.py with a module docstring "Every boundary model in sheet-rag
  (architecture §7)." and, in this order:
  - type aliases: SourceFormat = Literal["csv", "xlsx"];
    TableName = Literal["exposures", "counterparty_map", "snapshots", "user_desks"];
    ToolName = Literal["lookup_exposures", "search_policy", "none"]
  - class Frozen(BaseModel) with model_config = ConfigDict(frozen=True, extra="forbid"). Every
    other model in this file subclasses Frozen.
  - Status(StrEnum) and Reason(StrEnum) with the values in section 7.1, grouped by comment into
    unanswered and failed reasons.
  - CsvLocation, XlsxLocation, PolicyLocation, each with a kind: Literal[...] field and a
    label() method. PolicyLocation has a model_validator(mode="after") that rejects
    line_end < line_start.
  - Location = Annotated[CsvLocation | XlsxLocation | PolicyLocation, Field(discriminator="kind")]
    and RowLocation = Annotated[CsvLocation | XlsxLocation, Field(discriminator="kind")]
  - Citation(source_id, location: Location, quote) with a location_label() method.
- src/sheet_rag/contracts/tests/test_models.py with at least these tests:
  - a model rejects an unknown field, and assigning to a field raises (frozen);
  - Citation.model_validate on a dict with kind "csv", "xlsx" and "policy" builds the matching
    location class;
  - PolicyLocation with line_end < line_start raises ValidationError;
  - each label() returns the format section 7.2 gives.

Commit message: "feat: contracts for statuses, locations and citations (architecture 7.1-7.2)"
```

**Result:** 4 Python files, ~185 lines.

### Step C2: Contracts part 2, source rows, requests, tool calls and evidence

**Prompt:**

```text
Task C2: add the models in architecture sections 7.3 and 7.4 to
src/sheet_rag/contracts/models.py.

Read sections 7.3 and 7.4 first and use exactly their names, fields and types. Add, after
Citation and in this order: SourceRow, Request, LookupExposuresArgs, SearchPolicyArgs,
LookupExposuresCall, SearchPolicyCall, NoToolCall, then
ToolCall = Annotated[LookupExposuresCall | SearchPolicyCall | NoToolCall, Field(discriminator="tool")]
with a comment saying this is the tool allowlist at the schema level, then Evidence and
ToolResult.

Add tests to src/sheet_rag/contracts/tests/test_models.py:
- a ToolCall with tool "delete_everything" fails validation;
- each of the three tool names builds the matching call class;
- SourceRow accepts a CsvLocation and an XlsxLocation;
- Evidence keeps its Citation.

Do not change the models added in C1.

Commit message: "feat: contracts for source rows, requests, tool calls and evidence (architecture 7.3-7.4)"
```

**Result:** 2 Python files, ~125 lines.

### Step C3: Contracts part 3, the draft and final answer

**Prompt:**

```text
Task C3: add DraftAnswer and Answer (architecture section 7.5) to
src/sheet_rag/contracts/models.py.

Read section 7.5 first. DraftAnswer has explanation, cited_source_ids and supported. Answer has
run_id, status, value (Decimal | None), unit (Literal["USD"] | None), explanation, citations,
reason and model.

Answer has a model_validator(mode="after") named _check_status_rules that enforces:
1. answered and absent need at least one citation;
2. answered and absent must not have a reason;
3. unanswered and failed need a reason;
4. only answered may have a value.
Each rule raises ValueError with a message naming the status.

Add one test per rule to test_models.py, each checking that the broken case raises
ValidationError, plus one valid answer of each of the four statuses.

Commit message: "feat: answer contract with status rules (architecture 7.5)"
```

**Result:** 2 Python files, ~75 lines. The status rules are the riskiest part of the contracts,
so they get their own commit.

### Step C4: Contracts part 4, eval models

**Prompt:**

```text
Task C4: add the eval models (architecture section 7.6) to src/sheet_rag/contracts/models.py.

Read section 7.6 and section 15.1 first. Add, in this order: RunRecord, CaseExpectation, Case,
Stage, StageResult, CaseResult, StageCount, IngestionReport, FormatRun, EvalReport. Use the
fields the sections list.

- Stage is a StrEnum with, in this order: parse, route, retrieval, status, reason, value,
  citations, citation_verified, schema_valid, completed.
- Case has a model_validator(mode="after") named _check_consistency that enforces the rules in
  section 15.1 (for example: an expected value only for an answered case).
- StageCount has a label() method returning "passed/total". Never a percentage.
- FormatRun has an optional ingestion: IngestionReport | None and a parse_ok property that is
  True only when ingestion is not None and has no errors.

Add tests to test_models.py: each Case consistency rule raises when broken; StageCount.label();
FormatRun.parse_ok with no ingestion, with errors, and with none.

Commit message: "feat: eval contracts (architecture 7.6)"
```

**Result:** 2 Python files, ~170 lines.

### Step C5: Eval case files and the case loader

**Prompt:**

```text
Task C5: add the extra eval cases and the loader that merges all case files.

1. Create evals/extra_cases.csv with the rows X-1 to X-5 from the table in section 2 of
   docs/spreadsheet-rag-architecture-v2.md, using the same columns as data/known_answers.csv.
2. Create evals/case_expectations.csv with the header
   case_id,expected_reason,expected_tool,expected_locations,fault
   and the 11 rows given in section 15.1, copied exactly.
3. Create src/sheet_rag/evaluation/__init__.py and src/sheet_rag/evaluation/tests/__init__.py
   (both empty).
4. Create src/sheet_rag/evaluation/cases.py with:
   - class CaseFileError(ValueError);
   - load_cases(known_answers: Path, extra_cases: Path, expectations: Path) -> list[Case], which
     returns one Case per row, known answers first, then extra cases, in file order.
   It raises CaseFileError when: a file has the wrong columns; a case id repeats; a case has no
   expectation row or an expectation has no case; a value is not a decimal; expected_tool is not
   a ToolName; the fault column is not empty (faults come in a later lesson).
5. Create src/sheet_rag/evaluation/tests/test_cases.py: loading the real files returns 11
   cases, KA-1 first and X-5 last; and one test per CaseFileError cause, each using small CSV
   files written to pytest's tmp_path.

Commit message: "feat: eval case files and the case loader"
```

**Result:** 4 Python files, 259 lines. The case CSVs ship with the loader whose tests are the
first check that they are well formed.

### Step C6: Per-stage scoring

**Prompt:**

```text
Task C6: score each eval case on every stage.

Read sections 15.2 and 15.6 of the architecture document first.

1. Create src/sheet_rag/tests/builders.py (test helpers shared across packages) with:
   - csv_citation(source_id="EXP-002", line=3, raw_text=<the real line 3 of data/exposures.csv>)
     -> Citation
   - failed_answer(reason=Reason.MODEL_ERROR) -> Answer
   - make_case(**overrides) -> Case: KA-1 as loaded from the case files, with any fields replaced.
2. Create src/sheet_rag/evaluation/scoring.py with:
   - score_case(case, record, *, run_format, parse_ok) -> CaseResult, which scores every Stage
     in Stage order, one private function per stage (_parse, _route, _retrieval, _status,
     _reason, _value, _citations, _citation_verified, _schema_valid, _completed). Each returns a
     StageResult with a short detail saying why it passed or failed.
   - count_stages(results) -> list[StageCount], in Stage order.
   - failure_label(case, record) -> str | None: None when the value is right, else one of the
     labels in section 15.6.
3. Create src/sheet_rag/evaluation/tests/test_scoring.py: for each stage, one case that passes
   and one that fails; count_stages over three results; failure_label returns None for a right
   value and the expected label for each cause in section 15.6.

Use the builders in the tests. Do not add builders the tests do not use.

Commit message: "feat: per-stage scoring with failure labels"
```

**Result:** 3 Python files, 356 lines, the largest step in this commit. The builders go here
because scoring is their first user.

### Step C7: The JSON eval report

**Prompt:**

```text
Task C7: build, write and summarize the eval report (architecture section 15.7).

Create src/sheet_rag/evaluation/report.py with:
- build_report(run: FormatRun, results, *, project_root: Path, dataset_dirs) -> EvalReport,
  filling every EvalReport field from section 15.7;
- write_report(report, reports_dir: Path) -> Path: writes report.model_dump_json(indent=2) to a
  new file in reports_dir (create the folder) and returns its path;
- summarize(report) -> str: one line per stage, "<stage>: <passed>/<total>", in Stage order;
- dataset_hash(dirs) -> str: SHA-256 over each file's relative path and bytes, in sorted path
  order;
- git_commit(project_root) -> str | None: read .git/HEAD and follow the ref, also through
  .git/packed-refs, without running git. Return None if there is no .git.

Create src/sheet_rag/evaluation/tests/test_report.py:
- a written report reads back with EvalReport.model_validate_json and equals the original;
- summarize has one line per stage and no "%" character;
- dataset_hash is the same twice and changes when one byte of a file changes;
- git_commit with a fake .git in tmp_path: loose ref, packed ref, detached HEAD, no .git.

Commit message: "feat: JSON eval report with dataset hash and git commit"
```

**Result:** 2 Python files, 168 lines.

### Step C8: Stub harness

**Prompt:**

```text
Task C8: add a harness that fails every request on purpose.

1. Create src/sheet_rag/harness/__init__.py and src/sheet_rag/harness/tests/__init__.py (empty).
2. Create src/sheet_rag/harness/run.py. Its module docstring says this is the lesson 1 stub, that
   every run fails visibly so the eval loop can be built first, and that lesson 3 replaces it.
   It has STUB_EXPLANATION = "The harness is not implemented yet (lesson 1 stub)." and
   run_question(request: Request) -> RunRecord, which ignores the request and returns a
   RunRecord whose answer has a new uuid4 hex run_id, status failed, reason model_error and
   explanation STUB_EXPLANATION.
3. Create src/sheet_rag/harness/tests/test_run.py: the answer is failed with reason model_error,
   and two calls give different run_ids.

Commit message: "feat: stub harness that fails every request"
```

**Result:** 4 Python files, 43 lines.

### Step C9: The evaluate command

**Prompt:**

```text
Task C9: add `sheet-rag evaluate`.

In src/sheet_rag/cli.py add:
- class FormatChoice(StrEnum) with CSV = "csv", XLSX = "xlsx", BOTH = "both", and
  _formats(choice) -> list[SourceFormat] returning ["csv"], ["xlsx"] or ["csv", "xlsx"];
- an @app.command() evaluate with options --format (default csv), --data-dir (default data),
  --evals-dir (default evals) and --reports-dir (default artifacts/reports). It loads the cases
  with load_cases, and for each format: builds FormatRun(format=...), runs run_question for every
  case, scores each with score_case, builds and writes the report, then prints summarize(report)
  and "report: <path>".

Create src/sheet_rag/tests/test_cli.py using typer.testing.CliRunner, with reports_dir set to
tmp_path:
- `evaluate` exits 0, writes one report, and prints a line per stage;
- `evaluate --format both` writes two reports;
- with the stub harness, the completed stage shows 0/11.

Commit message: "feat: sheet-rag evaluate runs every case and writes a report"
```

**Result:** 2 Python files, 130 lines.

### Step C10: Lesson 1 exit counts in the architecture

**Prompt:**

```text
Task C10: record the lesson 1 exit counts in the architecture document.

1. Run `uv run sheet-rag evaluate --format both --reports-dir /tmp/sheet-rag-reports` and copy
   the printed stage counts.
2. In docs/spreadsheet-rag-architecture-v2.md, section 21, lesson 1: replace the exit criterion
   with the counts from step 1, and add a sentence that these counts are accepted on purpose,
   citing Decision 7 in docs/DECISIONS.md.
3. Add Decision 7 to docs/DECISIONS.md, following the file's format, saying why the stub's
   failing counts are accepted as lesson 1's exit (the eval loop is checked end to end before
   any retrieval exists). Update its Contents list.

Change no other section.

Commit message: "docs: lesson 1 exit counts (Decision 7)"
```

**Result:** no Python files, 15 lines plus bookkeeping.

### Step C11: README for lesson 1

**Prompt:**

```text
Task C11: update README.md for what the project does now.

Add these sections:
- "What it does now": the contracts, the case loader, per-stage scoring, the JSON report, and
  that the harness is a stub that fails every case on purpose.
- "Run it": `uv sync`, `uv run pytest`, `uv run sheet-rag evaluate --format both`.
- "Current eval score": the stage counts printed by the command above, with today's date.

Do not describe features that do not exist yet.

Commit message: "docs: README for the lesson 1 eval loop"
```

**Result:** no Python files, 66 lines. README updates get their own commit (Decision 15).

## Commit 7cb0b31: load and validate the CSVs (step 3, lesson 2)

21 Python files, 1,695 lines across four packages (`sources`, `ingest`, `evaluation`, CLI). Two
test files covered two modules each and are split here.

| Step | Contents | Python files | Lines |
| --- | --- | ---: | ---: |
| D1 | Sources manifest | 5 | 136 |
| D2 | Format detection | 2 | 104 |
| D3 | CSV loader with line provenance | 2 | 169 |
| D4a | Unit table | 4 | ~55 |
| D4b | Typed table schemas | 2 | ~215 |
| D5 | Ingest validation | 2 | 272 |
| D6a | `uv add duckdb` | 0 | lock |
| D6 | DuckDB store | 2 | ~170 |
| D7 | Ingestion pipeline and report | 4 | ~200 |
| D8 | Independent CSV citation verifier | 2 | 106 |
| D9 | The ingest and inspect commands | 2 | ~160 |
| D10 | Evaluate scores parse from a real ingestion | 2 | ~65 |
| D11 | README for lesson 2 | 0 | 51 |

### Step D1: Sources manifest

**Prompt:**

```text
Task D1: parse the sources manifest (architecture section 8.1).

1. Create src/sheet_rag/sources/__init__.py and src/sheet_rag/sources/tests/__init__.py (empty).
2. Create src/sheet_rag/sources/errors.py with class SourceError(ValueError): "A source file or
   manifest cannot be read as declared."
3. Create src/sheet_rag/sources/manifest.py with, using Frozen from sheet_rag.contracts.models:
   - TableSpec(file, sheet, header_row, cell_range): a validator rejects sheet, header_row or
     cell_range when the file ends in .csv;
   - PoliciesSpec(dir);
   - Manifest(tables: dict[TableName, TableSpec], policies: PoliciesSpec): a validator requires
     every TableName to be declared;
   - load_manifest(path: Path) -> Manifest: read the TOML with tomllib and validate it. Raise
     SourceError, naming the file, if the file is missing, is not TOML or fails validation.
4. Create src/sheet_rag/sources/tests/test_manifest.py with TOML files written to tmp_path: a
   valid CSV manifest loads; a missing table, a CSV table with a sheet, a bad TOML file and a
   missing file each raise SourceError.

Do not create sources.toml in the project root yet. Step D9 adds it.

Commit message: "feat: sources manifest (architecture 8.1)"
```

**Result:** 5 Python files, 136 lines. It reaches the limit only because the two empty
`__init__.py` files count.

### Step D2: Format detection

**Prompt:**

```text
Task D2: detect a source file's format from its bytes (architecture sections 8.2 and 20).

Create src/sheet_rag/sources/detect.py with:
- MAX_BYTES: Final = 10 * 1024 * 1024
- ZIP_MAGIC: Final = b"PK\x03\x04"
- FORMAT_BY_SUFFIX: Final[dict[str, SourceFormat]] = {".csv": "csv", ".xlsx": "xlsx"}
- detect_format(path: Path) -> SourceFormat. Raise SourceError when: the extension is not in
  FORMAT_BY_SUFFIX; the file is over MAX_BYTES; the bytes are neither a zip (starts with
  ZIP_MAGIC: xlsx) nor UTF-8 text (csv); or the detected format disagrees with the extension.
  Each message starts with the path.

Create src/sheet_rag/sources/tests/test_detect.py with files in tmp_path: a CSV, a file starting
with ZIP_MAGIC named .xlsx, an unknown extension, an oversized file (write MAX_BYTES + 1 bytes),
invalid UTF-8 named .csv, and zip bytes named .csv.

Commit message: "feat: byte-based source format detection"
```

**Result:** 2 Python files, 104 lines.

### Step D3: CSV loader with line provenance

**Prompt:**

```text
Task D3: read CSV files with the exact line each record comes from (architecture section 8.3).

Create src/sheet_rag/sources/csv_loader.py with:
- CsvRecord(line: int, raw_text: str, fields: list[str]): line is the 1-based physical line the
  record starts on; raw_text is the record's physical lines exactly as in the file.
- CsvFile(header: list[str], records: list[CsvRecord], blank_lines: list[int])
- CsvLoad(rows: list[SourceRow], blank_lines: list[str])
- read_csv(path, display_path) -> CsvFile. Read with the csv module, tracking line numbers
  yourself so a quoted field with a newline keeps the start line. Skip blank lines and record
  their numbers.
- load_csv(path, *, table, columns, display_path) -> CsvLoad. The header must equal columns
  exactly, or raise SourceError. Each record becomes a SourceRow whose location is a CsvLocation
  with file=display_path, line and raw_text. Blank lines become location labels.

Create src/sheet_rag/sources/tests/test_csv_loader.py: data/exposures.csv loads with the right
line numbers and raw text; a quoted field holding a newline keeps its start line and both
physical lines in raw_text; a blank line is skipped and reported; a wrong header raises.

Commit message: "feat: CSV loader with exact line provenance"
```

**Result:** 2 Python files, 169 lines.

### Step D4a: Unit table

**Prompt:**

```text
Task D4a: create the ingest package with the unit table (architecture section 9.3).

1. Create src/sheet_rag/ingest/__init__.py and src/sheet_rag/ingest/tests/__init__.py (empty).
2. Create src/sheet_rag/ingest/units.py with:
   - class UnknownUnitError(ValueError);
   - the unit table from section 9.3 as a Final dict, with Decimal factors;
   - to_usd(amount: Decimal, unit: str) -> tuple[Decimal, str | None]: the USD amount, and a
     conversion text (as section 9.3 shows it) when the unit is not plain USD, else None. Raise
     UnknownUnitError for a unit not in the table. Decimal only, never float.
3. Create src/sheet_rag/ingest/tests/test_units.py: every unit in the table converts to the
   expected amount; USD gives no conversion text; an unknown unit raises.

Commit message: "feat: unit table with Decimal conversion to USD"
```

**Result:** 4 Python files, ~55 lines.

### Step D4b: Typed table schemas

**Prompt:**

```text
Task D4b: type each raw row by its table's declared schema (architecture section 9.1).

Create src/sheet_rag/ingest/schemas.py with:
- class SchemaError(ValueError);
- parse_date(raw, column) -> date: only ISO YYYY-MM-DD, else SchemaError naming the column;
- parse_decimal(raw, column) -> Decimal: digits with an optional sign and fraction. No exponent,
  no thousands separators, else SchemaError;
- ExposureRecord, CounterpartyRecord, SnapshotRecord, UserDeskRecord with the columns section
  9.1 declares, each with a location: RowLocation. ExposureRecord also has amount_usd and
  conversion, filled with to_usd from sheet_rag.ingest.units;
- Record = ExposureRecord | CounterpartyRecord | SnapshotRecord | UserDeskRecord
- type_row(row: SourceRow) -> Record, choosing the schema by row.table.

Create src/sheet_rag/ingest/tests/test_schemas.py: one valid row per table; parse_date rejects
"2026/12/31" and "31-12-2026"; parse_decimal rejects "1e6", "1,000" and ""; an unknown unit in
an exposure row raises SchemaError.

Commit message: "feat: typed schemas for the four logical tables"
```

**Result:** 2 Python files, ~215 lines. `test_units.py` and `test_schemas.py` replace the
original `test_schemas_and_units.py`.

### Step D5: Ingest validation

**Prompt:**

```text
Task D5: type and check every row, whatever the source format (architecture sections 9.2 to 9.4).

Create src/sheet_rag/ingest/validate.py with:
- ValidatedTables(exposures, counterparties, snapshots, user_desks) with methods locations() and
  row_counts();
- ValidationOutcome(tables: ValidatedTables | None, dropped_duplicates, unit_conversions,
  warnings, errors). tables is None when there is any error.
- validate(rows: dict[TableName, list[SourceRow]]) -> ValidationOutcome, which:
  1. types every row with type_row, turning each SchemaError into an error with its location;
  2. drops exact duplicate counterparty rows and records each drop;
  3. reports an error for a repeated key (exposure row_id, snapshot as_of, user_id + desk);
  4. reports an error for an exposure whose cp_id is not in the counterparty map;
  5. warns for an exposure date that has no complete snapshot.
  Collect all findings before returning. Do not stop at the first one.

Create src/sheet_rag/ingest/tests/test_validate.py with one test per numbered behaviour, plus
the real data/ CSVs (loaded with load_csv) validating with the warnings section 9.4 expects.

Commit message: "feat: ingest validation (dedupe, keys, snapshots)"
```

**Result:** 2 Python files, 272 lines.

### Step D6a: Add duckdb

**Prompt:**

```text
Task D6a: add the duckdb dependency.

1. Run `date +%F`.
2. Run `uv add duckdb`. Do not pin or cap the version.
3. Check: `uv run python -c "import duckdb; print(duckdb.__version__)"` prints a version.
4. Only pyproject.toml and uv.lock may change.

Commit message: "build: add duckdb"
```

**Result:** no Python files, lock diff only.

### Step D6: DuckDB store

**Prompt:**

```text
Task D6: load validated tables into DuckDB (architecture section 10).

Create src/sheet_rag/ingest/store.py with:
- Cell = object, with a comment listing the DuckDB parameter types used;
- IngestionRunRow(run_id, started_at, manifest, report_path) with values(status) -> list[Cell];
- store_tables(db_path, tables: ValidatedTables, run: IngestionRunRow) -> None: in one
  transaction, create the tables from section 10 if missing, replace every business table's
  rows, add the provenance columns (src_kind, src_file, src_line, src_raw and the XLSX columns)
  to each row, and insert an ingestion_runs row with status "loaded";
- log_failed_run(db_path, run) -> None: insert an ingestion_runs row with status "failed" and
  leave the business tables untouched.
Use parameters for every value. Never build SQL from values with string formatting.

Create src/sheet_rag/ingest/tests/test_store.py with a database in tmp_path: rows and provenance
read back as stored; a second store_tables replaces the rows instead of adding to them;
log_failed_run leaves the earlier rows in place.

Commit message: "feat: DuckDB store with provenance columns"
```

**Result:** 2 Python files, ~170 lines. `test_store.py` and D7's `test_pipeline.py` replace the
original `test_pipeline_and_store.py`.

### Step D7: Ingestion pipeline and report

**Prompt:**

```text
Task D7: run one ingestion from manifest to validated tables, and report it (section 9.5).

1. In src/sheet_rag/contracts/models.py, change IngestionReport as section 9.5 describes: add
   created_at; replace row_counts with rows_read and rows_loaded; add blank_lines and
   unit_conversions; add an ok property (True when errors is empty). Change FormatRun.parse_ok
   to use ingestion.ok. Change nothing else in the file.
2. Create src/sheet_rag/ingest/report.py with write_ingestion_report(report, reports_dir) -> Path
   (JSON, like write_report in evaluation/report.py) and summarize_ingestion(report) -> str
   (rows read and loaded per table, then each finding on its own line).
3. Create src/sheet_rag/ingest/pipeline.py with IngestionResult(report, tables) and
   ingest(manifest_path) -> IngestionResult: load the manifest, detect each file's format,
   load each CSV table with load_csv, hash each file with SHA-256, run validate, and build the
   IngestionReport. An XLSX file is reported as an error saying XLSX loading arrives in lesson 6.
   Catch SourceError per table, so one bad file is reported without hiding the others.
4. Create src/sheet_rag/ingest/tests/test_pipeline.py: ingesting a manifest that points at the
   real data/ CSVs gives no errors and the expected row counts; a missing file is reported as an
   error; summarize_ingestion lists every table.
5. Fix any existing test that used row_counts.

Commit message: "feat: ingestion pipeline and report"
```

**Result:** 4 Python files, ~200 lines. `report.py` is paired with the pipeline because it has no
behavior to test alone: the pipeline is what fills it.

### Step D8: Independent CSV citation verifier

**Prompt:**

```text
Task D8: check citations against the source files, independently of the loaders
(architecture section 13.2).

Create src/sheet_rag/evaluation/citations.py with:
- LocationCheck(label, passed, detail);
- verify_location(location, project_root) -> LocationCheck: for a CsvLocation, open the file
  itself (do not import anything from sheet_rag.sources), and check that raw_text is exactly the
  text at that line. For XLSX and policy locations, return passed=False with detail "not
  verified until lesson 6" or "not verified until lesson 4".
- verify_citation(citation, project_root) -> LocationCheck: verify_location, plus, for CSV, the
  quote must equal the cited line.

Create src/sheet_rag/evaluation/tests/test_citations.py using csv_citation from
sheet_rag.tests.builders: a correct citation passes; a wrong line number, edited raw_text, a
quote from another line and a missing file each fail with a detail saying why.

Commit message: "feat: independent CSV citation verifier"
```

**Result:** 2 Python files, 106 lines. It does not depend on D1 to D7 and could come first. Doing
it after the store keeps the lesson in order: load, validate, store, then check citations against
the source.

### Step D9: The ingest and inspect commands

**Prompt:**

```text
Task D9: add `sheet-rag ingest` and `sheet-rag inspect`, and the project's manifest.

1. Create sources.toml in the project root with a comment line "Manifest for the CSV sample data
   (architecture §8.1). Paths are relative to this file.", one [tables.<name>] per TableName
   pointing at data/<name>.csv, and [policies] dir = "data/policies".
2. In src/sheet_rag/cli.py add constants DEFAULT_SOURCES = Path("sources.toml"),
   DEFAULT_DUCKDB = Path("artifacts/duckdb/sheet_rag.duckdb"),
   DEFAULT_REPORTS = Path("artifacts/reports"), and:
   - ingest(--sources, --duckdb-path, --reports-dir): run the pipeline, write the ingestion
     report, then store_tables if report.ok, else log_failed_run. Print summarize_ingestion and
     the report path. Exit with code 1 when the report has errors.
   - inspect(FILE, --sheet): for a CSV, print the header and then each record as
     "<line>: <raw_text>". For XLSX, exit 1 with a message that it arrives in lesson 6.
3. Add tests to src/sheet_rag/tests/test_cli.py, with every output path in tmp_path: ingest on
   sources.toml exits 0, writes a report and creates the DuckDB file; ingest on a manifest with
   a missing file exits 1 and leaves the business tables unchanged; inspect data/exposures.csv
   prints line 2 with its raw text.

Commit message: "feat: sheet-rag ingest and inspect"
```

**Result:** 2 Python files, ~160 lines. `sources.toml` comes here rather than in D1 because the
manifest tests use their own files, and the project's manifest is first read by `ingest`.

### Step D10: Evaluate scores parse from a real ingestion

**Prompt:**

```text
Task D10: make the eval's parse stage use a real ingestion.

In src/sheet_rag/cli.py:
1. Add DEFAULT_XLSX_SOURCES = Path("sources.xlsx.toml").
2. Replace evaluate's --data-dir and --evals-dir options with one --root option (default
   Path()), the folder holding data/, evals/ and the manifests. Read the case files from
   root/data and root/evals.
3. Add _format_run(source_format, manifest) -> FormatRun: if the manifest file does not exist,
   return FormatRun with no ingestion. Otherwise run the ingestion pipeline and return a
   FormatRun with its report.
4. In evaluate, build each format's FormatRun with _format_run, using root/sources.toml for csv
   and root/sources.xlsx.toml for xlsx, and pass run.parse_ok to score_case.

Update the evaluate tests in src/sheet_rag/tests/test_cli.py: with --format csv, the parse
stage is 11/11; with --format xlsx and no XLSX manifest, the parse stage is 0/11.

Commit message: "feat: evaluate scores parse from a real ingestion (CSV 11/11)"
```

**Result:** 2 Python files, ~65 lines. It is split from D9 because it changes what the eval
measures, and the score change deserves its own commit message. Together they would still fit the
limits (2 Python files, ~225 lines).

### Step D11: README for lesson 2

**Prompt:**

```text
Task D11: update README.md for lesson 2.

1. In "What it does now", add: the sources.toml manifest, byte-based format detection, the CSV
   loader with line provenance, validation, the DuckDB load and the citation verifier.
2. In "Run it", add `uv run sheet-rag ingest` and `uv run sheet-rag inspect data/exposures.csv`.
3. Run `uv run sheet-rag evaluate --format both --reports-dir /tmp/sheet-rag-reports` and
   replace "Current eval score" with the printed counts and today's date.

Do not describe features that do not exist yet.

Commit message: "docs: README for CSV ingestion and the new eval score"
```

**Result:** no Python files, 51 lines.

## Totals

| Original commit | Python files | Counted lines | Hypothetical steps | Largest step |
| --- | ---: | ---: | ---: | ---: |
| `05b558a` | 0 | 3,245 | 6 (A1 to A6, v1 left out) | ~400 lines |
| `14ba4d9` | 23 | 3,192 | 4 (B0 to B3), the rest moved to later steps | ~140 lines + lock |
| `06da7a4` | 13 | 1,590 | 12 (C0 to C11) | 356 lines |
| `7cb0b31` | 21 | 1,695 | 13 (D1 to D11) | 272 lines |

## Rules this suggests

Most of these are already in Decisions 14 and 15 and in the steps log. The ones marked *new* are
not written down yet.

1. Plan the next few steps in `docs/steps_log.md`, with the Python files each touches and
   estimated lines, before writing code.
2. One module with its tests per step. Pair modules only when one has nothing to test alone.
3. *New:* add a dependency in its own commit (`pyproject.toml` and `uv.lock`), right before the
   step that first imports it.
4. *New:* create a package, and its `tests/` folders, in the step that adds its first module.
5. *New:* one test file per module. A test file named for two modules is a sign the step was too
   big.
6. Split a large document at its own section boundaries, a few sections per commit. Documents
   don't count toward the file limit, but they do count toward the line limit.
7. README and docs updates go in their own commit, after the code they describe.
8. *New:* write each step's prompt so a weak agent could do it: name every file, every public
   name and every test, point to the architecture section for the rest, and give the commit
   message. If the prompt can't be written that plainly, the step is too big or not yet
   understood.

## Open questions

These are choices for the project owner, not settled here:

- **Generated files.** Should `uv.lock` (and other generated files, such as `bd init` output)
  count toward the 500-line limit? Rule 3 keeps lock diffs in their own commits either way.
- **Empty `__init__.py` files.** They are Python files, so they count toward the 5-file limit as
  written. With rule 4, a step that creates a package spends two of its five files on them (C1,
  C5, C8, D1, D4a). Should empty ones be exempt?
- **Verbatim imports.** Should a document written elsewhere and added unchanged (like
  architecture v1) be allowed as a single commit over the line limit, if the message says it is
  an import?
