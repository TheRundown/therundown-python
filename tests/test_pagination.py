"""Cursor-paged `*_all` iterators, sync and async."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx
import pytest

from conftest import json_response
from therundown import ServerError
from therundown.models import FuturesEvent, Promotion, ScheduledEvent


def futures_page(ids: List[str], next_cursor: Optional[str] = None) -> httpx.Response:
    meta: Dict[str, Any] = {} if next_cursor is None else {"next_cursor": next_cursor}
    return json_response({"meta": meta, "events": [{"event_id": item} for item in ids]})


def promotions_page(ids: List[str], next_cursor: Optional[str] = None) -> httpx.Response:
    body: Dict[str, Any] = {"promotions": [{"promo_id": item} for item in ids]}
    if next_cursor is not None:
        body["next_cursor"] = next_cursor
    return json_response(body)


def schedule_page(pairs: List[Any]) -> httpx.Response:
    return json_response(
        {"schedules": [{"event_id": event, "event_uuid": uuid} for event, uuid in pairs]}
    )


def cursors_sent(driver: Any, name: str = "cursor") -> List[Optional[str]]:
    return [request.url.params.get(name) for request in driver.recorder.requests]


# ---- futures: meta.next_cursor ---------------------------------------------------------------


async def test_futures_follows_meta_next_cursor(make_driver: Any) -> None:
    driver = make_driver(
        [futures_page(["a", "b"], "c2"), futures_page(["c", "d"], "c3"), futures_page(["e"])]
    )
    items = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in items] == ["a", "b", "c", "d", "e"]
    assert all(isinstance(item, FuturesEvent) for item in items)
    assert cursors_sent(driver) == [None, "c2", "c3"]
    assert {request.url.path for request in driver.recorder.requests} == {
        "/api/v2/sports/4/futures"
    }


async def test_futures_keeps_the_filters_on_every_page(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a"], "c2"), futures_page(["b"])])
    await driver.collect("futures.list_all", 4, odds_format="decimal", limit=1, market_ids=[1, 2])
    for request in driver.recorder.requests:
        assert request.url.params["odds_format"] == "decimal"
        assert request.url.params["limit"] == "1"
        assert request.url.params["market_ids"] == "1,2"
    assert [list(pair) for pair in driver.recorder.requests[1].url.params.multi_items()] == [
        ["odds_format", "decimal"],
        ["limit", "1"],
        ["cursor", "c2"],
        ["market_ids", "1,2"],
    ]


async def test_futures_starts_from_a_given_cursor(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a"], "c9"), futures_page(["b"])])
    items = await driver.collect("futures.list_all", 4, cursor="c1")
    assert len(items) == 2
    assert cursors_sent(driver) == ["c1", "c9"]


async def test_futures_stops_when_the_cursor_is_missing(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a", "b"]), futures_page(["never"])])
    items = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in items] == ["a", "b"]
    assert driver.recorder.calls == 1


@pytest.mark.parametrize("cursor", ["", None])
async def test_futures_stops_on_an_empty_cursor(make_driver: Any, cursor: Optional[str]) -> None:
    body: Dict[str, Any] = {"meta": {"next_cursor": cursor}, "events": [{"event_id": "a"}]}
    driver = make_driver([json_response(body), futures_page(["never"])])
    assert len(await driver.collect("futures.list_all", 4)) == 1
    assert driver.recorder.calls == 1


async def test_futures_stops_when_a_page_is_empty(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a"], "c2"), futures_page([], "c3"), futures_page(["x"])])
    items = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in items] == ["a"]
    assert driver.recorder.calls == 2


async def test_futures_stops_when_the_events_field_is_missing(make_driver: Any) -> None:
    driver = make_driver([json_response({"meta": {"next_cursor": "c2"}}), futures_page(["x"])])
    assert await driver.collect("futures.list_all", 4) == []
    assert driver.recorder.calls == 1


async def test_futures_stops_when_a_cursor_repeats(make_driver: Any) -> None:
    driver = make_driver(
        [futures_page(["a"], "c2"), futures_page(["b"], "c3"), futures_page(["c"], "c2")]
    )
    items = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in items] == ["a", "b", "c"]
    assert cursors_sent(driver) == [None, "c2", "c3"]


async def test_futures_stops_when_the_next_cursor_is_the_one_just_used(make_driver: Any) -> None:
    driver = make_driver(
        [futures_page(["a"], "c2"), futures_page(["b"], "c2"), futures_page(["x"])]
    )
    items = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in items] == ["a", "b"]
    assert driver.recorder.calls == 2


async def test_an_error_on_a_later_page_is_raised_after_the_earlier_items(
    make_driver: Any,
) -> None:
    driver = make_driver([futures_page(["a"], "c2"), httpx.Response(500)])
    seen: List[str] = []
    with pytest.raises(ServerError):
        if driver.is_async:
            async for item in driver.client.futures.list_all(4):
                seen.append(item.event_id)
        else:
            for item in driver.client.futures.list_all(4):
                seen.append(item.event_id)
    assert seen == ["a"]


async def test_event_history_is_read_page_by_page(make_driver: Any) -> None:
    pages = [
        {"meta": {"next_cursor": "c2"}, "history": [{"id": 3}, {"id": 2}]},
        {"meta": {"has_more": False}, "history": [{"id": 1}]},
    ]
    driver = make_driver([json_response(page) for page in pages])
    items = await driver.collect("markets.history_all", "e1", limit=2)
    assert [item.id for item in items] == [3, 2, 1]
    assert [str(request.url.params) for request in driver.recorder.requests] == [
        "limit=2",
        "limit=2&cursor=c2",
    ]


# ---- promotions: top-level next_cursor -----------------------------------------------------------


async def test_promotions_follows_the_top_level_cursor(make_driver: Any) -> None:
    driver = make_driver(
        [
            promotions_page(["p1", "p2"], "n2"),
            promotions_page(["p3"], "n3"),
            promotions_page(["p4"]),
        ]
    )
    items = await driver.collect("promotions.list_all")
    assert [item.promo_id for item in items] == ["p1", "p2", "p3", "p4"]
    assert all(isinstance(item, Promotion) for item in items)
    assert cursors_sent(driver) == [None, "n2", "n3"]


async def test_promotions_stops_without_a_cursor(make_driver: Any) -> None:
    driver = make_driver([promotions_page(["p1"]), promotions_page(["p2"])])
    assert len(await driver.collect("promotions.list_all")) == 1
    assert driver.recorder.calls == 1


async def test_promotions_stops_on_an_empty_page(make_driver: Any) -> None:
    driver = make_driver([promotions_page(["p1"], "n2"), promotions_page([], "n3")])
    assert len(await driver.collect("promotions.list_all")) == 1
    assert driver.recorder.calls == 2


async def test_promotions_stops_when_a_cursor_repeats(make_driver: Any) -> None:
    driver = make_driver(
        [
            promotions_page(["p1"], "n2"),
            promotions_page(["p2"], "n3"),
            promotions_page(["p3"], "n2"),
        ]
    )
    items = await driver.collect("promotions.list_all")
    assert len(items) == 3
    assert driver.recorder.calls == 3


async def test_promotions_ignores_meta_cursor(make_driver: Any) -> None:
    page = json_response({"promotions": [{"promo_id": "p1"}], "meta": {"next_cursor": "zz"}})
    driver = make_driver([page, promotions_page(["p2"])])
    assert len(await driver.collect("promotions.list_all")) == 1
    assert driver.recorder.calls == 1


async def test_promotions_passes_filters_and_start_cursor(make_driver: Any) -> None:
    driver = make_driver([promotions_page(["p1"], "n2"), promotions_page(["p2"])])
    await driver.collect(
        "promotions.list_all", sport_id=4, status="all", limit=1, cursor="start", affiliate_ids=[19]
    )
    first, second = driver.recorder.requests
    assert first.url.params["cursor"] == "start"
    assert second.url.params["cursor"] == "n2"
    for request in (first, second):
        assert request.url.params["sport_id"] == "4"
        assert request.url.params["status"] == "all"
        assert request.url.params["affiliate_ids"] == "19"


# ---- v1 schedule: last_event_uuid -----------------------------------------------------------------


async def test_schedule_pages_by_the_last_event_uuid(make_driver: Any) -> None:
    driver = make_driver(
        [
            schedule_page([("e1", "u1"), ("e2", "u2")]),
            schedule_page([("e3", "u3"), ("e4", "u4")]),
            schedule_page([]),
        ]
    )
    items = await driver.collect("v1.sports.schedule_all", 4)
    assert [item.event_id for item in items] == ["e1", "e2", "e3", "e4"]
    assert all(isinstance(item, ScheduledEvent) for item in items)
    assert cursors_sent(driver, "last_event_uuid") == [None, "u2", "u4"]
    assert all(
        request.url.path == "/api/v1/sports/4/schedule" for request in driver.recorder.requests
    )
    assert all("cursor" not in request.url.params for request in driver.recorder.requests)


async def test_schedule_starts_from_a_given_uuid_and_keeps_filters(make_driver: Any) -> None:
    driver = make_driver([schedule_page([("e1", "u1")]), schedule_page([])])
    await driver.collect(
        "v1.sports.schedule_all", 4, last_event_uuid="u0", limit=1, sort="desc", include=["teams"]
    )
    first, second = driver.recorder.requests
    assert first.url.params["last_event_uuid"] == "u0"
    assert second.url.params["last_event_uuid"] == "u1"
    for request in (first, second):
        assert request.url.params["limit"] == "1"
        assert request.url.params["sort"] == "desc"
        assert request.url.params.get_list("include") == ["teams"]


async def test_schedule_stops_when_the_last_item_has_no_uuid(make_driver: Any) -> None:
    page = json_response(
        {"schedules": [{"event_id": "e1", "event_uuid": "u1"}, {"event_id": "e2"}]}
    )
    driver = make_driver([page, schedule_page([("e3", "u3")])])
    items = await driver.collect("v1.sports.schedule_all", 4)
    assert [item.event_id for item in items] == ["e1", "e2"]
    assert driver.recorder.calls == 1


async def test_schedule_stops_when_the_uuid_repeats(make_driver: Any) -> None:
    driver = make_driver(
        [
            schedule_page([("e1", "u1")]),
            schedule_page([("e2", "u2")]),
            schedule_page([("e3", "u2")]),
        ]
    )
    items = await driver.collect("v1.sports.schedule_all", 4)
    assert len(items) == 3
    assert driver.recorder.calls == 3


async def test_schedule_stops_when_the_page_has_no_schedules_field(make_driver: Any) -> None:
    driver = make_driver([json_response({})])
    assert await driver.collect("v1.sports.schedule_all", 4) == []
    assert driver.recorder.calls == 1


# ---- laziness and early exit -------------------------------------------------------------------------


async def test_nothing_is_requested_until_iteration_starts(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a"], "c2"), futures_page(["b"])])
    iterator = driver.client.futures.list_all(4)
    assert driver.recorder.calls == 0
    if driver.is_async:
        first = await iterator.__anext__()
        await iterator.aclose()
    else:
        first = next(iterator)
        iterator.close()
    assert first.event_id == "a"
    assert driver.recorder.calls == 1


async def test_a_page_is_fetched_only_when_the_loop_reaches_it(make_driver: Any) -> None:
    driver = make_driver([futures_page(["a", "b"], "c2"), futures_page(["c"])])
    iterator = driver.client.futures.list_all(4)
    seen: List[str] = []
    if driver.is_async:
        async for item in iterator:
            seen.append(item.event_id)
            if item.event_id == "b":
                assert driver.recorder.calls == 1
    else:
        for item in iterator:
            seen.append(item.event_id)
            if item.event_id == "b":
                assert driver.recorder.calls == 1
    assert seen == ["a", "b", "c"]
    assert driver.recorder.calls == 2


@pytest.mark.parametrize(
    "name, args, first_page",
    [
        ("futures.list_all", (4,), lambda: futures_page(["a", "b"], "c2")),
        ("promotions.list_all", (), lambda: promotions_page(["a", "b"], "c2")),
        ("v1.sports.schedule_all", (4,), lambda: schedule_page([("a", "u1"), ("b", "u2")])),
    ],
    ids=["futures", "promotions", "schedule"],
)
async def test_breaking_out_stops_further_requests(
    make_driver: Any, name: str, args: Any, first_page: Any
) -> None:
    driver = make_driver([first_page(), json_response({})])
    iterator = _resolve(driver.client, name)(*args)
    taken = 0
    if driver.is_async:
        async for _ in iterator:
            taken += 1
            break
        await iterator.aclose()
    else:
        for _ in iterator:
            taken += 1
            break
        iterator.close()
    assert taken == 1
    assert driver.recorder.calls == 1


async def test_breaking_after_the_last_item_of_a_page_does_not_fetch_the_next(
    make_driver: Any,
) -> None:
    driver = make_driver([futures_page(["a", "b"], "c2"), futures_page(["c"])])
    iterator = driver.client.futures.list_all(4)
    count = 0
    if driver.is_async:
        async for _ in iterator:
            count += 1
            if count == 2:
                break
        await iterator.aclose()
    else:
        for _ in iterator:
            count += 1
            if count == 2:
                break
        iterator.close()
    assert driver.recorder.calls == 1


async def test_iterators_are_independent(make_driver: Any) -> None:
    driver = make_driver(
        [
            futures_page(["a"], "c2"),
            futures_page(["b"]),
            futures_page(["a"], "c2"),
            futures_page(["b"]),
        ]
    )
    first = await driver.collect("futures.list_all", 4)
    second = await driver.collect("futures.list_all", 4)
    assert [item.event_id for item in first] == [item.event_id for item in second] == ["a", "b"]
    assert driver.recorder.calls == 4


def _resolve(client: Any, name: str) -> Any:
    from conftest import resolve

    return resolve(client, name)
