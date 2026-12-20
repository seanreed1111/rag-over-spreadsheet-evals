"""Turn a stored row's provenance columns into a citation (architecture §7.2, §10).

Every business row in DuckDB carries `src_file, src_kind, src_line, src_sheet, src_range,
src_text, src_status`. Tools select those columns last and hand them here. For an XLSX row,
`src_text` is the cell values as a JSON array (Decision 28). Bad or inconsistent provenance is an
error, never a guessed location.
"""

from collections.abc import Sequence
from typing import Final, Literal

from pydantic import ConfigDict, TypeAdapter, ValidationError

from sheet_rag.contracts.models import Citation, CsvLocation, Frozen, XlsxLocation

PROVENANCE_FIELDS: Final = (
    "src_file",
    "src_kind",
    "src_line",
    "src_sheet",
    "src_range",
    "src_text",
    "src_status",
)
PROVENANCE_SQL: Final = ", ".join(PROVENANCE_FIELDS)
CELL_VALUES: Final = TypeAdapter(list[str])


class ProvenanceError(ValueError):
    """Stored provenance that cannot be turned into a citation."""


class StoredProvenance(Frozen):
    """The provenance columns of one stored row, exactly as DuckDB returned them."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    src_file: str
    src_kind: Literal["csv", "xlsx"]
    src_line: int | None
    src_sheet: str | None
    src_range: str | None
    src_text: str
    src_status: str | None


def read_provenance(values: Sequence[object]) -> StoredProvenance:
    """Validate the provenance columns, given in `PROVENANCE_FIELDS` order."""
    if len(values) != len(PROVENANCE_FIELDS):
        msg = f"expected {len(PROVENANCE_FIELDS)} provenance values, got {len(values)}"
        raise ProvenanceError(msg)
    try:
        return StoredProvenance.model_validate(dict(zip(PROVENANCE_FIELDS, values, strict=True)))
    except ValidationError as error:
        msg = f"invalid stored provenance: {error}"
        raise ProvenanceError(msg) from error


def citation_from_provenance(source_id: str, provenance: StoredProvenance) -> Citation:
    """The citation for a stored row; its quote is the stored source text."""
    if provenance.src_kind == "xlsx":
        return _xlsx_citation(source_id, provenance)
    if provenance.src_status is not None:
        msg = f"{source_id}: a CSV row has no provenance status"
        raise ProvenanceError(msg)
    if provenance.src_line is None:
        msg = f"{source_id}: a CSV row needs src_line"
        raise ProvenanceError(msg)
    if provenance.src_sheet is not None or provenance.src_range is not None:
        msg = f"{source_id}: a CSV row has no sheet or range"
        raise ProvenanceError(msg)
    try:
        location = CsvLocation(
            file=provenance.src_file, line=provenance.src_line, raw_text=provenance.src_text
        )
    except ValidationError as error:
        msg = f"{source_id}: invalid CSV location: {error}"
        raise ProvenanceError(msg) from error
    return Citation(source_id=source_id, location=location, quote=provenance.src_text)


def _xlsx_citation(source_id: str, provenance: StoredProvenance) -> Citation:
    """The citation for a stored XLSX row; its quote is the cells joined with commas."""
    if provenance.src_line is not None:
        msg = f"{source_id}: an XLSX row has no src_line"
        raise ProvenanceError(msg)
    sheet, cell_range, status = provenance.src_sheet, provenance.src_range, provenance.src_status
    if sheet is None or cell_range is None or status is None:
        msg = f"{source_id}: an XLSX row needs src_sheet, src_range and src_status"
        raise ProvenanceError(msg)
    try:
        cells = CELL_VALUES.validate_json(provenance.src_text, strict=True)
        location = XlsxLocation.model_validate(
            {
                "file": provenance.src_file,
                "sheet": sheet,
                "cell_range": cell_range,
                "cell_values": cells,
                "provenance_status": status,
            }
        )
    except ValidationError as error:
        msg = f"{source_id}: invalid XLSX location: {error}"
        raise ProvenanceError(msg) from error
    return Citation(source_id=source_id, location=location, quote=",".join(cells))
