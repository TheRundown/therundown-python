"""The base of the generated resource classes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._query import segment

if TYPE_CHECKING:
    from ._client import AsyncTheRundown, TheRundown


class SyncResource:
    """The base of every resource of the sync client."""

    def __init__(self, client: Any) -> None:
        self._client: TheRundown = client


class AsyncResource:
    """The base of every resource of the async client."""

    def __init__(self, client: Any) -> None:
        self._client: AsyncTheRundown = client


def path(template: str, *values: Any) -> str:
    """Fills a path template. Each value becomes one encoded path segment."""
    return template.format(*(segment(value) for value in values))
