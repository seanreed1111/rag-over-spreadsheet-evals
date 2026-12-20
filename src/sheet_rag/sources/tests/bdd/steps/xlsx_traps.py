"""Step definitions for `xlsx_traps.feature`.

`TRAP_MANIFESTS` is the table of trap manifests: each names its fixture workbook and how its
tables differ from one sheet per table (another sheet, `header_row`, `range`). The workbook is
built from `data/` on first use in the session folder, and the manifest is written next to it.

As in `answer_contract.py`, the test module calls `xlsx_trap_steps()` once so the steps land in
it, and the steps assert with explicit messages, because pytest rewrites asserts only in test
modules.
"""

import json
from pathlib import Path

from pytest_bdd import given, parsers, then, when

from sheet_rag.contracts.models import TableName, XlsxLocation
from sheet_rag.evaluation.citations import verify_location
from sheet_rag.evaluation.parity import compare_tables
from sheet_rag.evaluation.xlsx_fixtures import FIXTURES, PRACTICE_TABLES, build_fixture
from sheet_rag.ingest.pipeline import IngestionResult, ingest
from sheet_rag.ingest.validate import ValidatedTables

TableOptions = dict[str, str | int]  # manifest keys for one table: sheet, header_row, range


class TrapManifest:
    """A trap's workbook and its tables' manifest settings, beyond one sheet per table."""

    def __init__(self, fixture: str, tables: dict[TableName, TableOptions] | None = None) -> None:
        self.fixture = fixture
        self.tables = tables or {}

    def table_options(self, table: TableName) -> TableOptions:
        """The manifest keys for one table: its own sheet unless the trap says otherwise."""
        return {"sheet": table, **self.tables.get(table, {})}


TRAP_MANIFESTS: dict[str, TrapManifest] = {
    "typed_cells": TrapManifest("typed_cells.xlsx"),
    "typed_cells, missing sheet": TrapManifest(
        "typed_cells.xlsx", {"exposures": {"sheet": "nope"}}
    ),
}
XLSX_DIR = "xlsx"


def write_trap_manifest(root: Path, name: str) -> Path:
    """Build the trap's workbook if needed and write its manifest; return the manifest's path."""
    trap = TRAP_MANIFESTS[name]
    workbook = root / XLSX_DIR / trap.fixture
    if not workbook.exists():
        (spec,) = (spec for spec in FIXTURES if spec.name == trap.fixture)
        build_fixture(spec, root / "data", workbook.parent)
    lines: list[str] = []
    for table in PRACTICE_TABLES:
        lines.append(f"[tables.{table}]")
        lines.append(f"file = {json.dumps(f'{XLSX_DIR}/{trap.fixture}')}")
        lines += [
            f"{key} = {json.dumps(value)}" for key, value in trap.table_options(table).items()
        ]
        lines.append("")
    lines += ["[policies]", 'dir = "data/policies"', ""]
    manifest = root / f"{name.replace(', ', '-').replace(' ', '_')}.toml"
    manifest.write_text("\n".join(lines), encoding="utf-8")
    return manifest


def xlsx_trap_steps(stacklevel: int = 1) -> None:
    """Define the feature's steps in the calling module."""
    stacklevel += 1

    @given(
        parsers.parse('the trap manifest "{name}"'),
        target_fixture="trap_manifest",
        stacklevel=stacklevel,
    )
    def trap_manifest(name: str, trap_root: Path) -> Path:
        return write_trap_manifest(trap_root, name)

    @when("the trap manifest is ingested", target_fixture="ingestion", stacklevel=stacklevel)
    def ingested(trap_manifest: Path) -> IngestionResult:
        return ingest(trap_manifest)

    @then("its tables are at parity with the CSV tables", stacklevel=stacklevel)
    def at_parity(ingestion: IngestionResult, csv_tables: ValidatedTables) -> None:
        tables = ingestion.tables
        assert tables is not None, f"ingestion failed: {ingestion.report.errors}"
        parity = compare_tables(csv_tables, tables)
        assert parity.ok, parity.summary

    @then("every loaded cell range verifies against the workbook", stacklevel=stacklevel)
    def ranges_verify(ingestion: IngestionResult, trap_root: Path) -> None:
        tables = ingestion.tables
        assert tables is not None, f"ingestion failed: {ingestion.report.errors}"
        locations = tables.locations()
        assert all(isinstance(location, XlsxLocation) for location in locations), locations
        failures = [
            f"{check.label}: {check.detail}"
            for check in (verify_location(location, trap_root) for location in locations)
            if not check.passed
        ]
        assert not failures, f"ranges not verified: {failures}"

    @then(parsers.parse('ingestion fails naming "{text}"'), stacklevel=stacklevel)
    def fails_naming(text: str, ingestion: IngestionResult) -> None:
        errors = ingestion.report.errors
        assert ingestion.tables is None, "ingestion succeeded, expected it to fail"
        assert any(text in error for error in errors), f"no error names {text!r}: {errors}"
