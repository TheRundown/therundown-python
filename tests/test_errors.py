"""Error classes, their fields, and what they never reveal."""

from __future__ import annotations

from typing import Any, Dict

import httpx
import pytest

from conftest import KEY
from therundown import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InvalidArgumentError,
    MissingAPIKeyError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    UnexpectedResponseError,
)

EVENT = ("events.get", "x")  # GET /api/v2/events/x


async def failing_call(driver: Any) -> APIError:
    with pytest.raises(APIError) as info:
        await driver.call(*EVENT)
    return info.value  # type: ignore[no-any-return]


# ---- status to class ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status, expected",
    [
        (400, BadRequestError),
        (401, AuthenticationError),
        (403, PermissionDeniedError),
        (404, NotFoundError),
        (429, RateLimitError),
        (500, ServerError),
        (599, ServerError),
        (402, APIError),
        (422, APIError),
        (499, APIError),
        (301, APIError),
    ],
)
async def test_status_maps_to_class(make_driver: Any, status: int, expected: type) -> None:
    driver = make_driver([httpx.Response(status, json={"message": "nope"})])
    error = await failing_call(driver)
    assert type(error) is expected
    assert error.status == status
    assert isinstance(error, APIError)
    assert driver.recorder.calls == 1


def test_class_hierarchy() -> None:
    assert issubclass(InvalidArgumentError, ValueError)
    assert not issubclass(APIConnectionError, APIError)
    assert not issubclass(MissingAPIKeyError, APIError)


# ---- fields ---------------------------------------------------------------------------------


async def test_message_comes_from_body_message_first(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"message": "from message", "error": "other"})])
    error = await failing_call(driver)
    assert error.message == "from message"
    assert error.args == ("from message",)
    assert error.body == {"message": "from message", "error": "other"}


async def test_message_falls_back_to_body_error(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"error": "from error"})])
    assert (await failing_call(driver)).message == "from error"


@pytest.mark.parametrize("body", [{}, {"message": ""}, {"message": 5}, {"error": None}, [1, 2]])
async def test_message_falls_back_to_reason_phrase(make_driver: Any, body: Any) -> None:
    driver = make_driver([httpx.Response(404, json=body)])
    assert (await failing_call(driver)).message == "Not Found"


@pytest.mark.parametrize(
    "status, phrase",
    [
        (400, "Bad Request"),
        (403, "Forbidden"),
        (404, "Not Found"),
        (413, "Content Too Large"),
        (422, "Unprocessable Content"),
        (503, "Service Unavailable"),
        (418, "HTTP 418"),
    ],
)
async def test_empty_body_uses_the_reason_phrase(
    make_driver: Any, status: int, phrase: str
) -> None:
    error = await failing_call(make_driver([httpx.Response(status)]))
    assert error.message == phrase
    assert error.body is None


async def test_code_comes_from_the_body(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"message": "m", "code": "bad_param"})])
    assert (await failing_call(driver)).code == "bad_param"
    driver = make_driver([httpx.Response(400, json={"message": "m", "code": 12})])
    assert (await failing_call(driver)).code is None
    driver = make_driver([httpx.Response(400, json={"message": "m"})])
    assert (await failing_call(driver)).code is None


async def test_body_is_text_for_non_json(make_driver: Any) -> None:
    driver = make_driver(
        [
            httpx.Response(
                502, text="<html>Bad gateway</html>", headers={"Content-Type": "text/html"}
            )
        ]
    )
    error = await failing_call(driver)
    assert error.body == "<html>Bad gateway</html>"
    assert error.message == "Bad Gateway"
    assert type(error) is ServerError


async def test_headers_and_response_are_kept(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(404, json={"message": "m"}, headers={"X-Custom": "yes", "X-Tier": "pro"})]
    )
    error = await failing_call(driver)
    assert error.headers["X-Custom"] == "yes"
    assert error.response.status == 404
    assert error.response.tier == "pro"
    assert error.response.headers["x-custom"] == "yes"
    assert error.response.retries == 0


async def test_method_and_path_have_no_query_and_no_key(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(404)], auth="query")
    with pytest.raises(NotFoundError) as info:
        await driver.call("sports.dates", 4, offset=25)
    error = info.value
    assert error.method == "GET"
    assert error.path == "/api/v2/sports/4/dates"
    assert KEY not in str(error)
    assert KEY not in repr(error)
    assert "?" not in error.path


