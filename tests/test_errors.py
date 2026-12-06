"""Error classes, their fields, and what they never reveal."""

from __future__ import annotations

from typing import Any, Dict, Optional

import httpx
import pytest

import therundown
from conftest import KEY, json_response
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
    StreamActionError,
    StreamBufferOverflowError,
    StreamClosedError,
    TheRundownError,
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
        (502, ServerError),
        (503, ServerError),
        (504, ServerError),
        (599, ServerError),
        (402, APIError),
        (405, APIError),
        (409, APIError),
        (418, APIError),
        (422, APIError),
        (301, APIError),
    ],
)
async def test_status_maps_to_class(make_driver: Any, status: int, expected: type) -> None:
    driver = make_driver([httpx.Response(status, json={"message": "nope"})])
    error = await failing_call(driver)
    assert type(error) is expected
    assert error.status == status
    assert isinstance(error, APIError)
    assert isinstance(error, TheRundownError)
    assert isinstance(error, Exception)
    assert driver.recorder.calls == 1


def test_class_hierarchy() -> None:
    for cls in (
        BadRequestError,
        AuthenticationError,
        PermissionDeniedError,
        NotFoundError,
        RateLimitError,
        ServerError,
    ):
        assert issubclass(cls, APIError)
    assert issubclass(APITimeoutError, APIConnectionError)
    assert issubclass(InvalidArgumentError, ValueError)
    for cls in (
        APIError,
        APIConnectionError,
        InvalidArgumentError,
        MissingAPIKeyError,
        UnexpectedResponseError,
        StreamClosedError,
        StreamBufferOverflowError,
        StreamActionError,
    ):
        assert issubclass(cls, TheRundownError)
    assert not issubclass(APIConnectionError, APIError)
    assert not issubclass(MissingAPIKeyError, APIError)


def test_every_error_class_is_exported_at_top_level() -> None:
    for name in (
        "TheRundownError",
        "APIError",
        "APIConnectionError",
        "APITimeoutError",
        "AuthenticationError",
        "BadRequestError",
        "InvalidArgumentError",
        "MissingAPIKeyError",
        "NotFoundError",
        "PermissionDeniedError",
        "RateLimitError",
        "ServerError",
        "UnexpectedResponseError",
    ):
        assert name in therundown.__all__
        assert issubclass(getattr(therundown, name), TheRundownError)


# ---- fields ---------------------------------------------------------------------------------


async def test_message_comes_from_body_message_first(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"message": "from message", "error": "other"})])
    error = await failing_call(driver)
    assert error.message == "from message"
    assert error.args == ("from message",)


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
        (401, "Unauthorized"),
        (403, "Forbidden"),
        (404, "Not Found"),
        (429, "Too Many Requests"),
        (500, "Internal Server Error"),
        (502, "Bad Gateway"),
        (503, "Service Unavailable"),
    ],
)
async def test_empty_body_uses_the_reason_phrase(
    make_driver: Any, status: int, phrase: str
) -> None:
    driver = make_driver([httpx.Response(status)])
    error = await failing_call(driver)
    assert error.message == phrase
    assert error.body is None


@pytest.mark.parametrize(
    "status, phrase",
    [
        (405, "Method Not Allowed"),
        (409, "Conflict"),
        (413, "Content Too Large"),
        (422, "Unprocessable Content"),
        (501, "Not Implemented"),
    ],
)
async def test_reason_phrase_for_less_common_statuses(
    make_driver: Any, status: int, phrase: str
) -> None:
    driver = make_driver([httpx.Response(status)])
    assert (await failing_call(driver)).message == phrase


async def test_unlisted_status_message_is_still_readable(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(418)])
    assert (await failing_call(driver)).message == "HTTP 418"


async def test_code_comes_from_the_body(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"message": "m", "code": "bad_param"})])
    assert (await failing_call(driver)).code == "bad_param"
    driver = make_driver([httpx.Response(400, json={"message": "m", "code": 12})])
    assert (await failing_call(driver)).code is None
    driver = make_driver([httpx.Response(400, json={"message": "m"})])
    assert (await failing_call(driver)).code is None


