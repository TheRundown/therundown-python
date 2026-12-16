"""What a client sends, and what it refuses to send."""

from __future__ import annotations

import asyncio
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

from conftest import KEY
from therundown import (
    APIConnectionError,
    APITimeoutError,
    AsyncTheRundown,
    InvalidArgumentError,
    MissingAPIKeyError,
    RetryOptions,
    ServerError,
    TheRundown,
)
from therundown.models import ParlayBookRequest, SportsResponse

CLIENTS = [TheRundown, AsyncTheRundown]


@pytest.mark.parametrize(
    "name, values, message",
    [
        ("api_key", [123, b"abc"], "api_key must be a string"),
        ("api_key", ["", " \t\n"], "api_key must not be empty or blank"),
        ("api_key", ["a\nb", "a\x00b", "a\x7fb"], "api_key must not contain control characters"),
        (
            "api_key",
            ["secret-✓"],
            "api_key contains characters that cannot be sent in an HTTP header",
        ),
        ("auth", ["cookie", "Header", "", None], 'auth must be "header" or "query"'),
        ("base_url", ["", " ", None, 42], "base_url must be a URL string"),
        (
            "base_url",
            ["therundown.io", "ftp://therundown.io", "https://"],
            "base_url must start with https:// or http://",
        ),
        (
            "base_url",
            ["https://me@a.io", "https://:secret@a.io", "https://a.io?x=1", "https://a.io#x"],
            "base_url must not hold credentials, a query or a fragment",
        ),
        (
            "timeout",
            [0, -0.5, True, "5", None, math.inf, math.nan],
            "timeout must be a positive number of seconds",
        ),
        (
            "max_retries",
            [-1, 11, 1.5, True, "2", None],
            "max_retries must be an integer from 0 to 10",
        ),
        ("retry", [{"initial_delay": 1}, 3], "retry must be a RetryOptions"),
        ("headers", [["a"], "x: y"], "headers must be a mapping of header names to values"),
        ("headers", [{"a": 1}, {1: "a"}], "headers: header names and values must be strings"),
    ],
)
def test_options_that_are_refused(name, values, message):
    for cls in CLIENTS:
        for value in values:
            with pytest.raises(InvalidArgumentError) as info:
                cls(**{"api_key": KEY, name: value})
            assert str(info.value) == message


def test_an_http_client_of_the_other_kind_is_refused():
    for cls, other, name in (
        (TheRundown, httpx.AsyncClient(), "httpx.Client"),
        (AsyncTheRundown, httpx.Client(), "httpx.AsyncClient"),
    ):
        with pytest.raises(InvalidArgumentError, match=f"^http_client must be an {name}$"):
            cls(KEY, http_client=other)


@pytest.mark.parametrize(
    "options",
    [{"timeout": 0}, {"max_retries": 11}, {"extra_headers": ["a"]}, {"extra_headers": {"a": 1}}],
)
async def test_call_options_that_are_refused(make, options):
    api = make()
    with pytest.raises(InvalidArgumentError, match=f"^{next(iter(options))}"):
        await api.call("sports.list", **options)
    assert api.requests == []


# ---- the key ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "primary, fallback, given, sent",
    [
        ("primary", "fallback", None, "primary"),
        ("  ", "fallback", None, "fallback"),
        ("bad\x01key", "fallback", " given\n", "given"),
        (None, None, None, None),
    ],
)
async def test_where_the_key_comes_from(make, monkeypatch, primary, fallback, given, sent):
    for name, value in (("THERUNDOWN_API_KEY", primary), ("RUNDOWN_KEY", fallback)):
        if value is not None:
            monkeypatch.setenv(name, value)
    api = make(api_key=given)
    await api.call("sports.list")
    assert api.requests[0].headers.get("X-TheRundown-Key") == sent
    assert api.client.has_api_key is (sent is not None)


def test_a_bad_key_variable_is_named(monkeypatch):
    monkeypatch.setenv("RUNDOWN_KEY", "bad\x01key")
    for cls in CLIENTS:
        with pytest.raises(InvalidArgumentError, match="^the RUNDOWN_KEY environment variable "):
            cls()


async def test_the_key_in_the_url(make):
    api = make(auth="query")
    await api.call("sports.dates", 4, offset=25)
    [request] = api.requests
    assert str(request.url) == f"https://therundown.io/api/v2/sports/4/dates?offset=25&key={KEY}"
    assert "X-TheRundown-Key" not in request.headers
    assert api.client.auth == "query"


def test_a_client_never_shows_its_key():
    for cls in CLIENTS:
        client = cls(KEY, auth="query")
        shown = "(base_url='https://therundown.io', auth='query', has_api_key=True)"
        assert repr(client) == str(client) == cls.__name__ + shown
        for auth in ("header", "query"):
            assert KEY not in repr(cls(KEY, auth=auth)._prepare("GET", "/api/v2/sports"))


# ---- the request -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "options, url",
    [
        ({}, "https://therundown.io"),
        ({"base_url": " http://127.0.0.1:8080/root/ "}, "http://127.0.0.1:8080/root"),
    ],
)
async def test_base_url(make, options, url):
    api = make(**options)
    await api.call("sports.list")
    assert str(api.requests[0].url) == url + "/api/v2/sports"
    assert api.client.base_url == url


