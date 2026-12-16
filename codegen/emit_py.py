"""Writes the Python models, parameter types and resource classes.

The package is `src/therundown/`: `models.py`, `types.py`, `stream/payloads.py` and
`resources/*.py`. The test data goes to `tests/`. This emitter aims for correct, readable code and
leaves the layout and the trimming of unused imports to ruff.
"""

from __future__ import annotations

import json
import keyword
import re
from collections.abc import Iterable

import testdata
from core import Api, Enum, Model, Operation, Param, Resource, T, pascal, words, wrap

HEADER = """\
# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""
WIDTH = 88

TYPES = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "object": "Dict[str, Any]",
    "number_or_string": "Union[int, float, str]",
    "integer_or_string": "Union[int, str]",
}
# For each kind of parameter: its type, where {} is its enum, and the function of `_query` that
# turns it into text.
PARAMS = {
    "csv_int": ("IdList", "csv"),
    "csv_str": ("StringList", "csv"),
    "csv_enum": ("Union[{0}, Sequence[{0}]]", "csv"),
    "repeat": ("Union[{0}, Sequence[{0}]]", "repeat"),
    "enum": ("{}", "text"),
    "boolean": ("bool", "boolean"),
    "flag01": ("bool", "flag01"),
    "flag_true": ("bool", "flag_true"),
    "integer": ("int", "text"),
    "number": ("float", "text"),
    "date": ("DateInput", "date"),
    "datetime": ("DateTimeInput", "datetime"),
    "int_or_string": ("Union[int, str]", "text"),
    "line_id": ("Union[int, str]", "text"),
    "string": ("str", "text"),
}
# The options every method takes for one call.
OPTIONS = {
    "timeout": ("float", "Seconds allowed for each attempt of this call."),
    "max_retries": ("int", "How many times this call is tried again after a failure."),
    "extra_headers": ("Mapping[str, str]", "Extra request headers for this call."),
}


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------


def py_name(name: str) -> str:
    out = "_".join(words(name))
    return out + "_" if keyword.iskeyword(out) else out


def py_type(t: T) -> str:
    if t.kind == "array":
        return f"List[{py_type(t.items)}]"
    if t.kind == "map":
        return f"Dict[str, {py_type(t.items)}]"
    return t.ref or TYPES[t.kind]


def param_type(p: Param) -> str:
    return PARAMS[p.kind][0].format(p.enum and p.enum.name)


def docstring(paragraphs: list[str], indent: str = "    ", extra: Iterable[str] = ()) -> str:
    """A docstring from paragraphs, plus ready-made lines (`extra`) such as an Args section."""
    lines: list[str] = []
    for paragraph in filter(None, paragraphs):
        lines += ["", *wrap(paragraph, WIDTH, indent, indent)]
    lines = [*lines[1:], *extra]
    if not lines:
        return ""
    if len(lines) == 1 and len(lines[0]) + 6 <= WIDTH:
        return f'{indent}"""{lines[0].strip()}"""\n'
    lines[0] = f'{indent}"""{lines[0].strip()}'
    return "\n".join(lines) + f'\n{indent}"""\n'


def exports(names: Iterable[str]) -> str:
    return "__all__ = [\n" + "".join(f'    "{name}",\n' for name in names) + "]\n"


def import_all(module: str, items: Iterable[Model | Enum]) -> str:
    return f"from {module} import ({', '.join(item.name for item in items)},)\n"


# --------------------------------------------------------------------------
# models.py, stream/payloads.py and types.py
# --------------------------------------------------------------------------

MODELS_DOC = '''"""The response types of TheRundown API.

Every field is optional and defaults to `None`, because the API leaves out fields that
have no value. A price is `int`, `float` or `str`: the `odds_format` parameter decides
which. Timestamps are strings exactly as the API sends them. Fields this version does not
know are kept and can be read as attributes or through `model_extra`.
"""'''
PAYLOADS_DOC = '''"""The payloads carried by the WebSocket streams.

As with the REST types, every field is optional and timestamps are strings exactly as the
API sends them.
"""'''


def emit_model(model: Model) -> str:
    out = [f"\n\nclass {model.name}(Model):\n", docstring([model.doc])]
    for f in model.fields:
        name, typ = py_name(f.name), py_type(f.type)
        typ, default = (typ, []) if f.required else (f"Optional[{typ}]", ["default=None"])
        if name != f.name:
            default.append(f'alias="{f.name}"')
        value = f" = Field({', '.join(default)})" if name != f.name else " = None" if default else ""
        out.append(f"\n    {name}: {typ}{value}\n")
        out.append(docstring([f.full_doc()]))
    return "".join(out)


def emit_models(doc: str, models: list[Model], imports: str) -> str:
    return f"""{HEADER}{doc}

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import Field

{imports}
{exports(model.name for model in models)}{"".join(map(emit_model, models))}"""


