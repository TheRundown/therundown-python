"""Errors raised by the WebSocket streams."""

from __future__ import annotations

from typing import Optional

from .._errors import TheRundownError

__all__ = ["StreamActionError", "StreamBufferOverflowError", "StreamClosedError"]


class StreamClosedError(TheRundownError):
    """The server closed a stream and the SDK will not reconnect.

    Either the close reason says not to (`quota_exceeded`, `account_suspended`,
    `credential_revoked`), reconnecting is turned off, or too many attempts in a row failed.

    Attributes:
        code: The WebSocket close code, or 1006 when the connection dropped without one.
        reason: The close reason, such as `quota_exceeded:do_not_reconnect_until_reset`.
    """

    def __init__(self, code: int, reason: str, message: Optional[str] = None) -> None:
        if message is None:
            detail = f" ({reason})" if reason else ""
            message = f"The stream closed with code {code}{detail} and will not reconnect"
        super().__init__(message)
        self.code = code
        self.reason = reason


class StreamBufferOverflowError(TheRundownError):
    """Messages arrived faster than the loop read them and the buffer filled.

    The stream is closed. The messages that were already buffered can still be read; this
    error is raised after the last of them.

    Attributes:
        limit: The buffer size that was exceeded.
    """

    def __init__(self, limit: int) -> None:
        super().__init__(
            f"More than {limit} stream messages were waiting to be read. Read faster, filter "
            "the stream, or raise max_buffered_messages."
        )
        self.limit = limit


class StreamActionError(TheRundownError):
    """The server refused a subscription or another action on the multiplexed stream.

    Attributes:
        code: The server's machine-readable code, such as `forbidden` or
            `subscription_limit`. None when the SDK itself refused the action.
        id: The subscription the action was about.
    """

    def __init__(self, message: str, code: Optional[str], id: Optional[str]) -> None:
        super().__init__(message)
        self.code = code
        self.id = id
