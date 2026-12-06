"""Every error this package raises."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    import httpx

    from ._response import ResponseInfo

__all__ = [
    "APIConnectionError",
    "APIError",
    "APITimeoutError",
    "AuthenticationError",
    "BadRequestError",
    "InvalidArgumentError",
    "MissingAPIKeyError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "ServerError",
    "TheRundownError",
    "UnexpectedResponseError",
]

_SITE = "https://therundown.io"


class TheRundownError(Exception):
    """The base class of every error this package raises."""


class InvalidArgumentError(TheRundownError, ValueError):
    """An argument failed validation. Raised before any request is sent."""


class MissingAPIKeyError(TheRundownError):
    """A call that needs an API key was made on a client that has none. Nothing was sent."""

    def __init__(self) -> None:
        super().__init__(
            "This call needs an API key. Pass api_key to the client or set THERUNDOWN_API_KEY. "
            "See https://docs.therundown.io/authentication"
        )


class APIConnectionError(TheRundownError):
    """No response arrived: DNS, TLS, a refused or dropped connection.

    `__cause__` holds the original error.
    """


class APITimeoutError(APIConnectionError):
    """The attempt did not finish within the timeout."""

    def __init__(self, timeout: float) -> None:
        super().__init__(f"The request timed out after {timeout:g} seconds")
        self.timeout = timeout
        """The timeout that applied, in seconds."""


class UnexpectedResponseError(TheRundownError):
    """A 2xx response whose body is not the JSON the call expects."""

    def __init__(self, message: str, body: str, response: ResponseInfo) -> None:
        super().__init__(message)
        self.status = response.status
        self.body = body
        """The response body as text."""
        self.response = response


def _text(body: Any, name: str) -> Optional[str]:
    value = body.get(name) if isinstance(body, dict) else None
    return value if isinstance(value, str) and value != "" else None


def _number(body: Any, name: str) -> Optional[float]:
    value = body.get(name) if isinstance(body, dict) else None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


class APIError(TheRundownError):
    """The API answered with an error status.

    Catch a subclass for one status, or this class for any of them.

    Attributes:
        status: The HTTP status code.
        code: The API's machine-readable error code, when the body has one.
        message: The API's error message.
        request_id: An id for the failed request, from `X-Request-Id` or else `CF-Ray`.
            Quote it to support.
        body: The response body: parsed JSON when it parses, else the text, else None.
        headers: Every response header.
        response: Status, headers and the usage figures of the error response.
        method: The request method.
        path: The request path, without host or query string, so it never holds a key.
        upgrade_url: Where to upgrade the plan, when the API suggests it.
    """

    def __init__(
        self, message: str, *, body: Any, response: ResponseInfo, method: str, path: str
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status: int = response.status
        self.body: Any = body
        self.headers: httpx.Headers = response.headers
        self.response: ResponseInfo = response
        self.request_id: Optional[str] = response.request_id
        self.method = method
        self.path = path
        self.code: Optional[str] = _text(body, "code")
        upgrade = _text(body, "upgrade_url")
        self.upgrade_url: Optional[str] = (
            None if upgrade is None else _SITE + upgrade if upgrade.startswith("/") else upgrade
        )

    def __str__(self) -> str:
        suffix = "" if self.request_id is None else f" (request id {self.request_id})"
        return f"HTTP {self.status} from {self.method} {self.path}: {self.message}{suffix}"


class BadRequestError(APIError):
    """HTTP 400: a parameter is invalid, or a V2 event id matches no event."""


class AuthenticationError(APIError):
    """HTTP 401: the API key is missing or not valid."""


class PermissionDeniedError(APIError):
    """HTTP 403: the key is valid but the plan, the history window or an account limit does
    not cover the request.

    Attributes:
        feature: The capability the key lacks, when the API names it.
        required_tier: The lowest plan that includes the request, when the API names it.
        earliest_available_date: The earliest date the plan can read, for a history-window
            error.
        history_days_limit: The plan's history window in days, for a history-window error.
    """

    def __init__(
        self, message: str, *, body: Any, response: ResponseInfo, method: str, path: str
    ) -> None:
        super().__init__(message, body=body, response=response, method=method, path=path)
        self.feature = _text(body, "feature")
        self.required_tier = _text(body, "required_tier")
        self.earliest_available_date = _text(body, "earliest_available_date")
        self.history_days_limit = _number(body, "history_days_limit")


class NotFoundError(APIError):
    """HTTP 404: no such resource, or a misspelled path."""


class RateLimitError(APIError):
    """HTTP 429.

    Attributes:
        limit_type: Which limit was reached. `"rate"` is the per-second limit and clears in
            about a second. `"daily"` and `"monthly"` are data point limits and clear when
            the window resets. `"unknown"` when the response does not say.
        retry_after: Seconds to wait, from the `Retry-After` header.
        limit: The limit that was reached, when the body reports it.
        used: The amount used, when the body reports it.
    """

    def __init__(
        self, message: str, *, body: Any, response: ResponseInfo, method: str, path: str
    ) -> None:
        super().__init__(message, body=body, response=response, method=method, path=path)
        self.retry_after: Optional[float] = response.retry_after
        self.limit = _number(body, "limit")
        self.used = _number(body, "used")
        self.limit_type: str = _classify_rate_limit(body, self.retry_after)


class ServerError(APIError):
    """HTTP 500 to 599."""


def _classify_rate_limit(body: Any, retry_after: Optional[float]) -> str:
    text = (_text(body, "error") or _text(body, "message") or "").lower()
    period = (_text(body, "period") or "").lower()
    if "daily" in text or period == "daily":
        return "daily"
    if "monthly" in text or "weekly" in text or period in ("monthly", "weekly"):
        return "monthly"
    if "rate limit" in text:
        return "rate"
    return "rate" if retry_after is not None and retry_after <= 5 else "unknown"


_REASONS = {
    400: "Bad Request",
    401: "Unauthorized",
    402: "Payment Required",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    406: "Not Acceptable",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    413: "Content Too Large",
    414: "URI Too Long",
    415: "Unsupported Media Type",
    422: "Unprocessable Content",
    425: "Too Early",
    426: "Upgrade Required",
    429: "Too Many Requests",
    431: "Request Header Fields Too Large",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}


def error_from_response(body_text: str, response: ResponseInfo, method: str, path: str) -> APIError:
    """Builds the right error class for an error response."""
    body: Any = body_text if body_text != "" else None
    if body_text != "":
        try:
            body = json.loads(body_text)
        except ValueError:
            pass  # An HTML or text page from a proxy: keep the text.
    status = response.status
    message = _text(body, "message") or _text(body, "error")
    if message is None:
        if 300 <= status < 400:
            message = "The API answered with a redirect, which the client does not follow"
        else:
            message = _REASONS.get(status, f"HTTP {status}")
    cls: type[APIError]
    if status == 400:
        cls = BadRequestError
    elif status == 401:
        cls = AuthenticationError
    elif status == 403:
        cls = PermissionDeniedError
    elif status == 404:
        cls = NotFoundError
    elif status == 429:
        cls = RateLimitError
    elif status >= 500:
        cls = ServerError
    else:
        cls = APIError
    return cls(message, body=body, response=response, method=method, path=path)


_KEY_IN_URL = re.compile(r"([?&]key=)[^&\s\"'<>]+", re.IGNORECASE)


def redact(text: str, api_key: Optional[str]) -> str:
    """Removes an API key from text, wherever it appears, including `key=` in a URL."""
    out = _KEY_IN_URL.sub(r"\1[redacted]", text)
    if api_key:
        out = out.replace(api_key, "[redacted]")
    return out
