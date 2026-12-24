"""The methods that go through every page."""

from __future__ import annotations

import re

import pytest


def page(event_ids, cursor=None):
    return {"meta": {"next_cursor": cursor}, "events": [{"event_id": id} for id in event_ids]}


@pytest.mark.parametrize(
    "name, args, options, pages, url",
    [
        (
            "futures.list_all",
            [4],
            {"odds_format": "decimal", "limit": 1, "market_ids": [1, 2]},
            [page("ab", "c2"), page("c")],
            "sports/4/futures?odds_format=decimal&limit=1&cursor={}&market_ids=1%2C2",
        ),
        (
            "markets.history_all",
            ["e1"],
            {"limit": 2},
            [
                {"meta": {"next_cursor": "c2"}, "history": [{"id": 3}, {"id": 2}]},
                {"meta": {"has_more": False}, "history": [{"id": 1}]},
            ],
            "events/e1/markets/history?limit=2&cursor={}",
        ),
        (
            # A page is empty when the plan may see none of its rows. Older rows still follow.
            "markets.history_all",
            ["e1"],
            {"limit": 2},
            [
                {"meta": {"has_more": True, "next_cursor": "c2"}, "history": []},
                {"meta": {"has_more": False}, "history": [{"id": 1}]},
            ],
            "events/e1/markets/history?limit=2&cursor={}",
        ),
        (
            "promotions.list_all",
            [],
            {"sport_id": 4, "status": "all", "affiliate_ids": [19]},
            [
                {"next_cursor": "c2", "promotions": [{"promo_id": "a"}]},
                {"meta": {"next_cursor": "other"}, "promotions": [{"promo_id": "b"}]},
            ],
            "promotions?affiliate_ids=19&sport_id=4&status=all&cursor={}",
        ),
        (
            "v1.sports.schedule_all",
            [4],
            {"limit": 2, "sort": "desc"},
            [
                {"schedules": [{"event_id": "a", "event_uuid": "x"}, {"event_uuid": "c2"}]},
                {"schedules": [{"event_id": "b"}]},
            ],
            "sports/4/schedule?limit=2&last_event_uuid={}&sort=desc",
        ),
    ],
)
async def test_every_page(make, name, args, options, pages, url):
    api = make(*pages)
    cursor = re.search(r"(\w+)={}", url)[1]
    options.update({cursor: "c1", "timeout": 4, "extra_headers": {"X-Mark": "1"}})
    items = await api.call(name, *args, **options)
    [field] = {key for page in pages for key, value in page.items() if isinstance(value, list)}
    sent = [item for page in pages for item in page[field]]
    assert [item.model_dump(exclude_unset=True) for item in items] == sent
    assert [str(request.url).split("/", 5)[5] for request in api.requests] == [
        url.format("c1"),
        url.format("c2"),
    ]
    for request in api.requests:
        assert (request.extensions["timeout"]["read"], request.headers["X-Mark"]) == (4, "1")


@pytest.mark.parametrize(
    "pages, items, cursors",
    [
        ([page("ab", "c2"), page("c", "c3"), page("d")], "abcd", [None, "c2", "c3"]),
        ([page("a", ""), page("x")], "a", [None]),
        ([{"events": [{"event_id": "a"}]}, page("x")], "a", [None]),
        # A page without items, or without its list, does not end the walk.
        ([page("a", "c2"), page("", "c3"), page("x")], "ax", [None, "c2", "c3"]),
        ([{"meta": {"next_cursor": "c2"}}, page("x")], "x", [None, "c2"]),
        # A cursor that comes back would go round for ever.
        ([page("a", "c2"), page("b", "c2"), page("x")], "ab", [None, "c2"]),
        ([page("a", "c2"), page("", "c2"), page("x")], "a", [None, "c2"]),
        ([page("a", "c2"), page("b", "c3"), page("c", "c2"), page("x")], "abc", [None, "c2", "c3"]),
    ],
)
async def test_where_the_pages_end(make, pages, items, cursors):
    api = make(*pages)
    assert [item.event_id for item in await api.call("futures.list_all", 4)] == list(items)
    assert [request.url.params.get("cursor") for request in api.requests] == cursors


async def test_the_cursor_it_started_from_ends_the_walk(make):
    api = make(page("a", "c1"), page("x"))
    assert [item.event_id for item in await api.call("futures.list_all", 4, cursor="c1")] == ["a"]
    assert len(api.requests) == 1


async def test_a_schedule_without_games(make):
    for answer in ({}, {"schedules": []}):
        api = make(answer)
        assert await api.call("v1.sports.schedule_all", 4) == []
        assert len(api.requests) == 1


async def test_a_page_is_read_when_the_loop_gets_there(make):
    api = make(page("ab", "c2"), page("c", "c3"))
    iterator = api.client.futures.list_all(4)
    assert api.requests == []
    for id, requests in (("a", 1), ("b", 1), ("c", 2)):
        item = await iterator.__anext__() if hasattr(iterator, "__anext__") else next(iterator)
        assert (item.event_id, len(api.requests)) == (id, requests)
