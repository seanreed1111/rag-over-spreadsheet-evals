"""Reciprocal rank fusion (RRF): one ranking from several, using ranks only.

Each ranking adds `1 / (k + rank)` to an item's score, with ranks counted from 1, and the items
are ordered by total score. Only ranks are used, so BM25 scores and cosine similarities, which
are on different scales, never need to be compared. `k = 60` is the constant from Cormack,
Clarke and Buettcher (2009); a larger k flattens the difference between the first ranks.
"""

from collections.abc import Hashable, Sequence
from typing import Final

RRF_K: Final = 60


def reciprocal_rank_fusion[T: Hashable](
    rankings: Sequence[Sequence[T]], *, k: int = RRF_K
) -> list[T]:
    """Every item in any ranking, best fused score first; ties keep first-seen order."""
    if k < 1:
        msg = f"k must be at least 1, not {k}"
        raise ValueError(msg)
    scores: dict[T, float] = {}
    for ranking in rankings:
        if len(set(ranking)) != len(ranking):
            msg = "a ranking lists an item twice"
            raise ValueError(msg)
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1 / (k + rank)
    # sorted() is stable and dicts keep insertion order, so equal scores stay first-seen first.
    return sorted(scores, key=lambda item: -scores[item])
