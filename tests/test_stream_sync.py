"""The sync streams: an async stream in a thread of its own, behind plain calls."""

import asyncio
import concurrent.futures
import gc
import socket
import threading
from unittest.mock import Mock

import pytest

from conftest import HEARTBEAT, in_thread, price, until
from therundown import (
    AuthenticationError,
    InvalidArgumentError,
    StreamActionError,
    StreamClosedError,
    TheRundown,
)
from therundown.stream import StreamGap


def threads():
    return {t for t in threading.enumerate() if t.name == "therundown-stream"}


@pytest.fixture(autouse=True)
async def every_thread_ends():
    before = threads()
    yield
    await until(lambda: threads() <= before)


def numbers(stream):
    return [message.data.id for message in stream]


async def test_reading_a_stream_until_it_is_closed(server):
    stream = server.client(TheRundown).stream.markets()
    assert stream.state == "connecting"

    def loop():
        with stream as opened:
            assert opened is stream
            assert stream.state == "open"
            # A program that forgets its stream can still exit.
            assert [thread.daemon for thread in threads()] == [True]
            read = next(stream).data.id, next(stream).data.id
        # The close has waited for the end of the connection.
        assert threads() == set()
        return read

    reading = asyncio.ensure_future(in_thread(loop))
    conn = await server.next()
    await conn.send(HEARTBEAT, price(1), price(2), price(3))
    assert await reading == (1, 2)
    assert await conn.closed() == 1000
    assert stream.state == "closed"
    assert numbers(stream) == []
    stream.close()
    with pytest.raises(StreamClosedError, match="The stream is closed"):
        stream.opened()


async def test_a_stream_that_is_never_read_does_not_connect(server):
    stream = server.client(TheRundown).stream.markets()
    stream.close()
    assert stream.state == "closed"
    assert stream._inner.state == "closed"
    assert numbers(stream) == []
    assert threads() == set()
    assert server.requests == []


async def test_callbacks_run_in_the_thread_that_reads(server):
    calls = []

    def call(info):
        calls.append((type(info).__name__, threading.current_thread()))
        raise RuntimeError("the callback's own problem")

    stream = server.client(TheRundown).stream.markets(on_open=call, on_close=call)

    def loop():
        with pytest.raises(StreamClosedError) as raised:
            for message in stream:
                calls.append(message.data.id)
        # The error comes once.
        return raised.value.code, numbers(stream), threading.current_thread()

    reading = asyncio.ensure_future(in_thread(loop))
    conn = await server.next()
    await conn.send(price(1))
    await conn.ws.close(1008, "account_suspended:do_not_reconnect")
    code, left, reader = await reading
    assert (code, left) == (1008, [])
    assert calls == [("StreamOpenInfo", reader), 1, ("StreamCloseInfo", reader)]
    await in_thread(stream.close)


async def test_a_refusal_is_raised(server):
    server.refusals = [(401, {"message": "invalid API key"}, {})]
    stream = server.client(TheRundown).stream.markets()
    with pytest.raises(AuthenticationError, match="invalid API key"):
        await in_thread(stream.__enter__)
    await in_thread(stream.close)


async def test_a_close_from_another_thread_never_strands_the_reader(server):
    """A close can land at any point of the reader's `next()`: before it hands its work to the
    stream's thread, while it waits, or just after. The loop must end every time."""
    client = server.client(TheRundown)

    async def flood(conn):
        while True:
            await conn.send(*[price(n) for n in range(50)])
            await asyncio.sleep(0)

    for round_number in range(40):
        stream = client.stream.markets(reconnect=False)
        await in_thread(stream.opened)
        flooding = asyncio.ensure_future(flood(await server.next()))
        reading = asyncio.ensure_future(in_thread(numbers, stream))
        # Spread the close over the first few milliseconds of reading.
        await asyncio.sleep((round_number % 8) * 0.0007)
        await in_thread(stream.close)
        await reading
        flooding.cancel()
        await asyncio.wait([flooding])


