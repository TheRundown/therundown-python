"""Package metadata, exports and structure."""

from __future__ import annotations

import importlib.metadata
import inspect
import pathlib
import subprocess
import sys
from typing import Any, List

import pytest

import therundown
import therundown.stream
from therundown import resources
from therundown._base_client import USER_AGENT


def test_version_matches_the_installed_metadata() -> None:
    assert importlib.metadata.version("therundown") == therundown.__version__


def test_user_agent_carries_the_version() -> None:
    assert USER_AGENT == f"therundown-python/{therundown.__version__}"


def test_py_typed_marker_exists() -> None:
    package_dir = pathlib.Path(therundown.__file__).parent
    assert (package_dir / "py.typed").is_file()


@pytest.mark.parametrize("module", [therundown, therundown.stream])
def test_all_names_exist(module: Any) -> None:
    assert len(set(module.__all__)) == len(module.__all__)
    for name in module.__all__:
        assert hasattr(module, name), name


def test_every_error_class_is_a_therundown_error() -> None:
    errors = [
        getattr(therundown, name)
        for name in therundown.__all__
        if inspect.isclass(getattr(therundown, name))
        and issubclass(getattr(therundown, name), BaseException)
    ]
    assert len(errors) >= 16
    for error in errors:
        assert issubclass(error, therundown.TheRundownError), error


def test_importing_the_package_does_not_open_connections_or_threads() -> None:
    code = (
        "import threading, therundown, therundown.models, therundown.types, therundown.stream, "
        "therundown.stream.messages, therundown.stream.payloads, therundown.stream._sync, "
        "therundown.resources, therundown._client; "
        "print(sorted(t.name for t in threading.enumerate() if t is not threading.main_thread()))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=60, check=False
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "[]"


# ---- resources ---------------------------------------------------------------------------------------


def public_methods(cls: type) -> List[str]:
    return sorted(
        name
        for name, member in inspect.getmembers(cls, predicate=inspect.isfunction)
        if not name.startswith("_")
    )


RESOURCE_PAIRS = [
    (getattr(resources, name), getattr(resources, "Async" + name))
    for name in resources.__all__
    if not name.startswith("Async")
    and name not in ("Resources", "V1")
    and hasattr(resources, "Async" + name)
]


@pytest.mark.parametrize("sync_cls, async_cls", RESOURCE_PAIRS, ids=lambda cls: cls.__name__)
def test_resource_methods_are_documented_and_take_the_call_options(
    sync_cls: type, async_cls: type
) -> None:
    for cls in (sync_cls, async_cls):
        for name in public_methods(cls):
            method = getattr(cls, name)
            assert inspect.getdoc(method), f"{cls.__name__}.{name} has no docstring"
            parameters = inspect.signature(method).parameters
            for option in ("timeout", "max_retries", "extra_headers"):
                assert option in parameters, f"{cls.__name__}.{name} lacks {option}"
                assert parameters[option].kind is inspect.Parameter.KEYWORD_ONLY
                assert parameters[option].default is None
