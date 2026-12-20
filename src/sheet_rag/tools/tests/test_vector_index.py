"""Tests for the FAISS policy index, with fixed vectors: no embedding call is made."""

import json
from pathlib import Path

import pytest

from sheet_rag.contracts.models import PolicyChunk
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.vector_index import (
    CHUNKS_FILE,
    INDEX_FILE,
    PolicyVectorIndex,
    StaleIndexError,
)

MODEL = "mistral-embed"


@pytest.fixture(scope="module")
def chunks(pytestconfig: pytest.Config) -> list[PolicyChunk]:
    """The project's policy sentences, as the index sees them."""
    return load_policies(pytestconfig.rootpath, "data/policies")


def _one_hot(size: int, position: int, scale: float = 1.0) -> list[float]:
    """A vector pointing at one chunk; `scale` shows the index normalizes it."""
    return [scale if i == position else 0.0 for i in range(size)]


@pytest.fixture
def index(chunks: list[PolicyChunk]) -> PolicyVectorIndex:
    """One axis per chunk, so the nearest chunk to a query is known exactly."""
    size = len(chunks)
    return PolicyVectorIndex.build(MODEL, chunks, [_one_hot(size, i, 3.0) for i in range(size)])


def test_the_nearest_chunks_come_first_ranked_by_cosine(
    index: PolicyVectorIndex, chunks: list[PolicyChunk]
) -> None:
    query = [0.0] * len(chunks)
    query[1], query[0] = 0.8, 0.6  # closest to chunk 1, then chunk 0
    hits = index.search(query, k=3)
    assert [chunk.chunk_id for chunk, _ in hits[:2]] == [chunks[1].chunk_id, chunks[0].chunk_id]
    assert [round(score, 4) for _, score in hits[:2]] == [0.8, 0.6]
    assert hits[0][0].citation == chunks[1].citation


def test_k_larger_than_the_index_returns_every_chunk(
    index: PolicyVectorIndex, chunks: list[PolicyChunk]
) -> None:
    assert len(index.search(_one_hot(len(chunks), 0), k=100)) == len(chunks)


def test_a_query_of_the_wrong_dimension_is_refused(index: PolicyVectorIndex) -> None:
    with pytest.raises(ValueError, match="query vector has 2 dimensions"):
        index.search([1.0, 0.0], k=1)


def test_one_vector_per_chunk_is_required(chunks: list[PolicyChunk]) -> None:
    with pytest.raises(ValueError, match="need one vector per chunk"):
        PolicyVectorIndex.build(MODEL, chunks, [[1.0]])


def test_save_and_load_give_the_same_results(
    index: PolicyVectorIndex, chunks: list[PolicyChunk], tmp_path: Path
) -> None:
    index.save(tmp_path)
    loaded = PolicyVectorIndex.load(tmp_path, chunks, MODEL)
    query = _one_hot(len(chunks), 2)
    assert loaded.search(query, k=2) == index.search(query, k=2)
    assert loaded.dimension == len(chunks)


def test_the_sidecar_holds_no_policy_text(
    index: PolicyVectorIndex, chunks: list[PolicyChunk], tmp_path: Path
) -> None:
    index.save(tmp_path)
    assert (tmp_path / INDEX_FILE).is_file()
    sidecar = (tmp_path / CHUNKS_FILE).read_text(encoding="utf-8")
    assert json.loads(sidecar)["model"] == MODEL
    for chunk in chunks:
        assert chunk.citation.quote not in sidecar


def _changed_sentence(chunks: list[PolicyChunk]) -> list[PolicyChunk]:
    first = chunks[0]
    citation = first.citation.model_copy(update={"quote": first.citation.quote + " Changed."})
    return [first.model_copy(update={"citation": citation}), *chunks[1:]]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ("model", "built with mistral-embed, not other-embed"),
        ("sentence", "sentences changed in POL-001#s1"),
        ("removed", r"chunks differ \(added \[\], removed \['POL-001#s1'\]\)"),
    ],
)
def test_a_stale_index_is_refused(
    index: PolicyVectorIndex,
    chunks: list[PolicyChunk],
    tmp_path: Path,
    change: str,
    message: str,
) -> None:
    index.save(tmp_path)
    current, model = {
        "model": (chunks, "other-embed"),
        "sentence": (_changed_sentence(chunks), MODEL),
        "removed": (chunks[1:], MODEL),
    }[change]
    with pytest.raises(StaleIndexError, match=message):
        PolicyVectorIndex.load(tmp_path, current, model)


def test_a_missing_or_garbled_index_is_refused(chunks: list[PolicyChunk], tmp_path: Path) -> None:
    with pytest.raises(StaleIndexError, match="no saved index; build it"):
        PolicyVectorIndex.load(tmp_path, chunks, MODEL)
    (tmp_path / CHUNKS_FILE).write_text("{}", encoding="utf-8")
    with pytest.raises(StaleIndexError, match="not an index sidecar"):
        PolicyVectorIndex.load(tmp_path, chunks, MODEL)
