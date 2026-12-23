"""The async streams: markets, V1 and multiplexed."""

from __future__ import annotations

import asyncio
import itertools
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Union

from typing_extensions import Literal, TypedDict, TypeGuard, Unpack

from .. import _query as q
from .._base_client import BaseClient
from .._errors import InvalidArgumentError, _text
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

__all__ = [
    "AsyncMarketsStream",
    "AsyncMultiplexedStream",
    "AsyncStreams",
    "AsyncSubscription",
    "AsyncV1Stream",
    "Channel",
    "MultiplexedStreamOptions",
    "ResumeFailure",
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
# A replay that does not complete this many times in a row is given up.
MAX_RESUME_FAILURES = 2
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


@dataclass(frozen=True)
class ResumeFailure:
    """Passed to `on_resume_failed` when the server could not replay the plays that a `plays`
    subscription missed.

    Attributes:
        id: The subscription.
        cursors: The last play `sequence` per event that the replay started from.
    """

    id: str
    cursors: Dict[str, int]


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

    on_resume_failed: Callable[[ResumeFailure], Any]
    """Called when the plays that a `plays` subscription missed could not be replayed: twice in
    a row the connection ended before the subscription's `resume_complete`, with no replayed
    play. The server closes such a connection with `resume_failed:reconnect_and_retry`, but that
    reason does not always arrive, so any end counts except the closes the server plans
    (`server_draining`, `server_shutdown`, `...:reconnect_normally`). The stream then subscribes
    it again without `resume`, with its events in `event_ids`, and calls this once that
    subscribe's `subscribed` arrives. Plays
    after `cursors` may be missing: read them then, as
    https://docs.therundown.io/api-reference/v2/websocket#when-a-plays-resume-fails describes."""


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
    """Minutes behind UTC for `date`, such as 300 for US Eastern standard time. `markets`,
    `scores` and `live`."""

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
    """Replay plays missed since a known position. `plays`. Cannot be combined with
    `snapshot`, `before_sequence` or `after_sequence`. Without `event_ids`, its events are the
    subscription's events. After a reconnect the SDK fills this in for you, and it gives up on
    a replay that the server cannot send: see `on_resume_failed`."""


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
                price = "closed" if message.data.closed_at else message.data.price
                print(message.data.event_id, message.data.line, price)
    ```
    """

    def _handle_frame(self, frame: Dict[str, Any]) -> MarketsStreamMessage:
        return build_envelope(frame)  # type: ignore[no-any-return]


class AsyncV1Stream(AsyncReconnectingStream[V1StreamMessage]):
    """The legacy V1 stream from `/api/v1/ws`.

    It carries V1 line and score changes, plus V2 price changes unless `v2_prices` is False.
    New integrations should use the V2 streams.
    """

    def _handle_frame(self, frame: Dict[str, Any]) -> V1StreamMessage:
        return build_envelope(frame, V1LineMessage)  # type: ignore[no-any-return]


class _Registered:
    """What the stream remembers about one subscription."""

    def __init__(self, id: str, channel: str, params: Dict[str, Any]) -> None:
        self.id = id
        self.channel = channel
        # As they are sent, less a `resume` that the stream gave up on.
        self.params = params
        # Done when the server has answered the first subscribe.
        self.answer: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        # The last `sub_sequence` seen, for gap detection.
        self.last_sub_sequence = 0
        # The last play sequence seen per event, for a replay after a reconnect.
        self.play_cursors: Dict[str, int] = {}
        # The positions of the replay asked for on this connection, until it completes or ends.
        self.resuming: Optional[Dict[str, int]] = None
        # Replays of this subscription in a row that ended without completing or progressing.
        self.resume_failures = 0
        # A replay given up on, reported when the subscription is live again.
        self.failure: Optional[ResumeFailure] = None

    def give_up_resume(self) -> None:
        """Stops asking for a replay. A `resume` from the caller goes, and its events stay the
        filter. The positions go too, so that a later reconnect does not ask for the same
        replay again."""
        resume = self.params.pop("resume", None)
        if resume is not None and not self.params.get("event_ids"):
            self.params["event_ids"] = list(resume["plays"])
        self.play_cursors.clear()
        self.resuming = None
        self.resume_failures = 0

    def fail(self, error: BaseException) -> None:
        """Ends the wait for the answer, if it still goes on."""
        if not self.answer.done():
            self.answer.set_exception(error)

    def played(self, event: Any, sequence: Any) -> None:
        """Remembers a play. The position of an event only moves forward."""
        if (
            isinstance(event, str)
            and _is_int(sequence)
            and sequence > self.play_cursors.get(event, 0)
        ):
            self.play_cursors[event] = sequence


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
                price = "closed" if frame.data.data.closed_at else frame.data.data.price
                print(frame.data.data.line, price)
    ```

    After a reconnect the stream subscribes again by itself. A `plays` subscription resumes
    from the last play it delivered for each of its events. When the server cannot replay the
    plays it missed, the stream gives up on that replay and calls `on_resume_failed` once the
    subscription is live again.
    """

    def __init__(self, client: BaseClient, options: Mapping[str, Any]) -> None:
        names = (*OPTION_NAMES, "on_gap", "on_resume_failed")
        super().__init__(client, "/api/v2/ws", [], options, names)
        self._on_gap: Optional[Callable[[StreamGap], Any]] = options.get("on_gap")
        self._on_resume_failed: Optional[Callable[[ResumeFailure], Any]] = options.get(
            "on_resume_failed"
        )
        self._subscriptions: Dict[str, _Registered] = {}
        self._numbers = itertools.count(1)
        self._last_delta_id: Optional[str] = None

    @property
    def last_delta_id(self) -> Optional[str]:
        """The newest market delta position the stream has seen on any message, such as a delta,
        `snapshot_complete` or `resume_complete`.

        It is only a recent position in the feed and can be past changes you have not received,
        so do not resume `client.markets.delta()` from it. Keep your own checkpoint:
        https://docs.therundown.io/api-reference/v2/websocket#catch-up-on-every-change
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
            names = (f"{channel}-{number}" for number in self._numbers)
            id = next(name for name in names if name not in self._subscriptions)
        elif not isinstance(id, str) or id == "":
            raise InvalidArgumentError("id must be a non-empty string")
        elif id in self._subscriptions:
            raise StreamActionError(
                f'A subscription with id "{id}" already exists', "duplicate_id", id
            )
        registered = _Registered(id, channel, wire_params(params))
        self._start()
        self._subscriptions[id] = registered
        try:
            await self._send_subscribe(registered)
            await asyncio.wait_for(registered.answer, ACK_TIMEOUT)
        except (Exception, asyncio.CancelledError) as error:
            await self._cancel(registered)
            if isinstance(error, asyncio.TimeoutError):
                raise StreamActionError(
                    f"The server did not answer the subscribe within {ACK_TIMEOUT:g} seconds",
                    None,
                    id,
                ) from None
            raise
        return AsyncSubscription(self, id, channel)

    async def unsubscribe(self, id: str) -> None:
        """Ends a subscription. Does nothing when the id is not subscribed."""
        registered = self._subscriptions.get(id)
        if registered is not None:
            registered.fail(StreamActionError("The subscription was cancelled", None, id))
            await self._cancel(registered)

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

    async def _cancel(self, registered: _Registered) -> None:
        """Takes a subscription back, here and on the server, unless it is gone already."""
        if self._subscriptions.get(registered.id) is registered:
            del self._subscriptions[registered.id]
            await self._send_json({"action": "unsubscribe", "id": registered.id})

    async def _send_subscribe(self, registered: _Registered) -> None:
        params = registered.params
        if registered.channel == "plays" and registered.play_cursors:
            # A replay needs a position for every subscribed event: for each, the later of the
            # one the caller passed and the last play delivered, so that a replay cut short
            # resumes from where it got to. Without event_ids, the events of the caller's resume
            # are the subscription's. Before any play, the caller's own parameters go as they are.
            given = params.get("resume", {}).get("plays", {})
            events = params.get("event_ids") or list(given)
            cursors = registered.play_cursors
            plays = {event: max(cursors.get(event, 0), given.get(event, 0)) for event in events}
            if 0 < len(events) <= MAX_RESUME_EVENTS and all(plays.values()):
                params = {**params, "resume": {"plays": plays}}
                for name in ("snapshot", "before_sequence", "after_sequence"):
                    params.pop(name, None)
        resume = params.get("resume") if registered.channel == "plays" else None
        registered.resuming = None if resume is None else dict(resume["plays"])
        registered.last_sub_sequence = 0
        await self._send_json(
            {
                "action": "subscribe",
                "id": registered.id,
                "channel": registered.channel,
                "params": params,
            }
        )

    async def _on_connected(self) -> None:
        for registered in list(self._subscriptions.values()):
            await self._send_subscribe(registered)

    def _on_disconnected(self, reason: str) -> None:
        # A close the server plans says nothing about a replay. Any other end counts against
        # every replay still under way: the close names no subscription, and its reason
        # (`resume_failed:reconnect_and_retry`) does not always reach the client.
        planned = reason.endswith(":reconnect_normally") or reason.startswith(
            ("server_draining", "server_shutdown")
        )
        for registered in self._subscriptions.values():
            cursors = registered.resuming
            if cursors is None:
                continue
            # The replay ended with the connection, so an attempt that does not connect cannot
            # count it again.
            registered.resuming = None
            if planned:
                continue
            # A replay that delivered plays made progress, and the next one starts from there.
            played = registered.play_cursors
            progressed = any(played.get(event, 0) > sequence for event, sequence in cursors.items())
            registered.resume_failures = 0 if progressed else registered.resume_failures + 1
            if registered.resume_failures >= MAX_RESUME_FAILURES:
                registered.give_up_resume()
                # Reported once the subscription is live again, so that a catch-up from REST
                # misses nothing that the new subscription does not deliver.
                registered.failure = ResumeFailure(registered.id, cursors)

    def _on_ended(self, error: Optional[BaseException]) -> None:
        for registered in self._subscriptions.values():
            registered.fail(
                error or StreamActionError("The stream was closed", None, registered.id)
            )
        self._subscriptions.clear()

    def _handle_frame(self, frame: Dict[str, Any]) -> MultiplexedStreamMessage:
        self._last_delta_id = _text(frame, "delta_last_id") or self._last_delta_id
        registered = self._subscriptions.get(_text(frame, "id") or "")
        if registered is not None:
            self._track(registered, frame)
        return build_multiplexed(frame)  # type: ignore[no-any-return]

    def _track(self, registered: _Registered, frame: Dict[str, Any]) -> None:
        """Keeps what is known about a subscription up to date with a frame for it."""
        kind = frame_type(frame)
        if kind == "delta":
            sub_sequence = frame.get("sub_sequence")
            if _is_int(sub_sequence):
                expected = registered.last_sub_sequence + 1
                if expected > 1 and sub_sequence != expected:
                    gap = StreamGap(registered.id, expected, sub_sequence)
                    self._emit_callback(self._on_gap, gap)
                registered.last_sub_sequence = sub_sequence
            if delta_kind(frame) == "play":
                play = frame["data"].get("data")
                if isinstance(play, dict):
                    registered.played(play.get("event_id"), play.get("sequence"))
        elif kind == "resume_complete":
            registered.resuming = None
            registered.resume_failures = 0
            cursors = frame.get("cursors")
            if isinstance(cursors, dict):
                for event, sequence in cursors.items():
                    registered.played(event, sequence)
        elif kind == "subscribed":
            if not registered.answer.done():
                registered.answer.set_result(None)
            if registered.failure is not None:
                self._emit_callback(self._on_resume_failed, registered.failure)
                registered.failure = None
        elif kind == "unsubscribed" or (kind == "error" and not registered.answer.done()):
            # The server ended it, for example after a failed first snapshot, or refused it.
            del self._subscriptions[registered.id]
            message = _text(frame, "message") or "The subscription was refused"
            registered.fail(StreamActionError(message, _text(frame, "code"), registered.id))


def _is_int(value: Any) -> TypeGuard[int]:
    return isinstance(value, int) and not isinstance(value, bool)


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
        query: List[q.QueryEntry] = [
            ("sport_ids", q.csv(sport_ids)),
            ("event_ids", q.csv(event_ids)),
            ("market_ids", q.csv(market_ids)),
            ("affiliate_ids", q.csv(affiliate_ids)),
            ("main_line", q.flag_true(main_line)),
            ("include_live", q.boolean(include_live)),
            ("exclude_liquidity_only", q.flag_true(exclude_liquidity_only)),
            ("exclude_alternates_affiliate_ids", q.csv(exclude_alternates_affiliate_ids)),
        ]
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
        query: List[q.QueryEntry] = [
            ("affiliate_ids", q.csv(affiliate_ids)),
            ("sport_ids", q.csv(sport_ids)),
            ("event_ids", q.csv(event_ids)),
            ("date", q.date(date)),
            ("v2_prices", "0" if q.boolean(v2_prices) == "false" else None),
        ]
        return AsyncV1Stream(self._client, "/api/v1/ws", query, options)
