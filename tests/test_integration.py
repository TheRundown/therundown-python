"""Integration smoke test: calls the live API.

It is deselected by default and needs a key:

    THERUNDOWN_API_KEY=... pytest -m integration

It reads data, opens one WebSocket connection at a time and closes it as soon as each check is
done. The stream checks are skipped when the key's plan has no WebSocket access.
"""

from __future__ import annotations

import os
from datetime import date
from typing import Iterator, List

import pytest

from therundown import (
    APIError,
    AsyncTheRundown,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
    TheRundown,
)
from therundown.stream import (
    EventsSnapshotFrame,
    MarketPriceMessage,
    SnapshotCompleteFrame,
    SnapshotErrorFrame,
    SubscribedFrame,
    UsageMessage,
)

pytestmark = pytest.mark.integration

NBA = 4
NFL = 2


# The suite clears the key variables around every test, so keep the key pytest started with.
_KEY_AT_START = os.environ.get("THERUNDOWN_API_KEY", "")


@pytest.fixture(scope="module")
def api_key() -> str:
    if not _KEY_AT_START:
        pytest.skip("THERUNDOWN_API_KEY is not set")
    return _KEY_AT_START


@pytest.fixture
def client(api_key: str) -> Iterator[TheRundown]:
    with TheRundown(api_key) as value:
        yield value


def test_lists_sports_without_a_key() -> None:
    with TheRundown() as keyless:
        assert keyless.has_api_key is False
        result = keyless.sports.list()
    assert result.response.status == 200
    sports = result.data.sports or []
    assert sports
    assert isinstance(sports[0].sport_id, int)
    assert isinstance(sports[0].sport_name, str)


def test_gets_events_with_markets_and_usage_headers(client: TheRundown) -> None:
    result = client.events.list(NBA, date.today(), market_ids=[1, 2, 3], main_line=True)
    assert result.response.status == 200
    assert isinstance(result.response.tier, str)
    assert isinstance(result.response.datapoints, int)
    assert isinstance(result.response.request_id, str)
    for event in result.data.events or []:
        assert isinstance(event.event_id, str)
        assert event.sport_id == NBA


def test_accepts_the_key_as_a_query_parameter(api_key: str) -> None:
    with TheRundown(api_key, auth="query") as query_client:
        result = query_client.sports.dates(NBA)
    assert result.response.status == 200
    assert isinstance(result.data.dates, list)


def test_pages_through_futures(client: TheRundown) -> None:
    seen: List[str] = []
    for competition in client.futures.list_all(NFL, limit=5):
        assert isinstance(competition.event_id, str)
        assert competition.event_id not in seen
        seen.append(competition.event_id)
        if len(seen) >= 12:
            break
    assert seen


def test_lists_market_definitions_sportsbooks_and_teams(client: TheRundown) -> None:
    assert len(client.markets.list().data) > 0
    assert client.reference.affiliates().data.affiliates
    assert client.sports.teams(NBA).data.teams


def test_rejects_a_key_that_is_not_valid() -> None:
    with TheRundown("sdk-integration-test-invalid-key", max_retries=0) as bad:
        with pytest.raises(AuthenticationError) as raised:
            bad.events.list(NBA, date.today())
    assert raised.value.status == 401


def test_reports_an_unknown_event_with_a_request_id(client: TheRundown) -> None:
    with pytest.raises(APIError) as raised:
        client.events.get("sdk-integration-test-no-such-event")
    assert raised.value.status in (400, 404)
    assert isinstance(raised.value.message, str)
    assert isinstance(raised.value.request_id, str)


async def test_async_client_gets_events(api_key: str) -> None:
    async with AsyncTheRundown(api_key) as async_client:
        result = await async_client.events.list(NBA, date.today(), market_ids=[1], main_line=True)
        pages = 0
        async for competition in async_client.futures.list_all(NFL, limit=5):
            assert isinstance(competition.event_id, str)
            pages += 1
            if pages >= 7:
                break
    assert result.response.status == 200
    assert pages > 0


def test_markets_stream_opens_and_closes(client: TheRundown) -> None:
    try:
        # Prices move all day; a usage message arrives within 15 seconds in any case.
        with client.stream.markets(usage_frames=15, reconnect=False) as stream:
            assert stream.state == "open"
            first = next(iter(stream))
            assert isinstance(first, (MarketPriceMessage, UsageMessage))
    except (PermissionDeniedError, RateLimitError) as error:
        pytest.skip(f"stream not available for this key: {error.message}")
    assert stream.state == "closed"


def test_multiplexed_stream_subscribes_and_receives_a_snapshot(client: TheRundown) -> None:
    kinds: List[type] = []
    try:
        with client.stream.multiplexed(reconnect=False) as stream:
            subscription = stream.subscribe(
                "scores", sport_ids=[NBA], date=date.today(), snapshot=True
            )
            assert subscription.channel == "scores"
            for frame in stream:
                kinds.append(type(frame))
                if isinstance(frame, (SnapshotCompleteFrame, SnapshotErrorFrame)):
                    break
                assert len(kinds) < 500, "the snapshot ends"
    except (PermissionDeniedError, RateLimitError) as error:
        pytest.skip(f"stream not available for this key: {error.message}")
    assert SubscribedFrame in kinds
    assert EventsSnapshotFrame in kinds
    assert kinds[-1] is SnapshotCompleteFrame


async def test_async_markets_stream(api_key: str) -> None:
    async with AsyncTheRundown(api_key) as async_client:
        try:
            async with async_client.stream.markets(usage_frames=15, reconnect=False) as stream:
                async for message in stream:
                    assert isinstance(message, (MarketPriceMessage, UsageMessage))
                    break
        except (PermissionDeniedError, RateLimitError) as error:
            pytest.skip(f"stream not available for this key: {error.message}")
    assert stream.state == "closed"
