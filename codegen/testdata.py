"""Test data shared by every SDK: response fixtures and a table of sample calls.

The fixtures are the example responses in the OpenAPI file, one per operation. The table gives,
for every operation, sample arguments and the exact request they must produce, so each SDK can
prove that it builds every request correctly without touching the network.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Tuple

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


def write_stream_frames(path: str) -> str:
    """Copies the captured WebSocket frames next to the other test data.

    `stream_frames.json` holds real frames of every kind, captured from the live API, cut down
    in size and with usage counters replaced by round numbers. Each entry names the stream it
    came from and the kind of message an SDK must turn it into.
    """
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stream_frames.json")
    with open(source, encoding="utf-8") as fh:
        frames = json.load(fh)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_scrub(frames), fh, indent=1, ensure_ascii=True)
        fh.write("\n")
    return path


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


def sample_call(op: Operation) -> Dict[str, Any]:
    """Sample arguments for an operation and the request they must produce."""
    path = op.path
    path_args = []
    for p in op.path_params:
        value, segment = sample_path_value(p)
        path_args.append({"name": p.name, "value": value})
        path = path.replace("{" + p.name + "}", segment)
    query_args = []
    expected: List[List[str]] = []
    for p in op.query_params:
        value, wire = sample_query_value(p)
        query_args.append({"name": p.name, "kind": p.kind, "required": p.required, "value": value})
        for item in wire:
            expected.append([p.name, item])
    return {
        "operationId": op.id,
        "resource": op.resource,
        "method": op.method,
        "httpMethod": op.http_method,
        "path": op.path,
        "keyless": op.keyless,
        "paged": bool(op.pagination),
        "hasBody": op.body is not None,
        "body": op.body_example if op.body is not None else None,
        "pathArgs": path_args,
        "queryArgs": query_args,
        "expectedPath": path,
        "expectedQuery": expected,
    }
