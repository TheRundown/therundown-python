"""The messages the WebSocket streams deliver.

Tell them apart with `isinstance` or a `match` statement:

```python
for message in stream:
    if isinstance(message, MarketPriceMessage):
        price = "closed" if message.data.closed_at else message.data.price
        print(message.data.event_id, message.data.line, price)
```

Each one also has a `type` string, which the SDK copies from the frame so that plain
comparisons work too. A frame of a type this version does not know arrives as an
`UnknownFrame`, never as an error.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Mapping, Optional, Type, Union

from pydantic import Field

from .._models import Model
from .._parse import parse_as
from ..models import EventsResponse, FuturesEventsResponse, PlaysResponse
from .payloads import (
    GameStatsUpdate,
    MarketPriceUpdate,
    PlayUpdate,
    ScoreUpdate,
    StreamHeartbeat,
    StreamUsage,
    V1LineUpdate,
)

__all__ = [
    "DeltaFrame",
    "EventsSnapshotFrame",
    "FuturesSnapshotFrame",
    "GameStatsDelta",
    "GameStatsMessage",
    "HeartbeatMessage",
    "MarketPriceDelta",
    "MarketPriceMessage",
    "MarketsStreamMessage",
    "MultiplexedStreamMessage",
    "PlayDelta",
    "PlayMessage",
    "PlaysSnapshotCursor",
    "PlaysSnapshotFrame",
    "ResumeCompleteFrame",
    "ResyncAckFrame",
    "ResyncHintFrame",
    "ResyncHintMessage",
    "ScoreDelta",
    "ScoreMessage",
    "SnapshotCompleteFrame",
    "SnapshotErrorFrame",
    "SnapshotFrame",
    "StreamErrorFrame",
    "StreamMeta",
    "StreamResyncHint",
    "SubscribedFrame",
    "UnknownFrame",
    "UnsubscribedFrame",
    "UsageMessage",
    "V1LineMessage",
    "V1StreamMessage",
]


# --------------------------------------------------------------------------
# Messages in the `{ meta, data }` envelope
# --------------------------------------------------------------------------


class StreamMeta(Model):
    """The `meta` object of a stream message."""

    type: Optional[str] = None
    """What the message carries."""

    version: Optional[str] = None
    """The API version of the payload, such as `v2`. Left out on heartbeat and usage messages."""

    timestamp: Optional[int] = None
    """When the server produced the message, in Unix seconds."""

    timestamp_ms: Optional[int] = None
    """The same in Unix milliseconds. Compare it with your clock to see whether your program
    keeps up. Left out on heartbeat and usage messages."""


class MarketPriceMessage(Model):
    """One price change."""

    type: Literal["market_price"] = "market_price"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: MarketPriceUpdate = Field(default_factory=MarketPriceUpdate)


class ScoreMessage(Model):
    """A score, clock or status change."""

    type: Literal["score"] = "score"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: ScoreUpdate = Field(default_factory=ScoreUpdate)


class PlayMessage(Model):
    """One play."""

    type: Literal["play"] = "play"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: PlayUpdate = Field(default_factory=PlayUpdate)


class GameStatsMessage(Model):
    """Box-score statistics that changed."""

    type: Literal["game_stats"] = "game_stats"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: GameStatsUpdate = Field(default_factory=GameStatsUpdate)


class HeartbeatMessage(Model):
    """The keep-alive the server sends every 15 seconds.

    Delivered when the stream was opened with `include_heartbeats=True`.
    """

    type: Literal["heartbeat"] = "heartbeat"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: StreamHeartbeat = Field(default_factory=StreamHeartbeat)


class UsageMessage(Model):
    """Data point usage for the key. Never billed."""

    type: Literal["usage"] = "usage"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: StreamUsage = Field(default_factory=StreamUsage)


class StreamResyncHint(Model):
    """What a `resync_hint` message on the markets stream says."""

    code: Optional[str] = None
    """A machine-readable code, such as `history_tail_gap`."""

    reason: Optional[str] = None
    """A short reason, such as `queue_overflow`. Only the markets stream sends it."""

    message: Optional[str] = None
    """A description for people."""


class ResyncHintMessage(Model):
    """The server may have missed some price updates. The connection stays open. Load the
    current prices over REST. To get every change, read `markets.delta()` from your
    checkpoint; this stream carries no cursor.
    """

    type: Literal["resync_hint"] = "resync_hint"
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: StreamResyncHint = Field(default_factory=StreamResyncHint)


class V1LineMessage(Model):
    """A legacy V1 line change.

    `type` is the line family, such as `moneyline`, `spread_live` or
    `total_first_half_live`.
    """

    type: str = ""
    meta: StreamMeta = Field(default_factory=StreamMeta)
    data: V1LineUpdate = Field(default_factory=V1LineUpdate)


class StreamErrorFrame(Model):
    """An error the server reports on a stream.

    On the multiplexed stream `id` names the subscription the error is about; an error with
    no `id` concerns the whole connection.
    """

    type: Literal["error"] = "error"

    id: Optional[str] = None
    """The subscription the error is about. Left out for connection-level errors."""

    code: Optional[str] = None
    """A machine-readable code such as `forbidden`, `duplicate_id` or `buffer_overflow`."""

    message: Optional[str] = None
    sequence: Optional[int] = None


class UnknownFrame(Model):
    """A frame of a type this version of the SDK does not know.

    Every field the server sent is kept: read them as attributes or through `model_extra`.
    """

    type: str = ""


# --------------------------------------------------------------------------
# The multiplexed stream
# --------------------------------------------------------------------------


class SubscribedFrame(Model):
    """The server accepted a subscription."""

    type: Literal["subscribed"] = "subscribed"
    id: str = ""
    message: Optional[str] = None
    sequence: Optional[int] = None

    exclude_alternates_affiliate_ids: Optional[List[int]] = None
    """The sportsbook IDs applied for `exclude_alternates_affiliate_ids`, when requested."""


class UnsubscribedFrame(Model):
    """The server removed a subscription, after `unsubscribe()` or a failed first snapshot."""

    type: Literal["unsubscribed"] = "unsubscribed"
    id: str = ""
    message: Optional[str] = None


class _SnapshotBase(Model):
    type: Literal["snapshot"] = "snapshot"

    id: str = ""
    """The subscription the snapshot belongs to."""

    sequence: Optional[int] = None

    channel: Optional[str] = None
    """The subscription's channel."""

    delta_last_id: Optional[str] = None
    """A position in the market delta feed taken before the snapshot was read, the lowest of
    the parts sent so far. A later part can lower it, so take your checkpoint from
    `snapshot_complete`."""

    scope: Optional[Dict[str, Any]] = None
    """The filters the server applied."""


