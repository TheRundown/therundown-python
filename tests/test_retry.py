"""Which failures are tried again, how often, and after how long."""

from __future__ import annotations

import email.utils
import json
import time
from typing import Any, Dict, List, Optional

import httpx
import pytest

from conftest import json_response
from therundown import (
    APIConnectionError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    RetryOptions,
    ServerError,
)
from therundown._errors import APIError, error_from_response
from therundown._response import response_info
from therundown._retry import retry_delay

OK = {"sports": []}


def fail(status: int, **headers: str) -> httpx.Response:
    return httpx.Response(status, json={"message": "try later"}, headers=headers or None)


# ---- through the clients --------------------------------------------------------------------


@pytest.mark.parametrize("status", [408, 500, 502, 503, 504])
async def test_retryable_status_is_retried_until_success(make_driver: Any, status: int) -> None:
    driver = make_driver([fail(status), fail(status), json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert driver.recorder.calls == 3
    assert result.response.retries == 2
    assert result.response.status == 200


@pytest.mark.parametrize("status", [408, 500, 502, 503, 504])
async def test_retryable_status_gives_up_after_three_attempts_by_default(
    make_driver: Any, status: int
) -> None:
    driver = make_driver([fail(status)], max_retries=2)
    with pytest.raises(APIError) as info:
        await driver.call("sports.list")
    assert info.value.status == status
    assert driver.recorder.calls == 3
    assert info.value.response.retries == 2


async def test_the_default_is_two_retries(kind: str) -> None:
    from conftest import TINY_RETRY, Recorder
    from therundown import AsyncTheRundown, TheRundown

    recorder = Recorder([fail(503)])
    transport = httpx.MockTransport(recorder)
    if kind == "async":
        http_a = httpx.AsyncClient(transport=transport)
        client_a = AsyncTheRundown("k", http_client=http_a, retry=TINY_RETRY)
        with pytest.raises(ServerError):
            await client_a.sports.list()
        await http_a.aclose()
    else:
        http_s = httpx.Client(transport=transport)
        client_s = TheRundown("k", http_client=http_s, retry=TINY_RETRY)
        with pytest.raises(ServerError):
            client_s.sports.list()
        http_s.close()
    assert recorder.calls == 3


async def test_rate_limit_with_a_short_retry_after_is_retried(
    make_driver: Any, no_jitter: None
) -> None:
    limited = httpx.Response(
        429, json={"error": "Rate limit exceeded"}, headers={"Retry-After": "0"}
    )
    driver = make_driver([limited, json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert driver.recorder.calls == 2
    assert result.response.retries == 1


async def test_rate_limit_without_retry_after_uses_backoff(make_driver: Any) -> None:
    limited = httpx.Response(429, json={"error": "Rate limit exceeded"})
    driver = make_driver([limited, limited, json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert driver.recorder.calls == 3
    assert result.response.retries == 2


async def test_rate_limit_error_is_raised_when_retries_run_out(
    make_driver: Any, no_jitter: None
) -> None:
    limited = httpx.Response(
        429, json={"error": "Rate limit exceeded"}, headers={"Retry-After": "0"}
    )
    driver = make_driver([limited], max_retries=2)
    with pytest.raises(RateLimitError) as info:
        await driver.call("sports.list")
    assert driver.recorder.calls == 3
    assert info.value.limit_type == "rate"


@pytest.mark.parametrize("retries", [0, 1, 3])
async def test_max_retries_sets_the_attempts(make_driver: Any, retries: int) -> None:
    driver = make_driver([fail(500)], max_retries=retries)
    with pytest.raises(ServerError):
        await driver.call("sports.list")
    assert driver.recorder.calls == retries + 1


async def test_max_retries_zero_makes_one_attempt(make_driver: Any) -> None:
    driver = make_driver([fail(503), json_response(OK)], max_retries=0)
    with pytest.raises(ServerError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


async def test_per_call_max_retries_overrides_the_client(make_driver: Any) -> None:
    driver = make_driver([fail(500)], max_retries=2)
    with pytest.raises(ServerError):
        await driver.call("sports.list", max_retries=0)
    assert driver.recorder.calls == 1

    driver = make_driver([fail(500)], max_retries=0)
    with pytest.raises(ServerError):
        await driver.call("sports.list", max_retries=3)
    assert driver.recorder.calls == 4


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422, 501, 505, 599])
async def test_other_statuses_are_not_retried(make_driver: Any, status: int) -> None:
    driver = make_driver([fail(status), json_response(OK)], max_retries=3)
    with pytest.raises(APIError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


async def test_specific_classes_are_not_retried(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(401, json={"message": "bad key"})], max_retries=3)
    with pytest.raises(AuthenticationError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1
    driver = make_driver([httpx.Response(404)], max_retries=3)
    with pytest.raises(NotFoundError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


@pytest.mark.parametrize(
    "body, kind_of_limit",
    [
        ({"error": "Daily data point limit reached"}, "daily"),
        ({"error": "Monthly data point limit reached"}, "monthly"),
    ],
)
async def test_data_point_limits_are_not_retried(
    make_driver: Any, body: Dict[str, Any], kind_of_limit: str
) -> None:
    driver = make_driver(
        [httpx.Response(429, json=body, headers={"Retry-After": "0"}), json_response(OK)],
        max_retries=3,
    )
    with pytest.raises(RateLimitError) as info:
        await driver.call("sports.list")
    assert info.value.limit_type == kind_of_limit
    assert driver.recorder.calls == 1


async def test_retry_after_above_the_limit_raises_at_once(make_driver: Any) -> None:
    limited = httpx.Response(
        429, json={"error": "Rate limit exceeded"}, headers={"Retry-After": "61"}
    )
    driver = make_driver([limited, json_response(OK)], max_retries=3)
    with pytest.raises(RateLimitError) as info:
        await driver.call("sports.list")
    assert info.value.retry_after == 61.0
    assert driver.recorder.calls == 1


async def test_max_retry_after_is_tunable(make_driver: Any) -> None:
    limited = httpx.Response(
        429, json={"error": "Rate limit exceeded"}, headers={"Retry-After": "2"}
    )
    driver = make_driver(
        [limited, json_response(OK)],
        max_retries=3,
        retry=RetryOptions(initial_delay=0.001, max_delay=0.005, max_retry_after=1.0),
    )
    with pytest.raises(RateLimitError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


async def test_a_long_retry_after_on_a_server_error_also_raises_at_once(make_driver: Any) -> None:
    driver = make_driver([fail(503, **{"Retry-After": "120"}), json_response(OK)], max_retries=3)
    with pytest.raises(ServerError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


async def test_retry_after_http_date_in_the_past_retries(make_driver: Any, no_jitter: None) -> None:
    past = email.utils.formatdate(time.time() - 30, usegmt=True)
    driver = make_driver([fail(503, **{"Retry-After": past}), json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert result.response.retries == 1


async def test_connection_errors_are_retried(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.ConnectError("refused"), httpx.RemoteProtocolError("reset"), json_response(OK)],
        max_retries=2,
    )
    result = await driver.call("sports.list")
    assert driver.recorder.calls == 3
    assert result.response.retries == 2


async def test_timeouts_are_retried(make_driver: Any) -> None:
    driver = make_driver([httpx.ReadTimeout("slow"), json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert driver.recorder.calls == 2
    assert result.response.retries == 1


async def test_connection_error_after_the_last_retry_is_raised(make_driver: Any) -> None:
    driver = make_driver([httpx.ConnectError("refused")], max_retries=2)
    with pytest.raises(APIConnectionError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 3


async def test_connection_errors_are_not_retried_with_zero_retries(make_driver: Any) -> None:
    driver = make_driver([httpx.ConnectError("refused"), json_response(OK)], max_retries=0)
    with pytest.raises(APIConnectionError):
        await driver.call("sports.list")
    assert driver.recorder.calls == 1


async def test_mixed_failures_then_a_non_retryable_one(make_driver: Any) -> None:
    driver = make_driver([fail(503), httpx.ReadTimeout("x"), fail(404)], max_retries=5)
    with pytest.raises(NotFoundError) as info:
        await driver.call("sports.list")
    assert driver.recorder.calls == 3
    assert info.value.response.retries == 2


async def test_the_same_request_is_sent_on_every_attempt(make_driver: Any) -> None:
    driver = make_driver([fail(500), json_response(OK)], max_retries=2)
    await driver.call("odds.parlay_book", {"legs": [{"event_id": "e", "market_id": 1}]})
    first, second = driver.recorder.requests
    assert first.method == second.method == "POST"
    assert first.url == second.url
    assert first.content == second.content
    assert first.headers["X-TheRundown-Key"] == second.headers["X-TheRundown-Key"]


async def test_success_without_failures_reports_zero_retries(make_driver: Any) -> None:
    driver = make_driver([json_response(OK)], max_retries=2)
    result = await driver.call("sports.list")
    assert result.response.retries == 0
    assert driver.recorder.calls == 1


# ---- retry_delay, directly ------------------------------------------------------------------

POLICY = RetryOptions(initial_delay=1.0, max_delay=8.0, max_retry_after=60.0)


def api_error(
    status: int, body: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None
) -> APIError:
    info = response_info(status, httpx.Headers(headers or {}), 0)
    return error_from_response(json.dumps(body or {}), info, "GET", "/x")


def test_backoff_doubles_from_the_initial_delay() -> None:
    error = APIConnectionError("down")
    delays = [retry_delay(error, attempt, POLICY, rand=0.5) for attempt in (1, 2, 3, 4)]
    assert delays == [1.0, 2.0, 4.0, 8.0]


def test_backoff_is_capped_at_max_delay() -> None:
    error = APIConnectionError("down")
    for attempt in (5, 6, 20, 100):
        assert retry_delay(error, attempt, POLICY, rand=0.5) == 8.0


def test_backoff_jitter_range() -> None:
    error = APIConnectionError("down")
    low = retry_delay(error, 2, POLICY, rand=0.0)
    high = retry_delay(error, 2, POLICY, rand=1.0)
    assert low == pytest.approx(1.5)
    assert high == pytest.approx(2.5)
    middle = retry_delay(error, 2, POLICY, rand=0.25)
    assert middle is not None and low < middle < high


def test_jitter_is_applied_after_the_cap() -> None:
    error = APIConnectionError("down")
    assert retry_delay(error, 50, POLICY, rand=0.0) == pytest.approx(6.0)
    assert retry_delay(error, 50, POLICY, rand=1.0) == pytest.approx(10.0)


def test_random_jitter_stays_in_range_when_rand_is_not_given() -> None:
    error = APIConnectionError("down")
    for _ in range(200):
        delay = retry_delay(error, 1, POLICY)
        assert delay is not None and 0.75 <= delay <= 1.25


def test_default_policy_values() -> None:
    policy = RetryOptions()
    assert (policy.initial_delay, policy.max_delay, policy.max_retry_after) == (0.5, 8.0, 60.0)
    assert retry_delay(APIConnectionError("x"), 1, policy, rand=0.5) == 0.5


def test_connection_errors_always_back_off() -> None:
    from therundown import APITimeoutError

    assert retry_delay(APITimeoutError(3), 1, POLICY, rand=0.5) == 1.0
    assert retry_delay(APIConnectionError("x"), 3, POLICY, rand=0.5) == 4.0


@pytest.mark.parametrize("status", [408, 500, 502, 503, 504])
def test_retryable_statuses_get_a_backoff(status: int) -> None:
    assert retry_delay(api_error(status), 2, POLICY, rand=0.5) == 2.0


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 501, 505])
def test_other_statuses_get_no_delay(status: int) -> None:
    assert retry_delay(api_error(status), 1, POLICY, rand=0.5) is None


def test_non_api_errors_get_no_delay() -> None:
    assert retry_delay(ValueError("x"), 1, POLICY, rand=0.5) is None
    assert retry_delay(KeyError("x"), 1, POLICY, rand=0.5) is None


def test_retry_after_sets_the_wait() -> None:
    error = api_error(429, {"error": "Rate limit exceeded"}, {"Retry-After": "2"})
    assert retry_delay(error, 1, POLICY, rand=0.0) == 2.0
    assert retry_delay(error, 4, POLICY, rand=0.0) == 2.0
    assert retry_delay(error, 1, POLICY, rand=1.0) == pytest.approx(2.25)
    assert retry_delay(error, 1, POLICY, rand=0.4) == pytest.approx(2.1)


def test_retry_after_zero_is_a_zero_wait() -> None:
    error = api_error(429, {"error": "Rate limit exceeded"}, {"Retry-After": "0"})
    assert retry_delay(error, 1, POLICY, rand=0.0) == 0.0


def test_retry_after_applies_to_server_errors_too() -> None:
    error = api_error(503, None, {"Retry-After": "3"})
    assert retry_delay(error, 1, POLICY, rand=0.0) == 3.0


def test_retry_after_at_the_limit_is_waited_out_and_above_it_is_not() -> None:
    at_limit = api_error(429, {"error": "Rate limit exceeded"}, {"Retry-After": "60"})
    above = api_error(429, {"error": "Rate limit exceeded"}, {"Retry-After": "60.5"})
    assert retry_delay(at_limit, 1, POLICY, rand=0.0) == 60.0
    assert retry_delay(above, 1, POLICY, rand=0.0) is None


def test_retry_after_limit_follows_the_policy() -> None:
    strict = RetryOptions(max_retry_after=1.0)
    error = api_error(429, {"error": "Rate limit exceeded"}, {"Retry-After": "2"})
    assert retry_delay(error, 1, strict, rand=0.0) is None
    assert retry_delay(error, 1, RetryOptions(max_retry_after=2.0), rand=0.0) == 2.0


@pytest.mark.parametrize(
    "body",
    [{"error": "Daily data point limit reached"}, {"error": "Monthly data point limit reached"}],
)
def test_data_point_limits_get_no_delay(body: Dict[str, Any]) -> None:
    assert retry_delay(api_error(429, body, {"Retry-After": "1"}), 1, POLICY, rand=0.0) is None
    assert retry_delay(api_error(429, body), 1, POLICY, rand=0.0) is None


def test_rate_limit_without_retry_after_backs_off() -> None:
    error = api_error(429, {"error": "Rate limit exceeded"})
    assert retry_delay(error, 3, POLICY, rand=0.5) == 4.0


def test_unknown_429_without_retry_after_backs_off() -> None:
    assert retry_delay(api_error(429), 1, POLICY, rand=0.5) == 1.0


def test_retry_after_http_date_is_used() -> None:
    soon = email.utils.formatdate(time.time() + 20, usegmt=True)
    error = api_error(503, None, {"Retry-After": soon})
    delay = retry_delay(error, 1, POLICY, rand=0.0)
    assert delay is not None and 15 <= delay <= 20.5


def test_retry_delay_never_goes_negative() -> None:
    results: List[Optional[float]] = []
    for attempt in range(1, 8):
        for rand in (0.0, 0.5, 0.999):
            results.append(retry_delay(APIConnectionError("x"), attempt, POLICY, rand=rand))
    assert all(value is not None and value > 0 for value in results)
