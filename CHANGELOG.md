# Changelog

All notable changes to this package are recorded in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the package follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 2.0.0 - 2026-12-24

The number is 2 because some model classes are gone. Methods and parameters of 1.0 work as before. If you use a `plays` subscription on the multiplexed stream, please upgrade: 1.0 can ask for a failed replay again and again, without end (see Fixed).

### Upgrade from 1.0

- Public odds, schedule and tournament events use the shared models. Every field is still there with the same name and type. If your code names one of the old classes, for example in a type hint, use the new one:

  | 1.0 | 2.0 |
  |---|---|
  | `PublicOddsScore`, `PublicTournamentScore`, `PublicScheduleEventScore`, `PublicScheduleFinalEventScore`, `PublicScheduleUpcomingEventScore` | `Score` |
  | `PublicOddsSchedule`, `PublicTournamentSchedule`, `PublicScheduleEventSchedule`, `PublicScheduleFinalEventSchedule`, `PublicScheduleUpcomingEventSchedule` | `Schedule` |
  | `PublicOddsTeam`, `PublicOddsNormalizedTeam`, `PublicTournamentTeam`, `PublicTournamentNormalizedTeam`, `PublicScheduleNormalizedTeam`, `PublicScheduleEventNormalizedTeam` | `TeamNormalized` |
  | `PublicOddsConference`, `PublicScheduleConference`, `PublicScheduleEventConference` | `Conference` |
  | `PublicOddsDivision`, `PublicScheduleDivision`, `PublicScheduleEventDivision` | `Division` |

- `meta` of `client.markets.history` has no `market_id`. The API never sent it.
- A `resync_hint` from a stream is a `ResyncHintFrame` or a `ResyncHintMessage`, no longer an `UnknownFrame`. If your code looks for it among the unknown frames, check for the new types. Otherwise it misses the hint without an error.
- Fields that the models know now are no longer in `model_extra`: `timestamp_ms` in the `meta` of a stream message, `has_more` of `DeltaMeta`, `has_more` and `next_cursor` in the `meta` of a price history, `meta` of the V1 line histories, and `book_count` of `AvailableMarket`. Read them as attributes, such as `message.meta.timestamp_ms`. That works in both versions.

### Added

- `on_resume_failed` and `ResumeFailure`: the multiplexed stream tells you when it gave up on replaying the plays a `plays` subscription missed, with the subscription's id and the positions the replay started from. It is called once the subscription is live again, so a catch-up from REST can start then.
- `resync_hint` is now typed: `ResyncHintFrame` on the multiplexed stream and `ResyncHintMessage` on the markets stream. Before, it arrived as `UnknownFrame`.
- `client.markets.history_all` reads an event's whole price history page by page, and `client.markets.history` takes a `cursor`.
- `client.odds.dislocations`, `client.odds.dislocations_for_event` and `client.odds.dislocations_by_date` for price differences between sportsbooks and exchanges, and `client.odds.sample` for the free sample.
- `client.v1.lines.moneyline`, `spread` and `total` read a line's history page by page: they take `limit` and `cursor`, and the responses have `meta`. While `meta.has_more` is true, call again with `cursor` set to `meta.next_cursor`.
- `AvailableMarket` has `book_count`: with `include_counts`, the number of sportsbooks that price the market, from `client.markets.available` and `available_by_date`.
- `DeltaMeta` has `has_more`: while it is true on `client.events.delta`, `client.v1.events.delta` or `client.v1.events.delta_v2`, more changes are waiting. Send the next request right away.
- `meta` of a stream message has `timestamp_ms`: when the server published it, in Unix milliseconds. Compare it with your clock to see whether your program keeps up. Before, only `model_extra` had it.

### Changed

- The docs of `last_delta_id` and of `delta_last_id` on deltas and snapshots no longer suggest resuming `markets.delta()` from a socket cursor. Keep your own checkpoint, as in [Catch up on every change](https://docs.therundown.io/api-reference/v2/websocket#catch-up-on-every-change).
- The descriptions of `offset` say which way it counts: minutes behind UTC, so 300 for US Eastern standard time.
- About 450 descriptions of fields and parameters changed. They are the published ones at docs `b64f1aa`. Among them: `line_scope=main` has spreads and totals only for games from September 8, 2026 on, responses that use no data points have no `X-Datapoints` header, a V1 line history page can hold fewer rows than the limit and still have more, and `moneyline` and `spread` of a V1 line can be `None` in college basketball games at a neutral site. The texts of `side_a_dislocation_bps` and `side_b_dislocation_bps` on a consensus exchange were the wrong way round: the fields are the fair probability minus the probability of the exchange's price, so above zero the exchange pays more than the fair price. The text of `client.markets.delta` now says to read on while `meta.has_more` is true, even after an empty answer.

### Fixed

- When the server cannot replay the plays a `plays` subscription missed, it closes the stream with `resume_failed:reconnect_and_retry`. The stream asked for the same replay on every reconnect, without end, and each time it sent the other subscriptions again, whose snapshots cost their data points again. It now gives up when two connections in a row end before the subscription's `resume_complete` with no replayed play, whatever the close reason, because that reason does not always arrive; closes the server plans do not count. It then subscribes again without `resume`, with the events in `event_ids`, and calls `on_resume_failed`.
- A `plays` subscription made with `resume` asked again for the positions you passed after a reconnect until it had a play of every event, so plays came again, and a replay cut short after some of its plays could repeat without end. It now resumes from the later of your position and the last play delivered, event by event.
- A response header with a non-ASCII character no longer ends a stream whose connection was refused, and with `auth="query"` it no longer replaces the API's error with a `UnicodeEncodeError`.
- The message of an internal stream error no longer shows the API key.
- A stream keeps reconnecting however long an outage lasts. Before, it stopped with an internal error after 1,024 attempts in a row: about eight and a half hours with the default waits, or about 17 minutes with a `max_delay` of one second.
- A subscribe that the server answers with `unsubscribed` fails at once. Before, it failed after 30 seconds.
- The stream samples and the polling sample in the README and in the docstrings print `closed` for a line with `closed_at`. A closed line keeps its last price, and the samples printed it as if the line were open. If you copied one, check `closed_at` before you use `price`.
- `client.markets.history_all`, `client.futures.list_all` and `client.promotions.list_all` read on after an empty page that gives a next cursor. The API can leave a page of an event's price history empty while older rows follow, when your key may see none of that page's rows. The loop ended there and left the older rows out, without an error. It now ends when a page gives no next cursor, or a cursor it already used. The cursor you start from counts as used: before, a page that gave it back was read a second time.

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
