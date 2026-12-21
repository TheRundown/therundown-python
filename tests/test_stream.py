"""What every stream does, tested on the markets stream of the async client."""

import asyncio
import datetime as dt
import json
import socket
import time
from unittest.mock import AsyncMock

import pytest
from websockets.datastructures import Headers
from websockets.exceptions import InvalidStatus
from websockets.http11 import Response

from conftest import FAST, HEARTBEAT, KEY, call, price, read, until, within
from therundown import (
    APIConnectionError,
    AsyncTheRundown,
    InvalidArgumentError,
    MissingAPIKeyError,
    PermissionDeniedError,
    ReconnectOptions,
    StreamBufferOverflowError,
    StreamClosedError,
    TheRundown,
    TheRundownError,
)
from therundown.stream import HeartbeatMessage, StreamCloseInfo, _engine


@pytest.fixture
def half_jitter(monkeypatch):
    """A backoff is then exactly its nominal wait, and a reconnect the server asked for waits
    0.125 seconds."""
    monkeypatch.setattr("random.random", lambda: 0.5)


async def test_messages_arrive_until_the_stream_is_closed(server):
    stream = server.client().stream.markets()
    assert stream.state == "connecting"
    async with stream as opened:
        assert opened is stream
        assert stream.state == "open"
        await within(stream.opened())  # returns at once
        conn = await server.next()
        # Left out: a heartbeat, and what is not a JSON object.
        await conn.send(HEARTBEAT, "not json", "[1]", '"text"', "42")
        # The library refuses a frame over 1 MiB unless told otherwise.
        await conn.send(json.dumps(price(1)) + " " * 2**21, json.dumps(price(2)).encode(), price(3))
        assert await read(stream, 2) == [1, 2]
        await until(lambda: stream._buffered_messages == 1)
    # What was not read is dropped, and a loop ends quietly.
    assert [message async for message in stream] == []
    assert await conn.closed() == 1000
    assert stream.state == "closed"
    await stream.close()
    with pytest.raises(StreamClosedError, match="The stream is closed"):
        await stream.opened()


async def test_a_stream_that_is_never_read_does_not_connect(server):
    stream = server.client().stream.markets()
    await stream.close()
    assert stream.state == "closed"
    assert [message async for message in stream] == []
    assert server.requests == []


async def read_all(stream):
    return [message.data.id async for message in stream]


async def test_close_ends_a_loop_that_waits(server):
    stream, conn, _ = await server.open()
    waiting = asyncio.ensure_future(read_all(stream))
    await asyncio.sleep(0.01)
    # The server is slow to answer, and a second close comes before it does.
    conn.ws.transport.pause_reading()
    closing = []
    for _ in range(2):
        closing.append(asyncio.ensure_future(stream.close()))
        await asyncio.sleep(0.01)
    conn.ws.transport.resume_reading()
    await within(asyncio.gather(*closing))
    assert await within(waiting) == []
    assert await conn.closed() == 1000


async def test_a_second_close_waits_for_the_first(server):
    for turns in range(5):
        stream, conn, _ = await server.open()
        first = asyncio.ensure_future(stream.close())
        for _ in range(turns):
            await asyncio.sleep(0)
        await within(asyncio.gather(first, stream.close()))
        assert await conn.closed() == 1000


async def test_close_while_the_stream_waits_to_connect_again(server):
    stream, conn, closes = await server.open(reconnect=ReconnectOptions(initial_delay=60))
    waiting = asyncio.ensure_future(read_all(stream))
    conn.ws.transport.abort()
    # The callback runs at once, not with the next message.
    await until(lambda: closes)
    assert stream.state == "reconnecting"
    opening = asyncio.ensure_future(stream.opened())
    await asyncio.sleep(0)
    await within(stream.close())
    with pytest.raises(StreamClosedError, match="closed before it connected"):
        await within(opening)
    assert await within(waiting) == []
    assert len(server.requests) == 1


MARKETS = {
    "sport_ids": [2, 4],
    "event_ids": ["abc", "def"],
    "market_ids": (1, 2, 3),
    "affiliate_ids": "19,23",
    "main_line": True,
    "include_live": False,
    "exclude_liquidity_only": True,
    "exclude_alternates_affiliate_ids": [19],
    "usage_frames": 30,
}
MARKETS_QUERY = (
    "sport_ids=2%2C4&event_ids=abc%2Cdef&market_ids=1%2C2%2C3&affiliate_ids=19%2C23&main_line=true"
    "&include_live=false&exclude_liquidity_only=true&exclude_alternates_affiliate_ids=19"
    "&usage_frames=30"
)
V1 = {
    "affiliate_ids": [0, 19],
    "sport_ids": 2,
    "event_ids": "abc",
    "date": dt.date(2026, 12, 6),
    "v2_prices": False,
}


