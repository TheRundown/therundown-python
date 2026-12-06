#!/bin/sh
# Regenerates the models, parameter types, resources and test data from the OpenAPI file.
set -e
cd "$(dirname "$0")/.."
python codegen/generate.py --lang python --out .
ruff check --quiet --fix --select I,F401 src/therundown
ruff format --quiet src/therundown
