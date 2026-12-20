"""The `search_policy` tool (architecture §11.2): BM25 over policy sentence chunks.

`PolicyIndex` scores every sentence chunk against the query with BM25 and simple lowercase
tokenization, and returns the top chunks whose score clears the threshold as `policy_passage`
evidence, each with its sentence citation. When no chunk clears it, the result is `unanswered`
with `no_supporting_passage`. The model never sees a passage the index did not return.

The module-level `search_policy` stub stays until the registry is given an index (Step 19).
"""

import re
from collections.abc import Sequence
from typing import Final

from rank_bm25 import BM25Okapi

from sheet_rag.contracts.models import (
    Evidence,
    PolicyChunk,
    Reason,
    SearchPolicyArgs,
    ToolResult,
)

TOKEN: Final = re.compile(r"[a-z0-9]+")
DEFAULT_TOP_K: Final = 3  # section 18: policy_top_k
DEFAULT_MIN_SCORE: Final = 0.5  # section 18: policy_min_score


def tokenize(text: str) -> list[str]:
    """Lowercase words and numbers; punctuation separates tokens."""
    return [match.group() for match in TOKEN.finditer(text.lower())]


class PolicyIndex:
    """BM25 over sentence chunks, with a top-k and a minimum score."""

    def __init__(
        self,
        chunks: Sequence[PolicyChunk],
        *,
        top_k: int = DEFAULT_TOP_K,
        min_score: float = DEFAULT_MIN_SCORE,
    ) -> None:
        if top_k < 1:
            msg = f"top_k must be at least 1, not {top_k}"
            raise ValueError(msg)
        self._chunks = tuple(chunks)
        self._top_k = top_k
        self._min_score = min_score
        # BM25Okapi cannot be built over no documents; an empty index finds nothing.
        self._bm25 = BM25Okapi([tokenize(c.text) for c in self._chunks]) if self._chunks else None
        self._documents = frozenset(c.citation.source_id for c in self._chunks)

    def has_document(self, document_id: str) -> bool:
        """Whether a policy document id is in the index (§13.1 rule 5)."""
        return document_id in self._documents

    def search(self, args: SearchPolicyArgs) -> ToolResult:
        """The top chunks above the threshold as evidence, best first, or no passage."""
        hits = self._scored(args.query)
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

    def _scored(self, query: str) -> list[PolicyChunk]:
        if self._bm25 is None:
            return []
        scores = [float(score) for score in self._bm25.get_scores(tokenize(query))]
        ranked = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
        return [self._chunks[i] for i in ranked[: self._top_k] if scores[i] > self._min_score]


def search_policy(args: SearchPolicyArgs) -> ToolResult:
    """Find policy passages for the query; the stub never finds one."""
    del args  # no index to search until lesson 4
    return ToolResult(
        tool="search_policy", finding="unanswered", reason=Reason.NO_SUPPORTING_PASSAGE
    )