@pytest.mark.parametrize("cls", [AsyncTheRundown, TheRundown])
async def test_what_each_stream_sends_to_connect(server, cls):
    for name, params, want in (
        ("markets", MARKETS, f"/api/v2/ws/markets?{MARKETS_QUERY}"),
        (
            "v1",
            V1,
            "/api/v1/ws?affiliate_ids=0%2C19&sport_ids=2&event_ids=abc&date=2026-12-06&v2_prices=0",
        ),
        ("multiplexed", {"usage_frames": 0}, "/api/v2/ws?usage_frames=0"),
        # Nothing is sent for what is left out or set to its default.
        ("markets", {"main_line": False, "exclude_liquidity_only": False}, "/api/v2/ws/markets"),
        ("v1", {"v2_prices": True}, "/api/v1/ws"),
        ("multiplexed", {}, "/api/v2/ws"),
    ):
        stream = getattr(server.client(cls).stream, name)(**params)
        server.streams.append(stream)
        await call(stream.opened)
        request = server.requests[-1]
        assert request.path == want
        assert request.headers["X-TheRundown-Key"] == KEY
        (agent,) = request.headers.get_all("User-Agent")
        assert agent.startswith("therundown-python/")


async def test_the_key_and_headers_of_the_client(server):
    # The key header always carries the client's own key.
    headers = {"user-agent": "my-app/2", "X-Team": "red", "x-therundown-key": "intruder"}
    async with server.client(headers=headers).stream.markets():
        pass
    async with server.client(auth="query").stream.markets():
        pass
    in_header, in_url = server.requests
    assert in_header.headers.get_all("X-TheRundown-Key") == [KEY]
    assert in_header.headers.get_all("User-Agent") == ["my-app/2"]
    assert in_header.headers["X-Team"] == "red"
    assert in_url.path == f"/api/v2/ws/markets?key={KEY}"
    assert "X-TheRundown-Key" not in in_url.headers


USAGE = "usage_frames must be a whole number of seconds, or 0 for off"


@pytest.mark.parametrize(
    "options, message",
    [
        ({"bogus": 1}, "unknown option 'bogus'; the options are usage_frames, reconnect, "),
        ({"on_gap": print}, "unknown option 'on_gap'"),
        ({"on_resume_failed": print}, "unknown option 'on_resume_failed'"),
        ({"usage_frames": -1}, USAGE),
        ({"usage_frames": True}, USAGE),
        ({"usage_frames": 1.5}, USAGE),
        ({"reconnect": "yes"}, "reconnect must be True, False or a ReconnectOptions"),
        (
            {"reconnect": ReconnectOptions(initial_delay=0)},
            "reconnect.initial_delay must be a positive number",
        ),
        (
            {"reconnect": ReconnectOptions(max_delay=-1)},
            "reconnect.max_delay must be a positive number",
        ),
        (
            {"reconnect": ReconnectOptions(max_attempts=0)},
            "reconnect.max_attempts must be a positive number",
        ),
        ({"heartbeat_timeout": -1}, "heartbeat_timeout must be a non-negative number"),
        ({"heartbeat_timeout": float("nan")}, "heartbeat_timeout must be a non-negative number"),
        ({"connect_timeout": 0}, "connect_timeout must be a positive number"),
        ({"connect_timeout": True}, "connect_timeout must be a positive number"),
        ({"connect_timeout": "5"}, "connect_timeout must be a positive number"),
        ({"max_buffered_messages": 0}, "max_buffered_messages must be a positive number"),
        ({"on_open": "no"}, "on_open must be callable"),
        ({"on_close": 5}, "on_close must be callable"),
    ],
)
def test_options_that_are_not_valid(options, message):
    with pytest.raises(InvalidArgumentError) as raised:
        AsyncTheRundown(KEY).stream.markets(**options)
    assert str(raised.value).startswith(message)


