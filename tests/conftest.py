"""Shared helpers. Nothing here contacts a real host: a REST test answers the requests itself, and
a stream test plays the server on 127.0.0.1."""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextlib
import functools
import inspect
import json
import operator
import threading
from http import HTTPStatus
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from pydantic import TypeAdapter
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

from therundown import AsyncTheRundown, ReconnectOptions, TheRundown

KEY = "test-key-123"


@pytest.fixture(autouse=True)
def _clean_key_env(monkeypatch):
    """No test may depend on the key variables of the machine that runs it."""
    monkeypatch.delenv("THERUNDOWN_API_KEY", raising=False)
    monkeypatch.delenv("RUNDOWN_KEY", raising=False)


def dump(value):
    """The plain JSON data of models, also of those in a list or a dict."""
    return TypeAdapter(Any).dump_python(
        value, mode="json", by_alias=True, exclude_unset=True, warnings=False
    )


# ---- REST ------------------------------------------------------------------------------


class API:
    """A client and the API it talks to.

    Request N gets answer N, and the last answer repeats. An answer is a body, or a status with a
    body and headers, or an error of the HTTP library.
    """

    def __init__(self, cls, waits, *answers, **options):
        self.answers = answers or ({},)
        self.requests = []
        # The waits between attempts. They are written down, not slept.
        self.waits = waits
        http = httpx.Client if cls is TheRundown else httpx.AsyncClient
        # The SDK must not follow a redirect even when the HTTP library would.
        http_client = http(transport=httpx.MockTransport(self.answer), follow_redirects=True)
        self.client = cls(**{"api_key": KEY, "http_client": http_client, **options})

    def answer(self, request):
        self.requests.append(request)
        answer = self.answers[min(len(self.requests), len(self.answers)) - 1]
        if isinstance(answer, Exception):
            raise answer
        status, body, headers = answer if isinstance(answer, tuple) else (200, answer, {})
        content = body if isinstance(body, str) else json.dumps(body)
        return httpx.Response(status, content=content, headers=headers)

    async def call(self, name, *args, **kwargs):
        """Calls a method by its name, such as `v1.sports.list`. An iterator gives all its items."""
        result = operator.attrgetter(name)(self.client)(*args, **kwargs)
        if inspect.isasyncgen(result):
            return [item async for item in result]
        if inspect.isgenerator(result):
            return list(result)
        return await result if inspect.isawaitable(result) else result


@pytest.fixture(params=[TheRundown, AsyncTheRundown])
def make(request, monkeypatch):
    """`make(*answers, **client_options)` gives an `API`. A test runs for both clients."""
    waits = []

    async def sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr("therundown._client.time", SimpleNamespace(sleep=waits.append))
    monkeypatch.setattr("therundown._client.anyio", SimpleNamespace(sleep=sleep))
    # In the middle of its range the jitter changes nothing.
    monkeypatch.setattr("therundown._retry.random", SimpleNamespace(random=lambda: 0.5))
    return functools.partial(API, request.param, waits)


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