async def test_request_id_from_x_request_id(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(500, headers={"X-Request-Id": "req-1", "CF-Ray": "ray-1"})]
    )
    assert (await failing_call(driver)).request_id == "req-1"


async def test_request_id_falls_back_to_cf_ray(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(500, headers={"CF-Ray": "ray-1"})])
    assert (await failing_call(driver)).request_id == "ray-1"


async def test_request_id_is_none_without_headers(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(500)])
    assert (await failing_call(driver)).request_id is None


async def test_blank_request_id_is_ignored(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(500, headers={"X-Request-Id": "  ", "CF-Ray": "ray-2"})])
    assert (await failing_call(driver)).request_id == "ray-2"


async def test_body_is_parsed_json(make_driver: Any) -> None:
    payload = {"message": "m", "detail": {"a": [1, 2]}}
    driver = make_driver([httpx.Response(400, json=payload)])
    assert (await failing_call(driver)).body == payload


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


async def test_body_is_none_when_empty(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(500, content=b"")])
    assert (await failing_call(driver)).body is None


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


async def test_post_method_is_recorded(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, json={"message": "bad legs"})])
    with pytest.raises(BadRequestError) as info:
        await driver.call("odds.parlay_book", {"legs": []})
    assert info.value.method == "POST"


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


async def test_str_format_without_request_id(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(404, json={"message": "no such event"})])
    assert str(await failing_call(driver)) == "HTTP 404 from GET /api/v2/events/x: no such event"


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


async def test_permission_denied_fields_default_to_none(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(403, json={"message": "no"})])
    error = await failing_call(driver)
    assert isinstance(error, PermissionDeniedError)
    assert error.feature is None
    assert error.required_tier is None
    assert error.earliest_available_date is None
    assert error.history_days_limit is None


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


async def test_rate_limit_fields_default_to_none(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(429, json={"error": "Rate limit exceeded"})])
    error = await failing_call(driver)
    assert isinstance(error, RateLimitError)
    assert error.limit is None
    assert error.used is None
    assert error.retry_after is None


# ---- bad 2xx bodies -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status, content",
    [
        (200, b"<html>maintenance</html>"),
        (200, b"not json at all"),
        (200, b""),
        (200, b"   \n"),
        (204, b""),
        (200, b'{"truncated": '),
    ],
    ids=["html", "text", "empty", "blank", "204", "truncated"],
)
async def test_unusable_success_body(make_driver: Any, status: int, content: bytes) -> None:
    driver = make_driver([httpx.Response(status, content=content)])
    with pytest.raises(UnexpectedResponseError) as info:
        await driver.call("sports.list")
    error = info.value
    assert error.status == status
    assert error.body == content.decode()
    assert error.response.status == status
    assert isinstance(error, TheRundownError)
    assert not isinstance(error, APIError)


async def test_unexpected_response_keeps_body_text(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(200, text="<html>maintenance</html>")])
    with pytest.raises(UnexpectedResponseError) as info:
        await driver.call("sports.list")
    assert info.value.body == "<html>maintenance</html>"
    assert "not JSON" in str(info.value)


async def test_empty_body_message(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(200, content=b"")])
    with pytest.raises(UnexpectedResponseError, match="empty body"):
        await driver.call("sports.list")


async def test_unexpected_response_body_is_redacted_under_query_auth(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(200, text=f"<html>see https://x.example/?key={KEY}&a=1</html>")],
        auth="query",
    )
    with pytest.raises(UnexpectedResponseError) as info:
        await driver.call("sports.list")
    assert KEY not in info.value.body
    assert KEY not in str(info.value)


async def test_valid_json_of_the_wrong_shape_is_not_an_error(make_driver: Any) -> None:
    driver = make_driver([json_response([1, 2, 3])])
    result = await driver.call("sports.list")
    assert result.response.status == 200