def emit_payloads(api: Api) -> str:
    used = {f.type.model() for model in api.stream_models for f in model.fields}
    shared = import_all("..models", [model for model in api.rest_models if model.name in used])
    return emit_models(PAYLOADS_DOC, api.stream_models, "from .._models import Model\n" + shared)


def emit_types(api: Api) -> str:
    aliases = "\n".join(f"{enum.name} = Literal[{', '.join(map(json.dumps, enum.values))}]\n" for enum in api.enums)
    return f'''{HEADER}"""The values the API accepts for parameters that take one of a fixed set."""

from __future__ import annotations

from typing import Literal

{exports(enum.name for enum in api.enums)}
{aliases}'''


# --------------------------------------------------------------------------
# resources/*.py
# --------------------------------------------------------------------------


def class_name(resource: Resource, prefix: str = "") -> str:
    return prefix + pascal("_".join(resource.path))


def signature(op: Operation) -> str:
    """The parameter lines of a method."""
    lines = ["self", *(f"{py_name(p.arg)}: {param_type(p)}" for p in op.path_params)]
    if op.body:
        lines.append(f"body: Union[{py_type(op.body)}, Mapping[str, Any]]")
    lines += ["*", *(f"{py_name(p.arg)}: {param_type(p)}" for p in op.required)]
    lines += [f"{py_name(p.arg)}: Optional[{param_type(p)}] = None" for p in op.optional]
    lines += [f"{name}: Optional[{typ}] = None" for name, (typ, _) in OPTIONS.items()]
    return "".join(f"        {line},\n" for line in lines)


def method_doc(op: Operation, paged: bool = False) -> str:
    if paged:
        paragraphs = [
            f"Iterate over every item that `{op.method}()` returns, following the cursor from page to page.",
            f"Takes the same arguments as `{op.method}()`. Each page is one request, made when the loop reaches it.",
        ]
        returns = "An iterator over every item, fetching pages as needed."
    else:
        paragraphs = [op.summary, op.detail]
        returns = "An `APIResult`: `data` is the parsed body and `response` has the status, headers and usage."
    paragraphs.append(f"`{op.http_method} {op.path}`" + (" This call needs no API key." if op.keyless else ""))
    args = {py_name(p.arg): p.doc for p in op.path_params}
    if op.body:
        args["body"] = "The request body: the model, or a plain dict of the same shape."
    args.update({py_name(p.arg): p.doc for p in op.query_params})
    args.update({name: text for name, (_, text) in OPTIONS.items()})
    extra = ["", "        Args:"]
    for name, text in args.items():
        extra += wrap(text, WIDTH, f"            {name}: ", " " * 16)
    extra += ["", "        Returns:", *wrap(returns, WIDTH, " " * 12, " " * 12)]
    return docstring(paragraphs, " " * 8, extra)


def request_call(op: Operation, await_: str) -> str:
    path = f'"{op.path}"'
    if op.path_params:
        names = {p.name: py_name(p.arg) for p in op.path_params}
        args = [f"q.date({names[p.name]})" if p.kind == "date" else names[p.name] for p in op.path_params]
        path = f'path("{re.sub("{.*?}", "{}", op.path)}", {", ".join(args)})'
    args = [f'"{op.http_method}"', path]
    if op.query_params:
        pairs = [f'("{p.name}", q.{PARAMS[p.kind][1]}({py_name(p.arg)}))' for p in op.query_params]
        args.append(f"query=[{', '.join(pairs)},]")
    if op.body:
        args.append("body=body")
    args.append(f"response_type={py_type(op.response)}")
    if op.keyless:
        args.append("keyless=True")
    args.append(f"options=RequestOptions({', '.join(OPTIONS)})")
    return f"        return {await_}self._client._request({', '.join(args)})\n"


def paged_call(op: Operation, fn: str) -> str:
    page, cursor = op.pagination, py_name(op.pagination.param.arg)
    args = [py_name(p.arg) for p in op.path_params]
    names = [*(py_name(p.arg) for p in op.query_params), *OPTIONS]
    args += [f"{name}={'cursor' if name == cursor else name}" for name in names]
    if page.kind == "last_item":
        next_cursor = f'last_item_cursor(page.data.{page.items}, "{page.next_path[-1]}")'
    else:
        next_cursor = f"dig(page.data, {', '.join(map(json.dumps, page.next_path))})"
    return f"""        return {fn}(
            lambda cursor: self.{op.method}({", ".join(args)}),
            lambda page: page.data.{page.items} or [],
            lambda page: {next_cursor},
            {cursor},
        )
"""


