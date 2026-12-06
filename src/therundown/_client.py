"""The sync and the async client."""

from __future__ import annotations

import time
from types import TracebackType
from typing import Any, Mapping, Optional, Sequence, Type

import anyio
import httpx

from . import _query as q
from ._base_client import (
    DEFAULT_BASE_URL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    BaseClient,
    PreparedRequest,
)
from ._errors import APIConnectionError, APIError, InvalidArgumentError
from ._response import APIResult
from ._retry import retry_delay
from ._types import NO_OPTIONS, RequestOptions, RetryOptions
from .resources import AsyncResources, Resources
from .stream import AsyncStreams, Streams

__all__ = ["AsyncTheRundown", "TheRundown"]


class TheRundown(BaseClient, Resources):
    """The client for TheRundown sports data API.

    ```python
    from therundown import TheRundown

    client = TheRundown()  # reads THERUNDOWN_API_KEY
    result = client.sports.list()
    ```

    Methods are grouped by resource: `client.events`, `client.markets`, `client.odds` and so
    on. Each returns an `APIResult` with `data` and `response`. The WebSocket streams
    are under `client.stream` and the legacy V1 API is under `client.v1`.

    Args:
        api_key: Your API key. Defaults to the `THERUNDOWN_API_KEY` environment variable.
            Calls that need no key work without one.
        auth: How the key is sent. `"header"` (the default) uses the `X-TheRundown-Key`
            request header. `"query"` sends it as the `key` query parameter.
        base_url: The API origin. Defaults to `https://therundown.io`.
        timeout: Seconds allowed for each attempt: for connecting, and for each read and
            write. Defaults to 30.
        max_retries: How many times a failed call is tried again. Defaults to 2. Rate limits
            (429 with a short `Retry-After`), server errors (500, 502, 503, 504), timeouts
            and connection errors are retried. Set 0 to turn retries off.
        retry: Tuning for the wait between retries.
        headers: Extra headers sent with every request.
        http_client: An `httpx.Client` to use instead of the one the SDK creates, for
            proxies, custom transports and tests. You close it yourself.
    """

    stream: Streams
    """The WebSocket streams: live prices, scores, plays and statistics."""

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
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        super().__init__(
            api_key,
            auth=auth,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry=retry,
            headers=headers,
        )
        if http_client is not None and not isinstance(http_client, httpx.Client):
            raise InvalidArgumentError("http_client must be an httpx.Client")
        self._owns_http = http_client is None
        self._http = http_client or httpx.Client(follow_redirects=False)
        self._init_resources()
        self.stream = Streams(self)

    def close(self) -> None:
        """Closes the HTTP connections the client opened."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> TheRundown:
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        body: Any = None,
        keyless: bool = False,
        response_type: Any = Any,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Any]:
        """Sends a request that has no method of its own yet.

        Most code should use the resource methods instead.

        Args:
            method: `GET` or `POST`.
            path: The path, starting with `/api/`.
            query: Query parameters. A list value is sent comma-separated.
            body: A JSON request body.
            keyless: True when the call needs no API key.
            response_type: The type to build from the body. By default the body is returned
                as plain dicts and lists.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.
        """
        entries = [(name, q.csv(value)) for name, value in (query or {}).items()]
        return self._request(
            method,
            path,
            query=entries,
            body=body,
            response_type=response_type,
            keyless=keyless,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        query: Sequence[q.QueryEntry] = (),
        body: Any = None,
        response_type: Any = Any,
        keyless: bool = False,
        operation_id: Optional[str] = None,
        options: RequestOptions = NO_OPTIONS,
    ) -> APIResult[Any]:
        request = self._prepare(
            method,
            path,
            query=query,
            body=body,
            response_type=response_type,
            keyless=keyless,
            options=options,
        )
        attempt = 1
        while True:
            try:
                return self._send(request, attempt - 1)
            except (APIError, APIConnectionError) as error:
                if attempt > request.max_retries:
                    raise
                delay = retry_delay(error, attempt, self._retry)
                if delay is None:
                    raise
                time.sleep(delay)
                attempt += 1

    def _send(self, request: PreparedRequest, retries: int) -> APIResult[Any]:
        failure: Optional[APIConnectionError] = None
        try:
            response = self._http.request(
                request.method,
                request.url,
                params=tuple(request.params),
                headers=request.headers,
                content=request.content,
                timeout=request.timeout,
                follow_redirects=False,
            )
        except httpx.HTTPError as error:
            failure = self._transport_error(request, error)
        if failure is not None:
            # Raised outside the handler, so the error keeps the cause chosen for it and does
            # not also drag the library's own error along as its context.
            raise failure
        return self._handle(request, response, retries)


class AsyncTheRundown(BaseClient, AsyncResources):
    """The async client for TheRundown sports data API.

    ```python
    import asyncio
    from therundown import AsyncTheRundown

    async def main() -> None:
        async with AsyncTheRundown() as client:  # reads THERUNDOWN_API_KEY
            result = await client.sports.list()

    asyncio.run(main())
    ```

    It has the same resources, methods and options as `TheRundown`; every method is a
    coroutine.

    Args:
        api_key: Your API key. Defaults to the `THERUNDOWN_API_KEY` environment variable.
            Calls that need no key work without one.
        auth: How the key is sent. `"header"` (the default) uses the `X-TheRundown-Key`
            request header. `"query"` sends it as the `key` query parameter.
        base_url: The API origin. Defaults to `https://therundown.io`.
        timeout: Seconds allowed for each attempt: for connecting, and for each read and
            write. Defaults to 30.
        max_retries: How many times a failed call is tried again. Defaults to 2. Rate limits
            (429 with a short `Retry-After`), server errors (500, 502, 503, 504), timeouts
            and connection errors are retried. Set 0 to turn retries off.
        retry: Tuning for the wait between retries.
        headers: Extra headers sent with every request.
        http_client: An `httpx.AsyncClient` to use instead of the one the SDK creates, for
            proxies, custom transports and tests. You close it yourself.
    """

    stream: AsyncStreams
    """The WebSocket streams: live prices, scores, plays and statistics."""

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
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        super().__init__(
            api_key,
            auth=auth,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry=retry,
            headers=headers,
        )
        if http_client is not None and not isinstance(http_client, httpx.AsyncClient):
            raise InvalidArgumentError("http_client must be an httpx.AsyncClient")
        self._owns_http = http_client is None
        self._http = http_client or httpx.AsyncClient(follow_redirects=False)
        self._init_resources()
        self.stream = AsyncStreams(self)

    async def close(self) -> None:
        """Closes the HTTP connections the client opened."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncTheRundown:
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        await self.close()

    async def request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        body: Any = None,
        keyless: bool = False,
        response_type: Any = Any,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Any]:
        """Sends a request that has no method of its own yet.

        Most code should use the resource methods instead. The arguments are those of
        `TheRundown.request`.
        """
        entries = [(name, q.csv(value)) for name, value in (query or {}).items()]
        return await self._request(
            method,
            path,
            query=entries,
            body=body,
            response_type=response_type,
            keyless=keyless,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        query: Sequence[q.QueryEntry] = (),
        body: Any = None,
        response_type: Any = Any,
        keyless: bool = False,
        operation_id: Optional[str] = None,
        options: RequestOptions = NO_OPTIONS,
    ) -> APIResult[Any]:
        request = self._prepare(
            method,
            path,
            query=query,
            body=body,
            response_type=response_type,
            keyless=keyless,
            options=options,
        )
        attempt = 1
        while True:
            try:
                return await self._send(request, attempt - 1)
            except (APIError, APIConnectionError) as error:
                if attempt > request.max_retries:
                    raise
                delay = retry_delay(error, attempt, self._retry)
                if delay is None:
                    raise
                await anyio.sleep(delay)
                attempt += 1

    async def _send(self, request: PreparedRequest, retries: int) -> APIResult[Any]:
        failure: Optional[APIConnectionError] = None
        try:
            response = await self._http.request(
                request.method,
                request.url,
                params=tuple(request.params),
                headers=request.headers,
                content=request.content,
                timeout=request.timeout,
                follow_redirects=False,
            )
        except httpx.HTTPError as error:
            failure = self._transport_error(request, error)
        if failure is not None:
            # Raised outside the handler, so the error keeps the cause chosen for it and does
            # not also drag the library's own error along as its context.
            raise failure
        return self._handle(request, response, retries)
