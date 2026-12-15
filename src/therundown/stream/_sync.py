"""The sync streams.

Each one drives the matching async stream on an event loop of its own, in a daemon thread,
so the two share every rule: reconnects, resubscription, buffering and errors. Callbacks run
in the thread that reads the stream, never in the background thread.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import threading
import weakref
from types import TracebackType
from typing import Any, Callable, Coroutine, Generic, List, Optional, Set, Type, TypeVar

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


class _LoopThread:
    """An event loop on a daemon thread, used by one stream."""

    def __init__(self) -> None:
        self.loop = asyncio.new_event_loop()
        self._futures: Set[concurrent.futures.Future[Any]] = set()
        self._lock = threading.Lock()
        self._stopped = False
        self._thread = threading.Thread(target=self._main, name="therundown-stream", daemon=True)
        self._thread.start()

    def _main(self) -> None:
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_forever()
        finally:
            try:
                self._cancel_remaining()
                # Name lookups run in the loop's own worker threads; let them go too.
                self.loop.run_until_complete(self.loop.shutdown_default_executor())
            finally:
                self.loop.close()

    def _cancel_remaining(self) -> None:
        """Cancels the work still on the loop and lets its connections close."""
        for _ in range(5):
            # A turn of the loop first: work handed over just before the stop becomes a task,
            # and a connection that was just dropped gets to release its socket.
            self.loop.run_until_complete(asyncio.sleep(0))
            pending = asyncio.all_tasks(self.loop)
            if not pending:
                return
            for task in pending:
                task.cancel()
            self.loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))

    def run(self, coroutine: Coroutine[Any, Any, T]) -> T:
        """Runs a coroutine on the loop and waits for its result in the calling thread."""
        # Handing work over and stopping exclude each other, so a stop always sees, and
        # cancels, everything that was handed over before it.
        with self._lock:
            future: Optional[concurrent.futures.Future[T]] = None
            if not self._stopped:
                try:
                    future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
                except RuntimeError:
                    pass  # The loop is gone.
            if future is None:
                coroutine.close()
                raise StreamClosedError(1000, "", "The stream is closed")
            self._futures.add(future)
        try:
            return future.result()
        except BaseException:
            # Also reached on Ctrl-C in the waiting thread: stop the work on the loop too.
            future.cancel()
            raise
        finally:
            with self._lock:
                self._futures.discard(future)

    def stop(self) -> None:
        with self._lock:
            self._stopped = True
        if self._thread.is_alive():
            try:
                self.loop.call_soon_threadsafe(self.loop.stop)
            except RuntimeError:
                pass  # The loop closed in the meantime.
            if threading.current_thread() is not self._thread:
                self._thread.join(timeout=10)
        with self._lock:
            futures = list(self._futures)
        for future in futures:
            future.cancel()


def _abandon(runner: _LoopThread, inner: AsyncReconnectingStream[Any]) -> None:
    """Closes a stream that was dropped without `close()`, so it does not hold a connection."""
    try:
        asyncio.run_coroutine_threadsafe(inner.close(), runner.loop).result(timeout=5)
    except BaseException:
        pass
    runner.stop()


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
        self._runner: Optional[_LoopThread] = None
        self._lock = threading.Lock()
        self._closed = False
        self._finalizer: Optional[weakref.finalize] = None  # type: ignore[type-arg]

    def _call(self, make: Callable[[], Coroutine[Any, Any, T]]) -> T:
        with self._lock:
            if self._closed:
                raise StreamClosedError(1000, "", "The stream is closed")
            if self._runner is None:
                self._runner = _LoopThread()
                self._finalizer = weakref.finalize(self, _abandon, self._runner, self._inner)
            runner = self._runner
        return runner.run(make())

    @property
    def state(self) -> str:
        """`connecting`, `open`, `reconnecting` or `closed`."""
        return "closed" if self._closed else self._inner.state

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
            if self._closed:
                return
            self._closed = True
            runner, self._runner = self._runner, None
            finalizer, self._finalizer = self._finalizer, None
        if finalizer is not None:
            finalizer.detach()
        if runner is None:
            self._inner._shutdown(None)
            return
        try:
            runner.run(self._inner.close())
        except Exception:
            pass  # Closing must not raise.
        finally:
            runner.stop()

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
            if self._closed:
                raise StopIteration
            try:
                kind, first, second = self._call(self._inner._next_item)
            except concurrent.futures.CancelledError:
                raise StopIteration from None
            except StreamClosedError:
                if self._closed:
                    raise StopIteration from None
                raise
            if kind == "message":
                return first  # type: ignore[no-any-return]
            if kind == "call":
                try:
                    first(second)
                except Exception:
                    pass  # The callback's own problem.
                continue
            raise StopIteration


class MarketsStream(_SyncStream[MarketsStreamMessage, AsyncMarketsStream]):
    """Live price changes from `/api/v2/ws/markets`, one message per changed price.

    ```python
    with client.stream.markets(sport_ids=[4], market_ids=[1, 2, 3], main_line=True) as stream:
        for message in stream:
            if isinstance(message, MarketPriceMessage):
                print(message.data.event_id, message.data.line, message.data.price)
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
                print(frame.data.data.line, frame.data.data.price)
    ```

    After a reconnect the stream subscribes again by itself. A `plays` subscription with
    `event_ids` resumes from the last play it delivered, so no play is lost.
    """

    @property
    def last_delta_id(self) -> Optional[str]:
        """The newest position in the market delta feed that the stream has seen.

        After a reconnect, pass it to `client.markets.delta(last_id=...)` to fetch the price
        changes you missed.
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
