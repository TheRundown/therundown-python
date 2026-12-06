# Changelog

All notable changes to this package are recorded in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the package follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 1.0.1 - 2026-12-06

The README shows the PyPI install command and the PyPI badges. The code is the same as 1.0.0.

## 1.0.0 - 2026-12-06

First release of the `therundown` package. It replaces the unpublished `rundown` package that this repository held before. The README has a migration section, and the earlier code stays available at the `legacy-rundown` tag.

### Added

- `TheRundown` (sync) and `AsyncTheRundown` (async) clients with a typed method for every REST endpoint of the API: V2 (`sports`, `events`, `markets`, `odds`, `futures`, `teams`, `players`, `stats`, `promotions`, `reference`, `public`) and legacy V1 (`client.v1`).
- Typed parameters and pydantic models for every response, generated from the API's OpenAPI description and checked against live responses. Unknown fields are kept.
- `..._all` methods that page through cursor endpoints as iterators.
- API key from the `api_key` argument or the `THERUNDOWN_API_KEY` environment variable, sent in the `X-TheRundown-Key` header or, with `auth="query"`, as the `key` query parameter. The key is removed from error messages and URLs.
- Retries with exponential backoff and jitter for connection errors, timeouts, 408, 429 and 5xx responses, honoring `Retry-After`. Configurable for the client and for one call.
- Timeouts for the client and for one call.
- Typed errors: `APIError` with `status`, `code`, `message`, `request_id`, `headers` and `body`, and the subclasses `BadRequestError`, `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `RateLimitError` and `ServerError`; plus `APIConnectionError`, `APITimeoutError`, `MissingAPIKeyError` and `InvalidArgumentError`.
- Usage and rate-limit headers on every response (`response.datapoints`, `response.datapoints_remaining`, `response.rate_limit`, `response.tier` and more).
- WebSocket streams, sync and async: `client.stream.markets()`, `client.stream.multiplexed()` and `client.stream.v1()`, with typed messages, heartbeat monitoring, automatic reconnect with backoff, resubscribe after reconnect, play-by-play resume, gap detection and a clean close.
- Type information for type checkers (`py.typed`). Python 3.9 and later.

### Removed

- The `rundown` package (`rundown.TheRundownClient` and the V1 `rundown.rundown.Rundown` client). See "Migrating from the earlier code in this repository" in the README.