class EventsSnapshotFrame(_SnapshotBase):
    """A snapshot of events with their scores and, on `markets`, their prices."""

    snapshot_type: Literal["events"] = "events"
    data: EventsResponse = Field(default_factory=EventsResponse)


class PlaysSnapshotCursor(Model):
    """How many plays a play snapshot holds and the range of their sequences."""

    count: Optional[int] = None
    oldest_sequence: Optional[int] = None
    newest_sequence: Optional[int] = None


class PlaysSnapshotFrame(_SnapshotBase):
    """A snapshot of the plays of one event."""

    snapshot_type: Literal["plays"] = "plays"
    cursor: Optional[PlaysSnapshotCursor] = None
    data: PlaysResponse = Field(default_factory=PlaysResponse)


class FuturesSnapshotFrame(_SnapshotBase):
    """A snapshot of futures competitions."""

    snapshot_type: Literal["futures"] = "futures"
    data: FuturesEventsResponse = Field(default_factory=FuturesEventsResponse)


SnapshotFrame = Union[EventsSnapshotFrame, PlaysSnapshotFrame, FuturesSnapshotFrame]
"""The current state for a subscription. The class, or `snapshot_type`, tells which shape
`data` has."""


class SnapshotCompleteFrame(Model):
    """Every snapshot frame for a request has been sent. Live updates follow."""

    type: Literal["snapshot_complete"] = "snapshot_complete"
    id: str = ""
    sequence: Optional[int] = None
    channel: Optional[str] = None

    delta_last_id: Optional[str] = None
    """The lowest position in the market delta feed taken before the snapshot was read. Once
    you have applied the whole snapshot, it is a checkpoint for `markets.delta()`."""

    message: Optional[str] = None


class SnapshotErrorFrame(Model):
    """A snapshot could not be produced.

    `code` says why, for example `missing_snapshot_params`, `snapshot_rate_limited` or
    `resync_cooldown`.
    """

    type: Literal["snapshot_error"] = "snapshot_error"
    id: str = ""
    code: Optional[str] = None
    message: Optional[str] = None
    sequence: Optional[int] = None