def test_every_stream_needs_a_key_and_checks_its_options():
    for cls in (AsyncTheRundown, TheRundown):
        for name in ("markets", "v1", "multiplexed"):
            with pytest.raises(MissingAPIKeyError):
                getattr(cls(None).stream, name)()
            with pytest.raises(InvalidArgumentError, match="bogus"):
                getattr(cls(KEY).stream, name)(bogus=1)
    with pytest.raises(InvalidArgumentError, match="on_gap must be callable"):
        AsyncTheRundown(KEY).stream.multiplexed(on_gap="no")
    with pytest.raises(InvalidArgumentError, match="on_resume_failed must be callable"):
        AsyncTheRundown(KEY).stream.multiplexed(on_resume_failed="no")


async def test_a_stream_refused_by_the_api(server):
    target = f"/api/v2/ws/markets?key={KEY}"
    body = {"message": f"no access to {target}", "required_tier": "ultra"}
    server.refusals = [(403, body, {"Retry-After": "0", "X-Echo": f"café {target}"})]
    stream = server.client(auth="query").stream.markets(reconnect=FAST)
    for _ in range(2):
        with pytest.raises(PermissionDeniedError) as raised:
            async with stream:
                pytest.fail("the stream is not open")
    error = raised.value
    # The answer repeats the URL, which holds the key.
    shown = "/api/v2/ws/markets?key=[redacted]"
    assert (error.status, error.method, error.path) == (403, "GET", "/api/v2/ws/markets")
    assert (error.message, error.required_tier) == (f"no access to {shown}", "ultra")
    assert error.headers["X-Echo"] == f"café {shown}"
    assert KEY not in str(error) + repr(error.body)
    assert stream.state == "closed"
    assert len(server.requests) == 1


async def test_a_stream_that_cannot_connect():
    # Nothing listens on port 1.
    client = AsyncTheRundown(KEY, base_url="http://127.0.0.1:1", auth="query")
    closes = []
    stream = client.stream.markets(reconnect=ReconnectOptions(0.001, 0.002), on_close=closes.append)
    with pytest.raises(APIConnectionError) as raised:
        await read(stream, 1)
    assert str(raised.value).startswith("Could not open the stream after 5 attempts: ")
    assert str(raised.value).endswith(
        ". Check the API key and that the plan includes WebSocket access."
    )
    assert "Connect call failed" in str(raised.value)
    assert len(closes) == 5 and closes[-1] == StreamCloseInfo(1006, "", False, None)

    # This server takes the connection and never answers.
    with socket.create_server(("127.0.0.1", 0)) as silent:
        client = AsyncTheRundown(KEY, base_url=f"http://127.0.0.1:{silent.getsockname()[1]}")
        closes = []
        stream = client.stream.markets(
            reconnect=False, connect_timeout=0.05, on_close=closes.append
        )
        with pytest.raises(APIConnectionError, match="did not connect within 0.05 seconds"):
            await within(stream.opened())
        with pytest.raises(APIConnectionError):
            await read(stream, 1)
        assert closes == [StreamCloseInfo(1006, "connect_timeout", False, None)]


def refused(status, error="", **headers):
    """A handshake that the server refused."""
    headers = Headers({name.replace("_", "-"): value for name, value in headers.items()})
    return InvalidStatus(Response(status, "", headers, json.dumps({"error": error}).encode()))


def closed(reason):
    return (1001, reason, None, False)


LOST, LASTED = (1006, "", None, False), (1006, "", None, True)
CHECK = "Check the API key and that the plan includes WebSocket access."
QUOTA = "quota_exceeded:do_not_reconnect_until_reset"


