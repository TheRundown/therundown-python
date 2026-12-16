"""What the package contains."""

from __future__ import annotations

import importlib.metadata
import subprocess
import sys
from pathlib import Path

import therundown
import therundown.stream


def test_version():
    assert importlib.metadata.version("therundown") == therundown.__version__
    assert (Path(therundown.__file__).parent / "py.typed").is_file()


def test_everything_listed_exists():
    for module in (therundown, therundown.stream):
        assert len(set(module.__all__)) == len(module.__all__)
        assert all(hasattr(module, name) for name in module.__all__)


def test_error_classes():
    """One `except` clause catches them all, and no class hides another kind of failure."""
    errors = [getattr(therundown, name) for name in therundown.__all__ if name.endswith("Error")]
    assert len(errors) == 16
    assert all(issubclass(error, therundown.TheRundownError) for error in errors)
    assert issubclass(therundown.InvalidArgumentError, ValueError)
    assert not issubclass(therundown.APIConnectionError, therundown.APIError)


def test_importing_starts_no_thread():
    code = "import threading, therundown; print(threading.active_count())"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert (done.stdout, done.stderr) == ("1\n", "")