class ResyncAckFrame(Model):
    """A `resync()` snapshot has been delivered. The live updates continue."""

    type: Literal["resync_ack"] = "resync_ack"
    id: str = ""
    message: Optional[str] = None
    sequence: Optional[int] = None


class ResyncHintFrame(Model):
    """The server may have missed some price updates on a `markets` or `futures` subscription.
    The connection stays open. Call `resync(id)` for its current prices, or load them over REST
    if the server refuses with `resync_cooldown`. To get every change, read `markets.delta()`
    from your checkpoint. This is not a skipped `sub_sequence`, which `on_gap` reports.
    """

    type: Literal["resync_hint"] = "resync_hint"
    id: str = ""
    code: Optional[str] = None
    message: Optional[str] = None
    sequence: Optional[int] = None


class ResumeCompleteFrame(Model):
    """A play replay requested with `resume` has caught up. Live plays follow."""

    type: Literal["resume_complete"] = "resume_complete"
    id: str = ""
    sequence: Optional[int] = None

    cursors: Optional[Dict[str, int]] = None
    """For each event, the highest play sequence that was replayed."""


class _DeltaBase(Model):
    type: Literal["delta"] = "delta"

    id: str = ""
    """The subscription this update belongs to."""

    sequence: Optional[int] = None
    """A counter across the whole connection. Use `sub_sequence`, not this, to detect gaps."""

    sub_sequence: Optional[int] = None
    """A counter for this subscription that goes up by one per update, starting at 1."""

    delta_last_id: Optional[str] = None
    """A recent position in the market delta feed when this update was sent. It is not this
    update's own position and can be past changes you have not received, so do not resume
    `markets.delta()` from it: keep a checkpoint instead. On `score`, `play` and `game_stats`
    deltas it is still a markets delta position, not a play or stat cursor."""


class MarketPriceDelta(_DeltaBase):
    """A price change on a subscription. The update is `data.data`."""

    kind: Literal["market_price"] = "market_price"
    """What the update carries. A copy of `data.meta.type`, added by the SDK."""

    data: MarketPriceMessage = Field(default_factory=MarketPriceMessage)
    """The update, in the API's `{ meta, data }` envelope."""


class ScoreDelta(_DeltaBase):
    """A score, clock or status change on a subscription. The update is `data.data`."""

    kind: Literal["score"] = "score"
    """What the update carries. A copy of `data.meta.type`, added by the SDK."""

    data: ScoreMessage = Field(default_factory=ScoreMessage)
    """The update, in the API's `{ meta, data }` envelope."""


class PlayDelta(_DeltaBase):
    """One play on a subscription. The update is `data.data`."""

    kind: Literal["play"] = "play"
    """What the update carries. A copy of `data.meta.type`, added by the SDK."""

    data: PlayMessage = Field(default_factory=PlayMessage)
    """The update, in the API's `{ meta, data }` envelope."""


class GameStatsDelta(_DeltaBase):
    """Box-score statistics that changed, on a subscription. The update is `data.data`."""

    kind: Literal["game_stats"] = "game_stats"
    """What the update carries. A copy of `data.meta.type`, added by the SDK."""

    data: GameStatsMessage = Field(default_factory=GameStatsMessage)
    """The update, in the API's `{ meta, data }` envelope."""


DeltaFrame = Union[MarketPriceDelta, ScoreDelta, PlayDelta, GameStatsDelta]
"""A live update on a subscription. The class, or `kind`, tells which shape `data.data` has."""

MarketsStreamMessage = Union[
    MarketPriceMessage,
    ResyncHintMessage,
    UsageMessage,
    HeartbeatMessage,
    StreamErrorFrame,
    UnknownFrame,
]
"""What the markets stream (`/api/v2/ws/markets`) delivers."""

V1StreamMessage = Union[
    ScoreMessage,
    MarketPriceMessage,
    UsageMessage,
    HeartbeatMessage,
    StreamErrorFrame,
    V1LineMessage,
]
"""What the V1 stream (`/api/v1/ws`) delivers. Anything that is not one of the other types is
a `V1LineMessage`."""

