"""The sync streams.

Each one drives the matching async stream on an event loop of its own, in a daemon thread,
so the two share every rule: reconnects, resubscription, buffering and errors. Callbacks run
in the thread that reads the stream, never in the background thread.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextlib
import threading
import weakref
from types import TracebackType
from typing import Any, Callable, Coroutine, Generic, List, Optional, Tuple, Type, TypeVar

from typing_extensions import Unpack

from .._base_client import BaseClient
from .._query import DateInput, IdList, StringList
from ._engine import AsyncReconnectingStream
from ._errors import StreamClosedError
from ._streams import (
    AsyncMarketsStream,
    AsyncMultiplexedStream,
    AsyncStreams,
    AsyncV1Stream,
    Channel,
    MultiplexedStreamOptions,
    StreamOptions,
    SubscriptionParams,
)
from .messages import MarketsStreamMessage, MultiplexedStreamMessage, V1StreamMessage

__all__ = ["MarketsStream", "MultiplexedStream", "Streams", "Subscription", "V1Stream"]

M = TypeVar("M")
T = TypeVar("T")
S = TypeVar("S", bound="AsyncReconnectingStream[Any]")


def _run_in_thread(
    inner: AsyncReconnectingStream[Any],
) -> Tuple[asyncio.AbstractEventLoop, Callable[[], None]]:
    """Starts an event loop for one stream, on a daemon thread. Gives the loop, and a function
    that closes the stream and ends the thread."""
    started: concurrent.futures.Future[Tuple[asyncio.AbstractEventLoop, asyncio.Event]]
    started = concurrent.futures.Future()

    async def serve() -> None:
        ending = asyncio.Event()
        started.set_result((asyncio.get_running_loop(), ending))
        await ending.wait()
        await inner.close()

    def run() -> None:
        main = serve()
        try:
            asyncio.run(main)  # It also cancels what is left on the loop after the close.
        except BaseException as error:
            # There is no loop, for example for want of a free file handle.
            main.close()
            started.set_exception(error)

    thread = threading.Thread(target=run, name="therundown-stream", daemon=True)
    thread.start()
    loop, ending = started.result()

    def end() -> None:
        loop.call_soon_threadsafe(ending.set)
        # A stream that was dropped can be collected on any thread, also on this one.
        if threading.current_thread() is not thread:
            thread.join(timeout=10)

    return loop, end


class _SyncStream(Generic[M, S]):
    """A WebSocket stream that reconnects. Read it with `for`, inside `with`.

    ```python
    with stream:
        for message in stream:
            ...
    ```

    Leaving the `with` block closes the stream; so does `stream.close()`. The loop ends
    quietly after a close. It raises when the stream cannot go on: the key or plan is
    refused, the server says not to reconnect, or too many attempts in a row failed.
    """

    def __init__(self, inner: S) -> None:
        self._inner: S = inner
        self._lock = threading.Lock()
        self._closed = False
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        # Closes the stream, once: in `close`, or when the stream is dropped without it.
        self._end: Optional[weakref.finalize] = None  # type: ignore[type-arg]

    def _call(self, make: Callable[[], Coroutine[Any, Any, T]]) -> T:
        """Runs a coroutine on the stream's loop and waits for its result in this thread."""
        # Handing work over and closing exclude each other, so a close sees, and ends,
        # everything that was handed over before it.
        with self._lock:
            if self._closed:
                raise StreamClosedError(1000, "", "The stream is closed")
            if self._loop is None:
                self._loop, end = _run_in_thread(self._inner)
                self._end = weakref.finalize(self, end)
            future = asyncio.run_coroutine_threadsafe(make(), self._loop)
        try:
            return future.result()
        except BaseException:
            # Also reached on Ctrl-C in the waiting thread: stop the work on the loop too.
            future.cancel()
            raise

    @property
    def state(self) -> str:
        """`connecting`, `open`, `reconnecting` or `closed`."""
        return self._inner.state

    def opened(self) -> None:
        """Waits until the stream is connected.

        Raises the error that ended the stream if it fails first. Waiting is optional:
        reading the stream connects it just the same.
        """
        self._call(self._inner.opened)

    def close(self) -> None:
        """Closes the stream for good.

        The connection ends with code 1000, a running loop finishes, and messages not yet
        read are dropped. Safe to call more than once, and from any thread.
        """
        with self._lock:
            self._closed = True
        if self._end is None:
            self._inner._shutdown(None)
        else:
            self._end()

    def __enter__(self) -> Any:
        self.opened()
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        self.close()

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> M:
        while True:
            try:
                kind, first, second = self._call(self._inner._next_item)
            except (StreamClosedError, concurrent.futures.CancelledError):
                if self._closed:
                    raise StopIteration from None
                raise
            if kind == "message":
                return first  # type: ignore[no-any-return]
            if kind == "end":
                raise StopIteration
            with contextlib.suppress(Exception):  # The callback's own problem.
                first(second)


class MarketsStream(_SyncStream[MarketsStreamMessage, AsyncMarketsStream]):
    """Live price changes from `/api/v2/ws/markets`, one message per changed price.

    ```python
    with client.stream.markets(sport_ids=[4], market_ids=[1, 2, 3], main_line=True) as stream:
        for message in stream:
            if isinstance(message, MarketPriceMessage):
                price = "closed" if message.data.closed_at else message.data.price
                print(message.data.event_id, message.data.line, price)
    ```
    """


