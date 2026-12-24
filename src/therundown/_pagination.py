"""Walks cursor-paged endpoints."""

from __future__ import annotations

from typing import Any, AsyncIterator, Awaitable, Callable, Iterator, Optional, Sequence, TypeVar

Page = TypeVar("Page")
Item = TypeVar("Item")


def paginate(
    fetch_page: Callable[[Optional[str]], Page],
    items: Callable[[Page], Sequence[Item]],
    next_cursor: Callable[[Page], Optional[str]],
    start: Optional[str] = None,
) -> Iterator[Item]:
    """Yields every item of a cursor-paged endpoint.

    It stops when a page has no next cursor, or gives a cursor it already used: the one it
    started from counts. A page without items does not stop it, because the API can leave a
    page empty while more items follow.
    """
    seen: set[str] = {start} if start else set()
    cursor = start
    while True:
        page = fetch_page(cursor)
        batch = items(page)
        yield from batch
        following = next_cursor(page)
        if not following or following in seen:
            return
        seen.add(following)
        cursor = following


async def paginate_async(
    fetch_page: Callable[[Optional[str]], Awaitable[Page]],
    items: Callable[[Page], Sequence[Item]],
    next_cursor: Callable[[Page], Optional[str]],
    start: Optional[str] = None,
) -> AsyncIterator[Item]:
    """The async form of `paginate`."""
    seen: set[str] = {start} if start else set()
    cursor = start
    while True:
        page = await fetch_page(cursor)
        batch = items(page)
        for item in batch:
            yield item
        following = next_cursor(page)
        if not following or following in seen:
            return
        seen.add(following)
        cursor = following


def dig(value: Any, *names: str) -> Optional[str]:
    """Follows attribute names into a model and returns the text found there, or None."""
    for name in names:
        value = getattr(value, name, None)
    return value if isinstance(value, str) else None


def last_item_cursor(items: Optional[Sequence[Any]], field: str) -> Optional[str]:
    """The cursor for endpoints that page by the last item of the previous page."""
    return dig(items[-1], field) if items else None
