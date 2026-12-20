"""Tests for ingesting the practice workbook through `sources.xlsx.toml`."""

import shutil
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import LookupExposuresArgs, XlsxLocation
from sheet_rag.evaluation.xlsx_fixtures import build_practice
from sheet_rag.ingest import pipeline
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.ingest.store import IngestionRunRow, store_tables
from sheet_rag.sources.xlsx_reader import SheetTable, read_workbook
from sheet_rag.tools.exposures import lookup_exposures

WORKBOOK = "artifacts/fixtures/xlsx/practice.xlsx"


@pytest.fixture
def xlsx_project(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A project copy with the XLSX manifest and no workbook built yet."""
    root = pytestconfig.rootpath
    shutil.copytree(root / "data", tmp_path / "data")
    shutil.copy(root / "sources.xlsx.toml", tmp_path / "sources.xlsx.toml")
    return tmp_path


@pytest.fixture
def manifest(xlsx_project: Path) -> Path:
    """The XLSX manifest, with the practice workbook built where it points."""
    build_practice(xlsx_project / "data", xlsx_project / "artifacts/fixtures/xlsx")
    return xlsx_project / "sources.xlsx.toml"


def test_the_workbook_ingests_like_the_csvs(manifest: Path) -> None:
    result = ingest(manifest)
    report = result.report
    assert report.ok, report.errors
    assert report.detected_formats == {WORKBOOK: "xlsx"}
    assert report.rows_read == {
        "exposures": 4,
        "counterparty_map": 4,
        "snapshots": 2,
        "user_desks": 2,
    }
    assert report.rows_loaded["counterparty_map"] == 3
    (duplicate,) = report.dropped_duplicates
    assert isinstance(duplicate, XlsxLocation)
    assert (duplicate.sheet, duplicate.cell_range) == ("counterparty_map", "A3:C3")
    assert len(report.unit_conversions) == 1
    assert report.blank_lines == []
    assert result.tables is not None
    assert all(isinstance(location, XlsxLocation) for location in result.tables.locations())


def test_each_workbook_is_converted_once(manifest: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def counting_read(path: Path, display_path: str) -> list[SheetTable]:
        calls.append(display_path)
        return read_workbook(path, display_path)

    monkeypatch.setattr(pipeline, "read_workbook", counting_read)
    assert ingest(manifest).report.ok
    assert calls == [WORKBOOK]


def test_ka_1_is_answered_from_the_workbook_with_xlsx_citations(
    manifest: Path, tmp_path: Path
) -> None:
    tables = ingest(manifest).tables
    assert tables is not None
    db = tmp_path / "xlsx.duckdb"
    run = IngestionRunRow(
        run_id="xlsx-1", started_at=datetime.now(tz=UTC), manifest="xlsx", report_path=None
    )
    store_tables(db, tables, run)
    args = LookupExposuresArgs(counterparty="Acme Corp", as_of=date(2026, 12, 31))
    with duckdb.connect(str(db), read_only=True) as connection:
        result = lookup_exposures(connection, args, "sean")
    assert result.total_usd == Decimal(1_750_000)
    locations = [evidence.citation.location for evidence in result.evidence]
    assert all(isinstance(location, XlsxLocation) for location in locations)
    assert [(loc.sheet, loc.cell_range) for loc in locations if isinstance(loc, XlsxLocation)] == [
        ("exposures", "A3:E3"),
        ("exposures", "A4:E4"),
    ]
    assert [evidence.citation.quote for evidence in result.evidence] == [
        "EXP-002,CP-001,2026-12-31,1500000,USD",
        "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS",
    ]


def test_a_missing_workbook_fails_every_table_with_its_path(xlsx_project: Path) -> None:
    result = ingest(xlsx_project / "sources.xlsx.toml")
    assert result.tables is None
    assert len(result.report.errors) == 4
    assert all("practice.xlsx: file not found" in error for error in result.report.errors)
