"""Real HTTP through the default transport.

The other tests use `httpx.MockTransport`. These start a small server on 127.0.0.1, build the
clients without `http_client`, and send real requests, so the code path users run is covered.
"""

from __future__ import annotations

import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from urllib.parse import parse_qsl, urlsplit

import pytest

from conftest import KEY
from therundown import (
    APIConnectionError,
    APITimeoutError,
    AsyncTheRundown,
    AuthenticationError,
    RetryOptions,
    TheRundown,
)

FAST = RetryOptions(initial_delay=0.001, max_delay=0.005)
SPORTS = {"sports": [{"sport_id": 4, "sport_name": "NBA"}]}


class Seen:
    """What the server saw of one request."""

    def __init__(self, path: str, headers: Dict[str, str]) -> None:
        parts = urlsplit(path)
        self.path = parts.path
        self.query = dict(parse_qsl(parts.query, keep_blank_values=True))
        self.raw_target = path
        # Header names are compared in lower case.
        self.headers = {name.lower(): value for name, value in headers.items()}


class LocalServer:
    """A scripted HTTP server. Entry N answers request N, and the last entry repeats.

    An entry is `(status, body, headers)`. `body` is a JSON value, or a function from the
    request to a JSON value. An entry of `None` waits until the server stops, to be slow.
    """

    def __init__(self, script: List[Optional[Tuple[int, Any, Dict[str, str]]]]) -> None:
        self.script = script
        self.seen: List[Seen] = []
        self.release = threading.Event()
        self._lock = threading.Lock()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:  # noqa: N802
                with owner._lock:
                    index = min(len(owner.seen), len(owner.script) - 1)
                    request = Seen(self.path, dict(self.headers.items()))
                    owner.seen.append(request)
                entry = owner.script[index]
                if entry is None:
                    owner.release.wait(10)
                    return
                status, body, headers = entry
                payload = json.dumps(body(request) if callable(body) else body).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                for name, value in headers.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format: str, *args: Any) -> None:
                pass

        self.http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.http.daemon_threads = True
        self.thread = threading.Thread(
            target=self.http.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True
        )
        self.thread.start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.http.server_address[1]}"

    def stop(self) -> None:
        self.release.set()
        self.http.shutdown()
        self.http.server_close()
        self.thread.join(5)


@pytest.fixture
def serve() -> Iterator[Callable[..., LocalServer]]:
    """`server = serve([(200, body, headers), ...])`. Every server is stopped afterwards."""
    started: List[LocalServer] = []

    def start(script: List[Optional[Tuple[int, Any, Dict[str, str]]]]) -> LocalServer:
        server = LocalServer(script)
        started.append(server)
        return server

    yield start
    for server in started:
        server.stop()


def ok(headers: Optional[Dict[str, str]] = None) -> Tuple[int, Any, Dict[str, str]]:
    return (200, SPORTS, headers or {})


