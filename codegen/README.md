# Code generator

The models, parameter types, resource methods and test fixtures of this SDK are generated from
the API's OpenAPI description. The transport, retries, errors, pagination and WebSocket streams
are written by hand.

| File | What it is |
| --- | --- |
| `spec/openapi.yaml` | The pinned OpenAPI description the SDK was generated from. |
| `naming.yaml` | Resource and method names, model names, and which parameters are lists, flags or dates. |
| `streaming.yaml` | The payloads of WebSocket messages, which the OpenAPI description does not cover. |
| `patches.yaml` | Fields the API returns that the OpenAPI description lacks, each confirmed against live responses. |
| `core.py` | Reads the files above into one description of the API. |
| `testdata.py` | Builds the test fixtures and the table of sample calls. |
| `stream_frames.json` | Real WebSocket frames of every kind, captured from the live API and cut down, for the stream tests. |
| `emit_*.py` | Writes the source files for one language. |
| `generate.py` | The command that runs it all. |
| `inspect_api.py` | Prints operations and models, for looking things up. |

Run it from the repository root (Python 3.9 or later with PyYAML):

```sh
python3 codegen/generate.py --lang <language> --out .
```

Then run the repository's formatter. The repository's contributing guide has the exact command.

## Rules the generator follows

- Every response field is optional, because the API leaves out fields that have no value.
- Unknown response fields are kept, so an API addition never breaks an existing integration.
- Request fields are required when the API requires them.
- Prices are a number or a string, depending on the odds format asked for.
- Enumerations stay open: a value the SDK has not seen is still accepted.
- Timestamps stay strings, exactly as the API sends them.

## Patches

When a live response has a field that `spec/openapi.yaml` lacks, the field goes in `patches.yaml`
with a note on how it was confirmed. The generator stops with an error when the OpenAPI
description later includes a patched field, so a patch never outlives its reason.

A patch names a component schema, or an object nested inside one: `Component.field`,
`Component.list[]` and `Component.map{}` step down one level each. The `same_as` section is for
objects the API fills from the same type as another schema; each one gets the fields it lacks.
