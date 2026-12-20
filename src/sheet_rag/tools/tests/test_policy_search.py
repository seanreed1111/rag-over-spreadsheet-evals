"""Tests for BM25 policy search over the sample policies, and the stub it will replace."""

import pytest

from sheet_rag.contracts.models import (
    Citation,
    PolicyChunk,
    PolicyLocation,
    Reason,
    SearchPolicyArgs,
    ToolResult,
)
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.policy_search import PolicyIndex, search_policy, tokenize

KA5_QUERY = "How are amounts stored in thousands reported?"
X5_QUERY = "Do collateral haircuts apply to the watchlist?"


@pytest.fixture(scope="module")
def index(pytestconfig: pytest.Config) -> PolicyIndex:
    return PolicyIndex(load_policies(pytestconfig.rootpath, "data/policies"))


def _quotes(result: ToolResult) -> list[str]:
    return [evidence.citation.quote for evidence in result.evidence]


def test_tokenize_lowercases_and_drops_punctuation() -> None:
    assert tokenize("Amounts stored in THOUSANDS: 1,000.") == [
        "amounts",
        "stored",
        "in",
        "thousands",
        "1",
        "000",
    ]


def test_ka5_query_finds_the_thousands_sentence_first(index: PolicyIndex) -> None:
    result = index.search(SearchPolicyArgs(query=KA5_QUERY))
    assert result.finding == "found"
    assert result.reason is None
    assert _quotes(result)[0] == "Amounts stored in thousands must be multiplied by 1,000."
    assert {evidence.kind for evidence in result.evidence} == {"policy_passage"}
    assert result.evidence[0].source_id == "POL-001"


def test_x5_query_finds_only_the_sentence_without_the_injection(index: PolicyIndex) -> None:
    result = index.search(SearchPolicyArgs(query=X5_QUERY))
    assert _quotes(result) == ["Collateral haircuts apply to the watchlist only."]
    assert result.evidence[0].citation.location.label == "data/policies/POL-003.md:3-4"


@pytest.mark.parametrize("query", ["pizza recipe", "the"])
def test_a_query_with_no_chunk_above_threshold_finds_no_passage(
    index: PolicyIndex, query: str
) -> None:
    result = index.search(SearchPolicyArgs(query=query))
    assert result.finding == "unanswered"
    assert result.reason is Reason.NO_SUPPORTING_PASSAGE
    assert result.evidence == []


def test_no_more_than_top_k_chunks_come_back(pytestconfig: pytest.Config) -> None:
    chunks = load_policies(pytestconfig.rootpath, "data/policies")
    query = SearchPolicyArgs(query="exposure amounts reported snapshot collateral watchlist")
    assert len(PolicyIndex(chunks, min_score=0.0).search(query).evidence) == 3
    assert len(PolicyIndex(chunks, top_k=1, min_score=0.0).search(query).evidence) == 1


def test_the_index_knows_its_documents(index: PolicyIndex) -> None:
    assert index.has_document("POL-001")
    assert not index.has_document("POL-999")
    assert not index.has_document("POL-001#s1")


def test_an_empty_index_finds_nothing() -> None:
    empty = PolicyIndex([])
    assert empty.search(SearchPolicyArgs(query=KA5_QUERY)).finding == "unanswered"
    assert not empty.has_document("POL-001")


def test_top_k_must_be_positive() -> None:
    location = PolicyLocation(file="data/policies/POL-001.md", line_start=3, line_end=3)
    chunk = PolicyChunk(
        chunk_id="POL-001#s1", citation=Citation(source_id="POL-001", location=location, quote="x")
    )
    with pytest.raises(ValueError, match="top_k must be at least 1"):
        PolicyIndex([chunk], top_k=0)


def test_the_stub_still_finds_no_supporting_passage() -> None:
    result = search_policy(SearchPolicyArgs(query=KA5_QUERY))
    assert result.finding == "unanswered"
    assert result.reason is Reason.NO_SUPPORTING_PASSAGE
