"""Shared helpers and fixtures for the SDK tests.

Everything that talks to a server uses either `httpx.MockTransport` or a local WebSocket
server on 127.0.0.1. Nothing here contacts a real host.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import json
import pathlib
import threading
from http import HTTPStatus
from typing import (
    Any,
    AsyncIterator,
    Awaitable,
    Callable,
    Dict,
    Iterator,
    List,
    Optional,
    Sequence,
    Tuple,
    Union,
)
from urllib.parse import parse_qsl, urlsplit

import httpx
import pytest
from pydantic import BaseModel
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

from therundown import AsyncTheRundown, RetryOptions, TheRundown

TESTS_DIR = pathlib.Path(__file__).parent
FIXTURES_DIR = TESTS_DIR / "fixtures"
KEY = "test-key-123"
TINY_RETRY = RetryOptions(initial_delay=0.001, max_delay=0.005)

_UNSET: Any = object()


# ---- environment -----------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _clean_key_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test may depend on the key variables of the machine that runs it."""
    monkeypatch.delenv("THERUNDOWN_API_KEY", raising=False)
    monkeypatch.delenv("RUNDOWN_KEY", raising=False)


# ---- data files ------------------------------------------------------------------------


def _load_operations() -> List[Dict[str, Any]]:
    rows = json.loads((TESTS_DIR / "operations.json").read_text(encoding="utf-8"))
    assert isinstance(rows, list)
    return rows


OPERATIONS = _load_operations()


@pytest.fixture(scope="session")
def operations() -> List[Dict[str, Any]]:
    """The rows of `tests/operations.json`."""
    return OPERATIONS


@pytest.fixture(scope="session")
def load_fixture() -> Callable[[str], Any]:
    """Loads the example response of an operation by its operation id."""

    def load(operation_id: str) -> Any:
        return json.loads((FIXTURES_DIR / f"{operation_id}.json").read_text(encoding="utf-8"))

    return load


