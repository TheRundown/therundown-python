"""Which failures are tried again, how often, and after how long."""

from __future__ import annotations

from types import SimpleNamespace

import httpx
import pytest

from therundown import NotFoundError, RetryOptions, ServerError, TheRundownError

RATE = {"error": "Rate limit exceeded"}


@pytest.mark.parametrize(
    "answer, wait",
    [
        *[((status, {}, {}), 0.5) for status in (408, 500, 502, 503, 504)],
        *[((status, {}, {}), None) for status in (302, 400, 401, 403, 404, 409, 422, 501, 505)],
        (httpx.ConnectError("refused"), 0.5),
        (httpx.RemoteProtocolError("reset"), 0.5),
        (httpx.ReadTimeout("slow"), 0.5),
        ((429, RATE, {}), 0.5),
        ((429, {}, {}), 0.5),
        # The server can name the wait. Up to a quarter of a second is added to it.
        ((429, RATE, {"Retry-After": "0"}), 0.125),
        ((503, {}, {"Retry-After": "60"}), 60.125),
        ((503, {}, {"Retry-After": "61"}), None),
        ((404, {}, {"Retry-After": "1"}), None),
        # A limit on data points does not clear within a second, whatever the header says.
        ((429, {"error": "Daily data point limit reached"}, {"Retry-After": "1"}), None),
        ((429, {"error": "Monthly data point limit reached"}, {}), None),
    ],
)
async def test_which_failures_are_tried_again(make, answer, wait):
    api = make(answer, {})
    if wait is None:
        with pytest.raises(TheRundownError):
            await api.call("sports.list")
    else:
        assert (await api.call("sports.list")).response.retries == 1
    assert api.waits == ([] if wait is None else [wait])


@pytest.mark.parametrize(
    "client, call, retries",
    [
        ({}, {}, 2),
        ({"max_retries": 0}, {}, 0),
        ({"max_retries": 10}, {"max_retries": 1}, 1),
        ({"max_retries": 0}, {"max_retries": 10}, 10),
    ],
)
async def test_how_often(make, client, call, retries):
    api = make((500, {}, {}), **client)
    with pytest.raises(ServerError) as info:
        await api.call("sports.list", **call)
    assert info.value.response.retries == len(api.waits) == len(api.requests) - 1 == retries


@pytest.mark.parametrize(
    "options, random, waits",
    [
        (None, 0.5, [0.5, 1, 2, 4, 8, 8]),
        (None, 0, [0.375, 0.75, 1.5, 3, 6, 6]),
        (None, 1, [0.625, 1.25, 2.5, 5, 10, 10]),
        (RetryOptions(initial_delay=2, max_delay=3), 0.5, [2, 3, 3, 3, 3, 3]),
    ],
)
async def test_the_wait_doubles(make, monkeypatch, options, random, waits):
    api = make((500, {}, {}), max_retries=6, retry=options)
    monkeypatch.setattr("therundown._retry.random", SimpleNamespace(random=lambda: random))
    with pytest.raises(ServerError):
        await api.call("sports.list")
    assert api.waits == waits


async def test_the_longest_wait_a_server_may_ask_for(make):
    answers = [(503, {}, {"Retry-After": seconds}) for seconds in ("1", "2")]
    api = make(*answers, retry=RetryOptions(max_retry_after=1))
    with pytest.raises(ServerError) as info:
        await api.call("sports.list")
    assert info.value.response.retry_after == 2
    assert api.waits == [1.125]


async def test_each_attempt_sends_the_same_request(make):
    api = make((500, {}, {}), httpx.ReadTimeout("slow"), (404, {}, {}), auth="query")
    with pytest.raises(NotFoundError) as info:
        await api.call("odds.parlay_book", {"legs": [{"event_id": "e", "market_id": 1}]})
    assert info.value.response.retries == 2
    sent = [(r.method, str(r.url), r.content, r.headers.multi_items()) for r in api.requests]
    assert sent == [sent[0]] * 3
