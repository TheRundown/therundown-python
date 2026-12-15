"""Turning Python arguments into URL text."""

from __future__ import annotations

import datetime as dt
import time
from typing import Any, Iterator

import pytest

from therundown import InvalidArgumentError
from therundown import _query as q

UTC = dt.timezone.utc
MINUS_5 = dt.timezone(dt.timedelta(hours=-5))
PLUS_9 = dt.timezone(dt.timedelta(hours=9))


# ---- csv ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "value, expected",
    [
        (None, None),
        ([1, 2, 3], "1,2,3"),
        ((1, 2), "1,2"),
        (["a", "b"], "a,b"),
        ([1, "b", 2.5], "1,b,2.5"),
        (5, "5"),
        ("7", "7"),
        ("1,2,3", "1,2,3"),
        ([True, False], "true,false"),
        ({4}, "4"),
        (frozenset({"x"}), "x"),
        ([0], "0"),
    ],
)
def test_csv(value: Any, expected: Any) -> None:
    assert q.csv(value) == expected


@pytest.mark.parametrize(
    "bad",
    [
        [None],
        [[1]],
        [{"a": 1}],
        {"a": 1},
        b"abc",
        object(),
        float("nan"),
        float("inf"),
        [float("nan")],
    ],
)
def test_csv_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError):
        q.csv(bad)


# ---- repeat ------------------------------------------------------------------------------------


def test_repeat() -> None:
    assert q.repeat(None) is None
    assert q.repeat("teams") == ["teams"]
    assert q.repeat(["teams", "all_periods"]) == ["teams", "all_periods"]
    assert q.repeat(("a", "b")) == ["a", "b"]
    assert q.repeat([1, 2]) == ["1", "2"]
    assert q.repeat([]) == []


def test_repeat_rejects_bad_items() -> None:
    with pytest.raises(InvalidArgumentError):
        q.repeat([None])
    with pytest.raises(InvalidArgumentError):
        q.repeat({"a": 1})


# ---- booleans ----------------------------------------------------------------------------------


@pytest.mark.parametrize("function", [q.boolean, q.flag01, q.flag_true])
@pytest.mark.parametrize("bad", [1, 0, "true", "false", "yes", [True], 1.0])
def test_boolean_helpers_reject_non_booleans(function: Any, bad: Any) -> None:
    with pytest.raises(InvalidArgumentError, match="True or False"):
        function(bad)


# ---- dates -------------------------------------------------------------------------------------


