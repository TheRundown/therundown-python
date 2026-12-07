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
"""

from __future__ import annotations

import copy
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import yaml

HTTP_METHODS = ("get", "post", "put", "patch", "delete")


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

_SMALL_WORDS = {"id": "ID", "ids": "IDs", "url": "URL", "uuid": "UUID", "utc": "UTC"}


def words(name: str) -> List[str]:
    """Split any identifier into lowercase words: fooBar, foo_bar, FooBAR, foo-bar."""
    name = re.sub(r"[^A-Za-z0-9]+", " ", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", name)
    return [w.lower() for w in name.split() if w]


def pascal(name: str) -> str:
    return "".join(w[:1].upper() + w[1:] for w in words(name))


def camel(name: str) -> str:
    p = pascal(name)
    return p[:1].lower() + p[1:]


def snake(name: str) -> str:
    return "_".join(words(name))


def go_name(name: str) -> str:
    """PascalCase with Go initialisms: sport_id -> SportID, deep_link_url -> DeepLinkURL."""
    out = []
    for w in words(name):
        out.append(_SMALL_WORDS.get(w, w[:1].upper() + w[1:]))
    return "".join(out)


def singular(word: str) -> str:
    """Good-enough singular for property names such as events, entries, statuses."""
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("sses", "shes", "ches", "xes", "uses")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


DOCS_URL = "https://docs.therundown.io"

_DASHES = {"—": ", ", "–": " to ", "‒": "-", "―": ", "}
_QUOTES = {"‘": "'", "’": "'", "“": '"', "”": '"', " ": " ", "→": ">", "≥": ">=", "≤": "<="}


def clean_text(text: Optional[str]) -> str:
    """Normalise spec prose for doc comments: one paragraph, plain punctuation."""
    if not text:
        return ""
    for src, dst in _QUOTES.items():
        text = text.replace(src, dst)
    # A dash between digits is a range; anywhere else it joins two clauses.
    text = re.sub(r"(?<=\d)\s*–\s*(?=\d)", " to ", text)
    text = re.sub(r"\s*[—―]\s*", ", ", text)
    text = re.sub(r"\s*–\s*", ", ", text)
    text = text.replace("‒", "-")
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    # Links in the spec are relative to the docs site. A doc comment needs the full address.
    text = re.sub(r"\]\(/(?!/)", "](" + DOCS_URL + "/", text)
    # The spec sometimes drops the space before a number ("default1000", "at most12").
    text = re.sub(r"\b(default|most|least|between|and|use|uses|above|below|first|exactly|than|is)(\d)", r"\1 \2", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def summarize(text: Optional[str], limit: int = 280) -> str:
    """First sentences of a description, cut at a sentence end within `limit` characters."""
    text = clean_text(text)
    if len(text) <= limit:
        return text
    cut = text[:limit]
    # Prefer the last full stop that ends a sentence.
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", cut)]
    if ends and ends[-1] > 60:
        return cut[: ends[-1]].strip()
    # No sentence ends in range: stop at the last clause boundary and close the sentence.
    clauses = [m.start() for m in re.finditer(r"[;:,](?=\s)| \(", cut)]
    stop = clauses[-1] if clauses and clauses[-1] > 40 else cut.rfind(" ")
    return cut[:stop].rstrip(" ,;:(") + "."


# --------------------------------------------------------------------------
# The description
# --------------------------------------------------------------------------


@dataclass
class T:
    """A type. `kind` is one of:

    string, integer, number, boolean, any, object (free-form JSON object),
    number_or_string, integer_or_string, array, map, ref.
    """

    kind: str
    items: Optional["T"] = None  # array element or map value
    ref: Optional[str] = None  # model name when kind == "ref"
    fmt: Optional[str] = None  # date-time, date, int64, double
    nullable: bool = False
    enum: Optional[List[Any]] = None  # documented values, never enforced on responses

    def key(self) -> str:
        inner = self.items.key() if self.items else ""
        return f"{self.kind}:{self.ref or ''}:{inner}:{self.fmt or ''}"


@dataclass
class Field:
    name: str  # JSON name
    type: T
    doc: str = ""
    deprecated: bool = False
    example: Any = None
    required: bool = False  # honoured in request bodies; every response field stays optional


@dataclass
class Model:
    name: str
    doc: str = ""
    fields: List[Field] = field(default_factory=list)
    source: str = ""  # where in the spec it came from
    request: bool = False  # used as a request body


@dataclass
class Enum:
    name: str
    values: List[Any]
    doc: str = ""


@dataclass
class Param:
    name: str  # wire name
    location: str  # "path" or "query"
    kind: str
    """One of:
    string, integer, number, boolean (true/false), flag01 (1/0), flag_true (sent only when true),
    csv_int, csv_str (list joined with commas), repeat (list sent as repeated parameters),
    enum, date (YYYY-MM-DD), datetime (RFC 3339), int_or_string.
    """
    required: bool = False
    doc: str = ""
    enum: Optional[Enum] = None
    default: Any = None
    fmt: Optional[str] = None


@dataclass
class Pagination:
    kind: str  # "cursor"
    param: str  # request parameter that carries the cursor
    next_path: List[str]  # path to the next cursor in the response
    items: str  # response field holding the page items
    item_type: Optional[T] = None


@dataclass
class Operation:
    id: str
    http_method: str
    path: str
    tag: str
    resource: List[str]  # e.g. ["events"] or ["v1", "lines"]
    method: str  # snake_case method name
    summary: str
    doc: str
    path_params: List[Param]
    query_params: List[Param]
    body: Optional[T]
    body_doc: str
    response: T
    keyless: bool
    deprecated: bool = False
    pagination: Optional[Pagination] = None
    docs_url: str = ""
    example: Any = None  # the spec's 200 example, used for test fixtures
    body_example: Any = None  # the spec's request example


@dataclass
class Api:
    title: str
    version: str
    models: Dict[str, Model]
    enums: Dict[str, Enum]
    operations: List[Operation]
    resources: List[List[str]]  # resource paths in display order
    stream_roots: List[str] = field(default_factory=list)  # payload types of the WebSocket streams


# --------------------------------------------------------------------------
# Building
# --------------------------------------------------------------------------

_CSV_INT = {
    "sport_ids", "market_ids", "affiliate_ids", "participant_ids", "stats_ids", "stat_ids",
    "player_ids", "market_line_price_ids",
}
_CSV_STR = {"event_ids", "event_status", "exclude_status", "class", "family", "scope", "settlement"}


class Builder:
    def __init__(self, spec: dict, naming: dict):
        self.spec = spec
        self.naming = naming
        self.schemas: dict = spec["components"]["schemas"]
        self.renames: Dict[str, str] = dict(naming.get("schema_renames") or {})
        self.inline_names: Dict[str, str] = dict(naming.get("inline_names") or {})
        self.models: Dict[str, Model] = {}
        self.enums: Dict[str, Enum] = {}
        self._building: set = set()
        self._enum_by_values: Dict[Tuple[str, Tuple[Any, ...]], str] = {}
        self.inline_seen: Dict[str, dict] = {}  # source -> schema, for assign_inline_names
        self.op_roots: Dict[str, str] = {}  # operationId -> root name for its inline response
        self.op_http: Dict[str, Tuple[str, str]] = {}  # operationId -> (method, path)

    # ---- names -----------------------------------------------------------

    def model_name(self, schema_name: str) -> str:
        if schema_name in self.renames:
            return self.renames[schema_name]
        name = schema_name
        if name.startswith("RestNew"):
            name = name[len("RestNew"):]
        return name

    # ---- schema -> type --------------------------------------------------

    def deref(self, schema: dict) -> dict:
        while "$ref" in schema:
            schema = self.schemas[schema["$ref"].split("/")[-1]]
        return schema

    def type_of(self, schema: Any, ctx: str, source: str) -> T:
        """`ctx` is the name an inline object would get; `source` is its path in the spec."""
        if not isinstance(schema, dict) or not schema:
            return T("any")
        if "$ref" in schema:
            ref = schema["$ref"].split("/")[-1]
            return T("ref", ref=self.named_model(ref))

        nullable = False
        typ = schema.get("type")
        if isinstance(typ, list):
            rest = [t for t in typ if t != "null"]
            nullable = len(rest) != len(typ)
            typ = rest[0] if len(rest) == 1 else None
            if typ is None and rest:
                kinds = set(rest)
                if kinds <= {"number", "integer", "string"}:
                    return T("number_or_string" if "number" in kinds else "integer_or_string", nullable=nullable)
                return T("any", nullable=nullable)

        for combiner in ("oneOf", "anyOf"):
            if combiner in schema:
                members = [m for m in schema[combiner] if not (isinstance(m, dict) and m.get("type") == "null")]
                if len(members) != len(schema[combiner]):
                    nullable = True
                if len(members) == 1:
                    t = self.type_of(members[0], ctx, source)
                    t.nullable = t.nullable or nullable
                    return t
                kinds = {self.deref(m).get("type") for m in members if isinstance(m, dict)}
                if kinds <= {"number", "integer", "string"} and "string" in kinds and len(kinds) > 1:
                    return T("number_or_string" if "number" in kinds else "integer_or_string", nullable=nullable)
                return T("any", nullable=nullable)

        if "allOf" in schema:
            members = schema["allOf"]
            if len(members) == 1 and not schema.get("properties"):
                t = self.type_of(members[0], ctx, source)
                t.nullable = t.nullable or nullable
                return t
            merged = self.merge_all_of(schema)
            return self.type_of(merged, ctx, source)

        if typ == "array":
            return T("array", items=self.type_of(schema.get("items") or {}, singular_pascal(ctx), source + "[]"), nullable=nullable)

        if typ == "object" or "properties" in schema or "additionalProperties" in schema:
            props = schema.get("properties") or {}
            extra = schema.get("additionalProperties")
            example_keys = bool(props) and all(not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k) or re.match(r"^[0-9a-f]{16,}$", k) for k in props)
            if isinstance(extra, dict) and (not props or example_keys):
                return T("map", items=self.type_of(extra, singular_pascal(ctx), source + "{}"), nullable=nullable)
            if not props or example_keys:
                return T("object", nullable=nullable)
            name = self.inline_model(schema, ctx, source)
            return T("ref", ref=name, nullable=nullable)

        if typ in ("string", "integer", "number", "boolean"):
            return T(typ, fmt=schema.get("format"), nullable=nullable, enum=list(schema["enum"]) if schema.get("enum") else None)

        if schema.get("enum"):
            sample = schema["enum"][0]
            base = "integer" if isinstance(sample, int) and not isinstance(sample, bool) else "string"
            return T(base, nullable=nullable, enum=list(schema["enum"]))
        return T("any", nullable=nullable)

    def merge_all_of(self, schema: dict) -> dict:
        merged: dict = {"type": "object", "properties": {}}
        docs = []
        for member in schema.get("allOf", []):
            resolved = self.deref(member)
            if "allOf" in resolved:
                resolved = self.merge_all_of(resolved)
            for k, v in (resolved.get("properties") or {}).items():
                merged["properties"][k] = v
            if "$ref" not in member and resolved.get("description"):
                docs.append(resolved["description"])
        for k, v in (schema.get("properties") or {}).items():
            merged["properties"][k] = v
        merged["description"] = schema.get("description") or (docs[0] if docs else "")
        return merged

    def named_model(self, schema_name: str) -> str:
        name = self.model_name(schema_name)
        source = f"#/components/schemas/{schema_name}"
        if name in self.models or source in self._building:
            return name
        schema = self.schemas[schema_name]
        if "allOf" in schema:
            schema = self.merge_all_of(schema)
        self._building.add(source)
        resolved = schema
        is_object = resolved.get("type") == "object" or "properties" in resolved
        if not is_object or not resolved.get("properties"):
            # A named scalar, union or free-form map: callers get the underlying type instead.
            self._building.discard(source)
            self.models[name] = Model(name=name, doc=clean_text(resolved.get("description")), source=source)
            self.models[name].alias = self.type_of(resolved, name, source)  # type: ignore[attr-defined]
            return name
        model = Model(name=name, doc=self.model_doc(name, resolved, source), source=source)
        self.models[name] = model
        self._fill(model, resolved, source)
        self._building.discard(source)
        return name

    def model_doc(self, name: str, schema: dict, source: str) -> str:
        """A model's description: naming.yaml first, then the spec, then where the object sits."""
        override = (self.naming.get("model_docs") or {}).get(name)
        if override:
            return override
        described = clean_text(schema.get("description"))
        if described:
            return described
        suffix, base = "", source
        while base.endswith("[]") or base.endswith("{}"):
            suffix, base = base[-2:] + suffix, base[:-2]
        if "." in base:
            parent, prop = base.rsplit(".", 1)
            if parent.startswith("#/components/schemas/") and "." not in parent:
                owner = self.model_name(re.sub(r"(\[\]|\{\})+$", "", parent.split("/")[-1]))
            elif parent.startswith("op:") and "." not in parent:
                owner = self.inline_names.get(parent) or self.op_roots.get(parent.split(":")[1], "the response")
            else:
                owner = self.inline_names.get(parent, "the response")
            if suffix.endswith("[]"):
                return f"One item of `{prop}` in `{owner}`."
            if suffix.endswith("{}"):
                return f"One value of the `{prop}` map in `{owner}`."
            return f"The `{prop}` object of `{owner}`."
        if base.startswith("op:"):
            http_method, path = self.op_http.get(base.split(":")[1], ("GET", ""))
            if suffix:
                return f"One entry of the response of `{http_method} {path}`."
            return f"The response body of `{http_method} {path}`."
        return ""

    def inline_model(self, schema: dict, ctx: str, source: str) -> str:
        """Name and build an object the spec declares inline.

        Two inline objects that would get the same name and have the same fields share one
        model. Same name with different fields gets a numbered name, which is a cue to add an
        entry to `inline_names` in naming.yaml.
        """
        for existing in self.models.values():
            if existing.source == source:
                return existing.name
        self.inline_seen[source] = schema
        wanted = self.inline_names.get(source, ctx)
        draft = Model(name=wanted, doc=self.model_doc(wanted, schema, source), source=source)
        self._fill(draft, schema, source)
        signature = [(f.name, f.type.key()) for f in draft.fields]
        name, n = wanted, 2
        while name in self.models:
            other = self.models[name]
            if not hasattr(other, "alias") and [(f.name, f.type.key()) for f in other.fields] == signature:
                return name
            name = f"{wanted}{n}"
            n += 1
        draft.name = name
        self.models[name] = draft
        return name

    def _fill(self, model: Model, schema: dict, source: str) -> None:
        required = set(schema.get("required") or [])
        # Fields the spec marks required that the API in fact accepts without.
        not_required = set(self.naming.get("request_optional") or [])
        for prop, sub in (schema.get("properties") or {}).items():
            sub = sub or {}
            ctx = model.name + pascal(prop)
            ftype = self.type_of(sub, ctx, f"{source}.{prop}")
            doc = clean_text(sub.get("description")) if isinstance(sub, dict) else ""
            model.fields.append(
                Field(
                    name=prop,
                    type=ftype,
                    doc=doc,
                    deprecated=bool(isinstance(sub, dict) and sub.get("deprecated")),
                    example=sub.get("example") if isinstance(sub, dict) else None,
                    required=prop in required and f"{model.name}.{prop}" not in not_required,
                )
            )

    def resolve_alias(self, t: T) -> T:
        """Replace references to named scalars and maps with the type they stand for."""
        if t.kind == "ref":
            model = self.models.get(t.ref or "")
            alias = getattr(model, "alias", None)
            if alias is not None:
                out = copy.deepcopy(self.resolve_alias(alias))
                out.nullable = out.nullable or t.nullable
                return out
        if t.items is not None:
            t.items = self.resolve_alias(t.items)
        return t

    # ---- parameters ------------------------------------------------------

    def enum_for(self, param_name: str, values: List[Any], op_id: str) -> Enum:
        key = (param_name, tuple(values))
        if key in self._enum_by_values:
            return self.enums[self._enum_by_values[key]]
        overrides = self.naming.get("param_enums") or {}
        name = overrides.get(f"{op_id}.{param_name}") or overrides.get(param_name + ":" + ",".join(map(str, values))) or overrides.get(param_name) or pascal(param_name)
        base, n = name, 2
        while name in self.enums and tuple(self.enums[name].values) != tuple(values):
            name = f"{base}{n}"
            n += 1
        self.enums[name] = Enum(name=name, values=list(values))
        self._enum_by_values[key] = name
        return self.enums[name]

    def param(self, raw: dict, op_id: str) -> Param:
        if "$ref" in raw:
            raw = self.spec["components"]["parameters"][raw["$ref"].split("/")[-1]]
        name = raw["name"]
        schema = self.deref(raw.get("schema") or {})
        doc = clean_text(raw.get("description"))
        docs = self.naming.get("param_docs") or {}
        doc = docs.get(f"{op_id}.{name}") or docs.get(f"{raw['in']}:{name}") or doc
        p = Param(name=name, location=raw["in"], kind="string", required=bool(raw.get("required")), doc=doc, default=schema.get("default"), fmt=schema.get("format"))
        override = ((self.naming.get("param_kinds") or {}).get(f"{op_id}.{name}")) or ((self.naming.get("param_kinds") or {}).get(name))
        typ = schema.get("type")
        values = schema.get("enum")
        if override:
            p.kind = override
            if override in ("enum", "repeat", "csv_enum") and (values or (schema.get("items") or {}).get("enum")):
                p.enum = self.enum_for(name, values or schema["items"]["enum"], op_id)
            return p
        if typ == "array":
            item_values = (schema.get("items") or {}).get("enum")
            if item_values:
                p.enum = self.enum_for(name, item_values, op_id)
            p.kind = "repeat" if raw.get("explode", True) else "csv_enum" if item_values else "csv_str"
            return p
        if typ == "boolean":
            p.kind = "boolean"
            return p
        if typ == "integer":
            p.kind = "integer"
            if values and p.location == "path":
                p.doc = doc
            return p
        if typ == "number":
            p.kind = "number"
            return p
        if values:
            as_set = {str(v) for v in values}
            if as_set == {"true", "false"}:
                p.kind = "boolean"
                p.default = {"true": True, "false": False}.get(str(schema.get("default")), None)
                return p
            if as_set == {"0", "1"}:
                p.kind = "flag01"
                p.default = None
                return p
            if as_set == {"true"}:
                p.kind = "flag_true"
                return p
            if len(values) == 1 and p.location == "path":
                p.kind = "string"
                return p
            if name == "include":
                p.kind = "repeat"
                p.enum = self.enum_for(name, values, op_id)
                return p
            p.kind = "enum"
            p.enum = self.enum_for(name, values, op_id)
            return p
        if name in _CSV_INT:
            p.kind = "csv_int"
        elif name in _CSV_STR:
            p.kind = "csv_str"
        elif schema.get("format") == "date":
            p.kind = "date"
        elif schema.get("format") == "date-time":
            p.kind = "datetime"
        elif name == "hide_closed":
            p.kind = "boolean"
        return p

    # ---- operations ------------------------------------------------------

    def operation(self, path: str, http_method: str, item: dict, op: dict) -> Optional[Operation]:
        op_id = op["operationId"]
        entry = (self.naming.get("operations") or {}).get(op_id)
        if entry is None:
            raise SystemExit(f"naming.yaml has no entry for operation {op_id} ({http_method.upper()} {path})")
        if entry.get("skip"):
            return None
        self.op_http[op_id] = (http_method.upper(), path)
        raw_params = list(item.get("parameters") or []) + list(op.get("parameters") or [])
        params = [self.param(p, op_id) for p in raw_params]
        order = re.findall(r"\{([^}]+)\}", path)
        path_params = sorted([p for p in params if p.location == "path"], key=lambda p: order.index(p.name))
        query_params = [p for p in params if p.location == "query"]
        # Required query parameters first, then the spec's order.
        query_params.sort(key=lambda p: 0 if p.required else 1)

        resource = entry["resource"].split(".")
        method = entry["method"]
        response_ctx = entry.get("response_name") or (pascal("_".join(resource[-1:] + [method])) + "Response")
        self.op_roots[op_id] = response_ctx
        ok = (op.get("responses") or {}).get("200") or {}
        content = (ok.get("content") or {}).get("application/json") or {}
        response = self.type_of(content.get("schema") or {}, response_ctx, f"op:{op_id}:200") if content else T("any")
        example = content.get("example")
        if example is None and content.get("examples"):
            first = next(iter(content["examples"].values()))
            example = first.get("value") if isinstance(first, dict) else None

        body, body_doc = None, ""
        if "requestBody" in op:
            body_schema = ((op["requestBody"].get("content") or {}).get("application/json") or {}).get("schema") or {}
            body = self.type_of(body_schema, pascal(method) + "Request", f"op:{op_id}:body")
            body_doc = clean_text(op["requestBody"].get("description"))
            if body.kind == "ref":
                self._mark_request(body.ref or "")

        security = op.get("security")
        keyless = security == []
        pagination = None
        if entry.get("paginate"):
            pg = entry["paginate"]
            pagination = Pagination(kind=pg.get("kind", "cursor"), param=pg["param"], next_path=pg["next"].split("."), items=pg["items"])

        tag = (op.get("tags") or [""])[0]
        return Operation(
            id=op_id,
            http_method=http_method.upper(),
            path=path,
            tag=tag,
            resource=resource,
            method=method,
            summary=clean_text(op.get("summary")),
            doc=clean_text(op.get("description")),
            path_params=path_params,
            query_params=query_params,
            body=body,
            body_doc=body_doc,
            body_example=(((op.get("requestBody") or {}).get("content") or {}).get("application/json") or {}).get("example"),
            response=response,
            keyless=keyless,
            deprecated=bool(op.get("deprecated")),
            pagination=pagination,
            docs_url=entry.get("docs", ""),
            example=example,
        )

    def _mark_request(self, name: str, seen: Optional[set] = None) -> None:
        seen = seen or set()
        if name in seen or name not in self.models:
            return
        seen.add(name)
        model = self.models[name]
        model.request = True
        for f in model.fields:
            t = f.type
            while t is not None:
                if t.kind == "ref":
                    self._mark_request(t.ref or "", seen)
                t = t.items

    def build(self) -> Api:
        operations: List[Operation] = []
        for path, item in self.spec["paths"].items():
            for http_method, op in item.items():
                if http_method not in HTTP_METHODS:
                    continue
                if op.get("operationId") in (self.naming.get("websocket_operations") or []):
                    continue
                built = self.operation(path, http_method, item, op)
                if built is not None:
                    operations.append(built)

        stream_roots = [self.named_model(name) for name in self.naming.get("_stream_schemas") or []]

        # Replace references to named scalars with their underlying type, then drop those names.
        for model in self.models.values():
            for f in model.fields:
                f.type = self.resolve_alias(f.type)
        for op in operations:
            op.response = self.resolve_alias(op.response)
            if op.body is not None:
                op.body = self.resolve_alias(op.body)
        models = {n: m for n, m in self.models.items() if not hasattr(m, "alias")}

        for op in operations:
            if op.pagination and op.response.kind == "ref":
                page_model = models[op.response.ref or ""]
                for f in page_model.fields:
                    if f.name == op.pagination.items and f.type.kind == "array":
                        op.pagination.item_type = f.type.items

        # Methods appear in the order naming.yaml lists them, not the order of the spec's paths.
        listed = list((self.naming.get("operations") or {}).keys())
        operations.sort(key=lambda op: listed.index(op.id))

        order = list(self.naming.get("resource_order") or [])
        seen = []
        for op in operations:
            key = ".".join(op.resource)
            if key not in seen:
                seen.append(key)
        ordered = [r for r in order if r in seen] + [r for r in seen if r not in order]
        info = self.spec.get("info") or {}
        return Api(
            title=info.get("title", ""),
            version=str(info.get("version", "")),
            models=models,
            enums=self.enums,
            operations=operations,
            resources=[r.split(".") for r in ordered],
            stream_roots=stream_roots,
        )


