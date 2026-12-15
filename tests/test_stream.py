"""The async WebSocket streams, against servers on 127.0.0.1."""

from __future__ import annotations

import asyncio
import datetime as dt
import json
from typing import Any, Awaitable, Callable, Dict, List, Tuple
from unittest.mock import AsyncMock
from urllib.parse import urlsplit

import pytest

from conftest import actions, delta, mux_handler, price, query_of, refuse
from therundown import (
    APIConnectionError,
    AuthenticationError,
    BadRequestError,
    InvalidArgumentError,
    MissingAPIKeyError,
    PermissionDeniedError,
    RateLimitError,
    ReconnectOptions,
    StreamActionError,
    StreamBufferOverflowError,
    StreamClosedError,
    TheRundownError,
)
from therundown.stream import (
    AsyncMarketsStream,
    AsyncMultiplexedStream,
    AsyncStreams,
    AsyncSubscription,
    AsyncV1Stream,
    EventsSnapshotFrame,
    FuturesSnapshotFrame,
    GameStatsDelta,
    HeartbeatMessage,
    MarketPriceDelta,
    MarketPriceMessage,
    PlayDelta,
    PlaysSnapshotFrame,
    ResumeCompleteFrame,
    ResyncAckFrame,
    ScoreDelta,
    ScoreMessage,
    SnapshotCompleteFrame,
    SnapshotErrorFrame,
    StreamErrorFrame,
    SubscribedFrame,
    UnknownFrame,
    UnsubscribedFrame,
    UsageMessage,
    V1LineMessage,
)

FAST = ReconnectOptions(initial_delay=0.01, max_delay=0.05)
LIMIT = 5.0


# ---- helpers ------------------------------------------------------------------------------------


async def within(awaitable: Awaitable[Any], seconds: float = LIMIT) -> Any:
    return await asyncio.wait_for(awaitable, seconds)


async def until(predicate: Callable[[], Any], seconds: float = LIMIT) -> None:
    """Polls until the predicate is true, so a test never waits a fixed time."""
    deadline = asyncio.get_running_loop().time() + seconds
    while not predicate():
        if asyncio.get_running_loop().time() > deadline:
            raise AssertionError("condition not reached in time")
        await asyncio.sleep(0.005)


async def take(stream: Any, count: int) -> List[Any]:
    out: List[Any] = []
    for _ in range(count):
        out.append(await within(stream.__anext__()))
    return out


# ---- handshake, headers, query ----------------------------------------------------------------------


async def test_markets_handshake_and_clean_close(ws_server: Any, stream_client: Any) -> None:
    seen: Dict[str, Any] = {}
    closed = asyncio.Event()

    async def handler(ws: Any) -> None:
        seen["path"] = ws.request.path
        seen["key"] = ws.request.headers.get("X-TheRundown-Key")
        seen["ua"] = ws.request.headers.get_all("User-Agent")
        await ws.send(
            json.dumps({"meta": {"type": "heartbeat"}, "data": {"now": "2026-12-06T00:00:00Z"}})
        )
        await ws.send(price(1))
        try:
            await ws.wait_closed()
        finally:
            seen["close_code"] = ws.protocol.close_code
            closed.set()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets(
            sport_ids=[4, 6], main_line=True, include_live=False, usage_frames=30
        ) as stream:
            message = await within(stream.__anext__())
        await within(closed.wait())
    assert (
        seen["path"]
        == "/api/v2/ws/markets?sport_ids=4%2C6&main_line=true&include_live=false&usage_frames=30"
    )
    assert seen["key"] == "test-key-123"
    assert len(seen["ua"]) == 1 and seen["ua"][0].startswith("therundown-python/")
    assert isinstance(message, MarketPriceMessage)
    assert message.type == "market_price"
    assert message.data.price == "-110"
    assert message.data.id == 1
    assert message.meta.version == "v2"
    assert seen["close_code"] == 1000


async def test_markets_query_parameters(ws_server: Any, stream_client: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets(
            sport_ids=4,
            event_ids=["e1", "e2"],
            market_ids=(1, 2, 3),
            affiliate_ids="19,23",
            main_line=True,
            include_live=True,
            exclude_liquidity_only=True,
            exclude_alternates_affiliate_ids=[19],
            usage_frames=0,
        ) as stream:
            await take(stream, 1)
    assert query_of(paths[0]) == {
        "sport_ids": "4",
        "event_ids": "e1,e2",
        "market_ids": "1,2,3",
        "affiliate_ids": "19,23",
        "main_line": "true",
        "include_live": "true",
        "exclude_liquidity_only": "true",
        "exclude_alternates_affiliate_ids": "19",
        "usage_frames": "0",
    }
    assert urlsplit(paths[0]).path == "/api/v2/ws/markets"


async def test_markets_flags_that_are_false_or_none_are_left_out(
    ws_server: Any, stream_client: Any
) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets(main_line=False, exclude_liquidity_only=False) as stream:
            await take(stream, 1)
    assert paths[0] == "/api/v2/ws/markets"


async def test_query_auth_sends_the_key_in_the_url(ws_server: Any, stream_client: Any) -> None:
    seen: Dict[str, Any] = {}

    async def handler(ws: Any) -> None:
        seen["path"] = ws.request.path
        seen["key"] = ws.request.headers.get("X-TheRundown-Key")
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port, auth="query")
        async with client.stream.markets(sport_ids=[4]) as stream:
            await take(stream, 1)
    assert query_of(seen["path"]) == {"sport_ids": "4", "key": "test-key-123"}
    assert seen["key"] is None


async def test_client_headers_reach_the_handshake(ws_server: Any, stream_client: Any) -> None:
    seen: Dict[str, Any] = {}

    async def handler(ws: Any) -> None:
        seen["ua"] = ws.request.headers.get_all("User-Agent")
        seen["team"] = ws.request.headers.get("X-Team")
        seen["keys"] = ws.request.headers.get_all("X-TheRundown-Key")
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(
            port, headers={"user-agent": "my-app/2", "X-Team": "red", "x-therundown-key": "evil"}
        )
        async with client.stream.markets() as stream:
            await take(stream, 1)
    assert seen["ua"] == ["my-app/2"]
    assert seen["team"] == "red"
    assert seen["keys"] == ["test-key-123"]


async def test_creating_a_stream_does_not_connect(ws_server: Any, stream_client: Any) -> None:
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        assert isinstance(stream, AsyncMarketsStream)
        assert stream.state == "connecting"
        await asyncio.sleep(0.05)
        assert connections == []
        await stream.close()
    assert connections == []


async def test_stream_factories_return_the_right_types(stream_client: Any) -> None:
    client = stream_client(1)
    assert isinstance(client.stream, AsyncStreams)
    assert isinstance(client.stream.markets(), AsyncMarketsStream)
    assert isinstance(client.stream.v1(), AsyncV1Stream)
    assert isinstance(client.stream.multiplexed(), AsyncMultiplexedStream)


async def test_a_client_without_a_key_cannot_open_a_stream(stream_client: Any) -> None:
    client = stream_client(1, api_key=None)
    with pytest.raises(MissingAPIKeyError):
        client.stream.markets()
    with pytest.raises(MissingAPIKeyError):
        client.stream.multiplexed()
    with pytest.raises(MissingAPIKeyError):
        client.stream.v1()


# ---- options ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("value", [-1, True, "30", 1.5, [30]])
async def test_bad_usage_frames(stream_client: Any, value: Any) -> None:
    client = stream_client(1)
    with pytest.raises(InvalidArgumentError, match="usage_frames"):
        client.stream.markets(usage_frames=value)
    with pytest.raises(InvalidArgumentError, match="usage_frames"):
        client.stream.multiplexed(usage_frames=value)


@pytest.mark.parametrize("value, expected", [(0, "0"), (15, "15"), (3600, "3600")])
async def test_good_usage_frames(
    ws_server: Any, stream_client: Any, value: int, expected: str
) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets(usage_frames=value) as stream:
            await take(stream, 1)
    assert query_of(paths[0]) == {"usage_frames": expected}


