"""Turns Python arguments into the text the API expects in a URL."""

from __future__ import annotations

import datetime as _dt
import math
from typing import Any, List, Optional, Sequence, Tuple, Union
from urllib.parse import quote

from ._errors import InvalidArgumentError

__all__ = ["DateInput", "DateTimeInput", "IdList", "StringList"]

IdList = Union[int, str, Sequence[Union[int, str]]]
"""One id, a list of ids, or a ready comma-separated string such as `"1,2,3"`."""

StringList = Union[str, Sequence[str]]
"""One value, a list of values, or a ready comma-separated string."""

DateInput = Union[str, _dt.date]
"""A calendar date: a `YYYY-MM-DD` string, a `date`, or a `datetime` (an aware one is
converted to UTC first)."""

DateTimeInput = Union[str, _dt.datetime]
"""A point in time: an RFC 3339 string or a `datetime`. A naive `datetime` is read as UTC."""

QueryValue = Union[str, List[str], None]
QueryEntry = Tuple[str, QueryValue]


def _scalar(name: str, value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) and math.isfinite(value):
        return repr(value)
    raise InvalidArgumentError(f"{name} must be a string or a finite number")


def csv(value: Any) -> Optional[str]:
    """A list sent as one comma-separated value.

    An empty list is rejected so it cannot widen a query.
    """
    if value is None:
        return None
    if isinstance(value, (list, tuple, set, frozenset)):
        if len(value) == 0:
            raise InvalidArgumentError(
                "a list parameter must not be empty: leave it out to apply no filter"
            )
        return ",".join(_scalar("a list item", item) for item in value)
    return _scalar("a list parameter", value)


def repeat(value: Any) -> Optional[List[str]]:
    """A list sent as a repeated parameter: `include=teams&include=all_periods`."""
    if value is None:
        return None
    items = value if isinstance(value, (list, tuple, set, frozenset)) else [value]
    return [_scalar("a list item", item) for item in items]


def boolean(value: Optional[bool]) -> Optional[str]:
    """A boolean sent as `true` or `false`."""
    if value is None:
        return None
    if not isinstance(value, bool):
        raise InvalidArgumentError("a boolean parameter must be True or False")
    return "true" if value else "false"


def flag01(value: Optional[bool]) -> Optional[str]:
    """A boolean sent as `1` or `0`."""
    text_value = boolean(value)
    return None if text_value is None else "1" if text_value == "true" else "0"


def flag_true(value: Optional[bool]) -> Optional[str]:
    """A switch the API reads only when it is true; False sends nothing."""
    return "true" if boolean(value) == "true" else None


def date(value: Any) -> Any:
    """A calendar date as `YYYY-MM-DD`. None stays None."""
    if value is None:
        return None
    if isinstance(value, _dt.datetime):
        moment: _dt.datetime = value
        if moment.tzinfo is not None:
            moment = moment.astimezone(_dt.timezone.utc)
        return moment.date().isoformat()
    if isinstance(value, _dt.date):
        return value.isoformat()
    return _scalar("a date parameter", value)


def datetime(value: Any) -> Optional[str]:
    """A point in time as an RFC 3339 string in UTC."""
    if value is None:
        return None
    if isinstance(value, _dt.datetime):
        moment: _dt.datetime = value
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=_dt.timezone.utc)
        return moment.astimezone(_dt.timezone.utc).isoformat().replace("+00:00", "Z")
    return _scalar("a time parameter", value)


def text(value: Any) -> Optional[str]:
    """Any other parameter, sent as text."""
    if value is None:
        return None
    return _scalar("a parameter", value)


def pairs(entries: Sequence[QueryEntry]) -> List[Tuple[str, str]]:
    """The query as name and value pairs, in order, leaving out anything that is None."""
    out: List[Tuple[str, str]] = []
    for name, value in entries:
        if value is None:
            continue
        if isinstance(value, str):
            out.append((name, value))
        else:
            out.extend((name, item) for item in value)
    return out


def segment(value: Any) -> str:
    """One encoded path segment. A value can never add or remove segments."""
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise InvalidArgumentError("a path parameter must be a string or an integer")
    text_value = str(value).strip()
    if text_value in ("", ".", ".."):
        raise InvalidArgumentError("a path parameter must not be empty, '.' or '..'")
    return quote(text_value, safe="")