MultiplexedStreamMessage = Union[
    SubscribedFrame,
    UnsubscribedFrame,
    EventsSnapshotFrame,
    PlaysSnapshotFrame,
    FuturesSnapshotFrame,
    SnapshotCompleteFrame,
    SnapshotErrorFrame,
    ResyncAckFrame,
    ResyncHintFrame,
    ResyncHintMessage,
    ResumeCompleteFrame,
    MarketPriceDelta,
    ScoreDelta,
    PlayDelta,
    GameStatsDelta,
    StreamErrorFrame,
    UsageMessage,
    HeartbeatMessage,
    UnknownFrame,
]
"""What the multiplexed stream (`/api/v2/ws`) delivers."""


# --------------------------------------------------------------------------
# Building messages from frames
# --------------------------------------------------------------------------

_ENVELOPES: Mapping[str, Type[Model]] = {
    "market_price": MarketPriceMessage,
    "score": ScoreMessage,
    "play": PlayMessage,
    "game_stats": GameStatsMessage,
    "heartbeat": HeartbeatMessage,
    "usage": UsageMessage,
    "error": StreamErrorFrame,
}
# `resync_hint` is a type name on both shapes, so it is not in the tables: `_hint_class` picks.

_FRAMES: Mapping[str, Type[Model]] = {
    "subscribed": SubscribedFrame,
    "unsubscribed": UnsubscribedFrame,
    "snapshot_complete": SnapshotCompleteFrame,
    "snapshot_error": SnapshotErrorFrame,
    "resync_ack": ResyncAckFrame,
    "resume_complete": ResumeCompleteFrame,
    "heartbeat": HeartbeatMessage,
    "usage": UsageMessage,
    "error": StreamErrorFrame,
}

_SNAPSHOTS: Mapping[str, Type[Model]] = {
    "events": EventsSnapshotFrame,
    "plays": PlaysSnapshotFrame,
    "futures": FuturesSnapshotFrame,
}

_DELTAS: Mapping[str, Type[Model]] = {
    "market_price": MarketPriceDelta,
    "score": ScoreDelta,
    "play": PlayDelta,
    "game_stats": GameStatsDelta,
}


def frame_type(frame: Dict[str, Any]) -> str:
    """The type of a frame: its own `type`, or else `meta.type`."""
    value = frame.get("type")
    if not isinstance(value, str):
        meta = frame.get("meta")
        value = meta.get("type") if isinstance(meta, dict) else None
    return value if isinstance(value, str) else ""


def delta_kind(frame: Dict[str, Any]) -> str:
    """What a `delta` frame carries: `data.meta.type`."""
    inner = frame.get("data")
    meta = inner.get("meta") if isinstance(inner, dict) else None
    value = meta.get("type") if isinstance(meta, dict) else None
    return value if isinstance(value, str) else ""


def _hint_class(frame: Dict[str, Any]) -> Type[Model]:
    """The class of a `resync_hint`: a top-level `type` is the multiplexed shape, and a
    `meta.type` is the `{ meta, data }` envelope."""
    return ResyncHintFrame if isinstance(frame.get("type"), str) else ResyncHintMessage


def build_envelope(frame: Dict[str, Any], fallback: Type[Model] = UnknownFrame) -> Any:
    """A message of the markets or V1 stream from its frame."""
    kind = frame_type(frame)
    if kind == "resync_hint" and fallback is UnknownFrame:
        return parse_as(_hint_class(frame), {**frame, "type": kind})
    return parse_as(_ENVELOPES.get(kind, fallback), {**frame, "type": kind})


def build_multiplexed(frame: Dict[str, Any]) -> Any:
    """A message of the multiplexed stream from its frame."""
    kind = frame_type(frame)
    cls: Optional[Type[Model]]
    if kind == "delta":
        inner = delta_kind(frame)
        cls = _DELTAS.get(inner)
        if cls is not None:
            return parse_as(cls, {**frame, "type": kind, "kind": inner})
    elif kind == "snapshot":
        cls = _SNAPSHOTS.get(str(frame.get("snapshot_type")))
        if cls is not None:
            return parse_as(cls, frame)
    elif kind == "resync_hint":
        return parse_as(_hint_class(frame), {**frame, "type": kind})
    else:
        cls = _FRAMES.get(kind)
        if cls is not None:
            return parse_as(cls, {**frame, "type": kind})
    return parse_as(UnknownFrame, {**frame, "type": kind})
