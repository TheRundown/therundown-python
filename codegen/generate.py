#!/usr/bin/env python3
"""Generate SDK source from the OpenAPI file.

    python3 codegen/generate.py --lang ts --out .

Reads codegen/spec/openapi.yaml and codegen/naming.yaml (override with --spec and --naming).
Requires PyYAML. Run the language's formatter afterwards.
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import core  # noqa: E402

EMITTERS = {"ts": "emit_ts", "python": "emit_py", "go": "emit_go", "rust": "emit_rust"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", required=True, choices=sorted(EMITTERS))
    parser.add_argument("--out", required=True, help="repository root to write into")
    parser.add_argument("--spec", default=os.path.join(HERE, "spec", "openapi.yaml"))
    parser.add_argument("--naming", default=os.path.join(HERE, "naming.yaml"))
    args = parser.parse_args()

    api = core.load(args.spec, args.naming)
    with open(args.naming, encoding="utf-8") as fh:
        naming = yaml.safe_load(fh)
    emitter = importlib.import_module(EMITTERS[args.lang])
    written = emitter.emit(api, naming, os.path.abspath(args.out))
    print(f"{args.lang}: {len(api.operations)} operations, {len(core.used_models(api))} models, {len(written)} files written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
