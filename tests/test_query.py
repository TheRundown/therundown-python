"""Turning Python arguments into URL text."""

from __future__ import annotations

import datetime as dt
from typing import Any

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


@pytest.mark.parametrize("empty", [[], (), set(), frozenset()])
def test_csv_rejects_empty_collections(empty: Any) -> None:
    with pytest.raises(InvalidArgumentError, match="empty"):
        q.csv(empty)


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


def test_boolean_helpers() -> None:
    assert q.boolean(None) is None
    assert q.boolean(True) == "true"
    assert q.boolean(False) == "false"
    assert q.flag01(None) is None
    assert q.flag01(True) == "1"
    assert q.flag01(False) == "0"
    assert q.flag_true(None) is None
    assert q.flag_true(True) == "true"
    assert q.flag_true(False) is None


@pytest.mark.parametrize("function", [q.boolean, q.flag01, q.flag_true])
@pytest.mark.parametrize("bad", [1, 0, "true", "false", "yes", [True], 1.0])
def test_boolean_helpers_reject_non_booleans(function: Any, bad: Any) -> None:
    with pytest.raises(InvalidArgumentError, match="True or False"):
        function(bad)


# ---- dates -------------------------------------------------------------------------------------


def test_date_values() -> None:
    assert q.date(None) is None
    assert q.date("2026-12-06") == "2026-12-06"
    assert q.date(dt.date(2026, 12, 6)) == "2026-12-06"
    assert q.date(dt.date(2026, 1, 2)) == "2026-01-02"


def test_date_from_a_naive_datetime_keeps_its_day() -> None:
    assert q.date(dt.datetime(2026, 12, 6, 23, 59, 59)) == "2026-12-06"
    assert q.date(dt.datetime(2026, 12, 6, 0, 0, 0)) == "2026-12-06"


def test_date_from_an_aware_datetime_is_the_utc_day() -> None:
    assert q.date(dt.datetime(2026, 12, 6, 23, 30, tzinfo=MINUS_5)) == "2026-12-07"
    assert q.date(dt.datetime(2026, 12, 6, 1, 0, tzinfo=PLUS_9)) == "2026-12-05"
    assert q.date(dt.datetime(2026, 12, 6, 12, 0, tzinfo=UTC)) == "2026-12-06"


@pytest.mark.parametrize("bad", [[2026], object(), 1.5 * float("inf")])
def test_date_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError):
        q.date(bad)


def test_datetime_values() -> None:
    assert q.datetime(None) is None
    assert q.datetime("2026-12-06T18:30:00Z") == "2026-12-06T18:30:00Z"
    assert q.datetime(dt.datetime(2026, 12, 6, 18, 30)) == "2026-12-06T18:30:00Z"
    assert q.datetime(dt.datetime(2026, 12, 6, 18, 30, tzinfo=UTC)) == "2026-12-06T18:30:00Z"


def test_datetime_converts_aware_values_to_utc() -> None:
    assert q.datetime(dt.datetime(2026, 12, 6, 18, 30, tzinfo=MINUS_5)) == "2026-12-06T23:30:00Z"
    assert q.datetime(dt.datetime(2026, 12, 6, 3, 0, tzinfo=PLUS_9)) == "2026-12-05T18:00:00Z"


def test_datetime_keeps_microseconds() -> None:
    value = dt.datetime(2026, 12, 6, 18, 30, 1, 250000)
    assert q.datetime(value) == "2026-12-06T18:30:01.250000Z"


def test_datetime_rejects_a_plain_date() -> None:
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


@pytest.mark.parametrize(
    "value, expected",
    [
        ("abc", "abc"),
        (4, "4"),
        ("a/b", "a%2Fb"),
        ("a?b", "a%3Fb"),
        ("a#b", "a%23b"),
        ("a b", "a%20b"),
        ("  padded ", "padded"),
        ("é", "%C3%A9"),
        ("%2e%2e", "%252e%252e"),
        ("..%2F", "..%252F"),
        ("a..b", "a..b"),
        ("...", "..."),
        ("x;y", "x%3By"),
        ("a\\b", "a%5Cb"),
        (0, "0"),
    ],
)
def test_segment(value: Any, expected: str) -> None:
    assert q.segment(value) == expected


@pytest.mark.parametrize("bad", ["", " ", "\t", ".", "..", " . ", " .. "])
def test_segment_rejects_empty_and_dot_segments(bad: str) -> None:
    with pytest.raises(InvalidArgumentError):
        q.segment(bad)


@pytest.mark.parametrize("bad", [True, False, None, 1.5, ["a"], b"a", {"a": 1}, object()])
def test_segment_rejects_other_types(bad: Any) -> None:
    with pytest.raises(InvalidArgumentError, match="path parameter"):
        q.segment(bad)


# ---- through real calls ---------------------------------------------------------------------------------


async def test_list_parameter_forms(make_driver: Any) -> None:
    driver = make_driver()
    forms = [[1, 2], (1, 2), 5, "1,2,3", ["7"]]
    expected = ["1,2", "1,2", "5", "1,2,3", "7"]
    for form, text in zip(forms, expected):
        await driver.call("events.list", 4, "2026-12-06", market_ids=form)
        assert driver.recorder.last.url.params["market_ids"] == text
        assert len(driver.recorder.last.url.params.get_list("market_ids")) == 1


