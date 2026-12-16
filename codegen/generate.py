#!/usr/bin/env python3
"""Generates the models, parameter types, resource methods and test data of this SDK.

Needs Python 3.9 or later with PyYAML. The contributing guide has the command that also runs the
formatter.
"""

from pathlib import Path

import core
from emit_py import emit

HERE = Path(__file__).resolve().parent

api = core.load(HERE)
files = emit(api)
for path, text in files.items():
    target = HERE.parent / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
print(f"{len(api.operations)} operations, {len(api.rest_models)} models, {len(files)} files written")
