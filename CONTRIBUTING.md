# Contributing

Thanks for helping improve the TheRundown Python SDK.

## Where to report what

- A bug in this SDK, or a missing or wrong type: [open an issue](https://github.com/TheRundown/therundown-python/issues) with the SDK version, your Python version and a short script that shows the problem.
- A question about the API, your plan or your account: support@therundown.io.
- A security problem: email support@therundown.io. Please do not open a public issue for it.

Never put an API key in an issue, a pull request, a test or a log. If a key was exposed, rotate it in your [dashboard](https://therundown.io/api).

## Setup

You need Python 3.10 or later for the development tools. The package itself runs on Python 3.9 and later, and `pip install -e ".[test]"` is enough to run the tests there.

```sh
git clone https://github.com/TheRundown/therundown-python.git
cd therundown-python
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

## Everyday commands

```sh
pytest                     # unit tests (no network)
mypy                       # strict type check of the package
ruff check .               # lint
ruff format .              # format
```

The unit tests use fixtures, a fake HTTP transport and local WebSocket servers. They never call the API and need no key.

### Integration tests

The integration tests call the live API and need a key:

```sh
THERUNDOWN_API_KEY=... pytest -m integration
THERUNDOWN_API_KEY=... python scripts/run_readme_examples.py   # type-checks and runs every README example
```

They read data and use a small number of data points. The stream tests need a plan with WebSocket access.

## Project layout

| Path | What it holds |
| --- | --- |
| `src/therundown/_client.py`, `_base_client.py` | The sync and async clients: requests, retries, errors. Written by hand. |
| `src/therundown/stream/` | The WebSocket streams. Written by hand, apart from `payloads.py`. |
| `src/therundown/models.py`, `types.py`, `resources/`, `stream/payloads.py` | Generated from the OpenAPI description. Do not edit by hand. |
| `codegen/` | The generator: the pinned OpenAPI description (`codegen/spec/openapi.yaml`), naming rules and emitters. See `codegen/README.md`. |
| `tests/` | Unit tests. `tests/fixtures/` and `tests/operations.json` are generated. |

## Changing generated code

Models, parameter types and resource methods come from `codegen/spec/openapi.yaml`. To change them, change the generator or its inputs in `codegen/`, then run:

```sh
scripts/generate.sh
pytest
```

When the API returns a field the OpenAPI description lacks, add it to `codegen/patches.yaml` with a note on how it was confirmed. The generator fails when a patch is no longer needed, so patches do not go stale.

## Pull requests

- Keep each pull request to one change, with tests that fail without it.
- Run `pytest`, `mypy`, `ruff check .` and `ruff format .` before you push.
- Add a line to `CHANGELOG.md` under an `Unreleased` heading for anything a user would notice.
- Response fields stay optional and unknown fields stay allowed, so an API addition never breaks an existing integration.
- The package supports Python 3.9, so keep new syntax and typing features within what 3.9 runs.

## Releases

Between releases, `master` carries a development version such as `1.0.2.dev1`. It sorts above the last release and below the next one, whatever that will be called, so `pip install` from a commit replaces an older copy; with an equal version pip keeps the copy it has and reports no error. Raise the number after `dev` in every change whose commit is given to users, for example in the docs. The `Publish` workflow refuses a development version.

Maintainers release by updating the version in `src/therundown/_version.py` and `CHANGELOG.md`, tagging `vX.Y.Z` and publishing a GitHub release. The `Publish` workflow builds and tests the package and publishes it to PyPI through trusted publishing, so no token is stored in the repository.