@pytest.mark.parametrize(
    "given, expected",
    [
        ("/pricing", "https://therundown.io/pricing"),
        ("/pricing?plan=ultra", "https://therundown.io/pricing?plan=ultra"),
        ("https://example.com/upgrade", "https://example.com/upgrade"),
    ],
)
async def test_upgrade_url(make_driver: Any, given: str, expected: str) -> None:
    driver = make_driver([httpx.Response(403, json={"message": "m", "upgrade_url": given})])
    assert (await failing_call(driver)).upgrade_url == expected


async def test_upgrade_url_absent(make_driver: Any) -> None:
    for body in ({"message": "m"}, {"message": "m", "upgrade_url": ""}, {"upgrade_url": 3}):
        driver = make_driver([httpx.Response(403, json=body)])
        assert (await failing_call(driver)).upgrade_url is None


async def test_str_format_with_request_id(make_driver: Any) -> None:
    driver = make_driver(
        [
            httpx.Response(
                404, json={"message": "no such event"}, headers={"X-Request-Id": "abc-123"}
            )
        ]
    )
    error = await failing_call(driver)
    assert str(error) == "HTTP 404 from GET /api/v2/events/x: no such event (request id abc-123)"


async def test_str_format_without_request_id_or_key(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(404, json={"message": "no such sport"})], api_key=None)
    with pytest.raises(NotFoundError) as info:
        await driver.call("sports.list")
    assert str(info.value) == "HTTP 404 from GET /api/v2/sports: no such sport"


# ---- permission denied ------------------------------------------------------------------------


async def test_permission_denied_fields(make_driver: Any) -> None:
    body = {
        "message": "history window",
        "feature": "history",
        "required_tier": "ultra",
        "earliest_available_date": "2026-01-01",
        "history_days_limit": 30,
        "upgrade_url": "/pricing",
    }
    driver = make_driver([httpx.Response(403, json=body)])
    error = await failing_call(driver)
    assert isinstance(error, PermissionDeniedError)
    assert error.feature == "history"
    assert error.required_tier == "ultra"
    assert error.earliest_available_date == "2026-01-01"
    assert error.history_days_limit == 30
    assert error.upgrade_url == "https://therundown.io/pricing"


async def test_permission_denied_ignores_wrongly_typed_fields(make_driver: Any) -> None:
    body = {"feature": 5, "required_tier": ["x"], "history_days_limit": "30"}
    driver = make_driver([httpx.Response(403, json=body)])
    error = await failing_call(driver)
    assert isinstance(error, PermissionDeniedError)
    assert error.feature is None
    assert error.required_tier is None
    assert error.history_days_limit is None
    driver = make_driver([httpx.Response(403, json={"history_days_limit": True})])
    error = await failing_call(driver)
    assert isinstance(error, PermissionDeniedError)
    assert error.history_days_limit is None


# ---- rate limits -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "body, expected",
    [
        ({"error": "Rate limit exceeded"}, "rate"),
        ({"error": "Daily data point limit reached"}, "daily"),
        ({"error": "Monthly data point limit reached"}, "monthly"),
        ({"message": "Daily limit"}, "daily"),
        ({"error": "Weekly data point limit reached"}, "monthly"),
        ({"error": "x", "period": "daily"}, "daily"),
        ({"error": "x", "period": "monthly"}, "monthly"),
        ({"error": "x", "period": "weekly"}, "monthly"),
        ({"error": "something else"}, "unknown"),
        ({}, "unknown"),
    ],
)
async def test_rate_limit_type_from_body(
    make_driver: Any, body: Dict[str, Any], expected: str
) -> None:
    driver = make_driver([httpx.Response(429, json=body)])
    error = await failing_call(driver)
    assert isinstance(error, RateLimitError)
    assert error.limit_type == expected


@pytest.mark.parametrize(
    "retry_after, expected",
    [("1", "rate"), ("5", "rate"), ("6", "unknown"), ("3600", "unknown")],
)
async def test_rate_limit_type_from_retry_after_when_body_is_silent(
    make_driver: Any, retry_after: str, expected: str
) -> None:
    driver = make_driver([httpx.Response(429, json={}, headers={"Retry-After": retry_after})])
    error = await failing_call(driver)
    assert isinstance(error, RateLimitError)
    assert error.limit_type == expected
    assert error.retry_after == float(retry_after)


async def test_rate_limit_fields(make_driver: Any) -> None:
    body = {"error": "Daily data point limit reached", "limit": 1000, "used": 1001.5}
    driver = make_driver([httpx.Response(429, json=body, headers={"Retry-After": "7200"})])
    error = await failing_call(driver)
    assert isinstance(error, RateLimitError)
    assert error.limit == 1000
    assert error.used == 1001.5
    assert error.retry_after == 7200.0
    assert error.limit_type == "daily"
    assert error.response.retry_after == 7200.0


