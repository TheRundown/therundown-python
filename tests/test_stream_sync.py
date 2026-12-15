"""The sync stream wrappers: a private event-loop thread behind plain `for` loops."""

from __future__ import annotations

import asyncio
import gc
import json
import threading
import time
from typing import Any, Callable, Dict, Iterator, List, Optional, Set, Tuple

import pytest

from conftest import actions, delta, mux_handler, price, query_of, refuse
from therundown import (
    AuthenticationError,
    InvalidArgumentError,
    ReconnectOptions,
    StreamActionError,
    StreamClosedError,
    TheRundown,
)
from therundown.stream import (
    MarketPriceMessage,
    MarketsStream,
    MultiplexedStream,
    ScoreDelta,
    SubscribedFrame,
    Subscription,
    V1LineMessage,
    V1Stream,
)

FAST = ReconnectOptions(initial_delay=0.01, max_delay=0.05)
THREAD_NAME = "therundown-stream"


def stream_threads() -> Set[threading.Thread]:
    return {t for t in threading.enumerate() if t.name == THREAD_NAME and t.is_alive()}


def wait_until(predicate: Callable[[], Any], seconds: float = 5.0) -> None:
    deadline = time.monotonic() + seconds
    while not predicate():
        if time.monotonic() > deadline:
            raise AssertionError("condition not reached in time")
        time.sleep(0.005)


@pytest.fixture
def stream_thread_baseline() -> Iterator[Set[threading.Thread]]:
    """The stream threads that exist before a test, so leftovers of other tests do not count."""
    yield stream_threads()


def new_stream_threads(baseline: Set[threading.Thread]) -> List[threading.Thread]:
    return [t for t in stream_threads() if t not in baseline]


@pytest.fixture
def watchdog() -> Iterator[Callable[[Any], None]]:
    """`watchdog(stream)` closes the stream after 15 seconds, so a bug cannot hang the suite."""
    timers: List[threading.Timer] = []

    def arm(stream: Any) -> None:
        timer = threading.Timer(15, stream.close)
        timer.daemon = True
        timer.start()
        timers.append(timer)

    yield arm
    for timer in timers:
        timer.cancel()


def three_prices(ws_done: Optional[threading.Event] = None) -> Callable[[Any], Any]:
    async def handler(ws: Any) -> None:
        for n in range(3):
            await ws.send(price(n))
        try:
            await ws.wait_closed()
        finally:
            if ws_done is not None:
                ws_done.set()

    return handler


# ---- iterating, closing, threads -----------------------------------------------------------------------


def test_iterate_and_leave_the_with_block(
    threaded_server: Any,
    sync_stream_client: Any,
    stream_thread_baseline: Set[threading.Thread],
    watchdog: Any,
) -> None:
    done = threading.Event()
    server = threaded_server(three_prices(done))
    client = sync_stream_client(server.port)
    with client.stream.markets(sport_ids=[4]) as stream:
        assert isinstance(stream, MarketsStream)
        watchdog(stream)
        assert stream.state == "open"
        assert len(new_stream_threads(stream_thread_baseline)) == 1
        got: List[int] = []
        for message in stream:
            assert isinstance(message, MarketPriceMessage)
            got.append(message.data.id)
            if len(got) == 3:
                break
    assert got == [0, 1, 2]
    assert stream.state == "closed"
    assert done.wait(5)
    wait_until(lambda: not new_stream_threads(stream_thread_baseline))


