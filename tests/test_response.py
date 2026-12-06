"""What a call reports about the HTTP response."""

from __future__ import annotations

import dataclasses
from typing import Any, Dict, Optional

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


async def test_other_headers_are_reachable(make_driver: Any) -> None:
    driver = make_driver([json_response({"sports": []}, headers=FULL_HEADERS)])
    info = (await driver.call("sports.list")).response
    assert info.headers["X-Custom-Thing"] == "kept"
    assert info.headers["x-custom-thing"] == "kept"
    assert info.headers["content-type"].startswith("application/json")
    assert info.headers.get("X-Missing") is None


async def test_everything_is_none_when_headers_are_missing(make_driver: Any) -> None:
    driver = make_driver([json_response({"sports": []})])
    info = (await driver.call("sports.list")).response
    for name in (
        "request_id",
        "datapoints",
        "datapoints_used",
        "datapoints_remaining",
        "datapoints_limit",
        "datapoints_period",
        "datapoints_reset",
        "tier",
        "rate_limit",
        "data_delay_seconds",
        "retry_after",
    ):
        assert getattr(info, name) is None, name


def test_cf_ray_is_the_request_id_fallback() -> None:
    assert response_info(200, httpx.Headers({"CF-Ray": "ray"}), 0).request_id == "ray"
    both = httpx.Headers({"CF-Ray": "ray", "X-Request-Id": "rid"})
    assert response_info(200, both, 0).request_id == "rid"


@pytest.mark.parametrize(
    "name, field",
    [
        ("X-Datapoints", "datapoints"),
        ("X-Datapoints-Used", "datapoints_used"),
        ("X-Datapoints-Remaining", "datapoints_remaining"),
        ("X-Datapoints-Limit", "datapoints_limit"),
        ("X-Rate-Limit", "rate_limit"),
        ("X-Data-Delay-Seconds", "data_delay_seconds"),
    ],
)
@pytest.mark.parametrize("raw", ["abc", "1.5", "12abc", "", "  ", "1e3", "0x10", "--1"])
def test_malformed_numbers_are_none(name: str, field: str, raw: str) -> None:
    info = response_info(200, httpx.Headers({name: raw}), 0)
    assert getattr(info, field) is None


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


def test_retries_value_is_passed_through() -> None:
    assert response_info(200, httpx.Headers(), 3).retries == 3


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


def test_retry_after_http_date_through_response_info() -> None:
    headers = httpx.Headers({"Retry-After": "Mon, 01 Jan 2001 00:00:00 GMT"})
    assert response_info(503, headers, 0).retry_after == 0.0


# ---- shape ---------------------------------------------------------------------------------


def test_response_info_and_result_are_frozen() -> None:
    info = response_info(200, httpx.Headers(), 0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        info.status = 500  # type: ignore[misc]
    result: APIResult[Dict[str, Any]] = APIResult(data={}, response=info)
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.data = {"x": 1}  # type: ignore[misc]


def test_response_info_field_names() -> None:
    names = [field.name for field in dataclasses.fields(ResponseInfo)]
    assert names == [
        "status",
        "headers",
        "request_id",
        "retries",
        "datapoints",
        "datapoints_used",
        "datapoints_remaining",
        "datapoints_limit",
        "datapoints_period",
        "datapoints_reset",
        "tier",
        "rate_limit",
        "data_delay_seconds",
        "retry_after",
    ]
