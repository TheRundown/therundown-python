"""Every API operation, through both clients, against the table in operations.json."""

from __future__ import annotations

import json
from typing import Any, Dict, Iterator, List, Tuple

import httpx
import pytest

from conftest import KEY, OPERATIONS, Recorder, dump, json_response, resolve
from therundown import AsyncTheRundown, MissingAPIKeyError, TheRundown

BOOLEAN_KINDS = ("boolean", "flag01", "flag_true")
ROW_IDS = [row["operationId"] for row in OPERATIONS]


def arguments_for(row: Dict[str, Any]) -> Tuple[List[Any], Dict[str, Any]]:
    args: List[Any] = [arg["value"] for arg in row["pathArgs"]]
    if row["hasBody"]:
        args.append(row["body"])
    kwargs = {
        arg["argument"]: True if arg["kind"] in BOOLEAN_KINDS else arg["value"]
        for arg in row["queryArgs"]
    }
    return args, kwargs


def test_table_has_82_rows() -> None:
    assert len(OPERATIONS) == 82
    assert len(set(ROW_IDS)) == 82


def test_every_operation_has_a_fixture(load_fixture: Any) -> None:
    for row in OPERATIONS:
        assert load_fixture(row["operationId"]) is not None


@pytest.mark.parametrize("row", OPERATIONS, ids=ROW_IDS)
async def test_operation_request_and_response(
    row: Dict[str, Any], make_driver: Any, load_fixture: Any
) -> None:
    fixture = load_fixture(row["operationId"])
    driver = make_driver([json_response(fixture, headers={"X-Datapoints": "7", "X-Tier": "ultra"})])
    args, kwargs = arguments_for(row)

    result = await driver.call(row["call"], *args, **kwargs)

    assert driver.recorder.calls == 1
    request = driver.recorder.last
    assert request.method == row["httpMethod"]
    assert request.url.path == row["expectedPath"]
    assert [list(pair) for pair in request.url.params.multi_items()] == row["expectedQuery"]
    assert request.headers["X-TheRundown-Key"] == KEY
    assert request.headers["Accept"] == "application/json"
    if row["hasBody"]:
        assert json.loads(request.content) == row["body"]
        assert request.headers["Content-Type"] == "application/json"
    else:
        assert request.content == b""
    assert result.response.status == 200
    assert result.response.datapoints == 7
    assert result.response.tier == "ultra"
    assert result.response.retries == 0
    assert dump(result.data) == fixture


@pytest.fixture(scope="module")
def shared_clients() -> Iterator[Tuple[TheRundown, AsyncTheRundown]]:
    """One pair of clients on mock transports, built once for the many lookups below."""
    recorder = Recorder()
    http_sync = httpx.Client(transport=httpx.MockTransport(recorder))
    http_async = httpx.AsyncClient(transport=httpx.MockTransport(recorder))
    yield TheRundown(KEY, http_client=http_sync), AsyncTheRundown(KEY, http_client=http_async)
    http_sync.close()


@pytest.mark.parametrize("row", OPERATIONS, ids=ROW_IDS)
def test_call_resolves_on_both_clients(
    row: Dict[str, Any], shared_clients: Tuple[TheRundown, AsyncTheRundown]
) -> None:
    sync_client, async_client = shared_clients
    assert callable(resolve(sync_client, row["call"]))
    assert callable(resolve(async_client, row["call"]))
    if row["paged"]:
        assert callable(resolve(sync_client, row["call"] + "_all"))
        assert callable(resolve(async_client, row["call"] + "_all"))


def test_paged_rows_are_the_three_known_ones() -> None:
    paged = sorted(row["call"] for row in OPERATIONS if row["paged"])
    assert paged == ["futures.list", "promotions.list", "v1.sports.schedule"]


@pytest.mark.parametrize("row", [r for r in OPERATIONS if r["keyless"]], ids=lambda r: r["call"])
async def test_keyless_operation_works_without_a_key(
    row: Dict[str, Any], make_driver: Any, load_fixture: Any
) -> None:
    driver = make_driver([json_response(load_fixture(row["operationId"]))], api_key=None)
    assert driver.client.has_api_key is False
    args, kwargs = arguments_for(row)

    result = await driver.call(row["call"], *args, **kwargs)

    assert result.response.status == 200
    request = driver.recorder.last
    assert "X-TheRundown-Key" not in request.headers
    assert "key" not in request.url.params


@pytest.mark.parametrize(
    "row", [r for r in OPERATIONS if not r["keyless"]], ids=lambda r: r["call"]
)
async def test_keyed_operation_without_a_key_never_sends(
    row: Dict[str, Any], make_driver: Any
) -> None:
    driver = make_driver(api_key=None)
    args, kwargs = arguments_for(row)

    with pytest.raises(MissingAPIKeyError):
        await driver.call(row["call"], *args, **kwargs)

    assert driver.recorder.calls == 0
