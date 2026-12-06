"""Client construction, authentication, headers, redirects, options and lifecycle."""

from __future__ import annotations

import asyncio
import json
import math
from typing import Any, Dict

import httpx
import pytest

from conftest import KEY, TINY_RETRY, Recorder, json_response
from therundown import (
    APIError,
    AsyncTheRundown,
    InvalidArgumentError,
    MissingAPIKeyError,
    RetryOptions,
    TheRundown,
)
from therundown.models import ParlayBookRequest, ParlayLegRequest

CLIENT_CLASSES = [TheRundown, AsyncTheRundown]


def client_ids(cls: Any) -> str:
    return str(cls.__name__)


# ---- constructor validation --------------------------------------------------------------


@pytest.mark.parametrize("cls", CLIENT_CLASSES, ids=client_ids)
class TestConstructorValidation:
    def test_bad_auth(self, cls: Any) -> None:
        for bad in ("cookie", "Header", "", None, 1):
            with pytest.raises(InvalidArgumentError, match="auth"):
                cls(KEY, auth=bad)

    @pytest.mark.parametrize(
        "url",
        [
            "",
            "   ",
            "therundown.io",
            "ftp://therundown.io",
            "ws://therundown.io",
            "https://",
            "https://user:pass@therundown.io",
            "https://user@therundown.io",
            "https://therundown.io?key=abc",
            "https://therundown.io/path?x=1",
            "https://therundown.io#frag",
            None,
            42,
        ],
    )
    def test_bad_base_url(self, cls: Any, url: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="base_url"):
            cls(KEY, base_url=url)

    @pytest.mark.parametrize(
        "url, expected",
        [
            ("https://therundown.io/", "https://therundown.io"),
            ("http://127.0.0.1:8080", "http://127.0.0.1:8080"),
            ("  https://example.test/root/  ", "https://example.test/root"),
        ],
    )
    def test_good_base_url_is_normalised(self, cls: Any, url: str, expected: str) -> None:
        assert cls(KEY, base_url=url).base_url == expected

    def test_default_base_url(self, cls: Any) -> None:
        assert cls(KEY).base_url == "https://therundown.io"

    @pytest.mark.parametrize("timeout", [0, -1, -0.5, True, False, "5", None, math.inf, math.nan])
    def test_bad_timeout(self, cls: Any, timeout: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="timeout"):
            cls(KEY, timeout=timeout)

    @pytest.mark.parametrize("value", [-1, 11, 1.5, True, "2", None])
    def test_bad_max_retries(self, cls: Any, value: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="max_retries"):
            cls(KEY, max_retries=value)

    @pytest.mark.parametrize("value", [0, 1, 10])
    def test_good_max_retries(self, cls: Any, value: int) -> None:
        cls(KEY, max_retries=value)

    @pytest.mark.parametrize("key", ["", "   ", "\t\n"])
    def test_blank_key(self, cls: Any, key: str) -> None:
        with pytest.raises(InvalidArgumentError, match="api_key"):
            cls(key)

    @pytest.mark.parametrize("key", [123, b"abc", ["abc"], object()])
    def test_non_string_key(self, cls: Any, key: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="api_key"):
            cls(key)

    @pytest.mark.parametrize("key", ["abc\ndef", "abc\x00def", "ab\rc", "ab\x7fc", "a\tb"])
    def test_key_with_control_characters(self, cls: Any, key: str) -> None:
        with pytest.raises(InvalidArgumentError, match="control characters"):
            cls(key)

    def test_key_that_cannot_be_a_header_value(self, cls: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="HTTP header"):
            cls("key-✓")

    def test_error_message_never_holds_the_key(self, cls: Any) -> None:
        secret = "secret-✓-value"
        with pytest.raises(InvalidArgumentError) as info:
            cls(secret)
        assert secret not in str(info.value)

    @pytest.mark.parametrize("headers", [["a", "b"], "x: y", 5, ("a", "b")])
    def test_non_mapping_headers(self, cls: Any, headers: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="headers"):
            cls(KEY, headers=headers)

    @pytest.mark.parametrize("headers", [{"a": 1}, {1: "a"}, {"a": None}])
    def test_non_string_header_entries(self, cls: Any, headers: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="headers"):
            cls(KEY, headers=headers)

    @pytest.mark.parametrize("retry", [{"initial_delay": 1}, 3, "fast"])
    def test_retry_must_be_retry_options(self, cls: Any, retry: Any) -> None:
        with pytest.raises(InvalidArgumentError, match="retry"):
            cls(KEY, retry=retry)

    def test_retry_options_are_accepted(self, cls: Any) -> None:
        cls(KEY, retry=RetryOptions(initial_delay=0.1))


