"""Reads the OpenAPI file and builds one language-neutral description of the API.

The emitters (emit_ts.py, emit_py.py, ...) turn this description into source code.
Nothing here knows about any target language.

Design rules that every SDK shares, decided once here:

* Every response field is optional. The spec marks `required` on very few
  schemas and the API omits fields freely, so a model must decode when a field
  is missing.
* A price can be a number or a string, because `odds_format` changes its JSON
  type. Such fields get the `number_or_string` type.
* Enum values on response fields are documentation, not validation. An unknown
  value must still decode.
* Query parameters keep their wire names. Each one is classified into a small
  set of kinds (see `Param.kind`) so the emitters can offer natural types such
  as a list of ids or a boolean.
* What the generator cannot handle stops it, with a message that says where.
"""

from __future__ import annotations

import re
import textwrap
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import yaml

# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------


def words(name: str) -> list[str]:
    """Split any identifier into lowercase words: fooBar, foo_bar, FooBAR, foo-bar."""
    name = re.sub(r"[^A-Za-z0-9]+", " ", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", name)
    return name.lower().split()


def pascal(name: str) -> str:
    return "".join(word.capitalize() for word in words(name))


def singular(word: str) -> str:
    """Good enough for property names such as `events`. naming.yaml has the exceptions."""
    return word[:-1] if word.endswith("s") and not word.endswith(("ss", "us", "is")) else word


_PLAIN = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "→": ">"})


