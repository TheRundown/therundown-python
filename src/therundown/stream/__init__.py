"""The WebSocket streams: live prices, scores, plays and statistics.

Open one from a client: `client.stream.markets()`, `client.stream.multiplexed()` or
`client.stream.v1()`. The message types are in `therundown.stream.messages` and the payloads
they carry are in `therundown.stream.payloads`; both are exported from here too.
"""

from __future__ import annotations

from ._engine import ReconnectOptions, StreamCloseInfo, StreamOpenInfo
from ._errors import StreamActionError, StreamBufferOverflowError, StreamClosedError
from ._streams import (
    AsyncMarketsStream,
    AsyncMultiplexedStream,
    AsyncStreams,
    AsyncSubscription,
    AsyncV1Stream,
    Channel,
    MultiplexedStreamOptions,
    ResumeFailure,
    ResumeParams,
    StreamGap,
    StreamOptions,
    SubscriptionParams,
)
from ._sync import MarketsStream, MultiplexedStream, Streams, Subscription, V1Stream
from .messages import *  # noqa: F403
from .messages import __all__ as _messages
from .payloads import *  # noqa: F403
from .payloads import __all__ as _payloads

__all__ = [
    "AsyncMarketsStream",
    "AsyncMultiplexedStream",
    "AsyncStreams",
    "AsyncSubscription",
    "AsyncV1Stream",
    "Channel",
    "MarketsStream",
    "MultiplexedStream",
    "MultiplexedStreamOptions",
    "ReconnectOptions",
    "ResumeFailure",
    "ResumeParams",
    "StreamActionError",
    "StreamBufferOverflowError",
    "StreamCloseInfo",
    "StreamClosedError",
    "StreamGap",
    "StreamOpenInfo",
    "StreamOptions",
    "Streams",
    "Subscription",
    "SubscriptionParams",
    "V1Stream",
    *_messages,
    *_payloads,
]
