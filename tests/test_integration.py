"""Live checks that call the real API. They only read data, and a normal test run leaves them out.

    THERUNDOWN_API_KEY=... pytest -m integration

The stream checks need a plan with streams.
"""

from __future__ import annotations

import itertools
import os
from typing import Iterator

import pytest

from therundown import APIError, AsyncTheRundown, AuthenticationError, TheRundown
from therundown.stream import (
    EventsSnapshotFrame,
    MarketPriceMessage,
    SnapshotCompleteFrame,
    SnapshotErrorFrame,
    UnknownFrame,
)

pytestmark = pytest.mark.integration

NFL = 2
NBA = 4

# The suite clears the key variables around every test, so keep the key pytest started with.
API_KEY = os.environ.get("THERUNDOWN_API_KEY")


@pytest.fixture
def client() -> Iterator[TheRundown]:
    with TheRundown(API_KEY) as value:
        yield value


def game_day(client: TheRundown) -> str:
    """A date with NBA games."""
    return str((client.sports.dates(NBA).data.dates or [])[0])[:10]


def test_lists_with_the_key_in_the_url() -> None:
    with TheRundown(API_KEY, auth="query") as client:
        assert client.sports.list().data.sports
        assert client.sports.teams(NBA).data.teams
        assert client.markets.list().data
        assert client.reference.affiliates().data.affiliates


def test_events_their_prices_and_the_changes_since(client: TheRundown) -> None:
    result = client.events.list(NBA, game_day(client), market_ids=[1, 2, 3], main_line=True)
    assert result.response.datapoints is not None
    assert result.response.request_id
    assert {event.sport_id for event in result.data.events or []} == {NBA}
    assert result.data.meta and result.data.meta.delta_last_id
    client.markets.delta(last_id=result.data.meta.delta_last_id)


def test_futures_page_by_page(client: TheRundown) -> None:
    ids = [item.event_id for item in itertools.islice(client.futures.list_all(NFL, limit=5), 12)]
    assert len(ids) > 5, "one page only"
    assert all(ids)
    assert len(set(ids)) == len(ids)


def test_errors(client: TheRundown) -> None:
    with TheRundown("not-a-real-key") as wrong, pytest.raises(AuthenticationError):
        wrong.events.get("evt-1")
    with pytest.raises(APIError) as raised:
        client.events.get("no-such-event")
    assert raised.value.status in (400, 404)
    assert raised.value.request_id


def test_streams(client: TheRundown) -> None:
    """One after the other, because a plan may allow only one open stream."""
    with client.stream.markets() as prices:
        assert isinstance(next(iter(prices)), MarketPriceMessage)
        assert prices.state == "open"
    assert prices.state == "closed"
    with client.stream.v1() as lines:
        assert not isinstance(next(iter(lines)), UnknownFrame)
    kinds = []
    with client.stream.multiplexed() as scores:
        scores.subscribe("scores", sport_ids=[NBA], date=game_day(client), snapshot=True)
        for frame in scores:
            kinds.append(type(frame))
            if isinstance(frame, (SnapshotCompleteFrame, SnapshotErrorFrame)):
                break
    assert EventsSnapshotFrame in kinds
    assert UnknownFrame not in kinds
    assert kinds[-1] is SnapshotCompleteFrame


async def test_the_async_client() -> None:
    async with AsyncTheRundown(API_KEY) as client:
        ids = set()
        async for competition in client.futures.list_all(NFL, limit=5):
            ids.add(competition.event_id)
            if len(ids) == 7:
                break
        assert len(ids) == 7
        async with client.stream.markets() as prices:
            async for message in prices:
                assert isinstance(message, MarketPriceMessage)
                break