async def test_usage_frames_unset_is_not_sent(ws_server: Any, stream_client: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            await take(stream, 1)
    assert "usage_frames" not in paths[0]


async def test_unknown_option_names_are_rejected(stream_client: Any) -> None:
    client = stream_client(1)
    with pytest.raises(InvalidArgumentError, match="bogus"):
        client.stream.markets(bogus=1)  # type: ignore[call-arg]
    with pytest.raises(InvalidArgumentError, match="bogus"):
        client.stream.v1(bogus=1)  # type: ignore[call-arg]
    with pytest.raises(InvalidArgumentError, match="bogus"):
        client.stream.multiplexed(bogus=1)  # type: ignore[call-arg]


async def test_on_gap_belongs_to_the_multiplexed_stream_only(stream_client: Any) -> None:
    client = stream_client(1)
    with pytest.raises(InvalidArgumentError, match="on_gap"):
        client.stream.markets(on_gap=lambda gap: None)  # type: ignore[call-arg]
    client.stream.multiplexed(on_gap=lambda gap: None)
    with pytest.raises(InvalidArgumentError, match="on_gap"):
        client.stream.multiplexed(on_gap="not callable")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "options",
    [
        {"reconnect": "yes"},
        {"reconnect": ReconnectOptions(initial_delay=0)},
        {"reconnect": ReconnectOptions(max_delay=-1)},
        {"reconnect": ReconnectOptions(max_attempts=0)},
        {"heartbeat_timeout": -1},
        {"heartbeat_timeout": "5"},
        {"heartbeat_timeout": float("nan")},
        {"connect_timeout": 0},
        {"connect_timeout": True},
        {"max_buffered_messages": 0},
        {"max_buffered_messages": -5},
        {"on_open": "not callable"},
        {"on_close": 5},
    ],
    ids=lambda options: next(iter(options)) + "-" + repr(next(iter(options.values())))[:30],
)
async def test_bad_option_values_are_rejected(stream_client: Any, options: Dict[str, Any]) -> None:
    client = stream_client(1)
    with pytest.raises(InvalidArgumentError):
        client.stream.markets(**options)


@pytest.mark.parametrize(
    "options",
    [
        {"reconnect": False},
        {"reconnect": True},
        {"reconnect": FAST},
        {"heartbeat_timeout": 0},
        {"heartbeat_timeout": 0.5},
        {"connect_timeout": 3},
        {"max_buffered_messages": 10},
        {"include_heartbeats": True},
        {"on_open": lambda info: None},
        {"on_close": lambda info: None},
    ],
)
async def test_good_option_values_are_accepted(stream_client: Any, options: Dict[str, Any]) -> None:
    client = stream_client(1)
    stream = client.stream.markets(**options)
    await stream.close()


# ---- messages -------------------------------------------------------------------------------------------


