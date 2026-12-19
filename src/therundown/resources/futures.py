# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Futures and outright competitions such as championship and tournament winners."""

from __future__ import annotations

from typing import AsyncIterator, Iterator, Mapping, Optional

from .. import _query as q
from .._pagination import dig, paginate, paginate_async
from .._query import IdList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    FuturesEvent,
    FuturesEventDetailResponse,
    FuturesEventsResponse,
)
from ..types import (
    LineScope,
    OddsFormat,
)

__all__ = ["Futures", "AsyncFutures"]


class Futures(SyncResource):
    """Futures and outright competitions such as championship and tournament winners.

    Reach it as `client.futures`.
    """

    def list(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        include_settled: Optional[bool] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[FuturesEventsResponse]:
        """Get futures for a sport.

        Returns futures/outright competition events (e.g. tournament winner) for a
        sport, with future-class markets in the standard V2 market > participants >
        lines > prices shape and per-market settlement state. Competition events are
        excluded from the dated game endpoints and served only here. Early access:
        requires an Ultra plan or higher. A competition is an interval, not an instant:
        `event_date` is when it starts and `settle_by` is when it must have graded.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Start of the window. A competition is returned when its `settle_by`
                is at or after this, i.e. it has not finished yet. RFC3339 timestamp or
                `YYYY-MM-DD`; date-only values use the `offset` timezone.
            to: End of the window. A competition is returned when its `event_date`
                (start) is at or before this. RFC3339 timestamp or `YYYY-MM-DD`,
                inclusive; date-only values use the `offset` timezone. Unbounded when
                omitted.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Maximum events returned per page (values above 200 are clamped to
                200). Default: 50.
            cursor: Opaque keyset page token. Pass `meta.next_cursor` from the previous
                response verbatim; omit for the first page. Do not parse or construct
                the token.
            include_settled: Set to `true` to include settled markets (with their graded
                `settlement` entries) and terminal (finished/canceled) competition
                events. Also lifts the default `from=now`, so settled history is
                reachable: add explicit `from`/`to` bounds to scope it.
            market_ids: Market IDs, intersected with the future-class market set (1141 =
                Tournament Winner on every futures sport). `GET
                /api/v2/markets?class=future` lists the whole set. When omitted, all
                future-class markets are returned. Game-market IDs match no markets here
                (events still return, with empty markets arrays).
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/futures", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("from", q.text(from_)),
                ("to", q.text(to)),
                ("offset", q.text(offset)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("include_settled", q.boolean(include_settled)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=FuturesEventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def list_all(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        include_settled: Optional[bool] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> Iterator[FuturesEvent]:
        """Iterate over every item that `list()` returns, following the cursor from page to
        page.

        Takes the same arguments as `list()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Start of the window. A competition is returned when its `settle_by`
                is at or after this, i.e. it has not finished yet. RFC3339 timestamp or
                `YYYY-MM-DD`; date-only values use the `offset` timezone.
            to: End of the window. A competition is returned when its `event_date`
                (start) is at or before this. RFC3339 timestamp or `YYYY-MM-DD`,
                inclusive; date-only values use the `offset` timezone. Unbounded when
                omitted.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Maximum events returned per page (values above 200 are clamped to
                200). Default: 50.
            cursor: Opaque keyset page token. Pass `meta.next_cursor` from the previous
                response verbatim; omit for the first page. Do not parse or construct
                the token.
            include_settled: Set to `true` to include settled markets (with their graded
                `settlement` entries) and terminal (finished/canceled) competition
                events. Also lifts the default `from=now`, so settled history is
                reachable: add explicit `from`/`to` bounds to scope it.
            market_ids: Market IDs, intersected with the future-class market set (1141 =
                Tournament Winner on every futures sport). `GET
                /api/v2/markets?class=future` lists the whole set. When omitted, all
                future-class markets are returned. Game-market IDs match no markets here
                (events still return, with empty markets arrays).
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate(
            lambda cursor: self.list(
                sport_id,
                odds_format=odds_format,
                from_=from_,
                to=to,
                offset=offset,
                limit=limit,
                cursor=cursor,
                include_settled=include_settled,
                market_ids=market_ids,
                affiliate_ids=affiliate_ids,
                line_scope=line_scope,
                include_live=include_live,
                hide_closed=hide_closed,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.events or [],
            lambda page: dig(page.data, "meta", "next_cursor"),
            cursor,
        )

    def get(
        self,
        sport_id: int,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[FuturesEventDetailResponse]:
        """Get one futures competition, with progress and leaders.

        Returns one futures/outright competition event, the same envelope and event
        object shape as `GET /api/v2/sports/{sportID}/futures` (`meta.delta_last_id`,
        `events` with a single event carrying `event_id`, `sport_id`, `event_date`,
        `settle_by`, `event_status`, `settlement`, `schedule`, `markets`), plus up to
        three optional detail-only keys not served on the listing. Early access:
        requires an Ultra plan or higher.

        `GET /api/v2/sports/{sportID}/futures/{eventID}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs, intersected with the future-class market set. When
                omitted, all future-class markets are returned.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/futures/{}", sport_id, event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=FuturesEventDetailResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncFutures(AsyncResource):
    """Futures and outright competitions such as championship and tournament winners.

    Reach it as `client.futures` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        include_settled: Optional[bool] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[FuturesEventsResponse]:
        """Get futures for a sport.

        Returns futures/outright competition events (e.g. tournament winner) for a
        sport, with future-class markets in the standard V2 market > participants >
        lines > prices shape and per-market settlement state. Competition events are
        excluded from the dated game endpoints and served only here. Early access:
        requires an Ultra plan or higher. A competition is an interval, not an instant:
        `event_date` is when it starts and `settle_by` is when it must have graded.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Start of the window. A competition is returned when its `settle_by`
                is at or after this, i.e. it has not finished yet. RFC3339 timestamp or
                `YYYY-MM-DD`; date-only values use the `offset` timezone.
            to: End of the window. A competition is returned when its `event_date`
                (start) is at or before this. RFC3339 timestamp or `YYYY-MM-DD`,
                inclusive; date-only values use the `offset` timezone. Unbounded when
                omitted.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Maximum events returned per page (values above 200 are clamped to
                200). Default: 50.
            cursor: Opaque keyset page token. Pass `meta.next_cursor` from the previous
                response verbatim; omit for the first page. Do not parse or construct
                the token.
            include_settled: Set to `true` to include settled markets (with their graded
                `settlement` entries) and terminal (finished/canceled) competition
                events. Also lifts the default `from=now`, so settled history is
                reachable: add explicit `from`/`to` bounds to scope it.
            market_ids: Market IDs, intersected with the future-class market set (1141 =
                Tournament Winner on every futures sport). `GET
                /api/v2/markets?class=future` lists the whole set. When omitted, all
                future-class markets are returned. Game-market IDs match no markets here
                (events still return, with empty markets arrays).
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/futures", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("from", q.text(from_)),
                ("to", q.text(to)),
                ("offset", q.text(offset)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("include_settled", q.boolean(include_settled)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=FuturesEventsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def list_all(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        include_settled: Optional[bool] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncIterator[FuturesEvent]:
        """Iterate over every item that `list()` returns, following the cursor from page to
        page.

        Takes the same arguments as `list()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Start of the window. A competition is returned when its `settle_by`
                is at or after this, i.e. it has not finished yet. RFC3339 timestamp or
                `YYYY-MM-DD`; date-only values use the `offset` timezone.
            to: End of the window. A competition is returned when its `event_date`
                (start) is at or before this. RFC3339 timestamp or `YYYY-MM-DD`,
                inclusive; date-only values use the `offset` timezone. Unbounded when
                omitted.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Maximum events returned per page (values above 200 are clamped to
                200). Default: 50.
            cursor: Opaque keyset page token. Pass `meta.next_cursor` from the previous
                response verbatim; omit for the first page. Do not parse or construct
                the token.
            include_settled: Set to `true` to include settled markets (with their graded
                `settlement` entries) and terminal (finished/canceled) competition
                events. Also lifts the default `from=now`, so settled history is
                reachable: add explicit `from`/`to` bounds to scope it.
            market_ids: Market IDs, intersected with the future-class market set (1141 =
                Tournament Winner on every futures sport). `GET
                /api/v2/markets?class=future` lists the whole set. When omitted, all
                future-class markets are returned. Game-market IDs match no markets here
                (events still return, with empty markets arrays).
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate_async(
            lambda cursor: self.list(
                sport_id,
                odds_format=odds_format,
                from_=from_,
                to=to,
                offset=offset,
                limit=limit,
                cursor=cursor,
                include_settled=include_settled,
                market_ids=market_ids,
                affiliate_ids=affiliate_ids,
                line_scope=line_scope,
                include_live=include_live,
                hide_closed=hide_closed,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.events or [],
            lambda page: dig(page.data, "meta", "next_cursor"),
            cursor,
        )

    async def get(
        self,
        sport_id: int,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        line_scope: Optional[LineScope] = None,
        include_live: Optional[bool] = None,
        hide_closed: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[FuturesEventDetailResponse]:
        """Get one futures competition, with progress and leaders.

        Returns one futures/outright competition event, the same envelope and event
        object shape as `GET /api/v2/sports/{sportID}/futures` (`meta.delta_last_id`,
        `events` with a single event carrying `event_id`, `sport_id`, `event_date`,
        `settle_by`, `event_status`, `settlement`, `schedule`, `markets`), plus up to
        three optional detail-only keys not served on the listing. Early access:
        requires an Ultra plan or higher.

        `GET /api/v2/sports/{sportID}/futures/{eventID}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs, intersected with the future-class market set. When
                omitted, all future-class markets are returned.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line_scope: all returns all matching lines. main filters to main lines,
                including closed main lines; the futures shared price loader applies
                this filter. Default: all.
            include_live: Only literal false disables automatic live-market twin
                expansion in the shared price loader. Futures definitions ordinarily
                have no such twin; explicit requested IDs and plan filters still apply.
                Default: true.
            hide_closed: Set true to omit currently closed price cells from the returned
                futures market tree; settlement/event visibility is separately
                controlled by include_settled on the listing. Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/futures/{}", sport_id, event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line_scope", q.text(line_scope)),
                ("include_live", q.boolean(include_live)),
                ("hide_closed", q.boolean(hide_closed)),
            ],
            response_type=FuturesEventDetailResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
