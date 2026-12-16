"""Decides whether a failed call is tried again, and after how long."""

from __future__ import annotations

import random
from typing import Optional, Union

from ._errors import APIConnectionError, APIError, RateLimitError
from ._types import RetryOptions

_RETRYABLE_STATUS = frozenset({408, 500, 502, 503, 504})


def retry_delay(
    error: Union[APIError, APIConnectionError], attempt: int, policy: RetryOptions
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
    """
    if isinstance(error, APIError):
        if isinstance(error, RateLimitError):
            if error.limit_type in ("daily", "monthly"):
                return None
        elif error.status not in _RETRYABLE_STATUS:
            return None
        wait = error.response.retry_after
        if wait is not None:
            # A little jitter so many clients told to wait one second do not all return together.
            return None if wait > policy.max_retry_after else wait + random.random() * 0.25
    return backoff(attempt, policy.initial_delay, policy.max_delay)


def backoff(attempt: int, initial_delay: float, max_delay: float) -> float:
    """The wait after `attempt` failures in a row: it doubles each time, with jitter."""
    # A stream may try for days. The power stops growing before it is too large for a float.
    base = min(max_delay, initial_delay * 2 ** min(attempt - 1, 64))
    return float(base * (0.75 + random.random() * 0.5))