def test_sync_client_rejects_other_http_clients() -> None:
    with pytest.raises(InvalidArgumentError, match="httpx.Client"):
        TheRundown(KEY, http_client=httpx.AsyncClient())  # type: ignore[arg-type]
    with pytest.raises(InvalidArgumentError, match="httpx.Client"):
        TheRundown(KEY, http_client="client")  # type: ignore[arg-type]


def test_async_client_rejects_other_http_clients() -> None:
    with pytest.raises(InvalidArgumentError, match="httpx.AsyncClient"):
        AsyncTheRundown(KEY, http_client=httpx.Client())  # type: ignore[arg-type]
    with pytest.raises(InvalidArgumentError, match="httpx.AsyncClient"):
        AsyncTheRundown(KEY, http_client=object())  # type: ignore[arg-type]


# ---- where the key comes from ------------------------------------------------------------


@pytest.mark.parametrize("cls", CLIENT_CLASSES, ids=client_ids)
class TestKeySources:
    def test_no_key_anywhere(self, cls: Any) -> None:
        assert cls().has_api_key is False

    def test_key_from_primary_env_name(self, cls: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("THERUNDOWN_API_KEY", "from-env")
        assert cls().has_api_key is True

    def test_key_from_fallback_env_name(self, cls: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("RUNDOWN_KEY", "from-fallback")
        assert cls().has_api_key is True

    def test_blank_primary_falls_through_to_fallback(
        self, cls: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("THERUNDOWN_API_KEY", "   ")
        assert cls().has_api_key is False
        monkeypatch.setenv("RUNDOWN_KEY", "fallback")
        assert cls().has_api_key is True

    def test_invalid_env_value_is_rejected_and_named(
        self, cls: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("THERUNDOWN_API_KEY", "bad\x01key")
        with pytest.raises(InvalidArgumentError, match="THERUNDOWN_API_KEY"):
            cls()

    def test_explicit_key_ignores_a_bad_env_value(
        self, cls: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("THERUNDOWN_API_KEY", "bad\x01key")
        assert cls(KEY).has_api_key is True

    def test_key_is_stripped(self, cls: Any) -> None:
        assert cls("  padded  ").has_api_key is True


async def test_env_key_is_sent_primary_first(
    make_driver: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("THERUNDOWN_API_KEY", "primary-key")
    monkeypatch.setenv("RUNDOWN_KEY", "fallback-key")
    driver = make_driver(api_key=None)
    await driver.call("sports.list")
    assert driver.recorder.last.headers["X-TheRundown-Key"] == "primary-key"


async def test_fallback_env_key_is_sent(make_driver: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RUNDOWN_KEY", "fallback-key")
    driver = make_driver(api_key=None)
    await driver.call("sports.list")
    assert driver.recorder.last.headers["X-TheRundown-Key"] == "fallback-key"


async def test_explicit_key_wins_over_env(
    make_driver: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("THERUNDOWN_API_KEY", "primary-key")
    monkeypatch.setenv("RUNDOWN_KEY", "fallback-key")
    driver = make_driver(api_key="explicit-key")
    await driver.call("sports.list")
    assert driver.recorder.last.headers["X-TheRundown-Key"] == "explicit-key"


async def test_key_whitespace_is_stripped_on_the_wire(make_driver: Any) -> None:
    driver = make_driver(api_key="  padded-key \n")
    await driver.call("sports.list")
    assert driver.recorder.last.headers["X-TheRundown-Key"] == "padded-key"


# ---- header and query authentication ---------------------------------------------------------


async def test_header_auth_is_the_default(make_driver: Any) -> None:
    driver = make_driver()
    assert driver.client.auth == "header"
    await driver.call("sports.list")
    request = driver.recorder.last
    assert request.headers["X-TheRundown-Key"] == KEY
    assert "key" not in request.url.params
    assert KEY not in str(request.url)


async def test_query_auth_puts_the_key_in_the_url(make_driver: Any) -> None:
    driver = make_driver(auth="query")
    assert driver.client.auth == "query"
    await driver.call("sports.dates", 4, offset=25)
    request = driver.recorder.last
    assert "X-TheRundown-Key" not in request.headers
    assert request.url.params["key"] == KEY
    assert [list(p) for p in request.url.params.multi_items()] == [
        ["offset", "25"],
        ["key", KEY],
    ]


async def test_query_auth_with_a_body_call(make_driver: Any) -> None:
    driver = make_driver(auth="query")
    await driver.call("odds.parlay_book", {"legs": [{"event_id": "e", "market_id": 1}]})
    request = driver.recorder.last
    assert request.url.params["key"] == KEY
    assert "X-TheRundown-Key" not in request.headers


@pytest.mark.parametrize("cls", CLIENT_CLASSES, ids=client_ids)
def test_key_never_appears_in_repr_or_str(cls: Any) -> None:
    secret = "super-secret-key-9876"
    for auth in ("header", "query"):
        client = cls(secret, auth=auth)
        for text in (repr(client), str(client)):
            assert secret not in text
            assert "has_api_key=True" in text
            assert f"auth='{auth}'" in text


@pytest.mark.parametrize("cls", CLIENT_CLASSES, ids=client_ids)
def test_has_api_key(cls: Any) -> None:
    assert cls(KEY).has_api_key is True
    assert cls().has_api_key is False
    assert "has_api_key=False" in repr(cls())


# ---- headers ---------------------------------------------------------------------------------


async def test_default_headers(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call("sports.list")
    headers = driver.recorder.last.headers
    assert headers["User-Agent"].startswith("therundown-python/")
    assert headers["Accept"] == "application/json"
    assert headers.get_list("User-Agent") == [headers["User-Agent"]]


async def test_client_level_headers_are_sent(make_driver: Any) -> None:
    driver = make_driver(headers={"X-Team": "red", "X-Other": "1"})
    await driver.call("sports.list")
    headers = driver.recorder.last.headers
    assert headers["X-Team"] == "red"
    assert headers["X-Other"] == "1"


async def test_extra_headers_per_call_and_override(make_driver: Any) -> None:
    driver = make_driver(headers={"X-Team": "red"})
    await driver.call("sports.list", extra_headers={"X-Team": "blue", "X-Call": "yes"})
    headers = driver.recorder.last.headers
    assert headers.get_list("X-Team") == ["blue"]
    assert headers["X-Call"] == "yes"
    await driver.call("sports.list")
    assert driver.recorder.last.headers.get_list("X-Team") == ["red"]
    assert "X-Call" not in driver.recorder.last.headers


async def test_extra_headers_must_be_a_string_mapping(make_driver: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError, match="extra_headers"):
        await driver.call("sports.list", extra_headers=["a"])
    with pytest.raises(InvalidArgumentError, match="extra_headers"):
        await driver.call("sports.list", extra_headers={"a": 1})
    assert driver.recorder.calls == 0


async def test_header_names_ignore_case_for_user_agent(make_driver: Any) -> None:
    driver = make_driver(headers={"user-agent": "my-app/2.0"})
    await driver.call("sports.list")
    assert driver.recorder.last.headers.get_list("user-agent") == ["my-app/2.0"]
    await driver.call("sports.list", extra_headers={"USER-AGENT": "per-call/1"})
    assert driver.recorder.last.headers.get_list("User-Agent") == ["per-call/1"]


async def test_accept_header_can_be_replaced_in_any_case(make_driver: Any) -> None:
    driver = make_driver(headers={"ACCEPT": "application/json; charset=utf-8"})
    await driver.call("sports.list")
    assert driver.recorder.last.headers.get_list("accept") == ["application/json; charset=utf-8"]


async def test_custom_key_header_never_changes_the_key_sent(make_driver: Any) -> None:
    driver = make_driver(headers={"x-therundown-key": "evil-client-level"})
    await driver.call("sports.list", extra_headers={"X-THERUNDOWN-KEY": "evil-per-call"})
    assert driver.recorder.last.headers.get_list("x-therundown-key") == [KEY]


# ---- redirects -------------------------------------------------------------------------------


async def test_redirects_are_not_followed(make_driver: Any) -> None:
    redirect = httpx.Response(302, headers={"Location": "https://elsewhere.example/api/v2/sports"})
    driver = make_driver([redirect])
    with pytest.raises(APIError) as info:
        await driver.call("sports.list")
    assert type(info.value) is APIError
    assert info.value.status == 302
    assert "redirect" in info.value.message
    assert info.value.headers["Location"] == "https://elsewhere.example/api/v2/sports"
    assert driver.recorder.calls == 1


async def test_redirects_are_not_followed_even_when_the_http_client_follows(
    kind: str,
) -> None:
    recorder = Recorder([httpx.Response(301, headers={"Location": "/api/v2/other"})])
    transport = httpx.MockTransport(recorder)
    if kind == "async":
        http_async = httpx.AsyncClient(transport=transport, follow_redirects=True)
        client_a = AsyncTheRundown(KEY, http_client=http_async, max_retries=0)
        with pytest.raises(APIError) as info:
            await client_a.sports.list()
        await http_async.aclose()
    else:
        http_sync = httpx.Client(transport=transport, follow_redirects=True)
        client_s = TheRundown(KEY, http_client=http_sync, max_retries=0)
        with pytest.raises(APIError) as info:
            client_s.sports.list()
        http_sync.close()
    assert info.value.status == 301
    assert recorder.calls == 1


# ---- per-call options -------------------------------------------------------------------------


@pytest.mark.parametrize("timeout", [0, -1, True, "3", math.inf, math.nan])
async def test_bad_per_call_timeout(make_driver: Any, timeout: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError, match="timeout"):
        await driver.call("sports.list", timeout=timeout)
    assert driver.recorder.calls == 0


@pytest.mark.parametrize("value", [-1, 11, 2.5, True, "1"])
async def test_bad_per_call_max_retries(make_driver: Any, value: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError, match="max_retries"):
        await driver.call("sports.list", max_retries=value)
    assert driver.recorder.calls == 0


async def test_good_per_call_options_are_accepted(make_driver: Any) -> None:
    driver = make_driver()
    result = await driver.call("sports.list", timeout=5, max_retries=3)
    assert result.response.status == 200


async def test_per_call_timeout_reaches_the_transport(make_driver: Any) -> None:
    driver = make_driver(timeout=30)
    await driver.call("sports.list")
    assert driver.recorder.last.extensions["timeout"] == {
        "connect": 30.0,
        "read": 30.0,
        "write": 30.0,
        "pool": 30.0,
    }
    await driver.call("sports.list", timeout=2.5)
    assert driver.recorder.last.extensions["timeout"]["read"] == 2.5


async def test_bad_per_call_options_are_checked_before_the_key(make_driver: Any) -> None:
    driver = make_driver(api_key=None)
    with pytest.raises(InvalidArgumentError):
        await driver.call("sports.list", timeout=0)


# ---- the request escape hatch -------------------------------------------------------------------


async def test_request_returns_plain_json(make_driver: Any) -> None:
    payload: Dict[str, Any] = {"sports": [{"sport_id": 4, "sport_name": "NBA"}], "extra": [1, 2]}
    driver = make_driver([json_response(payload)])
    result = await driver.call("request", "GET", "/api/v2/sports", keyless=True)
    assert result.data == payload
    assert type(result.data) is dict
    assert type(result.data["sports"][0]) is dict
    assert driver.recorder.last.method == "GET"
    assert driver.recorder.last.url.path == "/api/v2/sports"


async def test_request_keyless_with_no_key_sends_no_key(make_driver: Any) -> None:
    driver = make_driver(api_key=None)
    await driver.call("request", "GET", "/api/v2/sports", keyless=True)
    assert "X-TheRundown-Key" not in driver.recorder.last.headers


async def test_request_requires_a_key_unless_keyless(make_driver: Any) -> None:
    driver = make_driver(api_key=None)
    with pytest.raises(MissingAPIKeyError):
        await driver.call("request", "GET", "/api/v2/sports")
    assert driver.recorder.calls == 0


async def test_request_query_mapping_lists_and_none(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call(
        "request",
        "GET",
        "/api/v2/x",
        query={"ids": [1, 2, 3], "one": "a", "skip": None, "flag": True, "n": 5},
    )
    pairs = [list(p) for p in driver.recorder.last.url.params.multi_items()]
    assert pairs == [["ids", "1,2,3"], ["one", "a"], ["flag", "true"], ["n", "5"]]


async def test_request_empty_list_is_rejected(make_driver: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError):
        await driver.call("request", "GET", "/api/v2/x", query={"ids": []})
    assert driver.recorder.calls == 0


async def test_request_post_with_mapping_body_and_options(make_driver: Any) -> None:
    driver = make_driver()
    await driver.call(
        "request",
        "POST",
        "/api/v2/odds/parlay-book",
        body={"legs": [1]},
        extra_headers={"X-Mark": "1"},
        timeout=4,
        max_retries=0,
    )
    request = driver.recorder.last
    assert request.method == "POST"
    assert json.loads(request.content) == {"legs": [1]}
    assert request.headers["Content-Type"] == "application/json"
    assert request.headers["X-Mark"] == "1"


async def test_request_response_type_builds_models(make_driver: Any) -> None:
    from therundown.models import SportsResponse

    driver = make_driver([json_response({"sports": [{"sport_id": 4}]})])
    result = await driver.call("request", "GET", "/api/v2/sports", response_type=SportsResponse)
    assert isinstance(result.data, SportsResponse)


# ---- bodies -----------------------------------------------------------------------------------


async def test_body_may_be_a_model(make_driver: Any) -> None:
    driver = make_driver()
    body = ParlayBookRequest(
        legs=[
            ParlayLegRequest(event_id="e1", market_id=1),
            ParlayLegRequest(event_id="e2", market_id=2, period_id=0),
        ],
        limit=5,
    )
    await driver.call("odds.parlay_book", body)
    assert json.loads(driver.recorder.last.content) == {
        "legs": [
            {"event_id": "e1", "market_id": 1},
            {"event_id": "e2", "market_id": 2, "period_id": 0},
        ],
        "limit": 5,
    }


async def test_body_may_be_a_dict(make_driver: Any) -> None:
    driver = make_driver()
    body = {"legs": [{"event_id": "e1", "market_id": 1}]}
    await driver.call("odds.parlay_book", body)
    assert json.loads(driver.recorder.last.content) == body
    assert driver.recorder.last.headers["Content-Type"] == "application/json"


@pytest.mark.parametrize("body", [[{"legs": []}], "legs", 5, ("legs",)])
async def test_non_mapping_body_is_rejected(make_driver: Any, body: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError, match="body"):
        await driver.call("odds.parlay_book", body)
    assert driver.recorder.calls == 0


async def test_body_that_is_not_json_is_rejected(make_driver: Any) -> None:
    driver = make_driver()
    with pytest.raises(InvalidArgumentError, match="JSON"):
        await driver.call("odds.parlay_book", {"legs": {1, 2}})
    with pytest.raises(InvalidArgumentError, match="JSON"):
        await driver.call("odds.parlay_book", {"limit": float("nan")})
    assert driver.recorder.calls == 0


async def test_body_error_does_not_leak_the_key(make_driver: Any) -> None:
    driver = make_driver(auth="query")
    with pytest.raises(InvalidArgumentError) as info:
        await driver.call("odds.parlay_book", "nope")
    assert KEY not in str(info.value)


# ---- lifecycle --------------------------------------------------------------------------------


def test_sync_close_closes_an_sdk_owned_http_client() -> None:
    client = TheRundown(KEY)
    assert client._http.is_closed is False
    client.close()
    assert client._http.is_closed is True
    client.close()  # a second close is harmless


def test_sync_close_leaves_a_user_http_client_open() -> None:
    http = httpx.Client(transport=httpx.MockTransport(Recorder()))
    client = TheRundown(KEY, http_client=http)
    client.close()
    assert http.is_closed is False
    http.close()


def test_sync_context_manager() -> None:
    with TheRundown(KEY) as client:
        assert client._http.is_closed is False
    assert client._http.is_closed is True


def test_sync_context_manager_with_a_user_http_client() -> None:
    http = httpx.Client(transport=httpx.MockTransport(Recorder()))
    with TheRundown(KEY, http_client=http) as client:
        client.sports.list()
    assert http.is_closed is False
    http.close()


# The two tests below close a real httpx.AsyncClient, whose connection pool needs anyio's task
# lookup. That lookup fails inside pytest-asyncio's runner with anyio 3.5.0 on Python 3.9 (it
# fails for plain httpx too), so they use asyncio.run, which is how applications run it.


def test_async_close_closes_an_sdk_owned_http_client() -> None:
    async def scenario() -> None:
        client = AsyncTheRundown(KEY)
        assert client._http.is_closed is False
        await client.close()
        assert client._http.is_closed is True
        await client.close()

    asyncio.run(scenario())


async def test_async_close_leaves_a_user_http_client_open() -> None:
    http = httpx.AsyncClient(transport=httpx.MockTransport(Recorder()))
    client = AsyncTheRundown(KEY, http_client=http)
    await client.close()
    assert http.is_closed is False
    await http.aclose()


def test_async_context_manager() -> None:
    async def scenario() -> None:
        async with AsyncTheRundown(KEY) as client:
            assert client._http.is_closed is False
        assert client._http.is_closed is True

    asyncio.run(scenario())


async def test_async_context_manager_with_a_user_http_client() -> None:
    http = httpx.AsyncClient(transport=httpx.MockTransport(Recorder()))
    async with AsyncTheRundown(KEY, http_client=http) as client:
        await client.sports.list()
    assert http.is_closed is False
    await http.aclose()


def test_context_manager_returns_the_client() -> None:
    sync_client = TheRundown(KEY)
    with sync_client as entered:
        assert entered is sync_client


def test_retry_default_is_used_when_not_given() -> None:
    assert TheRundown(KEY)._retry == RetryOptions()
    assert TheRundown(KEY, retry=TINY_RETRY)._retry == TINY_RETRY