async def test_headers(make):
    api = make(headers={"X-Team": "red", "user-agent": "my-app/2", "x-therundown-key": "other"})
    other = {"x-team": "blue", "USER-AGENT": "one/1", "X-THERUNDOWN-KEY": "other"}
    await api.call("sports.list", extra_headers=other)
    await api.call("sports.list")
    names = ("X-Team", "User-Agent", "X-TheRundown-Key")
    assert [[r.headers.get_list(name) for name in names] for r in api.requests] == [
        [["blue"], ["one/1"], [KEY]],
        [["red"], ["my-app/2"], [KEY]],
    ]


async def test_timeout(make):
    seen = []
    for client, call in (({}, {}), ({"timeout": 12}, {}), ({"timeout": 12}, {"timeout": 2.5})):
        api = make(**client)
        await api.call("sports.list", **call)
        seen.append(api.requests[0].extensions["timeout"])
    assert seen == [dict.fromkeys(("connect", "read", "write", "pool"), n) for n in (30, 12, 2.5)]


async def test_body(make):
    body = {
        "legs": [
            {"event_id": "e1", "market_id": 1},
            {"event_id": "e2", "market_id": 2, "period_id": 0, "unknown": "kept"},
        ],
        "limit": 5,
    }
    api = make()
    for given in (body, ParlayBookRequest.model_validate(body)):
        await api.call("odds.parlay_book", given)
        assert json.loads(api.requests[-1].content) == body


@pytest.mark.parametrize(
    "body, message",
    [
        ([{"legs": []}], "^body must be a model or a mapping$"),
        ("legs", "^body must be a model or a mapping$"),
        ({"legs": {1, 2}}, "^body cannot be sent as JSON: "),
        ({"limit": math.nan}, "^body cannot be sent as JSON: "),
    ],
)
async def test_bodies_that_are_refused(make, body, message):
    api = make()
    with pytest.raises(InvalidArgumentError, match=message):
        await api.call("odds.parlay_book", body)
    assert api.requests == []


async def test_request(make):
    """`request` calls what has no method yet."""
    body = {"sports": [{"sport_id": 4}], "page": 2}
    query = {"ids": [1, 2], "one": "a", "none": None, "flag": True, "blank": ""}
    api = make(body)
    result = await api.call("request", "GET", "/api/v2/x", query=query)
    assert result.data == body
    assert str(api.requests[0].url).endswith("/api/v2/x?ids=1%2C2&one=a&flag=true&blank=")

    options = {"timeout": 4, "max_retries": 0, "extra_headers": {"X-Mark": "1"}}
    api = make((503, "", {}))
    with pytest.raises(ServerError, match="^HTTP 503 from POST /api/v2/x: Service Unavailable$"):
        await api.call("request", "POST", "/api/v2/x", body={"a": 1}, **options)
    [request] = api.requests
    assert (request.content, request.headers["X-Mark"]) == (b'{"a":1}', "1")
    assert request.extensions["timeout"]["read"] == 4

    api = make(body, api_key=None)
    with pytest.raises(MissingAPIKeyError, match="THERUNDOWN_API_KEY"):
        await api.call("request", "GET", "/api/v2/sports")
    assert api.requests == []
    result = await api.call(
        "request", "GET", "/api/v2/sports", keyless=True, response_type=SportsResponse
    )
    assert isinstance(result.data, SportsResponse)


# ---- the connection --------------------------------------------------------------------


def test_a_client_closes_only_the_http_client_it_made():
    with TheRundown(KEY) as client:
        assert not client._http.is_closed
    assert client._http.is_closed
    with httpx.Client() as http:
        with TheRundown(KEY, http_client=http):
            pass
        assert not http.is_closed

    async def scenario():
        async with AsyncTheRundown(KEY) as client:
            assert not client._http.is_closed
        assert client._http.is_closed
        async with httpx.AsyncClient() as http:
            async with AsyncTheRundown(KEY, http_client=http):
                pass
            assert not http.is_closed

    # With the oldest anyio on Python 3.9, pytest's event loop cannot close an httpx.AsyncClient.
    asyncio.run(scenario())


@pytest.fixture
def url():
    """A server that repeats each request. It refuses the first one and never answers /slow."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            seen.append(self.path)
            if self.path == "/slow":
                return time.sleep(1)
            self.send_response(503 if len(seen) == 1 else 200)
            self.end_headers()
            self.wfile.write(json.dumps([self.path, self.headers["X-TheRundown-Key"]]).encode())

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        yield f"http://127.0.0.1:{server.server_port}"
        server.shutdown()


@pytest.mark.parametrize("cls", CLIENTS)
async def test_real_http(cls, url):
    """The other tests answer the requests themselves. This one uses the network."""

    async def call(client, path, **options):
        result = client.request("GET", path, **options)
        return await result if cls is AsyncTheRundown else result

    client = cls(KEY, base_url=url, retry=RetryOptions(initial_delay=0.01))
    result = await call(client, "/api/x", query={"a": "b&c"})
    assert (result.data, result.response.retries) == (["/api/x?a=b%26c", KEY], 1)
    with pytest.raises(APITimeoutError, match="^The request timed out after 0.1 seconds$"):
        await call(client, "/slow", timeout=0.1, max_retries=0)
    client = cls(KEY, base_url="http://127.0.0.1:1", auth="query", max_retries=0)
    with pytest.raises(APIConnectionError, match="^Could not reach the API: ") as info:
        await call(client, "/api/x")
    assert type(info.value) is APIConnectionError
