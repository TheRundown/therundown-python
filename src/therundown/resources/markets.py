# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Market definitions, the markets available for a date or an event, price history and market deltas."""

from __future__ import annotations

from typing import AsyncIterator, Dict, Iterator, List, Mapping, Optional, Union

from .. import _query as q
from .._pagination import dig, paginate, paginate_async
from .._query import DateInput, DateTimeInput, IdList, StringList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    AvailableMarket,
    ChartResponse,
    EventMarket,
    MarketDefinition,
    MarketDeltaResponse,
    MarketHistoryResponse,
    MarketLinePriceHistory,
    MarketParticipantsResponse,
    OpeningPricesResponse,
)
from ..types import (
    OddsFormat,
    ParticipantType,
)

__all__ = ["Markets", "AsyncMarkets"]


class Markets(SyncResource):
    """Market definitions, the markets available for a date or an event, price history and
    market deltas.

    Reach it as `client.markets`.
    """

    def list(
        self,
        *,
        class_: Optional[StringList] = None,
        family: Optional[StringList] = None,
        scope: Optional[StringList] = None,
        settlement: Optional[StringList] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[MarketDefinition]]:
        """List all market definitions.

        Returns canonical market definitions with class, family, scope, settlement,
        sports, live and optional display_group metadata. Use this dictionary to
        interpret market IDs; combine filters with AND. Unknown valid sport IDs return
        an empty list. Authenticate server-side using X-TheRundown-Key, or the legacy
        key query parameter. Availability, bookmaker/period filters, history depth and
        data delay follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/markets`

        Args:
            class_: Optional comma-separated class filter. Accepted tokens: core, prop,
                future, special. Tokens are trimmed, case-sensitive and deduplicated;
                blank tokens are ignored. An empty or whitespace-only value is absent.
                Values within this filter combine with OR; different filters combine
                with AND. An unknown token returns 400.
            family: Optional comma-separated family filter. Accepted tokens: moneyline,
                spread, total, team_total, player_ou, winning_margin, outright_winner,
                top_scorer, win_total, top_n_finish, make_cut, exact_result, other.
                Tokens are trimmed, case-sensitive and deduplicated; blank tokens are
                ignored. An empty or whitespace-only value is absent. Values combine
                with OR, and filters combine with AND. An unknown token returns 400.
            scope: Optional comma-separated scope filter. Accepted tokens: game, team,
                player, competition. Tokens are trimmed, case-sensitive and
                deduplicated; blank tokens are ignored. An empty or whitespace-only
                value is absent. Values combine with OR, and filters combine with AND.
                An unknown token returns 400. Definitions without a recorded scope are
                excluded when this filter is active.
            settlement: Optional comma-separated settlement filter. Accepted tokens:
                event, tournament, season. Tokens are trimmed, case-sensitive and
                deduplicated; blank tokens are ignored. An empty or whitespace-only
                value is absent. Values combine with OR, and filters combine with AND.
                An unknown token returns 400.
            sport_id: One positive sport ID between 1 and 4294967295. Unknown valid IDs
                return an empty list; invalid IDs return 400.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/markets",
            query=[
                ("class", q.csv(class_)),
                ("family", q.csv(family)),
                ("scope", q.csv(scope)),
                ("settlement", q.csv(settlement)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=List[MarketDefinition],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def available(
        self,
        sport_id: int,
        date: DateInput,
        *,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        hide_closed_markets: Optional[bool] = None,
        include_counts: Optional[bool] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, List[AvailableMarket]]]:
        """Get available markets for a sport and date.

        Lists available market definitions for one sport and caller-local date. With
        include_counts=1 each definition also has the number of matching games and
        sportsbooks. Your filters apply to these counts. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/{sportID}/markets/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local calendar date, formatted YYYY-MM-DD. The offset query
                parameter sets the day boundary.
            market_ids: Market IDs to filter. Omit or leave blank to return all
                otherwise available market definitions. Limit 12 nonblank, trimmed
                entries per request; duplicates count toward this limit. More than 12
                returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            hide_closed_markets: Set to 1 or true to omit definitions without matching
                open prices; omitted or other values include closed-market definitions.
            include_counts: Set to 1 to add event_count, open_event_count and book_count
                to each market definition. Omitted and all other values keep the legacy
                response shape.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/markets/{}", sport_id, q.date(date)),
            query=[
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("hide_closed_markets", q.flag01(hide_closed_markets)),
                ("include_counts", q.flag01(include_counts)),
                ("offset", q.text(offset)),
            ],
            response_type=Dict[str, List[AvailableMarket]],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def available_by_date(
        self,
        date: DateInput,
        *,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        hide_closed_markets: Optional[bool] = None,
        include_counts: Optional[bool] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, List[AvailableMarket]]]:
        """Get available markets by date.

        Lists available market definitions for events on a caller-local date, grouped by
        sport. Use include_counts=1 to add the number of games and sportsbooks per
        market without returning the full event-price tree. Authenticate server-side
        using X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/markets/{date}`

        Args:
            date: Caller-local calendar date, formatted YYYY-MM-DD. The offset query
                parameter sets the day boundary.
            market_ids: Market IDs to filter. Omit or leave blank to return all
                otherwise available market definitions. Limit 12 nonblank, trimmed
                entries per request; duplicates count toward this limit. More than 12
                returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            hide_closed_markets: Set to 1 or true to omit definitions without matching
                open prices; omitted or other values include closed-market definitions.
            include_counts: Set to 1 to add event_count, open_event_count and book_count
                to each market definition. Omitted and all other values keep the legacy
                response shape.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/markets/{}", q.date(date)),
            query=[
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("hide_closed_markets", q.flag01(hide_closed_markets)),
                ("include_counts", q.flag01(include_counts)),
                ("offset", q.text(offset)),
            ],
            response_type=Dict[str, List[AvailableMarket]],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        hide_closed: Optional[bool] = None,
        class_: Optional[StringList] = None,
        family: Optional[StringList] = None,
        include_counts: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[EventMarket]]:
        """Get available markets for an event.

        Lists market definitions available on one event, with optional participant, book
        and taxonomy filters. include_counts=1 adds distinct sportsbook coverage counts.
        Invalid class/family values are ignored on this legacy listing; the dictionary
        route validates them strictly. Authenticate server-side using X-TheRundown-Key,
        or the legacy key query parameter. Availability, bookmaker/period filters,
        history depth and data delay follow the API key's plan.

        `GET /api/v2/events/{eventID}/markets`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Optional comma-separated market IDs, trimmed with blank tokens
                ignored. Omit or leave blank to return all market definitions available
                for this event; this endpoint does not use the event-price endpoint's
                default market IDs 1,2,3. At most 12 IDs are accepted; more returns HTTP
                400.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            affiliate_ids: Optional comma-separated affiliate IDs used to filter the
                price rows that determine which market definitions are returned. On this
                endpoint, 0 is an ordinary filter value, not the scores-only sentinel
                used by selected event-odds endpoints.
            hide_closed: Omitted, blank, or the case-insensitive exact value false
                includes definitions with matching closed-price rows. Any other nonempty
                value filters to currently open price rows. The value is not
                whitespace-trimmed. This event endpoint uses hide_closed, not
                hide_closed_markets.
            class_: Optional comma-separated catalog class filter: core, prop, future,
                special. Values are case-sensitive, trimmed, and blank tokens are
                ignored. Valid values are OR-combined; class and family filters combine
                with AND. Unknown tokens are ignored, and an all-unknown or blank filter
                is absent. Uncatalogued markets use class=special for this filter.
            family: Optional comma-separated catalog family filter: moneyline, spread,
                total, team_total, player_ou, winning_margin, outright_winner,
                top_scorer, win_total, top_n_finish, make_cut, exact_result, other.
                Values are case-sensitive, trimmed, and blank tokens are ignored. Valid
                values are OR-combined; class and family filters combine with AND.
                Unknown tokens are ignored, and an all-unknown or blank filter is
                absent.
            include_counts: Set to 1 to add distinct matching enabled sportsbook
                coverage in book_count. Omitted or other values keep the legacy
                definition response.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/markets", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("hide_closed", q.boolean(hide_closed)),
                ("class", q.csv(class_)),
                ("family", q.csv(family)),
                ("include_counts", q.flag01(include_counts)),
            ],
            response_type=List[EventMarket],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def history(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketHistoryResponse]:
        """Get market price history for an event.

        Returns recorded price changes for the requested markets and sportsbooks,
        subject to your plan's historical-data access. Data can be available before,
        during, or after an event as prices are recorded. Each page is bounded by the
        requested limit. While `meta.has_more` is `true`, older rows are left to read:
        send the same request again with `cursor` set to `meta.next_cursor`. Each market
        is read on its own.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs to filter. Defaults to `1,2,3`; maximum 12. Filtered
                literally, so live IDs are not added automatically; pass `41,42,43,96`
                for in-play history (for example `1,2,3,41,42,43,96`).
            affiliate_ids: Optional comma-separated sportsbook ids, any number. Omitted
                means every sportsbook your plan includes; ids your plan does not
                include are left out. Repeated ids count once. Required with
                `main_line=true`, where it takes 1 to 3 ids, for example `19`
                (DraftKings), `19,23` (DraftKings and FanDuel), or `19,23,22`
                (DraftKings, FanDuel, and BetMGM).
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. The token is opaque, so pass it
                back unchanged. An invalid token, or one used with a different
                `main_line` setting, returns HTTP 400.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/history", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=MarketHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def history_all(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> Iterator[MarketLinePriceHistory]:
        """Iterate over every item that `history()` returns, following the cursor from page
        to page.

        Takes the same arguments as `history()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs to filter. Defaults to `1,2,3`; maximum 12. Filtered
                literally, so live IDs are not added automatically; pass `41,42,43,96`
                for in-play history (for example `1,2,3,41,42,43,96`).
            affiliate_ids: Optional comma-separated sportsbook ids, any number. Omitted
                means every sportsbook your plan includes; ids your plan does not
                include are left out. Repeated ids count once. Required with
                `main_line=true`, where it takes 1 to 3 ids, for example `19`
                (DraftKings), `19,23` (DraftKings and FanDuel), or `19,23,22`
                (DraftKings, FanDuel, and BetMGM).
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. The token is opaque, so pass it
                back unchanged. An invalid token, or one used with a different
                `main_line` setting, returns HTTP 400.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate(
            lambda cursor: self.history(
                event_id,
                odds_format=odds_format,
                market_ids=market_ids,
                affiliate_ids=affiliate_ids,
                from_=from_,
                to=to,
                limit=limit,
                cursor=cursor,
                main_line=main_line,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.history or [],
            lambda page: dig(page.data, "meta", "next_cursor"),
            cursor,
        )

    def opening(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OpeningPricesResponse]:
        """Get opening prices for an event's markets.

        Get opening prices for an event's markets Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. Historical data requires Starter or higher and is constrained by the
        plan's history window. Returned events, score/state objects and odds cells are
        metered; use X-Datapoints and X-Datapoints-Breakdown for the actual response
        total.

        `GET /api/v2/events/{eventID}/markets/opening`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs, up to 12. Omit or leave blank for the default
                `1,2,3`; this endpoint does not use the sport-aware `1,2,3,563` default
                of the event price endpoints. More than 12 returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/opening", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=OpeningPricesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def line_history(
        self,
        event_id: str,
        market_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        participant_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        line: Optional[Union[int, str]] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ChartResponse]:
        """Get line price chart data for a specific market.

        Returns time-series price data suitable for charting line movement. To chart one
        participant, first discover its public `participant_id` with `GET
        /api/v2/markets/participants` for the same event and market, then pass that
        value here. For totals (market `3`), discover the `TYPE_RESULT` Over and Under
        participants and request each side separately. Series are grouped by affiliate
        and can otherwise contain points for more than one participant.

        `GET /api/v2/events/{eventID}/markets/{marketID}/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            market_id: Market ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            participant_id: Filter by the public canonical `participant_id` returned by
                `GET /api/v2/markets/participants` for this event and market. For totals
                (market `3`), use the discovered `TYPE_RESULT` Over or Under participant
                ID; do not substitute the participant record `id`.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum points across all returned sportsbooks, default 1000. A value
                above 5000 returns up to 5000 points; zero, a negative number, or a
                non-numeric value uses 1000.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/{}/history", event_id, market_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("participant_id", q.text(participant_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line", q.text(line)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=ChartResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def price_history(
        self,
        *,
        market_line_price_ids: IdList,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketHistoryResponse]:
        """Get price history for specific market line prices.

        Get price history for specific market line prices Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. Historical data requires Starter or higher and is constrained by the
        plan's history window. Returned history rows or chart points are metered;
        X-Datapoints reports the response total.

        `GET /api/v2/markets/history`

        Args:
            market_line_price_ids: Market line price IDs (max 50). A missing list, more
                than 50 entries, or any non-numeric or empty entry returns HTTP 400.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows across all requested IDs, newest first, default 1000. A
                value above 5000 returns up to 5000 rows; zero, a negative number, or a
                non-numeric value uses 1000. This route has no paging and its
                `meta.has_more` is always `false`: when `meta.count` equals your limit,
                use `from` and `to` to read the older rows.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/markets/history",
            query=[
                ("market_line_price_ids", q.csv(market_line_price_ids)),
                ("odds_format", q.text(odds_format)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=MarketHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def participants(
        self,
        *,
        event_id: str,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketParticipantsResponse]:
        """Get market participants.

        Resolves market participants into normalized team, player or result identities,
        optionally constrained by event and market IDs. Use this endpoint to interpret
        participant_id values without retrieving prices. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/markets/participants`

        Args:
            event_id: Canonical V2 event ID that scopes participant discovery.
            market_ids: Market IDs. Defaults to `1,2,3` when omitted.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/markets/participants",
            query=[
                ("event_id", q.text(event_id)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
            ],
            response_type=MarketParticipantsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def delta(
        self,
        *,
        last_id: Union[int, str],
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        market_ids: Optional[IdList] = None,
        event_id: Optional[str] = None,
        limit: Optional[int] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketDeltaResponse]:
        """Get market price changes since a given ID.

        Returns recorded changes to market line prices since the specified `last_id`. A
        `change_type: "liquidity"` row reports a recorded size change at unchanged odds.
        Its `price` equals its `previous_price`. This endpoint omits `liquidity_usd`.
        Read a scoped [current V2 price
        snapshot](https://docs.therundown.io/reference/data-model#price-object) for the
        latest size. Some [WebSocket size
        updates](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake)
        have no matching REST delta row.

        `GET /api/v2/markets/delta`

        Args:
            last_id: Return changes with ID greater than this value. On known zero-delay
                access, obtain a positive whole-integer initial cursor from
                `meta.delta_last_id` in a scoped v2 events snapshot that explicitly
                reports `X-Data-Delay-Seconds: 0`. Older cursors are not rejected for
                age; keep polling while `meta.has_more` is `true`. Do not use `0` as a
                fallback.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Filter by sport ID. A non-integer value returns HTTP 400. With
                `market_ids` omitted, the sport also selects the default market set.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            market_ids: Literal comma-separated market-ID filter, up to 12 IDs; more
                returns HTTP 400. Omit it for the default `1,2,3`, or `1,2,3,563` for
                soccer leagues and NHL when `sport_id` is set; the default does not add
                in-play IDs. To poll full-game core updates before and during play,
                include `1,2,3,41,42,43`; event snapshots expand `1,2,3` to include the
                in-play IDs.
            event_id: Filter by event ID.
            limit: Maximum returned delta rows. Default 1000; invalid or nonpositive
                values use 1000 and values above 5000 are capped.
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
            "/api/v2/markets/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("market_ids", q.csv(market_ids)),
                ("event_id", q.text(event_id)),
                ("limit", q.text(limit)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=MarketDeltaResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncMarkets(AsyncResource):
    """Market definitions, the markets available for a date or an event, price history and
    market deltas.

    Reach it as `client.markets` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        *,
        class_: Optional[StringList] = None,
        family: Optional[StringList] = None,
        scope: Optional[StringList] = None,
        settlement: Optional[StringList] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[MarketDefinition]]:
        """List all market definitions.

        Returns canonical market definitions with class, family, scope, settlement,
        sports, live and optional display_group metadata. Use this dictionary to
        interpret market IDs; combine filters with AND. Unknown valid sport IDs return
        an empty list. Authenticate server-side using X-TheRundown-Key, or the legacy
        key query parameter. Availability, bookmaker/period filters, history depth and
        data delay follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/markets`

        Args:
            class_: Optional comma-separated class filter. Accepted tokens: core, prop,
                future, special. Tokens are trimmed, case-sensitive and deduplicated;
                blank tokens are ignored. An empty or whitespace-only value is absent.
                Values within this filter combine with OR; different filters combine
                with AND. An unknown token returns 400.
            family: Optional comma-separated family filter. Accepted tokens: moneyline,
                spread, total, team_total, player_ou, winning_margin, outright_winner,
                top_scorer, win_total, top_n_finish, make_cut, exact_result, other.
                Tokens are trimmed, case-sensitive and deduplicated; blank tokens are
                ignored. An empty or whitespace-only value is absent. Values combine
                with OR, and filters combine with AND. An unknown token returns 400.
            scope: Optional comma-separated scope filter. Accepted tokens: game, team,
                player, competition. Tokens are trimmed, case-sensitive and
                deduplicated; blank tokens are ignored. An empty or whitespace-only
                value is absent. Values combine with OR, and filters combine with AND.
                An unknown token returns 400. Definitions without a recorded scope are
                excluded when this filter is active.
            settlement: Optional comma-separated settlement filter. Accepted tokens:
                event, tournament, season. Tokens are trimmed, case-sensitive and
                deduplicated; blank tokens are ignored. An empty or whitespace-only
                value is absent. Values combine with OR, and filters combine with AND.
                An unknown token returns 400.
            sport_id: One positive sport ID between 1 and 4294967295. Unknown valid IDs
                return an empty list; invalid IDs return 400.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/markets",
            query=[
                ("class", q.csv(class_)),
                ("family", q.csv(family)),
                ("scope", q.csv(scope)),
                ("settlement", q.csv(settlement)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=List[MarketDefinition],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def available(
        self,
        sport_id: int,
        date: DateInput,
        *,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        hide_closed_markets: Optional[bool] = None,
        include_counts: Optional[bool] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, List[AvailableMarket]]]:
        """Get available markets for a sport and date.

        Lists available market definitions for one sport and caller-local date. With
        include_counts=1 each definition also has the number of matching games and
        sportsbooks. Your filters apply to these counts. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/{sportID}/markets/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: Caller-local calendar date, formatted YYYY-MM-DD. The offset query
                parameter sets the day boundary.
            market_ids: Market IDs to filter. Omit or leave blank to return all
                otherwise available market definitions. Limit 12 nonblank, trimmed
                entries per request; duplicates count toward this limit. More than 12
                returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            hide_closed_markets: Set to 1 or true to omit definitions without matching
                open prices; omitted or other values include closed-market definitions.
            include_counts: Set to 1 to add event_count, open_event_count and book_count
                to each market definition. Omitted and all other values keep the legacy
                response shape.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/markets/{}", sport_id, q.date(date)),
            query=[
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("hide_closed_markets", q.flag01(hide_closed_markets)),
                ("include_counts", q.flag01(include_counts)),
                ("offset", q.text(offset)),
            ],
            response_type=Dict[str, List[AvailableMarket]],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def available_by_date(
        self,
        date: DateInput,
        *,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        hide_closed_markets: Optional[bool] = None,
        include_counts: Optional[bool] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, List[AvailableMarket]]]:
        """Get available markets by date.

        Lists available market definitions for events on a caller-local date, grouped by
        sport. Use include_counts=1 to add the number of games and sportsbooks per
        market without returning the full event-price tree. Authenticate server-side
        using X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/markets/{date}`

        Args:
            date: Caller-local calendar date, formatted YYYY-MM-DD. The offset query
                parameter sets the day boundary.
            market_ids: Market IDs to filter. Omit or leave blank to return all
                otherwise available market definitions. Limit 12 nonblank, trimmed
                entries per request; duplicates count toward this limit. More than 12
                returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            hide_closed_markets: Set to 1 or true to omit definitions without matching
                open prices; omitted or other values include closed-market definitions.
            include_counts: Set to 1 to add event_count, open_event_count and book_count
                to each market definition. Omitted and all other values keep the legacy
                response shape.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/markets/{}", q.date(date)),
            query=[
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("hide_closed_markets", q.flag01(hide_closed_markets)),
                ("include_counts", q.flag01(include_counts)),
                ("offset", q.text(offset)),
            ],
            response_type=Dict[str, List[AvailableMarket]],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        affiliate_ids: Optional[IdList] = None,
        hide_closed: Optional[bool] = None,
        class_: Optional[StringList] = None,
        family: Optional[StringList] = None,
        include_counts: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[EventMarket]]:
        """Get available markets for an event.

        Lists market definitions available on one event, with optional participant, book
        and taxonomy filters. include_counts=1 adds distinct sportsbook coverage counts.
        Invalid class/family values are ignored on this legacy listing; the dictionary
        route validates them strictly. Authenticate server-side using X-TheRundown-Key,
        or the legacy key query parameter. Availability, bookmaker/period filters,
        history depth and data delay follow the API key's plan.

        `GET /api/v2/events/{eventID}/markets`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Optional comma-separated market IDs, trimmed with blank tokens
                ignored. Omit or leave blank to return all market definitions available
                for this event; this endpoint does not use the event-price endpoint's
                default market IDs 1,2,3. At most 12 IDs are accepted; more returns HTTP
                400.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            affiliate_ids: Optional comma-separated affiliate IDs used to filter the
                price rows that determine which market definitions are returned. On this
                endpoint, 0 is an ordinary filter value, not the scores-only sentinel
                used by selected event-odds endpoints.
            hide_closed: Omitted, blank, or the case-insensitive exact value false
                includes definitions with matching closed-price rows. Any other nonempty
                value filters to currently open price rows. The value is not
                whitespace-trimmed. This event endpoint uses hide_closed, not
                hide_closed_markets.
            class_: Optional comma-separated catalog class filter: core, prop, future,
                special. Values are case-sensitive, trimmed, and blank tokens are
                ignored. Valid values are OR-combined; class and family filters combine
                with AND. Unknown tokens are ignored, and an all-unknown or blank filter
                is absent. Uncatalogued markets use class=special for this filter.
            family: Optional comma-separated catalog family filter: moneyline, spread,
                total, team_total, player_ou, winning_margin, outright_winner,
                top_scorer, win_total, top_n_finish, make_cut, exact_result, other.
                Values are case-sensitive, trimmed, and blank tokens are ignored. Valid
                values are OR-combined; class and family filters combine with AND.
                Unknown tokens are ignored, and an all-unknown or blank filter is
                absent.
            include_counts: Set to 1 to add distinct matching enabled sportsbook
                coverage in book_count. Omitted or other values keep the legacy
                definition response.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/markets", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("hide_closed", q.boolean(hide_closed)),
                ("class", q.csv(class_)),
                ("family", q.csv(family)),
                ("include_counts", q.flag01(include_counts)),
            ],
            response_type=List[EventMarket],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def history(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketHistoryResponse]:
        """Get market price history for an event.

        Returns recorded price changes for the requested markets and sportsbooks,
        subject to your plan's historical-data access. Data can be available before,
        during, or after an event as prices are recorded. Each page is bounded by the
        requested limit. While `meta.has_more` is `true`, older rows are left to read:
        send the same request again with `cursor` set to `meta.next_cursor`. Each market
        is read on its own.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs to filter. Defaults to `1,2,3`; maximum 12. Filtered
                literally, so live IDs are not added automatically; pass `41,42,43,96`
                for in-play history (for example `1,2,3,41,42,43,96`).
            affiliate_ids: Optional comma-separated sportsbook ids, any number. Omitted
                means every sportsbook your plan includes; ids your plan does not
                include are left out. Repeated ids count once. Required with
                `main_line=true`, where it takes 1 to 3 ids, for example `19`
                (DraftKings), `19,23` (DraftKings and FanDuel), or `19,23,22`
                (DraftKings, FanDuel, and BetMGM).
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. The token is opaque, so pass it
                back unchanged. An invalid token, or one used with a different
                `main_line` setting, returns HTTP 400.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/history", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=MarketHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def history_all(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncIterator[MarketLinePriceHistory]:
        """Iterate over every item that `history()` returns, following the cursor from page
        to page.

        Takes the same arguments as `history()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs to filter. Defaults to `1,2,3`; maximum 12. Filtered
                literally, so live IDs are not added automatically; pass `41,42,43,96`
                for in-play history (for example `1,2,3,41,42,43,96`).
            affiliate_ids: Optional comma-separated sportsbook ids, any number. Omitted
                means every sportsbook your plan includes; ids your plan does not
                include are left out. Repeated ids count once. Required with
                `main_line=true`, where it takes 1 to 3 ids, for example `19`
                (DraftKings), `19,23` (DraftKings and FanDuel), or `19,23,22`
                (DraftKings, FanDuel, and BetMGM).
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. The token is opaque, so pass it
                back unchanged. An invalid token, or one used with a different
                `main_line` setting, returns HTTP 400.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate_async(
            lambda cursor: self.history(
                event_id,
                odds_format=odds_format,
                market_ids=market_ids,
                affiliate_ids=affiliate_ids,
                from_=from_,
                to=to,
                limit=limit,
                cursor=cursor,
                main_line=main_line,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.history or [],
            lambda page: dig(page.data, "meta", "next_cursor"),
            cursor,
        )

    async def opening(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_ids: Optional[IdList] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OpeningPricesResponse]:
        """Get opening prices for an event's markets.

        Get opening prices for an event's markets Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. Historical data requires Starter or higher and is constrained by the
        plan's history window. Returned events, score/state objects and odds cells are
        metered; use X-Datapoints and X-Datapoints-Breakdown for the actual response
        total.

        `GET /api/v2/events/{eventID}/markets/opening`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            market_ids: Market IDs, up to 12. Omit or leave blank for the default
                `1,2,3`; this endpoint does not use the sport-aware `1,2,3,563` default
                of the event price endpoints. More than 12 returns HTTP 400.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/opening", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_ids", q.csv(market_ids)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=OpeningPricesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def line_history(
        self,
        event_id: str,
        market_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        participant_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        line: Optional[Union[int, str]] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ChartResponse]:
        """Get line price chart data for a specific market.

        Returns time-series price data suitable for charting line movement. To chart one
        participant, first discover its public `participant_id` with `GET
        /api/v2/markets/participants` for the same event and market, then pass that
        value here. For totals (market `3`), discover the `TYPE_RESULT` Over and Under
        participants and request each side separately. Series are grouped by affiliate
        and can otherwise contain points for more than one participant.

        `GET /api/v2/events/{eventID}/markets/{marketID}/history`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            market_id: Market ID.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            participant_id: Filter by the public canonical `participant_id` returned by
                `GET /api/v2/markets/participants` for this event and market. For totals
                (market `3`), use the discovered `TYPE_RESULT` Over or Under participant
                ID; do not substitute the participant record `id`.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum points across all returned sportsbooks, default 1000. A value
                above 5000 returns up to 5000 points; zero, a negative number, or a
                non-numeric value uses 1000.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/markets/{}/history", event_id, market_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("participant_id", q.text(participant_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("line", q.text(line)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=ChartResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def price_history(
        self,
        *,
        market_line_price_ids: IdList,
        odds_format: Optional[OddsFormat] = None,
        from_: Optional[DateTimeInput] = None,
        to: Optional[DateTimeInput] = None,
        limit: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        main_line: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketHistoryResponse]:
        """Get price history for specific market line prices.

        Get price history for specific market line prices Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. Historical data requires Starter or higher and is constrained by the
        plan's history window. Returned history rows or chart points are metered;
        X-Datapoints reports the response total.

        `GET /api/v2/markets/history`

        Args:
            market_line_price_ids: Market line price IDs (max 50). A missing list, more
                than 50 entries, or any non-numeric or empty entry returns HTTP 400.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            from_: Inclusive lower timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            to: Inclusive upper timestamp bound in RFC3339. Invalid timestamps are
                ignored by the current handler; plan history/data-delay limits still
                apply.
            limit: Maximum rows across all requested IDs, newest first, default 1000. A
                value above 5000 returns up to 5000 rows; zero, a negative number, or a
                non-numeric value uses 1000. This route has no paging and its
                `meta.has_more` is always `false`: when `meta.count` equals your limit,
                use `from` and `to` to read the older rows.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            main_line: When `true`, return only history rows (or chart points) that were
                the sportsbook's main line when written: `is_main_line` = true on
                history rows, `m` = true on chart points. Sorted by time, each change of
                the line value for a participant is a main-line move at that timestamp.
                Default: false.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/markets/history",
            query=[
                ("market_line_price_ids", q.csv(market_line_price_ids)),
                ("odds_format", q.text(odds_format)),
                ("from", q.datetime(from_)),
                ("to", q.datetime(to)),
                ("limit", q.text(limit)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("main_line", q.boolean(main_line)),
            ],
            response_type=MarketHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def participants(
        self,
        *,
        event_id: str,
        market_ids: Optional[IdList] = None,
        participant_ids: Optional[IdList] = None,
        participant_type: Optional[ParticipantType] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketParticipantsResponse]:
        """Get market participants.

        Resolves market participants into normalized team, player or result identities,
        optionally constrained by event and market IDs. Use this endpoint to interpret
        participant_id values without retrieving prices. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/markets/participants`

        Args:
            event_id: Canonical V2 event ID that scopes participant discovery.
            market_ids: Market IDs. Defaults to `1,2,3` when omitted.
            participant_ids: Canonical participant IDs. An absent value leaves the
                participant filter unset; the listing parses at most 99 IDs.
            participant_type: Participant kind filter: TYPE_TEAM, TYPE_PLAYER or
                TYPE_RESULT. The short forms team, player and result work too. Other
                values are treated as no type filter.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/markets/participants",
            query=[
                ("event_id", q.text(event_id)),
                ("market_ids", q.csv(market_ids)),
                ("participant_ids", q.csv(participant_ids)),
                ("participant_type", q.text(participant_type)),
            ],
            response_type=MarketParticipantsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def delta(
        self,
        *,
        last_id: Union[int, str],
        odds_format: Optional[OddsFormat] = None,
        sport_id: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        market_ids: Optional[IdList] = None,
        event_id: Optional[str] = None,
        limit: Optional[int] = None,
        affiliate_visibility_token: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MarketDeltaResponse]:
        """Get market price changes since a given ID.

        Returns recorded changes to market line prices since the specified `last_id`. A
        `change_type: "liquidity"` row reports a recorded size change at unchanged odds.
        Its `price` equals its `previous_price`. This endpoint omits `liquidity_usd`.
        Read a scoped [current V2 price
        snapshot](https://docs.therundown.io/reference/data-model#price-object) for the
        latest size. Some [WebSocket size
        updates](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake)
        have no matching REST delta row.

        `GET /api/v2/markets/delta`

        Args:
            last_id: Return changes with ID greater than this value. On known zero-delay
                access, obtain a positive whole-integer initial cursor from
                `meta.delta_last_id` in a scoped v2 events snapshot that explicitly
                reports `X-Data-Delay-Seconds: 0`. Older cursors are not rejected for
                age; keep polling while `meta.has_more` is `true`. Do not use `0` as a
                fallback.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            sport_id: Filter by sport ID. A non-integer value returns HTTP 400. With
                `market_ids` omitted, the sport also selects the default market set.
            affiliate_ids: Sportsbook/affiliate IDs to filter. Common values include
                DraftKings (19), FanDuel (23), BetMGM (22), BookMaker (7), BetCRIS (9),
                Pinnacle (3), Polymarket US (31), Circa Sports (32), Bet105 (33), and
                Heritage Sports (34). Availability varies by sport and market.
            market_ids: Literal comma-separated market-ID filter, up to 12 IDs; more
                returns HTTP 400. Omit it for the default `1,2,3`, or `1,2,3,563` for
                soccer leagues and NHL when `sport_id` is set; the default does not add
                in-play IDs. To poll full-game core updates before and during play,
                include `1,2,3,41,42,43`; event snapshots expand `1,2,3` to include the
                in-play IDs.
            event_id: Filter by event ID.
            limit: Maximum returned delta rows. Default 1000; invalid or nonpositive
                values use 1000 and values above 5000 are capped.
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
            "/api/v2/markets/delta",
            query=[
                ("last_id", q.text(last_id)),
                ("odds_format", q.text(odds_format)),
                ("sport_id", q.text(sport_id)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("market_ids", q.csv(market_ids)),
                ("event_id", q.text(event_id)),
                ("limit", q.text(limit)),
                ("affiliate_visibility_token", q.text(affiliate_visibility_token)),
            ],
            response_type=MarketDeltaResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
