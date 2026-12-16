"""What each failure raises, what it says, and that it never shows the key."""

from __future__ import annotations

import traceback

import httpx
import pytest

from conftest import KEY
from therundown import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    TheRundownError,
    UnexpectedResponseError,
)

REDIRECT = "The API answered with a redirect, which the client does not follow"
PLAN = {
    "feature": "futures",
    "required_tier": "ultra",
    "earliest_available_date": "2026-01-02",
    "history_days_limit": 30,
    "upgrade_url": "/pricing",
}
PRICING = "https://therundown.io/pricing"
NO_PLAN = dict.fromkeys(name for name in PLAN if name != "upgrade_url")


@pytest.mark.parametrize(
    "status, body, kind, says",
    [
        (
            400,
            {"message": "one", "error": "two", "code": "three"},
            BadRequestError,
            {"message": "one", "code": "three"},
        ),
        (
            401,
            {"message": "", "error": "two", "code": 3},
            AuthenticationError,
            {"message": "two"},
        ),
        # Without either, and in a body that is no object, the status speaks.
        (404, {"message": 42}, NotFoundError, {"message": "Not Found"}),
        (404, ["x"], NotFoundError, {"message": "Not Found"}),
        (400, "", BadRequestError, {"message": "Bad Request"}),
        (403, "", PermissionDeniedError, {**NO_PLAN, "message": "Forbidden"}),
        (413, "", APIError, {"message": "Content Too Large"}),
        (422, "", APIError, {"message": "Unprocessable Content"}),
        (499, "", APIError, {"message": "HTTP 499"}),
        (500, "<html>down</html>", ServerError, {"message": "Internal Server Error"}),
        (502, "", ServerError, {"message": "Bad Gateway"}),
        (599, "", ServerError, {"message": "HTTP 599"}),
        (302, "", APIError, {"message": REDIRECT}),
        (399, "", APIError, {"message": REDIRECT}),
        # Some fields belong to one status.
        (
            403,
            PLAN,
            PermissionDeniedError,
            {**PLAN, "message": "Forbidden", "upgrade_url": PRICING},
        ),
        (402, PLAN, APIError, {"message": "Payment Required", "upgrade_url": PRICING}),
        (
            403,
            {"feature": 5, "history_days_limit": "30", "upgrade_url": "https://a.io/plans"},
            PermissionDeniedError,
            {**NO_PLAN, "message": "Forbidden", "upgrade_url": "https://a.io/plans"},
        ),
        (
            403,
            {"feature": "", "history_days_limit": True, "upgrade_url": ""},
            PermissionDeniedError,
            {**NO_PLAN, "message": "Forbidden"},
        ),
        (
            429,
            {"error": "Daily limit reached", "limit": 1000, "used": 1001.5},
            RateLimitError,
            {
                "message": "Daily limit reached",
                "limit_type": "daily",
                "limit": 1000,
                "used": 1001.5,
                "retry_after": 90,
            },
        ),
    ],
)
async def test_what_an_api_error_says(make, status, body, kind, says):
    # No client waits this long, so every error arrives after one request.
    headers = {"X-Request-Id": "req-9", "Retry-After": "90", "Location": "https://a.io/x"}
    api = make((status, body, headers))
    with pytest.raises(APIError) as info:
        await api.call("events.get", "a/b", odds_format="decimal")
    error = info.value
    assert type(error) is kind
    assert len(api.requests) == 1
    common = {"status": status, "method": "GET", "path": "/api/v2/events/a%2Fb"}
    absent = {"code": None, "upgrade_url": None}
    said = dict(vars(error))
    response = said.pop("response")
    assert (response.status, response.headers["Location"]) == (status, "https://a.io/x")
    assert said.pop("headers") is response.headers
    assert said.pop("body") == (body or None)
    assert said == {**common, **absent, "request_id": "req-9", **says}
    text = f"HTTP {status} from GET /api/v2/events/a%2Fb: {says['message']}"
    assert str(error) == f"{text} (request id req-9)"
    assert error.args == (says["message"],)


