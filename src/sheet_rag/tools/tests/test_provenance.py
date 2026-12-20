"""Tests for turning stored provenance into citations."""

from pathlib import Path

import duckdb
import pytest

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


def test_xlsx_provenance_is_refused_until_lesson_6() -> None:
    provenance = StoredProvenance(
        src_file="data/book.xlsx",
        src_kind="xlsx",
        src_line=None,
        src_sheet="Exposures",
        src_range=None,
        src_text="EXP-002,CP-001,2026-12-31,1500000,USD",
    )
    with pytest.raises(ProvenanceError, match="lesson 6"):
        citation_from_provenance("EXP-002", provenance)


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (_csv_values()[:5], "expected 6 provenance values, got 5"),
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
    ],
)
def test_inconsistent_csv_provenance_is_rejected(values: list[object], message: str) -> None:
    with pytest.raises(ProvenanceError, match=message):
        citation_from_provenance("EXP-002", read_provenance(values))
