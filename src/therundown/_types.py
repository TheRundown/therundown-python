"""Option types shared by the sync and the async client."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, NamedTuple, Optional


@dataclass(frozen=True)
class RetryOptions:
    """How long the client waits between retries.

    Attributes:
        initial_delay: The first wait, in seconds. Each later wait doubles.
        max_delay: The longest computed wait, in seconds.
        max_retry_after: The longest `Retry-After` the client will wait for, in seconds.
            A longer one, such as a daily data point limit, is raised at once instead of
            waited out.
    """

    initial_delay: float = 0.5
    max_delay: float = 8.0
    max_retry_after: float = 60.0


class RequestOptions(NamedTuple):
    """Options for one call. Each resource method takes these as keyword arguments."""

    timeout: Optional[float] = None
    max_retries: Optional[int] = None
    extra_headers: Optional[Mapping[str, str]] = None


NO_OPTIONS = RequestOptions()
