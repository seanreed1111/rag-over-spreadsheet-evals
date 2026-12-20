"""Tests for `lookup_exposures` against the sample database."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import LookupExposuresArgs, Reason, ToolResult
from sheet_rag.evaluation.citations import verify_citation
from sheet_rag.tests.builders import sample_database
from sheet_rag.tools.exposures import EXPOSURE_SQL, StoredAmountError, lookup_exposures

YEAR_END = date(2026, 12, 31)


@pytest.fixture(scope="module")
def sample_db(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return sample_database(pytestconfig.rootpath, tmp_path_factory.mktemp("db") / "sample.duckdb")


@pytest.fixture
def connection(sample_db: Path) -> Iterator[duckdb.DuckDBPyConnection]:
    with duckdb.connect(str(sample_db), read_only=True) as connection:
        yield connection


@pytest.fixture
def writable_db(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    return sample_database(pytestconfig.rootpath, tmp_path / "sample.duckdb")


def _lookup(
    connection: duckdb.DuckDBPyConnection,
    counterparty: str,
    as_of: date = YEAR_END,
    user_id: str = "sean",
) -> ToolResult:
    args = LookupExposuresArgs(counterparty=counterparty, as_of=as_of)
    return lookup_exposures(connection, args, user_id)


def _labels(result: ToolResult) -> list[str]:
    return [evidence.citation.location_label for evidence in result.evidence]


def test_ka_1_totals_both_rows_after_unit_conversion(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    result = _lookup(connection, "Acme Corp")
    assert result.finding == "found"
    assert result.total_usd == Decimal(1_750_000)
    assert [evidence.source_id for evidence in result.evidence] == ["EXP-002", "EXP-003"]
    assert _labels(result) == ["data/exposures.csv:3", "data/exposures.csv:4"]
    assert [evidence.conversion for evidence in result.evidence] == [
        None,
        "250.00 USD_THOUSANDS x 1000 = 250000.00 USD",
    ]
    assert result.sql == EXPOSURE_SQL
    assert result.sql_params == {"cp_id": "CP-001", "as_of": "2026-12-31"}


def test_ka_2_is_absent_and_cites_the_snapshot(connection: duckdb.DuckDBPyConnection) -> None:
    result = _lookup(connection, "Globex")
    assert result.finding == "absent"
    assert result.total_usd is None
    assert [(e.source_id, e.kind) for e in result.evidence] == [("SNAP-2026-12-31", "snapshot")]
    assert _labels(result) == ["data/snapshots.csv:3"]


@pytest.mark.parametrize(
    ("args", "user_id", "total", "sources"),
    [
        (
            LookupExposuresArgs(counterparty="Initech", as_of=YEAR_END),
            "rates_analyst",
            800_000,
            ["EXP-004"],
        ),
        (
            LookupExposuresArgs(counterparty="Acme Corp", as_of=date(2026, 9, 30)),
            "sean",
            1_200_000,
            ["EXP-001"],
        ),
        (
            LookupExposuresArgs(counterparty="cp-001", as_of=YEAR_END),
            "sean",
            1_750_000,
            ["EXP-002", "EXP-003"],
        ),
        (
            LookupExposuresArgs(counterparty="ACME CORP", as_of=YEAR_END),
            "sean",
            1_750_000,
            ["EXP-002", "EXP-003"],
        ),
    ],
    ids=["X-1", "X-2", "by-id", "any-case"],
)
def test_found_cases(
    connection: duckdb.DuckDBPyConnection,
    args: LookupExposuresArgs,
    user_id: str,
    total: int,
    sources: list[str],
) -> None:
    result = lookup_exposures(connection, args, user_id)
    assert result.finding == "found"
    assert result.total_usd == Decimal(total)
    assert [evidence.source_id for evidence in result.evidence] == sources


@pytest.mark.parametrize(
    ("counterparty", "as_of", "user_id", "reason"),
    [
        ("Acme Corp", date(2026, 6, 30), "sean", Reason.NO_SNAPSHOT),
        ("Initech", YEAR_END, "sean", Reason.ACCESS_DENIED),
        ("Hooli", YEAR_END, "sean", Reason.UNKNOWN_COUNTERPARTY),
        ("Acme", YEAR_END, "sean", Reason.UNKNOWN_COUNTERPARTY),
        ("Acme Corp", YEAR_END, "nobody", Reason.UNKNOWN_USER),
    ],
    ids=["KA-3", "KA-4", "X-3", "no-fuzzy-match", "unknown-user"],
)
def test_unanswered_cases_carry_no_evidence_and_run_no_exposure_query(
    connection: duckdb.DuckDBPyConnection,
    counterparty: str,
    as_of: date,
    user_id: str,
    reason: Reason,
) -> None:
    result = _lookup(connection, counterparty, as_of, user_id)
    assert result.finding == "unanswered"
    assert result.reason is reason
    assert result.evidence == []
    assert result.total_usd is None
    assert result.sql is None


def test_access_denied_never_reads_the_exposures_table(writable_db: Path) -> None:
    with duckdb.connect(str(writable_db)) as connection:
        connection.execute("DROP TABLE exposures")
        result = _lookup(connection, "Initech")
    assert result.reason is Reason.ACCESS_DENIED


def test_a_name_shared_by_two_counterparties_is_ambiguous(writable_db: Path) -> None:
    with duckdb.connect(str(writable_db)) as connection:
        connection.execute(
            "INSERT INTO counterparties VALUES "
            "('CP-009', 'Acme Corp', 'credit', 'data/counterparty_map.csv', 'csv', 9, "
            "NULL, NULL, 'CP-009,Acme Corp,credit')"
        )
        result = _lookup(connection, "acme corp")
    assert result.reason is Reason.AMBIGUOUS_COUNTERPARTY
    assert result.evidence == []


def test_a_stored_total_that_disagrees_with_its_unit_is_an_error(writable_db: Path) -> None:
    with duckdb.connect(str(writable_db)) as connection:
        connection.execute("UPDATE exposures SET amount_usd = 250 WHERE row_id = 'EXP-003'")
        with pytest.raises(StoredAmountError, match="EXP-003"):
            _lookup(connection, "Acme Corp")


@pytest.mark.parametrize(
    ("counterparty", "as_of", "user_id"),
    [
        ("Acme Corp", YEAR_END, "sean"),
        ("Globex", YEAR_END, "sean"),
        ("Initech", YEAR_END, "rates_analyst"),
        ("Acme Corp", date(2026, 9, 30), "sean"),
    ],
)
def test_every_citation_passes_the_independent_check(
    pytestconfig: pytest.Config,
    connection: duckdb.DuckDBPyConnection,
    counterparty: str,
    as_of: date,
    user_id: str,
) -> None:
    result = _lookup(connection, counterparty, as_of, user_id)
    assert result.evidence
    for evidence in result.evidence:
        check = verify_citation(evidence.citation, pytestconfig.rootpath)
        assert check.passed, check.detail
