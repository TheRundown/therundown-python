"""Turns decoded JSON into the SDK's types."""

from __future__ import annotations

import logging
from functools import cache
from typing import Any, Dict, List, Union, get_args, get_origin

from pydantic import BaseModel, TypeAdapter, ValidationError

logger = logging.getLogger("therundown")


@cache
def _adapter(response_type: Any) -> TypeAdapter[Any]:
    return TypeAdapter(response_type)


def parse_as(response_type: Any, data: Any) -> Any:
    """Builds `response_type` from decoded JSON.

    The types are lenient, so this rarely fails. When the API sends something a type cannot
    hold, the data is still returned as models, built without validation, so a change in the
    API never turns a successful response into an error.
    """
    if response_type is Any or response_type is None:
        return data
    try:
        return _adapter(response_type).validate_python(data)
    except ValidationError as error:
        logger.debug("Response did not match %r; using it unvalidated: %s", response_type, error)
        return _construct(response_type, data)


def _construct(tp: Any, data: Any) -> Any:
    """Builds models without validating, keeping whatever the API sent."""
    origin = get_origin(tp)
    args = get_args(tp)
    if origin is Union:
        members = [arg for arg in args if arg is not type(None)]
        return _construct(members[0], data) if len(members) == 1 else data
    if origin in (list, List) and isinstance(data, list):
        return [_construct(args[0], item) for item in data] if args else data
    if origin in (dict, Dict) and isinstance(data, dict):
        return (
            {key: _construct(args[1], value) for key, value in data.items()}
            if len(args) == 2
            else data
        )
    if isinstance(tp, type) and issubclass(tp, BaseModel) and isinstance(data, dict):
        values: Dict[str, Any] = {}
        aliases = {(field.alias or name): name for name, field in tp.model_fields.items()}
        for key, value in data.items():
            name = aliases.get(key)
            if name is None:
                values[key] = value
            else:
                values[name] = _construct(tp.model_fields[name].annotation, value)
        return tp.model_construct(**values)
    return data