# ---- bad 2xx bodies -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status, content, message",
    [
        (200, b"<html>maintenance</html>", "not JSON"),
        (200, b'{"truncated": ', "not JSON"),
        (200, b"   \n", "empty body"),
        (204, b"", "empty body"),
    ],
    ids=["html", "truncated", "blank", "204"],
)
async def test_unusable_success_body(
    make_driver: Any, status: int, content: bytes, message: str
) -> None:
    driver = make_driver([httpx.Response(status, content=content)])
    with pytest.raises(UnexpectedResponseError, match=message) as info:
        await driver.call("sports.list")
    error = info.value
    assert error.status == status
    assert error.body == content.decode()
    assert error.response.status == status
    assert not isinstance(error, APIError)


async def test_unexpected_response_body_is_redacted_under_query_auth(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(200, text=f"<html>see https://x.example/?key={KEY}&a=1</html>")],
        auth="query",
    )
    with pytest.raises(UnexpectedResponseError) as info:
        await driver.call("sports.list")
    assert KEY not in info.value.body
    assert KEY not in str(info.value)
    assert info.value.__context__ is None


# ---- transport failures --------------------------------------------------------------------------


async def test_read_timeout_becomes_api_timeout_error(make_driver: Any) -> None:
    original = httpx.ReadTimeout("timed out")
    driver = make_driver([original])
    with pytest.raises(APITimeoutError) as info:
        await driver.call("sports.list", timeout=12)
    error = info.value
    assert error.timeout == 12
    assert error.__cause__ is original
    assert isinstance(error, APIConnectionError)
    assert str(error) == "The request timed out after 12 seconds"
    assert driver.recorder.calls == 1


async def test_connect_error_becomes_api_connection_error(make_driver: Any) -> None:
    original = httpx.ConnectError("connection refused")
    driver = make_driver([original])
    with pytest.raises(APIConnectionError) as info:
        await driver.call("sports.list")
    error = info.value
    assert type(error) is APIConnectionError
    assert error.__cause__ is original
    assert "connection refused" in str(error)


def hostile_request() -> httpx.Request:
    return httpx.Request("GET", f"https://therundown.io/api/v2/sports?key={KEY}")


@pytest.mark.parametrize(
    "make_error",
    [
        lambda: httpx.ConnectError(f"cannot reach https://x/?key={KEY}", request=hostile_request()),
        lambda: httpx.ReadTimeout(f"timed out for {KEY}", request=hostile_request()),
    ],
    ids=["connect", "timeout"],
)
async def test_query_auth_transport_errors_hide_the_key(make_driver: Any, make_error: Any) -> None:
    original = make_error()
    driver = make_driver([original], auth="query")
    with pytest.raises(APIConnectionError) as info:
        await driver.call("sports.list")
    error = info.value
    assert KEY not in str(error)
    assert KEY not in repr(error)
    assert error.__cause__ is not None
    assert KEY not in str(error.__cause__)
    assert KEY not in repr(error.__cause__)
    assert error.__context__ is None
    assert error.__cause__ is not original
    assert not isinstance(error.__cause__, httpx.HTTPError)
    assert not hasattr(error.__cause__, "request")


async def test_query_auth_http_errors_hide_the_key(make_driver: Any) -> None:
    driver = make_driver(
        [
            httpx.Response(
                500,
                json={"message": f"upstream failed for https://x/?key={KEY}&a=b", "echo": KEY},
                headers=[
                    (b"X-Echo", f"/next?key={KEY}".encode()),
                    (b"X-Note", "café".encode()),
                ],
            )
        ],
        auth="query",
    )
    error = await failing_call(driver)
    assert KEY not in str(error)
    assert KEY not in error.message
    assert KEY not in repr(error.body)
    assert "[redacted]" in error.message
    assert KEY not in error.headers["X-Echo"]
    assert KEY not in error.response.headers["X-Echo"]
    assert error.headers["X-Note"] == "café"


async def test_query_auth_non_json_error_body_is_redacted(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(502, text=f"<html>GET /api/v2/sports?key={KEY} failed</html>")],
        auth="query",
    )
    error = await failing_call(driver)
    assert KEY not in str(error.body)
    assert "502" in str(error)


# ---- misc -----------------------------------------------------------------------------------------


def test_missing_api_key_error_message() -> None:
    error = MissingAPIKeyError()
    assert "API key" in str(error)
    assert "THERUNDOWN_API_KEY" in str(error)
