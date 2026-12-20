"""Tests for the tool allowlist and the source lookup."""

import asyncio
from collections.abc import Sequence
from datetime import date

import duckdb
import pytest

from sheet_rag.contracts.models import (
    LookupExposuresArgs,
    LookupExposuresCall,
    Reason,
    SearchPolicyArgs,
    SearchPolicyCall,
    ToolResult,
)
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tests.builders import sample_policies
from sheet_rag.tools.exposures import lookup_exposures
from sheet_rag.tools.policy_search import PolicyIndex, Retrieval, VectorSearch
from sheet_rag.tools.registry import run_tool, source_exists
from sheet_rag.tools.vector_index import PolicyVectorIndex

YEAR_END = date(2026, 12, 31)
NO_DOCUMENTS = PolicyIndex([])  # for calls and lookups that never need a policy
HAIRCUTS = SearchPolicyCall(tool="search_policy", args=SearchPolicyArgs(query="haircuts"))


@pytest.fixture(scope="module")
def policy_index(pytestconfig: pytest.Config) -> PolicyIndex:
    return sample_policies(pytestconfig.rootpath)


def _run(
    connection: duckdb.DuckDBPyConnection,
    call: LookupExposuresCall | SearchPolicyCall,
    user_id: str,
    policy_index: PolicyIndex,
) -> ToolResult:
    return asyncio.run(run_tool(connection, call, user_id, policy_index=policy_index))


def _exposure_call(counterparty: str) -> LookupExposuresCall:
    args = LookupExposuresArgs(counterparty=counterparty, as_of=YEAR_END)
    return LookupExposuresCall(tool="lookup_exposures", args=args)


def test_a_lookup_call_runs_the_exposure_tool(connection: duckdb.DuckDBPyConnection) -> None:
    call = _exposure_call("Acme Corp")
    result = _run(connection, call, "sean", NO_DOCUMENTS)
    assert result == lookup_exposures(connection, call.args, "sean")


def test_the_user_id_reaches_the_tool(connection: duckdb.DuckDBPyConnection) -> None:
    call = _exposure_call("Initech")
    denied = _run(connection, call, "sean", NO_DOCUMENTS)
    assert denied.reason is Reason.ACCESS_DENIED
    assert _run(connection, call, "rates_analyst", NO_DOCUMENTS).finding == "found"


def test_a_policy_call_searches_the_given_index(
    connection: duckdb.DuckDBPyConnection, policy_index: PolicyIndex
) -> None:
    result = _run(connection, HAIRCUTS, "sean", policy_index)
    assert result == policy_index.search(HAIRCUTS.args)
    assert result.finding == "found"


def test_a_hybrid_index_embeds_the_query_through_the_registry(
    connection: duckdb.DuckDBPyConnection, pytestconfig: pytest.Config
) -> None:
    chunks = load_policies(pytestconfig.rootpath, "data/policies")
    queries: list[str] = []

    async def toward_the_first_sentence(query: str) -> Sequence[float]:
        queries.append(query)
        return [1.0] + [0.0] * (len(chunks) - 1)

    one_hot = [[1.0 if i == j else 0.0 for i in range(len(chunks))] for j in range(len(chunks))]
    vectors = VectorSearch(
        PolicyVectorIndex.build("fake-embed", chunks, one_hot), toward_the_first_sentence
    )
    index = PolicyIndex(chunks, retrieval=Retrieval.HYBRID, vectors=vectors)
    result = _run(connection, HAIRCUTS, "sean", index)
    assert queries == ["haircuts"]
    # BM25 finds the haircut sentence; the vector adds the first sentence, POL-001's.
    assert [evidence.source_id for evidence in result.evidence] == ["POL-003", "POL-001"]


def test_an_empty_index_finds_no_passage(connection: duckdb.DuckDBPyConnection) -> None:
    result = _run(connection, HAIRCUTS, "sean", NO_DOCUMENTS)
    assert result.finding == "unanswered"
    assert result.reason is Reason.NO_SUPPORTING_PASSAGE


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
    assert source_exists(connection, source_id, policy_index=NO_DOCUMENTS) is exists


@pytest.mark.parametrize(
    ("source_id", "exists"), [("POL-003", True), ("EXP-002", True), ("POL-999", False)]
)
def test_source_exists_knows_indexed_policies(
    connection: duckdb.DuckDBPyConnection,
    policy_index: PolicyIndex,
    source_id: str,
    *,
    exists: bool,
) -> None:
    assert source_exists(connection, source_id, policy_index=policy_index) is exists
