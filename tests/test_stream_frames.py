"""Real frames, captured from the live API, read through the streams.

`tests/stream_frames.json` holds frames of every kind the WebSocket endpoints send. Each entry
names its stream and the kind of message it must become. A local server replays them, and the
typed messages must keep every field: nothing may be left over as an unknown extra.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Type

import pytest
from pydantic import BaseModel

from therundown.stream import (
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
    UnsubscribedFrame,
    UsageMessage,
    V1LineMessage,
)

ENTRIES: List[Dict[str, Any]] = json.loads(
    (Path(__file__).parent / "stream_frames.json").read_text(encoding="utf-8")
)["frames"]

MULTIPLEXED: Dict[str, Type[BaseModel]] = {
    "subscribed": SubscribedFrame,
    "unsubscribed": UnsubscribedFrame,
    "snapshot.events": EventsSnapshotFrame,
    "snapshot.plays": PlaysSnapshotFrame,
    "snapshot.futures": FuturesSnapshotFrame,
    "snapshot_complete": SnapshotCompleteFrame,
    "snapshot_error": SnapshotErrorFrame,
    "resync_ack": ResyncAckFrame,
    "resume_complete": ResumeCompleteFrame,
    "error": StreamErrorFrame,
    "delta.market_price": MarketPriceDelta,
    "delta.score": ScoreDelta,
    "delta.play": PlayDelta,
    "delta.game_stats": GameStatsDelta,
    "usage": UsageMessage,
    "heartbeat": HeartbeatMessage,
}
MARKETS: Dict[str, Type[BaseModel]] = {
    "market_price": MarketPriceMessage,
    "usage": UsageMessage,
    "heartbeat": HeartbeatMessage,
}
V1: Dict[str, Type[BaseModel]] = {
    "v1_line": V1LineMessage,
    "score": ScoreMessage,
    "market_price": MarketPriceMessage,
    "usage": UsageMessage,
    "heartbeat": HeartbeatMessage,
}


def entries(stream: str) -> List[Dict[str, Any]]:
    return [entry for entry in ENTRIES if entry["stream"] == stream]


def unknown_fields(value: Any, path: str = "$") -> List[str]:
    """Where a parsed message holds a field its type does not declare."""
    found: List[str] = []
    if isinstance(value, BaseModel):
        found += [f"{path}.{name}" for name in (value.model_extra or {})]
        for name in value.model_fields_set:
            if name in type(value).model_fields:
                found += unknown_fields(getattr(value, name), f"{path}.{name}")
    elif isinstance(value, list):
        for item in value:
            found += unknown_fields(item, f"{path}[]")
    elif isinstance(value, dict):
        for item in value.values():
            found += unknown_fields(item, f"{path}{{}}")
    return found


def delivered(frame: Dict[str, Any]) -> Dict[str, Any]:
    """A frame as the stream delivers it: the same data, plus the fields the SDK adds."""
    expected = json.loads(json.dumps(frame))
    if not isinstance(expected.get("type"), str):
        expected["type"] = expected["meta"]["type"]
    if expected["type"] == "delta":
        expected["kind"] = expected["data"]["meta"]["type"]
    return expected


def replay(frames: List[Dict[str, Any]]) -> Callable[[Any], Any]:
    async def handler(ws: Any) -> None:
        for entry in frames:
            await ws.send(json.dumps(entry["frame"]))
        await ws.wait_closed()

    return handler


async def read(stream: Any, count: int) -> List[Any]:
    messages: List[Any] = []
    async for message in stream:
        messages.append(message)
        if len(messages) == count:
            break
    await stream.close()
    return messages


def check(
    messages: List[Any], frames: List[Dict[str, Any]], kinds: Dict[str, Type[BaseModel]]
) -> None:
    assert len(messages) == len(frames)
    for message, entry in zip(messages, frames):
        name = entry["name"]
        assert type(message) is kinds[entry["kind"]], name
        assert unknown_fields(message) == [], name
        # Nothing is lost or changed on the way through the typed model.
        assert message.model_dump(mode="json", by_alias=True, exclude_unset=True) == delivered(
            entry["frame"]
        ), name


def test_the_file_covers_every_kind_of_frame() -> None:
    for stream, kinds in (("multiplexed", MULTIPLEXED), ("markets", MARKETS), ("v1", V1)):
        seen = {entry["kind"] for entry in entries(stream)}
        assert seen == set(kinds), stream


async def test_the_markets_stream_types_every_frame(ws_server: Any, stream_client: Any) -> None:
    frames = entries("markets")
    async with ws_server(replay(frames)) as port:
        stream = stream_client(port).stream.markets(include_heartbeats=True)
        messages = await read(stream, len(frames))
    check(messages, frames, MARKETS)
    price = next(m for m in messages if isinstance(m, MarketPriceMessage))
    assert isinstance(price.data.event_id, str)
    assert isinstance(price.data.price, str)
    usage = next(m for m in messages if isinstance(m, UsageMessage))
    assert usage.data.remaining == 987500


async def test_heartbeats_stay_hidden_unless_asked_for(ws_server: Any, stream_client: Any) -> None:
    frames = entries("markets")
    visible = [entry for entry in frames if entry["kind"] != "heartbeat"]
    async with ws_server(replay(frames)) as port:
        messages = await read(stream_client(port).stream.markets(), len(visible))
    assert [type(m) for m in messages] == [MARKETS[entry["kind"]] for entry in visible]


async def test_the_multiplexed_stream_types_every_frame(ws_server: Any, stream_client: Any) -> None:
    frames = entries("multiplexed")
    async with ws_server(replay(frames)) as port:
        stream = stream_client(port).stream.multiplexed(include_heartbeats=True)
        messages = await read(stream, len(frames))
    check(messages, frames, MULTIPLEXED)
    transition = next(
        m for m in messages if isinstance(m, ScoreDelta) and m.data.data.transition is not None
    )
    assert transition.data.data.transition is not None
    assert isinstance(transition.data.data.transition.type, str)
    football = next(
        m for m in messages if isinstance(m, PlayDelta) and m.data.data.football is not None
    )
    assert isinstance(football.data.data.description, str)
    events = next(m for m in messages if isinstance(m, EventsSnapshotFrame))
    assert events.data.events and isinstance(events.data.events[0].event_id, str)
    # The newest cursor seen is kept for a later resume.
    cursors = [
        entry["frame"]["delta_last_id"] for entry in frames if entry["frame"].get("delta_last_id")
    ]
    assert stream.last_delta_id == cursors[-1]


async def test_the_v1_stream_types_every_frame(ws_server: Any, stream_client: Any) -> None:
    frames = entries("v1")
    async with ws_server(replay(frames)) as port:
        stream = stream_client(port).stream.v1(include_heartbeats=True)
        messages = await read(stream, len(frames))
    check(messages, frames, V1)
    for message, entry in zip(messages, frames):
        if entry["kind"] == "v1_line":
            assert message.type == entry["frame"]["meta"]["type"]
            assert isinstance(message.data.line_id, int)


@pytest.mark.parametrize("entry", ENTRIES, ids=[entry["name"] for entry in ENTRIES])
def test_each_frame_survives_a_round_trip_through_its_model(entry: Dict[str, Any]) -> None:
    kinds = {"multiplexed": MULTIPLEXED, "markets": MARKETS, "v1": V1}[entry["stream"]]
    frame = delivered(entry["frame"])
    message = kinds[entry["kind"]].model_validate(frame)
    assert unknown_fields(message) == []
    assert message.model_dump(mode="json", by_alias=True, exclude_unset=True) == frame
