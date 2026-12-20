"""Tests for reciprocal rank fusion."""

import pytest

from sheet_rag.tools.fusion import RRF_K, reciprocal_rank_fusion


def test_an_item_both_rankings_agree_on_comes_first() -> None:
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["b", "c", "a"]])
    # a: 1/61 + 1/63, b: 1/62 + 1/61, c: 1/63 + 1/62
    assert fused == ["b", "a", "c"]


def test_an_item_in_one_ranking_only_still_comes_back() -> None:
    assert reciprocal_rank_fusion([["a"], ["b", "a"]]) == ["a", "b"]


def test_equal_scores_keep_first_seen_order() -> None:
    assert reciprocal_rank_fusion([["a", "b"], ["b", "a"]]) == ["a", "b"]
    assert reciprocal_rank_fusion([["x"], ["y"]]) == ["x", "y"]


def test_one_ranking_is_returned_unchanged() -> None:
    assert reciprocal_rank_fusion([["c", "a", "b"]]) == ["c", "a", "b"]


def test_no_rankings_give_nothing() -> None:
    assert reciprocal_rank_fusion([]) == []
    assert reciprocal_rank_fusion([[], []]) == []


def test_k_sets_how_much_the_first_rank_counts() -> None:
    # a is first in one ranking and fourth in the other; b is second in both.
    rankings = [["a", "b", "x", "y"], ["c", "b", "d", "a"]]
    # k = 1: a = 1/2 + 1/5 = 0.70 beats b = 1/3 + 1/3 = 0.67.
    assert reciprocal_rank_fusion(rankings, k=1)[0] == "a"
    # k = 60: b = 2/62 = 0.03226 beats a = 1/61 + 1/64 = 0.03202.
    assert reciprocal_rank_fusion(rankings, k=RRF_K)[0] == "b"


def test_bad_input_is_refused() -> None:
    with pytest.raises(ValueError, match="k must be at least 1"):
        reciprocal_rank_fusion([["a"]], k=0)
    with pytest.raises(ValueError, match="lists an item twice"):
        reciprocal_rank_fusion([["a", "a"]])
