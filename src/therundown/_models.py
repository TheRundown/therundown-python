"""The base class of every response and request type."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class Model(BaseModel):
    """Base class of the SDK's data types.

    The types are lenient on purpose. A field the API adds later is kept rather than
    rejected, and can be read as an attribute or through `model_extra`. A number where a
    string is expected is accepted. Use `model_dump()` to turn any of them back into a
    plain dict.
    """

    model_config = ConfigDict(
        extra="allow",
        populate_by_name=True,
        coerce_numbers_to_str=True,
        protected_namespaces=(),
    )