def dump(value: Any) -> Any:
    """Turns parsed models back into plain JSON data, through lists and dicts."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_unset=True)
    if isinstance(value, (list, tuple)):
        return [dump(item) for item in value]
    if isinstance(value, dict):
        return {key: dump(item) for key, item in value.items()}
    return value


@pytest.fixture(scope="session")
def dump_data() -> Callable[[Any], Any]:
    return dump


def resolve(client: Any, call: str) -> Callable[..., Any]:
    """Follows a dotted attribute path such as `v1.lines.best` on a client."""
    target = client
    for part in call.split("."):
        target = getattr(target, part)
    return target  # type: ignore[no-any-return]


@pytest.fixture(scope="session")
def resolve_call() -> Callable[[Any, str], Callable[..., Any]]:
    return resolve


# ---- fake HTTP -------------------------------------------------------------------------


class Recorder:
    """A mock transport handler that records every request and answers from a script.

    `script` holds one entry per request, in order, and the last entry repeats. An entry is
    an `httpx.Response`, an exception to raise, or a function from request to either.
    Without a script every request gets an empty JSON object.
    """

    def __init__(self, script: Optional[Sequence[Any]] = None) -> None:
        self.script: List[Any] = list(script) if script else [httpx.Response(200, json={})]
        self.requests: List[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        index = min(len(self.requests), len(self.script) - 1)
        self.requests.append(request)
        entry = self.script[index]
        if callable(entry) and not isinstance(entry, httpx.Response):
            entry = entry(request)
        if isinstance(entry, BaseException):
            raise entry
        assert isinstance(entry, httpx.Response)
        return entry

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]

    @property
    def calls(self) -> int:
        return len(self.requests)


def json_response(
    body: Any = None, status: int = 200, headers: Optional[Dict[str, str]] = None
) -> httpx.Response:
    return httpx.Response(status, json={} if body is None else body, headers=headers)


class Driver:
    """One SDK client, sync or async, wired to a `Recorder`.

    Tests are written once as coroutines. `call` runs a method by its dotted name and awaits
    it when the client is async; `collect` drains an `*_all` iterator the same way.
    """

    def __init__(self, kind: str, client: Any, recorder: Recorder, http: Any) -> None:
        self.kind = kind
        self.client = client
        self.recorder = recorder
        self.http = http

    @property
    def is_async(self) -> bool:
        return self.kind == "async"

    async def call(self, name: str, *args: Any, **kwargs: Any) -> Any:
        result = resolve(self.client, name)(*args, **kwargs)
        if inspect.isawaitable(result):
            result = await result
        return result

    async def collect(self, name: str, *args: Any, **kwargs: Any) -> List[Any]:
        iterator = resolve(self.client, name)(*args, **kwargs)
        out: List[Any] = []
        if hasattr(iterator, "__aiter__"):
            async for item in iterator:
                out.append(item)
        else:
            for item in iterator:
                out.append(item)
        return out

    async def aclose(self) -> None:
        if self.is_async:
            await self.http.aclose()
        else:
            self.http.close()


@pytest.fixture(params=["sync", "async"])
def kind(request: pytest.FixtureRequest) -> str:
    """Runs a test once for the sync client and once for the async client."""
    return str(request.param)


@pytest.fixture
async def make_driver(kind: str) -> AsyncIterator[Callable[..., Driver]]:
    """Builds a client of the current kind on a mock transport.

    `make(script=None, **client_options)`. The key defaults to a fake one, retries are off
    unless asked for, and the retry waits are tiny. Pass `api_key=None` for a client without
    a key.
    """
    made: List[Driver] = []

    def make(
        script: Optional[Union[Sequence[Any], Recorder]] = None,
        *,
        api_key: Any = _UNSET,
        **options: Any,
    ) -> Driver:
        recorder = script if isinstance(script, Recorder) else Recorder(script)
        options.setdefault("max_retries", 0)
        options.setdefault("retry", TINY_RETRY)
        key = KEY if api_key is _UNSET else api_key
        http: Any
        if kind == "async":
            http = httpx.AsyncClient(transport=httpx.MockTransport(recorder))
            client: Any = AsyncTheRundown(key, http_client=http, **options)
        else:
            http = httpx.Client(transport=httpx.MockTransport(recorder))
            client = TheRundown(key, http_client=http, **options)
        driver = Driver(kind, client, recorder, http)
        made.append(driver)
        return driver

    yield make
    for driver in made:
        await driver.aclose()


@pytest.fixture
def no_jitter(monkeypatch: pytest.MonkeyPatch) -> None:
    """Makes the retry jitter zero, so a `Retry-After: 0` wait is exactly zero."""
    import types

    import therundown._retry as retry_module

    monkeypatch.setattr(retry_module, "random", types.SimpleNamespace(random=lambda: 0.0))


# ---- stream frames and a recording multiplexed server ----------------------------------------


def price(n: int, **extra: Any) -> str:
    data = {"id": n, "event_id": "e1", "price": "-110", **extra}
    return json.dumps(
        {"meta": {"type": "market_price", "version": "v2", "timestamp": 1}, "data": data}
    )


def envelope(kind: str, data: Dict[str, Any]) -> Dict[str, Any]:
    return {"meta": {"type": kind, "version": "v2", "timestamp": 1}, "data": data}


def delta(
    sub: str, kind: str, data: Dict[str, Any], sub_sequence: int, sequence: int = 1, **extra: Any
) -> str:
    return json.dumps(
        {
            "type": "delta",
            "id": sub,
            "sequence": sequence,
            "sub_sequence": sub_sequence,
            "data": envelope(kind, data),
            **extra,
        }
    )


def query_of(path: str) -> Dict[str, str]:
    return dict(parse_qsl(urlsplit(path).query, keep_blank_values=True))


def refuse(status: int, body: Any, headers: Tuple[Tuple[str, str], ...] = ()) -> Callable[..., Any]:
    def process(connection: Any, request: Any) -> Any:
        response = connection.respond(HTTPStatus(status), json.dumps(body))
        for name, value in headers:
            response.headers[name] = value
        return response

    return process


def mux_handler(
    received: List[Tuple[int, Dict[str, Any]]],
    *,
    refuse_channels: Tuple[str, ...] = (),
    never_ack: bool = False,
    after: Optional[Dict[str, Callable[..., Awaitable[Any]]]] = None,
    connect: Optional[Callable[..., Awaitable[Any]]] = None,
) -> Callable[..., Any]:
    """A multiplexed-stream server that records every action and accepts every subscribe.

    `received` gets (connection number, action). `after` maps an action name to a coroutine
    function called as `fn(connection_number, ws, action)` once the action was answered.
    """
    state = {"n": 0}

    async def handler(ws: Any) -> None:
        state["n"] += 1
        number = state["n"]
        if connect is not None:
            await connect(number, ws)
        try:
            async for raw in ws:
                action = json.loads(raw)
                received.append((number, action))
                if action["action"] == "subscribe" and not never_ack:
                    if action["channel"] in refuse_channels:
                        await ws.send(
                            json.dumps(
                                {
                                    "type": "error",
                                    "id": action["id"],
                                    "code": "forbidden",
                                    "message": f"plan does not include {action['channel']}",
                                }
                            )
                        )
                    else:
                        await ws.send(
                            json.dumps(
                                {
                                    "type": "subscribed",
                                    "id": action["id"],
                                    "sequence": 1,
                                    "message": "ok",
                                }
                            )
                        )
                hook = (after or {}).get(action["action"])
                if hook is not None:
                    await hook(number, ws, action)
        except ConnectionClosed:
            pass

    return handler


def actions(
    received: List[Tuple[int, Dict[str, Any]]], number: int, name: str
) -> List[Dict[str, Any]]:
    return [action for n, action in received if n == number and action["action"] == name]


# ---- local WebSocket servers -------------------------------------------------------------


@contextlib.asynccontextmanager
async def _ws_server(
    handler: Callable[[Any], Any], process_request: Optional[Callable[..., Any]] = None
) -> AsyncIterator[int]:
    async with serve(handler, "127.0.0.1", 0, process_request=process_request) as server:
        yield int(server.sockets[0].getsockname()[1])


@pytest.fixture
def ws_server() -> Callable[..., Any]:
    """`async with ws_server(handler) as port:` runs a WebSocket server on 127.0.0.1."""
    return _ws_server


class ThreadedServer:
    """A WebSocket server on its own event loop in a thread, for the sync stream tests."""

    def __init__(
        self, handler: Callable[[Any], Any], process_request: Optional[Callable[..., Any]] = None
    ) -> None:
        self._handler = handler
        self._process_request = process_request
        self._ready = threading.Event()
        self._stop: Optional[asyncio.Event] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self.port = 0
        self._thread = threading.Thread(target=self._main, name="test-ws-server", daemon=True)
        self._thread.start()
        assert self._ready.wait(5), "the test server did not start"

    def _main(self) -> None:
        asyncio.run(self._serve())

    async def _serve(self) -> None:
        self._loop = asyncio.get_running_loop()
        self._stop = asyncio.Event()
        async with _ws_server(self._handler, self._process_request) as port:
            self.port = port
            self._ready.set()
            await self._stop.wait()

    def stop(self) -> None:
        if self._loop is not None and self._stop is not None:
            self._loop.call_soon_threadsafe(self._stop.set)
        self._thread.join(10)


@pytest.fixture
def threaded_server() -> Iterator[Callable[..., ThreadedServer]]:
    """`server = threaded_server(handler)`: a server that is stopped when the test ends."""
    started: List[ThreadedServer] = []

    def start(
        handler: Callable[[Any], Any], process_request: Optional[Callable[..., Any]] = None
    ) -> ThreadedServer:
        server = ThreadedServer(handler, process_request)
        started.append(server)
        return server

    yield start
    for server in started:
        server.stop()


# ---- clients for the stream tests --------------------------------------------------------


@pytest.fixture
async def stream_client() -> AsyncIterator[Callable[..., AsyncTheRundown]]:
    """`make(port, **options)`: an async client whose base URL is a local test server.

    Streams make no REST calls, so the HTTP client sits on a mock transport that is never used.
    """
    made: List[httpx.AsyncClient] = []

    def make(port: int, *, api_key: Any = _UNSET, **options: Any) -> AsyncTheRundown:
        http = httpx.AsyncClient(transport=httpx.MockTransport(Recorder()))
        made.append(http)
        key = KEY if api_key is _UNSET else api_key
        return AsyncTheRundown(
            key, base_url=f"http://127.0.0.1:{port}", http_client=http, **options
        )

    yield make
    for http in made:
        await http.aclose()


@pytest.fixture
def sync_stream_client() -> Iterator[Callable[..., TheRundown]]:
    """`make(port, **options)`: a sync client whose base URL is a local test server."""
    made: List[httpx.Client] = []

    def make(port: int, *, api_key: Any = _UNSET, **options: Any) -> TheRundown:
        http = httpx.Client(transport=httpx.MockTransport(Recorder()))
        made.append(http)
        key = KEY if api_key is _UNSET else api_key
        return TheRundown(key, base_url=f"http://127.0.0.1:{port}", http_client=http, **options)

    yield make
    for http in made:
        http.close()