class V1Stream(_SyncStream[V1StreamMessage, AsyncV1Stream]):
    """The legacy V1 stream from `/api/v1/ws`.

    It carries V1 line and score changes, plus V2 price changes unless `v2_prices` is False.
    New integrations should use the V2 streams.
    """


class Subscription:
    """A subscription on the multiplexed stream.

    Attributes:
        id: The subscription's id. Every frame for it carries this id.
        channel: The channel it is subscribed to.
    """

    def __init__(self, stream: MultiplexedStream, id: str, channel: str) -> None:
        self._stream = stream
        self.id = id
        self.channel = channel

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id!r}, channel={self.channel!r})"

    def unsubscribe(self) -> None:
        """Ends the subscription."""
        self._stream.unsubscribe(self.id)

    def snapshot(self, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot. It arrives as `snapshot` frames, then
        `snapshot_complete`."""
        self._stream.snapshot(self.id, **params)

    def resync(self, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot after a gap, while live updates continue."""
        self._stream.resync(self.id, **params)


class MultiplexedStream(_SyncStream[MultiplexedStreamMessage, AsyncMultiplexedStream]):
    """The multiplexed stream from `/api/v2/ws`: several subscriptions over one connection.

    ```python
    with client.stream.multiplexed() as stream:
        stream.subscribe("markets", sport_ids=[4], date="2026-12-06", snapshot=True)
        for frame in stream:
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

    @property
    def last_delta_id(self) -> Optional[str]:
        """The newest market delta position the stream has seen on any message, such as a delta,
        `snapshot_complete` or `resume_complete`.

        It is only a recent position in the feed and can be past changes you have not received,
        so do not resume `client.markets.delta()` from it. Keep your own checkpoint:
        https://docs.therundown.io/api-reference/v2/websocket#catch-up-on-every-change
        """
        return self._inner.last_delta_id

    @property
    def subscription_ids(self) -> List[str]:
        """The ids of the current subscriptions."""
        return self._inner.subscription_ids

    def subscribe(
        self, channel: Channel, *, id: Optional[str] = None, **params: Unpack[SubscriptionParams]
    ) -> Subscription:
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
        made = self._call(lambda: self._inner.subscribe(channel, id=id, **params))
        return Subscription(self, made.id, made.channel)

    def unsubscribe(self, id: str) -> None:
        """Ends a subscription. Does nothing when the id is not subscribed."""
        self._call(lambda: self._inner.unsubscribe(id))

    def snapshot(self, id: str, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot of a subscription.

        The answer arrives in the stream as `snapshot` frames followed by
        `snapshot_complete`, or as a `snapshot_error`.

        Args:
            id: The subscription.
            **params: Overrides for this snapshot alone. The live filters stay as subscribed.
        """
        self._call(lambda: self._inner.snapshot(id, **params))

    def resync(self, id: str, **params: Unpack[SubscriptionParams]) -> None:
        """Asks for a fresh snapshot after a suspected gap, while live updates continue.

        The answer ends with a `resync_ack` frame. Plans limit how often this may be called.
        """
        self._call(lambda: self._inner.resync(id, **params))

    def request_usage(self) -> None:
        """Asks for a usage message now. The server allows one request every 5 seconds."""
        self._call(self._inner.request_usage)


class Streams:
    """The WebSocket streams of the sync client. Reach it as `client.stream`.

    WebSocket access needs an Ultra plan or higher.
    """

    def __init__(self, client: BaseClient) -> None:
        self._streams = AsyncStreams(client)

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
    ) -> MarketsStream:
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
        stream = self._streams.markets(
            sport_ids=sport_ids,
            event_ids=event_ids,
            market_ids=market_ids,
            affiliate_ids=affiliate_ids,
            main_line=main_line,
            include_live=include_live,
            exclude_liquidity_only=exclude_liquidity_only,
            exclude_alternates_affiliate_ids=exclude_alternates_affiliate_ids,
            **options,
        )
        return MarketsStream(stream)

    def multiplexed(self, **options: Unpack[MultiplexedStreamOptions]) -> MultiplexedStream:
        """Opens the multiplexed stream.

        It carries `markets`, `scores`, `plays`, `stats`, `live` and `futures` subscriptions
        over one connection, with snapshots.

        Args:
            **options: Stream options such as `usage_frames`, `on_close` and `on_gap`. See
                `MultiplexedStreamOptions`.
        """
        return MultiplexedStream(self._streams.multiplexed(**options))

    def v1(
        self,
        *,
        affiliate_ids: Optional[IdList] = None,
        sport_ids: Optional[IdList] = None,
        event_ids: Optional[StringList] = None,
        date: Optional[DateInput] = None,
        v2_prices: Optional[bool] = None,
        **options: Unpack[StreamOptions],
    ) -> V1Stream:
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
        stream = self._streams.v1(
            affiliate_ids=affiliate_ids,
            sport_ids=sport_ids,
            event_ids=event_ids,
            date=date,
            v2_prices=v2_prices,
            **options,
        )
        return V1Stream(stream)
