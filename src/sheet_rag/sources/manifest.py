"""Parse the sources manifest (architecture §8.1).

The manifest maps each logical table to its physical location. Nothing downstream reads file
names directly.
"""

import tomllib
from pathlib import Path
from typing import Annotated, Self

from pydantic import Field, ValidationError, model_validator

from sheet_rag.contracts.models import Frozen, TableName
from sheet_rag.sources.errors import SourceError

ALL_TABLES: tuple[TableName, ...] = ("exposures", "counterparty_map", "snapshots", "user_desks")


class TableSpec(Frozen):
    """Where one logical table lives."""

    file: str  # relative to the manifest's folder
    sheet: str | None = None
    header_row: Annotated[int, Field(ge=1)] | None = None
    cell_range: str | None = Field(default=None, alias="range")

    @model_validator(mode="after")
    def _csv_has_no_sheet_options(self) -> Self:
        has_sheet_options = any(
            option is not None for option in (self.sheet, self.header_row, self.cell_range)
        )
        if self.file.lower().endswith(".csv") and has_sheet_options:
            msg = f"{self.file}: sheet, header_row and range apply only to XLSX files"
            raise ValueError(msg)
        return self


class PoliciesSpec(Frozen):
    """Where the policy documents live."""

    dir: str


class Manifest(Frozen):
    """Every logical table and the policy folder."""

    tables: dict[TableName, TableSpec]
    policies: PoliciesSpec

    @model_validator(mode="after")
    def _every_table_is_declared(self) -> Self:
        missing = [table for table in ALL_TABLES if table not in self.tables]
        if missing:
            msg = f"manifest does not declare tables {missing}"
            raise ValueError(msg)
        return self


def load_manifest(path: Path) -> Manifest:
    """Read and validate a manifest TOML file."""
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
        return Manifest.model_validate(data)
    except (OSError, tomllib.TOMLDecodeError, ValidationError) as error:
        msg = f"{path}: invalid manifest: {error}"
        raise SourceError(msg) from error
