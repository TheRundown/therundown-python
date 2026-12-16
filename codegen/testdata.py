"""Test data shared by every SDK: response fixtures and a table of sample calls.

The fixtures are the example responses in the OpenAPI file, one per operation. The table gives,
for every operation, sample arguments and the exact request they must produce, so each SDK can
prove that it builds every request correctly without touching the network.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

from core import Api, Operation, Param

SAMPLE_DATE = "2026-12-06"
SAMPLE_DATETIME = "2026-12-06T18:30:00Z"


def _scrub(value: Any) -> Any:
    """Fixture strings keep to plain punctuation."""
    if isinstance(value, str):
        return value.replace("—", "-").replace("–", "-")
    if isinstance(value, list):
        return [_scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: _scrub(v) for k, v in value.items()}
    return value


def fixture(op: Operation) -> Any:
    return _scrub(op.example)


def write_fixtures(api: Api, directory: str) -> List[str]:
    os.makedirs(directory, exist_ok=True)
    written = []
    for op in api.operations:
        if op.example is None:
            continue
        path = os.path.join(directory, f"{op.id}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fixture(op), fh, indent=2, ensure_ascii=True)
            fh.write("\n")
        written.append(path)
    return written


def sample_path_value(p: Param) -> Tuple[Any, str]:
    """A sample argument for a path parameter and the path segment it must become."""
    if p.kind == "date" or p.name == "date":
        return SAMPLE_DATE, SAMPLE_DATE
    if p.kind == "integer":
        return 4, "4"
    if p.name == "tournament":
        return "fifa", "fifa"
    if p.name in ("id", "lineId"):
        return "19689726", "19689726"
    return "1a8bcd066bbf23306db3403ae621f279", "1a8bcd066bbf23306db3403ae621f279"


def sample_query_value(p: Param) -> Tuple[Any, List[str]]:
    """A sample argument for a query parameter and the value or values it must be sent as."""
    k = p.kind
    if k == "csv_int":
        return [19, 23], ["19,23"]
    if k == "csv_str":
        return ["STATUS_FINAL", "STATUS_IN_PROGRESS"], ["STATUS_FINAL,STATUS_IN_PROGRESS"]
    if k == "csv_enum":
        values = list(p.enum.values[:2]) if p.enum else ["a", "b"]
        return values, [",".join(str(v) for v in values)]
    if k == "repeat":
        values = list(p.enum.values[:2]) if p.enum else ["a", "b"]
        return values, [str(v) for v in values]
    if k == "boolean":
        return True, ["true"]
    if k == "flag01":
        return True, ["1"]
    if k == "flag_true":
        return True, ["true"]
    if k == "enum":
        value = p.enum.values[-1] if p.enum else "x"
        return value, [str(value)]
    if k == "integer":
        return 25, ["25"]
    if k == "number":
        return 2.5, ["2.5"]
    if k == "date":
        return SAMPLE_DATE, [SAMPLE_DATE]
    if k == "datetime":
        return SAMPLE_DATETIME, [SAMPLE_DATETIME]
    if k == "int_or_string":
        return "2026", ["2026"]
    return "abc123", ["abc123"]


class Sample(NamedTuple):
    """Sample arguments for an operation, and the request they must produce."""

    path_args: List[Any]
    query_args: Dict[str, Any]
    body: Optional[str]  # As JSON.
    request: str  # `GET /path?name=value` with decoded values, then a space and the body.


def sample_call(op: Operation) -> Sample:
    path, path_args = op.path, []
    for p in op.path_params:
        value, segment = sample_path_value(p)
        path_args.append(value)
        path = path.replace("{" + p.name + "}", segment)
    query_args, query = {}, []
    for p in op.query_params:
        query_args[p.name], sent = sample_query_value(p)
        query += [f"{p.name}={value}" for value in sent]
    request = f"{op.http_method} {path}"
    if query:
        request += "?" + "&".join(query)
    body = None
    if op.body is not None:
        body = json.dumps(op.body_example, sort_keys=True, separators=(",", ":"))
        request += " " + body
    return Sample(path_args, query_args, body, request)
