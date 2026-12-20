"""Tests for turning stored provenance into citations."""

import json
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import Citation, XlsxLocation
from sheet_rag.evaluation.citations import verify_citation
from sheet_rag.tests.builders import EXP_002_LINE, sample_database
from sheet_rag.tools.provenance import (
    PROVENANCE_SQL,
    ProvenanceError,
    StoredProvenance,
    citation_from_provenance,
    read_provenance,
)


def _csv_values(**changes: object) -> list[object]:
    values: dict[str, object] = {
        "src_file": "data/exposures.csv",
        "src_kind": "csv",
        "src_line": 3,
        "src_sheet": None,
        "src_range": None,
        "src_text": EXP_002_LINE,
        "src_status": None,
    }
    return list((values | changes).values())


XLSX_CELLS = ["EXP-002", "CP-001, Acme", "2026-12-31", "1500000", "USD"]  # a cell with a comma


def _xlsx_values(**changes: object) -> list[object]:
    values: dict[str, object] = {
        "src_file": "artifacts/fixtures/xlsx/practice.xlsx",
        "src_kind": "xlsx",
        "src_line": None,
        "src_sheet": "exposures",
        "src_range": "A3:E3",
        "src_text": json.dumps(XLSX_CELLS),
        "src_status": "table_level",
    }
    return list((values | changes).values())


def test_stored_exp_002_row_cites_its_line_and_passes_the_independent_check(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    root = pytestconfig.rootpath
    db_path = sample_database(root, tmp_path / "sheet_rag.duckdb")
    with duckdb.connect(str(db_path), read_only=True) as connection:
        row = connection.execute(
            f"SELECT {PROVENANCE_SQL} FROM exposures WHERE row_id = ?",  # noqa: S608
            ["EXP-002"],
        ).fetchone()
    assert row is not None
    citation = citation_from_provenance("EXP-002", read_provenance(row))
    assert citation.location_label == "data/exposures.csv:3"
    assert citation.quote == EXP_002_LINE
    assert verify_citation(citation, root).passed


@pytest.mark.parametrize("status", ["table_level", "verified"])
def test_xlsx_provenance_rebuilds_the_location_exactly(status: str) -> None:
    provenance = read_provenance(_xlsx_values(src_status=status))
    assert citation_from_provenance("EXP-002", provenance) == Citation(
        source_id="EXP-002",
        location=XlsxLocation.model_validate(
            {
                "file": "artifacts/fixtures/xlsx/practice.xlsx",
                "sheet": "exposures",
                "cell_range": "A3:E3",
                "cell_values": XLSX_CELLS,
                "provenance_status": status,
            }
        ),
        quote="EXP-002,CP-001, Acme,2026-12-31,1500000,USD",
    )


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (_xlsx_values(src_sheet=None), "needs src_sheet, src_range and src_status"),
        (_xlsx_values(src_range=None), "needs src_sheet, src_range and src_status"),
        (_xlsx_values(src_status=None), "needs src_sheet, src_range and src_status"),
        (_xlsx_values(src_line=3), "an XLSX row has no src_line"),
        (_xlsx_values(src_text="EXP-002,CP-001"), "invalid XLSX location"),
        (_xlsx_values(src_text='{"cells": []}'), "invalid XLSX location"),
        (_xlsx_values(src_text="[1, 2]"), "invalid XLSX location"),
        (_xlsx_values(src_status="guessed"), "invalid XLSX location"),
    ],
)
def test_inconsistent_xlsx_provenance_is_rejected(values: list[object], message: str) -> None:
    with pytest.raises(ProvenanceError, match=message):
        citation_from_provenance("EXP-002", read_provenance(values))


def test_stored_provenance_is_strict() -> None:
    with pytest.raises(ProvenanceError, match="invalid stored provenance"):
        read_provenance(_xlsx_values(src_status=1))
    assert isinstance(read_provenance(_xlsx_values()), StoredProvenance)


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (_csv_values()[:6], "expected 7 provenance values, got 6"),
        (_csv_values(src_kind="pdf"), "invalid stored provenance"),
        (_csv_values(src_line="3"), "invalid stored provenance"),
        (_csv_values(src_file=None), "invalid stored provenance"),
    ],
)
def test_malformed_provenance_columns_are_rejected(values: list[object], message: str) -> None:
    with pytest.raises(ProvenanceError, match=message):
        read_provenance(values)


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (_csv_values(src_line=None), "needs src_line"),
        (_csv_values(src_sheet="Exposures"), "no sheet or range"),
        (_csv_values(src_line=1), "invalid CSV location"),
        (_csv_values(src_status="verified"), "a CSV row has no provenance status"),
    ],
)
def test_inconsistent_csv_provenance_is_rejected(values: list[object], message: str) -> None:
    with pytest.raises(ProvenanceError, match=message):
        citation_from_provenance("EXP-002", read_provenance(values))
