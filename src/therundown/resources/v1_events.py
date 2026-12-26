# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Legacy V1 events with line-based odds, and V1 deltas."""

from __future__ import annotations

from typing import Mapping, Optional, Sequence, Union

from .. import _query as q
from .._query import DateInput, IdList, StringList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    DeltasResponse,
    V1Event,
    V1EventsResponse,
)
from ..types import (
    OddsFormat,
    V1EventInclude,
    V1EventsInclude,
)

__all__ = ["V1Events", "AsyncV1Events"]


class V1Events(SyncResource):
    """Legacy V1 events with line-based odds, and V1 deltas.

    Reach it as `client.v1.events`.
    """

    def list(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get events with lines for a sport and date.

        Returns the events of one day with scores and V1 lines. V1 has fewer sportsbooks
        than V2, above all while a game is in play. Days are UTC days unless you send
        `offset`. If nothing matches, the `events` list is empty. Send your key in the
        `X-TheRundown-Key` header (recommended) or as the `key` query parameter. Your
        plan decides which sportsbooks and periods you get, whether in-play odds are
        included, and how much the data is delayed. The `X-Datapoints` header has the
        number of data points that the response used.

        `GET /api/v1/sports/{sportID}/events/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/sports/{}/events/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def get(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1Event]:
        """Get a single event with lines.

        Returns one event with its score and V1 lines. You find the event ID in the list
        of events for a date. An `event_uuid` is a different identifier and is not
        accepted as `eventId`. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks and periods you get, whether in-play odds are included, and how much
        the data is delayed. The `X-Datapoints` header has the number of data points
        that the response used.

        `GET /api/v1/events/{eventId}`

        Args:
            event_id: The `event_id` of the game, from any list of events. Not the
                `event_uuid`.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            affiliate_ids: Affiliate IDs.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/events/{}", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1Event,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def get_by_line(
        self,
        event_id: str,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1Event]:
        """Get event by line ID.

        Returns the V1 event view restricted to one sportsbook line. Both the event ID
        and the line ID must refer to that same event; a line ID is a
        sportsbook-specific numeric identifier, not an event UUID. Send your key in the
        `X-TheRundown-Key` header (recommended) or as the `key` query parameter. Your
        plan decides which sportsbooks and periods you get, whether in-play odds are
        included, and how much the data is delayed. The `X-Datapoints` header has the
        number of data points that the response used.

        `GET /api/v1/events/{eventId}/lines/{lineId}`

        Args:
            event_id: The `event_id` of the game, from any list of events. Not the
                `event_uuid`.
            line_id: Numeric line ID (`line_id`) belonging to the event and one
                sportsbook.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/events/{}/lines/{}", event_id, line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1Event,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def openers(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get opening lines for a sport and date.

        Returns the opening V1 lines for the events of one day, not the current ones.
        `offset` sets the time zone of the day. If nothing matches, the `events` list is
        empty. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Historical data requires a Starter plan or
        higher","upgrade_url":"/pricing/api"}`. The date must also be within your plan's
        history window. Send your key in the `X-TheRundown-Key` header (recommended) or
        as the `key` query parameter.

        `GET /api/v1/sports/{sportID}/openers/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/sports/{}/openers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def closing(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get closing lines for a sport and date.

        Returns the closing V1 lines for the events of one day. `offset` sets the time
        zone of the day. These are the last prices of the pre-match lines. If
        `date_updated` is more than 15 minutes after `event_date`, the line can be far
        from the last one before the start. That is common from April 2025 to June 2026:
        see [how to get the line before the
        start](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
        If nothing matches, the `events` list is empty.

        `GET /api/v1/sports/{sportID}/closing/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/sports/{}/closing/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def delta(
        self,
        *,
        last_id: str,
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get event deltas (V1 format).

        Returns the V1 events that changed after your cursor, each with its current
        data. Use it to keep the events you hold up to date. For odds, use it only
        without a data delay, as on Ultra and above. With a delay, [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        Games without a V1 line are left out. With `affiliate_ids`, so are games without
        a line from those sportsbooks, even if their score changed. The cursor must be
        one of ours and not older than 30 minutes.

        `GET /api/v1/delta`

        Args:
            last_id: Your cursor, 36 characters long. The first one comes from
                `meta.delta_last_id` in a V1 list of events. After that, always send the
                `meta.delta_last_id` of the last response. This route refuses a cursor
                of only zeros with a `400`, but `/api/v1/deltaV2` takes it and gives you
                the current cursor.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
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
            "/api/v1/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include", q.repeat(include)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def delta_v2(
        self,
        *,
        last_id: str,
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DeltasResponse]:
        """Get event deltas (V2 format via V1 path).

        Returns the same entries as `/api/v2/delta` through the V1 path, one per change.
        For odds, use it only without a data delay, as on Ultra and above. With a delay,
        [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        `meta.type` names what changed: a line (`moneyline`, `spread` or `total`, with
        live and period variants such as `moneyline_live` or `spread_first_half`), a
        `score`, or an `event` (a game's start time or teams changed).

        `GET /api/v1/deltaV2`

        Args:
            last_id: Your cursor, 36 characters long. With
                `00000000-0000-0000-0000-000000000000`, you get the current cursor and
                no changes. After that, always send the `meta.delta_last_id` of the last
                response.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports.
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
            "/api/v1/deltaV2",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=DeltasResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncV1Events(AsyncResource):
    """Legacy V1 events with line-based odds, and V1 deltas.

    Reach it as `client.v1.events` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get events with lines for a sport and date.

        Returns the events of one day with scores and V1 lines. V1 has fewer sportsbooks
        than V2, above all while a game is in play. Days are UTC days unless you send
        `offset`. If nothing matches, the `events` list is empty. Send your key in the
        `X-TheRundown-Key` header (recommended) or as the `key` query parameter. Your
        plan decides which sportsbooks and periods you get, whether in-play odds are
        included, and how much the data is delayed. The `X-Datapoints` header has the
        number of data points that the response used.

        `GET /api/v1/sports/{sportID}/events/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/sports/{}/events/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def get(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1Event]:
        """Get a single event with lines.

        Returns one event with its score and V1 lines. You find the event ID in the list
        of events for a date. An `event_uuid` is a different identifier and is not
        accepted as `eventId`. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks and periods you get, whether in-play odds are included, and how much
        the data is delayed. The `X-Datapoints` header has the number of data points
        that the response used.

        `GET /api/v1/events/{eventId}`

        Args:
            event_id: The `event_id` of the game, from any list of events. Not the
                `event_uuid`.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            affiliate_ids: Affiliate IDs.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/events/{}", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1Event,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def get_by_line(
        self,
        event_id: str,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1Event]:
        """Get event by line ID.

        Returns the V1 event view restricted to one sportsbook line. Both the event ID
        and the line ID must refer to that same event; a line ID is a
        sportsbook-specific numeric identifier, not an event UUID. Send your key in the
        `X-TheRundown-Key` header (recommended) or as the `key` query parameter. Your
        plan decides which sportsbooks and periods you get, whether in-play odds are
        included, and how much the data is delayed. The `X-Datapoints` header has the
        number of data points that the response used.

        `GET /api/v1/events/{eventId}/lines/{lineId}`

        Args:
            event_id: The `event_id` of the game, from any list of events. Not the
                `event_uuid`.
            line_id: Numeric line ID (`line_id`) belonging to the event and one
                sportsbook.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/events/{}/lines/{}", event_id, line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1Event,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def openers(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get opening lines for a sport and date.

        Returns the opening V1 lines for the events of one day, not the current ones.
        `offset` sets the time zone of the day. If nothing matches, the `events` list is
        empty. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Historical data requires a Starter plan or
        higher","upgrade_url":"/pricing/api"}`. The date must also be within your plan's
        history window. Send your key in the `X-TheRundown-Key` header (recommended) or
        as the `key` query parameter.

        `GET /api/v1/sports/{sportID}/openers/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/sports/{}/openers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def closing(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        event_status: Optional[StringList] = None,
        exclude_status: Optional[StringList] = None,
        include: Optional[Union[V1EventsInclude, Sequence[V1EventsInclude]]] = None,
        market_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get closing lines for a sport and date.

        Returns the closing V1 lines for the events of one day. `offset` sets the time
        zone of the day. These are the last prices of the pre-match lines. If
        `date_updated` is more than 15 minutes after `event_date`, the line can be far
        from the last one before the start. That is common from April 2025 to June 2026:
        see [how to get the line before the
        start](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
        If nothing matches, the `events` list is empty.

        `GET /api/v1/sports/{sportID}/closing/{date}`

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
            conference_id: Only games with at least one team from this conference.
            division_id: Only games with at least one team from this division.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Statuses to leave out, for example `STATUS_CANCELED`.
                Applied after `event_status`.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
            market_ids: Decides only which periods `include=all_periods` returns. With
                `1`, `2`, `3`, and `563` alone, you get only full-game lines from before
                the game; with any other ID, every period in your plan. V1 always
                returns moneyline, spread, and total together. To pick single markets,
                use V2.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/sports/{}/closing/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("event_status", q.csv(event_status)),
                ("exclude_status", q.csv(exclude_status)),
                ("include", q.repeat(include)),
                ("market_ids", q.csv(market_ids)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def delta(
        self,
        *,
        last_id: str,
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        include: Optional[Union[V1EventInclude, Sequence[V1EventInclude]]] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[V1EventsResponse]:
        """Get event deltas (V1 format).

        Returns the V1 events that changed after your cursor, each with its current
        data. Use it to keep the events you hold up to date. For odds, use it only
        without a data delay, as on Ultra and above. With a delay, [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        Games without a V1 line are left out. With `affiliate_ids`, so are games without
        a line from those sportsbooks, even if their score changed. The cursor must be
        one of ours and not older than 30 minutes.

        `GET /api/v1/delta`

        Args:
            last_id: Your cursor, 36 characters long. The first one comes from
                `meta.delta_last_id` in a V1 list of events. After that, always send the
                `meta.delta_last_id` of the last response. This route refuses a cursor
                of only zeros with a `400`, but `/api/v1/deltaV2` takes it and gives you
                the current cursor.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            include: To send more than one, repeat the parameter:
                `include=teams&include=all_periods`. A comma-separated list has no
                effect. `all_periods` returns `line_periods` instead of `lines`, with
                every period and the in-play lines; it needs a plan with live odds.
                `teams` adds the teams to every line. The score is always there, so
                `scores` changes nothing.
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
            "/api/v1/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include", q.repeat(include)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=V1EventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def delta_v2(
        self,
        *,
        last_id: str,
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DeltasResponse]:
        """Get event deltas (V2 format via V1 path).

        Returns the same entries as `/api/v2/delta` through the V1 path, one per change.
        For odds, use it only without a data delay, as on Ultra and above. With a delay,
        [load lists
        instead](https://docs.therundown.io/guides/efficient-polling#1-fetch-the-full-snapshot).
        `meta.type` names what changed: a line (`moneyline`, `spread` or `total`, with
        live and period variants such as `moneyline_live` or `spread_first_half`), a
        `score`, or an `event` (a game's start time or teams changed).

        `GET /api/v1/deltaV2`

        Args:
            last_id: Your cursor, 36 characters long. With
                `00000000-0000-0000-0000-000000000000`, you get the current cursor and
                no changes. After that, always send the `meta.delta_last_id` of the last
                response.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports.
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
            "/api/v1/deltaV2",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=DeltasResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
