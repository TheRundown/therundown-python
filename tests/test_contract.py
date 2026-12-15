"""Every API operation, through both clients, against the table in operations.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pytest

from conftest import KEY, dump, json_response
from therundown import MissingAPIKeyError
from therundown._base_client import USER_AGENT

BOOLEAN_KINDS = ("boolean", "flag01", "flag_true")
TESTS_DIR = Path(__file__).parent
OPERATIONS = json.loads((TESTS_DIR / "operations.json").read_text(encoding="utf-8"))
ROW_IDS = [row["operationId"] for row in OPERATIONS]


def load_fixture(operation_id: str) -> Any:
    path = TESTS_DIR / "fixtures" / f"{operation_id}.json"
    return json.loads(path.read_text(encoding="utf-8"))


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


@pytest.mark.parametrize("row", OPERATIONS, ids=ROW_IDS)
async def test_operation_request_and_response(row: Dict[str, Any], make_driver: Any) -> None:
    fixture = load_fixture(row["operationId"])
    assert fixture is not None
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
    assert request.headers["User-Agent"] == USER_AGENT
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


def test_paged_rows_are_the_three_known_ones() -> None:
    paged = sorted(row["call"] for row in OPERATIONS if row["paged"])
    assert paged == ["futures.list", "promotions.list", "v1.sports.schedule"]


@pytest.mark.parametrize("row", [r for r in OPERATIONS if r["keyless"]], ids=lambda r: r["call"])
async def test_keyless_operation_works_without_a_key(row: Dict[str, Any], make_driver: Any) -> None:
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
