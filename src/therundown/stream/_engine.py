"""The reconnecting WebSocket connection behind every stream.

One reader task owns the socket. It connects, reads every frame as it arrives, keeps the
bookkeeping current (acknowledgements, cursors, gap detection) and reconnects with backoff.
What it reads waits in a bounded buffer until the consumer's loop takes it, and callbacks
travel through the same buffer so they run in stream order, from the consumer's loop.
"""

from __future__ import annotations

import asyncio
import contextlib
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
from .._retry import backoff
from ._errors import StreamBufferOverflowError, StreamClosedError
from .messages import frame_type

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
        for name in ("on_open", "on_close", "on_gap"):
            if options.get(name) is not None and not callable(options[name]):
                raise InvalidArgumentError(f"{name} must be callable")

        # Fails here, before any connection, when the client has no key.
        client._stream_target(path, self._query)

        self._state = "connecting"
        self._task: Optional[asyncio.Task[None]] = None
        # Set when the buffer or the state changes.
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
        self._terminal_error: Optional[BaseException] = None
        self._terminal_raised = False
        self._heartbeat: Optional[asyncio.TimerHandle] = None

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
        problem = "The stream is closed"
        while self._state != "open":
            if self._state == "closed":
                raise self._terminal_error or StreamClosedError(1000, "", problem)
            await self._change()
            problem = "The stream was closed before it connected"

    async def close(self) -> None:
        """Closes the stream for good.

        The connection ends with code 1000, a running loop finishes, and messages not yet
        read are dropped. Safe to call more than once.
        """
        # A second call waits for the first, so that the connection still ends with code 1000.
        again = self._state == "closed" and self._terminal_error is None
        if self._state != "closed":
            self._shutdown(None)
            self._buffer.clear()
        if self._task is not None:
            if not again:
                self._task.cancel()
            await asyncio.wait([self._task])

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
            if kind == "end":
                raise StopAsyncIteration
            with contextlib.suppress(Exception):  # The callback's own problem.
                result = first(second)
                if inspect.isawaitable(result):
                    await result

    # ---- for subclasses -------------------------------------------------------

    def _handle_frame(self, frame: Dict[str, Any]) -> M:
        """Turns a decoded frame into the message to deliver."""
        raise NotImplementedError

    async def _on_connected(self, reconnected: bool) -> None:
        """Runs each time a connection opens, before any message is delivered."""

    def _on_ended(self, error: Optional[BaseException]) -> None:
        """Runs when the stream ends for good, with the error that ended it, if any."""

    async def _send_json(self, action: Mapping[str, Any]) -> bool:
        """Sends a JSON action. Returns False when the stream is not connected right now."""
        if self._ws is None:
            return False
        try:
            await self._ws.send(json.dumps(action, separators=(",", ":")))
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
            await self._change()

    async def _change(self) -> None:
        """Waits until the buffer or the state changes. The first wait starts the stream."""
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
        self._wake = asyncio.Event()
        self._task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        try:
            while True:
                ended = await self._session()
                delay = None if self._state == "closed" else self._after_close(*ended)
                if delay is None:
                    return
                await asyncio.sleep(delay)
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
        try:
            ws = await connect(
                url,
                additional_headers=headers,
                user_agent_header=None,  # It is one of the headers above.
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
        except (asyncio.TimeoutError, TimeoutError):
            self._last_error = APIConnectionError(
                f"The stream did not connect within {self._connect_timeout:g} seconds"
            )
            return 1006, "connect_timeout", None, False, False
        except Exception as error:
            detail = self._client._redact(str(error)).strip() or type(error).__name__
            self._last_error = APIConnectionError(detail)
            return 1006, "", None, False, False

        self._ws = ws
        reconnected = self._ever_opened
        self._ever_opened = True
        self._state = "open"
        self._last_error = None
        opened_at = time.monotonic()
        code, reason = 1006, ""
        try:
            self._arm_heartbeat(ws)
            await self._on_connected(reconnected)
            self._notify()
            self._emit_callback(self._on_open, StreamOpenInfo(reconnected))
            while self._state != "closed":
                raw = await ws.recv()
                self._arm_heartbeat(ws)
                self._on_raw(raw)
        except ConnectionClosed as closed:
            if closed.rcvd is not None:
                code, reason = closed.rcvd.code, closed.rcvd.reason
            elif self._last_error is not None:
                reason = "heartbeat_timeout"  # The only error an open connection sets.
        finally:
            self._disarm_heartbeat()
            self._ws = None
            await self._close_socket(ws)
        return code, reason, None, True, time.monotonic() - opened_at >= STABLE_AFTER

    async def _close_socket(self, ws: ClientConnection) -> None:
        """Ends a connection with code 1000 and makes sure the socket is released.

        Frames that still arrive are read and dropped while the close completes. Left unread,
        they would fill the receive queue and hold up the closing handshake until it timed out.
        """

        async def drain() -> None:
            while True:
                await ws.recv()

        try:
            await asyncio.gather(ws.close(1000), drain(), return_exceptions=True)
        except asyncio.CancelledError:
            # Interrupted half way: do not leave the socket open.
            ws.transport.abort()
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
        try:
            frame = json.loads(raw)
        except ValueError:
            return
        if isinstance(frame, dict) and (
            self._include_heartbeats or frame_type(frame) != "heartbeat"
        ):
            self._push(self._handle_frame(frame))

    def _arm_heartbeat(self, ws: ClientConnection) -> None:
        self._disarm_heartbeat()
        if self._heartbeat_timeout > 0:
            self._heartbeat = asyncio.get_running_loop().call_later(
                self._heartbeat_timeout, self._heartbeat_expired, ws
            )

    def _disarm_heartbeat(self) -> None:
        if self._heartbeat is not None:
            self._heartbeat.cancel()

    def _heartbeat_expired(self, ws: ClientConnection) -> None:
        """No frame, not even a heartbeat, for too long: abandon the connection."""
        self._last_error = APIConnectionError(
            f"No message arrived for {self._heartbeat_timeout:g} seconds, so the connection was dropped"
        )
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
        if stable:
            # It was healthy, so its loss starts a new count.
            self._closes = self._failed_attempts = 0
        else:
            self._failed_attempts += 1
        self._closes += 1
        limit = self._max_attempts
        if limit is None:
            limit = math.inf if self._ever_opened else FIRST_CONNECTION_ATTEMPTS

        delay: Optional[float] = None
        ending: Optional[TheRundownError] = None
        if upgrade_error is not None:
            wait = upgrade_error.response.retry_after
            if isinstance(upgrade_error, RateLimitError):
                # A first connection over the plan's connection cap will not fix itself.
                final = not self._ever_opened or upgrade_error.limit_type in ("daily", "monthly")
            else:
                final = 400 <= upgrade_error.status < 500 and upgrade_error.status != 408
            if final or (wait is not None and wait > MAX_UPGRADE_RETRY_AFTER):
                ending = upgrade_error
            elif wait is not None:
                delay = wait + random.random() * 0.25
        elif "do_not_reconnect" in reason:
            ending = StreamClosedError(code, reason)
        elif reason.endswith(":reconnect_normally") or reason.startswith("server_draining"):
            delay = random.random() * 0.25
        if ending is None and not self._reconnect:
            ending = upgrade_error or self._closed_error(code, reason)
        if ending is None and self._failed_attempts >= limit:
            ending = upgrade_error or self._closed_error(code, reason, self._failed_attempts)
        if ending is not None:
            self._emit_callback(self._on_close, StreamCloseInfo(code, reason, False, None))
            self._fail(ending)
            return None
        if delay is None:
            delay = backoff(self._closes, self._initial_delay, self._max_delay)
        self._state = "reconnecting"
        self._emit_callback(self._on_close, StreamCloseInfo(code, reason, True, delay))
        return delay

    def _closed_error(
        self, code: int, reason: str, attempts: Optional[int] = None
    ) -> TheRundownError:
        cause = "" if self._last_error is None else f": {self._last_error}"
        counted = "1 attempt" if attempts == 1 else f"{attempts} attempts"
        if not self._ever_opened:
            tried = "" if attempts is None else f" after {counted}"
            return APIConnectionError(
                f"Could not open the stream{tried}{cause}. Check the API key and that the plan "
                "includes WebSocket access."
            )
        if attempts is None:
            return StreamClosedError(code, reason)
        shown = f" ({reason})" if reason else ""
        return StreamClosedError(
            code,
            reason,
            f"The stream closed with code {code}{shown} and could not be restored in "
            f"{counted}{cause}",
        )

    def _fail(self, error: BaseException) -> None:
        """Ends the stream with an error. Messages already received can still be read first."""
        if self._state == "closed":
            return
        self._terminal_error = error
        self._shutdown(error)

    def _shutdown(self, error: Optional[BaseException]) -> None:
        self._state = "closed"
        self._on_ended(error)
        self._notify()