async def test_heartbeats_are_hidden_by_default_and_delivered_on_request(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(
            json.dumps({"meta": {"type": "heartbeat"}, "data": {"now": "2026-12-06T00:00:00Z"}})
        )
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            (first,) = await take(stream, 1)
        async with client.stream.markets(include_heartbeats=True) as stream:
            beat, after = await take(stream, 2)
    assert isinstance(first, MarketPriceMessage)
    assert isinstance(beat, HeartbeatMessage)
    assert beat.type == "heartbeat"
    assert beat.data.now == "2026-12-06T00:00:00Z"
    assert isinstance(after, MarketPriceMessage)


async def test_usage_and_error_frames(ws_server: Any, stream_client: Any) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(
            json.dumps(
                {
                    "meta": {"type": "usage"},
                    "data": {"used": 5, "remaining": 95, "limit": 100, "period": "daily"},
                }
            )
        )
        await ws.send(
            json.dumps({"type": "error", "code": "buffer_overflow", "message": "slow down"})
        )
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            usage, error = await take(stream, 2)
    assert isinstance(usage, UsageMessage)
    assert (usage.data.used, usage.data.remaining, usage.data.limit, usage.data.period) == (
        5,
        95,
        100,
        "daily",
    )
    assert isinstance(error, StreamErrorFrame)
    assert error.code == "buffer_overflow"
    assert error.message == "slow down"


async def test_unknown_frame_types_keep_their_fields(ws_server: Any, stream_client: Any) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(json.dumps({"type": "brand_new", "foo": 1, "nested": {"a": [1, 2]}}))
        await ws.send(json.dumps({"meta": {"type": "other_kind"}, "data": {"x": 1}}))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            first, second = await take(stream, 2)
    assert isinstance(first, UnknownFrame)
    assert first.type == "brand_new"
    assert first.foo == 1  # type: ignore[attr-defined]
    assert first.model_extra == {"foo": 1, "nested": {"a": [1, 2]}}
    assert isinstance(second, UnknownFrame)
    assert second.type == "other_kind"
    assert second.data == {"x": 1}  # type: ignore[attr-defined]
    assert second.meta == {"type": "other_kind"}  # type: ignore[attr-defined]


async def test_frames_that_are_not_json_objects_are_skipped(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send("this is not json")
        await ws.send("[1, 2, 3]")
        await ws.send('"a string"')
        await ws.send("42")
        await ws.send(price(7).encode("utf-8"))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            (message,) = await take(stream, 1)
    assert isinstance(message, MarketPriceMessage)
    assert message.data.id == 7


async def test_a_frame_larger_than_one_mebibyte_is_delivered(
    ws_server: Any, stream_client: Any
) -> None:
    blob = "x" * 2_500_000

    async def handler(ws: Any) -> None:
        await ws.send(json.dumps({"type": "big", "blob": blob}))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            (message,) = await take(stream, 1)
    assert isinstance(message, UnknownFrame)
    assert len(message.blob) == len(blob)  # type: ignore[attr-defined]


async def test_a_price_with_odd_values_still_arrives_typed(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1, price=-110, line=3.5, new_field="kept"))
        await ws.send(json.dumps({"meta": {"type": "market_price"}, "data": "not an object"}))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            first, second = await take(stream, 2)
    assert isinstance(first, MarketPriceMessage)
    assert first.data.price == "-110"
    assert first.data.new_field == "kept"  # type: ignore[attr-defined]
    assert isinstance(second, MarketPriceMessage)


# ---- the V1 stream ---------------------------------------------------------------------------------------


async def test_v1_stream_path_query_and_line_messages(ws_server: Any, stream_client: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(
            json.dumps(
                {
                    "meta": {"type": "spread_live"},
                    "data": {"line_id": 9, "event_id": "e1", "point_spread_away": -3.5},
                }
            )
        )
        await ws.send(price(2))
        await ws.send(
            json.dumps({"meta": {"type": "score"}, "data": {"event_id": "e1", "score_away": 7}})
        )
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.v1(sport_ids=[4], v2_prices=False) as stream:
            line, market, score = await take(stream, 3)
    assert urlsplit(paths[0]).path == "/api/v1/ws"
    assert query_of(paths[0]) == {"sport_ids": "4", "v2_prices": "0"}
    assert isinstance(line, V1LineMessage)
    assert line.type == "spread_live"
    assert line.data.line_id == 9
    assert line.data.point_spread_away == -3.5  # type: ignore[attr-defined]
    assert isinstance(market, MarketPriceMessage)
    assert isinstance(score, ScoreMessage)
    assert score.data.score_away == 7


async def test_v1_query_parameters(ws_server: Any, stream_client: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.v1(
            affiliate_ids=[0, 19], event_ids="e1", date=dt.date(2026, 12, 6), v2_prices=True
        ) as stream:
            await take(stream, 1)
    assert query_of(paths[0]) == {"affiliate_ids": "0,19", "event_ids": "e1", "date": "2026-12-06"}


async def test_v1_unknown_frames_become_line_messages(ws_server: Any, stream_client: Any) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(
            json.dumps(
                {"meta": {"type": "moneyline"}, "data": {"line_id": 1, "moneyline_away": -120}}
            )
        )
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.v1() as stream:
            (message,) = await take(stream, 1)
    assert isinstance(message, V1LineMessage)
    assert message.type == "moneyline"


# ---- reconnecting ------------------------------------------------------------------------------------------


async def test_reconnects_after_1001_and_stops_on_do_not_reconnect(
    ws_server: Any, stream_client: Any
) -> None:
    connections: List[Any] = []

    async def handler(ws: Any) -> None:
        connections.append(ws)
        if len(connections) == 1:
            await ws.send(price(1))
            await ws.close(1001, "server_shutdown:retry_with_backoff")
        elif len(connections) == 2:
            await ws.send(price(2))
            await ws.close(1000, "quota_exceeded:do_not_reconnect_until_reset")

    async with ws_server(handler) as port:
        client = stream_client(port)
        log: List[Tuple[Any, ...]] = []
        stream = client.stream.markets(
            reconnect=FAST,
            on_open=lambda info: log.append(("open", info.reconnected)),
            on_close=lambda info: log.append(
                (
                    "close",
                    info.code,
                    info.reason.split(":")[0],
                    info.will_reconnect,
                    info.retry_in is None,
                )
            ),
        )
        with pytest.raises(StreamClosedError) as raised:
            async for message in stream:
                log.append(("msg", message.data.id))
        await stream.close()
    assert raised.value.code == 1000
    assert "do_not_reconnect" in raised.value.reason
    assert log == [
        ("open", False),
        ("msg", 1),
        ("close", 1001, "server_shutdown", True, False),
        ("open", True),
        ("msg", 2),
        ("close", 1000, "quota_exceeded", False, True),
    ]
    assert len(connections) == 2
    assert stream.state == "closed"


async def test_reconnects_after_an_abrupt_drop(ws_server: Any, stream_client: Any) -> None:
    count = {"n": 0}

    async def handler(ws: Any) -> None:
        count["n"] += 1
        await ws.send(price(count["n"]))
        if count["n"] == 1:
            ws.transport.abort()
        else:
            await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        async with client.stream.markets(reconnect=FAST, on_close=closes.append) as stream:
            first, second = await take(stream, 2)
    assert (first.data.id, second.data.id) == (1, 2)
    assert closes[0].code == 1006
    assert closes[0].will_reconnect is True


@pytest.mark.parametrize(
    "reason", ["max_lifetime:reconnect_normally", "server_draining:reconnect_and_catchup"]
)
async def test_planned_closes_reconnect_at_once(
    ws_server: Any, stream_client: Any, reason: str
) -> None:
    count = {"n": 0}

    async def handler(ws: Any) -> None:
        count["n"] += 1
        await ws.send(price(count["n"]))
        if count["n"] == 1:
            await ws.close(1001, reason)
        else:
            await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        slow = ReconnectOptions(initial_delay=30, max_delay=30)
        async with client.stream.markets(reconnect=slow, on_close=closes.append) as stream:
            await take(stream, 2)
    assert closes[0].retry_in is not None and closes[0].retry_in <= 0.25


async def test_the_wait_between_attempts_grows(ws_server: Any, stream_client: Any) -> None:
    count = {"n": 0}

    async def handler(ws: Any) -> None:
        count["n"] += 1
        if count["n"] <= 3:
            await ws.close(1013, "try_again_later")
        else:
            await ws.send(price(count["n"]))
            await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        reconnect = ReconnectOptions(initial_delay=0.02, max_delay=0.08)
        async with client.stream.markets(reconnect=reconnect, on_close=closes.append) as stream:
            await take(stream, 1)
    waits = [info.retry_in for info in closes]
    assert len(waits) == 3
    assert all(wait is not None for wait in waits)
    # Each wait is the doubled base with 25 percent of jitter either way, and the base stops at max_delay.
    assert 0.015 <= waits[0] <= 0.025
    assert 0.03 <= waits[1] <= 0.05
    assert 0.06 <= waits[2] <= 0.1


async def test_heartbeat_timeout_reconnects(ws_server: Any, stream_client: Any) -> None:
    opened: List[int] = []

    async def handler(ws: Any) -> None:
        opened.append(1)
        if len(opened) >= 2:
            await ws.send(price(len(opened)))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        async with client.stream.markets(
            reconnect=FAST, heartbeat_timeout=0.15, on_close=closes.append
        ) as stream:
            message = await take(stream, 1)
    assert message[0].data.id == 2
    assert closes[0].reason == "heartbeat_timeout"
    assert closes[0].will_reconnect is True
    assert closes[0].code == 1006


async def test_heartbeats_keep_the_connection_alive(ws_server: Any, stream_client: Any) -> None:
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        for _n in range(6):
            await ws.send(json.dumps({"meta": {"type": "heartbeat"}, "data": {}}))
            await asyncio.sleep(0.05)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets(heartbeat_timeout=0.2) as stream:
            await take(stream, 1)
    assert connections == [1]


async def test_a_zero_heartbeat_timeout_turns_the_check_off(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await asyncio.sleep(0.3)
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        async with client.stream.markets(heartbeat_timeout=0, on_close=closes.append) as stream:
            (message,) = await take(stream, 1)
    assert message.data.id == 1
    assert closes == []


async def test_reconnect_false_turns_any_server_close_into_an_error(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.close(1001, "server_shutdown:retry_with_backoff")

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        stream = client.stream.markets(reconnect=False, on_close=closes.append)
        got: List[Any] = []
        with pytest.raises(StreamClosedError) as raised:
            async for message in stream:
                got.append(message)
        await stream.close()
    assert len(got) == 1
    assert raised.value.code == 1001
    assert raised.value.reason == "server_shutdown:retry_with_backoff"
    assert closes[0].will_reconnect is False
    assert closes[0].retry_in is None


async def test_reconnect_false_ends_on_a_clean_server_close_too(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.close(1000, "done")

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets(reconnect=False)
        with pytest.raises(StreamClosedError) as raised:
            async for _ in stream:
                pass
        await stream.close()
    assert raised.value.code == 1000


async def test_the_terminal_error_is_raised_once_then_the_loop_ends(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.close(1000, "quota_exceeded:do_not_reconnect_until_reset")

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        with pytest.raises(StreamClosedError):
            await within(stream.__anext__())
        with pytest.raises(StopAsyncIteration):
            await within(stream.__anext__())
        await stream.close()


async def _closing_server() -> Tuple[Any, int, Dict[str, int]]:
    """A TCP server that accepts a connection and drops it, so no handshake ever succeeds."""
    count = {"n": 0}

    async def on_connect(reader: Any, writer: Any) -> None:
        count["n"] += 1
        writer.close()

    server = await asyncio.start_server(on_connect, "127.0.0.1", 0)
    return server, int(server.sockets[0].getsockname()[1]), count


async def test_a_first_connection_that_never_works_raises_after_the_default_attempts(
    stream_client: Any,
) -> None:
    server, port, count = await _closing_server()
    try:
        client = stream_client(port)
        stream = client.stream.markets(
            reconnect=ReconnectOptions(initial_delay=0.005, max_delay=0.01)
        )
        with pytest.raises(APIConnectionError) as raised:
            await within(stream.__anext__(), 10)
        await stream.close()
    finally:
        server.close()
        await server.wait_closed()
    assert "after 5 attempts" in str(raised.value)
    assert "Check the API key" in str(raised.value)
    assert stream.state == "closed"
    assert count["n"] >= 5


async def test_a_first_connection_makes_exactly_five_attempts_by_default(
    stream_client: Any,
) -> None:
    server, port, count = await _closing_server()
    try:
        client = stream_client(port)
        stream = client.stream.markets(
            reconnect=ReconnectOptions(initial_delay=0.005, max_delay=0.01)
        )
        with pytest.raises(APIConnectionError):
            await within(stream.__anext__(), 10)
        await stream.close()
    finally:
        server.close()
        await server.wait_closed()
    assert count["n"] == 5


async def test_max_attempts_limits_the_connections_of_a_stream_that_never_opened(
    stream_client: Any,
) -> None:
    server, port, count = await _closing_server()
    try:
        client = stream_client(port)
        stream = client.stream.markets(
            reconnect=ReconnectOptions(initial_delay=0.005, max_delay=0.01, max_attempts=2)
        )
        with pytest.raises(APIConnectionError) as raised:
            await within(stream.__anext__(), 10)
        await stream.close()
    finally:
        server.close()
        await server.wait_closed()
    assert "after 2 attempts" in str(raised.value)
    assert count["n"] == 2


async def test_max_attempts_gives_up_with_an_error(ws_server: Any, stream_client: Any) -> None:
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        await ws.close(1013, "try_again_later")

    async with ws_server(handler) as port:
        client = stream_client(port)
        closes: List[Any] = []
        reconnect = ReconnectOptions(initial_delay=0.005, max_delay=0.01, max_attempts=2)
        stream = client.stream.markets(reconnect=reconnect, on_close=closes.append)
        with pytest.raises(StreamClosedError) as raised:
            await within(stream.__anext__())
        await stream.close()
    assert raised.value.code == 1013
    assert raised.value.reason == "try_again_later"
    assert "could not be restored in 2 attempts" in str(raised.value)
    # A connection that closes right after opening counts as a failed attempt.
    assert len(connections) == 2
    assert [info.will_reconnect for info in closes] == [True, False]


async def test_after_a_healthy_connection_the_limit_counts_the_attempts_to_reconnect(
    ws_server: Any, stream_client: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Any connection that opens counts as healthy for this test.
    monkeypatch.setattr("therundown.stream._engine.STABLE_AFTER", 0.0)
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        await ws.send(price(len(connections)))
        await ws.close(1001, "server_shutdown:retry_with_backoff")

    async with ws_server(handler) as port:
        client = stream_client(port)
        reconnect = ReconnectOptions(initial_delay=0.005, max_delay=0.01, max_attempts=1)
        stream = client.stream.markets(reconnect=reconnect)
        got = [(await within(stream.__anext__())).data.id for _ in range(3)]
        await stream.close()
    # Each loss of a healthy connection starts a new count, so one attempt is always enough.
    assert got == [1, 2, 3]
    assert len(connections) == 3


async def test_one_attempt_means_a_single_try_for_the_first_connection(
    stream_client: Any,
) -> None:
    server, port, count = await _closing_server()
    try:
        client = stream_client(port)
        stream = client.stream.markets(
            reconnect=ReconnectOptions(initial_delay=0.005, max_delay=0.01, max_attempts=1)
        )
        with pytest.raises(APIConnectionError) as raised:
            await within(stream.__anext__(), 10)
        await stream.close()
    finally:
        server.close()
        await server.wait_closed()
    assert "after 1 attempt:" in str(raised.value) or "after 1 attempt." in str(raised.value)
    assert count["n"] == 1


async def test_a_first_connection_with_reconnect_off_raises_after_one_try(
    stream_client: Any,
) -> None:
    server, port, count = await _closing_server()
    try:
        client = stream_client(port)
        stream = client.stream.markets(reconnect=False)
        with pytest.raises(APIConnectionError):
            await within(stream.__anext__())
        await stream.close()
    finally:
        server.close()
        await server.wait_closed()
    assert count["n"] == 1


async def test_a_connection_that_is_refused_outright_raises_api_connection_error(
    stream_client: Any,
) -> None:
    server, port, _ = await _closing_server()
    server.close()
    await server.wait_closed()
    client = stream_client(port)
    stream = client.stream.markets(reconnect=False)
    with pytest.raises(APIConnectionError):
        await within(stream.__anext__())
    await stream.close()


async def test_a_handshake_that_never_finishes_times_out(stream_client: Any) -> None:
    done = asyncio.Event()

    async def silent(reader: Any, writer: Any) -> None:
        await done.wait()
        writer.close()

    server = await asyncio.start_server(silent, "127.0.0.1", 0)
    port = int(server.sockets[0].getsockname()[1])
    try:
        client = stream_client(port)
        stream = client.stream.markets(reconnect=False, connect_timeout=0.2)
        with pytest.raises(APIConnectionError) as raised:
            await within(stream.__anext__())
        await stream.close()
    finally:
        done.set()
        server.close()
        await server.wait_closed()
    assert "did not connect within 0.2 seconds" in str(raised.value)


# ---- refusals at the upgrade -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status, body, headers, expected",
    [
        (401, {"message": "invalid API key"}, (), AuthenticationError),
        (400, {"error": "bad filter"}, (), BadRequestError),
        (
            403,
            {"error": "WebSocket access requires an Ultra plan", "required_tier": "ultra"},
            (),
            PermissionDeniedError,
        ),
        (
            429,
            {
                "error": "websocket_connection_limit",
                "limit": 1,
                "message": "connection limit reached",
            },
            (("Retry-After", "5"),),
            RateLimitError,
        ),
    ],
)
async def test_upgrade_refusals_end_the_stream_at_once(
    ws_server: Any,
    stream_client: Any,
    status: int,
    body: Dict[str, Any],
    headers: Any,
    expected: type,
) -> None:
    attempts: List[int] = []
    process = refuse(status, body, headers)

    def counting(connection: Any, request: Any) -> Any:
        attempts.append(1)
        return process(connection, request)

    async with ws_server(lambda ws: None, counting) as port:
        client = stream_client(port, api_key="secret-key-xyz")
        stream = client.stream.markets(reconnect=FAST)
        with pytest.raises(expected) as raised:
            async with stream:
                pass
        await stream.close()
    error = raised.value
    assert error.status == status
    assert len(attempts) == 1
    assert "secret-key-xyz" not in str(error)
    assert error.path == "/api/v2/ws/markets"
    assert error.method == "GET"
    if status == 429:
        assert error.response.retry_after == 5.0
        assert error.limit == 1
    if status == 403:
        assert error.required_tier == "ultra"


async def test_opened_raises_the_refusal(ws_server: Any, stream_client: Any) -> None:
    async with ws_server(lambda ws: None, refuse(401, {"message": "invalid API key"})) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        with pytest.raises(AuthenticationError):
            await within(stream.opened())
        assert stream.state == "closed"
        with pytest.raises(AuthenticationError):
            await within(stream.opened())
        await stream.close()


async def test_the_key_never_shows_in_an_upgrade_error_under_query_auth(
    ws_server: Any, stream_client: Any
) -> None:
    body = {
        "message": "bad request for /api/v2/ws/markets?key=test-key-123",
        "echo": "test-key-123",
    }
    async with ws_server(
        lambda ws: None, refuse(400, body, (("X-Echo", "café ?key=test-key-123"),))
    ) as port:
        client = stream_client(port, auth="query")
        stream = client.stream.markets()
        with pytest.raises(BadRequestError) as raised:
            await within(stream.opened())
        await stream.close()
    error = raised.value
    assert "test-key-123" not in str(error)
    assert "test-key-123" not in repr(error.body)
    assert error.headers["X-Echo"] == "café ?key=[redacted]"


@pytest.mark.parametrize("text", ["plain", "holds test-key-123"])
async def test_an_internal_error_ends_the_stream_and_hides_the_key(
    stream_client: Any, text: str
) -> None:
    defect = RuntimeError(text)
    stream = stream_client(1).stream.markets()
    stream._session = AsyncMock(side_effect=defect)
    with pytest.raises(TheRundownError, match="The stream stopped on an internal error") as raised:
        await within(stream.opened())
    assert "test-key-123" not in str(raised.value)
    assert raised.value.__cause__ is (defect if text == "plain" else None)


async def test_a_server_error_at_the_upgrade_is_retried(ws_server: Any, stream_client: Any) -> None:
    attempts = {"n": 0}
    reject = refuse(503, {"message": "busy"}, (("X-Note", "café"),))

    def flaky(connection: Any, request: Any) -> Any:
        attempts["n"] += 1
        if attempts["n"] < 3:
            return reject(connection, request)
        return None

    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler, flaky) as port:
        client = stream_client(port)
        async with client.stream.markets(reconnect=FAST) as stream:
            (message,) = await take(stream, 1)
    assert message.data.id == 1
    assert attempts["n"] == 3


async def test_a_daily_limit_at_the_upgrade_ends_the_stream_even_after_it_opened(
    ws_server: Any, stream_client: Any
) -> None:
    attempts = {"n": 0}
    limited = refuse(429, {"error": "Daily data point limit reached"}, (("Retry-After", "0"),))

    def gate(connection: Any, request: Any) -> Any:
        attempts["n"] += 1
        return None if attempts["n"] == 1 else limited(connection, request)

    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.close(1001, "server_shutdown:retry_with_backoff")

    async with ws_server(handler, gate) as port:
        client = stream_client(port)
        stream = client.stream.markets(reconnect=FAST)
        await take(stream, 1)
        with pytest.raises(RateLimitError) as raised:
            await within(stream.__anext__())
        await stream.close()
    assert raised.value.limit_type == "daily"
    assert attempts["n"] == 2


async def test_a_rate_limit_at_the_upgrade_after_opening_waits_and_retries(
    ws_server: Any, stream_client: Any
) -> None:
    attempts = {"n": 0}
    limited = refuse(429, {"error": "Rate limit exceeded"}, (("Retry-After", "0"),))

    def gate(connection: Any, request: Any) -> Any:
        attempts["n"] += 1
        return limited(connection, request) if attempts["n"] == 2 else None

    async def handler(ws: Any) -> None:
        await ws.send(price(attempts["n"]))
        if attempts["n"] == 1:
            await ws.close(1001, "server_shutdown:retry_with_backoff")
        else:
            await ws.wait_closed()

    async with ws_server(handler, gate) as port:
        client = stream_client(port)
        async with client.stream.markets(reconnect=FAST) as stream:
            first, second = await take(stream, 2)
    assert first.data.id == 1
    assert second.data.id == 3
    assert attempts["n"] == 3


async def test_a_long_retry_after_at_the_upgrade_ends_the_stream(
    ws_server: Any, stream_client: Any
) -> None:
    attempts = {"n": 0}
    limited = refuse(503, {"message": "busy"}, (("Retry-After", "500"),))

    def gate(connection: Any, request: Any) -> Any:
        attempts["n"] += 1
        return limited(connection, request)

    async with ws_server(lambda ws: None, gate) as port:
        client = stream_client(port)
        stream = client.stream.markets(reconnect=FAST)
        with pytest.raises(Exception) as raised:
            await within(stream.opened())
        await stream.close()
    assert raised.value.status == 503  # type: ignore[attr-defined]
    assert attempts["n"] == 1


# ---- buffering -----------------------------------------------------------------------------------------------


async def test_buffer_overflow_is_raised_after_the_buffered_messages(
    ws_server: Any, stream_client: Any
) -> None:
    stop = asyncio.Event()

    async def handler(ws: Any) -> None:
        for n in range(20):
            await ws.send(price(n))
        await stop.wait()
        ws.transport.abort()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets(max_buffered_messages=5)
        await within(stream.opened())
        await until(lambda: stream.state == "closed")
        got: List[int] = []
        with pytest.raises(StreamBufferOverflowError) as raised:
            async for message in stream:
                got.append(message.data.id)
        await stream.close()
        stop.set()
    assert got == [0, 1, 2, 3, 4]
    assert raised.value.limit == 5
    assert "5" in str(raised.value)


async def test_close_after_a_buffer_overflow_releases_the_connection(
    ws_server: Any, stream_client: Any
) -> None:
    leaked: List[bool] = []

    async def handler(ws: Any) -> None:
        for n in range(20):
            await ws.send(price(n))
        try:
            await asyncio.wait_for(ws.wait_closed(), 1.0)
            leaked.append(False)
        except asyncio.TimeoutError:
            leaked.append(True)
            ws.transport.abort()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets(max_buffered_messages=5)
        await within(stream.opened())
        await until(lambda: stream.state == "closed")
        await stream.close()
        await until(lambda: leaked, 5)
    assert leaked == [False]


# ---- opened(), state, close() --------------------------------------------------------------------------------


async def test_opened_resolves_and_state_follows_the_connection(
    ws_server: Any, stream_client: Any
) -> None:
    release = asyncio.Event()

    async def handler(ws: Any) -> None:
        if not release.is_set():
            await ws.send(price(1))
            await release.wait()
            await ws.close(1013, "try_again_later")
        else:
            await ws.send(price(2))
            await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        slow = ReconnectOptions(initial_delay=0.2, max_delay=0.2)
        stream = client.stream.markets(reconnect=slow)
        assert stream.state == "connecting"
        await within(stream.opened())
        assert stream.state == "open"
        await within(stream.opened())  # a second wait returns at once
        await take(stream, 1)
        release.set()
        await until(lambda: stream.state == "reconnecting")
        await until(lambda: stream.state == "open")
        (second,) = await take(stream, 1)
        assert second.data.id == 2
        await stream.close()
        assert stream.state == "closed"


async def test_opened_after_close_raises(ws_server: Any, stream_client: Any) -> None:
    async with ws_server(lambda ws: None) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        await stream.close()
        with pytest.raises(StreamClosedError, match="closed"):
            await within(stream.opened())


async def test_close_before_use_makes_the_loop_end_at_once(
    ws_server: Any, stream_client: Any
) -> None:
    connections: List[int] = []

    async def handler(ws: Any) -> None:
        connections.append(1)
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        await stream.close()
        assert stream.state == "closed"
        assert [message async for message in stream] == []
    assert connections == []


async def test_close_is_idempotent_and_ends_a_running_loop(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        got: List[Any] = []

        async def reader() -> None:
            async for message in stream:
                got.append(message)

        task = asyncio.ensure_future(reader())
        await until(lambda: len(got) == 1)
        await stream.close()
        await within(task)
        await stream.close()
        await stream.close()
    assert task.done() and task.exception() is None
    assert stream.state == "closed"
    assert len(got) == 1


async def test_leaving_the_async_with_block_closes_the_stream(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.markets() as stream:
            assert stream.state == "open"
        assert stream.state == "closed"
        assert [message async for message in stream] == []


async def test_close_drops_unread_messages(ws_server: Any, stream_client: Any) -> None:
    async def handler(ws: Any) -> None:
        for n in range(5):
            await ws.send(price(n))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.markets()
        await within(stream.opened())
        await asyncio.sleep(0.1)
        await stream.close()
        assert [message async for message in stream] == []


# ---- callbacks -----------------------------------------------------------------------------------------------------


async def test_async_callbacks_are_awaited_in_stream_order(
    ws_server: Any, stream_client: Any
) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.send(price(2))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        log: List[Any] = []

        async def on_open(info: Any) -> None:
            await asyncio.sleep(0.01)
            log.append(("open", info.reconnected))

        stream = client.stream.markets(on_open=on_open)
        async with stream:
            async for message in stream:
                log.append(("msg", message.data.id))
                if message.data.id == 2:
                    break
    assert log == [("open", False), ("msg", 1), ("msg", 2)]


async def test_callbacks_run_in_the_reading_task(ws_server: Any, stream_client: Any) -> None:
    async def handler(ws: Any) -> None:
        await ws.send(price(1))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        tasks: List[Any] = []
        stream = client.stream.markets(on_open=lambda info: tasks.append(asyncio.current_task()))
        async with stream:
            # Iterating directly, not through wait_for, keeps this in the test's own task on
            # every Python version.
            async for _ in stream:
                break
    assert tasks == [asyncio.current_task()]


@pytest.mark.parametrize("is_async", [False, True])
async def test_a_callback_that_raises_does_not_break_the_stream(
    ws_server: Any, stream_client: Any, is_async: bool
) -> None:
    calls: List[str] = []

    def failing_sync(info: Any) -> None:
        calls.append("sync")
        raise RuntimeError("boom")

    async def failing_async(info: Any) -> None:
        calls.append("async")
        raise RuntimeError("boom")

    callback = failing_async if is_async else failing_sync
    count = {"n": 0}

    async def handler2(ws: Any) -> None:
        count["n"] += 1
        await ws.send(price(count["n"]))
        if count["n"] == 1:
            await ws.close(1001, "server_shutdown:retry_with_backoff")
        else:
            await ws.wait_closed()

    async with ws_server(handler2) as port:
        client = stream_client(port)
        async with client.stream.markets(
            reconnect=FAST, on_open=callback, on_close=callback
        ) as stream:
            first, second = await take(stream, 2)
    assert (first.data.id, second.data.id) == (1, 2)
    assert len(calls) >= 3


# ---- the multiplexed stream: subscribe wire shapes ------------------------------------------------------------------


async def test_subscribe_wire_shape_with_several_parameter_kinds(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            sub = await within(
                stream.subscribe(
                    "markets",
                    sport_ids=[4, 6],
                    market_ids=(1, 2),
                    date=dt.date(2026, 12, 6),
                    offset=300,
                    snapshot=True,
                    main_line=True,
                    include_live=False,
                    affiliate_ids={19},
                    participant_type="TYPE_TEAM",
                    limit=5,
                    event_status=None,
                )
            )
            assert isinstance(sub, AsyncSubscription)
            assert (sub.id, sub.channel) == ("markets-1", "markets")
            assert stream.subscription_ids == ["markets-1"]
    (action,) = actions(received, 1, "subscribe")
    assert action == {
        "action": "subscribe",
        "id": "markets-1",
        "channel": "markets",
        "params": {
            "sport_ids": [4, 6],
            "market_ids": [1, 2],
            "date": "2026-12-06",
            "offset": "300",
            "snapshot": True,
            "main_line": True,
            "include_live": False,
            "affiliate_ids": [19],
            "participant_type": "TYPE_TEAM",
            "limit": 5,
        },
    }


async def test_subscribe_with_no_parameters_sends_an_empty_object(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await within(stream.subscribe("live"))
    assert actions(received, 1, "subscribe")[0]["params"] == {}


async def test_date_values_in_subscribe_params(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("scores", id="a", date="2026-12-06")
            tz = dt.timezone(dt.timedelta(hours=-5))
            await stream.subscribe(
                "scores", id="b", date=dt.datetime(2026, 12, 6, 23, 30, tzinfo=tz)
            )
            await stream.subscribe(
                "scores", id="c", date=dt.datetime(2026, 12, 6, 23, 30), offset="-300"
            )
    dates = {a["id"]: a["params"] for a in actions(received, 1, "subscribe")}
    assert dates["a"] == {"date": "2026-12-06"}
    assert dates["b"] == {"date": "2026-12-07"}
    assert dates["c"] == {"date": "2026-12-06", "offset": "-300"}


async def test_auto_ids_are_unique_and_skip_taken_names(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            first = await stream.subscribe("markets")
            taken = await stream.subscribe("scores", id="scores-3")
            second = await stream.subscribe("scores")
            third = await stream.subscribe("scores")
    ids = [first.id, taken.id, second.id, third.id]
    assert ids[0] == "markets-1"
    assert len(set(ids)) == 4
    assert second.id != "scores-3" and third.id != "scores-3"
    assert [a["id"] for a in actions(received, 1, "subscribe")] == ids


async def test_duplicate_id_is_refused_locally(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("markets", id="dup")
            with pytest.raises(StreamActionError) as raised:
                await stream.subscribe("scores", id="dup")
            assert stream.subscription_ids == ["dup"]
    assert raised.value.code == "duplicate_id"
    assert raised.value.id == "dup"
    assert len(actions(received, 1, "subscribe")) == 1


async def test_invalid_channel_id_and_parameters_send_nothing(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            with pytest.raises(InvalidArgumentError, match="channel"):
                await stream.subscribe("weather")  # type: ignore[arg-type]
            with pytest.raises(InvalidArgumentError, match="id"):
                await stream.subscribe("markets", id="")
            with pytest.raises(InvalidArgumentError, match="id"):
                await stream.subscribe("markets", id=5)  # type: ignore[arg-type]
            with pytest.raises(InvalidArgumentError, match="bogus"):
                await stream.subscribe("markets", bogus=1)  # type: ignore[arg-type]
            with pytest.raises(InvalidArgumentError, match="must be a list"):
                await stream.subscribe("markets", sport_ids="4")  # type: ignore[arg-type]
            with pytest.raises(InvalidArgumentError, match="resume"):
                await stream.subscribe("plays", resume={"nope": {}})  # type: ignore[arg-type]
            assert stream.subscription_ids == []
        await asyncio.sleep(0.02)
    assert actions(received, 1, "subscribe") == []


async def test_a_refused_subscribe_raises_and_is_forgotten(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, refuse_channels=("futures",))) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            with pytest.raises(StreamActionError) as raised:
                await stream.subscribe("futures", id="f1", sport_ids=[2])
            assert stream.subscription_ids == []
            await stream.subscribe("markets", id="f1")  # the id is free again
    assert raised.value.code == "forbidden"
    assert raised.value.id == "f1"
    assert "plan does not include futures" in str(raised.value)


async def test_subscribe_ack_timeout(
    ws_server: Any, stream_client: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    import therundown.stream._streams as streams_module

    monkeypatch.setattr(streams_module, "ACK_TIMEOUT", 0.1)
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, never_ack=True)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            with pytest.raises(StreamActionError, match="did not answer") as raised:
                await stream.subscribe("markets", id="slow")
            assert stream.subscription_ids == []
            await until(lambda: len(actions(received, 1, "unsubscribe")) == 1)
    assert raised.value.code is None
    assert raised.value.id == "slow"
    assert actions(received, 1, "unsubscribe")[0] == {"action": "unsubscribe", "id": "slow"}


async def test_unsubscribe_wire_shape_and_removal(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            sub = await stream.subscribe("markets", id="m1")
            await stream.subscribe("scores", id="s1")
            await sub.unsubscribe()
            assert stream.subscription_ids == ["s1"]
            await stream.unsubscribe("never-existed")
            await stream.unsubscribe("m1")
            await until(lambda: len(actions(received, 1, "unsubscribe")) >= 1)
            await asyncio.sleep(0.02)
    assert actions(received, 1, "unsubscribe") == [{"action": "unsubscribe", "id": "m1"}]


async def test_snapshot_resync_and_usage_wire_shapes(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            sub = await stream.subscribe("markets", id="m1", sport_ids=[4])
            await stream.snapshot("m1", event_ids=["e1", "e2"])
            await stream.snapshot("m1")
            await stream.resync("m1")
            await stream.resync("m1", date="2026-12-06", offset=60)
            await sub.snapshot(limit=3)
            await sub.resync()
            await stream.request_usage()
            await until(lambda: len(received) >= 8)
    sent = [action for _, action in received][1:]
    assert sent == [
        {"action": "snapshot", "id": "m1", "params": {"event_ids": ["e1", "e2"]}},
        {"action": "snapshot", "id": "m1"},
        {"action": "resync", "id": "m1"},
        {"action": "resync", "id": "m1", "params": {"date": "2026-12-06", "offset": "60"}},
        {"action": "snapshot", "id": "m1", "params": {"limit": 3}},
        {"action": "resync", "id": "m1"},
        {"action": "usage"},
    ]


async def test_actions_on_an_unknown_subscription_raise_not_found(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            for call in (stream.snapshot("ghost"), stream.resync("ghost", date="2026-12-06")):
                with pytest.raises(StreamActionError) as raised:
                    await call
                assert raised.value.code == "not_found"
                assert raised.value.id == "ghost"
            await asyncio.sleep(0.02)
    assert received == []


async def test_actions_with_bad_parameters_raise_invalid_argument(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("markets", id="m1")
            with pytest.raises(InvalidArgumentError):
                await stream.snapshot("m1", bogus=1)  # type: ignore[arg-type]
            with pytest.raises(InvalidArgumentError):
                await stream.resync("m1", event_ids="e1")  # type: ignore[arg-type]
            await asyncio.sleep(0.02)
    assert len(received) == 1


async def test_request_usage_needs_a_connection(stream_client: Any) -> None:
    client = stream_client(1)
    stream = client.stream.multiplexed()
    with pytest.raises(StreamActionError, match="not connected"):
        await stream.request_usage()
    await stream.close()


async def test_subscribe_on_a_closed_stream_raises(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        stream = client.stream.multiplexed()
        await stream.close()
        with pytest.raises((StreamActionError, StreamClosedError)):
            await stream.subscribe("markets")
    assert received == []


async def test_subscription_repr(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            sub = await stream.subscribe("plays", id="p9")
    assert repr(sub) == "AsyncSubscription(id='p9', channel='plays')"


async def test_every_channel_can_be_subscribed(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            for channel in ("markets", "scores", "plays", "stats", "live", "futures"):
                sub = await stream.subscribe(channel)  # type: ignore[arg-type]
                assert sub.channel == channel
    assert [a["channel"] for a in actions(received, 1, "subscribe")] == [
        "markets",
        "scores",
        "plays",
        "stats",
        "live",
        "futures",
    ]


# ---- the multiplexed stream: frames ----------------------------------------------------------------------------------


async def test_multiplexed_connects_to_the_right_path(ws_server: Any, stream_client: Any) -> None:
    paths: List[str] = []

    async def handler(ws: Any) -> None:
        paths.append(ws.request.path)
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(usage_frames=15):
            pass
    assert urlsplit(paths[0]).path == "/api/v2/ws"
    assert query_of(paths[0]) == {"usage_frames": "15"}


async def test_snapshot_frames_arrive_typed(ws_server: Any, stream_client: Any) -> None:
    frames = [
        {
            "type": "snapshot",
            "id": "m1",
            "snapshot_type": "events",
            "channel": "markets",
            "sequence": 2,
            "delta_last_id": "d1",
            "scope": {"sport_ids": [4]},
            "data": {"events": [{"event_id": "e1"}]},
        },
        {
            "type": "snapshot",
            "id": "p1",
            "snapshot_type": "plays",
            "channel": "plays",
            "cursor": {"count": 2, "oldest_sequence": 1, "newest_sequence": 2},
            "data": {"event_id": "e1", "plays": [{"play_id": 1, "sequence": 1}]},
        },
        {
            "type": "snapshot",
            "id": "f1",
            "snapshot_type": "futures",
            "channel": "futures",
            "data": {"events": [{"event_id": "f-event"}], "meta": {"next_cursor": "c"}},
        },
        {"type": "snapshot", "id": "x", "snapshot_type": "mystery", "data": {}},
        {
            "type": "snapshot_complete",
            "id": "m1",
            "sequence": 3,
            "channel": "markets",
            "delta_last_id": "d2",
        },
        {"type": "snapshot_error", "id": "m1", "code": "snapshot_rate_limited", "message": "slow"},
        {"type": "resync_ack", "id": "m1", "message": "done"},
        {"type": "unsubscribed", "id": "zz", "message": "bye"},
        {"type": "resume_complete", "id": "p1", "cursors": {"e1": 4}},
        {"type": "error", "id": "m1", "code": "oops", "message": "bad"},
        {"type": "usage", "data": {"used": 1}},
        {"type": "heartbeat", "data": {"now": "n"}},
        {"type": "something_else", "a": 1},
    ]

    async def handler(ws: Any) -> None:
        for frame in frames:
            await ws.send(json.dumps(frame))
        await ws.wait_closed()

    async with ws_server(handler) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(include_heartbeats=True) as stream:
            got = await take(stream, len(frames))
    (
        events,
        plays,
        futures,
        mystery,
        complete,
        snap_error,
        resync,
        unsub,
        resume,
        error,
        usage,
        beat,
        other,
    ) = got
    assert isinstance(events, EventsSnapshotFrame)
    assert events.snapshot_type == "events"
    assert events.id == "m1" and events.channel == "markets" and events.sequence == 2
    assert events.delta_last_id == "d1" and events.scope == {"sport_ids": [4]}
    assert events.data.events is not None and events.data.events[0].event_id == "e1"
    assert isinstance(plays, PlaysSnapshotFrame)
    assert plays.cursor is not None and (plays.cursor.count, plays.cursor.newest_sequence) == (2, 2)
    assert plays.data.plays is not None and plays.data.plays[0].play_id == 1
    assert isinstance(futures, FuturesSnapshotFrame)
    assert futures.data.events is not None and futures.data.events[0].event_id == "f-event"
    assert isinstance(mystery, UnknownFrame) and mystery.type == "snapshot"
    assert mystery.snapshot_type == "mystery"  # type: ignore[attr-defined]
    assert isinstance(complete, SnapshotCompleteFrame)
    assert (complete.id, complete.sequence, complete.delta_last_id) == ("m1", 3, "d2")
    assert isinstance(snap_error, SnapshotErrorFrame)
    assert (snap_error.code, snap_error.message) == ("snapshot_rate_limited", "slow")
    assert isinstance(resync, ResyncAckFrame) and resync.message == "done"
    assert isinstance(unsub, UnsubscribedFrame) and unsub.id == "zz"
    assert isinstance(resume, ResumeCompleteFrame) and resume.cursors == {"e1": 4}
    assert isinstance(error, StreamErrorFrame) and error.code == "oops" and error.id == "m1"
    assert isinstance(usage, UsageMessage) and usage.data.used == 1
    assert isinstance(beat, HeartbeatMessage)
    assert isinstance(other, UnknownFrame) and other.type == "something_else"


async def test_subscribed_frame_is_delivered(ws_server: Any, stream_client: Any) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("markets", id="m1")
            (frame,) = await take(stream, 1)
    assert isinstance(frame, SubscribedFrame)
    assert (frame.id, frame.sequence, frame.message) == ("m1", 1, "ok")


async def test_delta_kinds_map_to_their_classes(ws_server: Any, stream_client: Any) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        sub = action["id"]
        await ws.send(delta(sub, "market_price", {"id": 1, "price": "-105"}, 1, delta_last_id="d1"))
        await ws.send(delta(sub, "score", {"event_id": "e1", "score_away": 3}, 2))
        await ws.send(delta(sub, "play", {"event_id": "e1", "play_id": 8, "sequence": 8}, 3))
        await ws.send(delta(sub, "game_stats", {"event_id": "e1", "complete": True}, 4))
        await ws.send(delta(sub, "mystery_kind", {"x": 1}, 5))
        await ws.send(delta(sub, "market_price", {"id": 2}, 6, delta_last_id="d2"))

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("live", id="l1")
            frames = await take(stream, 7)
            last_delta_id = stream.last_delta_id
    assert isinstance(frames[0], SubscribedFrame)
    price_delta, score, play, stats, mystery, price_two = frames[1:]
    assert isinstance(price_delta, MarketPriceDelta)
    assert price_delta.kind == "market_price" and price_delta.type == "delta"
    assert price_delta.data.data.price == "-105"
    assert price_delta.sub_sequence == 1 and price_delta.delta_last_id == "d1"
    assert (
        isinstance(score, ScoreDelta) and score.kind == "score" and score.data.data.score_away == 3
    )
    assert isinstance(play, PlayDelta) and play.kind == "play" and play.data.data.play_id == 8
    assert isinstance(stats, GameStatsDelta) and stats.kind == "game_stats"
    assert stats.data.data.complete is True
    assert isinstance(mystery, UnknownFrame) and mystery.type == "delta"
    assert isinstance(price_two, MarketPriceDelta)
    assert last_delta_id == "d2"


async def test_a_server_side_unsubscribed_frame_removes_the_subscription(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if action["id"] == "gone":
            await ws.send(
                json.dumps({"type": "unsubscribed", "id": "gone", "message": "snapshot failed"})
            )

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("markets", id="keep")
            await stream.subscribe("markets", id="gone")
            frames = await take(stream, 3)
            assert any(isinstance(f, UnsubscribedFrame) for f in frames)
            assert stream.subscription_ids == ["keep"]
            with pytest.raises(StreamActionError) as raised:
                await stream.snapshot("gone")
            assert raised.value.code == "not_found"


async def test_gap_callback_and_last_delta_id(ws_server: Any, stream_client: Any) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        for sub_sequence in (1, 2, 4, 5, 9):
            await ws.send(
                delta(
                    action["id"],
                    "score",
                    {"event_id": "e"},
                    sub_sequence,
                    delta_last_id=f"d{sub_sequence}",
                )
            )

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        gaps: List[Any] = []

        async def on_gap(gap: Any) -> None:
            gaps.append(gap)

        async with client.stream.multiplexed(on_gap=on_gap) as stream:
            await stream.subscribe("scores", id="s1")
            await take(stream, 6)
            await until(lambda: len(gaps) == 2)
            assert stream.last_delta_id == "d9"
    assert [(g.id, g.expected, g.received) for g in gaps] == [("s1", 3, 4), ("s1", 6, 9)]


async def test_a_gap_is_tracked_per_subscription(ws_server: Any, stream_client: Any) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        sub = action["id"]
        await ws.send(delta(sub, "score", {"event_id": "e"}, 1))
        await ws.send(delta(sub, "score", {"event_id": "e"}, 2))

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        gaps: List[Any] = []
        async with client.stream.multiplexed(on_gap=gaps.append) as stream:
            await stream.subscribe("scores", id="a")
            await stream.subscribe("scores", id="b")
            await take(stream, 6)
            await asyncio.sleep(0.02)
    assert gaps == []


# ---- reconnect and resubscribe ----------------------------------------------------------------------------------------


async def test_every_subscription_is_resubscribed_after_a_reconnect(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if number == 1 and action["id"] == "second":
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe(
                "markets", id="first", sport_ids=[4], snapshot=True, date="2026-12-06"
            )
            await stream.subscribe("scores", id="second", event_ids=["e1"])
            await until(lambda: len(actions(received, 2, "subscribe")) == 2)
            assert stream.subscription_ids == ["first", "second"]
    first_connection = {a["id"]: a for a in actions(received, 1, "subscribe")}
    second_connection = {a["id"]: a for a in actions(received, 2, "subscribe")}
    assert second_connection == first_connection
    assert second_connection["first"]["params"] == {
        "sport_ids": [4],
        "snapshot": True,
        "date": "2026-12-06",
    }


async def test_plays_by_sport_resubscribes_with_its_original_parameters(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if number == 1:
            await ws.send(delta("p1", "play", {"event_id": "e1", "sequence": 5, "play_id": 5}, 1))
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe("plays", id="p1", sport_ids=[4], snapshot=True, limit=10)
            await until(lambda: len(actions(received, 2, "subscribe")) == 1)
    expected = {"sport_ids": [4], "snapshot": True, "limit": 10}
    assert actions(received, 1, "subscribe")[0]["params"] == expected
    assert actions(received, 2, "subscribe")[0]["params"] == expected


async def test_plays_by_event_resumes_from_the_last_play(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if number == 1:
            for sub_sequence, (event, sequence) in enumerate(
                [("e1", 3), ("e1", 7), ("e2", 2), ("e1", 6)], 1
            ):
                await ws.send(
                    delta(
                        "p1",
                        "play",
                        {"event_id": event, "sequence": sequence, "play_id": sequence},
                        sub_sequence,
                    )
                )
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe(
                "plays", id="p1", event_ids=["e1", "e2"], snapshot=True, before_sequence=50, limit=5
            )
            await until(lambda: len(actions(received, 2, "subscribe")) == 1)
    first = actions(received, 1, "subscribe")[0]["params"]
    again = actions(received, 2, "subscribe")[0]["params"]
    assert first == {"event_ids": ["e1", "e2"], "snapshot": True, "before_sequence": 50, "limit": 5}
    assert again == {"event_ids": ["e1", "e2"], "limit": 5, "resume": {"plays": {"e1": 7, "e2": 2}}}


async def test_plays_resume_needs_a_position_for_every_event(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if number == 1:
            await ws.send(delta("p1", "play", {"event_id": "e1", "sequence": 4, "play_id": 4}, 1))
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe("plays", id="p1", event_ids=["e1", "e2"], snapshot=True)
            await until(lambda: len(actions(received, 2, "subscribe")) == 1)
    assert actions(received, 2, "subscribe")[0]["params"] == {
        "event_ids": ["e1", "e2"],
        "snapshot": True,
    }


async def test_resume_complete_cursors_are_used_in_the_next_resume(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        if number == 1:
            await ws.send(
                json.dumps({"type": "resume_complete", "id": "p1", "cursors": {"e1": 9, "e2": 4}})
            )
            # A lower cursor and a lower play must not move a position backwards.
            await ws.send(
                json.dumps({"type": "resume_complete", "id": "p1", "cursors": {"e1": 2, "e2": 6}})
            )
            await ws.send(delta("p1", "play", {"event_id": "e1", "sequence": 5, "play_id": 5}, 1))
            await ws.close(1001, "server_shutdown:retry_with_backoff")
        elif number == 2:
            await ws.send(
                json.dumps({"type": "resume_complete", "id": "p1", "cursors": {"e1": 12}})
            )
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe("plays", id="p1", event_ids=["e1", "e2"])
            await until(lambda: len(actions(received, 3, "subscribe")) == 1)
    assert actions(received, 2, "subscribe")[0]["params"]["resume"] == {"plays": {"e1": 9, "e2": 6}}
    assert actions(received, 3, "subscribe")[0]["params"]["resume"] == {
        "plays": {"e1": 12, "e2": 6}
    }


async def test_a_resume_param_given_by_the_caller_is_sent_as_is(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received)) as port:
        client = stream_client(port)
        async with client.stream.multiplexed() as stream:
            await stream.subscribe("plays", id="p1", event_ids=["e1"], resume={"plays": {"e1": 3}})
    assert actions(received, 1, "subscribe")[0]["params"] == {
        "event_ids": ["e1"],
        "resume": {"plays": {"e1": 3}},
    }


async def test_unsubscribed_subscriptions_are_not_resubscribed(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_unsubscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"unsubscribe": after_unsubscribe})) as port:
        client = stream_client(port)
        async with client.stream.multiplexed(reconnect=FAST) as stream:
            await stream.subscribe("markets", id="a")
            await stream.subscribe("scores", id="b")
            await stream.unsubscribe("a")
            await until(lambda: len(actions(received, 2, "subscribe")) == 1)
            await asyncio.sleep(0.05)
    assert [a["id"] for a in actions(received, 2, "subscribe")] == ["b"]


async def test_the_sub_sequence_restarts_after_a_resubscribe(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        await ws.send(delta("s1", "score", {"event_id": "e"}, 1))
        await ws.send(delta("s1", "score", {"event_id": "e"}, 2))
        if number == 1:
            await ws.close(1001, "server_shutdown:retry_with_backoff")

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        gaps: List[Any] = []
        async with client.stream.multiplexed(reconnect=FAST, on_gap=gaps.append) as stream:
            await stream.subscribe("scores", id="s1")
            await until(lambda: len(actions(received, 2, "subscribe")) == 1)
            await take(stream, 6)
            await asyncio.sleep(0.02)
    assert gaps == []


async def test_multiplexed_callbacks_arrive_in_stream_order(
    ws_server: Any, stream_client: Any
) -> None:
    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        await ws.send(delta("s1", "score", {"event_id": "e"}, 1))
        await ws.send(delta("s1", "score", {"event_id": "e"}, 3))
        await ws.send(delta("s1", "score", {"event_id": "e"}, 4))

    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, after={"subscribe": after_subscribe})) as port:
        client = stream_client(port)
        log: List[Any] = []
        async with client.stream.multiplexed(
            on_gap=lambda gap: log.append(("gap", gap.received))
        ) as stream:
            await stream.subscribe("scores", id="s1")
            async for frame in stream:
                if isinstance(frame, ScoreDelta):
                    log.append(("score", frame.sub_sequence))
                    if frame.sub_sequence == 4:
                        break
    assert log == [("score", 1), ("gap", 3), ("score", 3), ("score", 4)]


async def test_closing_the_stream_fails_a_subscribe_that_is_waiting(
    ws_server: Any, stream_client: Any
) -> None:
    received: List[Tuple[int, Dict[str, Any]]] = []
    async with ws_server(mux_handler(received, never_ack=True)) as port:
        client = stream_client(port)
        stream = client.stream.multiplexed()
        await within(stream.opened())
        pending = asyncio.ensure_future(stream.subscribe("markets", id="m1"))
        await until(lambda: len(received) == 1)
        await stream.close()
        with pytest.raises(StreamActionError):
            await within(pending)
        assert stream.subscription_ids == []


async def test_a_terminal_error_fails_a_waiting_subscribe_with_that_error(
    ws_server: Any, stream_client: Any
) -> None:
    async def connect(number: int, ws: Any) -> None:
        pass

    async def after_subscribe(number: int, ws: Any, action: Dict[str, Any]) -> None:
        await ws.close(1000, "quota_exceeded:do_not_reconnect_until_reset")

    received: List[Tuple[int, Dict[str, Any]]] = []
    handler = mux_handler(
        received, never_ack=True, after={"subscribe": after_subscribe}, connect=connect
    )
    async with ws_server(handler) as port:
        client = stream_client(port)
        stream = client.stream.multiplexed()
        await within(stream.opened())
        with pytest.raises(StreamClosedError) as raised:
            await within(stream.subscribe("markets", id="m1"))
        await stream.close()
    assert "do_not_reconnect" in raised.value.reason