def clean_text(text: str | None) -> str:
    """Normalise spec prose for doc comments: one paragraph, plain punctuation."""
    text = (text or "").translate(_PLAIN)
    # A dash between digits is a range; anywhere else it joins two clauses.
    text = re.sub(r"(?<=\d)\s*–\s*(?=\d)", " to ", text)
    text = re.sub(r"\s*[–—]\s*", ", ", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    # Links in the spec are relative to the docs site. A doc comment needs the full address.
    text = re.sub(r"\]\(/(?!/)", "](https://docs.therundown.io/", text)
    # The spec sometimes drops the space before a number ("default1000", "at most12").
    text = re.sub(r"\b(above|and|between|default|most|use)(\d)", r"\1 \2", text)
    return " ".join(text.split())


def sentence(text: str) -> str:
    """The text with a closing full stop, unless it already ends a sentence."""
    return text if not text or text[-1] in ".!?" else text + "."


def lower_first(text: str) -> str:
    """Lower-cases the first letter, unless the text starts with an acronym or a code name."""
    return text if re.match(r"\w+[A-Z0-9]", text) else text[:1].lower() + text[1:]


def wrap(text: str, width: int, first: str = "", rest: str = "") -> list[str]:
    """The lines of a paragraph. `first` and `rest` go before the first and the other lines."""
    return textwrap.wrap(
        text, width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False
    )


def block(lines: Iterable[str]) -> str:
    """Lines of code. Every formatter but Python's sets the indent itself."""
    return "".join(f"{line}\n" for line in lines)


def summarize(text: str, limit: int) -> str:
    """The first sentences of a description that fit in `limit` characters, or else its first words."""
    if len(text) <= limit:
        return text
    sentences = re.match(r".{60,}[.!?](?=\s)", text[: limit + 1])
    if sentences:
        return sentences.group()
    # No sentence ends in range: close it after the last clause, or the last word.
    clauses = re.match(r".{40,}(?=[;:,]\s| \()", text[:limit]) or re.match(r".*(?=\s)", text[:limit])
    return clauses.group() + "."


# --------------------------------------------------------------------------
# The description
# --------------------------------------------------------------------------


@dataclass
class T:
    """A type. `kind` is one of:

    string, integer, number, boolean, object (free-form JSON object),
    number_or_string, integer_or_string, array, map, ref.
    """

    kind: str
    items: T | None = None  # array element or map value
    ref: str | None = None  # model name when kind == "ref"
    fmt: str | None = None  # date-time, date, int64, double
    nullable: bool = False
    enum: list[Any] | None = None  # documented values, never enforced on responses

    def model(self) -> str | None:
        """The name of the model this type uses, itself or in its items."""
        return self.ref or (self.items.model() if self.items else None)


@dataclass
class Field:
    name: str  # JSON name
    type: T
    doc: str
    required: bool  # only in a request body; every response field is optional

    def full_doc(self) -> str:
        """The description as a sentence, with the known values it leaves out."""
        doc, values = sentence(self.doc), self.type.enum
        if self.type.kind == "string" and values and not all(v in doc for v in values):
            doc += " Known values: " + ", ".join(f"`{v}`" for v in values) + "."
        return doc.strip()


@dataclass
class Model:
    name: str
    doc: str
    fields: list[Field] = field(default_factory=list)
    request: bool = False  # used in a request body


@dataclass
class Enum:
    name: str
    values: list[str]

    def members(self) -> dict[str, str]:
        """A name for each value, without a first word that all of them share (TYPE_TEAM, TYPE_PLAYER)."""
        split = [words(value) for value in self.values]
        while len(split) > 1 and len({s[0] for s in split}) == 1 and min(map(len, split)) > 1:
            split = [s[1:] for s in split]
        return {value: "_".join(s) for value, s in zip(self.values, split)}


@dataclass
class Param:
    name: str  # wire name
    arg: str  # snake_case argument name
    kind: str
    """One of:
    string, integer, number, boolean (true/false), flag01 (1/0), flag_true (sent only when true),
    csv_int, csv_str, csv_enum (a list joined with commas), repeat (a list sent as repeated
    parameters), enum, date (YYYY-MM-DD), datetime (RFC 3339), int_or_string, and for a path
    parameter line_id.
    """
    required: bool
    doc: str
    enum: Enum | None


@dataclass
class Pagination:
    kind: str  # "cursor", or "last_item" when the last item of a page holds the cursor
    param: Param  # takes the cursor
    next_path: list[str]  # path to the next cursor in the response, or in the last item
    items: str  # response field holding the page items
    item_type: T


@dataclass
class Operation:
    id: str
    http_method: str
    path: str
    resource: list[str]  # e.g. ["events"] or ["v1", "lines"]
    method: str  # snake_case method name
    summary: str
    detail: str  # the description, or ""
    path_params: list[Param]
    query_params: list[Param]
    body: T | None
    response: T
    keyless: bool
    pagination: Pagination | None
    example: Any  # the spec's 200 example, used for test fixtures
    body_example: Any

    @property
    def required(self) -> list[Param]:
        return [p for p in self.query_params if p.required]

    @property
    def optional(self) -> list[Param]:
        return [p for p in self.query_params if not p.required]


@dataclass
class Resource:
    path: list[str]  # e.g. ["events"] or ["v1", "lines"]
    doc: str
    operations: list[Operation]


@dataclass
class Api:
    resources: list[Resource]  # in display order
    enums: list[Enum]
    rest_models: list[Model]  # each after the models it uses
    stream_models: list[Model]  # payloads used only by WebSocket streams

    @property
    def operations(self) -> list[Operation]:
        return [op for resource in self.resources for op in resource.operations]

    @property
    def top(self) -> list[Resource]:
        """The resources on the client itself."""
        return [resource for resource in self.resources if len(resource.path) == 1]

    @property
    def groups(self) -> dict[str, list[Resource]]:
        """The resources under a name such as v1."""
        names = dict.fromkeys(r.path[0] for r in self.resources if len(r.path) > 1)
        return {name: [r for r in self.resources if r.path[0] == name] for name in names}


# --------------------------------------------------------------------------
# Building
# --------------------------------------------------------------------------

# The JSON types a value can have, and the kind of type that makes.
_KINDS = {frozenset([kind]): kind for kind in ("string", "integer", "number", "boolean", "array", "object")}
_KINDS[frozenset(["number", "string"])] = "number_or_string"
_KINDS[frozenset(["integer", "string"])] = "integer_or_string"
# Text parameters that mean yes or no, by the values they accept.
_FLAGS = {frozenset(["true", "false"]): "boolean", frozenset(["0", "1"]): "flag01", frozenset(["true"]): "flag_true"}


class Builder:
    """Where an object sits in the spec is written as its root type and the way down from there,
    such as `EventsResponse.events[].prices{}`: a list item is `[]` and a map value `{}`."""

    def __init__(self, spec: dict, naming: dict):
        self.spec = spec
        self.schemas: dict = spec["components"]["schemas"]
        self.naming = naming
        self.naming["param_kinds"] = {name: kind for kind, names in naming["param_kinds"].items() for name in names}
        self.named: dict[str, Model] = {}  # by the name of the schema
        self.models: dict[str, Model] = {}  # by the name of the model
        self.enums: dict[str, Enum] = {}

    def setting(self, section: str, *names: str) -> str | None:
        """What a section of naming.yaml says for the first of some names that is in it."""
        return next((self.naming[section][name] for name in names if name in self.naming[section]), None)

    # ---- schema -> type --------------------------------------------------

    def deref(self, schema: dict) -> dict:
        return self.schemas[schema["$ref"].split("/")[-1]] if "$ref" in schema else schema

    def type_of(self, schema: dict, source: str) -> T:
        if "$ref" in schema:
            return self.named_type(schema["$ref"].split("/")[-1])
        if "allOf" in schema and len(schema["allOf"]) == 1 and "properties" not in schema:
            return self.type_of(schema["allOf"][0], source)
        types = schema.get("type", "object" if "allOf" in schema else [])
        types = {types} if isinstance(types, str) else set(types)
        if "oneOf" in schema:
            members = [member for member in schema["oneOf"] if member.get("type") != "null"]
            if len(members) == 1:  # this type, or null
                return replace(self.type_of(members[0], source), nullable=True)
            types = {member.get("type") for member in schema["oneOf"]}
        nullable = "null" in types
        kind = _KINDS.get(frozenset(types - {"null"}))
        if kind is None:
            raise SystemExit(f"{source}: the generator does not support this schema: {schema}")
        if kind == "array":
            return T(kind, items=self.type_of(schema["items"], source + "[]"), nullable=nullable)
        if kind != "object":
            return T(kind, fmt=schema.get("format"), nullable=nullable, enum=schema.get("enum"))
        # A map. Properties beside `additionalProperties` are examples of its keys.
        if isinstance(schema.get("additionalProperties"), dict):
            return T("map", items=self.type_of(schema["additionalProperties"], source + "{}"), nullable=nullable)
        if self.properties(schema):
            return T("ref", ref=self.inline_model(schema, source), nullable=nullable)
        return T(kind, nullable=nullable)

    def properties(self, schema: dict) -> dict:
        """The properties of an object, with those of every member of its `allOf`."""
        schema, found = self.deref(schema), {}
        for member in schema.get("allOf", []):
            found.update(self.properties(member))
        return {**found, **schema.get("properties", {})}

    def named_type(self, schema_name: str) -> T:
        """A schema with a name. Without properties of its own it stands for the type it describes."""
        schema = self.schemas[schema_name]
        name = self.naming["schema_renames"].get(schema_name, schema_name.removeprefix("RestNew"))
        if not self.properties(schema):
            return self.type_of(schema, name)
        if schema_name not in self.named:
            model = self.named[schema_name] = Model(name, self.model_doc(name, schema, name))
            model.fields = self.fields(schema, name)
            self.add_model(model, schema_name)
        return T("ref", ref=name)

    def inline_model(self, schema: dict, source: str) -> str:
        """Builds an object the spec declares inline."""
        name = self.inline_name(source)
        self.add_model(Model(name, self.model_doc(name, schema, source), self.fields(schema, source)), source)
        return name

    def add_model(self, model: Model, source: str) -> None:
        """Two objects that get one name must have the same fields."""
        known = self.models.setdefault(model.name, model)
        if [(f.name, f.type) for f in known.fields] != [(f.name, f.type) for f in model.fields]:
            raise SystemExit(f"{source}: there is another {model.name}. Give one of them a name in naming.yaml.")

    def inline_name(self, source: str) -> str:
        """The root type without "Response", and the property that holds the object."""
        root, *path = re.sub(r"[\[\]{}]", "", source).split(".")
        if source in self.naming["inline_names"] or not path:
            return self.naming["inline_names"].get(source, root)
        return root.removesuffix("Response") + pascal(self.naming["singular"].get(path[-1]) or singular(path[-1]))

    def model_doc(self, name: str, schema: dict, source: str) -> str:
        """A model's description: naming.yaml first, then the spec, then where the object sits."""
        doc = self.naming["model_docs"].get(name) or clean_text(schema.get("description"))
        if doc:
            return doc
        parent, _, prop = source.rstrip("[]{}").rpartition(".")
        if not parent:
            raise SystemExit(f"{source}: describe {name} in model_docs in naming.yaml")
        owner = self.inline_name(parent)
        if source.endswith("[]"):
            return f"One item of `{prop}` in `{owner}`."
        if source.endswith("{}"):
            return f"One value of the `{prop}` map in `{owner}`."
        return f"The `{prop}` object of `{owner}`."

    def fields(self, schema: dict, source: str) -> list[Field]:
        required = schema.get("required", [])
        return [
            Field(name, self.type_of(prop, f"{source}.{name}"), clean_text(prop.get("description")), name in required)
            for name, prop in self.properties(schema).items()
        ]

    # ---- parameters ------------------------------------------------------

    def param(self, raw: dict, op_id: str) -> Param:
        if "$ref" in raw:
            raw = self.spec["components"]["parameters"][raw["$ref"].split("/")[-1]]
        name, place, schema = raw["name"], raw["in"], self.deref(raw["schema"])
        values = schema.get("enum") or schema.get("items", {}).get("enum")
        kind = self.setting("param_kinds", f"{op_id}.{name}", f"{place}:{name}")
        if kind is None:
            kind = self.kind(raw, schema, values if place == "query" else None)
        doc = self.setting("param_docs", f"{place}:{name}") or clean_text(raw.get("description"))
        doc = sentence(summarize(doc, 420))
        if kind.startswith("csv"):
            # The SDK joins the list itself, so "Comma-separated market IDs" reads "Market IDs".
            doc = re.sub(r"^Comma-separated (list of )?(\w)", lambda m: m.group(2).upper(), doc)
        default = schema.get("default")
        if default is not None and kind != "flag01" and "default" not in doc.lower():
            doc += f" Default: {str(default).lower() if isinstance(default, bool) else default}."
        enum = self.enum(name, values, op_id) if kind in ("enum", "repeat", "csv_enum") else None
        arg = "line_id" if kind == "line_id" else "_".join(words(name))
        return Param(name, arg, kind, bool(raw.get("required")), doc, enum)

    def kind(self, raw: dict, schema: dict, values: list[str] | None) -> str:
        """What the spec says about a parameter."""
        if schema["type"] == "array":
            return "repeat" if raw.get("explode", True) else "csv_enum"
        if schema["type"] != "string":
            return schema["type"]
        if values:
            return _FLAGS.get(frozenset(values), "enum")
        # The name of a plain text parameter can tell what the text holds.
        by_format = {"date": "date", "date-time": "datetime"}
        return self.setting("param_kinds", raw["name"]) or by_format.get(schema.get("format"), "string")

    def enum(self, param: str, values: list[str], op_id: str) -> Enum:
        name = self.setting("param_enums", f"{op_id}.{param}", f"{param}:{','.join(values)}", param) or pascal(param)
        enum = self.enums.setdefault(name, Enum(name, values))
        if enum.values != values:
            raise SystemExit(f"{op_id}.{param}: there is another {name}. Name this one in param_enums in naming.yaml.")
        return enum

    # ---- operations ------------------------------------------------------

    def operation(self, path: str, http_method: str, op: dict) -> Operation:
        op_id = op["operationId"]
        if op_id not in self.naming["operations"]:
            raise SystemExit(f"naming.yaml has no entry for operation {op_id} ({http_method.upper()} {path})")
        entry = self.naming["operations"][op_id]
        resource, method = entry["resource"].split("."), entry["method"]
        params = [self.param(p, op_id) for p in op.get("parameters", [])]
        path_params = [p for p in params if f"{{{p.name}}}" in path]
        # Required query parameters first, then the spec's order.
        query_params = sorted((p for p in params if p not in path_params), key=lambda p: not p.required)

        answer = op["responses"]["200"]["content"]["application/json"]
        response = self.type_of(answer["schema"], pascal(f"{resource[-1]}_{method}") + "Response")
        body, request = None, None
        if "requestBody" in op:
            request = op["requestBody"]["content"]["application/json"]
            body = self.type_of(request["schema"], pascal(method) + "Request")

        pagination = None
        if "paginate" in entry:
            page = entry["paginate"]
            fields = self.models[response.ref].fields if response.ref else []
            param = next((p for p in query_params if p.name == page["param"]), None)
            item_type = next((f.type.items for f in fields if f.name == page["items"]), None)
            if param is None or item_type is None:
                raise SystemExit(f"naming.yaml: {op_id} has no parameter {page['param']} or no list {page['items']}")
            pagination = Pagination(page["kind"], param, page["next"].split("."), page["items"], item_type)

        if "example" not in answer:
            raise SystemExit(f"{op_id} has no response example. Add one to patches.yaml.")
        return Operation(
            id=op_id,
            http_method=http_method.upper(),
            path=path,
            resource=resource,
            method=method,
            summary=sentence(clean_text(op["summary"])),
            detail=sentence(summarize(clean_text(op.get("description")), 520)),
            path_params=sorted(path_params, key=lambda p: path.index(f"{{{p.name}}}")),
            query_params=query_params,
            body=body,
            response=response,
            keyless=op.get("security") == [],
            pagination=pagination,
            example=answer["example"],
            body_example=request and request["example"],
        )

    def using(self, types: Iterable[T | None]) -> list[Model]:
        """The models that some types use, each after the ones it uses itself."""
        ordered: list[Model] = []
        seen = {None}

        def visit(t: T) -> None:
            name = t.model()
            if name not in seen:
                seen.add(name)
                for f in self.models[name].fields:
                    visit(f.type)
                ordered.append(self.models[name])

        for t in types:
            if t is not None:
                visit(t)
        return ordered

    def build(self, streams: Iterable[str]) -> Api:
        operations: dict[str, Operation] = {}
        for path, item in self.spec["paths"].items():
            for http_method, op in item.items():
                if op["operationId"] not in self.naming["websocket_operations"]:
                    operations[op["operationId"]] = self.operation(path, http_method, op)
        # Resources and methods have the order of naming.yaml, not the order of the spec's paths.
        resources = {name: Resource(name.split("."), doc, []) for name, doc in self.naming["resources"].items()}
        for op_id, entry in self.naming["operations"].items():
            if op_id in operations:
                resources[entry["resource"]].operations.append(operations[op_id])

        ordered = [op for resource in resources.values() for op in resource.operations]
        rest = self.using(t for op in ordered for t in (op.response, op.body))
        shared = {model.name for model in rest}
        stream = self.using([self.named_type(name) for name in streams])
        for model in self.using(op.body for op in ordered):
            model.request = True
        for model in self.models.values():
            for f in model.fields:
                f.required = f.required and model.request
        return Api(
            resources=[resource for resource in resources.values() if resource.operations],
            enums=list(self.enums.values()),
            rest_models=rest,
            stream_models=[model for model in stream if model.name not in shared],
        )


def add(spec: dict, patch: dict, where: str) -> None:
    """Adds to the spec what it lacks. Adding what it has is an error, so that a patch cannot
    outlive the gap it covers."""
    for key, value in patch.items():
        if key not in spec:
            spec[key] = value
        elif isinstance(value, dict):
            add(spec[key], value, f"{where}/{key}")
        else:
            raise SystemExit(f"{where}/{key}: the OpenAPI file has this already")


def load(folder: Path) -> Api:
    """Reads the files of this folder and builds the description."""

    def read(name: str) -> dict:
        return yaml.safe_load((folder / name).read_text(encoding="utf-8"))

    spec, streaming = read("spec/openapi.yaml"), read("streaming.yaml")["schemas"]
    add(spec, read("patches.yaml"), "patches.yaml")
    # The stream payloads join the spec's schemas, so they can refer to REST types.
    add(spec["components"]["schemas"], streaming, "streaming.yaml")
    return Builder(spec, read("naming.yaml")).build(streaming)
