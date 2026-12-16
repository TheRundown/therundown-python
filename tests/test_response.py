"""What a call reports about the HTTP response."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

FIGURES = {
    "datapoints": ("X-Datapoints", 12),
    "datapoints_used": ("X-Datapoints-Used", 340),
    "datapoints_remaining": ("X-Datapoints-Remaining", 9660),
    "datapoints_limit": ("X-Datapoints-Limit", 10000),
    "datapoints_period": ("X-Datapoints-Period", "daily"),
    "datapoints_reset": ("X-Datapoints-Reset", "2026-12-07T00:00:00Z"),
    "tier": ("X-Tier", "ultra"),
    "rate_limit": ("X-Rate-Limit", 20),
    "data_delay_seconds": ("X-Data-Delay-Seconds", 0),
    "retry_after": ("Retry-After", 3.0),
    "request_id": ("X-Request-Id", "req-42"),
}


@pytest.mark.parametrize("sent", [True, False])
async def test_figures_come_from_headers(make, sent):
    headers = {name: f" {value} " if sent else " " for name, value in FIGURES.values()}
    response = (await make((200, {}, headers)).call("sports.list")).response
    said = dict(vars(response))
    assert said.pop("headers")["X-Tier"] == headers["X-Tier"]
    figures = {field: value if sent else None for field, (_, value) in FIGURES.items()}
    assert said == {"status": 200, "retries": 0, **figures}


async def read(make, header, values):
    """What each value of a header reads as."""
    api = make(*[(200, {}, {header: value}) for value in values])
    return [(await api.call("sports.list")).response for _ in values]


async def test_numbers(make):
    values = {"0": 0, "-5": -5, "007": 7}
    values.update(dict.fromkeys(["abc", "1.5", "12abc", "1e3", "0x10", "--1", "+1", "1 2"]))
    responses = await read(make, "X-Datapoints", values)
    assert [r.datapoints for r in responses] == list(values.values())


async def test_the_request_id_can_come_from_cloudflare(make):
    [response] = await read(make, "CF-Ray", ["ray-7"])
    assert response.request_id == "ray-7"


async def test_retry_after(make, monkeypatch):
    now = SimpleNamespace(time=lambda: 1_796_558_400.0)  # 2026-12-06T12:00:00Z
    monkeypatch.setattr("therundown._response.time", now)
    values = {
        "0": 0,
        "1.5": 1.5,
        "120": 120,
        "Sun, 06 Dec 2026 12:01:30 GMT": 90,
        "Sun, 06 Dec 2026 11:00:00 GMT": 0,
    }
    values.update(dict.fromkeys(["soon", "-1", "+1", "1,5", "5.", "NaN", "1e3", "12 seconds"]))
    responses = await read(make, "Retry-After", values)
    assert [r.retry_after for r in responses] == list(values.values())
