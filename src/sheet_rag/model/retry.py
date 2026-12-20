"""When and how long to wait before retrying a model call (architecture §12.2).

Pure rules with no HTTP in them, so they can be tested exactly. Timeouts, connection errors,
429 and 5xx are retried; any other 4xx is not, because sending the same request again cannot
fix it. The wait is exponential backoff with full jitter, unless the server sent `Retry-After`,
in seconds or as an HTTP date, which is honored. Every wait is capped, so a bad header cannot
stall a run past its timeout. Mistral does not document whether its 429 carries `Retry-After`
(`docs/mistral-findings.md`), so the backoff is the usual path.
"""

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from http import HTTPStatus
from typing import Final

TOO_MANY_REQUESTS: Final = HTTPStatus.TOO_MANY_REQUESTS
SERVER_ERRORS: Final = range(500, 600)


def is_retryable_status(status: int) -> bool:
    """Whether a reply with this status is worth retrying: 429 and every 5xx."""
    return status == TOO_MANY_REQUESTS or status in SERVER_ERRORS


def retry_after_s(header: str | None, now: datetime) -> float | None:
    """The wait a `Retry-After` header asks for, or None when it is absent, garbled or past."""
    if header is None or not header.strip():
        return None
    value = header.strip()
    if value.isdigit():
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    wait = (when - now).total_seconds()
    return wait if wait > 0 else None


@dataclass(frozen=True)
class RetryPolicy:
    """How many retries, and how long to wait before each."""

    max_retries: int = 2
    base_delay_s: float = 0.5
    max_delay_s: float = 10.0
    random_fraction: Callable[[], float] = field(default=random.random, repr=False)

    def __post_init__(self) -> None:
        """Refuse settings that would retry forever or wait a negative time."""
        if self.max_retries < 0:
            msg = f"max_retries must be at least 0, got {self.max_retries}"
            raise ValueError(msg)
        if not (math.isfinite(self.base_delay_s) and 0 < self.base_delay_s <= self.max_delay_s):
            msg = "delays must satisfy 0 < base_delay_s <= max_delay_s"
            raise ValueError(msg)

    def backoff_s(self, retry: int) -> float:
        """The jittered wait before retry number `retry` (0 for the first retry)."""
        ceiling = min(self.max_delay_s, math.ldexp(self.base_delay_s, retry))  # base x 2**retry
        return ceiling * self.random_fraction()

    def delay_s(self, retry: int, retry_after: str | None, now: datetime) -> float:
        """The wait before retry number `retry`: the server's `Retry-After` if usable, capped."""
        asked = retry_after_s(retry_after, now)
        wait = asked if asked is not None else self.backoff_s(retry)
        return min(wait, self.max_delay_s)
