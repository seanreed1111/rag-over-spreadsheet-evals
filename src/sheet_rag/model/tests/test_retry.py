"""Tests for the retry policy."""

from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

import pytest

from sheet_rag.model.retry import RetryPolicy, is_retryable_status, retry_after_s

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)


def _policy(
    fraction: float = 1.0, *, base_delay_s: float = 0.5, max_delay_s: float = 10.0
) -> RetryPolicy:
    return RetryPolicy(
        base_delay_s=base_delay_s, max_delay_s=max_delay_s, random_fraction=lambda: fraction
    )


@pytest.mark.parametrize(
    ("status", "retryable"),
    [
        (429, True),
        (500, True),
        (502, True),
        (503, True),
        (599, True),
        (400, False),
        (401, False),
        (403, False),
        (404, False),
        (422, False),
        (200, False),
    ],
)
def test_429_and_5xx_are_retried_other_statuses_are_not(status: int, *, retryable: bool) -> None:
    assert is_retryable_status(status) is retryable


def test_retry_after_in_seconds() -> None:
    assert retry_after_s("7", NOW) == 7.0
    assert retry_after_s(" 0 ", NOW) == 0.0


def test_retry_after_as_an_http_date() -> None:
    header = format_datetime(NOW + timedelta(seconds=30), usegmt=True)
    assert retry_after_s(header, NOW) == 30.0


@pytest.mark.parametrize(
    "header",
    [None, "", "soon", "-5", "1.5", format_datetime(NOW - timedelta(seconds=5), usegmt=True)],
    ids=["absent", "empty", "garbled", "negative", "fraction", "past"],
)
def test_an_unusable_retry_after_is_ignored(header: str | None) -> None:
    assert retry_after_s(header, NOW) is None


def test_backoff_doubles_up_to_the_cap() -> None:
    policy = _policy(base_delay_s=0.5, max_delay_s=3.0)
    assert [policy.backoff_s(retry) for retry in range(5)] == [0.5, 1.0, 2.0, 3.0, 3.0]


def test_backoff_is_jittered_by_the_random_fraction() -> None:
    assert _policy(0.25).backoff_s(2) == 0.5  # a quarter of 0.5 x 2**2


def test_delay_honors_retry_after_over_the_backoff() -> None:
    assert _policy().delay_s(0, "4", NOW) == 4.0


def test_delay_falls_back_to_the_backoff() -> None:
    assert _policy().delay_s(1, "garbled", NOW) == 1.0
    assert _policy().delay_s(1, None, NOW) == 1.0


def test_delay_is_capped_so_a_bad_header_cannot_stall_the_run() -> None:
    assert _policy(max_delay_s=10.0).delay_s(0, "3600", NOW) == 10.0


def test_invalid_settings_are_refused() -> None:
    with pytest.raises(ValueError, match="max_retries"):
        RetryPolicy(max_retries=-1)
    with pytest.raises(ValueError, match="delays"):
        RetryPolicy(base_delay_s=0.0)
    with pytest.raises(ValueError, match="delays"):
        RetryPolicy(base_delay_s=20.0, max_delay_s=10.0)