def closed_port() -> int:
    """A port on 127.0.0.1 that nothing listens on."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


async def sports_list(kind: str, **options: Any) -> Any:
    """Calls `sports.list` on a fresh client of the given kind and closes the client."""
    options.setdefault("retry", FAST)
    if kind == "async":
        async with AsyncTheRundown(KEY, **options) as client:
            return await client.sports.list()
    with TheRundown(KEY, **options) as client:
        return client.sports.list()


# ---- a plain call -----------------------------------------------------------------------


async def test_get_returns_data_status_and_headers(kind: str, serve: Any) -> None:
    server = serve([ok({"X-Tier": "pro", "X-Request-Id": "req-1"})])
    result = await sports_list(kind, base_url=server.url)
    assert result.data.sports[0].sport_name == "NBA"
    assert result.response.status == 200
    assert result.response.headers["X-Tier"] == "pro"
    assert result.response.retries == 0
    assert len(server.seen) == 1
    seen = server.seen[0]
    assert seen.path == "/api/v2/sports"
    assert seen.headers["x-therundown-key"] == KEY
    assert seen.headers["user-agent"].strip() != ""
    assert seen.query == {}


async def test_query_auth_sends_the_key_in_the_query_only(kind: str, serve: Any) -> None:
    server = serve([ok()])
    await sports_list(kind, base_url=server.url, auth="query")
    seen = server.seen[0]
    assert seen.query == {"key": KEY}
    assert "x-therundown-key" not in seen.headers


# ---- retries ----------------------------------------------------------------------------


async def test_503_then_200_is_retried_once(kind: str, serve: Any) -> None:
    server = serve([(503, {"message": "down"}, {}), ok()])
    result = await sports_list(kind, base_url=server.url, max_retries=2)
    assert result.response.status == 200
    assert result.response.retries == 1
    assert len(server.seen) == 2


async def test_429_with_retry_after_zero_then_200_is_retried_once(
    kind: str, serve: Any, no_jitter: None
) -> None:
    server = serve([(429, {"error": "Rate limit exceeded"}, {"Retry-After": "0"}), ok()])
    result = await sports_list(kind, base_url=server.url, max_retries=2)
    assert result.response.status == 200
    assert result.response.retries == 1
    assert len(server.seen) == 2


# ---- failures ---------------------------------------------------------------------------


async def test_connection_refused_is_a_connection_error_not_a_timeout(kind: str) -> None:
    with pytest.raises(APIConnectionError) as info:
        await sports_list(kind, base_url=f"http://127.0.0.1:{closed_port()}", max_retries=0)
    assert not isinstance(info.value, APITimeoutError)
    assert str(info.value).startswith("Could not reach the API")


async def test_a_slow_server_raises_a_timeout(kind: str, serve: Any) -> None:
    server = serve([None])
    with pytest.raises(APITimeoutError) as info:
        await sports_list(kind, base_url=server.url, timeout=0.2, max_retries=0)
    assert info.value.timeout == 0.2
    assert isinstance(info.value, APIConnectionError)
    assert len(server.seen) == 1


async def test_401_raises_authentication_error_with_the_message(kind: str, serve: Any) -> None:
    body = {"message": "The API key is not valid", "code": "invalid_key"}
    server = serve([(401, body, {})])
    with pytest.raises(AuthenticationError) as info:
        await sports_list(kind, base_url=server.url, max_retries=0)
    error = info.value
    assert error.status == 401
    assert error.message == "The API key is not valid"
    assert error.code == "invalid_key"
    assert "The API key is not valid" in str(error)
    assert error.method == "GET"
    assert error.path == "/api/v2/sports"
    assert len(server.seen) == 1


async def test_401_reads_the_message_from_the_error_field_too(kind: str, serve: Any) -> None:
    server = serve([(401, {"error": "Invalid API key"}, {})])
    with pytest.raises(AuthenticationError) as info:
        await sports_list(kind, base_url=server.url, max_retries=0)
    assert info.value.message == "Invalid API key"


# ---- the key never leaks ----------------------------------------------------------------


def assert_no_key(error: BaseException) -> None:
    texts = [str(error), repr(error)]
    cause = error.__cause__
    if cause is not None:
        texts.extend([str(cause), repr(cause)])
    for text in texts:
        assert KEY not in text


async def test_key_does_not_leak_from_a_refused_connection(kind: str) -> None:
    with pytest.raises(APIConnectionError) as info:
        await sports_list(
            kind, base_url=f"http://127.0.0.1:{closed_port()}", auth="query", max_retries=0
        )
    assert_no_key(info.value)


async def test_key_does_not_leak_from_a_401_that_echoes_the_url(kind: str, serve: Any) -> None:
    def echo(request: Seen) -> Dict[str, str]:
        # A proxy error page can repeat the request target, key included.
        return {"message": f"Invalid key in {request.raw_target}"}

    server = serve([(401, echo, {})])
    with pytest.raises(AuthenticationError) as info:
        await sports_list(kind, base_url=server.url, auth="query", max_retries=0)
    # The server really did receive the key and echo it.
    assert server.seen[0].query == {"key": KEY}
    assert info.value.status == 401
    assert "Invalid key in" in info.value.message
    assert_no_key(info.value)
    assert KEY not in json.dumps(info.value.body)
    assert KEY not in str(info.value.body)
