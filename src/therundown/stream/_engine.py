"""The reconnecting WebSocket connection behind every stream.

One reader task owns the socket. It connects, reads every frame as it arrives, keeps the
bookkeeping current (acknowledgements, cursors, gap detection) and reconnects with backoff.
What it reads waits in a bounded buffer until the consumer's loop takes it, and callbacks
travel through the same buffer so they run in stream order, from the consumer's loop.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import math
import random
import time
from collections import deque
from dataclasses import dataclass
from types import TracebackType
from typing import (
    TYPE_CHECKING,
    Any,
    Callable,
    Deque,
    Dict,
    Generic,
    List,
    Mapping,
    Optional,
    Sequence,
    Tuple,
    Type,
    TypeVar,
    Union,
)

import httpx
from websockets.asyncio.client import ClientConnection, connect
from websockets.exceptions import ConnectionClosed, InvalidStatus

from .. import _query as q
from .._errors import (
    APIConnectionError,
    APIError,
    InvalidArgumentError,
    RateLimitError,
    TheRundownError,
)
from .._response import response_info
from ._errors import StreamBufferOverflowError, StreamClosedError

if TYPE_CHECKING:
    from .._base_client import BaseClient

__all__ = [
    "AsyncReconnectingStream",
    "ReconnectOptions",
    "StreamCloseInfo",
    "StreamOpenInfo",
]

M = TypeVar("M")

DEFAULT_HEARTBEAT_TIMEOUT = 45.0
DEFAULT_CONNECT_TIMEOUT = 15.0
DEFAULT_MAX_BUFFERED = 65536
FIRST_CONNECTION_ATTEMPTS = 5
# A connection that lasted this long counts as healthy, so the next wait starts small again.
STABLE_AFTER = 5.0
MAX_UPGRADE_RETRY_AFTER = 120.0
CLOSE_TIMEOUT = 5.0

OPTION_NAMES = (
    "usage_frames",
    "reconnect",
    "heartbeat_timeout",
    "connect_timeout",
    "max_buffered_messages",
    "include_heartbeats",
    "on_open",
    "on_close",
)


@dataclass(frozen=True)
class ReconnectOptions:
    """How a stream reconnects after an unexpected close.

    Attributes:
        initial_delay: The first wait, in seconds. Each later wait doubles.
        max_delay: The longest wait, in seconds.
        max_attempts: How many connection attempts in a row may fail before the stream gives
            up and raises. By default 5 while the stream has never been open, and no limit
            once it has been.
    """

    initial_delay: float = 0.5
    max_delay: float = 30.0
    max_attempts: Optional[int] = None


@dataclass(frozen=True)
class StreamOpenInfo:
    """Passed to `on_open` each time a connection opens.

    Attributes:
        reconnected: False for the first connection of a stream, True for every later one.
    """

    reconnected: bool


@dataclass(frozen=True)
class StreamCloseInfo:
    """Passed to `on_close`: why a connection ended and what the stream does next.

    Attributes:
        code: The WebSocket close code, or 1006 when the connection dropped without one.
        reason: The close reason, such as `max_lifetime:reconnect_normally`. Empty when
            there is none.
        will_reconnect: True when the stream is going to reconnect.
        retry_in: The wait before the next attempt, in seconds. None when the stream ends.
    """

    code: int
    reason: str
    will_reconnect: bool
    retry_in: Optional[float]


# What waits in the buffer: a message for the consumer, or a callback to run in its place in
# the stream.
Item = Tuple[str, Any, Any]
END: Item = ("end", None, None)


def _positive(value: Any, name: str, allow_zero: bool = False) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
        or (value == 0 and not allow_zero)
    ):
        kind = "non-negative" if allow_zero else "positive"
        raise InvalidArgumentError(f"{name} must be a {kind} number")
    return float(value)


def usage_frames_value(value: Any) -> Optional[str]:
    """The `usage_frames` query value: whole seconds, or 0 for off."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InvalidArgumentError("usage_frames must be a whole number of seconds, or 0 for off")
    return str(value)


async def run_callback(callback: Callable[[Any], Any], argument: Any) -> None:
    """Runs a user callback. An error it raises must not break the stream."""
    try:
        result = callback(argument)
        if inspect.isawaitable(result):
            await result
    except asyncio.CancelledError:
        raise
    except Exception:
        pass  # The callback's own problem.


