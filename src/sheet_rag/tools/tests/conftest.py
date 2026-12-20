"""Fixtures for the tool tests: the sample database, loaded once per module."""

from collections.abc import Iterator
from pathlib import Path

import duckdb
import pytest

from sheet_rag.tests.builders import sample_database


@pytest.fixture(scope="module")
def sample_db(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The project's sample CSVs ingested into a DuckDB file shared by one module's tests."""
    return sample_database(pytestconfig.rootpath, tmp_path_factory.mktemp("db") / "sample.duckdb")


@pytest.fixture
def connection(sample_db: Path) -> Iterator[duckdb.DuckDBPyConnection]:
    """A read-only connection to the sample database, as the harness gives the tools."""
    with duckdb.connect(str(sample_db), read_only=True) as connection:
        yield connection