# What follows the end of a connection, or of an attempt at one: the wait before the next
# attempt, or the error that ends the stream.
@pytest.mark.parametrize(
    "ever_opened, reconnect, events, want",
    [
        # The wait doubles up to the longest, also in an outage of many hours.
        (True, True, [LOST] * 1100, [0.5, 1, 2, 4, 8, 16] + [30] * 1094),
        (True, ReconnectOptions(0.01, 0.03), [LOST] * 3, [0.01, 0.02, 0.03]),
        # A connection that lasted starts the count again.
        (
            True,
            ReconnectOptions(max_attempts=3),
            [LOST, LOST, LASTED, LOST, LOST],
            [0.5, 1, 0.5, 1, 2],
        ),
        # The server asks to come back.
        (
            True,
            True,
            [closed("max_lifetime:reconnect_normally"), closed("server_draining:deploy"), LOST],
            [0.125, 0.125, 2],
        ),
        # The server says not to.
        (
            True,
            True,
            [closed(QUOTA)],
            [f"The stream closed with code 1001 ({QUOTA}) and will not reconnect"],
        ),
        (True, False, [LOST], ["The stream closed with code 1006 and will not reconnect"]),
        (
            True,
            ReconnectOptions(max_attempts=1),
            [closed("idle")],
            ["The stream closed with code 1001 (idle) and could not be restored in 1 attempt"],
        ),
        (
            True,
            ReconnectOptions(max_attempts=2),
            [LOST, LOST],
            [0.5, "The stream closed with code 1006 and could not be restored in 2 attempts: EOF"],
        ),
        (False, False, [LOST], [f"Could not open the stream: EOF. {CHECK}"]),
        (
            False,
            True,
            [LOST] * 5,
            [0.5, 1, 2, 4, f"Could not open the stream after 5 attempts: EOF. {CHECK}"],
        ),
        # A refusal that may pass, and one that names a wait.
        (True, True, [refused(429, "Rate limit"), refused(408), refused(500)], [0.5, 1, 2]),
        (
            True,
            True,
            [refused(503, Retry_After="0"), refused(503, Retry_After="120")],
            [0.125, 120.125],
        ),
        # A refusal that ends the stream.
        (True, True, [refused(503, Retry_After="121")], ["refused"]),
        (False, ReconnectOptions(max_attempts=2), [refused(503)] * 2, [0.5, "refused"]),
        (True, False, [refused(503)], ["refused"]),
        (False, True, [refused(429, "Rate limit")], ["refused"]),
        (True, True, [refused(429, "Daily data point limit reached")], ["refused"]),
        (True, True, [refused(429, "Monthly data point limit reached")], ["refused"]),
        (True, True, [refused(400)], ["refused"]),
        (True, True, [refused(499)], ["refused"]),
    ],
)
def test_what_follows_a_close(half_jitter, ever_opened, reconnect, events, want):
    stream = AsyncTheRundown(KEY).stream.markets(reconnect=reconnect, on_close=print)
    stream._ever_opened = ever_opened
    got = []
    for event in events:
        stream._last_error = APIConnectionError("EOF") if event is LOST else None
        error = None
        if isinstance(event, InvalidStatus):
            error = stream._upgrade_error(event)
            event = (1006, "", error, False)
        wait = stream._after_close(*event)
        # `on_close` is told the same.
        _, _, info = stream._buffer.pop()
        assert info == StreamCloseInfo(*event[:2], wait is not None, wait)
        if wait is not None:
            got.append(wait)
        else:
            ending = stream._terminal_error
            got.append("refused" if ending is error else str(ending))
            assert stream.state == "closed"
    assert got == want


async def test_a_stream_reconnects(server, half_jitter):
    opens = []
    server.refusals = [None, (503, {}, {})]
    stream, conn, closes = await server.open(on_open=opens.append)
    await conn.send(price(1))
    ended = time.monotonic()
    await conn.ws.close(1001, "max_lifetime:reconnect_normally")
    await until(lambda: stream.state == "reconnecting")
    await (await server.next()).send(price(2))
    # It waits for both attempts: 0.125 seconds, and then 0.02.
    assert time.monotonic() - ended >= 0.145
    assert await read(stream, 2) == [1, 2]
    assert stream.state == "open"
    assert [info.reconnected for info in opens] == [False, True]
    assert closes == [
        StreamCloseInfo(1001, "max_lifetime:reconnect_normally", True, 0.125),
        StreamCloseInfo(1006, "", True, 0.02),
    ]


@pytest.mark.parametrize("stable_after, wait", [(60, 0.02), (0, 0.01)])
async def test_only_a_connection_that_lasts_is_healthy(
    server, half_jitter, monkeypatch, stable_after, wait
):
    monkeypatch.setattr(_engine, "STABLE_AFTER", stable_after)
    stream, conn, closes = await server.open()
    for _ in range(2):
        conn.ws.transport.abort()
        conn = await server.next()
    await conn.send(price(1))
    await read(stream, 1)
    assert closes == [StreamCloseInfo(1006, "", True, 0.01), StreamCloseInfo(1006, "", True, wait)]


