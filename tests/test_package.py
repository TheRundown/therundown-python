"""Package metadata, exports and structure."""

from __future__ import annotations

import importlib.metadata
import inspect
import pathlib
import re
import subprocess
import sys
from typing import List

import pytest

import therundown
import therundown.stream
from therundown import resources
from therundown._base_client import USER_AGENT


def test_version_matches_the_installed_metadata() -> None:
    assert importlib.metadata.version("therundown") == therundown.__version__


def test_version_looks_like_a_release() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+([abc]|rc)?\d*", therundown.__version__)


def test_user_agent_carries_the_version() -> None:
    assert USER_AGENT == f"therundown-python/{therundown.__version__}"


def test_requires_python_metadata() -> None:
    metadata = importlib.metadata.metadata("therundown")
    assert metadata["Requires-Python"] == ">=3.9"
    assert metadata["Name"] == "therundown"


def test_py_typed_marker_exists() -> None:
    package_dir = pathlib.Path(therundown.__file__).parent
    assert (package_dir / "py.typed").is_file()


def test_top_level_all_names_exist() -> None:
    assert len(set(therundown.__all__)) == len(therundown.__all__)
    for name in therundown.__all__:
        assert hasattr(therundown, name), name


def test_stream_all_names_exist() -> None:
    assert len(set(therundown.stream.__all__)) == len(therundown.stream.__all__)
    for name in therundown.stream.__all__:
        assert hasattr(therundown.stream, name), name


def test_main_entry_points_are_exported() -> None:
    for name in ("TheRundown", "AsyncTheRundown", "APIResult", "ResponseInfo", "RetryOptions"):
        assert name in therundown.__all__
    for name in (
        "ReconnectOptions",
        "StreamActionError",
        "StreamBufferOverflowError",
        "StreamClosedError",
        "StreamCloseInfo",
        "StreamGap",
        "StreamOpenInfo",
    ):
        assert name in therundown.__all__
        assert getattr(therundown, name) is getattr(therundown.stream, name)


def test_stream_package_exports_every_message_type() -> None:
    for name in (
        "MarketPriceMessage",
        "ScoreMessage",
        "PlayMessage",
        "GameStatsMessage",
        "HeartbeatMessage",
        "UsageMessage",
        "V1LineMessage",
        "UnknownFrame",
        "SubscribedFrame",
        "UnsubscribedFrame",
        "EventsSnapshotFrame",
        "PlaysSnapshotFrame",
        "FuturesSnapshotFrame",
        "SnapshotCompleteFrame",
        "SnapshotErrorFrame",
        "ResyncAckFrame",
        "ResumeCompleteFrame",
        "MarketPriceDelta",
        "ScoreDelta",
        "PlayDelta",
        "GameStatsDelta",
        "StreamErrorFrame",
        "AsyncMarketsStream",
        "AsyncMultiplexedStream",
        "AsyncV1Stream",
        "AsyncSubscription",
        "MarketsStream",
        "MultiplexedStream",
        "V1Stream",
        "Subscription",
    ):
        assert name in therundown.stream.__all__, name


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
def test_sync_and_async_resources_have_the_same_methods(sync_cls: type, async_cls: type) -> None:
    assert public_methods(sync_cls) == public_methods(async_cls)
    assert public_methods(sync_cls), "a resource without methods"


@pytest.mark.parametrize("sync_cls, async_cls", RESOURCE_PAIRS, ids=lambda cls: cls.__name__)
def test_async_resource_methods_are_coroutines_except_the_iterators(
    sync_cls: type, async_cls: type
) -> None:
    for name in public_methods(async_cls):
        method = getattr(async_cls, name)
        if name.endswith("_all"):
            assert not inspect.iscoroutinefunction(method), name
        else:
            assert inspect.iscoroutinefunction(method), name
        assert not inspect.iscoroutinefunction(getattr(sync_cls, name)), name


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
