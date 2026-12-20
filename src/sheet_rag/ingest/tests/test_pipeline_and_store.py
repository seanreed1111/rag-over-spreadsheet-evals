"""Tests for a whole ingestion run on the sample data, and the DuckDB load."""

import json
import shutil
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import XlsxLocation
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.ingest.schemas import UserDeskRecord
from sheet_rag.ingest.store import IngestionRunRow, log_failed_run, store_tables
from sheet_rag.ingest.validate import ValidatedTables


def _run_row(run_id: str = "run-1") -> IngestionRunRow:
    return IngestionRunRow(
        run_id=run_id, started_at=datetime.now(tz=UTC), manifest="sources.toml", report_path=None
    )


@pytest.fixture
def project_copy(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    root = pytestconfig.rootpath
    shutil.copytree(root / "data", tmp_path / "data")
    shutil.copy(root / "sources.toml", tmp_path / "sources.toml")
    return tmp_path


def test_sample_data_ingests_as_lesson_2_expects(pytestconfig: pytest.Config) -> None:
    result = ingest(pytestconfig.rootpath / "sources.toml")
    report = result.report
    assert report.ok
    assert report.rows_read == {
        "exposures": 4,
        "counterparty_map": 4,
        "snapshots": 2,
        "user_desks": 2,
    }
    assert report.rows_loaded["counterparty_map"] == 3
    assert [location.label for location in report.dropped_duplicates] == [
        "data/counterparty_map.csv:3"
    ]
    assert len(report.unit_conversions) == 1
    assert set(report.detected_formats.values()) == {"csv"}
    assert len(report.file_hashes) == 4
    assert result.tables is not None


def test_a_broken_file_fails_the_run_and_returns_no_tables(project_copy: Path) -> None:
    exposures = project_copy / "data/exposures.csv"
    exposures.write_text(
        exposures.read_text(encoding="utf-8") + "EXP-005,CP-001\n", encoding="utf-8"
    )
    result = ingest(project_copy / "sources.toml")
    assert result.tables is None
    assert result.report.errors == ["data/exposures.csv:6: expected 5 fields, got 2"]
    assert result.report.rows_loaded == {}


def test_a_broken_workbook_is_reported_with_its_name(project_copy: Path) -> None:
    (project_copy / "data/user_desks.xlsx").write_bytes(b"PK\x03\x04")
    manifest = project_copy / "sources.toml"
    text = manifest.read_text(encoding="utf-8").replace("user_desks.csv", "user_desks.xlsx")
    manifest.write_text(text, encoding="utf-8")
    result = ingest(manifest)
    assert result.report.errors == [
        "data/user_desks.xlsx: Docling could not read the workbook (ConversionError)"
    ]


def test_missing_manifest_is_reported_not_raised(tmp_path: Path) -> None:
    report = ingest(tmp_path / "nope.toml").report
    assert not report.ok
    assert "invalid manifest" in report.errors[0]


def test_store_loads_typed_rows_with_provenance(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    tables = ingest(pytestconfig.rootpath / "sources.toml").tables
    assert tables is not None
    db = tmp_path / "db/sheet_rag.duckdb"
    store_tables(db, tables, _run_row())
    store_tables(db, tables, _run_row("run-2"))  # a reload replaces, never duplicates
    with duckdb.connect(str(db), read_only=True) as connection:
        row = connection.execute(
            "SELECT amount, amount_usd, src_file, src_line, src_text FROM exposures "
            "WHERE row_id = ?",
            ["EXP-003"],
        ).fetchone()
        counts = connection.execute(
            "SELECT (SELECT count(*) FROM exposures), (SELECT count(*) FROM counterparties), "
            "(SELECT count(*) FROM ingestion_runs WHERE status = 'loaded')"
        ).fetchone()
    assert row == (
        Decimal(250),
        Decimal(250_000),
        "data/exposures.csv",
        4,
        "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS",
    )
    assert counts == (4, 3, 2)


def test_csv_rows_have_no_provenance_status(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    tables = ingest(pytestconfig.rootpath / "sources.toml").tables
    assert tables is not None
    db = tmp_path / "sheet_rag.duckdb"
    store_tables(db, tables, _run_row())
    with duckdb.connect(str(db), read_only=True) as connection:
        statuses = connection.execute("SELECT DISTINCT src_status FROM exposures").fetchall()
    assert statuses == [(None,)]


@pytest.mark.parametrize("status", ["table_level", "verified"])
def test_an_xlsx_row_stores_its_range_status_and_cells(tmp_path: Path, status: str) -> None:
    location = XlsxLocation.model_validate(
        {
            "file": "book.xlsx",
            "sheet": "user_desks",
            "cell_range": "A3:B3",
            "cell_values": ["rates, FX", "dé"],  # a comma and a non-ASCII letter
            "provenance_status": status,
        }
    )
    record = UserDeskRecord(user_id="rates, FX", desk="dé", location=location)
    tables = ValidatedTables(exposures=[], counterparties=[], snapshots=[], user_desks=[record])
    db = tmp_path / "sheet_rag.duckdb"
    store_tables(db, tables, _run_row())
    with duckdb.connect(str(db), read_only=True) as connection:
        row = connection.execute(
            "SELECT src_file, src_kind, src_line, src_sheet, src_range, src_text, src_status "
            "FROM user_desks"
        ).fetchone()
    assert row is not None
    assert row[:5] == ("book.xlsx", "xlsx", None, "user_desks", "A3:B3")
    assert json.loads(row[5]) == ["rates, FX", "dé"]
    assert row[6] == status


def test_failed_run_is_logged_without_touching_tables(tmp_path: Path) -> None:
    db = tmp_path / "sheet_rag.duckdb"
    log_failed_run(db, _run_row())
    with duckdb.connect(str(db), read_only=True) as connection:
        tables = {name for (name,) in connection.execute("SHOW TABLES").fetchall()}
        status = connection.execute("SELECT status FROM ingestion_runs").fetchone()
    assert tables == {"ingestion_runs"}
    assert status == ("failed",)