@pytest.fixture
def not_utc(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A datetime without a zone means UTC wherever the code runs, so run far from UTC."""
    monkeypatch.setenv("TZ", "America/Chicago")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.mark.usefixtures("not_utc")
def test_date() -> None:
    assert q.date(None) is None
    assert q.date("2026-12-06") == "2026-12-06"
    assert q.date(dt.date(2026, 1, 2)) == "2026-01-02"
    # A naive datetime keeps its day. An aware one gives the UTC day.
    assert q.date(dt.datetime(2026, 12, 6, 23, 59, 59)) == "2026-12-06"
    assert q.date(dt.datetime(2026, 12, 6, 23, 30, tzinfo=MINUS_5)) == "2026-12-07"
    assert q.date(dt.datetime(2026, 12, 6, 1, 0, tzinfo=PLUS_9)) == "2026-12-05"


@pytest.mark.parametrize("bad", [[2026], object(), 1.5 * float("inf")])
def test_date_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError):
        q.date(bad)


@pytest.mark.usefixtures("not_utc")
def test_datetime() -> None:
    assert q.datetime(None) is None
    assert q.datetime("2026-12-06T18:30:00Z") == "2026-12-06T18:30:00Z"
    # A naive datetime is read as UTC. An aware one is converted.
    assert q.datetime(dt.datetime(2026, 12, 6, 18, 30, 1, 250000)) == "2026-12-06T18:30:01.250000Z"
    assert q.datetime(dt.datetime(2026, 12, 6, 3, 0, tzinfo=PLUS_9)) == "2026-12-05T18:00:00Z"
    with pytest.raises(InvalidArgumentError):
        q.datetime(dt.date(2026, 12, 6))


# ---- text and pairs -------------------------------------------------------------------------------


def test_text() -> None:
    assert q.text(None) is None
    assert q.text("abc") == "abc"
    assert q.text(5) == "5"
    assert q.text(1.5) == "1.5"
    assert q.text(True) == "true"
    assert q.text(False) == "false"
    assert q.text("") == ""


@pytest.mark.parametrize("bad", [[1], (1,), {"a": 1}, b"x", float("nan"), float("inf"), object()])
def test_text_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError):
        q.text(bad)


def test_pairs_keep_order_drop_none_and_expand_lists() -> None:
    entries = [
        ("b", "2"),
        ("a", None),
        ("include", ["x", "y"]),
        ("c", "3"),
        ("empty", []),
        ("blank", ""),
    ]
    assert q.pairs(entries) == [
        ("b", "2"),
        ("include", "x"),
        ("include", "y"),
        ("c", "3"),
        ("blank", ""),
    ]


# ---- path segments -----------------------------------------------------------------------------------


@pytest.mark.parametrize("bad", [True, False, None, 1.5, ["a"], b"a", {"a": 1}, object()])
def test_segment_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError, match="path parameter"):
        q.segment(bad)


# ---- through real calls ---------------------------------------------------------------------------------


async def test_empty_list_parameter_is_rejected_before_any_request(make_driver: Any) -> None:
    driver = make_driver()
    for name in ("market_ids", "affiliate_ids", "participant_ids", "event_status"):
        with pytest.raises(InvalidArgumentError, match="empty"):
            await driver.call("events.list", 4, "2026-12-06", **{name: []})
    with pytest.raises(InvalidArgumentError, match="empty"):
        await driver.call("sports.dates_for_sports", sport_ids=[])
    assert driver.recorder.calls == 0


async def test_boolean_parameter_forms(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("events.list", 4, "2026-12-06", main_line=False, hide_closed=True)
    params = driver.recorder.last.url.params
    assert params["main_line"] == "false"
    assert params["hide_closed"] == "true"
    await driver.call(
        "markets.available", 4, "2026-12-06", include_counts=True, hide_closed_markets=False
    )
    params = driver.recorder.last.url.params
    assert params["include_counts"] == "1"
    assert params["hide_closed_markets"] == "0"
    await driver.call("markets.available", 4, "2026-12-06")
    assert driver.recorder.last.url.query == b""
    await driver.call("sports.dates", 4, exclude_canceled=False)
    assert "exclude_canceled" not in driver.recorder.last.url.params
    await driver.call("sports.dates", 4, exclude_canceled=True)
    assert driver.recorder.last.url.params["exclude_canceled"] == "true"


async def test_date_objects_in_a_call(make_driver: Any) -> None:
    driver = make_driver()
    late = dt.datetime(2026, 12, 6, 23, 30, tzinfo=MINUS_5)
    await driver.call("events.list", 4, late)
    assert driver.recorder.last.url.path == "/api/v2/sports/4/events/2026-12-07"
    await driver.call("promotions.list", date=late)
    assert driver.recorder.last.url.params["date"] == "2026-12-07"


async def test_datetime_objects_in_the_query(make_driver: Any) -> None:
    driver = make_driver()
    event = "abc"
    await driver.call(
        "markets.history",
        event,
        from_=dt.datetime(2026, 12, 6, 18, 30),
        to=dt.datetime(2026, 12, 6, 18, 30, tzinfo=MINUS_5),
    )
    params = driver.recorder.last.url.params
    assert params["from"] == "2026-12-06T18:30:00Z"
    assert params["to"] == "2026-12-06T23:30:00Z"


@pytest.mark.parametrize(
    "value, raw_segment",
    [
        ("a/b", "a%2Fb"),
        ("a?x=1", "a%3Fx%3D1"),
        ("a#frag", "a%23frag"),
        ("../admin", "..%2Fadmin"),
        ("a b", "a%20b"),
        ("%2e%2e", "%252e%252e"),
        ("a\\b", "a%5Cb"),
        ("  padded ", "padded"),
        ("é", "%C3%A9"),
        ("...", "..."),
        (0, "0"),
    ],
)
async def test_path_values_stay_one_segment(make_driver: Any, value: Any, raw_segment: str) -> None:
    driver = make_driver()
    await driver.call("events.get", value)
    request = driver.recorder.last
    assert request.url.raw_path.decode() == f"/api/v2/events/{raw_segment}"
    assert request.url.query == b""
    assert request.url.fragment == ""
    assert request.url.host == "therundown.io"


@pytest.mark.parametrize("bad", ["", ".", "..", "  ", "\t", " .. "])
async def test_dot_and_empty_path_values_are_rejected_before_any_request(
    make_driver: Any, bad: str
) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError):
        await driver.call("events.get", bad)
    with pytest.raises(InvalidArgumentError):
        await driver.call("events.list", 4, bad)
    with pytest.raises(InvalidArgumentError):
        await driver.call("v1.sports.schedule", bad)
    assert driver.recorder.calls == 0


async def test_query_values_are_percent_encoded_on_the_wire(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("odds.best_line", event_id="a&b=c d", market_id=1, line=-3.5)
    request = driver.recorder.last
    assert request.url.params["event_id"] == "a&b=c d"
    assert request.url.params["line"] == "-3.5"
    assert b"a&b" not in request.url.query