async def test_an_error_without_a_request_id_or_a_key(make):
    api = make((404, {"message": "no such sport"}, {}), api_key=None)
    with pytest.raises(NotFoundError, match="^HTTP 404 from GET /api/v2/sports: no such sport$"):
        await api.call("sports.list")


async def test_which_limit_a_429_reports(make):
    for body, retry_after, limit_type in (
        ({"error": "DAILY rate limit"}, "1", "daily"),
        ({"message": "daily limit"}, "", "daily"),
        ({"error": "x", "period": "Daily"}, "", "daily"),
        ({"error": "Monthly rate limit"}, "1", "monthly"),
        ({"error": "weekly limit"}, "", "monthly"),
        ({"period": "monthly"}, "", "monthly"),
        ({"period": "weekly"}, "", "monthly"),
        ({"error": "Rate limit exceeded"}, "", "rate"),
        ({}, "5", "rate"),
        ({}, "6", "unknown"),
        ({"error": "slow down"}, "", "unknown"),
    ):
        api = make((429, body, {"Retry-After": retry_after}), max_retries=0)
        with pytest.raises(RateLimitError) as info:
            await api.call("sports.list")
        assert (body, info.value.limit_type) == (body, limit_type)


@pytest.mark.parametrize(
    "status, body, message",
    [
        (200, "<html>maintenance</html>", "a body that is not JSON"),
        (200, '{"sports":', "a body that is not JSON"),
        (200, " \n", "an empty body"),
        (204, "", "an empty body"),
    ],
)
async def test_an_answer_that_cannot_be_read(make, status, body, message):
    api = make((status, body, {"X-Tier": "pro"}))
    with pytest.raises(UnexpectedResponseError) as info:
        await api.call("sports.list")
    error = info.value
    assert str(error) == f"The API answered with {message}"
    assert (error.status, error.body, error.response.tier) == (status, body, "pro")
    assert len(api.requests) == 1


@pytest.mark.parametrize(
    "failure, kind, message",
    [
        (httpx.ReadTimeout("slow"), APITimeoutError, "The request timed out after 2.5 seconds"),
        (httpx.ConnectError(" refused "), APIConnectionError, "Could not reach the API: refused"),
        (httpx.RemoteProtocolError(""), APIConnectionError, "Could not reach the API"),
    ],
)
async def test_no_answer(make, failure, kind, message):
    api = make(failure, timeout=2.5)
    with pytest.raises(APIConnectionError) as info:
        await api.call("sports.list")
    error = info.value
    assert (type(error), str(error), error.__cause__) == (kind, message, failure)
    assert vars(error) == ({"timeout": 2.5} if kind is APITimeoutError else {})


URL = f"https://therundown.io/api/v2/sports?key={KEY}"


@pytest.mark.parametrize(
    "answer",
    [
        httpx.ConnectError(f"cannot reach {URL}", request=httpx.Request("GET", URL)),
        httpx.ReadTimeout(f"no answer to {KEY}", request=httpx.Request("GET", URL)),
        (
            500,
            {"message": f"failed: {URL}&a=b", "echo": KEY},
            {"X-Echo": URL, "X-Note": "café".encode()},
        ),
        (502, f"<html>{URL} failed</html>", {}),
        (200, f"<html>{URL}</html>", {}),
    ],
)
async def test_a_key_in_the_url_is_never_shown(make, answer):
    api = make(answer, auth="query", max_retries=0)
    with pytest.raises(TheRundownError) as info:
        await api.call("sports.list")
    assert KEY in str(api.requests[0].url)
    error = info.value
    shown = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    for part in (error, error.__cause__, error.__context__):
        shown += f"{part!r} {vars(part) if part else None}"
    assert "[redacted]" in shown
    assert KEY not in shown
    if isinstance(error, ServerError) and "X-Note" in error.headers:
        assert error.headers["X-Note"] == "café"
