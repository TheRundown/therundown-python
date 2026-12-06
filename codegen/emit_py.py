"""Writes the Python models, parameter types and resource classes.

Output goes to `<out>/src/therundown/`: `models.py`, `types.py`, `stream/payloads.py` and
`resources/*.py`, plus the shared test data under `<out>/tests/`. Run `ruff format` over the
result; this emitter aims for correct, readable code and leaves final layout to the formatter.
"""

from __future__ import annotations

import json
import keyword
import os
import re
import textwrap
from typing import Any, Dict, List, Optional

import core
import testdata
from core import Api, Model, Operation, Param, T, pascal, snake, summarize

HEADER = "# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.\n"
WIDTH = 88
# Names every method takes for per-call options; no API parameter may use them.
RESERVED = ("timeout", "max_retries", "extra_headers")
PATH_ARG_NAMES = {"id": "line_id"}


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------


def by_name(names: Any) -> List[str]:
    """Names in the order the import sorter keeps: letter case ignored."""
    return sorted(names, key=lambda name: (name.lower(), name))


def py_name(name: str) -> str:
    out = snake(name)
    return out + "_" if keyword.iskeyword(out) else out


def sentence(text: str) -> str:
    text = text.strip()
    return text if not text or text[-1] in ".!?" else text + "."


def wrap(text: str, indent: str, first: str = "", subsequent: str = "") -> List[str]:
    return textwrap.wrap(
        text,
        width=WIDTH,
        initial_indent=indent + first,
        subsequent_indent=indent + subsequent,
        break_long_words=False,
        break_on_hyphens=False,
    ) or [indent.rstrip()]


