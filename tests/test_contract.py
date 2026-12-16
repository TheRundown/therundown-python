"""Every API operation, through both clients, against the table in operations.json."""

from __future__ import annotations

import json
import operator
import typing
from pathlib import Path

import pytest
from pydantic import TypeAdapter

import therundown
from conftest import KEY, dump

TESTS = Path(__file__).parent
OPERATIONS = json.loads((TESTS / "operations.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("row", OPERATIONS, ids=[row["operationId"] for row in OPERATIONS])
async def test_operation(make, row):
    fixture = TESTS / "fixtures" / f"{row['operationId']}.json"
    answer = json.loads(fixture.read_text(encoding="utf-8"))
    args = [arg["value"] for arg in row["pathArgs"]] + [row["body"]] * row["hasBody"]
    switches = ("boolean", "flag01", "flag_true")
    options = {a["argument"]: a["kind"] in switches or a["value"] for a in row["queryArgs"]}

    # Each call takes its own options.
    api = make((503, {}, {}), answer, max_retries=0)
    options.update(max_retries=1, timeout=4, extra_headers={"X-Mark": "1"})
    result = await api.call(row["call"], *args, **options)
    assert result.response.retries == 1
    request = api.requests[-1]
    assert request.extensions["timeout"]["read"] == 4
    url = str(request.url).partition("?")[0]
    assert (request.method, url) == (
        row["httpMethod"],
        "https://therundown.io" + row["expectedPath"],
    )
    assert [list(pair) for pair in request.url.params.multi_items()] == row["expectedQuery"]
    assert json.loads(request.content or "null") == row["body"]
    names = ("X-Mark", "X-TheRundown-Key", "User-Agent", "Accept", "Content-Type")
    assert [request.headers.get(name) for name in names] == [
        "1",
        KEY,
        f"therundown-python/{therundown.__version__}",
        "application/json",
        "application/json" if row["hasBody"] else None,
    ]
    method = operator.attrgetter(row["call"])(api.client)
    [kind] = typing.get_args(typing.get_type_hints(method)["return"])
    assert result.data == TypeAdapter(kind).validate_python(answer)
    assert dump(result.data) == answer

    api = make(answer, api_key=None)
    if row["keyless"]:
        await api.call(row["call"], *args, **options)
        assert "X-TheRundown-Key" not in api.requests[0].headers
    else:
        with pytest.raises(therundown.MissingAPIKeyError):
            await api.call(row["call"], *args, **options)
        assert api.requests == []