class AsyncReconnectingStream(Generic[M]):
    """A WebSocket stream that reconnects. Read it with `async for`, inside `async with`.

    ```python
    async with stream:
        async for message in stream:
            ...
    ```

    Leaving the `async with` block closes the stream; so does `await stream.close()`. The
    loop ends quietly after a close. It raises when the stream cannot go on: the key or plan
    is refused, the server says not to reconnect, or too many attempts in a row failed.
    """

    def __init__(
        self,
        client: BaseClient,
        path: str,
        query: Sequence[q.QueryEntry],
        options: Mapping[str, Any],
        option_names: Sequence[str] = OPTION_NAMES,
    ) -> None:
        for name in options:
            if name not in option_names:
                raise InvalidArgumentError(
                    f"unknown option {name!r}; the options are {', '.join(option_names)}"
                )
        self._client = client
        self._path = path
        self._query: List[q.QueryEntry] = list(query)
        self._query.append(("usage_frames", usage_frames_value(options.get("usage_frames"))))

        reconnect = options.get("reconnect", True)
        if not isinstance(reconnect, (bool, ReconnectOptions)):
            raise InvalidArgumentError("reconnect must be True, False or a ReconnectOptions")
        self._reconnect = reconnect is not False
        tuning = reconnect if isinstance(reconnect, ReconnectOptions) else ReconnectOptions()
        self._initial_delay = _positive(tuning.initial_delay, "reconnect.initial_delay")
        self._max_delay = _positive(tuning.max_delay, "reconnect.max_delay")
        self._max_attempts: Optional[float] = (
            None
            if tuning.max_attempts is None
            else _positive(tuning.max_attempts, "reconnect.max_attempts")
        )
        self._heartbeat_timeout = _positive(
            options.get("heartbeat_timeout", DEFAULT_HEARTBEAT_TIMEOUT), "heartbeat_timeout", True
        )
        self._connect_timeout = _positive(
            options.get("connect_timeout", DEFAULT_CONNECT_TIMEOUT), "connect_timeout"
        )
        self._max_buffered = int(
            _positive(
                options.get("max_buffered_messages", DEFAULT_MAX_BUFFERED), "max_buffered_messages"
            )
        )
        self._include_heartbeats = options.get("include_heartbeats", False) is True
        self._on_open: Optional[Callable[[StreamOpenInfo], Any]] = options.get("on_open")
        self._on_close: Optional[Callable[[StreamCloseInfo], Any]] = options.get("on_close")
        for name in ("on_open", "on_close"):
            if options.get(name) is not None and not callable(options[name]):
                raise InvalidArgumentError(f"{name} must be callable")

        # Fails here, before any connection, when the client has no key.
        client._stream_target(path, self._query)

        self._state = "connecting"
        self._task: Optional[asyncio.Task[None]] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._wake: Optional[asyncio.Event] = None
        self._ws: Optional[ClientConnection] = None
        self._buffer: Deque[Item] = deque()
        self._buffered_messages = 0
        # Connection attempts in a row that did not give a healthy connection.
        self._failed_attempts = 0
        # Closes in a row since the last healthy connection; sets the backoff.
        self._closes = 0
        self._ever_opened = False
        self._last_error: Optional[BaseException] = None
        self._drop_reason: Optional[str] = None
        self._terminal_error: Optional[BaseException] = None
        self._terminal_raised = False
        self._heartbeat: Optional[asyncio.TimerHandle] = None
        self._open_waiters: List[asyncio.Future[None]] = []

    # ---- public ---------------------------------------------------------------

    @property
    def state(self) -> str:
        """`connecting`, `open`, `reconnecting` or `closed`."""
        return self._state

    async def opened(self) -> None:
        """Waits until the stream is connected.

        Raises the error that ended the stream if it fails first. Waiting is optional:
        reading the stream connects it just the same.
        """
        if self._state == "open":
            return
        if self._state == "closed":
            raise self._terminal_error or StreamClosedError(1000, "", "The stream is closed")
        self._start()
        waiter: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        self._open_waiters.append(waiter)
        await waiter

    async def close(self) -> None:
        """Closes the stream for good.

        The connection ends with code 1000, a running loop finishes, and messages not yet
        read are dropped. Safe to call more than once.
        """
        if self._state != "closed":
            self._shutdown(None)
            self._buffer.clear()
            self._buffered_messages = 0
        ws, self._ws = self._ws, None
        task = self._task
        reading = task is not None and task is not asyncio.current_task() and not task.done()
        if ws is not None:
            try:
                # The reader keeps taking frames off the connection meanwhile, so a busy
                # stream closes at once.
                await ws.close(1000)
            except Exception:
                pass  # Already gone.
        if reading:
            assert task is not None
            if ws is not None:
                # Let the reader see the close and finish by itself.
                await asyncio.wait([task], timeout=CLOSE_TIMEOUT)
            if not task.done():
                task.cancel()
                await asyncio.wait([task])

    async def __aenter__(self) -> Any:
        await self.opened()
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc: Optional[BaseException],
        traceback: Optional[TracebackType],
    ) -> None:
        await self.close()

    def __aiter__(self) -> Any:
        return self

    async def __anext__(self) -> M:
        while True:
            kind, first, second = await self._next_item()
            if kind == "message":
                return first  # type: ignore[no-any-return]
            if kind == "call":
                await run_callback(first, second)
                continue
            raise StopAsyncIteration

    # ---- for subclasses -------------------------------------------------------

    def _handle_frame(self, frame: Dict[str, Any]) -> Optional[M]:
        """Turns a decoded frame into the message to deliver, or None to deliver nothing."""
        raise NotImplementedError

    async def _on_connected(self, reconnected: bool) -> None:
        """Runs each time a connection opens, before any message is delivered."""

    def _on_ended(self, error: Optional[BaseException]) -> None:
        """Runs when the stream ends for good, with the error that ended it, if any."""

    async def _send_json(self, action: Mapping[str, Any]) -> bool:
        """Sends a JSON action. Returns False when the stream is not connected right now."""
        ws = self._ws
        if self._state != "open" or ws is None:
            return False
        try:
            await ws.send(json.dumps(action, separators=(",", ":")))
            return True
        except ConnectionClosed:
            return False

    def _emit_callback(self, callback: Optional[Callable[[Any], Any]], argument: Any) -> None:
        """Queues a callback, so it runs from the consumer's loop in stream order."""
        if callback is not None:
            self._buffer.append(("call", callback, argument))
            self._notify()

    # ---- the consumer side ----------------------------------------------------

    async def _next_item(self) -> Item:
        """The next buffered item. Returns `END` after a close and raises the error that
        ended the stream, once, after everything buffered before it has been read."""
        while True:
            if self._buffer:
                item = self._buffer.popleft()
                if item[0] == "message":
                    self._buffered_messages -= 1
                return item
            if self._state == "closed":
                if self._terminal_error is not None and not self._terminal_raised:
                    self._terminal_raised = True
                    raise self._terminal_error
                return END
            self._start()
            assert self._wake is not None
            self._wake.clear()
            await self._wake.wait()

    def _notify(self) -> None:
        if self._wake is not None:
            self._wake.set()

    def _push(self, message: M) -> None:
        if self._buffered_messages >= self._max_buffered:
            self._fail(StreamBufferOverflowError(self._max_buffered))
            return
        self._buffer.append(("message", message, None))
        self._buffered_messages += 1
        self._notify()

    # ---- the connection -------------------------------------------------------

    def _start(self) -> None:
        """Starts the reader on the running loop, the first time the stream is used."""
        if self._task is not None or self._state == "closed":
            return
        self._loop = asyncio.get_running_loop()
        self._wake = asyncio.Event()
        self._task = self._loop.create_task(self._run())

    async def _run(self) -> None:
        try:
            while self._state != "closed":
                code, reason, upgrade_error, was_open, stable = await self._session()
                if self._state == "closed":
                    return
                delay = self._after_close(code, reason, upgrade_error, was_open, stable)
                if delay is None:
                    return
                await asyncio.sleep(delay)
        except asyncio.CancelledError:
            raise
        except Exception as error:
            # A defect in the SDK must end the stream loudly, never stall it.
            detail = repr(error)
            safe = self._client._redact(detail)
            failure = TheRundownError(f"The stream stopped on an internal error: {safe}")
            failure.__cause__ = error if safe == detail else None
            self._fail(failure)

    async def _session(self) -> Tuple[int, str, Optional[APIError], bool, bool]:
        """Runs one connection from the handshake to its end.

        Returns the close code and reason, the error of a refused handshake, whether the
        connection opened, and whether it stayed open long enough to count as healthy.
        """
        url, headers = self._client._stream_target(self._path, self._query)
        user_agent = None
        for name in list(headers):
            if name.lower() == "user-agent":
                user_agent = headers.pop(name)
        try:
            ws = await connect(
                url,
                additional_headers=headers,
                user_agent_header=user_agent,
                open_timeout=self._connect_timeout,
                close_timeout=CLOSE_TIMEOUT,
                # The server pings every 15 seconds and the heartbeat check below watches for
                # silence, so the client sends no pings of its own.
                ping_interval=None,
                # A snapshot frame can be far larger than the library's default limit of 1 MiB.
                max_size=None,
            )
        except InvalidStatus as refused:
            return 1006, "", self._upgrade_error(refused), False, False
        except asyncio.CancelledError:
            raise
        except Exception as error:
            if isinstance(error, (asyncio.TimeoutError, TimeoutError)):
                self._last_error = APIConnectionError(
                    f"The stream did not connect within {self._connect_timeout:g} seconds"
                )
                return 1006, "connect_timeout", None, False, False
            detail = self._client._redact(str(error)).strip() or type(error).__name__
            self._last_error = APIConnectionError(detail)
            return 1006, "", None, False, False

        if self._state == "closed":
            await self._close_socket(ws)
            return 1000, "", None, False, False
        self._ws = ws
        reconnected = self._ever_opened
        self._ever_opened = True
        self._state = "open"
        self._last_error = None
        self._drop_reason = None
        opened_at = time.monotonic()
        code, reason = 1006, ""
        try:
            self._arm_heartbeat(ws)
            await self._on_connected(reconnected)
            for waiter in self._open_waiters:
                if not waiter.done():
                    waiter.set_result(None)
            self._open_waiters.clear()
            self._emit_callback(self._on_open, StreamOpenInfo(reconnected))
            while self._state != "closed":
                raw = await ws.recv()
                if self._state == "closed":
                    break  # Closed while waiting: this frame is not delivered.
                self._arm_heartbeat(ws)
                self._on_raw(raw)
        except ConnectionClosed as closed:
            if closed.rcvd is not None:
                code, reason = closed.rcvd.code, closed.rcvd.reason
            if self._drop_reason is not None:
                code, reason = 1006, self._drop_reason
        finally:
            self._disarm_heartbeat()
            if self._ws is ws:
                self._ws = None
            await self._close_socket(ws)
        return code, reason, None, True, time.monotonic() - opened_at >= STABLE_AFTER

    async def _close_socket(self, ws: ClientConnection) -> None:
        """Ends a connection with code 1000 and makes sure the socket is released.

        Frames that still arrive are read and dropped while the close completes. Left unread,
        they would fill the receive queue and hold up the closing handshake until it timed out.
        """
        closer = asyncio.ensure_future(ws.close(1000))
        closer.add_done_callback(_retrieve)
        try:
            try:
                while True:
                    await ws.recv()
            except asyncio.CancelledError:
                raise
            except Exception:
                pass  # The connection ended, which is the goal.
            await asyncio.wait([closer])
        except asyncio.CancelledError:
            # Interrupted half way: do not leave the socket open.
            closer.cancel()
            transport = getattr(ws, "transport", None)
            if transport is not None:
                transport.abort()
            raise

    def _upgrade_error(self, refused: InvalidStatus) -> APIError:
        response = refused.response
        body = (response.body or b"").decode("utf-8", "replace")
        # Back to bytes: given text, httpx takes only ASCII and raises on any other header.
        headers = httpx.Headers(
            [
                (name.encode(), value.encode("latin-1", "surrogateescape"))
                for name, value in response.headers.raw_items()
            ]
        )
        info = response_info(response.status_code, self._client._safe_headers(headers), 0)
        return self._client._api_error(body, info, "GET", self._path)

    def _on_raw(self, raw: Union[str, bytes]) -> None:
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "replace")
        try:
            frame = json.loads(raw)
        except ValueError:
            return
        if not isinstance(frame, dict):
            return
        message = self._handle_frame(frame)
        if message is not None:
            self._push(message)

    def _arm_heartbeat(self, ws: ClientConnection) -> None:
        self._disarm_heartbeat()
        if self._heartbeat_timeout == 0 or self._loop is None:
            return
        self._heartbeat = self._loop.call_later(
            self._heartbeat_timeout, self._heartbeat_expired, ws
        )

    def _disarm_heartbeat(self) -> None:
        if self._heartbeat is not None:
            self._heartbeat.cancel()
            self._heartbeat = None

    def _heartbeat_expired(self, ws: ClientConnection) -> None:
        """No frame, not even a heartbeat, for too long: abandon the connection."""
        if self._ws is not ws or self._state != "open":
            return
        self._last_error = APIConnectionError(
            f"No message arrived for {self._heartbeat_timeout:g} seconds, so the connection was dropped"
        )
        self._drop_reason = "heartbeat_timeout"
        ws.transport.abort()

    def _after_close(
        self,
        code: int,
        reason: str,
        upgrade_error: Optional[APIError],
        was_open: bool,
        stable: bool,
    ) -> Optional[float]:
        """Decides what follows a closed connection: the wait before the next attempt, or
        None after ending the stream."""
        # A connection that stayed open was healthy: its loss starts a new count.
        healthy = was_open and stable
        if healthy:
            self._closes = 0
            self._failed_attempts = 0
        delay: Optional[float] = None
        ending: Optional[BaseException] = None
        if upgrade_error is not None:
            status = upgrade_error.status
            limit_reached = isinstance(upgrade_error, RateLimitError) and (
                upgrade_error.limit_type in ("daily", "monthly")
            )
            if (400 <= status < 500 and status not in (408, 429)) or limit_reached:
                ending = upgrade_error
            elif status == 429 and not self._ever_opened:
                # A first connection over the plan's connection cap will not fix itself.
                ending = upgrade_error
            elif upgrade_error.response.retry_after is not None:
                wait = upgrade_error.response.retry_after
                if wait > MAX_UPGRADE_RETRY_AFTER:
                    ending = upgrade_error
                else:
                    delay = wait + random.random() * 0.25
            self._last_error = upgrade_error
        elif "do_not_reconnect" in reason:
            ending = StreamClosedError(code, reason)
        if ending is None and not self._reconnect:
            ending = upgrade_error or self._closed_error(code, reason)
        if ending is None:
            self._closes += 1
            if not healthy:
                self._failed_attempts += 1
            limit = self._max_attempts
            if limit is None:
                limit = math.inf if self._ever_opened else FIRST_CONNECTION_ATTEMPTS
            if self._failed_attempts >= limit:
                ending = upgrade_error or self._closed_error(code, reason, self._failed_attempts)
        if ending is not None:
            self._emit_callback(self._on_close, StreamCloseInfo(code, reason, False, None))
            self._fail(ending)
            return None
        if delay is None:
            immediate = reason.endswith(":reconnect_normally") or reason.startswith(
                "server_draining"
            )
            if immediate and was_open:
                delay = random.random() * 0.25
            else:
                delay = self._backoff(self._closes)
        self._state = "reconnecting"
        self._emit_callback(self._on_close, StreamCloseInfo(code, reason, True, delay))
        return delay

    def _backoff(self, attempt: int) -> float:
        base = min(self._max_delay, self._initial_delay * 2 ** max(0, attempt - 1))
        return float(base * (0.75 + random.random() * 0.5))

    def _closed_error(
        self, code: int, reason: str, attempts: Optional[int] = None
    ) -> TheRundownError:
        cause = self._last_error
        text = "" if cause is None else self._client._redact(str(cause)).strip()
        detail = f": {text}" if text else ""
        failure: TheRundownError
        counted = "1 attempt" if attempts == 1 else f"{attempts} attempts"
        if not self._ever_opened:
            tried = "" if attempts is None else f" after {counted}"
            failure = APIConnectionError(
                f"Could not open the stream{tried}{detail}. Check the API key and that the plan "
                "includes WebSocket access."
            )
        elif attempts is None:
            failure = StreamClosedError(code, reason)
        else:
            shown = f" ({reason})" if reason else ""
            failure = StreamClosedError(
                code,
                reason,
                f"The stream closed with code {code}{shown} and could not be restored in "
                f"{counted}{detail}",
            )
        return failure

    def _fail(self, error: BaseException) -> None:
        """Ends the stream with an error. Messages already received can still be read first."""
        if self._state == "closed":
            return
        self._terminal_error = error
        self._shutdown(error)

    def _shutdown(self, error: Optional[BaseException]) -> None:
        self._state = "closed"
        self._disarm_heartbeat()
        closed = error or StreamClosedError(1000, "", "The stream was closed before it connected")
        for waiter in self._open_waiters:
            if not waiter.done():
                waiter.set_exception(closed)
                # The waiter may have been abandoned; do not log its error at garbage collection.
                waiter.add_done_callback(_retrieve)
        self._open_waiters.clear()
        self._on_ended(error)
        self._notify()


def _retrieve(future: asyncio.Future[Any]) -> None:
    if not future.cancelled():
        future.exception()
