# TheRundown Python SDK

[![PyPI version](https://img.shields.io/pypi/v/therundown.svg)](https://pypi.org/project/therundown/)
[![CI](https://github.com/TheRundown/therundown-python/actions/workflows/ci.yml/badge.svg)](https://github.com/TheRundown/therundown-python/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/pypi/pyversions/therundown.svg)](https://pypi.org/project/therundown/)
[![Typed](https://img.shields.io/badge/typing-typed-blue.svg)](https://peps.python.org/pep-0561/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

The official Python SDK for [TheRundown](https://therundown.io) sports data API: real-time odds from 30+ books, scores, schedules, player props, futures and live WebSocket streams.

- Every REST endpoint of the API, V2 and legacy V1, with typed parameters and typed responses
- A sync client and an async client with the same methods
- Live WebSocket streams with typed messages, automatic reconnect and resubscribe
- Retries with exponential backoff and jitter, timeouts, and typed errors
- Usage and rate-limit headers on every response
- Fully type annotated (`py.typed`), Python 3.9 and later

Full API documentation: [docs.therundown.io](https://docs.therundown.io)

## Install

```sh
pip install therundown
```

## Quickstart

1. Get an API key at [therundown.io/api](https://therundown.io/api).
2. Put it in the `THERUNDOWN_API_KEY` environment variable.
3. Make your first call:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown

client = TheRundown()  # reads THERUNDOWN_API_KEY

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

# Today's NBA games with moneyline, spread and total main lines from two sportsbooks.
result = client.events.list(
    4, today, offset=OFFSET, market_ids=[1, 2, 3], affiliate_ids=[19, 23], main_line=True
)

for event in result.data.events or []:
    away = next((team.name for team in event.teams or [] if team.is_away), None)
    home = next((team.name for team in event.teams or [] if team.is_home), None)
    print(f"{away} at {home}, {event.event_date}")

    for market in event.markets or []:
        for participant in market.participants or []:
            for line in participant.lines or []:
                selection = " ".join(part for part in (participant.name, line.value) if part)
                for affiliate_id, price in (line.prices or {}).items():
                    print(f"  {market.name} | {selection} | book {affiliate_id}: {price.price}")

print(f"Data points used by this call: {result.response.datapoints}")
```

`offset` is in minutes behind UTC. With 300 the day starts at 05:00 UTC, which is midnight Eastern standard time. Without it the day starts at midnight UTC, and an evening game in the United States is usually on the next date. Take the date with the same minutes subtracted, as above.

Sport IDs, sportsbook (affiliate) IDs and market IDs are listed in the [reference tables](https://docs.therundown.io/reference/sports), and the SDK can fetch them too: `client.sports.list()`, `client.reference.affiliates()` and `client.markets.list()`.

## Async

`AsyncTheRundown` has the same resources and methods. Every call is awaited:

```python
import asyncio
from datetime import datetime, timedelta, timezone

from therundown import AsyncTheRundown


OFFSET = 300  # minutes behind UTC: US Eastern standard time


async def main() -> None:
    today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()
    async with AsyncTheRundown() as client:
        nba, nfl = await asyncio.gather(
            client.events.list(4, today, offset=OFFSET, market_ids=[1], main_line=True),
            client.events.list(2, today, offset=OFFSET, market_ids=[1], main_line=True),
        )
        print(len(nba.data.events or []), "NBA events,", len(nfl.data.events or []), "NFL events")


asyncio.run(main())
```

## Authentication

The client reads the key from the `api_key` argument or, when that is left out, from the `THERUNDOWN_API_KEY` environment variable.

```python
import os

from therundown import TheRundown

client = TheRundown(os.environ["MY_RUNDOWN_KEY"])
print(client.has_api_key)  # True or False; the key itself is never exposed
print(client)  # the key is not part of the repr
```

By default the key travels in the `X-TheRundown-Key` request header. The API also accepts it as a `key` query parameter, which you can select with `auth="query"`:

```python
from therundown import TheRundown

client = TheRundown(auth="query")
print(len(client.sports.list().data.sports or []), "sports")
```

Keep the key on your server. Do not ship it in client-side code, and do not commit it. The SDK never logs the key and removes it from error messages and URLs. A few endpoints, such as `client.sports.list()` and the `client.public` resource, need no key at all.

## Responses

Every call returns an `APIResult` with two attributes. `data` is the typed response body, a [pydantic](https://docs.pydantic.dev) model. `response` describes the HTTP response, including the usage figures the API sends in headers:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown

client = TheRundown()

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

result = client.events.list(4, today, offset=OFFSET, market_ids=[1], main_line=True)

print(len(result.data.events or []), "events")
print(result.response.status)  # 200
print(result.response.request_id)  # an id to quote to support
print(result.response.tier)  # your plan
print(result.response.datapoints)  # data points this call used
usage = result.response
print(
    usage.datapoints_remaining, "of", usage.datapoints_limit, "left this", usage.datapoints_period
)
print(result.response.rate_limit)  # requests per second for your key
print(result.response.headers["content-type"])  # every header is available

as_dict = result.data.model_dump(by_alias=True, exclude_unset=True)  # back to a plain dict
print(list(as_dict))
```

Response fields are optional in the types because the API leaves out fields that have no value. Fields the SDK does not know yet are kept on the model, so an API addition never breaks your code. Prices are numbers or strings: the `odds_format` parameter decides which.

## +EV (positive expected value)

Compare a prematch price with fair odds estimated from independent sportsbooks. These calls require an Ultra plan or higher.

- Use `client.odds.dislocations` for an event ID in the query.
- Use `client.odds.dislocations_for_event` for an event ID in the path.
- Use `client.odds.dislocations_by_date` to scan a sport on one date.

The API returns the estimated percentage return in `ev_pct` and the difference between fair and implied probability in `dislocation_bps` (basis points). The method names and the `dislocations` response field stay the same.

## Pagination

Endpoints that page have an `..._all` method that returns an iterator and fetches pages as you go:

```python
from therundown import TheRundown

client = TheRundown()

# Every NFL futures competition, fetched 25 at a time.
for competition in client.futures.list_all(2, limit=25):
    print(competition.event_id, competition.event_date, len(competition.markets or []), "markets")
```

Price history (`client.markets.history_all`), promotions and the V1 schedule work the same way. With the async client, use `async for`. The plain method (`client.futures.list`) returns one page and its cursor if you would sooner page by hand.

## Polling for changes

Load prices once, then ask only for what changed since. The first call hands you a cursor and each later call hands you the next one:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown

client = TheRundown()

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

# Load today's NBA moneylines, spreads and totals once, and keep the cursor that comes with them.
snapshot = client.events.list(4, today, offset=OFFSET, market_ids=[1, 2, 3])
meta = snapshot.data.meta
if meta is None or meta.delta_last_id is None:
    raise SystemExit("this response has no cursor")

# Later: what changed since the snapshot. This call takes market IDs as written, so 41, 42 and
# 43 add the live versions of the three markets.
changes = client.markets.delta(
    last_id=meta.delta_last_id,
    sport_id=4,
    market_ids=[1, 2, 3, 41, 42, 43],
    affiliate_visibility_token=meta.affiliate_visibility_token,
)
for change in (changes.data.deltas or [])[:10]:
    # a closed line keeps its last price
    price = "closed" if change.closed_at else change.price
    print(change.participant_name, change.line, change.previous_price, "->", price)

if changes.data.meta is not None:
    print("more waiting:", changes.data.meta.has_more)
```

A row with `closed_at` reports a line that closed. It still carries the last price.

For the next call pass the `delta_last_id` and the `affiliate_visibility_token` from `changes.data.meta`. While `has_more` is true, more rows are waiting. If `reset_required` is true, load a fresh snapshot and start from its cursor. Start polling from a snapshot only when `snapshot.response.data_delay_seconds` is 0. To have changes pushed to you instead, use the [WebSocket streams](#websocket-streams).

## Errors

Every error the SDK raises extends `TheRundownError`. An error status from the API raises an `APIError` subclass that carries the status, the API's message and code, the response headers and a request id:

| Class | When |
| --- | --- |
| `BadRequestError` | 400: a parameter is invalid |
| `AuthenticationError` | 401: the key is missing or not valid |
| `PermissionDeniedError` | 403: the plan does not include the request |
| `NotFoundError` | 404: no such resource |
| `RateLimitError` | 429: a rate limit or data point limit was reached |
| `ServerError` | 500 and above |
| `APIConnectionError` | no response arrived (network, DNS, TLS) |
| `APITimeoutError` | the request timed out |
| `MissingAPIKeyError` | the call needs a key and the client has none |
| `InvalidArgumentError` | an argument failed validation before any request |

```python
from therundown import APIError, AuthenticationError, RateLimitError, TheRundown

client = TheRundown()

try:
    client.events.get("not-a-real-event-id")
except AuthenticationError:
    print("Check the API key")
except RateLimitError as error:
    print(f"Limit reached ({error.limit_type}); retry after {error.retry_after} s")
except APIError as error:
    # An unknown event id answers 400 with a message that says so.
    print(error.status, error.message, error.request_id)
```

`PermissionDeniedError` also tells you what would unlock the request: `feature`, `required_tier` and `upgrade_url`.

## Retries and timeouts

The client retries a failed call up to 2 times, with exponential backoff and jitter. It retries connection errors, timeouts, 408, 500, 502, 503, 504 and rate-limit 429 responses, and it honors `Retry-After`. It does not retry other 4xx responses or a 429 that reports a daily or monthly data point limit.

Each attempt times out after 30 seconds. Both settings can be changed for the client or for one call:

```python
from therundown import RetryOptions, TheRundown

client = TheRundown(
    max_retries=4,
    timeout=10.0,
    retry=RetryOptions(initial_delay=0.25, max_delay=4.0),
)

# For one call:
result = client.sports.dates(4, max_retries=0, timeout=5.0)
print(result.response.retries)  # how many retries this response took
```

To share connection settings such as proxies, pass your own `httpx.Client` (or `httpx.AsyncClient` for the async client) as `http_client`.

## WebSocket streams

Streams deliver price changes in real time, with sub-second odds updates. WebSocket access needs an Ultra plan or higher; see [plans](https://therundown.io/pricing/api).

Open a stream in a `with` block and read it with `for`. The SDK keeps it connected: it watches for heartbeats, reconnects with backoff after a dropped connection and subscribes again. Leaving the `with` block closes the connection.

### Markets stream

One message per price change, filtered by sport, event, market and sportsbook:

```python
from therundown import TheRundown

client = TheRundown()

with client.stream.markets(sport_ids=[2, 4], market_ids=[1, 2, 3], main_line=True) as stream:
    count = 0
    for message in stream:
        if message.type == "market_price":
            update = message.data
            # a closed line keeps its last price
            price = "closed" if update.closed_at else update.price
            print(update.event_id, update.market_id, update.affiliate_id, update.line, price)
            count += 1
            if count == 10:
                break
```

A closed line keeps its last price, so check `closed_at` first.

When the server may have missed some price updates, this stream delivers a `resync_hint` message (`ResyncHintMessage`) and stays open. Load the current prices over REST. To get every change you missed, read `client.markets.delta()` from your checkpoint (see [Catch up on every change](#catch-up-on-every-change)). This stream carries no cursor, so start your checkpoint from a REST events snapshot.

### Multiplexed stream

One connection that carries several subscriptions: `markets`, `scores`, `plays`, `stats`, `live` and `futures`. Ask for a snapshot to receive the current state first, then live updates:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown
from therundown.stream import EventsSnapshotFrame, MarketPriceDelta, ScoreDelta

client = TheRundown()

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

with client.stream.multiplexed() as stream:
    stream.subscribe("scores", sport_ids=[4], date=today, offset=OFFSET, snapshot=True)
    stream.subscribe("markets", sport_ids=[4], market_ids=[1, 2, 3], main_line=True)

    updates = 0
    for frame in stream:
        if isinstance(frame, EventsSnapshotFrame):
            print("snapshot:", len(frame.data.events or []), "events")
        elif isinstance(frame, ScoreDelta):
            score = frame.data.data
            print("score:", score.event_id, score.score_away, score.score_home, score.display_clock)
        elif isinstance(frame, MarketPriceDelta):
            update = frame.data.data
            # a closed line keeps its last price
            price = "closed" if update.closed_at else update.price
            print("price:", update.event_id, update.market_id, update.line, price)
            updates += 1
            if updates == 10:
                break
```

`subscribe()` returns when the server accepts the subscription and raises a `StreamActionError` when it refuses, for example because the plan allows no more subscriptions. The returned handle can `unsubscribe()`, ask for a fresh `snapshot()` or `resync()` after a gap.

### Async streams

The async client has the same streams. Use `async with` and `async for`:

```python
import asyncio

from therundown import AsyncTheRundown


async def main() -> None:
    async with AsyncTheRundown() as client:
        async with client.stream.markets(sport_ids=[4], market_ids=[1], main_line=True) as stream:
            count = 0
            async for message in stream:
                if message.type == "market_price":
                    update = message.data
                    # a closed line keeps its last price
                    price = "closed" if update.closed_at else update.price
                    print(update.event_id, update.affiliate_id, price)
                    count += 1
                    if count == 5:
                        break


asyncio.run(main())
```

Good to know:

- **Reconnects.** After a reconnect the stream sends every subscription again. A `plays` subscription resumes from the last play it delivered for each of its events (`event_ids`, or the events of the `resume` you passed). The server sends the plays above that position in their current form; corrections made while you were away are not sent. When the server cannot replay them, it closes the stream with `resume_failed:reconnect_and_retry`, but that reason does not always reach the client. So when two connections in a row end before the subscription's `resume_complete` with no replayed play, except closes the server plans (`server_draining`, `server_shutdown`, `…:reconnect_normally`), the stream subscribes it again without `resume`, with its events in `event_ids`. Once that subscription's `subscribed` arrives, it calls `on_resume_failed` with its `id` and `cursors`: read the plays you missed then, as [When a plays resume fails](https://docs.therundown.io/api-reference/v2/websocket#when-a-plays-resume-fails) describes. A resume needs a position for each event of the subscription, 256 events at most: the later of the one you passed in `resume` and the last play delivered. Until the stream has one for each (before every event has had a play, after a give-up until each event has a new play, and always for a subscription by `sport_ids` only), a reconnect subscribes without `resume`. The plays missed during that disconnect are then not sent, and nothing reports it: read them from REST after such a reconnect. For prices, read `client.markets.delta()` from your checkpoint (see [Catch up on every change](#catch-up-on-every-change)).
- **Missed updates.** When the server may have missed some price updates, a `markets` or `futures` subscription gets a `resync_hint` frame (`ResyncHintFrame`) with its `id`, and the connection stays open. Call `stream.resync(id)` for its current prices; if the server refuses with `resync_cooldown`, load them over REST. Either way you get the current prices, not the changes in between. To get those, read `client.markets.delta()` from your checkpoint. `on_gap` reports a skipped `sub_sequence`, which is a different signal.
- **When a stream ends.** The loop raises when the stream cannot go on: `AuthenticationError` or `PermissionDeniedError` for a refused key or plan, `RateLimitError` when the plan's connection limit is reached, and `StreamClosedError` when the server says not to reconnect.
- **Slow consumers.** Messages wait in a buffer while your loop is busy. If more than `max_buffered_messages` (65,536 by default) pile up, the loop raises a `StreamBufferOverflowError`. Until then, your prices are late without an error. To check, compare `message.meta.timestamp_ms`, the time the server published an update in Unix milliseconds, with your clock (`message.data.meta.timestamp_ms` on the multiplexed stream). See [Check That You Keep Up](https://docs.therundown.io/guides/websocket-streaming#check-that-you-keep-up).
- **Usage.** Pass `usage_frames=60` to receive a `usage` message with your data point totals every 60 seconds.
- **Closing.** Use the `with` block: it closes the connection when the block ends, however it ends. A stream read without `with` stays open until you call `stream.close()`.
- **Legacy V1.** `client.stream.v1()` opens the V1 stream for existing integrations.

#### Catch up on every change

A `resync_hint` carries no cursor. The `delta_last_id` on deltas, `resume_complete` and `server_draining` messages, and so `stream.last_delta_id`, is only a recent position in the feed, and it can be past changes you never received. So keep your own checkpoint, a cursor up to which you have applied every change:

- **To start:** the `meta.delta_last_id` of an events snapshot that reports `X-Data-Delay-Seconds: 0`, or on the multiplexed stream the `delta_last_id` of a `snapshot_complete` once you have applied the whole snapshot.
- **After that:** the `meta.delta_last_id` of the last `client.markets.delta()` page you have fully applied. Read on while `meta.has_more` is true, and save each page's changes and its cursor together (see [Polling for changes](#polling-for-changes)).

After a reconnect or a `resync_hint`, read `client.markets.delta()` from your checkpoint. Send the [visibility token](https://docs.therundown.io/guides/efficient-polling#send-the-visibility-token) of the snapshot you started from, as `affiliate_visibility_token`: on the multiplexed stream it is the `affiliate_visibility_token` in the snapshot's `data.meta`. The streams add in-play IDs to the `market_ids` you subscribe with (for example `41,42,43` to `1,2,3`) unless `include_live` is `False`, but `client.markets.delta()` filters `market_ids` literally. So list the [in-play IDs](https://docs.therundown.io/reference/markets) too, or the read leaves out in-play changes. It also takes at most one sport ID (`sport_id`) and one event ID (`event_id`). A page's cursor moves past rows that its filters leave out, so keep one checkpoint for each set of filters. Market-delta reads need a plan with zero data delay.

Live updates never move your checkpoint: only a delta page or a whole snapshot that you have applied does. Move it forward with regular delta reads, or the next catch-up has to read through every change since. Not every missed update gets its own hint, so if you need every change, also read from your checkpoint at a steady interval that fits your rate limit, not only when a hint arrives.

If a `resync_hint` arrives while you are already reading from your checkpoint, do not drop it: read on until `meta.has_more` is `false`, then read once more from the cursor of the last page you applied. Do this even if your prices already match, because matching prices do not show that you have every change. If a read fails, the catch-up is still due, so try again later from the same checkpoint.

If you need only the current prices, a fresh snapshot is enough: `resync()` or `snapshot()` on the multiplexed stream, or a REST snapshot. It does not include the changes in between. See [Catch up on every change](https://docs.therundown.io/api-reference/v2/websocket#catch-up-on-every-change) in the API docs.

The [WebSocket guide](https://docs.therundown.io/guides/websocket-streaming) and the [WebSocket reference](https://docs.therundown.io/api-reference/v2/websocket) describe the protocol, channels and per-plan limits.

## More examples

Best available moneyline price on the home team of an upcoming game, across sportsbooks:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown

client = TheRundown()

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

schedule = client.events.list(
    4, today, offset=OFFSET, market_ids=[1], main_line=True, event_status="STATUS_SCHEDULED"
)
events = schedule.data.events or []
home = next((team for team in events[0].teams or [] if team.is_home), None) if events else None
if events and events[0].event_id and home:
    # Without participant_id both teams are ranked together.
    best = client.odds.best_line_for_event(
        events[0].event_id, market_id=1, participant_id=home.team_id
    ).data
    if best.best:
        print("best on", home.name, best.best.price, "at", best.best.affiliate_name)
    for price in best.all or []:
        print(price.affiliate_name, price.price, price.updated_at)
```

Price history for an event:

```python
from datetime import datetime, timedelta, timezone

from therundown import TheRundown

client = TheRundown()

OFFSET = 300  # minutes behind UTC: US Eastern standard time
today = (datetime.now(timezone.utc) - timedelta(minutes=OFFSET)).date()

schedule = client.events.list(4, today, offset=OFFSET, market_ids=[1], main_line=True)
events = schedule.data.events or []
if events and events[0].event_id:
    history = client.markets.history(
        events[0].event_id, market_ids=[1], affiliate_ids=[19], limit=20
    ).data
    for change in history.history or []:
        print(change.updated_at, change.line, change.price)
```

Anything the SDK has no method for yet can go through `client.request()`, which applies the same auth, retries and errors:

```python
from therundown import TheRundown

client = TheRundown()
result = client.request("GET", "/api/v2/sports", keyless=True)
print(len(result.data["sports"]), "sports")
```

## Migrating from the earlier code in this repository

Before version 1.0.0 this repository held an unpublished `rundown` package. It was never on PyPI, and the `rundown` project there is unrelated. Version 1.0.0 replaces it with the `therundown` package described above. If you installed the old code from GitHub, it stays available at the `legacy-rundown` tag:

```sh
pip install "git+https://github.com/TheRundown/therundown-python@legacy-rundown"
```

Use Python 3.9 for the old code. On Python 3.12 its pinned PyYAML 5.4 fails to build.

To move to the new package, change the import and the calls:

| Earlier code | Version 1.0.0 |
| --- | --- |
| `from rundown import TheRundownClient` | `from therundown import TheRundown` |
| `TheRundownClient(api_key, timeout=30.0)` | `TheRundown(api_key, timeout=30.0)` |
| `client.list_sports_dates(sport_ids=[1, 2])` | `client.sports.dates_for_sports(sport_ids=[1, 2]).data` |
| `client.get_events(1, "2026-10-03", market_ids=[1], main_line=True)` | `client.events.list(1, "2026-10-03", market_ids=[1], main_line=True).data` |
| `client.last_response` | `result.response` on the value each call returns |
| `requests.HTTPError` | `therundown.APIError` and its subclasses |
| `requests.Timeout`, `requests.ConnectionError` | `therundown.APITimeoutError`, `therundown.APIConnectionError` |

What changes in behavior:

- Calls return an `APIResult`. Its `data` is a typed model, not a dict. `result.data.model_dump(by_alias=True, exclude_unset=True)` gives the dict the earlier client returned.
- Failed calls are retried up to 2 times by default. Pass `max_retries=0` to turn that off.
- The HTTP library is `httpx`, not `requests`.

The older V1 client in `rundown.rundown` (`Rundown`) maps to the `client.v1` resources and their V2 successors:

| `Rundown` method | Version 1.0.0 |
| --- | --- |
| `sports()` | `client.sports.list()` |
| `dates(sport)` | `client.sports.dates(sport_id)` |
| `sportsbooks()` | `client.reference.affiliates()` |
| `teams(sport)` | `client.sports.teams(sport_id)` |
| `events(sport, date)` | `client.events.list(sport_id, date)`, or `client.v1.events.list(sport_id, date)` for the V1 shape |
| `opening_lines(sport, date)` | `client.events.openers(sport_id, date)` or `client.v1.events.openers(sport_id, date)` |
| `closing_lines(sport, date)` | `client.events.closing(sport_id, date)` or `client.v1.events.closing(sport_id, date)` |
| `events_delta(last_id)` | `client.events.delta(last_id=...)` or `client.v1.events.delta(last_id=...)` |
| `event(event_id)` | `client.events.get(event_id)` or `client.v1.events.get(event_id)` |
| `moneyline(line_id)`, `spread(line_id)`, `total(line_id)` | `client.v1.lines.moneyline(line_id)`, `client.v1.lines.spread(line_id)`, `client.v1.lines.total(line_id)` |
| `schedule(sport)` | `client.v1.sports.schedule(sport_id)` |

The V1 client's RapidAPI keys and its local YAML tables of sports and sportsbooks are gone: the client talks to `https://therundown.io` with a TheRundown API key, and `client.sports.list()` and `client.reference.affiliates()` return the current tables.

## Requirements

- Python 3.9 or later. The SDK is tested on Python 3.9 through 3.14.
- Dependencies: `httpx`, `pydantic` 2, `websockets`, `anyio` and `typing-extensions`.

## Links

- [API documentation](https://docs.therundown.io)
- [Quickstart](https://docs.therundown.io/quickstart)
- [API reference](https://docs.therundown.io/api-reference)
- [Plans and pricing](https://therundown.io/pricing/api)
- [API status](https://therundown.instatus.com)
- [Changelog](CHANGELOG.md) and [contributing guide](CONTRIBUTING.md)

Questions about the API or your account: support@therundown.io. Bugs in this SDK: [open an issue](https://github.com/TheRundown/therundown-python/issues).

## License

[MIT](LICENSE)
