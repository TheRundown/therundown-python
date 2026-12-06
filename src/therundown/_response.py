"""What a call returns: the parsed body and the details of the HTTP response."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Generic, Optional, TypeVar

import httpx

__all__ = ["APIResult", "ResponseInfo"]

T = TypeVar("T")

_INTEGER = re.compile(r"^-?[0-9]+$")
_SECONDS = re.compile(r"^[0-9]+(\.[0-9]+)?$")


@dataclass(frozen=True)
class ResponseInfo:
    """Details of one HTTP response.

    The usage fields come from the `X-Datapoints-*` and related headers and are `None`
    when the API did not send that header.

    Attributes:
        status: The HTTP status code.
        headers: Every response header.
        request_id: An id for this request, from `X-Request-Id` or else `CF-Ray`. Quote it
            to support.
        retries: How many times the call was retried before this response arrived.
        datapoints: Data points this response used (`X-Datapoints`).
        datapoints_used: Data points used in the current window (`X-Datapoints-Used`).
        datapoints_remaining: Data points left in the current window
            (`X-Datapoints-Remaining`).
        datapoints_limit: Data points included in the current window (`X-Datapoints-Limit`).
        datapoints_period: The window: `daily`, `weekly` or `monthly`
            (`X-Datapoints-Period`).
        datapoints_reset: When the current window resets, as the API sends it
            (`X-Datapoints-Reset`).
        tier: The key's plan (`X-Tier`).
        rate_limit: Requests per second allowed for the key (`X-Rate-Limit`).
        data_delay_seconds: Delay applied to the data for this key, in seconds
            (`X-Data-Delay-Seconds`).
        retry_after: Seconds to wait before trying again (`Retry-After`).
    """

    status: int
    headers: httpx.Headers
    request_id: Optional[str]
    retries: int
    datapoints: Optional[int]
    datapoints_used: Optional[int]
    datapoints_remaining: Optional[int]
    datapoints_limit: Optional[int]
    datapoints_period: Optional[str]
    datapoints_reset: Optional[str]
    tier: Optional[str]
    rate_limit: Optional[int]
    data_delay_seconds: Optional[int]
    retry_after: Optional[float]


@dataclass(frozen=True)
class APIResult(Generic[T]):
    """What every call returns.

    Attributes:
        data: The response body as typed models. Call `model_dump()` on it for plain dicts.
        response: Status, headers, request id and the usage figures the API reports in
            headers.
    """

    data: T
    response: ResponseInfo


def _text(headers: httpx.Headers, name: str) -> Optional[str]:
    value = headers.get(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


def _integer(headers: httpx.Headers, name: str) -> Optional[int]:
    value = _text(headers, name)
    return int(value) if value is not None and _INTEGER.match(value) else None


def parse_retry_after(value: Optional[str], now: Optional[float] = None) -> Optional[float]:
    """Reads `Retry-After`: a number of seconds, or an HTTP date turned into the seconds from
    now until then (never below 0). Anything else is None."""
    if value is None:
        return None
    value = value.strip()
    if _SECONDS.match(value):
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when is None:
        return None
    return max(0.0, when.timestamp() - (time.time() if now is None else now))


def response_info(status: int, headers: httpx.Headers, retries: int) -> ResponseInfo:
    """Builds the response details from a status and headers."""
    return ResponseInfo(
        status=status,
        headers=headers,
        request_id=_text(headers, "X-Request-Id") or _text(headers, "CF-Ray"),
        retries=retries,
        datapoints=_integer(headers, "X-Datapoints"),
        datapoints_used=_integer(headers, "X-Datapoints-Used"),
        datapoints_remaining=_integer(headers, "X-Datapoints-Remaining"),
        datapoints_limit=_integer(headers, "X-Datapoints-Limit"),
        datapoints_period=_text(headers, "X-Datapoints-Period"),
        datapoints_reset=_text(headers, "X-Datapoints-Reset"),
        tier=_text(headers, "X-Tier"),
        rate_limit=_integer(headers, "X-Rate-Limit"),
        data_delay_seconds=_integer(headers, "X-Data-Delay-Seconds"),
        retry_after=parse_retry_after(headers.get("Retry-After")),
    )
