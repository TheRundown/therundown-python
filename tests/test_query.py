"""Turning Python arguments into the text of a URL."""

from __future__ import annotations

import datetime as dt
import math
import time

import pytest

from therundown import InvalidArgumentError
from therundown import _query as q

MINUS_5 = dt.timezone(dt.timedelta(hours=-5))
PLUS_9 = dt.timezone(dt.timedelta(hours=9))


@pytest.mark.parametrize(
    "convert, values",
    [
        (q.text, [("abc", "abc"), ("", ""), (5, "5"), (-3.5, "-3.5"), (True, "true")]),
        (q.csv, [([1, "b", 2.5, True, False], "1,b,2.5,true,false"), ((1, 2), "1,2"), ({4}, "4")]),
        (q.csv, [(frozenset("x"), "x"), ("1,2", "1,2"), (5, "5"), ([0], "0")]),
        (q.repeat, [("teams", ["teams"]), (["a", 1], ["a", "1"]), (("a",), ["a"]), ([], [])]),
        (q.repeat, [({4}, ["4"]), (frozenset("x"), ["x"])]),
        (q.boolean, [(True, "true"), (False, "false")]),
        (q.flag01, [(True, "1"), (False, "0")]),
        (q.flag_true, [(True, "true"), (False, None)]),
        (q.segment, [(" a/b ", "a%2Fb"), ("a?x=1#y", "a%3Fx%3D1%23y"), ("../admin", "..%2Fadmin")]),
        (q.segment, [("%2e%2e", "%252e%252e"), ("a\\b", "a%5Cb"), ("é", "%C3%A9"), (0, "0")]),
    ],
)
def test_values(convert, values):
    assert [(value, convert(value)) for value, _ in values] == values
    if convert is not q.segment:
        assert convert(None) is None


@pytest.mark.parametrize(
    "convert, message, values",
    [
        (q.text, "a parameter must be a string or a finite number", [[1], b"x", math.nan]),
        (q.csv, "a list parameter must be a string or a finite number", [{"a": 1}, b"x", math.inf]),
        (q.csv, "a list item must be a string or a finite number", [[None], [[1]], [math.nan]]),
        (
            q.csv,
            "a list parameter must not be empty: leave it out to apply no filter",
            [[], (), set(), frozenset()],
        ),
        (q.repeat, "a list item must be a string or a finite number", [[None], {"a": 1}]),
        (q.date, "a date parameter must be a string or a finite number", [[2026], object()]),
        (
            q.datetime,
            "a time parameter must be a string or a finite number",
            [dt.date(2026, 12, 6)],
        ),
        *[
            (convert, "a boolean parameter must be True or False", [1, 0, "true", [True]])
            for convert in (q.boolean, q.flag01, q.flag_true)
        ],
        (q.segment, "a path parameter must be a string or an integer", [True, None, 1.5, b"a"]),
        (
            q.segment,
            "a path parameter must not be empty, '.' or '..'",
            ["", " \t", ".", " .. "],
        ),
    ],
)
def test_values_that_are_refused(convert, message, values):
    for value in values:
        with pytest.raises(InvalidArgumentError) as info:
            convert(value)
        assert (value, str(info.value)) == (value, message)


@pytest.fixture
def far_from_utc(monkeypatch):
    """A time without a zone means UTC wherever the code runs."""
    monkeypatch.setenv("TZ", "America/Chicago")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.mark.usefixtures("far_from_utc")
def test_dates_and_times():
    late = dt.datetime(2026, 12, 6, 23, 30)
    for value, date, time_ in (
        (None, None, None),
        ("2026-12-06", "2026-12-06", "2026-12-06"),
        (late, "2026-12-06", "2026-12-06T23:30:00Z"),
        (
            late.replace(tzinfo=MINUS_5, microsecond=250000),
            "2026-12-07",
            "2026-12-07T04:30:00.250000Z",
        ),
        (late.replace(hour=1, tzinfo=PLUS_9), "2026-12-05", "2026-12-05T16:30:00Z"),
    ):
        assert (q.date(value), q.datetime(value)) == (date, time_)
    assert q.date(dt.date(2026, 1, 2)) == "2026-01-02"


async def test_values_in_a_call(make):
    """A date and a time go into the path and the query, and nothing can add to either."""
    late = dt.datetime(2026, 12, 6, 23, 30, tzinfo=MINUS_5)
    api = make()
    await api.call("events.list", 4, late)
    await api.call("promotions.list", date=late)
    await api.call("markets.history", "../x?y", from_=late, to=late)
    await api.call("odds.best_line", event_id="a&b=c#d", market_id=1, line=-3.5)
    assert [str(request.url).split("/", 5)[5] for request in api.requests] == [
        "sports/4/events/2026-12-07",
        "promotions?date=2026-12-07",
        "events/..%2Fx%3Fy/markets/history?from=2026-12-07T04%3A30%3A00Z&to=2026-12-07T04%3A30%3A00Z",
        "odds/best-line?event_id=a%26b%3Dc%23d&market_id=1&line=-3.5",
    ]
