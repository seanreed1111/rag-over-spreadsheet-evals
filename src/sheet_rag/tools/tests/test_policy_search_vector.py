"""Tests for `PolicyIndex.find` with vector and hybrid retrieval, using fixed vectors.

The index holds one one-hot vector per policy sentence, so a query vector's cosine similarity
with a sentence is its value at that sentence's position once the vector is normalized; the
query vectors below are close to unit length, so their values are close to the similarities.
The embedder is a fake that returns a vector chosen per query and records each query: no API
call is made.
"""

import asyncio
from collections.abc import Sequence

import pytest

from sheet_rag.contracts.models import PolicyChunk, Reason, SearchPolicyArgs, ToolResult
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.policy_search import PolicyIndex, Retrieval, VectorSearch
from sheet_rag.tools.vector_index import PolicyVectorIndex

KA5_QUERY = "How are amounts stored in thousands reported?"  # BM25: POL-001#s2, POL-001#s1
X5_QUERY = "Do collateral haircuts apply to the watchlist?"  # BM25: POL-003#s1
NO_HIT_QUERY = "What is the weather like on the trading floor?"  # BM25: nothing
POSITIONS = ["POL-001#s1", "POL-001#s2", "POL-002#s1", "POL-003#s1", "POL-003#s2"]


class _FakeEmbedder:
    def __init__(self, vectors: dict[str, list[float]]) -> None:
        self.vectors = vectors
        self.queries: list[str] = []

    async def __call__(self, query: str) -> Sequence[float]:
        self.queries.append(query)
        return self.vectors[query]


def _toward(**weights: float) -> list[float]:
    """A query vector with the given weight on each named sentence, such as POL_002_s1=0.8."""
    named = {key.replace("_s", "#s").replace("_", "-"): value for key, value in weights.items()}
    return [named.get(chunk_id, 0.0) for chunk_id in POSITIONS]


@pytest.fixture(scope="module")
def chunks(pytestconfig: pytest.Config) -> list[PolicyChunk]:
    found = load_policies(pytestconfig.rootpath, "data/policies")
    assert [chunk.chunk_id for chunk in found] == POSITIONS
    return found


def _index(
    chunks: list[PolicyChunk],
    retrieval: Retrieval,
    embedder: _FakeEmbedder,
    min_similarity: float = 0.3,
) -> PolicyIndex:
    one_hot = [[1.0 if i == j else 0.0 for i in range(len(chunks))] for j in range(len(chunks))]
    vectors = PolicyVectorIndex.build("fake-embed", chunks, one_hot)
    search = VectorSearch(vectors, embedder, min_similarity=min_similarity)
    return PolicyIndex(chunks, retrieval=retrieval, vectors=search)


def _find(index: PolicyIndex, query: str) -> ToolResult:
    return asyncio.run(index.find(SearchPolicyArgs(query=query)))


def _ids(index: PolicyIndex, query: str, chunks: list[PolicyChunk]) -> list[str]:
    """The chunk ids of the evidence `find` returns, in order, found by their quotes."""
    result = _find(index, query)
    by_quote = {chunk.text: chunk.chunk_id for chunk in chunks}
    return [by_quote[evidence.citation.quote] for evidence in result.evidence]


def test_bm25_find_matches_search_and_embeds_nothing(chunks: list[PolicyChunk]) -> None:
    embedder = _FakeEmbedder({})
    bm25 = PolicyIndex(chunks)
    with_vectors = _index(chunks, Retrieval.BM25, embedder)
    for query in (KA5_QUERY, X5_QUERY, NO_HIT_QUERY):
        expected = bm25.search(SearchPolicyArgs(query=query))
        assert _find(with_vectors, query) == expected
        assert _find(bm25, query) == expected
    assert embedder.queries == []


def test_vector_ranks_by_similarity_above_the_floor(chunks: list[PolicyChunk]) -> None:
    embedder = _FakeEmbedder({X5_QUERY: _toward(POL_003_s1=0.8, POL_001_s1=0.5, POL_003_s2=0.2)})
    index = _index(chunks, Retrieval.VECTOR, embedder)
    # 0.8 and 0.5 clear the 0.3 floor; 0.2 does not, so the injected sentence stays out.
    assert _ids(index, X5_QUERY, chunks) == ["POL-003#s1", "POL-001#s1"]
    assert embedder.queries == [X5_QUERY]


def test_vector_with_nothing_above_the_floor_finds_no_passage(
    chunks: list[PolicyChunk],
) -> None:
    # Equal weight on all five sentences: a similarity of 1/sqrt(5) = 0.45 with each.
    embedder = _FakeEmbedder({NO_HIT_QUERY: [1.0] * len(POSITIONS)})
    index = _index(chunks, Retrieval.VECTOR, embedder, min_similarity=0.5)
    result = _find(index, NO_HIT_QUERY)
    assert result.finding == "unanswered"
    assert result.reason is Reason.NO_SUPPORTING_PASSAGE


def test_vector_keeps_only_top_k(chunks: list[PolicyChunk]) -> None:
    every = dict.fromkeys(["POL_001_s1", "POL_001_s2", "POL_002_s1", "POL_003_s1"], 0.5)
    embedder = _FakeEmbedder({KA5_QUERY: _toward(**every)})
    assert len(_ids(_index(chunks, Retrieval.VECTOR, embedder), KA5_QUERY, chunks)) == 3


def test_hybrid_fuses_bm25_and_vector_rankings(chunks: list[PolicyChunk]) -> None:
    # BM25 ranks POL-001#s2 then POL-001#s1; the vector POL-002#s1 then POL-001#s1.
    embedder = _FakeEmbedder({KA5_QUERY: _toward(POL_002_s1=0.8, POL_001_s1=0.6)})
    index = _index(chunks, Retrieval.HYBRID, embedder)
    # POL-001#s1 is in both (1/62 + 1/62) and rises to first; the two firsts tie at 1/61 and
    # keep first-seen order, BM25's before the vector's.
    assert _ids(index, KA5_QUERY, chunks) == ["POL-001#s1", "POL-001#s2", "POL-002#s1"]


def test_hybrid_still_answers_when_only_bm25_finds_something(
    chunks: list[PolicyChunk],
) -> None:
    embedder = _FakeEmbedder({X5_QUERY: _toward()})
    assert _ids(_index(chunks, Retrieval.HYBRID, embedder), X5_QUERY, chunks) == ["POL-003#s1"]


@pytest.mark.parametrize("retrieval", [Retrieval.VECTOR, Retrieval.HYBRID])
def test_vector_retrieval_without_a_vector_index_is_refused(
    chunks: list[PolicyChunk], retrieval: Retrieval
) -> None:
    with pytest.raises(ValueError, match=f"{retrieval} retrieval needs a vector index"):
        PolicyIndex(chunks, retrieval=retrieval)
