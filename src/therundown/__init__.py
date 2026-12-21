"""The official Python SDK for TheRundown sports data API.

```python
from therundown import TheRundown

client = TheRundown()  # reads THERUNDOWN_API_KEY
for sport in client.sports.list().data.sports or []:
    print(sport.sport_id, sport.sport_name)
```

`TheRundown` is the sync client and `AsyncTheRundown` the async one. The response types are
in `therundown.models`, the parameter value types in `therundown.types` and everything about
the WebSocket streams in `therundown.stream`.

Documentation: https://docs.therundown.io
"""

from __future__ import annotations

from . import models, stream, types
from ._client import AsyncTheRundown, TheRundown
from ._errors import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InvalidArgumentError,
    MissingAPIKeyError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    TheRundownError,
    UnexpectedResponseError,
)
from ._models import Model
from ._query import DateInput, DateTimeInput, IdList, StringList
from ._response import APIResult, ResponseInfo
from ._types import RetryOptions
from ._version import __version__
from .stream import (
    ReconnectOptions,
    ResumeFailure,
    StreamActionError,
    StreamBufferOverflowError,
    StreamClosedError,
    StreamCloseInfo,
    StreamGap,
    StreamOpenInfo,
)

__all__ = [
    "APIConnectionError",
    "APIError",
    "APIResult",
    "APITimeoutError",
    "AsyncTheRundown",
    "AuthenticationError",
    "BadRequestError",
    "DateInput",
    "DateTimeInput",
    "IdList",
    "InvalidArgumentError",
    "MissingAPIKeyError",
    "Model",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "ReconnectOptions",
    "ResponseInfo",
    "ResumeFailure",
    "RetryOptions",
    "ServerError",
    "StreamActionError",
    "StreamBufferOverflowError",
    "StreamCloseInfo",
    "StreamClosedError",
    "StreamGap",
    "StreamOpenInfo",
    "StringList",
    "TheRundown",
    "TheRundownError",
    "UnexpectedResponseError",
    "__version__",
    "models",
    "stream",
    "types",
]
