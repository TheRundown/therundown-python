"""What a call reports about the HTTP response."""

from __future__ import annotations

import dataclasses
from typing import Any, Optional

import httpx
import pytest

from conftest import json_response
from therundown import APIResult, ResponseInfo
from therundown._response import parse_retry_after, response_info

FULL_HEADERS = {
    "X-Datapoints": "12",
    "X-Datapoints-Used": "340",
    "X-Datapoints-Remaining": "9660",
    "X-Datapoints-Limit": "10000",
    "X-Datapoints-Period": "daily",
    "X-Datapoints-Reset": "2026-12-07T00:00:00Z",
    "X-Tier": "ultra",
    "X-Rate-Limit": "20",
    "X-Data-Delay-Seconds": "0",
    "Retry-After": "3",
    "X-Request-Id": "req-42",
    "X-Custom-Thing": "kept",
}


async def test_fields_come_from_headers(make_driver: Any) -> None:
    driver = make_driver([json_response({"sports": []}, headers=FULL_HEADERS)])
    result = await driver.call("sports.list")
    info = result.response
    assert isinstance(result, APIResult)
    assert isinstance(info, ResponseInfo)
    assert info.status == 200
    assert info.datapoints == 12
    assert info.datapoints_used == 340
    assert info.datapoints_remaining == 9660
    assert info.datapoints_limit == 10000
    assert info.datapoints_period == "daily"
    assert info.datapoints_reset == "2026-12-07T00:00:00Z"
    assert info.tier == "ultra"
    assert info.rate_limit == 20
    assert info.data_delay_seconds == 0
    assert info.retry_after == 3.0
    assert info.request_id == "req-42"
    assert info.retries == 0


async def test_everything_is_none_when_headers_are_missing(make_driver: Any) -> None:
    driver = make_driver([json_response({"sports": []})])
    info = dataclasses.asdict((await driver.call("sports.list")).response)
    assert {name for name, value in info.items() if value is not None} == {
        "status",
        "headers",
        "retries",
    }


def test_cf_ray_is_the_request_id_fallback() -> None:
    assert response_info(200, httpx.Headers({"CF-Ray": "ray"}), 0).request_id == "ray"
    both = httpx.Headers({"CF-Ray": "ray", "X-Request-Id": "rid"})
    assert response_info(200, both, 0).request_id == "rid"
    blank = httpx.Headers({"X-Request-Id": "  ", "CF-Ray": "ray"})
    assert response_info(200, blank, 0).request_id == "ray"


@pytest.mark.parametrize("raw", ["abc", "1.5", "12abc", "", "  ", "1e3", "0x10", "--1"])
def test_malformed_numbers_are_none(raw: str) -> None:
    assert response_info(200, httpx.Headers({"X-Datapoints": raw}), 0).datapoints is None


@pytest.mark.parametrize(
    "raw, expected", [("0", 0), ("7", 7), ("  42  ", 42), ("-5", -5), ("007", 7)]
)
def test_numbers_are_read_as_integers(raw: str, expected: int) -> None:
    assert response_info(200, httpx.Headers({"X-Datapoints": raw}), 0).datapoints == expected


def test_text_fields_are_stripped_and_blank_means_none() -> None:
    headers = httpx.Headers({"X-Tier": "  pro  ", "X-Datapoints-Period": "   "})
    info = response_info(200, headers, 0)
    assert info.tier == "pro"
    assert info.datapoints_period is None


# ---- Retry-After ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "raw, expected",
    [("0", 0.0), ("3", 3.0), ("1.5", 1.5), (" 10 ", 10.0), ("120", 120.0), ("0.25", 0.25)],
)
def test_retry_after_seconds(raw: str, expected: float) -> None:
    assert parse_retry_after(raw) == expected
    assert response_info(429, httpx.Headers({"Retry-After": raw}), 0).retry_after == expected


@pytest.mark.parametrize("raw", [None, "", "  ", "soon", "-1", "1,5", "NaN", "1e3", "12 seconds"])
def test_retry_after_malformed_is_none(raw: Optional[str]) -> None:
    assert parse_retry_after(raw) is None


def test_retry_after_http_date() -> None:
    now = 1_796_558_400.0  # 2026-12-06T12:00:00Z
    assert parse_retry_after("Sun, 06 Dec 2026 12:00:30 GMT", now=now) == pytest.approx(30.0)
    assert parse_retry_after("Sun, 06 Dec 2026 13:00:00 GMT", now=now) == pytest.approx(3600.0)


def test_retry_after_http_date_in_the_past_is_zero() -> None:
    now = 1_796_558_400.0
    assert parse_retry_after("Sun, 06 Dec 2026 11:00:00 GMT", now=now) == 0.0


# ---- shape ---------------------------------------------------------------------------------
