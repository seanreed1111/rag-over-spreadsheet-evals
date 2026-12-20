"""Turn a stored row's provenance columns into a citation (architecture §7.2, §10).

Every business row in DuckDB carries `src_file, src_kind, src_line, src_sheet, src_range,
src_text`. Tools select those columns last and hand them here. Bad or inconsistent provenance is
an error, never a guessed location.
"""

from collections.abc import Sequence
from typing import Final, Literal

from pydantic import ConfigDict, ValidationError

from sheet_rag.contracts.models import Citation, CsvLocation, Frozen

PROVENANCE_FIELDS: Final = (
    "src_file",
    "src_kind",
    "src_line",
    "src_sheet",
    "src_range",
    "src_text",
)
PROVENANCE_SQL: Final = ", ".join(PROVENANCE_FIELDS)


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
        # The store keeps no cell range until it is verified, and joins cells without escaping,
        # so an XlsxLocation cannot be rebuilt without inventing data (Decision 16).
        msg = f"{source_id}: XLSX provenance is mapped in lesson 6, with the XLSX loader"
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