# ---- transport failures --------------------------------------------------------------------------


async def test_read_timeout_becomes_api_timeout_error(make_driver: Any) -> None:
    original = httpx.ReadTimeout("timed out")
    driver = make_driver([original], timeout=12)
    with pytest.raises(APITimeoutError) as info:
        await driver.call("sports.list")
    error = info.value
    assert error.timeout == 12
    assert error.__cause__ is original
    assert isinstance(error, APIConnectionError)
    assert "12" in str(error)
    assert driver.recorder.calls == 1


async def test_per_call_timeout_is_reported(make_driver: Any) -> None:
    driver = make_driver([httpx.ConnectTimeout("slow")])
    with pytest.raises(APITimeoutError) as info:
        await driver.call("sports.list", timeout=2.5)
    assert info.value.timeout == 2.5


async def test_connect_error_becomes_api_connection_error(make_driver: Any) -> None:
    original = httpx.ConnectError("connection refused")
    driver = make_driver([original])
    with pytest.raises(APIConnectionError) as info:
        await driver.call("sports.list")
    error = info.value
    assert type(error) is APIConnectionError
    assert error.__cause__ is original
    assert "connection refused" in str(error)


async def test_other_transport_errors_are_connection_errors(make_driver: Any) -> None:
    for original in (
        httpx.RemoteProtocolError("peer closed"),
        httpx.ReadError("reset"),
        httpx.WriteError("broken pipe"),
        httpx.PoolTimeout("no connection"),
    ):
        driver = make_driver([original])
        with pytest.raises(APIConnectionError) as info:
            await driver.call("sports.list")
        assert info.value.__cause__ is original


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


async def test_header_auth_keeps_the_original_error_as_cause(make_driver: Any) -> None:
    original = httpx.ConnectError("boom", request=hostile_request())
    driver = make_driver([original])
    with pytest.raises(APIConnectionError) as info:
        await driver.call("sports.list")
    assert info.value.__cause__ is original


async def test_query_auth_http_errors_hide_the_key(make_driver: Any) -> None:
    driver = make_driver(
        [
            httpx.Response(
                500,
                json={"message": f"upstream failed for https://x/?key={KEY}&a=b", "echo": KEY},
                headers={"X-Echo": f"/next?key={KEY}"},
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


async def test_query_auth_location_header_is_redacted(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(302, headers={"Location": f"https://elsewhere.example/?key={KEY}"})],
        auth="query",
    )
    error = await failing_call(driver)
    assert KEY not in error.headers["Location"]
    assert KEY not in str(error)
    assert KEY not in repr(error.headers)
    assert KEY not in repr(error.response)


async def test_query_auth_non_json_error_body_is_redacted(make_driver: Any) -> None:
    driver = make_driver(
        [httpx.Response(502, text=f"<html>GET /api/v2/sports?key={KEY} failed</html>")],
        auth="query",
    )
    error = await failing_call(driver)
    assert KEY not in str(error.body)
    assert "502" in str(error)


async def test_query_auth_redacts_a_bare_key_echo(make_driver: Any) -> None:
    driver = make_driver([httpx.Response(400, text=f"bad key {KEY} supplied")], auth="query")
    error = await failing_call(driver)
    assert KEY not in str(error.body)


# ---- misc -----------------------------------------------------------------------------------------


def test_missing_api_key_error_message() -> None:
    error = MissingAPIKeyError()
    assert "API key" in str(error)
    assert "THERUNDOWN_API_KEY" in str(error)


def test_invalid_argument_error_is_a_value_error() -> None:
    with pytest.raises(ValueError):
        raise InvalidArgumentError("x")


async def test_error_for_every_4xx_5xx_keeps_a_status(make_driver: Any) -> None:
    seen: Optional[int] = None
    for status in (400, 401, 403, 404, 429, 500, 503):
        driver = make_driver([httpx.Response(status)])
        error = await failing_call(driver)
        seen = error.status
        assert seen == status
