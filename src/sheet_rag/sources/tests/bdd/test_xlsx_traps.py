"""The XLSX trap scenarios (architecture §15.4): one per trap workbook, added in lesson 7."""

import shutil
from pathlib import Path

import pytest
from pytest_bdd import scenarios

from sheet_rag.ingest.pipeline import ingest
from sheet_rag.ingest.validate import ValidatedTables
from sheet_rag.sources.tests.bdd.steps.xlsx_traps import xlsx_trap_steps


@pytest.fixture(scope="session")
def trap_root(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A session folder holding a copy of `data/`; trap workbooks and manifests go next to it."""
    root = tmp_path_factory.mktemp("traps")
    shutil.copytree(pytestconfig.rootpath / "data", root / "data")
    return root


@pytest.fixture(scope="session")
def csv_tables(pytestconfig: pytest.Config) -> ValidatedTables:
    """The validated CSV tables every trap is compared with."""
    tables = ingest(pytestconfig.rootpath / "sources.toml").tables
    assert tables is not None, "the CSV sources must ingest"
    return tables


xlsx_trap_steps()
scenarios("features/xlsx_traps.feature")
