"""What the sync and the async client share: options, request building, response handling."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
from urllib.parse import urlencode, urlsplit

import httpx
from pydantic import BaseModel

from . import _query as q
from ._errors import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    InvalidArgumentError,
    MissingAPIKeyError,
    TheRundownError,
    UnexpectedResponseError,
    error_from_response,
    redact,
)
from ._parse import parse_as
from ._response import APIResult, ResponseInfo, response_info
from ._types import NO_OPTIONS, RequestOptions, RetryOptions
from ._version import __version__

DEFAULT_BASE_URL = "https://therundown.io"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2
MAX_RETRIES_LIMIT = 10
KEY_ENV_NAMES = ("THERUNDOWN_API_KEY", "RUNDOWN_KEY")
USER_AGENT = f"therundown-python/{__version__}"

_CONTROL_CHARACTER = re.compile(r"[\x00-\x1f\x7f]")


@dataclass(frozen=True)
class PreparedRequest:
    """One call, ready to send. The query and headers can hold the key, so they stay out of
    the repr."""

    method: str
    path: str
    url: str
    params: List[Tuple[str, str]] = field(repr=False)
    headers: Dict[str, str] = field(repr=False)
    content: Optional[bytes] = field(repr=False)
    timeout: float
    max_retries: int
    response_type: Any = field(repr=False)


def set_header(headers: Dict[str, str], name: str, value: str) -> None:
    """Sets a header. Header names ignore letter case, so an earlier entry spelled with other
    case is replaced, never sent alongside."""
    lower = name.lower()
    for existing in [key for key in headers if key.lower() == lower]:
        del headers[existing]
    headers[name] = value


def _check_api_key(value: Any, source: str) -> str:
    if not isinstance(value, str):
        raise InvalidArgumentError(f"{source} must be a string")
    key = value.strip()
    if key == "":
        raise InvalidArgumentError(f"{source} must not be empty or blank")
    if _CONTROL_CHARACTER.search(key):
        raise InvalidArgumentError(f"{source} must not contain control characters")
    try:
        key.encode("latin-1")
    except UnicodeEncodeError:
        raise InvalidArgumentError(
            f"{source} contains characters that cannot be sent in an HTTP header"
        ) from None
    return key


def _check_timeout(value: Any, name: str = "timeout") -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not value > 0
        or value == float("inf")
    ):
        raise InvalidArgumentError(f"{name} must be a positive number of seconds")
    return float(value)


def _check_max_retries(value: Any, name: str = "max_retries") -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= MAX_RETRIES_LIMIT:
        raise InvalidArgumentError(f"{name} must be an integer from 0 to {MAX_RETRIES_LIMIT}")
    return value


def _check_headers(value: Any, name: str) -> Dict[str, str]:
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise InvalidArgumentError(f"{name} must be a mapping of header names to values")
    out: Dict[str, str] = {}
    for header, text in value.items():
        if not isinstance(header, str) or not isinstance(text, str):
            raise InvalidArgumentError(f"{name}: header names and values must be strings")
        out[header] = text
    return out


def _check_base_url(value: Any) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise InvalidArgumentError("base_url must be a URL string")
    parts = urlsplit(value.strip())
    if parts.scheme not in ("https", "http") or not parts.netloc:
        raise InvalidArgumentError("base_url must start with https:// or http://")
    if parts.username or parts.password or parts.query or parts.fragment:
        raise InvalidArgumentError("base_url must not hold credentials, a query or a fragment")
    return f"{parts.scheme}://{parts.netloc}{parts.path.rstrip('/')}"


class SanitizedCause(TheRundownError):
    """Stands in for an error from the HTTP library whose own text or attributes could hold the
    API key, which happens when the key travels in the URL."""


class BaseClient:
    """Options and request logic shared by `TheRundown` and `AsyncTheRundown`."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        auth: str = "header",
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry: Optional[RetryOptions] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        if api_key is not None:
            self._api_key: Optional[str] = _check_api_key(api_key, "api_key")
        else:
            self._api_key = None
            for name in KEY_ENV_NAMES:
                value = os.environ.get(name)
                if value is not None and value.strip() != "":
                    self._api_key = _check_api_key(value, f"the {name} environment variable")
                    break
        if auth not in ("header", "query"):
            raise InvalidArgumentError('auth must be "header" or "query"')
        self._auth = auth
        self._base_url = _check_base_url(base_url)
        self._timeout = _check_timeout(timeout)
        self._max_retries = _check_max_retries(max_retries)
        if retry is not None and not isinstance(retry, RetryOptions):
            raise InvalidArgumentError("retry must be a RetryOptions")
        self._retry = retry or RetryOptions()
        self._headers = _check_headers(headers, "headers")

    @property
    def base_url(self) -> str:
        """The API origin this client calls."""
        return self._base_url

    @property
    def auth(self) -> str:
        """How the key is sent: `header` or `query`."""
        return self._auth

    @property
    def has_api_key(self) -> bool:
        """True when the client has an API key. The key itself is never exposed."""
        return self._api_key is not None

    def __repr__(self) -> str:
        # The key is left out on purpose, so a client can be logged safely.
        return (
            f"{type(self).__name__}(base_url={self._base_url!r}, auth={self._auth!r}, "
            f"has_api_key={self.has_api_key})"
        )

    def _redact(self, text: str) -> str:
        return redact(text, self._api_key)

    # ---- building -------------------------------------------------------------

    def _prepare(
        self,
        method: str,
        path: str,
        *,
        query: Sequence[q.QueryEntry] = (),
        body: Any = None,
        response_type: Any = Any,
        keyless: bool = False,
        options: RequestOptions = NO_OPTIONS,
    ) -> PreparedRequest:
        timeout = self._timeout if options.timeout is None else _check_timeout(options.timeout)
        max_retries = (
            self._max_retries
            if options.max_retries is None
            else _check_max_retries(options.max_retries)
        )
        extra = _check_headers(options.extra_headers, "extra_headers")
        if not keyless and self._api_key is None:
            raise MissingAPIKeyError()
        params = q.pairs(query)
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        for name, value in (*self._headers.items(), *extra.items()):
            set_header(headers, name, value)
        content: Optional[bytes] = None
        if body is not None:
            if isinstance(body, BaseModel):
                body = body.model_dump(mode="json", by_alias=True, exclude_none=True)
            elif isinstance(body, Mapping):
                body = dict(body)
            else:
                raise InvalidArgumentError("body must be a model or a mapping")
            try:
                content = json.dumps(body, separators=(",", ":"), allow_nan=False).encode("utf-8")
            except (TypeError, ValueError) as error:
                raise InvalidArgumentError(f"body cannot be sent as JSON: {error}") from None
            set_header(headers, "Content-Type", "application/json")
        # The key goes in last, after everything that can fail.
        if self._api_key is not None:
            if self._auth == "query":
                params.append(("key", self._api_key))
            else:
                set_header(headers, "X-TheRundown-Key", self._api_key)
        return PreparedRequest(
            method=method,
            path=path,
            url=self._base_url + path,
            params=params,
            headers=headers,
            content=content,
            timeout=timeout,
            max_retries=max_retries,
            response_type=response_type,
        )

    def _stream_target(
        self, path: str, query: Sequence[q.QueryEntry]
    ) -> Tuple[str, Dict[str, str]]:
        """The WebSocket URL and handshake headers for a stream, with the key applied the way
        the client is configured."""
        if self._api_key is None:
            raise MissingAPIKeyError()
        params = q.pairs(query)
        headers = {"User-Agent": USER_AGENT}
        for name, value in self._headers.items():
            set_header(headers, name, value)
        if self._auth == "query":
            params.append(("key", self._api_key))
        else:
            set_header(headers, "X-TheRundown-Key", self._api_key)
        url = re.sub(r"^http", "ws", self._base_url) + path
        if params:
            url += "?" + urlencode(params)
        return url, headers

    # ---- handling -------------------------------------------------------------

    def _safe_headers(self, headers: httpx.Headers) -> httpx.Headers:
        """With the key in the URL, a response header such as `Location` could repeat it. Such
        a value is replaced in a copy, so an error that is logged never shows the key."""
        if self._auth != "query" or self._api_key is None:
            return headers
        safe = [(name, self._redact(value)) for name, value in headers.multi_items()]
        return httpx.Headers(safe, encoding=headers.encoding)

    def _api_error(self, text: str, info: ResponseInfo, method: str, path: str) -> APIError:
        """The error for an answer that is not a success. An error page from a proxy can echo
        the request URL, so the key is removed."""
        error = error_from_response(self._redact(text), info, method, path)
        error.message = self._redact(error.message)
        error.args = (error.message,)
        return error

    def _handle(
        self, request: PreparedRequest, response: httpx.Response, retries: int
    ) -> APIResult[Any]:
        info = response_info(response.status_code, self._safe_headers(response.headers), retries)
        text = response.text
        if not 200 <= response.status_code < 300:
            raise self._api_error(text, info, request.method, request.path)
        problem = ""
        try:
            raw = json.loads(text)
        except ValueError:
            problem = "a body that is not JSON" if text.strip() else "an empty body"
        if problem:
            # Raised outside the handler: the JSON error holds the whole body, which can repeat
            # the request URL and so the key.
            message = f"The API answered with {problem}"
            raise UnexpectedResponseError(message, self._redact(text), info)
        return APIResult(data=parse_as(request.response_type, raw), response=info)

    def _transport_error(
        self, request: PreparedRequest, error: httpx.HTTPError
    ) -> APIConnectionError:
        """Turns an error from the HTTP library into one of ours, without leaking the key."""
        cause: BaseException = error
        if self._auth == "query" and self._api_key is not None:
            # The library's error keeps the request, whose URL holds the key.
            cause = SanitizedCause(f"{type(error).__name__}: {self._redact(str(error))}")
        failure: APIConnectionError
        if isinstance(error, httpx.TimeoutException):
            failure = APITimeoutError(request.timeout)
        else:
            detail = self._redact(str(error)).strip()
            failure = APIConnectionError(
                f"Could not reach the API: {detail}" if detail else "Could not reach the API"
            )
        failure.__cause__ = cause
        return failure