def test_close_from_another_thread_releases_a_loop_that_is_waiting(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    async def silent(ws: Any) -> None:
        await ws.wait_closed()

    server = threaded_server(silent)
    client = sync_stream_client(server.port)
    stream = client.stream.markets()
    watchdog(stream)
    stream.opened()
    timer = threading.Timer(0.1, stream.close)
    timer.start()
    started = time.monotonic()
    assert list(stream) == []
    timer.join()
    assert time.monotonic() - started < 5


def test_a_close_from_another_thread_never_strands_the_reader(
    threaded_server: Any,
    sync_stream_client: Any,
    stream_thread_baseline: Set[threading.Thread],
) -> None:
    """A close can land at any point of the reader's `next()`: before it hands its work to the
    stream's thread, while it waits, or just after. The loop must end every time."""

    async def flood(ws: Any) -> None:
        try:
            n = 0
            while True:
                await ws.send(price(n))
                n += 1
                if n % 50 == 0:
                    await asyncio.sleep(0)
        except Exception:
            pass

    server = threaded_server(flood)
    client = sync_stream_client(server.port)
    for round_number in range(40):
        stream = client.stream.markets(reconnect=False)
        stream.opened()
        finished = threading.Event()
        failures: List[BaseException] = []

        def read(
            stream: MarketsStream = stream,
            finished: threading.Event = finished,
            failures: List[BaseException] = failures,
        ) -> None:
            try:
                for _ in stream:
                    pass
            except BaseException as error:
                failures.append(error)
            finally:
                finished.set()

        reader = threading.Thread(target=read)
        reader.start()
        # Spread the close over the first few milliseconds of reading.
        time.sleep((round_number % 8) * 0.0007)
        stream.close()
        assert finished.wait(10), f"the reader was left waiting in round {round_number}"
        reader.join(5)
        assert failures == []
        assert stream.state == "closed"
    wait_until(lambda: not new_stream_threads(stream_thread_baseline))


def test_callbacks_run_in_a_worker_thread_that_reads(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    server = threaded_server(three_prices())
    client = sync_stream_client(server.port)
    seen: List[str] = []
    with client.stream.markets(
        on_open=lambda info: seen.append(threading.current_thread().name)
    ) as stream:
        watchdog(stream)

        def read() -> None:
            for message in stream:
                if message.data.id == 2:
                    break

        worker = threading.Thread(target=read, name="my-reader")
        worker.start()
        worker.join(10)
    assert seen == ["my-reader"]


def test_a_callback_that_raises_does_not_break_the_loop(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    server = threaded_server(three_prices())
    client = sync_stream_client(server.port)
    calls: List[int] = []

    def failing(info: Any) -> None:
        calls.append(1)
        raise RuntimeError("boom")

    with client.stream.markets(on_open=failing) as stream:
        watchdog(stream)
        ids = []
        for message in stream:
            ids.append(message.data.id)
            if len(ids) == 3:
                break
    assert ids == [0, 1, 2]
    assert calls == [1]


def start_and_forget(client: TheRundown) -> None:
    """Opens a stream and drops every reference to it, as an abandoned stream would be."""
    stream = client.stream.markets()
    stream.opened()


def test_an_abandoned_stream_is_closed_by_its_finalizer(
    threaded_server: Any,
    sync_stream_client: Any,
    stream_thread_baseline: Set[threading.Thread],
) -> None:
    done = threading.Event()
    server = threaded_server(three_prices(done))
    client = sync_stream_client(server.port)
    start_and_forget(client)
    deadline = time.monotonic() + 5
    while new_stream_threads(stream_thread_baseline) and time.monotonic() < deadline:
        gc.collect()
        time.sleep(0.02)
    assert new_stream_threads(stream_thread_baseline) == []
    assert done.wait(5), "the server never saw the connection close"


def test_close_before_use(
    threaded_server: Any,
    sync_stream_client: Any,
    stream_thread_baseline: Set[threading.Thread],
) -> None:
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        await ws.wait_closed()

    server = threaded_server(handler)
    client = sync_stream_client(server.port)
    stream = client.stream.markets()
    assert stream.state == "connecting"
    stream.close()
    stream.close()
    assert stream.state == "closed"
    assert list(stream) == []
    with pytest.raises(StreamClosedError):
        stream.opened()
    assert new_stream_threads(stream_thread_baseline) == []
    assert connections == []


def test_close_is_idempotent_and_safe_inside_the_loop(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    server = threaded_server(three_prices())
    client = sync_stream_client(server.port)
    stream = client.stream.markets()
    watchdog(stream)
    first = next(stream)
    stream.close()
    stream.close()
    assert first.data.id == 0
    with pytest.raises(StopIteration):
        next(stream)
    with pytest.raises(StopIteration):
        next(stream)


def test_option_errors_are_raised_at_creation(sync_stream_client: Any) -> None:
    client = sync_stream_client(1)
    with pytest.raises(InvalidArgumentError, match="bogus"):
        client.stream.markets(bogus=1)
    with pytest.raises(InvalidArgumentError, match="usage_frames"):
        client.stream.multiplexed(usage_frames=-1)
    with pytest.raises(InvalidArgumentError):
        client.stream.v1(reconnect="yes")


# ---- errors ----------------------------------------------------------------------------------------------


def test_a_refused_upgrade_raises_from_enter(
    threaded_server: Any,
    sync_stream_client: Any,
    stream_thread_baseline: Set[threading.Thread],
) -> None:
    attempts: List[int] = []
    process = refuse(401, {"message": "invalid API key"})

    def counting(connection: Any, request: Any) -> Any:
        attempts.append(1)
        return process(connection, request)

    server = threaded_server(lambda ws: None, counting)
    client = sync_stream_client(server.port, api_key="secret-key-xyz")
    stream = client.stream.markets(reconnect=FAST)
    try:
        with pytest.raises(AuthenticationError) as raised:
            with stream:
                pytest.fail("the with block must not run")
    finally:
        stream.close()
    assert raised.value.status == 401
    assert "secret-key-xyz" not in str(raised.value)
    assert len(attempts) == 1
    assert stream.state == "closed"
    wait_until(lambda: not new_stream_threads(stream_thread_baseline))


def test_a_terminal_error_is_raised_from_the_loop_after_the_buffered_messages(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.send(price(2))
        await ws.close(1000, "quota_exceeded:do_not_reconnect_until_reset")

    server = threaded_server(handler)
    client = sync_stream_client(server.port)
    stream = client.stream.markets(reconnect=FAST)
    watchdog(stream)
    ids: List[int] = []
    try:
        with pytest.raises(StreamClosedError) as raised:
            for message in stream:
                ids.append(message.data.id)
    finally:
        stream.close()
    assert ids == [1, 2]
    assert raised.value.code == 1000
    assert "do_not_reconnect" in raised.value.reason
    assert list(stream) == []  # the error is raised once


# ---- the other streams --------------------------------------------------------------------------------------


def test_v1_stream(threaded_server: Any, sync_stream_client: Any, watchdog: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(json.dumps({"meta": {"type": "moneyline"}, "data": {"line_id": 1}}))
        await ws.wait_closed()

    server = threaded_server(handler)
    client = sync_stream_client(server.port)
    with client.stream.v1(
        affiliate_ids=[19], sport_ids=[4], event_ids=["e1"], date="2026-12-06", v2_prices=False
    ) as stream:
        assert isinstance(stream, V1Stream)
        watchdog(stream)
        message = next(stream)
    assert isinstance(message, V1LineMessage)
    assert message.type == "moneyline"
    assert paths == [
        "/api/v1/ws?affiliate_ids=19&sport_ids=4&event_ids=e1&date=2026-12-06&v2_prices=0"
    ]


def test_markets_stream_query(threaded_server: Any, sync_stream_client: Any, watchdog: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    server = threaded_server(handler)
    client = sync_stream_client(server.port)
    with client.stream.markets(
        sport_ids=[4],
        event_ids=["e1"],
        market_ids=[1],
        affiliate_ids=[19],
        main_line=True,
        include_live=False,
        exclude_liquidity_only=True,
        exclude_alternates_affiliate_ids=[23],
        usage_frames=30,
    ) as stream:
        watchdog(stream)
        next(stream)
    assert query_of(paths[0]) == {
        "sport_ids": "4",
        "event_ids": "e1",
        "market_ids": "1",
        "affiliate_ids": "19",
        "main_line": "true",
        "include_live": "false",
        "exclude_liquidity_only": "true",
        "exclude_alternates_affiliate_ids": "23",
        "usage_frames": "30",
    }


# ---- the multiplexed stream ---------------------------------------------------------------------------------------


def test_multiplexed_subscribe_and_actions_wire_shapes(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    server = threaded_server(mux_handler(received))
    client = sync_stream_client(server.port)
    with client.stream.multiplexed() as stream:
        assert isinstance(stream, MultiplexedStream)
        watchdog(stream)
        sub = stream.subscribe("markets", id="m1", sport_ids=[4], date="2026-12-06", snapshot=True)
        assert isinstance(sub, Subscription)
        assert (sub.id, sub.channel) == ("m1", "markets")
        assert repr(sub) == "Subscription(id='m1', channel='markets')"
        assert stream.subscription_ids == ["m1"]
        other = stream.subscribe("scores")
        assert other.id.startswith("scores-")
        stream.snapshot("m1", event_ids=["e1"])
        stream.resync("m1")
        sub.snapshot(limit=2)
        sub.resync()
        stream.request_usage()
        sub.unsubscribe()
        wait_until(lambda: len(received) >= 8)
        assert stream.subscription_ids == [other.id]
    sent = [action for _, action in received]
    assert sent[0] == {
        "action": "subscribe",
        "id": "m1",
        "channel": "markets",
        "params": {"sport_ids": [4], "date": "2026-12-06", "snapshot": True},
    }
    assert sent[1]["channel"] == "scores"
    assert sent[2:] == [
        {"action": "snapshot", "id": "m1", "params": {"event_ids": ["e1"]}},
        {"action": "resync", "id": "m1"},
        {"action": "snapshot", "id": "m1", "params": {"limit": 2}},
        {"action": "resync", "id": "m1"},
        {"action": "usage"},
        {"action": "unsubscribe", "id": "m1"},
    ]


def test_multiplexed_frames_and_gap_callback_in_the_reading_thread(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        for sub_sequence in (1, 2, 4):
            await ws.send(
                delta(
                    action["id"],
                    "score",
                    {"event_id": "e", "score_away": sub_sequence},
                    sub_sequence,
                    delta_last_id=f"d{sub_sequence}",
                )
            )

    received: List[Tuple[int, Dict[str, Any]]] = []
    server = threaded_server(mux_handler(received, after={"subscribe": after_subscribe}))
    client = sync_stream_client(server.port)
    gaps: List[Tuple[int, int, str]] = []
    with client.stream.multiplexed(
        on_gap=lambda gap: gaps.append(
            (gap.expected, gap.received, threading.current_thread().name)
        )
    ) as stream:
        watchdog(stream)
        stream.subscribe("scores", id="s1")
        frames = []
        for frame in stream:
            frames.append(frame)
            if len(frames) == 4:
                break
        assert stream.last_delta_id == "d4"
    assert isinstance(frames[0], SubscribedFrame)
    assert [f.sub_sequence for f in frames[1:]] == [1, 2, 4]
    assert all(isinstance(f, ScoreDelta) for f in frames[1:])
    assert frames[1].data.data.score_away == 1
    # The gap callback is queued just before the frame that revealed it, so it has run by now.
    assert gaps == [(3, 4, threading.current_thread().name)]


def test_duplicate_ids_and_unknown_subscriptions(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    server = threaded_server(mux_handler(received))
    client = sync_stream_client(server.port)
    with client.stream.multiplexed() as stream:
        watchdog(stream)
        stream.subscribe("markets", id="dup")
        with pytest.raises(StreamActionError) as duplicate:
            stream.subscribe("markets", id="dup")
        assert duplicate.value.code == "duplicate_id"
        with pytest.raises(StreamActionError) as missing:
            stream.snapshot("ghost")
        assert missing.value.code == "not_found"
        with pytest.raises(StreamActionError) as missing_resync:
            stream.resync("ghost")
        assert missing_resync.value.code == "not_found"
        with pytest.raises(InvalidArgumentError):
            stream.subscribe("weather")  # type: ignore[arg-type]
        with pytest.raises(InvalidArgumentError):
            stream.subscribe("markets", bogus=1)  # type: ignore[arg-type]
        stream.unsubscribe("never-existed")
    assert len(actions(received, 1, "subscribe")) == 1


def test_a_stream_of_one_client_does_not_disturb_another(
    threaded_server: Any, sync_stream_client: Any, watchdog: Any
) -> None:
    server = threaded_server(three_prices())
    client = sync_stream_client(server.port)
    with client.stream.markets() as first, client.stream.markets() as second:
        watchdog(first)
        watchdog(second)
        assert next(first).data.id == 0
        assert next(second).data.id == 0
        first.close()
        assert next(second).data.id == 1
    assert first.state == "closed"
    assert second.state == "closed"
