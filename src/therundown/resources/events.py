# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Events with their markets and prices, opening and closing lines, play-by-play and event deltas."""

from __future__ import annotations

from typing import Mapping, Optional, Sequence, Union

from .. import _query as q
from .._query import DateInput, IdList, StringList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    BestLineResponse,
    DeltasResponse,
    EventsResponse,
    PlaysResponse,
)
from ..types import (
    EventInclude,
    LineScope,
    OddsFormat,
    ParticipantType,
    Period,
)

__all__ = ["Events", "AsyncEvents"]


class Events(SyncResource):
    """Events with their markets and prices, opening and closing lines, play-by-play and
    event deltas.

    Reach it as `client.events`.
    """

    def list(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        hide_no_markets: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        include: Optional[Union[EventInclude, Sequence[EventInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get events with markets for a sport and date.

        Returns events with full market/odds data for the specified sport and date. This
        is the primary endpoint for building odds screens. For several sports on one
        date, send one request to `GET /api/v2/sports/events/{date}` with `sport_ids`
        and `main_line=true` instead of one request per sport. Every plan limits the
        requests per second, and a Free key can send one.

        `GET /api/v2/sports/{sportID}/events/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Only return open main lines (primary odds, not alternates). Use
                the price history to see which line was the main line at an earlier
                time. A live moneyline with only one side on offer is not a main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            hide_no_markets: Set to `true`, in lower case, to leave out games for which
                the answer has no market. Other values are ignored. Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            include: Accepted for compatibility, but has no effect here. V2 always
                returns the teams. For other periods, send their market IDs in
                `market_ids`, for example `4,5,6` for the first half (Starter and
                above).
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/events/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("hide_no_markets", q.boolean(hide_no_markets)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("include", q.repeat(include)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def list_by_date(
        self,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        sport_ids: Optional[IdList] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        hide_no_markets: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        include: Optional[Union[EventInclude, Sequence[EventInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get event snapshots across sports for a date.

        Returns the events of several sports for one date, with teams, scores, and
        prices. Name the sports, markets and books you need with sport_ids, market_ids
        and affiliate_ids: without these filters a busy day can return several megabytes
        and take more than 10 seconds. Set main_line=true unless you need alternate
        lines, which can be most of the data points. For a finished day, set
        line_scope=main and include_live=false instead, because main_line=true leaves
        out closed prices.

        `GET /api/v2/sports/events/{date}`

        Args:
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_ids: Sport IDs. Without it, you get every sport. `0`, a negative
                number, text, or an empty entry returns `400`. Futures are not in this
                list. For them, use the futures routes.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs, at most 12. Without it, you get `1,2,3`, and also
                `563` if the request includes a soccer league or the NHL. Markets
                outside your plan are left out. `include_live` decides whether in-play
                IDs are added.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Set to `true`, in lower case, to get only open main lines
                (primary odds, not alternates). `line_scope` then has no effect. Use the
                price history to see which line was the main line at an earlier time. A
                live moneyline with only one side on offer is not a main line. Default:
                false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            hide_no_markets: Set to `true`, in lower case, to leave out games for which
                the answer has no market. Other values are ignored. Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            include: Accepted for compatibility, but has no effect here. V2 always
                returns the teams. For other periods, send their market IDs in
                `market_ids`, for example `4,5,6` for the first half (Starter and
                above).
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/events/{}", q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("sport_ids", q.csv(sport_ids)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("hide_no_markets", q.boolean(hide_no_markets)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("include", q.repeat(include)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def get(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get a single event with markets.

        Returns one event with teams, score, and prices. `main_line=true` returns only
        main lines and leaves out closed prices. Call the API from your server, with
        your key in the `X-TheRundown-Key` header. The older `key` query parameter works
        too. Your plan decides which sportsbooks, markets, and periods you get, and how
        much the data is delayed. Each event costs two data points (three with
        `live_game_state`) and each price one. The `X-Datapoints` header has the total,
        `X-Datapoints-Breakdown` the parts.

        `GET /api/v2/events/{eventID}`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Only return open main lines (primary odds, not alternates). Use
                the price history to see which line was the main line at an earlier
                time. A live moneyline with only one side on offer is not a main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def openers(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get opening lines for a sport and date.

        Returns events with the earliest recorded price for each available line at each
        sportsbook. Opening snapshots are available whenever a price has been recorded,
        including before, during, or after an event. Call the API from your server, with
        your key in the `X-TheRundown-Key` header. The older `key` query parameter works
        too. You need the Starter plan or higher, and your plan decides how far back you
        can go. Each event costs two data points (three with `live_game_state`) and each
        price one.

        `GET /api/v2/sports/{sportID}/openers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the lines that are main lines now or were last, not the ones
                that a sportsbook opened with. If a spread opened at `-3.5` and moved to
                `-1.5`, you get the first price recorded for `-1.5`. For the opening
                spread and total, see [the
                guide](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
                Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/openers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def closing(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get closing lines for a sport and date.

        Returns events with the latest recorded price for each available line and
        sportsbook at or before each event's scheduled start time. Before an event
        starts, the prices can still change. Period markets use the event start time as
        their closing cutoff. Omit `hide_closed` or use `false` to include currently
        closed prices in completed-event snapshots. Events can be returned without
        prices when no recorded lines match the filters.

        `GET /api/v2/sports/{sportID}/closing/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the last main lines before the sportsbook closed the market,
                with their prices at the scheduled start. Spreads, totals and team
                totals of games before September 8, 2026 have no saved main line.
                Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/closing/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def openers_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get opening prices for an event.

        Returns the earliest recorded price for each available line at each sportsbook.
        Opening snapshots are available whenever a price has been recorded, including
        before, during, or after an event. The response always uses an `events` array,
        even for one event ID. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. You need
        the Starter plan or higher, and your plan decides how far back you can go.

        `GET /api/v2/events/{eventID}/openers`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the lines that are main lines now or were last, not the ones
                that a sportsbook opened with. If a spread opened at `-3.5` and moved to
                `-1.5`, you get the first price recorded for `-1.5`. For the opening
                spread and total, see [the
                guide](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/openers", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def closing_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get closing prices for an event.

        Returns the latest recorded price for each available line and sportsbook at or
        before the event's scheduled start time. Before the event starts, the prices can
        still change. Period markets use the event start time as their closing cutoff.
        The response always uses an `events` array, even for one event ID. Omit
        `hide_closed` or use `false` to include currently closed prices in
        completed-event snapshots. The event can be returned without prices when no
        recorded lines match the filters.

        `GET /api/v2/events/{eventID}/closing`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the last main lines before the sportsbook closed the market,
                with their prices at the scheduled start. Spreads, totals and team
                totals of games before September 8, 2026 have no saved main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/closing", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def best_line(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        period: Optional[Period] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestLineResponse]:
        """Get best available line for an event.

        Returns the best moneyline, spread, and total of one event among the sportsbooks
        and the period that you choose. The lines come in V1 format. For the spread and
        the total, it compares each sportsbook's main line, the number before the price;
        an alternate line counts only when its sportsbook has no open main line. During
        a game, that can happen for a few seconds, and the answer can then name a line
        far from the others. A market is left out when no selected sportsbook has an
        open line for it.

        `GET /api/v2/events/{eventID}/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period: The period to compare, for example `period_first_half`. An unknown
                name counts as `period_full_game`. For a game in progress, send a live
                period such as `period_live_full_game`. Don't send one for a game that
                has ended. Default: period_full_game.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/best-line", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("period", q.text(period)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=BestLineResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def plays(
        self,
        event_id: str,
        *,
        limit: Optional[int] = None,
        before_sequence: Optional[int] = None,
        after_sequence: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlaysResponse]:
        """Get play-by-play for an event.

        Returns the play-by-play timeline for a live or completed event: one entry per
        play with the description, period, game clock, running score and, once
        confirmed, the players involved. Live game state and play-by-play require an
        Ultra plan or higher; keys on lower tiers receive a `403`. The companion
        `live_game_state` snapshot (current inning/quarter, count, base runners,
        possession, and more) is embedded on live event payloads for entitled keys.

        `GET /api/v2/events/{eventID}/plays`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            limit: How many plays to return, 50 by default. You get the newest plays, or
                with `after_sequence` the first ones after that play, always in
                ascending order of `sequence`. A value above 500 counts as 500.
            before_sequence: Pagination cursor: returns plays with `sequence` lower than
                this value. Use the lowest `sequence` from the previous page to walk
                backwards through long games. Cannot be combined with `after_sequence`.
            after_sequence: Catch-up cursor: returns plays with `sequence` higher than
                this value, oldest first, up to `limit`. Pass the highest `sequence` you
                already have to fetch newer plays; if a page returns `limit` plays,
                repeat with the new highest `sequence`. Cannot be combined with
                `before_sequence` (HTTP 400). `0` or a non-numeric value is ignored, and
                you get the newest plays. It does not return corrections to plays you
                already have.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/plays", event_id),
            query=[
                ("limit", q.text(limit)),
                ("before_sequence", q.text(before_sequence)),
                ("after_sequence", q.text(after_sequence)),
            ],
            response_type=PlaysResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def delta(
        self,
        *,
        last_id: str,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DeltasResponse]:
        """Get event changes since a delta ID.

        Returns the changes since `last_id`, one entry per change. For odds, use it only
        without a data delay, as on Ultra and above. With a delay, [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        Each entry is an object with `meta` and `data`. `meta.type` names what changed:
        a line (`moneyline`, `spread` or `total`, with live and period variants such as
        `moneyline_live` or `spread_first_half`), a `score`, or an `event` (a game's
        start time or teams changed).

        `GET /api/v2/delta`

        Args:
            last_id: Your cursor, 36 characters long. With
                `00000000-0000-0000-0000-000000000000`, you get the current cursor and
                no changes. After that, always send the `meta.delta_last_id` of the last
                response.
            sport_id: Filter by sport ID.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            affiliate_visibility_token: The `meta.affiliate_visibility_token` from the
                response that gave you your starting cursor. Send it on every poll. It
                identifies the set of sportsbooks that were available at that time.
                Without it, the request still returns changes, but every response sets
                `meta.reset_required` to `true`. If the set has changed since, the API
                returns HTTP 409 with no changes.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=DeltasResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncEvents(AsyncResource):
    """Events with their markets and prices, opening and closing lines, play-by-play and
    event deltas.

    Reach it as `client.events` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        hide_no_markets: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        include: Optional[Union[EventInclude, Sequence[EventInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get events with markets for a sport and date.

        Returns events with full market/odds data for the specified sport and date. This
        is the primary endpoint for building odds screens. For several sports on one
        date, send one request to `GET /api/v2/sports/events/{date}` with `sport_ids`
        and `main_line=true` instead of one request per sport. Every plan limits the
        requests per second, and a Free key can send one.

        `GET /api/v2/sports/{sportID}/events/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Only return open main lines (primary odds, not alternates). Use
                the price history to see which line was the main line at an earlier
                time. A live moneyline with only one side on offer is not a main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            hide_no_markets: Set to `true`, in lower case, to leave out games for which
                the answer has no market. Other values are ignored. Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            include: Accepted for compatibility, but has no effect here. V2 always
                returns the teams. For other periods, send their market IDs in
                `market_ids`, for example `4,5,6` for the first half (Starter and
                above).
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/events/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("hide_no_markets", q.boolean(hide_no_markets)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("include", q.repeat(include)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def list_by_date(
        self,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        sport_ids: Optional[IdList] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        hide_no_markets: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        include: Optional[Union[EventInclude, Sequence[EventInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get event snapshots across sports for a date.

        Returns the events of several sports for one date, with teams, scores, and
        prices. Name the sports, markets and books you need with sport_ids, market_ids
        and affiliate_ids: without these filters a busy day can return several megabytes
        and take more than 10 seconds. Set main_line=true unless you need alternate
        lines, which can be most of the data points. For a finished day, set
        line_scope=main and include_live=false instead, because main_line=true leaves
        out closed prices.

        `GET /api/v2/sports/events/{date}`

        Args:
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_ids: Sport IDs. Without it, you get every sport. `0`, a negative
                number, text, or an empty entry returns `400`. Futures are not in this
                list. For them, use the futures routes.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs, at most 12. Without it, you get `1,2,3`, and also
                `563` if the request includes a soccer league or the NHL. Markets
                outside your plan are left out. `include_live` decides whether in-play
                IDs are added.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Set to `true`, in lower case, to get only open main lines
                (primary odds, not alternates). `line_scope` then has no effect. Use the
                price history to see which line was the main line at an earlier time. A
                live moneyline with only one side on offer is not a main line. Default:
                false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            hide_no_markets: Set to `true`, in lower case, to leave out games for which
                the answer has no market. Other values are ignored. Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            include: Accepted for compatibility, but has no effect here. V2 always
                returns the teams. For other periods, send their market IDs in
                `market_ids`, for example `4,5,6` for the first half (Starter and
                above).
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/events/{}", q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("sport_ids", q.csv(sport_ids)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("hide_no_markets", q.boolean(hide_no_markets)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("include", q.repeat(include)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def get(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get a single event with markets.

        Returns one event with teams, score, and prices. `main_line=true` returns only
        main lines and leaves out closed prices. Call the API from your server, with
        your key in the `X-TheRundown-Key` header. The older `key` query parameter works
        too. Your plan decides which sportsbooks, markets, and periods you get, and how
        much the data is delayed. Each event costs two data points (three with
        `live_game_state`) and each price one. The `X-Datapoints` header has the total,
        `X-Datapoints-Breakdown` the parts.

        `GET /api/v2/events/{eventID}`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Only return open main lines (primary odds, not alternates). Use
                the price history to see which line was the main line at an earlier
                time. A live moneyline with only one side on offer is not a main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            line_scope: all returns every line. main returns main lines, including
                closed main lines. main_line=true takes precedence and returns only open
                main lines. Spreads and totals of games before September 8, 2026, and
                moneylines of games before May 19, 2026, are not marked as main lines,
                so main leaves them out. Default: all.
            include_live: The API adds the in-play IDs of [some
                markets](https://docs.therundown.io/reference/markets#which-in-play-ids-are-added-for-you)
                to `market_ids`, for example `41,42,43` for `1,2,3`. It does not add
                them for quarters and most player props: request those yourself. Send
                `false`, in lower case, to turn this off. In-play IDs that you send
                yourself are kept. In-play prices need a plan with live odds. Default:
                true.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def openers(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get opening lines for a sport and date.

        Returns events with the earliest recorded price for each available line at each
        sportsbook. Opening snapshots are available whenever a price has been recorded,
        including before, during, or after an event. Call the API from your server, with
        your key in the `X-TheRundown-Key` header. The older `key` query parameter works
        too. You need the Starter plan or higher, and your plan decides how far back you
        can go. Each event costs two data points (three with `live_game_state`) and each
        price one.

        `GET /api/v2/sports/{sportID}/openers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the lines that are main lines now or were last, not the ones
                that a sportsbook opened with. If a spread opened at `-3.5` and moved to
                `-1.5`, you get the first price recorded for `-1.5`. For the opening
                spread and total, see [the
                guide](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
                Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/openers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def closing(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get closing lines for a sport and date.

        Returns events with the latest recorded price for each available line and
        sportsbook at or before each event's scheduled start time. Before an event
        starts, the prices can still change. Period markets use the event start time as
        their closing cutoff. Omit `hide_closed` or use `false` to include currently
        closed prices in completed-event snapshots. Events can be returned without
        prices when no recorded lines match the filters.

        `GET /api/v2/sports/{sportID}/closing/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the last main lines before the sportsbook closed the market,
                with their prices at the scheduled start. Spreads, totals and team
                totals of games before September 8, 2026 have no saved main line.
                Default: false.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/closing/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def openers_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get opening prices for an event.

        Returns the earliest recorded price for each available line at each sportsbook.
        Opening snapshots are available whenever a price has been recorded, including
        before, during, or after an event. The response always uses an `events` array,
        even for one event ID. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. You need
        the Starter plan or higher, and your plan decides how far back you can go.

        `GET /api/v2/events/{eventID}/openers`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the lines that are main lines now or were last, not the ones
                that a sportsbook opened with. If a spread opened at `-3.5` and moved to
                `-1.5`, you get the first price recorded for `-1.5`. For the opening
                spread and total, see [the
                guide](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/openers", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def closing_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[EventsResponse]:
        """Get closing prices for an event.

        Returns the latest recorded price for each available line and sportsbook at or
        before the event's scheduled start time. Before the event starts, the prices can
        still change. Period markets use the event start time as their closing cutoff.
        The response always uses an `events` array, even for one event ID. Omit
        `hide_closed` or use `false` to include currently closed prices in
        completed-event snapshots. The event can be returned without prices when no
        recorded lines match the filters.

        `GET /api/v2/events/{eventID}/closing`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs. Defaults to `1,2,3` (Moneyline, Spread, Total); for
                soccer leagues and NHL the default is `1,2,3,563`. The soccer 3-way
                moneyline (home/draw/away) is served on market 1 as three participants;
                market 563 carries the NHL 60-minute regulation-time line. Limit: 12
                market IDs per request.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            main_line: Select main lines (primary odds, not alternates). On this route,
                they are the last main lines before the sportsbook closed the market,
                with their prices at the scheduled start. Spreads, totals and team
                totals of games before September 8, 2026 have no saved main line.
                Default: false.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too. A
                game stays in the answer even when none of its prices is left, for
                example after it has finished. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/closing", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def best_line(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        period: Optional[Period] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestLineResponse]:
        """Get best available line for an event.

        Returns the best moneyline, spread, and total of one event among the sportsbooks
        and the period that you choose. The lines come in V1 format. For the spread and
        the total, it compares each sportsbook's main line, the number before the price;
        an alternate line counts only when its sportsbook has no open main line. During
        a game, that can happen for a few seconds, and the answer can then name a line
        far from the others. A market is left out when no selected sportsbook has an
        open line for it.

        `GET /api/v2/events/{eventID}/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period: The period to compare, for example `period_first_half`. An unknown
                name counts as `period_full_game`. For a game in progress, send a live
                period such as `period_live_full_game`. Don't send one for a game that
                has ended. Default: period_full_game.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/best-line", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("period", q.text(period)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=BestLineResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def plays(
        self,
        event_id: str,
        *,
        limit: Optional[int] = None,
        before_sequence: Optional[int] = None,
        after_sequence: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlaysResponse]:
        """Get play-by-play for an event.

        Returns the play-by-play timeline for a live or completed event: one entry per
        play with the description, period, game clock, running score and, once
        confirmed, the players involved. Live game state and play-by-play require an
        Ultra plan or higher; keys on lower tiers receive a `403`. The companion
        `live_game_state` snapshot (current inning/quarter, count, base runners,
        possession, and more) is embedded on live event payloads for entitled keys.

        `GET /api/v2/events/{eventID}/plays`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            limit: How many plays to return, 50 by default. You get the newest plays, or
                with `after_sequence` the first ones after that play, always in
                ascending order of `sequence`. A value above 500 counts as 500.
            before_sequence: Pagination cursor: returns plays with `sequence` lower than
                this value. Use the lowest `sequence` from the previous page to walk
                backwards through long games. Cannot be combined with `after_sequence`.
            after_sequence: Catch-up cursor: returns plays with `sequence` higher than
                this value, oldest first, up to `limit`. Pass the highest `sequence` you
                already have to fetch newer plays; if a page returns `limit` plays,
                repeat with the new highest `sequence`. Cannot be combined with
                `before_sequence` (HTTP 400). `0` or a non-numeric value is ignored, and
                you get the newest plays. It does not return corrections to plays you
                already have.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/plays", event_id),
            query=[
                ("limit", q.text(limit)),
                ("before_sequence", q.text(before_sequence)),
                ("after_sequence", q.text(after_sequence)),
            ],
            response_type=PlaysResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def delta(
        self,
        *,
        last_id: str,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DeltasResponse]:
        """Get event changes since a delta ID.

        Returns the changes since `last_id`, one entry per change. For odds, use it only
        without a data delay, as on Ultra and above. With a delay, [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        Each entry is an object with `meta` and `data`. `meta.type` names what changed:
        a line (`moneyline`, `spread` or `total`, with live and period variants such as
        `moneyline_live` or `spread_first_half`), a `score`, or an `event` (a game's
        start time or teams changed).

        `GET /api/v2/delta`

        Args:
            last_id: Your cursor, 36 characters long. With
                `00000000-0000-0000-0000-000000000000`, you get the current cursor and
                no changes. After that, always send the `meta.delta_last_id` of the last
                response.
            sport_id: Filter by sport ID.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            affiliate_visibility_token: The `meta.affiliate_visibility_token` from the
                response that gave you your starting cursor. Send it on every poll. It
                identifies the set of sportsbooks that were available at that time.
                Without it, the request still returns changes, but every response sets
                `meta.reset_required` to `true`. If the set has changed since, the API
                returns HTTP 409 with no changes.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=DeltasResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
