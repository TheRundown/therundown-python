# Code generator

The models, parameter types, resource methods and test fixtures of this SDK are generated from
the API's OpenAPI description. The transport, retries, errors, pagination and WebSocket streams
are written by hand.

| File | What it is |
| --- | --- |
| `spec/openapi.yaml` | The pinned OpenAPI description the SDK was generated from. |
| `patches.yaml` | What the API really sends that the OpenAPI description lacks, in the same format. |
| `streaming.yaml` | The payloads of WebSocket messages, which the OpenAPI description does not cover. |
| `naming.yaml` | Resource and method names, model names, and which parameters are lists, flags or dates. |
| `core.py` | Reads the files above into one description of the API. |
| `testdata.py` | Builds the test fixtures and the sample calls. |
| `emit_*.py` | Writes the source files for this SDK's language. |
| `generate.py` | Runs it all. The contributing guide has the command that also runs the formatter. |

The SDKs for Python, TypeScript, Go and Rust share every file except `emit_*.py` and the one
import in `generate.py`. Change them in all four.

## Rules the generator follows

- Every response field is optional, because the API leaves out fields that have no value.
- An unknown response field is never an error, so an API addition never breaks an existing
  integration. It is kept on the model where the language allows that, and in the raw response
  otherwise.
- Request fields are required when the API requires them.
- Prices are a number or a string, depending on the odds format asked for.
- Enumerations stay open: a value the SDK has not seen is still accepted.
- Timestamps stay strings, exactly as the API sends them.
- What the generator cannot handle stops it, with a message that says where: a new operation
  without a name, for example, or two different objects that would get the same name.
- Field and parameter names that clash, such as `event_id` and `eventId`, are left to the
  formatter, the compiler or the type checker to report.
