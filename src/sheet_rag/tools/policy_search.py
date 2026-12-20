"""The `search_policy` tool (architecture §11.2): BM25, vector or hybrid search over sentences.

`PolicyIndex` scores every sentence chunk against the query with BM25 and simple lowercase
tokenization, and returns the top chunks whose score clears the threshold as `policy_passage`
evidence, each with its sentence citation. When no chunk clears it, the result is `unanswered`
with `no_supporting_passage`. The model never sees a passage the index did not return.

`find` adds lesson 8's other rankings (Decision 33 keeps all three, for demonstration). `vector`
embeds the query and ranks chunks by cosine similarity in the FAISS index (Step 71), keeping those
above `min_similarity`. `hybrid` fuses the BM25 hits that clear their threshold with the vector
hits by reciprocal rank fusion. Every mode builds the same evidence and citations.
"""

import re
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

from rank_bm25 import BM25Okapi

from sheet_rag.contracts.models import (
    Evidence,
    PolicyChunk,
    Reason,
    SearchPolicyArgs,
    ToolResult,
)
from sheet_rag.tools.fusion import reciprocal_rank_fusion
from sheet_rag.tools.vector_index import PolicyVectorIndex

TOKEN: Final = re.compile(r"[a-z0-9]+")
DEFAULT_TOP_K: Final = 3  # section 18: policy_top_k
DEFAULT_MIN_SCORE: Final = 0.5  # section 18: policy_min_score


def tokenize(text: str) -> list[str]:
    """Lowercase words and numbers; punctuation separates tokens."""
    return [match.group() for match in TOKEN.finditer(text.lower())]


class Retrieval(StrEnum):
    """How `find` ranks policy chunks."""

    BM25 = "bm25"
    VECTOR = "vector"
    HYBRID = "hybrid"


QueryEmbedder = Callable[[str], Awaitable[Sequence[float]]]
"""Turns a query into a vector with the model the index was built with: a network call."""


@dataclass(frozen=True)
class VectorSearch:
    """What vector ranking needs: the saved index, a query embedder and a similarity floor."""

    index: PolicyVectorIndex
    embed_query: QueryEmbedder
    min_similarity: float = 0.0


class PolicyIndex:
    """Sentence chunks searched by BM25, and by vector when given a `VectorSearch`."""

    def __init__(
        self,
        chunks: Sequence[PolicyChunk],
        *,
        top_k: int = DEFAULT_TOP_K,
        min_score: float = DEFAULT_MIN_SCORE,
        retrieval: Retrieval = Retrieval.BM25,
        vectors: VectorSearch | None = None,
    ) -> None:
        if top_k < 1:
            msg = f"top_k must be at least 1, not {top_k}"
            raise ValueError(msg)
        if retrieval is not Retrieval.BM25 and vectors is None:
            msg = f"{retrieval} retrieval needs a vector index"
            raise ValueError(msg)
        self._chunks = tuple(chunks)
        self._top_k = top_k
        self._min_score = min_score
        self.retrieval = retrieval
        self._vectors = vectors
        # BM25Okapi cannot be built over no documents; an empty index finds nothing.
        self._bm25 = BM25Okapi([tokenize(c.text) for c in self._chunks]) if self._chunks else None
        self._documents = frozenset(c.citation.source_id for c in self._chunks)

    def has_document(self, document_id: str) -> bool:
        """Whether a policy document id is in the index (§13.1 rule 5)."""
        return document_id in self._documents

    def search(self, args: SearchPolicyArgs) -> ToolResult:
        """BM25 only: the top chunks above the threshold as evidence, best first, or no passage."""
        return self._result(self._bm25_ranking(args.query))

    async def find(self, args: SearchPolicyArgs) -> ToolResult:
        """Search with the index's `retrieval`; only `vector` and `hybrid` call the embedder."""
        if self.retrieval is Retrieval.BM25:
            return self.search(args)
        vector_hits = await self._vector_ranking(args.query)
        if self.retrieval is Retrieval.VECTOR:
            return self._result(vector_hits)
        bm25_hits = self._bm25_ranking(args.query)
        by_id = {chunk.chunk_id: chunk for chunk in [*bm25_hits, *vector_hits]}
        rankings = [[chunk.chunk_id for chunk in hits] for hits in (bm25_hits, vector_hits)]
        return self._result([by_id[chunk_id] for chunk_id in reciprocal_rank_fusion(rankings)])

    def _result(self, ranked: Sequence[PolicyChunk]) -> ToolResult:
        """The first `top_k` ranked chunks as evidence, or no supporting passage."""
        hits = ranked[: self._top_k]
        if not hits:
            return ToolResult(
                tool="search_policy", finding="unanswered", reason=Reason.NO_SUPPORTING_PASSAGE
            )
        evidence = [
            Evidence(
                source_id=chunk.citation.source_id, kind="policy_passage", citation=chunk.citation
            )
            for chunk in hits
        ]
        return ToolResult(tool="search_policy", finding="found", evidence=evidence)

    def _bm25_ranking(self, query: str) -> list[PolicyChunk]:
        """Every chunk whose BM25 score clears the threshold, best first."""
        if self._bm25 is None:
            return []
        scores = [float(score) for score in self._bm25.get_scores(tokenize(query))]
        ranked = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
        return [self._chunks[i] for i in ranked if scores[i] > self._min_score]

    async def _vector_ranking(self, query: str) -> list[PolicyChunk]:
        """Every chunk above the similarity floor, closest first (strictly, like BM25's)."""
        if self._vectors is None:  # refused in __init__ for vector and hybrid retrieval
            return []
        index = self._vectors.index
        nearest = index.search(await self._vectors.embed_query(query), len(index))
        return [chunk for chunk, score in nearest if score > self._vectors.min_similarity]
