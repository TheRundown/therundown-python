"""What the streams make of a frame. `stream_frames.json` holds frames of every kind, captured from
the live API."""

import json
from pathlib import Path

import pytest
from pydantic import BaseModel

from conftest import HEARTBEAT, KEY, dump
from therundown import AsyncTheRundown, stream

CAPTURED = json.loads((Path(__file__).parent / "stream_frames.json").read_text(encoding="utf-8"))
# The type that a frame of each kind becomes.
TYPES = {
    "subscribed": stream.SubscribedFrame,
    "unsubscribed": stream.UnsubscribedFrame,
    "snapshot.events": stream.EventsSnapshotFrame,
    "snapshot.plays": stream.PlaysSnapshotFrame,
    "snapshot.futures": stream.FuturesSnapshotFrame,
    "snapshot_complete": stream.SnapshotCompleteFrame,
    "snapshot_error": stream.SnapshotErrorFrame,
    "resync_ack": stream.ResyncAckFrame,
    "resume_complete": stream.ResumeCompleteFrame,
    "error": stream.StreamErrorFrame,
    "delta.market_price": stream.MarketPriceDelta,
    "delta.score": stream.ScoreDelta,
    "delta.play": stream.PlayDelta,
    "delta.game_stats": stream.GameStatsDelta,
    "usage": stream.UsageMessage,
    "heartbeat": stream.HeartbeatMessage,
    "market_price": stream.MarketPriceMessage,
    "score": stream.ScoreMessage,
    "v1_line": stream.V1LineMessage,
}
CLIENT = AsyncTheRundown(KEY)


def messages(name, frame, **options):
    """What a stream delivers for one frame."""
    opened = getattr(CLIENT.stream, name)(**options)
    opened._on_raw(json.dumps(frame))
    return [message for _, message, _ in opened._buffer]


def unknown_fields(value, path="$"):
    """Where a message holds a field that its type does not declare."""
    if isinstance(value, BaseModel):
        found = [f"{path}.{name}" for name in value.model_extra or {}]
        for name in value.model_fields_set & set(type(value).model_fields):
            found += unknown_fields(getattr(value, name), f"{path}.{name}")
        return found
    items = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    return [field for item in items for field in unknown_fields(item, f"{path}[]")]


@pytest.mark.parametrize("entry", CAPTURED["frames"], ids=lambda entry: entry["name"])
def test_a_captured_frame_keeps_its_type_and_everything_in_it(entry):
    frame = entry["frame"]
    (message,) = messages(entry["stream"], frame, include_heartbeats=True)
    assert type(message) is TYPES[entry["kind"]]
    assert unknown_fields(message) == []
    # The SDK adds the type where the frame has it in `meta`, and the kind of a delta.
    want = {"type": frame.get("type") or frame["meta"]["type"], **frame}
    if want["type"] == "delta":
        want["kind"] = frame["data"]["meta"]["type"]
    assert dump(message) == want


def test_every_kind_of_frame_was_captured():
    assert {entry["kind"] for entry in CAPTURED["frames"]} == set(TYPES)


@pytest.mark.parametrize(
    "name, frame, type_name, cls",
    [
        ("markets", {"type": "brand_new", "x": {"y": [1]}}, "brand_new", stream.UnknownFrame),
        ("markets", {"meta": {"type": "other"}, "data": {}}, "other", stream.UnknownFrame),
        ("markets", {"type": 5, "meta": "oops"}, "", stream.UnknownFrame),
        ("markets", {"type": "error", "code": "x"}, "error", stream.StreamErrorFrame),
        # A known kind keeps its type, whatever its data is.
        (
            "markets",
            {"meta": {"type": "market_price"}, "data": "oops"},
            "market_price",
            stream.MarketPriceMessage,
        ),
        # On the V1 stream every kind it does not know is a line change.
        ("v1", {"meta": {"type": "brand_new"}, "data": {}}, "brand_new", stream.V1LineMessage),
        ("multiplexed", {"type": "brand_new", "id": "a"}, "brand_new", stream.UnknownFrame),
        (
            "multiplexed",
            {"type": "snapshot", "snapshot_type": "mystery", "data": {}},
            "snapshot",
            stream.UnknownFrame,
        ),
        (
            "multiplexed",
            {"type": "delta", "data": {"meta": {"type": "mystery"}, "data": {}}},
            "delta",
            stream.UnknownFrame,
        ),
        ("multiplexed", {"type": "delta", "data": "oops"}, "delta", stream.UnknownFrame),
    ],
)
def test_frames_that_are_not_understood_are_delivered(name, frame, type_name, cls):
    (message,) = messages(name, frame)
    assert type(message) is cls
    assert message.model_dump(exclude_unset=True, warnings=False) == {**frame, "type": type_name}


@pytest.mark.parametrize("name", ["markets", "v1", "multiplexed"])
def test_heartbeats_are_hidden_unless_asked_for(name):
    assert messages(name, HEARTBEAT) == []
    assert len(messages(name, HEARTBEAT, include_heartbeats=True)) == 1