def emit_method(op: Operation, is_async: bool) -> str:
    async_, await_ = ("async ", "await ") if is_async else ("", "")
    out = [f"\n    {async_}def {op.method}(\n{signature(op)}    ) -> APIResult[{py_type(op.response)}]:\n"]
    out += [method_doc(op), request_call(op, await_)]
    if op.pagination:
        iterator, fn = ("AsyncIterator", "paginate_async") if is_async else ("Iterator", "paginate")
        item = py_type(op.pagination.item_type)
        out.append(f"\n    def {op.method}_all(\n{signature(op)}    ) -> {iterator}[{item}]:\n")
        out += [method_doc(op, paged=True), paged_call(op, fn)]
    return "".join(out)


def emit_resource(resource: Resource, api: Api) -> str:
    reach = f"Reach it as `client.{'.'.join(resource.path)}`"
    body = [f"\n\nclass {class_name(resource)}(SyncResource):\n", docstring([resource.doc, reach + "."])]
    body += [emit_method(op, False) for op in resource.operations]
    body.append(f"\n\nclass {class_name(resource, 'Async')}(AsyncResource):\n")
    body.append(docstring([resource.doc, reach + " on an `AsyncTheRundown`."]))
    body += [emit_method(op, True) for op in resource.operations]
    return f'''{HEADER}"""{resource.doc}"""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Iterator, List, Mapping, Optional, Sequence, Union

from .. import _query as q
from .._pagination import dig, last_item_cursor, paginate, paginate_async
from .._query import DateInput, DateTimeInput, IdList, StringList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
{import_all("..models", api.rest_models)}{import_all("..types", api.enums)}
__all__ = ["{class_name(resource)}", "{class_name(resource, "Async")}"]
{"".join(body)}'''


def emit_group(doc: str, name: str, members: dict[str, list[str]], init: str, argument: str) -> str:
    """A class that holds resources: for each attribute, its class and its description."""
    out = [f"\n\nclass {name}:\n", docstring([doc]), "\n"]
    for attribute, (cls, text) in members.items():
        out += [f"    {attribute}: {cls}\n", docstring([text])]
    out.append(f"\n    def {init} -> None:\n")
    out += [f"        self.{attribute} = {cls}({argument})\n" for attribute, (cls, _) in members.items()]
    return "".join(out)


def emit_resources_init(api: Api) -> str:
    imports, names, classes = [], [], []
    for resource in api.resources:
        both = [class_name(resource), class_name(resource, "Async")]
        imports.append(f"from .{'_'.join(resource.path)} import {', '.join(both)}\n")
        names += both
    for group in api.groups:
        names += [pascal(group), "Async" + pascal(group)]
    names += ["Resources", "AsyncResources"]
    for prefix in ("", "Async"):
        everything = {r.path[0]: (class_name(r, prefix), r.doc) for r in api.top}
        for group, members in api.groups.items():
            doc = f"The legacy {group.upper()} API"
            everything[group] = (prefix + pascal(group), doc + ".")
            doc += ", which returns line-based odds. New integrations should use the V2 resources on the client itself."
            held = {r.path[-1]: (class_name(r, prefix), r.doc) for r in members}
            classes.append(emit_group(doc, prefix + pascal(group), held, "__init__(self, client: Any)", "client"))
        doc = f"Every resource of the API. The {'async ' if prefix else ''}client extends this class."
        classes.append(emit_group(doc, prefix + "Resources", everything, "_init_resources(self)", "self"))
    return f'''{HEADER}"""Every resource of the API, for the sync and the async client."""

from __future__ import annotations

from typing import Any

{"".join(imports)}
{exports(names)}{"".join(classes)}'''


# --------------------------------------------------------------------------
# Everything
# --------------------------------------------------------------------------


def emit_operations_json(api: Api) -> str:
    """The contract tests' table: a call of each operation, and the request it must send."""
    rows = []
    for op in api.operations:
        sample = testdata.sample_call(op)
        row = {
            "id": op.id,
            "call": ".".join([*op.resource, op.method]),
            "args": sample.path_args + ([json.loads(sample.body)] if sample.body else []),
            "options": {py_name(name): value for name, value in sample.query_args.items()},
            "request": sample.request,
            "keyless": op.keyless,
        }
        rows.append(json.dumps(row))
    return "[\n" + ",\n".join(rows) + "\n]\n"


def emit(api: Api) -> dict[str, str]:
    """The files to write, as {path: text}."""
    package = "src/therundown"
    return {
        f"{package}/models.py": emit_models(MODELS_DOC, api.rest_models, "from ._models import Model\n"),
        f"{package}/types.py": emit_types(api),
        f"{package}/stream/payloads.py": emit_payloads(api),
        f"{package}/resources/__init__.py": emit_resources_init(api),
        **{f"{package}/resources/{'_'.join(r.path)}.py": emit_resource(r, api) for r in api.resources},
        "tests/operations.json": emit_operations_json(api),
        **testdata.fixtures(api, "tests/fixtures"),
    }
