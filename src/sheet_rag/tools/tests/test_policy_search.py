"""Tests for the `search_policy` stub."""

import pytest

from sheet_rag.contracts.models import Reason, SearchPolicyArgs
from sheet_rag.tools.policy_search import search_policy


@pytest.mark.parametrize(
    "query",
    ["How are amounts stored in thousands reported?", "collateral haircuts watchlist"],
    ids=["KA-5", "X-5"],
)
def test_the_stub_finds_no_supporting_passage(query: str) -> None:
    result = search_policy(SearchPolicyArgs(query=query))
    assert result.tool == "search_policy"
    assert result.finding == "unanswered"
    assert result.reason is Reason.NO_SUPPORTING_PASSAGE
    assert result.evidence == []
    assert result.sql is None