def singular_pascal(ctx: str) -> str:
    """EventsResponseEvents -> EventsResponseEvent (singular of the last word only)."""
    parts = re.findall(r"[A-Z][a-z0-9]*|[a-z0-9]+", ctx)
    if not parts:
        return ctx
    last = singular(parts[-1].lower())
    parts[-1] = last[:1].upper() + last[1:]
    return "".join(parts)


def _structure(builder: "Builder", schema: Any) -> Any:
    """A schema with its prose removed, for comparing two inline objects field by field."""
    if isinstance(schema, dict):
        if "allOf" in schema:
            schema = builder.merge_all_of(schema)
        return {k: _structure(builder, v) for k, v in sorted(schema.items()) if k not in ("description", "example", "examples", "title", "deprecated")}
    if isinstance(schema, list):
        return [_structure(builder, v) for v in schema]
    return schema


def assign_inline_names(builder: "Builder", naming: dict) -> Dict[str, str]:
    """Choose a readable name for every object the spec declares inline.

    The name is the root type (without a trailing "Response") plus the property that holds the
    object: `PublicOddsResponse.events[].score` becomes `PublicOddsScore`. When two different
    objects would get one name, the nearest ancestor property that tells them apart is added:
    `PublicOddsMarketPrice` and `PublicOddsOpeningMarketPrice`. Identical objects share a name.
    """
    import json

    explicit: Dict[str, str] = dict(naming.get("inline_names") or {})
    singulars: Dict[str, str] = dict(naming.get("singular") or {})
    taken = {builder.model_name(n) for n in builder.schemas} | set((naming.get("param_enums") or {}).values())

    def word(prop: str) -> str:
        return pascal(singulars.get(prop, singular(prop)))

    entries = []
    for source, schema in builder.inline_seen.items():
        if source in explicit:
            continue
        if source.startswith("#/components/schemas/"):
            rest = source[len("#/components/schemas/"):]
            root_schema, _, tail = rest.partition(".")
            root_schema = re.sub(r"(\[\]|\{\})+$", "", root_schema)
            root = builder.model_name(root_schema)
        else:
            _, op_id, rest = source.split(":", 2)
            _, _, tail = rest.partition(".")
            root = builder.op_roots.get(op_id, pascal(op_id))
        segments = [re.sub(r"(\[\]|\{\})+$", "", seg) for seg in tail.split(".") if seg]
        if not segments:
            explicit.setdefault(source, root)
            continue
        short_root = root[: -len("Response")] if root.endswith("Response") and len(root) > len("Response") else root
        entries.append({"source": source, "root": short_root, "segments": segments, "shape": json.dumps(_structure(builder, schema), sort_keys=True, default=str)})

    names: Dict[str, str] = dict(explicit)
    groups: Dict[Tuple[str, str], List[dict]] = {}
    for e in entries:
        groups.setdefault((e["root"], e["segments"][-1]), []).append(e)
    used: Dict[str, str] = {}  # name -> shape
    for (root, last), members in groups.items():
        shapes: Dict[str, List[dict]] = {}
        for e in members:
            shapes.setdefault(e["shape"], []).append(e)
        for shape, same in shapes.items():
            first = same[0]
            candidate = root + word(last)
            if len(shapes) > 1:
                # Add the nearest ancestor property that the other shapes do not share.
                others = [o for sh, group in shapes.items() if sh != shape for o in group]
                for depth in range(2, len(first["segments"]) + 1):
                    ancestor = first["segments"][-depth]
                    if all(len(o["segments"]) < depth or o["segments"][-depth] != ancestor for o in others):
                        candidate = root + word(ancestor) + word(last)
                        break
                else:
                    candidate = root + "".join(word(seg) for seg in first["segments"])
            name, n = candidate, 2
            while (name in taken and name != first["root"]) or (name in used and used[name] != shape):
                name = root + "".join(word(seg) for seg in first["segments"][-n:]) if n <= len(first["segments"]) else f"{candidate}{n}"
                n += 1
            used[name] = shape
            for e in same:
                names[e["source"]] = name
    return names