async def test_a_stream_that_ends(server):
    stream, conn, closes = await server.open()
    await conn.send(price(1))
    await conn.ws.close(1008, QUOTA)
    await until(lambda: stream.state == "closed")
    # What arrived before comes first, and then the error, once.
    assert await read(stream, 1) == [1]
    with pytest.raises(StreamClosedError) as raised:
        await read(stream, 1)
    assert (raised.value.code, raised.value.reason) == (1008, QUOTA)
    assert [message async for message in stream] == []
    assert closes == [StreamCloseInfo(1008, QUOTA, False, None)]
    with pytest.raises(StreamClosedError, match="quota_exceeded"):
        await stream.opened()
    assert len(server.requests) == 1


async def test_a_silent_connection_is_replaced(server):
    stream, conn, closes = await server.open(include_heartbeats=True, heartbeat_timeout=0.5)
    # Heartbeats keep the connection for longer than the limit.
    for _ in range(7):
        await asyncio.sleep(0.1)
        await conn.send(HEARTBEAT)
        assert isinstance(await within(stream.__anext__()), HeartbeatMessage)
    assert closes == []
    # The next connection never says anything.
    await server.next()
    conn = await server.next()
    await conn.send(price(1))
    assert await read(stream, 1) == [1]
    # One that is lost later is not called silent.
    conn.ws.transport.abort()
    await (await server.next()).send(price(2))
    assert await read(stream, 1) == [2]
    assert [info.reason for info in closes] == ["heartbeat_timeout", "heartbeat_timeout", ""]
    assert {(info.code, info.will_reconnect) for info in closes} == {(1006, True)}
    await stream.close()

    once = ReconnectOptions(max_attempts=1)
    stream, _, _ = await server.open(heartbeat_timeout=0.05, reconnect=once)
    with pytest.raises(StreamClosedError) as raised:
        await read(stream, 1)
    assert str(raised.value) == (
        "The stream closed with code 1006 (heartbeat_timeout) and could not be restored in "
        "1 attempt: No message arrived for 0.05 seconds, so the connection was dropped"
    )

    # 0 turns the check off.
    stream, conn, closes = await server.open(heartbeat_timeout=0)
    await asyncio.sleep(0.05)
    await conn.send(price(1))
    assert await read(stream, 1) == [1]
    assert closes == []


async def test_too_many_unread_messages_end_the_stream(server):
    stream, conn, _ = await server.open(max_buffered_messages=2)
    await conn.send(price(1), price(2), price(3))
    assert await conn.closed() == 1000
    assert await read(stream, 2) == [1, 2]
    with pytest.raises(StreamBufferOverflowError, match="More than 2 stream messages") as raised:
        await read(stream, 1)
    assert raised.value.limit == 2
    # It does not connect again.
    await within(asyncio.wait([stream._task]))
    assert stream.state == "closed"


async def test_close_does_not_wait_for_a_server_that_is_stuck(server):
    stream, conn, _ = await server.open(max_buffered_messages=1)
    ws = stream._ws
    conn.ws.transport.pause_reading()
    await conn.send(price(1), price(2))
    await until(lambda: stream.state == "closed")
    started = time.monotonic()
    await stream.close()
    assert time.monotonic() - started < 2
    assert ws.transport.is_closing()
    conn.ws.transport.resume_reading()


async def test_callbacks(server):
    calls = []

    def call(info):
        calls.append((type(info).__name__, asyncio.current_task()))
        raise RuntimeError("the callback's own problem")

    async def call_async(info):
        await asyncio.sleep(0.001)
        call(info)

    stream, conn, _ = await server.open(on_open=call_async, on_close=call)
    await conn.send(price(1))
    conn.ws.transport.abort()
    await (await server.next()).send(price(2))
    assert calls == []
    # They run in the task that reads, each in its place in the stream.
    async for message in stream:
        calls.append(message.data.id)
        if message.data.id == 2:
            break
    me = asyncio.current_task()
    opened, closed = ("StreamOpenInfo", me), ("StreamCloseInfo", me)
    assert calls == [opened, 1, closed, opened, 2]


@pytest.mark.parametrize("text", ["plain", f"holds {KEY}"])
async def test_an_internal_error_ends_the_stream_and_hides_the_key(text):
    defect = RuntimeError(text)
    stream = AsyncTheRundown(KEY).stream.markets()
    stream._session = AsyncMock(side_effect=defect)
    with pytest.raises(TheRundownError, match="The stream stopped on an internal error") as raised:
        await within(stream.opened())
    assert KEY not in str(raised.value)
    assert raised.value.__cause__ is (defect if text == "plain" else None)