async def test_empty_list_parameter_is_rejected_before_any_request(make_driver: Any) -> None:
    driver = make_driver()
    for name in ("market_ids", "affiliate_ids", "participant_ids", "event_status"):
        with pytest.raises(InvalidArgumentError, match="empty"):
            await driver.call("events.list", 4, "2026-12-06", **{name: []})
    with pytest.raises(InvalidArgumentError, match="empty"):
        await driver.call("sports.dates_for_sports", sport_ids=[])
    assert driver.recorder.calls == 0


async def test_none_parameters_are_left_out(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("events.list", 4, "2026-12-06", market_ids=None, main_line=None)
    assert list(driver.recorder.last.url.params.multi_items()) == []


async def test_repeated_parameter(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("events.list", 4, "2026-12-06", include=["teams", "all_periods"])
    assert driver.recorder.last.url.params.get_list("include") == ["teams", "all_periods"]
    await driver.call("events.list", 4, "2026-12-06", include="teams")
    assert driver.recorder.last.url.params.get_list("include") == ["teams"]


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
    await driver.call("sports.dates", 4, exclude_canceled=False)
    assert "exclude_canceled" not in driver.recorder.last.url.params
    await driver.call("sports.dates", 4, exclude_canceled=True)
    assert driver.recorder.last.url.params["exclude_canceled"] == "true"


async def test_non_boolean_for_a_boolean_parameter_is_rejected(make_driver: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError):
        await driver.call("events.list", 4, "2026-12-06", main_line="yes")
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", 4, exclude_canceled=1)
    with pytest.raises(InvalidArgumentError):
        await driver.call("markets.available", 4, "2026-12-06", include_counts="1")
    assert driver.recorder.calls == 0


async def test_date_objects_in_the_path(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("events.list", 4, dt.date(2026, 12, 6))
    assert driver.recorder.last.url.path == "/api/v2/sports/4/events/2026-12-06"
    await driver.call("events.list", 4, dt.datetime(2026, 12, 6, 23, 30, tzinfo=MINUS_5))
    assert driver.recorder.last.url.path == "/api/v2/sports/4/events/2026-12-07"
    await driver.call("events.list", 4, dt.datetime(2026, 12, 6, 23, 30))
    assert driver.recorder.last.url.path == "/api/v2/sports/4/events/2026-12-06"
    await driver.call("events.list", 4, "2026-12-06")
    assert driver.recorder.last.url.path == "/api/v2/sports/4/events/2026-12-06"


async def test_date_objects_in_the_query(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("promotions.list", date=dt.date(2026, 12, 6))
    assert driver.recorder.last.url.params["date"] == "2026-12-06"
    await driver.call("promotions.list", date=dt.datetime(2026, 12, 6, 1, 0, tzinfo=PLUS_9))
    assert driver.recorder.last.url.params["date"] == "2026-12-05"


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


async def test_number_for_a_text_parameter(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("sports.dates", 4, offset=25)
    assert driver.recorder.last.url.params["offset"] == "25"
    await driver.call("odds.best_line", event_id="e", market_id=1, line=-3.5)
    assert driver.recorder.last.url.params["line"] == "-3.5"
    await driver.call("odds.best_line", event_id="e", market_id=1, line="2026")
    assert driver.recorder.last.url.params["line"] == "2026"


async def test_bad_scalar_for_a_text_parameter_is_rejected(make_driver: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", 4, offset=[25])
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", 4, offset=float("nan"))
    assert driver.recorder.calls == 0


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
    ],
)
async def test_path_values_stay_one_segment(make_driver: Any, value: str, raw_segment: str) -> None:
    driver = make_driver()
    await driver.call("events.get", value)
    request = driver.recorder.last
    assert request.url.raw_path.decode() == f"/api/v2/events/{raw_segment}"
    assert request.url.query == b""
    assert request.url.fragment == ""
    assert request.url.host == "therundown.io"


async def test_path_value_with_a_query_marker_adds_no_query(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("events.get", "e?key=stolen", main_line=True)
    request = driver.recorder.last
    assert [list(p) for p in request.url.params.multi_items()] == [["main_line", "true"]]


@pytest.mark.parametrize("bad", ["", ".", "..", "  ", " .. "])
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


async def test_integer_path_values(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("sports.dates", 4)
    assert driver.recorder.last.url.path == "/api/v2/sports/4/dates"
    await driver.call("sports.dates", "4")
    assert driver.recorder.last.url.path == "/api/v2/sports/4/dates"
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", True)
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", 4.5)
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.dates", None)


async def test_query_values_are_percent_encoded_on_the_wire(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("odds.best_line", event_id="a&b=c d", market_id=1)
    request = driver.recorder.last
    assert request.url.params["event_id"] == "a&b=c d"
    assert [name for name, _ in request.url.params.multi_items()] == ["event_id", "market_id"]
    assert b"a&b" not in request.url.query
