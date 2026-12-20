# Decisions

A running log of design decisions: where the coding agent helped, where it was overridden, and
why. Each decision is marked `resolved` or `unresolved` on the first line under its heading.
Its **Resolution** section gives the outcome, or `None` while it is still open. New decisions are
added at the end, numbered in order.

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
