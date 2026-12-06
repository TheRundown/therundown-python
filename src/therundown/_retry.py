"""Decides whether a failed call is tried again, and after how long."""

from __future__ import annotations

import random
from typing import Optional

from ._errors import APIConnectionError, APIError, RateLimitError
from ._types import RetryOptions

_RETRYABLE_STATUS = frozenset({408, 500, 502, 503, 504})


def retry_delay(
    error: BaseException, attempt: int, policy: RetryOptions, rand: Optional[float] = None
) -> Optional[float]:
    """The wait before the next attempt, in seconds, or None when the error must not be retried.

    Retried: connection errors and timeouts; 408, 500, 502, 503 and 504; and a 429 unless it
    reports a daily or monthly data point limit or asks for a wait longer than
    `max_retry_after`. A `Retry-After` header sets the wait. Otherwise the wait doubles from
    `initial_delay` up to `max_delay`, with jitter.

    Args:
        error: What the attempt raised.
        attempt: The number of the attempt that just failed, starting at 1.
        policy: The retry settings.
        rand: A value in [0, 1), injectable for tests.
    """
    if rand is None:
        rand = random.random()
    if isinstance(error, APIConnectionError):
        return _backoff(attempt, policy, rand)
    if not isinstance(error, APIError):
        return None
    if isinstance(error, RateLimitError):
        if error.limit_type in ("daily", "monthly"):
            return None
    elif error.status not in _RETRYABLE_STATUS:
        return None
    retry_after = error.response.retry_after
    if retry_after is not None:
        # A little jitter so many clients told to wait one second do not all return together.
        return None if retry_after > policy.max_retry_after else retry_after + rand * 0.25
    return _backoff(attempt, policy, rand)


def _backoff(attempt: int, policy: RetryOptions, rand: float) -> float:
    base = min(policy.max_delay, policy.initial_delay * 2 ** (attempt - 1))
    return float(base * (0.75 + rand * 0.5))
