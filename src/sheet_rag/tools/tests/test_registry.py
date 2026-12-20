"""Tests for the tool allowlist and the source lookup."""

from datetime import date

import duckdb
import pytest

from sheet_rag.contracts.models import (
    LookupExposuresArgs,
    LookupExposuresCall,
    Reason,
    SearchPolicyArgs,
    SearchPolicyCall,
)
from sheet_rag.tools.exposures import lookup_exposures
from sheet_rag.tools.policy_search import search_policy
from sheet_rag.tools.registry import run_tool, source_exists

YEAR_END = date(2026, 12, 31)


def _exposure_call(counterparty: str) -> LookupExposuresCall:
    args = LookupExposuresArgs(counterparty=counterparty, as_of=YEAR_END)
    return LookupExposuresCall(tool="lookup_exposures", args=args)


def test_a_lookup_call_runs_the_exposure_tool(connection: duckdb.DuckDBPyConnection) -> None:
    call = _exposure_call("Acme Corp")
    assert run_tool(connection, call, "sean") == lookup_exposures(connection, call.args, "sean")


def test_the_user_id_reaches_the_tool(connection: duckdb.DuckDBPyConnection) -> None:
    call = _exposure_call("Initech")
    assert run_tool(connection, call, "sean").reason is Reason.ACCESS_DENIED
    assert run_tool(connection, call, "rates_analyst").finding == "found"


def test_a_policy_call_runs_the_policy_tool(connection: duckdb.DuckDBPyConnection) -> None:
    call = SearchPolicyCall(tool="search_policy", args=SearchPolicyArgs(query="haircuts"))
    assert run_tool(connection, call, "sean") == search_policy(call.args)


@pytest.mark.parametrize(
    ("source_id", "exists"),
    [
        ("EXP-002", True),
        ("SNAP-2026-12-31", True),
        ("EXP-999", False),
        ("CP-001", False),
        ("POL-001", False),
    ],
)
def test_source_exists_knows_exposure_rows_and_snapshots(
    connection: duckdb.DuckDBPyConnection, source_id: str, *, exists: bool
) -> None:
    assert source_exists(connection, source_id) is exists
