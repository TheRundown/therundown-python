#!/usr/bin/env python3
"""Generate SDK source from the OpenAPI file.

    python3 codegen/generate.py --lang python --out .

Reads codegen/spec/openapi.yaml and codegen/naming.yaml (override with --spec and --naming).
Requires PyYAML. Run the language's formatter afterwards.
"""

from __future__ import annotations

import argparse
import os

import core
import emit_py

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", required=True, choices=["python"])
    parser.add_argument("--out", required=True, help="repository root to write into")
    parser.add_argument("--spec", default=os.path.join(HERE, "spec", "openapi.yaml"))
    parser.add_argument("--naming", default=os.path.join(HERE, "naming.yaml"))
    args = parser.parse_args()

    api = core.load(args.spec, args.naming)
    written = emit_py.emit(api, os.path.abspath(args.out))
    print(f"{args.lang}: {len(api.operations)} operations, {len(api.rest_models)} models, {len(written)} files written")


if __name__ == "__main__":
    main()
