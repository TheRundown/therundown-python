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

        Returns scheduled events and eligible V1 sportsbook lines for the requested
        caller-local day. Scores are included in this dated response. Use `offset` to
        select a day boundary outside UTC. Empty or unmatched sport/date filters return
        an empty events list. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter. Available to API plans within their allowed sportsbooks,
        periods, live-odds access and data-delay settings.

        `GET /api/v1/sports/{sportID}/events/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns one event with its V1 composite sportsbook lines, score and navigation
        identifiers. Use this when the event ID is already known; use the dated events
        listing to discover IDs. An `event_uuid` is a different identifier and is not
        accepted as `eventId`. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter. Available to API plans within their allowed sportsbooks,
        periods, live-odds access and data-delay settings.

        `GET /api/v1/events/{eventId}`

        Args:
            event_id: Stable event ID (`event_id`) from an event listing, not
                `event_uuid`.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            affiliate_ids: Affiliate IDs.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access on event snapshots; `teams` expands team metadata;
                `scores`/`score` requests score details.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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
        sportsbook-specific numeric identifier, not an event UUID. Authenticate with
        `X-TheRundown-Key` (recommended) or the `key` query parameter. Available to API
        plans within their allowed sportsbooks, periods, live-odds access and data-delay
        settings.

        `GET /api/v1/events/{eventId}/lines/{lineId}`

        Args:
            event_id: Stable event ID (`event_id`) from an event listing, not
                `event_uuid`.
            line_id: Numeric line ID (`line_id`) belonging to the event and one
                sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access; `teams` requests team metadata in the underlying line
                read; `scores`/`score` requests score details.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns the recorded opening V1 lines for events on the requested caller-local
        day. The opening snapshot is distinct from current lines; empty or unmatched
        filters return an empty events list. Requires Starter or higher for history
        access; a refusal returns `{"error":"Historical data requires a Starter plan or
        higher","upgrade_url":"/pricing/api"}`. The event date must also be within the
        plan history window. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter.

        `GET /api/v1/sports/{sportID}/openers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns the recorded closing V1 lines for events on the requested caller-local
        day. Use it for the final available prices around event start, rather than
        current lines. Empty or unmatched filters return an empty events list. Requires
        Starter or higher for history access; a refusal returns `{"error":"Historical
        data requires a Starter plan or higher","upgrade_url":"/pricing/api"}`. The
        event date must also be within the plan history window.

        `GET /api/v1/sports/{sportID}/closing/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns current V1 event snapshots for events whose data changed after the
        supplied event-delta cursor. Use it to keep a retained V1 event view current.
        Games without a V1 line are left out. With `affiliate_ids`, so are games without
        a line from those sportsbooks, even if their score changed. The cursor must be
        known and newer than 30 minutes; the all-zero bootstrap cursor is not accepted
        here. Bootstrap with `/api/v1/deltaV2`, then pass each response's
        `meta.delta_last_id`.

        `GET /api/v1/delta`

        Args:
            last_id: Event-delta cursor (36 characters). This route rejects the all-zero
                bootstrap cursor with HTTP 400. Start from the `meta.delta_last_id` of a
                V1 events response, or from the cursor that `/api/v1/deltaV2` returns
                for `last_id=00000000-0000-0000-0000-000000000000`, then pass the
                `meta.delta_last_id` from each response.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Optional exact sport ID. Omit to receive changes for all eligible
                sports.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access on event snapshots; `teams` expands team metadata;
                `scores`/`score` requests score details.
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
        `meta.type` names what changed: a line (`moneyline`, `spread` or `total`, with
        live and period variants such as `moneyline_live` or `spread_first_half`), a
        `score`, or an `event` (a game's start time or teams changed). This is an
        event-delta stream, not the integer-cursor market price delta feed.
        `affiliate_ids` filters the line entries only: `score` and `event` entries
        always come.

        `GET /api/v1/deltaV2`

        Args:
            last_id: Event-delta cursor (36 characters). Use
                `00000000-0000-0000-0000-000000000000` to get the current cursor with no
                deltas, then pass the `meta.delta_last_id` from each response.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Optional exact sport ID. Omit to receive changes for all eligible
                sports.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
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

        Returns scheduled events and eligible V1 sportsbook lines for the requested
        caller-local day. Scores are included in this dated response. Use `offset` to
        select a day boundary outside UTC. Empty or unmatched sport/date filters return
        an empty events list. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter. Available to API plans within their allowed sportsbooks,
        periods, live-odds access and data-delay settings.

        `GET /api/v1/sports/{sportID}/events/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns one event with its V1 composite sportsbook lines, score and navigation
        identifiers. Use this when the event ID is already known; use the dated events
        listing to discover IDs. An `event_uuid` is a different identifier and is not
        accepted as `eventId`. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter. Available to API plans within their allowed sportsbooks,
        periods, live-odds access and data-delay settings.

        `GET /api/v1/events/{eventId}`

        Args:
            event_id: Stable event ID (`event_id`) from an event listing, not
                `event_uuid`.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            affiliate_ids: Affiliate IDs.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access on event snapshots; `teams` expands team metadata;
                `scores`/`score` requests score details.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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
        sportsbook-specific numeric identifier, not an event UUID. Authenticate with
        `X-TheRundown-Key` (recommended) or the `key` query parameter. Available to API
        plans within their allowed sportsbooks, periods, live-odds access and data-delay
        settings.

        `GET /api/v1/events/{eventId}/lines/{lineId}`

        Args:
            event_id: Stable event ID (`event_id`) from an event listing, not
                `event_uuid`.
            line_id: Numeric line ID (`line_id`) belonging to the event and one
                sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access; `teams` requests team metadata in the underlying line
                read; `scores`/`score` requests score details.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns the recorded opening V1 lines for events on the requested caller-local
        day. The opening snapshot is distinct from current lines; empty or unmatched
        filters return an empty events list. Requires Starter or higher for history
        access; a refusal returns `{"error":"Historical data requires a Starter plan or
        higher","upgrade_url":"/pricing/api"}`. The event date must also be within the
        plan history window. Authenticate with `X-TheRundown-Key` (recommended) or the
        `key` query parameter.

        `GET /api/v1/sports/{sportID}/openers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns the recorded closing V1 lines for events on the requested caller-local
        day. Use it for the final available prices around event start, rather than
        current lines. Empty or unmatched filters return an empty events list. Requires
        Starter or higher for history access; a refusal returns `{"error":"Historical
        data requires a Starter plan or higher","upgrade_url":"/pricing/api"}`. The
        event date must also be within the plan history window.

        `GET /api/v1/sports/{sportID}/closing/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local event date in YYYY-MM-DD form; `offset` controls the UTC
                day boundary.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            event_status: Event status strings to include (e.g.
                `STATUS_IN_PROGRESS,STATUS_HALFTIME`). Applied before `exclude_status`.
            exclude_status: Event status values to exclude after the inclusion filter.
                Omit to exclude no statuses.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Scores are always attached here.
                `teams` expands team metadata; `all_periods` requires live-odds access
                on this V1 event view.
            market_ids: Optional comma-separated market IDs used by subscription
                filtering to scope V1 periods and live lines. Core IDs 1,2,3,563 select
                full-game lines. This is a period/live-access scope, not a V2 market
                projection: V1 still returns its composite moneyline/spread/total line
                objects. Unavailable market classes are removed according to the plan.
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

        Returns current V1 event snapshots for events whose data changed after the
        supplied event-delta cursor. Use it to keep a retained V1 event view current.
        Games without a V1 line are left out. With `affiliate_ids`, so are games without
        a line from those sportsbooks, even if their score changed. The cursor must be
        known and newer than 30 minutes; the all-zero bootstrap cursor is not accepted
        here. Bootstrap with `/api/v1/deltaV2`, then pass each response's
        `meta.delta_last_id`.

        `GET /api/v1/delta`

        Args:
            last_id: Event-delta cursor (36 characters). This route rejects the all-zero
                bootstrap cursor with HTTP 400. Start from the `meta.delta_last_id` of a
                V1 events response, or from the cursor that `/api/v1/deltaV2` returns
                for `last_id=00000000-0000-0000-0000-000000000000`, then pass the
                `meta.delta_last_id` from each response.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Optional exact sport ID. Omit to receive changes for all eligible
                sports.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. `all_periods` is honored only with
                live-odds access on event snapshots; `teams` expands team metadata;
                `scores`/`score` requests score details.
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
        `meta.type` names what changed: a line (`moneyline`, `spread` or `total`, with
        live and period variants such as `moneyline_live` or `spread_first_half`), a
        `score`, or an `event` (a game's start time or teams changed). This is an
        event-delta stream, not the integer-cursor market price delta feed.
        `affiliate_ids` filters the line entries only: `score` and `event` entries
        always come.

        `GET /api/v1/deltaV2`

        Args:
            last_id: Event-delta cursor (36 characters). Use
                `00000000-0000-0000-0000-000000000000` to get the current cursor with no
                deltas, then pass the `meta.delta_last_id` from each response.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Optional exact sport ID. Omit to receive changes for all eligible
                sports.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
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