def _patch_target(schemas: dict, name: str) -> dict:
    """The schema a patch names: a component schema, or an object nested inside one, written
    as `Component.field`, `Component.list[]` or `Component.map{}` for each step down."""
    root, *steps = name.split(".")
    if root not in schemas:
        raise SystemExit(f"patches.yaml: {root} is not a schema in the OpenAPI file")
    node = schemas[root]
    for step in steps:
        key = step[:-2] if step.endswith(("[]", "{}")) else step
        node = (node.get("properties") or {}).get(key)
        if isinstance(node, dict) and step.endswith("[]"):
            node = node.get("items")
        elif isinstance(node, dict) and step.endswith("{}"):
            node = node.get("additionalProperties")
        if not isinstance(node, dict):
            raise SystemExit(f"patches.yaml: {name}: there is no {step} in the OpenAPI file")
        if "$ref" in node:
            raise SystemExit(
                f"patches.yaml: {name}: {step} refers to {node['$ref']}; patch that schema instead"
            )
    return node


def apply_patches(spec: dict, patches: dict) -> None:
    """Adds what `patches.yaml` lists to the spec: things the API really sends or accepts that
    the OpenAPI file leaves out. A patch for something the spec already has is an error, so a
    patch cannot outlive the gap it covers.

    `schemas` adds properties to a schema, `new_schemas` adds whole schemas, `same_as` gives an
    object the fields it lacks from the schema of the type the API really sends there, and
    `operations` adds parameters."""
    schemas = spec.setdefault("components", {}).setdefault("schemas", {})
    for name, schema in (patches.get("new_schemas") or {}).items():
        if name in schemas:
            raise SystemExit(f"patches.yaml: {name} is in the OpenAPI file now; remove the patch")
        schemas[name] = schema
    for name, patch in (patches.get("schemas") or {}).items():
        target = _patch_target(schemas, name).setdefault("properties", {})
        for prop, schema in (patch.get("properties") or {}).items():
            if prop in target:
                raise SystemExit(
                    f"patches.yaml: {name}.{prop} is in the OpenAPI file now; remove the patch"
                )
            target[prop] = schema
    # After the property patches, so that a copy picks up what they added to its source.
    for name, source in (patches.get("same_as") or {}).items():
        if source not in schemas:
            raise SystemExit(f"patches.yaml: {source} is not a schema in the OpenAPI file")
        target = _patch_target(schemas, name).setdefault("properties", {})
        missing = {
            prop: schema
            for prop, schema in (schemas[source].get("properties") or {}).items()
            if prop not in target
        }
        if not missing:
            raise SystemExit(
                f"patches.yaml: {name} has every field of {source} now; remove the patch"
            )
        target.update(copy.deepcopy(missing))
    by_id = {}
    for path_item in (spec.get("paths") or {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and "operationId" in operation:
                by_id[operation["operationId"]] = operation
    for op_id, patch in (patches.get("operations") or {}).items():
        if op_id not in by_id:
            raise SystemExit(f"patches.yaml: {op_id} is not an operation in the OpenAPI file")
        parameters = by_id[op_id].setdefault("parameters", [])
        known = {(p.get("name"), p.get("in")) for p in parameters if isinstance(p, dict)}
        for parameter in patch.get("parameters") or []:
            if (parameter.get("name"), parameter.get("in")) in known:
                raise SystemExit(
                    f"patches.yaml: {op_id} parameter {parameter.get('name')} is in the OpenAPI "
                    "file now; remove the patch"
                )
            parameters.append(parameter)
        if "response_example" in patch:
            media = (
                by_id[op_id]
                .setdefault("responses", {})
                .setdefault("200", {})
                .setdefault("content", {})
                .setdefault("application/json", {})
            )
            if "example" in media:
                raise SystemExit(
                    f"patches.yaml: {op_id} 200 response example is in the OpenAPI "
                    "file now; remove the patch"
                )
            media["example"] = copy.deepcopy(patch["response_example"])


def load(spec_path: str, naming_path: str, streaming_path: Optional[str] = None) -> Api:
    with open(spec_path, encoding="utf-8") as fh:
        spec = yaml.safe_load(fh)
    with open(naming_path, encoding="utf-8") as fh:
        naming = yaml.safe_load(fh)
    if streaming_path is None:
        streaming_path = os.path.join(os.path.dirname(os.path.abspath(naming_path)), "streaming.yaml")
    if os.path.exists(streaming_path):
        # The stream payloads join the spec's schemas, so they can refer to REST types.
        with open(streaming_path, encoding="utf-8") as fh:
            streaming = yaml.safe_load(fh) or {}
        schemas = spec.setdefault("components", {}).setdefault("schemas", {})
        for name, schema in (streaming.get("schemas") or {}).items():
            if name in schemas:
                raise SystemExit(f"streaming.yaml: {name} is already a schema in the OpenAPI file")
            schemas[name] = schema
        naming = dict(naming)
        naming["_stream_schemas"] = list((streaming.get("schemas") or {}).keys())
    patches_path = os.path.join(os.path.dirname(os.path.abspath(naming_path)), "patches.yaml")
    if os.path.exists(patches_path):
        with open(patches_path, encoding="utf-8") as fh:
            apply_patches(spec, yaml.safe_load(fh) or {})
    # First pass finds every inline object; second pass builds with their final names.
    scout = Builder(spec, naming)
    scout.build()
    final = dict(naming)
    final["inline_names"] = assign_inline_names(scout, naming)
    return Builder(spec, final).build()


def operations_by_resource(api: Api) -> Dict[str, List[Operation]]:
    out: Dict[str, List[Operation]] = {".".join(r): [] for r in api.resources}
    for op in api.operations:
        out[".".join(op.resource)].append(op)
    return out


def used_models(api: Api) -> List[Model]:
    """Models reachable from a 200 response or a request body, in a stable, readable order."""
    order: List[str] = []
    seen: set = set()

    def visit(t: Optional[T]) -> None:
        while t is not None:
            if t.kind == "ref" and t.ref and t.ref not in seen and t.ref in api.models:
                seen.add(t.ref)
                model = api.models[t.ref]
                for f in model.fields:
                    visit(f.type)
                order.append(t.ref)
            t = t.items

    for op in api.operations:
        visit(op.response)
        visit(op.body)
    return [api.models[n] for n in order]


def stream_models(api: Api) -> List[Model]:
    """Models that only the WebSocket payloads use, in dependency order."""
    rest = {m.name for m in used_models(api)}
    order: List[str] = []
    seen: set = set()

    def visit(t: Optional[T]) -> None:
        while t is not None:
            if t.kind == "ref" and t.ref and t.ref not in seen and t.ref in api.models:
                seen.add(t.ref)
                for f in api.models[t.ref].fields:
                    visit(f.type)
                if t.ref not in rest:
                    order.append(t.ref)
            t = t.items

    for name in api.stream_roots:
        visit(T(kind="ref", ref=name))
    return [api.models[n] for n in order]
