"""Shared helpers and fixtures for the SDK tests.

Everything that talks to a server uses either `httpx.MockTransport` or a local WebSocket
server on 127.0.0.1. Nothing here contacts a real host.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextlib
import inspect
import json
import threading
from http import HTTPStatus
from typing import Any, AsyncIterator, Callable, Dict, List, Optional, Sequence, Union

import httpx
import pytest
from pydantic import BaseModel
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

from therundown import AsyncTheRundown, ReconnectOptions, RetryOptions, TheRundown

KEY = "test-key-123"
TINY_RETRY = RetryOptions(initial_delay=0.001, max_delay=0.005)

_UNSET: Any = object()


# ---- environment -----------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _clean_key_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test may depend on the key variables of the machine that runs it."""
    monkeypatch.delenv("THERUNDOWN_API_KEY", raising=False)
    monkeypatch.delenv("RUNDOWN_KEY", raising=False)


def dump(value: Any) -> Any:
    """Turns parsed models back into plain JSON data, through lists and dicts."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_unset=True)
    if isinstance(value, (list, tuple)):
        return [dump(item) for item in value]
    if isinstance(value, dict):
        return {key: dump(item) for key, item in value.items()}
    return value


def resolve(client: Any, call: str) -> Callable[..., Any]:
    """Follows a dotted attribute path such as `v1.lines.best` on a client."""
    target = client
    for part in call.split("."):
        target = getattr(target, part)
    return target  # type: ignore[no-any-return]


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


# ---- streams ---------------------------------------------------------------------------

FAST = ReconnectOptions(initial_delay=0.01, max_delay=0.05)
HEARTBEAT = {"meta": {"type": "heartbeat"}, "data": {}}


def price(n):
    """A message of the markets stream that carries a number."""
    return {"meta": {"type": "market_price"}, "data": {"id": n}}


def within(awaitable):
    """A step of a test. None takes near this long, so only one that is stuck fails."""
    return asyncio.wait_for(awaitable, 10)


async def until(condition):
    async def poll():
        while not condition():
            await asyncio.sleep(0.002)

    await within(poll())


def in_thread(function, *args):
    """Runs a blocking call in a thread of its own. A call that never returns fails its test and
    does not hold up the run."""
    result = concurrent.futures.Future()

    def run():
        try:
            result.set_result(function(*args))
        except BaseException as error:
            result.set_exception(error)

    threading.Thread(target=run, daemon=True).start()
    return within(asyncio.wrap_future(result))


def call(method, *args):
    """Calls a method of an async stream, or of a sync one in a thread."""
    if inspect.iscoroutinefunction(method):
        return within(method(*args))
    return in_thread(method, *args)


async def read(stream, count):
    """The numbers of the next messages."""
    return [(await within(stream.__anext__())).data.id for _ in range(count)]


class Connection:
    """One connection of a stream, as the server sees it."""

    def __init__(self, ws):
        self.ws = ws
        self.received = asyncio.Queue()

    async def send(self, *frames):
        for frame in frames:
            await self.ws.send(frame if isinstance(frame, (str, bytes)) else json.dumps(frame))

    async def next(self):
        """The next action the client sends."""
        return await within(self.received.get())

    async def closed(self):
        """Waits for the end of the connection, and gives its close code."""
        await within(self.ws.wait_closed())
        return self.ws.protocol.close_code


class StreamServer:
    """A WebSocket server on 127.0.0.1. The test takes each connection and plays the server."""

    def __init__(self):
        self.port = 0
        self.requests = []
        # What the next handshakes get: None to connect, or a status, a body and headers.
        self.refusals = []
        self.connections = asyncio.Queue()
        self.streams = []

    def handshake(self, connection, request):
        self.requests.append(request)
        refusal = self.refusals.pop(0) if self.refusals else None
        if refusal is None:
            return None
        status, body, headers = refusal
        response = connection.respond(HTTPStatus(status), json.dumps(body))
        response.headers.update(headers)
        return response

    async def serve(self, ws):
        connection = Connection(ws)
        self.connections.put_nowait(connection)
        with contextlib.suppress(ConnectionClosed):
            async for text in ws:
                connection.received.put_nowait(json.loads(text))

    async def next(self):
        """The next connection that opens."""
        return await within(self.connections.get())

    def client(self, cls=AsyncTheRundown, **options):
        return cls(**{"api_key": KEY, "base_url": f"http://127.0.0.1:{self.port}", **options})

    async def open(self, name="markets", **options):
        """Opens a stream. Gives it, its connection and the list of what `on_close` gets."""
        closes = []
        options = {"reconnect": FAST, "on_close": closes.append, **options}
        stream = getattr(self.client().stream, name)(**options)
        self.streams.append(stream)
        await within(stream.opened())
        return stream, await self.next(), closes


@pytest.fixture
async def server():
    server = StreamServer()
    async with serve(server.serve, "127.0.0.1", 0, process_request=server.handshake) as listener:
        server.port = listener.sockets[0].getsockname()[1]
        yield server
        for stream in server.streams:
            await call(stream.close)