async def test_a_close_ends_every_call_that_waits(server):
    stream = server.client(TheRundown).stream.multiplexed()
    reading = asyncio.ensure_future(in_thread(numbers, stream))
    conn = await server.next()
    subscribing = asyncio.ensure_future(in_thread(stream.subscribe, "live"))
    await conn.next()
    await in_thread(stream.close)
    assert await reading == []
    with pytest.raises(StreamActionError, match="The stream was closed"):
        await subscribing
    assert await conn.closed() == 1000

    # This server takes the connection and never answers.
    with socket.create_server(("127.0.0.1", 0)) as silent:
        client = TheRundown("key", base_url=f"http://127.0.0.1:{silent.getsockname()[1]}")
        stream = client.stream.markets()
        opening = asyncio.ensure_future(in_thread(stream.opened))
        await until(threads)
        await in_thread(stream.close)
        with pytest.raises(StreamClosedError):
            await opening


async def test_an_interrupted_read_takes_no_message(server, monkeypatch):
    stream = server.client(TheRundown).stream.markets()
    await in_thread(stream.opened)
    # Ctrl-C raises in the thread that waits.
    with monkeypatch.context() as patch:
        patch.setattr(concurrent.futures.Future, "result", Mock(side_effect=KeyboardInterrupt))
        with pytest.raises(KeyboardInterrupt):
            next(stream)
    await (await server.next()).send(price(1))
    await until(lambda: stream._inner._buffered_messages == 1)
    assert (await in_thread(next, stream)).data.id == 1
    await in_thread(stream.close)


async def test_no_event_loop_for_a_stream(monkeypatch):
    def fail():
        raise OSError("too many open files")

    stream = TheRundown("key").stream.markets()
    for module in (asyncio, asyncio.events):
        monkeypatch.setattr(module, "new_event_loop", fail)
    with pytest.raises(OSError, match="too many open files"):
        await in_thread(stream.opened)
    stream.close()
    assert stream.state == "closed"


async def test_a_stream_that_is_forgotten_is_closed(server):
    await in_thread(lambda: server.client(TheRundown).stream.markets().opened())
    conn = await server.next()

    gc.collect()
    assert await conn.closed() == 1000


async def test_the_multiplexed_stream(server):
    gaps = []
    stream = server.client(TheRundown).stream.multiplexed(on_gap=gaps.append)

    def use():
        with stream:
            subscription = stream.subscribe("scores", id="a", sport_ids=[4])
            assert repr(subscription) == "Subscription(id='a', channel='scores')"
            assert stream.subscription_ids == ["a"]
            stream.snapshot("a", event_ids=["e1"])
            stream.resync("a")
            subscription.snapshot(limit=2)
            subscription.resync(date="2026-12-06")
            stream.request_usage()
            assert [next(stream).type for _ in range(3)] == ["subscribed", "delta", "delta"]
            assert (stream.last_delta_id, gaps) == ("9", [StreamGap("a", 2, 3)])
            subscription.unsubscribe()
            with pytest.raises(StreamActionError, match="no subscription"):
                stream.snapshot("a")
            with pytest.raises(InvalidArgumentError, match="channel must be"):
                stream.subscribe("weather")

    using = asyncio.ensure_future(in_thread(use))
    conn = await server.next()
    assert await conn.next() == {
        "action": "subscribe",
        "id": "a",
        "channel": "scores",
        "params": {"sport_ids": [4]},
    }
    await conn.send({"type": "subscribed", "id": "a"})
    for sub_sequence in (1, 3):
        delta = {"type": "delta", "id": "a", "sub_sequence": sub_sequence, "delta_last_id": "9"}
        await conn.send(delta)
    await using
    sent = []
    while len(sent) < 6:
        sent.append(await conn.next())
    assert sent == [
        {"action": "snapshot", "id": "a", "params": {"event_ids": ["e1"]}},
        {"action": "resync", "id": "a"},
        {"action": "snapshot", "id": "a", "params": {"limit": 2}},
        {"action": "resync", "id": "a", "params": {"date": "2026-12-06"}},
        {"action": "usage"},
        {"action": "unsubscribe", "id": "a"},
    ]