def escape_doc(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"""', "'''")


def docstring(paragraphs: List[str], indent: str, extra: Optional[List[str]] = None) -> str:
    """A docstring from paragraphs, plus ready-made lines (`extra`) such as an Args section."""
    lines: List[str] = []
    for para in [p for p in paragraphs if p and p.strip()]:
        if lines:
            lines.append("")
        lines.extend(wrap(escape_doc(para.strip()), indent))
    if extra:
        if lines:
            lines.append("")
        lines.extend(extra)
    if not lines:
        return ""
    if len(lines) == 1 and len(lines[0]) + 6 <= WIDTH:
        return f'{indent}"""{lines[0].strip()}"""\n'
    lines[0] = f'{indent}"""{lines[0].strip()}'
    return "\n".join(lines) + f'\n{indent}"""\n'


def py_type(t: Optional[T]) -> str:
    if t is None:
        return "Any"
    k = t.kind
    if k == "ref":
        return t.ref or "Any"
    if k == "array":
        return f"List[{py_type(t.items)}]"
    if k == "map":
        return f"Dict[str, {py_type(t.items)}]"
    if k == "object":
        return "Dict[str, Any]"
    if k == "number_or_string":
        return "Union[int, float, str]"
    if k == "integer_or_string":
        return "Union[int, str]"
    if k == "integer":
        return "int"
    if k == "number":
        return "float"
    if k == "boolean":
        return "bool"
    if k == "string":
        return "str"
    return "Any"


def collect_refs(t: Optional[T], into: set) -> None:
    while t is not None:
        if t.kind == "ref" and t.ref:
            into.add(t.ref)
        t = t.items


def field_doc(doc: str, t: T) -> str:
    if t.kind == "string" and t.enum and all(isinstance(v, str) for v in t.enum):
        known = ", ".join(f"`{v}`" for v in t.enum)
        if not all(str(v) in doc for v in t.enum):
            doc = (sentence(doc) + f" Known values: {known}.").strip()
    return sentence(doc)


# --------------------------------------------------------------------------
# models.py and stream/payloads.py
# --------------------------------------------------------------------------


def emit_model(model: Model) -> str:
    out = [f"class {model.name}(Model):\n"]
    out.append(docstring([model.doc or f"{model.name}."], "    "))
    if not model.fields:
        out.append("\n")
    for f in model.fields:
        name = py_name(f.name)
        if not name.isidentifier():
            raise SystemExit(f"{model.name}.{f.name}: not a valid Python name")
        typ = py_type(f.type)
        required = model.request and f.required
        if name != f.name:
            default = f'Field(alias="{f.name}")' if required else f'Field(default=None, alias="{f.name}")'
            out.append(f"\n    {name}: {typ if required else f'Optional[{typ}]'} = {default}\n")
        elif required:
            out.append(f"\n    {name}: {typ}\n")
        else:
            out.append(f"\n    {name}: Optional[{typ}] = None\n")
        doc = field_doc(f.doc, f.type)
        if f.deprecated:
            doc = (doc + " Deprecated.").strip()
        if doc:
            out.append(docstring([doc], "    "))
    out.append("\n\n")
    return "".join(out)


MODELS_INTRO = '''"""The response types of TheRundown API.

Every field is optional and defaults to `None`, because the API leaves out fields that
have no value. A price is `int`, `float` or `str`: the `odds_format` parameter decides
which. Timestamps are strings exactly as the API sends them. Fields this version does not
know are kept and can be read as attributes or through `model_extra`.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import Field

from ._models import Model

'''


def emit_models(api: Api) -> str:
    models = core.used_models(api)
    out = [HEADER, MODELS_INTRO]
    out.append("__all__ = [\n" + "".join(f'    "{m.name}",\n' for m in models) + "]\n\n\n")
    for model in models:
        out.append(emit_model(model))
    return "".join(out).rstrip() + "\n"


def emit_stream_models(api: Api) -> str:
    models = core.stream_models(api)
    own = {m.name for m in models}
    imported: set = set()
    for model in models:
        for f in model.fields:
            refs: set = set()
            collect_refs(f.type, refs)
            imported |= refs - own
    out = [HEADER]
    out.append('"""The payloads carried by the WebSocket streams.\n\nAs with the REST types, every field is optional and timestamps are strings exactly as the\nAPI sends them.\n"""\n\n')
    out.append("from __future__ import annotations\n\nfrom typing import Any, Dict, List, Optional, Union\n\nfrom pydantic import Field\n\n")
    out.append("from .._models import Model\n")
    if imported:
        out.append("from ..models import (\n" + "".join(f"    {n},\n" for n in by_name(imported)) + ")\n")
    out.append("\n__all__ = [\n" + "".join(f'    "{m.name}",\n' for m in models) + "]\n\n\n")
    for model in models:
        out.append(emit_model(model))
    return "".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------
# types.py
# --------------------------------------------------------------------------


def emit_types(api: Api) -> str:
    out = [HEADER]
    out.append('"""The values the API accepts for parameters that take one of a fixed set."""\n\n')
    out.append("from __future__ import annotations\n\nfrom typing import Literal\n\n")
    out.append("__all__ = [\n" + "".join(f'    "{e.name}",\n' for e in api.enums.values()) + "]\n\n")
    for enum in api.enums.values():
        values = ", ".join(json.dumps(v) if isinstance(v, str) else str(v) for v in enum.values)
        out.append(f"{enum.name} = Literal[{values}]\n")
        if enum.doc:
            out.append(docstring([enum.doc], ""))
        out.append("\n")
    return "".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------
# resources/*.py
# --------------------------------------------------------------------------


def resource_class(resource: List[str], prefix: str = "") -> str:
    return prefix + "".join(pascal(r) for r in resource)


def resource_module(resource: List[str]) -> str:
    return "_".join(resource)


def accessor(op: Operation) -> str:
    return "client." + ".".join(op.resource) + "." + op.method


def path_arg_name(p: Param) -> str:
    return PATH_ARG_NAMES.get(p.name, py_name(p.name))


def path_arg_type(p: Param) -> str:
    if p.kind == "date" or p.name == "date":
        return "DateInput"
    if p.kind == "integer":
        return "int"
    if p.name in ("id", "lineId"):
        return "Union[int, str]"
    return "str"


def param_py_type(p: Param) -> str:
    k = p.kind
    if k == "csv_int":
        return "IdList"
    if k == "csv_str":
        return "StringList"
    if k in ("csv_enum", "repeat"):
        return f"Union[{p.enum.name}, Sequence[{p.enum.name}]]" if p.enum else "StringList"
    if k in ("boolean", "flag01", "flag_true"):
        return "bool"
    if k == "integer":
        return "int"
    if k == "number":
        return "float"
    if k == "enum":
        return p.enum.name if p.enum else "str"
    if k == "date":
        return "DateInput"
    if k == "datetime":
        return "DateTimeInput"
    if k == "int_or_string":
        return "Union[int, str]"
    return "str"


QUERY_FN = {
    "csv_int": "q.csv",
    "csv_str": "q.csv",
    "csv_enum": "q.csv",
    "repeat": "q.repeat",
    "boolean": "q.boolean",
    "flag01": "q.flag01",
    "flag_true": "q.flag_true",
    "date": "q.date",
    "datetime": "q.datetime",
}


def param_text(p: Param) -> str:
    doc = summarize(p.doc, 420)
    if p.kind in ("csv_int", "csv_str", "csv_enum"):
        doc = re.sub(r"^Comma-separated (list of )?(\w)", lambda m: m.group(2).upper(), doc)
    doc = sentence(doc)
    if p.default is not None and "default" not in doc.lower():
        shown = str(p.default).lower() if isinstance(p.default, bool) else p.default
        doc = (doc + f" Default: {shown}.").strip()
    return doc


def signature(op: Operation, used: Dict[str, set]) -> List[str]:
    """The parameter lines of a method, after `self`."""
    lines: List[str] = []
    for p in op.path_params:
        typ = path_arg_type(p)
        lines.append(f"{path_arg_name(p)}: {typ},")
    if op.body is not None:
        body_type = py_type(op.body)
        collect_refs(op.body, used["models"])
        lines.append(f"body: Union[{body_type}, Mapping[str, Any]],")
    lines.append("*,")
    for p in op.query_params:
        name = py_name(p.name)
        if name in RESERVED or name in ("self", "body"):
            raise SystemExit(f"{op.id}: parameter {p.name} collides with a reserved argument name")
        typ = param_py_type(p)
        if p.enum:
            used["types"].add(p.enum.name)
        lines.append(f"{name}: {typ}," if p.required else f"{name}: Optional[{typ}] = None,")
    lines.append("timeout: Optional[float] = None,")
    lines.append("max_retries: Optional[int] = None,")
    lines.append("extra_headers: Optional[Mapping[str, str]] = None,")
    return lines


def args_doc(op: Operation, paged: bool) -> List[str]:
    lines = ["        Args:"]

    def entry(name: str, text: str) -> None:
        lines.extend(wrap(escape_doc(text), "            ", f"{name}: ", "    "))

    for p in op.path_params:
        entry(path_arg_name(p), sentence(summarize(p.doc, 200) or p.name))
    if op.body is not None:
        entry("body", "The request body: the model, or a plain dict of the same shape.")
    for p in op.query_params:
        entry(py_name(p.name), param_text(p) or p.name)
    entry("timeout", "Seconds allowed for each attempt of this call.")
    entry("max_retries", "How many times this call is tried again after a failure.")
    entry("extra_headers", "Extra request headers for this call.")
    lines.append("")
    lines.append("        Returns:")
    if paged:
        lines.extend(wrap("An iterator over every item, fetching pages as needed.", "            "))
    else:
        lines.extend(wrap("An `APIResult`: `data` is the parsed body and `response` has the status, headers and usage.", "            "))
    return lines


def method_doc(op: Operation, paged: bool = False) -> str:
    if paged:
        paragraphs = [
            f"Iterate over every item that `{op.method}()` returns, following the cursor from page to page.",
            f"Takes the same arguments as `{op.method}()`. Each page is one request, made when the loop reaches it.",
        ]
    else:
        paragraphs = [sentence(op.summary)]
        detail = summarize(op.doc, 520)
        if detail and detail.rstrip(".") != op.summary.rstrip("."):
            paragraphs.append(sentence(detail))
    paragraphs.append(f"`{op.http_method} {op.path}`" + (" This call needs no API key." if op.keyless else ""))
    # The first line of a docstring should stand alone.
    return docstring(paragraphs, "        ", args_doc(op, paged))


def path_expr(op: Operation) -> str:
    template = op.path
    args = []
    for p in op.path_params:
        template = template.replace("{" + p.name + "}", "{}")
        name = path_arg_name(p)
        args.append(f"q.date({name})" if path_arg_type(p) == "DateInput" else name)
    if not args:
        return f'"{template}"'
    return f'path("{template}", {", ".join(args)})'


def request_call(op: Operation, awaited: bool, used: Dict[str, set]) -> str:
    collect_refs(op.response, used["models"])
    lines = [f'            "{op.http_method}",', f"            {path_expr(op)},"]
    if op.query_params:
        lines.append("            query=[")
        for p in op.query_params:
            fn = QUERY_FN.get(p.kind, "q.text")
            lines.append(f'                ("{p.name}", {fn}({py_name(p.name)})),')
        lines.append("            ],")
    if op.body is not None:
        lines.append("            body=body,")
    lines.append(f"            response_type={py_type(op.response)},")
    if op.keyless:
        lines.append("            keyless=True,")
    lines.append(f'            operation_id="{op.id}",')
    lines.append("            options=RequestOptions(timeout, max_retries, extra_headers),")
    prefix = "return await" if awaited else "return"
    return f"        {prefix} self._client._request(\n" + "\n".join(lines) + "\n        )\n"


def paged_call(op: Operation, asynchronous: bool, used: Dict[str, set]) -> str:
    pg = op.pagination
    assert pg is not None
    collect_refs(pg.item_type, used["models"])
    cursor_name = py_name(pg.param)
    passed = [path_arg_name(p) for p in op.path_params]
    for p in op.query_params:
        name = py_name(p.name)
        passed.append(f"{name}=cursor" if name == cursor_name else f"{name}={name}")
    passed += ["timeout=timeout", "max_retries=max_retries", "extra_headers=extra_headers"]
    call = f"self.{op.method}(\n                " + ",\n                ".join(passed) + ",\n            )"
    if pg.kind == "last_item":
        next_expr = f'last_item_cursor(page.data.{pg.items}, "{pg.next_path[-1]}")'
    else:
        next_expr = "dig(page.data, " + ", ".join(f'"{seg}"' for seg in pg.next_path) + ")"
    fn = "paginate_async" if asynchronous else "paginate"
    return (
        f"        return {fn}(\n"
        f"            lambda cursor: {call},\n"
        f"            lambda page: page.data.{pg.items} or [],\n"
        f"            lambda page: {next_expr},\n"
        f"            {cursor_name},\n"
        "        )\n"
    )


def emit_method(op: Operation, asynchronous: bool, used: Dict[str, set]) -> str:
    ret = py_type(op.response)
    sig = "\n".join(f"        {line}" for line in signature(op, used))
    keyword_def = "async def" if asynchronous else "def"
    out = [f"    {keyword_def} {op.method}(\n        self,\n{sig}\n    ) -> APIResult[{ret}]:\n"]
    out.append(method_doc(op))
    out.append(request_call(op, asynchronous, used))
    if op.pagination:
        item = py_type(op.pagination.item_type)
        iterator = "AsyncIterator" if asynchronous else "Iterator"
        out.append(f"\n    def {op.method}_all(\n        self,\n{sig}\n    ) -> {iterator}[{item}]:\n")
        out.append(method_doc(op, paged=True))
        out.append(paged_call(op, asynchronous, used))
    return "".join(out)


def emit_resource(resource: List[str], ops: List[Operation], doc: str) -> str:
    used: Dict[str, set] = {"models": set(), "types": set()}
    paged = any(op.pagination for op in ops)
    last_item = any(op.pagination and op.pagination.kind == "last_item" for op in ops)
    cursor = any(op.pagination and op.pagination.kind != "last_item" for op in ops)
    body = [f"class {resource_class(resource)}(SyncResource):\n", docstring([doc, f"Reach it as `client.{'.'.join(resource)}`."], "    "), "\n"]
    body.append("\n".join(emit_method(op, False, used) for op in ops))
    body.append(f"\n\nclass {resource_class(resource, 'Async')}(AsyncResource):\n")
    body.append(docstring([doc, f"Reach it as `client.{'.'.join(resource)}` on an `AsyncTheRundown`."], "    "))
    body.append("\n")
    body.append("\n".join(emit_method(op, True, used) for op in ops))

    source = "".join(body)
    typing_names = ["Mapping", "Optional"]
    if re.search(r"\bAny\]", source):
        typing_names.append("Any")
    for name in ("AsyncIterator", "Dict", "Iterator", "List", "Sequence", "Union"):
        if re.search(rf"\b{name}\[", source):
            typing_names.append(name)
    aliases = [name for name in ("DateInput", "DateTimeInput", "IdList", "StringList") if re.search(rf"\b{name}\b", source)]
    out = [HEADER, f'"""{sentence(doc)}"""\n\n', "from __future__ import annotations\n\n"]
    out.append(f"from typing import {', '.join(sorted(typing_names))}\n\n")
    if "q." in source:
        out.append("from .. import _query as q\n")
    if paged:
        names = ["paginate", "paginate_async"] + (["dig"] if cursor else []) + (["last_item_cursor"] if last_item else [])
        out.append(f"from .._pagination import {', '.join(sorted(names))}\n")
    if aliases:
        out.append(f"from .._query import {', '.join(aliases)}\n")
    out.append("from .._resource import AsyncResource, SyncResource" + (", path" if "path(" in source else "") + "\n")
    out.append("from .._response import APIResult\n")
    out.append("from .._types import RequestOptions\n")
    if used["models"]:
        out.append("from ..models import (\n" + "".join(f"    {n},\n" for n in by_name(used["models"])) + ")\n")
    if used["types"]:
        out.append("from ..types import (\n" + "".join(f"    {n},\n" for n in by_name(used["types"])) + ")\n")
    out.append(f'\n__all__ = ["{resource_class(resource)}", "{resource_class(resource, "Async")}"]\n\n\n')
    out.append(source)
    return "".join(out).rstrip() + "\n"


def emit_resources_init(api: Api, naming: dict) -> str:
    docs = naming.get("resource_docs") or {}
    groups: Dict[str, List[List[str]]] = {}
    for resource in api.resources:
        if len(resource) > 1:
            groups.setdefault(resource[0], []).append(resource)
    out = [HEADER, '"""Every resource of the API, for the sync and the async client."""\n\n', "from __future__ import annotations\n\n"]
    out.append("from typing import Any\n\n")
    for resource in api.resources:
        out.append(f"from .{resource_module(resource)} import {resource_class(resource, 'Async')}, {resource_class(resource)}\n")
    names = []
    for resource in api.resources:
        names += [resource_class(resource), resource_class(resource, "Async")]
    for group in groups:
        names += [pascal(group), "Async" + pascal(group)]
    names += ["Resources", "AsyncResources"]
    out.append("\n__all__ = [\n" + "".join(f'    "{n}",\n' for n in names) + "]\n\n\n")
    for prefix in ("", "Async"):
        for group, members in groups.items():
            out.append(f"class {prefix}{pascal(group)}:\n")
            out.append(docstring([f"The legacy {group.upper()} API, which returns line-based odds. New integrations should use the V2 resources on the client itself."], "    "))
            out.append("\n")
            for resource in members:
                out.append(f"    {resource[-1]}: {resource_class(resource, prefix)}\n")
                out.append(docstring([docs.get(".".join(resource), "")], "    "))
            out.append("\n    def __init__(self, client: Any) -> None:\n")
            for resource in members:
                out.append(f"        self.{resource[-1]} = {resource_class(resource, prefix)}(client)\n")
            out.append("\n\n")
        out.append(f"class {prefix}Resources:\n")
        out.append(docstring([f"Every resource of the API. The {'async ' if prefix else ''}client extends this class."], "    "))
        out.append("\n")
        for resource in api.resources:
            if len(resource) == 1:
                out.append(f"    {resource[0]}: {resource_class(resource, prefix)}\n")
                out.append(docstring([docs.get(resource[0], "")], "    "))
        for group in groups:
            out.append(f"    {group}: {prefix}{pascal(group)}\n")
            out.append(docstring([f"The legacy {group.upper()} API."], "    "))
        out.append("\n    def _init_resources(self) -> None:\n")
        for resource in api.resources:
            if len(resource) == 1:
                out.append(f"        self.{resource[0]} = {resource_class(resource, prefix)}(self)\n")
        for group in groups:
            out.append(f"        self.{group} = {prefix}{pascal(group)}(self)\n")
        out.append("\n\n")
    return "".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------
# Test data
# --------------------------------------------------------------------------


def emit_operations_json(api: Api) -> str:
    rows = []
    for op in api.operations:
        row = testdata.sample_call(op)
        row["call"] = ".".join(op.resource) + "." + op.method
        for arg, p in zip(row["pathArgs"], op.path_params):
            arg["argument"] = path_arg_name(p)
        for arg in row["queryArgs"]:
            arg["argument"] = py_name(arg["name"])
        rows.append(row)
    return json.dumps(rows, indent=2) + "\n"


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def emit(api: Api, naming: dict, out_dir: str) -> List[str]:
    package = os.path.join(out_dir, "src", "therundown")
    files = {
        os.path.join(package, "models.py"): emit_models(api),
        os.path.join(package, "types.py"): emit_types(api),
        os.path.join(package, "stream", "payloads.py"): emit_stream_models(api),
        os.path.join(package, "resources", "__init__.py"): emit_resources_init(api, naming),
        os.path.join(out_dir, "tests", "operations.json"): emit_operations_json(api),
    }
    by_resource = core.operations_by_resource(api)
    docs = naming.get("resource_docs") or {}
    for resource in api.resources:
        key = ".".join(resource)
        files[os.path.join(package, "resources", resource_module(resource) + ".py")] = emit_resource(resource, by_resource[key], docs.get(key, f"The {key} endpoints."))
    written = []
    for path, text in files.items():
        write(path, text)
        written.append(path)
    written.extend(testdata.write_fixtures(api, os.path.join(out_dir, "tests", "fixtures")))
    written.append(testdata.write_stream_frames(os.path.join(out_dir, "tests", "stream_frames.json")))
    return written
