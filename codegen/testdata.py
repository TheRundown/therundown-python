"""Test data shared by every SDK: response fixtures and a table of sample calls.

The fixtures are the example responses in the OpenAPI file, one per operation. The table gives,
for every operation, sample arguments and the exact request they must produce, so each SDK can
prove that it builds every request correctly without touching the network.
"""

from __future__ import annotations

import json
from typing import Any, NamedTuple

from core import Api, Operation, Param

# For each kind of query parameter: a sample argument, and the text it must be sent as.
SAMPLES = {
    "csv_int": ([19, 23], "19,23"),
    "csv_str": (["STATUS_FINAL", "STATUS_IN_PROGRESS"], "STATUS_FINAL,STATUS_IN_PROGRESS"),
    "boolean": (True, "true"),
    "flag01": (True, "1"),
    "flag_true": (True, "true"),
    "integer": (25, "25"),
    "number": (2.5, "2.5"),
    "date": ("2026-12-06", "2026-12-06"),
    "datetime": ("2026-12-06T18:30:00Z", "2026-12-06T18:30:00Z"),
    "int_or_string": ("2026", "2026"),
    "string": ("abc123", "abc123"),
}
# The same for a path parameter, where the argument is its own text.
PATH_SAMPLES = {"integer": 4, "line_id": "19689726", "date": "2026-12-06", "string": "1a8bcd066bbf23306db3403ae621f279"}


def fixtures(api: Api, folder: str) -> dict[str, str]:
    """The fixture files. Their strings keep to plain punctuation."""
    return {
        f"{folder}/{op.id}.json": json.dumps(op.example, indent=2).replace("\\u2014", "-") + "\n"
        for op in api.operations
    }


class Sample(NamedTuple):
    """Sample arguments for an operation, and the request they must produce."""

    path_args: list[Any]
    query_args: dict[str, Any]
    body: str | None  # As JSON.
    request: str  # `GET /path?name=value` with decoded values, then a space and the body.


def sample_query(p: Param) -> tuple[Any, list[str]]:
    """A sample argument for a query parameter, and the value or values it must be sent as."""
    if p.kind == "enum":
        return p.enum.values[-1], p.enum.values[-1:]
    if p.kind == "repeat":
        return p.enum.values[:2], p.enum.values[:2]
    if p.kind == "csv_enum":
        return p.enum.values[:2], [",".join(p.enum.values[:2])]
    value, sent = SAMPLES[p.kind]
    return value, [sent]


def sample_call(op: Operation) -> Sample:
    path, path_args = op.path, []
    for p in op.path_params:
        value = "fifa" if p.name == "tournament" else PATH_SAMPLES[p.kind]
        path_args.append(value)
        path = path.replace(f"{{{p.name}}}", str(value))
    query_args, query = {}, []
    for p in op.query_params:
        query_args[p.arg], sent = sample_query(p)
        query += [f"{p.name}={value}" for value in sent]
    request = f"{op.http_method} {path}"
    if query:
        request += "?" + "&".join(query)
    body = None
    if op.body is not None:
        body = json.dumps(op.body_example, sort_keys=True, separators=(",", ":"))
        request += " " + body
    return Sample(path_args, query_args, body, request)
