"""The async streams: markets, V1 and multiplexed."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Mapping, Optional, Sequence, Union

from typing_extensions import Literal, TypedDict, TypeGuard, Unpack

from .. import _query as q
from .._errors import InvalidArgumentError
from .._query import DateInput, IdList, StringList
from ._engine import (
    OPTION_NAMES,
    AsyncReconnectingStream,
    ReconnectOptions,
    StreamCloseInfo,
    StreamOpenInfo,
)
from ._errors import StreamActionError
from .messages import (
    MarketsStreamMessage,
    MultiplexedStreamMessage,
    V1LineMessage,
    V1StreamMessage,
    build_envelope,
    build_multiplexed,
    delta_kind,
    frame_type,
)

if TYPE_CHECKING:
    from .._base_client import BaseClient

__all__ = [
    "AsyncMarketsStream",
    "AsyncMultiplexedStream",
    "AsyncStreams",
    "AsyncSubscription",
    "AsyncV1Stream",
    "Channel",
    "MultiplexedStreamOptions",
    "ResumeParams",
    "StreamGap",
    "StreamOptions",
    "SubscriptionParams",
]

Channel = Literal["markets", "scores", "plays", "stats", "live", "futures"]
"""A channel of the multiplexed stream. `live` carries scores with game state, plays and
statistics."""

CHANNELS = ("markets", "scores", "plays", "stats", "live", "futures")
MAX_RESUME_EVENTS = 256
ACK_TIMEOUT = 30.0


@dataclass(frozen=True)
class StreamGap:
    """Passed to `on_gap` when a subscription's `sub_sequence` skips.

    Attributes:
        id: The subscription that missed updates.
        expected: The `sub_sequence` that should have come next.
        received: The `sub_sequence` that arrived.
    """

    id: str
    expected: int
    received: int


class StreamOptions(TypedDict, total=False):
    """Options shared by every stream, passed as keyword arguments."""

    usage_frames: int
    """Seconds between usage messages, from 15 to 3600, or 0 to turn them off. The multiplexed
    stream sends them every 60 seconds unless told otherwise; the other streams send none."""

    reconnect: Union[bool, ReconnectOptions]
    """Reconnect after an unexpected close. Defaults to True. Pass False to end the stream on
    the first close, or a `ReconnectOptions` to tune the waits."""

    heartbeat_timeout: float
    """End the connection and reconnect when no message, not even a heartbeat, arrives for
    this many seconds. Defaults to 45. Set 0 to turn the check off."""

    connect_timeout: float
    """Seconds allowed for a connection attempt. Defaults to 15."""

    max_buffered_messages: int
    """How many messages may wait for your loop before the stream stops with a
    `StreamBufferOverflowError`. Defaults to 65536."""

    include_heartbeats: bool
    """Deliver heartbeat messages too. They are hidden by default."""

    on_open: Callable[[StreamOpenInfo], Any]
    """Called each time a connection opens. Callbacks run from your reading loop, in stream
    order."""

    on_close: Callable[[StreamCloseInfo], Any]
    """Called each time a connection ends, whether or not the stream reconnects."""


class MultiplexedStreamOptions(StreamOptions, total=False):
    """Options for the multiplexed stream, passed as keyword arguments."""

    on_gap: Callable[[StreamGap], Any]
    """Called when a subscription's `sub_sequence` skips, which means updates were missed.
    Call `resync(id)` to get a fresh snapshot."""


class ResumeParams(TypedDict):
    """Where to resume a `plays` subscription from."""

    plays: Mapping[str, int]
    """For each event ID, the last play `sequence` you processed."""


class SubscriptionParams(TypedDict, total=False):
    """Filters and options for a subscription, passed as keyword arguments.

    Each field notes the channels that read it; a channel ignores the rest.
    """

    sport_ids: Sequence[int]
    """Sport IDs. All channels."""

    event_ids: Sequence[str]
    """Event IDs. All channels. Required for a `plays` snapshot."""

    market_ids: Sequence[int]
    """Market IDs. `markets` and `futures`. On `markets`, a pre-game ID also matches its
    in-play twin (1, 2, 3 also match 41, 42, 43) unless `include_live` is False."""

    affiliate_ids: Sequence[int]
    """Sportsbook IDs. `markets` and `futures`."""

    main_line: bool
    """Deliver main lines only. `markets` and `futures`."""

    include_live: bool
    """Set False to stop pre-game market IDs from also matching their in-play twins.
    `markets`."""

    exclude_liquidity_only: bool
    """Skip updates where the size changed and the price did not. `markets` and `futures`."""

    exclude_alternates_affiliate_ids: Sequence[int]
    """Sportsbook IDs whose alternate-line updates are skipped while that book has an open
    main line for the same market. `markets`."""

    snapshot: bool
    """Ask for the current state before live updates start. All channels except `stats`,
    which has no snapshot. Needs a bounded scope: `event_ids`, or `sport_ids` with `date`."""

    date: DateInput
    """The day a snapshot covers when `event_ids` is not given. `markets`, `scores` and
    `live`."""

    offset: Union[int, str]
    """UTC offset in minutes for `date`. `markets`, `scores` and `live`."""

    participant_ids: Sequence[int]
    """Participant IDs to keep in a snapshot. `markets`."""

    participant_type: str
    """Participant type to keep in a snapshot: `TYPE_TEAM`, `TYPE_PLAYER` or `TYPE_RESULT`."""

    hide_no_markets: bool
    """Leave events with no matching markets out of a snapshot. `markets`."""

    event_status: str
    """Event statuses to keep in a snapshot. `markets`, `scores` and `live`."""

    exclude_status: str
    """Event statuses to leave out of a snapshot. `markets`, `scores` and `live`."""

    limit: int
    """The most plays per event in a play snapshot, up to 500. `plays` and `live`."""

    before_sequence: int
    """Return plays before this sequence in a play snapshot. `plays` and `live`."""

    after_sequence: int
    """Return plays after this sequence in a play snapshot. `plays` and `live`."""

    resume: ResumeParams
    """Replay plays missed since a known position, without loss. `plays`. Cannot be combined
    with `snapshot`, `before_sequence` or `after_sequence`. After a reconnect the SDK fills
    this in for you."""


PARAM_NAMES = frozenset(SubscriptionParams.__annotations__)
_LIST_PARAMS = frozenset(
    {
        "sport_ids",
        "event_ids",
        "market_ids",
        "affiliate_ids",
        "exclude_alternates_affiliate_ids",
        "participant_ids",
    }
)


def wire_params(params: Mapping[str, Any]) -> Dict[str, Any]:
    """Subscription parameters as the JSON object the API expects."""
    out: Dict[str, Any] = {}
    for name, value in params.items():
        if name not in PARAM_NAMES:
            raise InvalidArgumentError(f"unknown subscription parameter {name!r}")
        if value is None:
            continue
        if name == "date":
            out[name] = q.date(value)
        elif name == "offset":
            out[name] = str(value)
        elif name in _LIST_PARAMS:
            if isinstance(value, (str, bytes)) or not isinstance(
                value, (list, tuple, set, frozenset)
            ):
                raise InvalidArgumentError(f"{name} must be a list")
            out[name] = list(value)
        elif name == "resume":
            plays = value.get("plays") if isinstance(value, Mapping) else None
            if not isinstance(plays, Mapping):
                raise InvalidArgumentError('resume must look like {"plays": {event_id: sequence}}')
            out[name] = {"plays": dict(plays)}
        else:
            out[name] = value
    return out


class AsyncMarketsStream(AsyncReconnectingStream[MarketsStreamMessage]):
    """Live price changes from `/api/v2/ws/markets`, one message per changed price.

    ```python
    async with client.stream.markets(sport_ids=[4], market_ids=[1, 2, 3], main_line=True) as stream:
        async for message in stream:
            if isinstance(message, MarketPriceMessage):
                print(message.data.event_id, message.data.line, message.data.price)
    ```
    """

    def _handle_frame(self, frame: Dict[str, Any]) -> Optional[MarketsStreamMessage]:
        if frame_type(frame) == "heartbeat" and not self._include_heartbeats:
            return None
        return build_envelope(frame)  # type: ignore[no-any-return]


class AsyncV1Stream(AsyncReconnectingStream[V1StreamMessage]):
    """The legacy V1 stream from `/api/v1/ws`.

    It carries V1 line and score changes, plus V2 price changes unless `v2_prices` is False.
    New integrations should use the V2 streams.
    """

    def _handle_frame(self, frame: Dict[str, Any]) -> Optional[V1StreamMessage]:
        if frame_type(frame) == "heartbeat" and not self._include_heartbeats:
            return None
        return build_envelope(frame, V1LineMessage)  # type: ignore[no-any-return]


class _Registered:
    """What the stream remembers about one subscription."""

    def __init__(self, id: str, channel: str, params: Dict[str, Any]) -> None:
        self.id = id
        self.channel = channel
        self.params = params
        # Set until the server answers the first subscribe.
        self.pending: Optional[asyncio.Future[None]] = None
        # The last `sub_sequence` seen, for gap detection.
        self.last_sub_sequence = 0
        # The last play sequence seen per event, for lossless replay after a reconnect.
        self.play_cursors: Dict[str, int] = {}


class AsyncSubscription:
    """A subscription on the multiplexed stream.

    Attributes:
        id: The subscription's id. Every frame for it carries this id.
        channel: The channel it is subscribed to.
    """

    def __init__(self, stream: AsyncMultiplexedStream, id: str, channel: str) -> None:
        self._stream = stream
        self.id = id
        self.channel = channel

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id!r}, channel={self.channel!r})"

    async def unsubscribe(self) -> None:
        """Ends the subscription."""
        await self._stream.unsubscribe(self.id)

    async def snapshot(self, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot. It arrives as `snapshot` frames, then
        `snapshot_complete`."""
        await self._stream.snapshot(self.id, **params)

    async def resync(self, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot after a gap, while live updates continue."""
        await self._stream.resync(self.id, **params)


class AsyncMultiplexedStream(AsyncReconnectingStream[MultiplexedStreamMessage]):
    """The multiplexed stream from `/api/v2/ws`: several subscriptions over one connection.

    ```python
    async with client.stream.multiplexed() as stream:
        await stream.subscribe("markets", sport_ids=[4], date="2026-12-06", snapshot=True)
        async for frame in stream:
            if isinstance(frame, EventsSnapshotFrame):
                print(len(frame.data.events or []), "events")
            elif isinstance(frame, MarketPriceDelta):
                print(frame.data.data.line, frame.data.data.price)
    ```

    After a reconnect the stream subscribes again by itself. A `plays` subscription with
    `event_ids` resumes from the last play it delivered, so no play is lost.
    """

    def __init__(self, client: BaseClient, options: Mapping[str, Any]) -> None:
        super().__init__(client, "/api/v2/ws", [], options, (*OPTION_NAMES, "on_gap"))
        on_gap = options.get("on_gap")
        if on_gap is not None and not callable(on_gap):
            raise InvalidArgumentError("on_gap must be callable")
        self._on_gap: Optional[Callable[[StreamGap], Any]] = on_gap
        self._subscriptions: Dict[str, _Registered] = {}
        self._next_id = 1
        self._last_delta_id: Optional[str] = None

    @property
    def last_delta_id(self) -> Optional[str]:
        """The newest position in the market delta feed that the stream has seen.

        After a reconnect, pass it to `client.markets.delta(last_id=...)` to fetch the price
        changes you missed.
        """
        return self._last_delta_id

    @property
    def subscription_ids(self) -> List[str]:
        """The ids of the current subscriptions."""
        return list(self._subscriptions)

    async def subscribe(
        self, channel: Channel, *, id: Optional[str] = None, **params: Unpack[SubscriptionParams]
    ) -> AsyncSubscription:
        """Subscribes to a channel and waits for the server to accept.

        Args:
            channel: `markets`, `scores`, `plays`, `stats`, `live` or `futures`.
            id: A name for the subscription. One is made up when you leave it out.
            **params: Filters, and `snapshot=True` to receive the current state first. See
                `SubscriptionParams`.

        Raises:
            StreamActionError: The server refused, for example because the plan lacks the
                channel or allows no more subscriptions.
        """
        if channel not in CHANNELS:
            raise InvalidArgumentError(f"channel must be one of {', '.join(CHANNELS)}")
        if self._state == "closed":
            raise self._terminal_error or StreamActionError("The stream is closed", None, id)
        if id is None:
            while True:
                id = f"{channel}-{self._next_id}"
                self._next_id += 1
                if id not in self._subscriptions:
                    break
        elif not isinstance(id, str) or id == "":
            raise InvalidArgumentError("id must be a non-empty string")
        elif id in self._subscriptions:
            raise StreamActionError(
                f'A subscription with id "{id}" already exists', "duplicate_id", id
            )
        wire_params(params)  # Fails here on a bad parameter, before anything is sent.
        self._start()
        registered = _Registered(id, channel, dict(params))
        pending: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        registered.pending = pending
        self._subscriptions[id] = registered
        try:
            await self._send_subscribe(registered, False)
            await asyncio.wait_for(pending, ACK_TIMEOUT)
        except asyncio.TimeoutError:
            await self._forget(registered)
            raise StreamActionError(
                f"The server did not answer the subscribe within {ACK_TIMEOUT:g} seconds",
                None,
                id,
            ) from None
        except asyncio.CancelledError:
            await self._forget(registered)
            raise
        return AsyncSubscription(self, id, channel)

    async def unsubscribe(self, id: str) -> None:
        """Ends a subscription. Does nothing when the id is not subscribed."""
        registered = self._subscriptions.pop(id, None)
        if registered is None:
            return
        pending, registered.pending = registered.pending, None
        if pending is not None and not pending.done():
            pending.set_exception(StreamActionError("The subscription was cancelled", None, id))
        await self._send_json({"action": "unsubscribe", "id": id})

    async def snapshot(self, id: str, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot of a subscription.

        The answer arrives in the stream as `snapshot` frames followed by
        `snapshot_complete`, or as a `snapshot_error`.

        Args:
            id: The subscription.
            **params: Overrides for this snapshot alone. The live filters stay as subscribed.
        """
        await self._action("snapshot", id, params)

    async def resync(self, id: str, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot after a suspected gap, while live updates continue.

        The answer ends with a `resync_ack` frame. Plans limit how often this may be called.
        """
        await self._action("resync", id, params)

    async def request_usage(self) -> None:
        """Asks for a usage message now. The server allows one request every 5 seconds."""
        if not await self._send_json({"action": "usage"}):
            raise StreamActionError("The stream is not connected", None, None)

    # ---- internals ------------------------------------------------------------

    async def _action(self, action: str, id: str, params: Mapping[str, Any]) -> None:
        if id not in self._subscriptions:
            raise StreamActionError(f'There is no subscription with id "{id}"', "not_found", id)
        message: Dict[str, Any] = {"action": action, "id": id}
        if params:
            message["params"] = wire_params(params)
        if not await self._send_json(message):
            raise StreamActionError("The stream is not connected", None, id)

    async def _forget(self, registered: _Registered) -> None:
        """Drops a subscription whose subscribe was abandoned, here and on the server."""
        if self._subscriptions.get(registered.id) is registered:
            del self._subscriptions[registered.id]
            await self._send_json({"action": "unsubscribe", "id": registered.id})

    async def _send_subscribe(self, registered: _Registered, after_reconnect: bool) -> None:
        params = registered.params
        if after_reconnect and registered.channel == "plays":
            # Lossless replay needs a position for every subscribed event.
            events = list(params.get("event_ids") or [])
            cursors = registered.play_cursors
            if 0 < len(events) <= MAX_RESUME_EVENTS and all(event in cursors for event in events):
                params = {
                    name: value
                    for name, value in params.items()
                    if name not in ("snapshot", "before_sequence", "after_sequence", "resume")
                }
                params["resume"] = {"plays": {event: cursors[event] for event in events}}
        registered.last_sub_sequence = 0
        await self._send_json(
            {
                "action": "subscribe",
                "id": registered.id,
                "channel": registered.channel,
                "params": wire_params(params),
            }
        )

    async def _on_connected(self, reconnected: bool) -> None:
        for registered in list(self._subscriptions.values()):
            await self._send_subscribe(registered, reconnected)

    def _on_ended(self, error: Optional[BaseException]) -> None:
        for registered in self._subscriptions.values():
            pending, registered.pending = registered.pending, None
            if pending is not None and not pending.done():
                pending.set_exception(
                    error or StreamActionError("The stream was closed", None, registered.id)
                )
        self._subscriptions.clear()

    def _handle_frame(self, frame: Dict[str, Any]) -> Optional[MultiplexedStreamMessage]:
        kind = frame_type(frame)
        if kind == "heartbeat" and not self._include_heartbeats:
            return None
        id = frame.get("id")
        registered = self._subscriptions.get(id) if isinstance(id, str) else None
        position = frame.get("delta_last_id")
        if isinstance(position, str) and position != "":
            self._last_delta_id = position
        if kind == "delta":
            if registered is not None:
                self._track_delta(registered, frame)
        elif kind == "subscribed":
            if registered is not None:
                registered.last_sub_sequence = 0
                pending, registered.pending = registered.pending, None
                if pending is not None and not pending.done():
                    pending.set_result(None)
        elif kind == "error":
            if registered is not None and registered.pending is not None:
                # The server refused the subscription.
                del self._subscriptions[registered.id]
                pending, registered.pending = registered.pending, None
                if not pending.done():
                    message = frame.get("message")
                    code = frame.get("code")
                    pending.set_exception(
                        StreamActionError(
                            message if isinstance(message, str) else "The subscription was refused",
                            code if isinstance(code, str) else None,
                            registered.id,
                        )
                    )
        elif kind == "unsubscribed":
            if registered is not None:
                # The server removed it, for example after a failed first snapshot.
                del self._subscriptions[registered.id]
        elif kind == "resume_complete":
            cursors = frame.get("cursors")
            if registered is not None and isinstance(cursors, dict):
                for event, sequence in cursors.items():
                    if _is_int(sequence) and sequence > registered.play_cursors.get(event, 0):
                        registered.play_cursors[event] = sequence
        return build_multiplexed(frame)  # type: ignore[no-any-return]

    def _track_delta(self, registered: _Registered, frame: Dict[str, Any]) -> None:
        sub_sequence = frame.get("sub_sequence")
        if _is_int(sub_sequence):
            expected = registered.last_sub_sequence + 1
            if registered.last_sub_sequence > 0 and sub_sequence != expected:
                self._emit_callback(self._on_gap, StreamGap(registered.id, expected, sub_sequence))
            registered.last_sub_sequence = sub_sequence
        if delta_kind(frame) == "play":
            inner = frame.get("data")
            play = inner.get("data") if isinstance(inner, dict) else None
            if isinstance(play, dict):
                event = play.get("event_id")
                sequence = play.get("sequence")
                if isinstance(event, str) and _is_int(sequence) and sequence > 0:
                    if sequence > registered.play_cursors.get(event, 0):
                        registered.play_cursors[event] = sequence


def _is_int(value: Any) -> TypeGuard[int]:
    return isinstance(value, int) and not isinstance(value, bool)


def markets_query(
    sport_ids: Optional[IdList],
    event_ids: Optional[StringList],
    market_ids: Optional[IdList],
    affiliate_ids: Optional[IdList],
    main_line: Optional[bool],
    include_live: Optional[bool],
    exclude_liquidity_only: Optional[bool],
    exclude_alternates_affiliate_ids: Optional[IdList],
) -> List[q.QueryEntry]:
    """The query string of the markets stream."""
    return [
        ("sport_ids", q.csv(sport_ids)),
        ("event_ids", q.csv(event_ids)),
        ("market_ids", q.csv(market_ids)),
        ("affiliate_ids", q.csv(affiliate_ids)),
        ("main_line", q.flag_true(main_line)),
        ("include_live", q.boolean(include_live)),
        ("exclude_liquidity_only", q.flag_true(exclude_liquidity_only)),
        ("exclude_alternates_affiliate_ids", q.csv(exclude_alternates_affiliate_ids)),
    ]


def v1_query(
    affiliate_ids: Optional[IdList],
    sport_ids: Optional[IdList],
    event_ids: Optional[StringList],
    date: Optional[DateInput],
    v2_prices: Optional[bool],
) -> List[q.QueryEntry]:
    """The query string of the V1 stream."""
    return [
        ("affiliate_ids", q.csv(affiliate_ids)),
        ("sport_ids", q.csv(sport_ids)),
        ("event_ids", q.csv(event_ids)),
        ("date", q.date(date)),
        ("v2_prices", "0" if q.boolean(v2_prices) == "false" else None),
    ]


class AsyncStreams:
    """The WebSocket streams of the async client. Reach it as `client.stream`.

    WebSocket access needs an Ultra plan or higher.
    """

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def markets(
        self,
        *,
        sport_ids: Optional[IdList] = None,
        event_ids: Optional[StringList] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        include_live: Optional[bool] = None,
        exclude_liquidity_only: Optional[bool] = None,
        exclude_alternates_affiliate_ids: Optional[IdList] = None,
        **options: Unpack[StreamOptions],
    ) -> AsyncMarketsStream:
        """Opens the markets stream: one message per price change.

        Leave every filter out to receive every game market update.

        Args:
            sport_ids: Sport IDs.
            event_ids: Event IDs.
            market_ids: Market IDs. A pre-game ID also matches its in-play twin (1, 2, 3 also
                match 41, 42, 43) unless `include_live` is False.
            affiliate_ids: Sportsbook IDs.
            main_line: Deliver main lines only.
            include_live: Set False to stop pre-game market IDs from also matching their
                in-play twins.
            exclude_liquidity_only: Skip updates where the size changed and the price did not.
            exclude_alternates_affiliate_ids: Sportsbook IDs whose alternate-line updates are
                skipped while that book has an open main line for the same market.
            **options: Stream options such as `usage_frames`, `reconnect` and `on_close`. See
                `StreamOptions`.
        """
        query = markets_query(
            sport_ids,
            event_ids,
            market_ids,
            affiliate_ids,
            main_line,
            include_live,
            exclude_liquidity_only,
            exclude_alternates_affiliate_ids,
        )
        return AsyncMarketsStream(self._client, "/api/v2/ws/markets", query, options)

    def multiplexed(self, **options: Unpack[MultiplexedStreamOptions]) -> AsyncMultiplexedStream:
        """Opens the multiplexed stream.

        It carries `markets`, `scores`, `plays`, `stats`, `live` and `futures` subscriptions
        over one connection, with snapshots.

        Args:
            **options: Stream options such as `usage_frames`, `on_close` and `on_gap`. See
                `MultiplexedStreamOptions`.
        """
        return AsyncMultiplexedStream(self._client, options)

    def v1(
        self,
        *,
        affiliate_ids: Optional[IdList] = None,
        sport_ids: Optional[IdList] = None,
        event_ids: Optional[StringList] = None,
        date: Optional[DateInput] = None,
        v2_prices: Optional[bool] = None,
        **options: Unpack[StreamOptions],
    ) -> AsyncV1Stream:
        """Opens the legacy V1 stream. New integrations should use `markets()` or
        `multiplexed()`.

        Args:
            affiliate_ids: Sportsbook IDs. Include 0 to keep score messages when filtering by
                sportsbook.
            sport_ids: Sport IDs. Applies to V1 messages.
            event_ids: Event IDs.
            date: Keep V1 line messages whose event date matches this day.
            v2_prices: Set False to leave out the V2 `market_price` messages this stream also
                carries.
            **options: Stream options. See `StreamOptions`.
        """
        query = v1_query(affiliate_ids, sport_ids, event_ids, date, v2_prices)
        return AsyncV1Stream(self._client, "/api/v1/ws", query, options)
