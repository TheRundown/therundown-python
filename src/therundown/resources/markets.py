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

        Lists all markets, with `class`, `family`, `scope`, `settlement`, `sports`, and
        `live`. Look up here what a market ID means. With several filters, a market must
        match all of them. An unknown sport ID gives an empty list. Call the API from
        your server, with your key in the `X-TheRundown-Key` header. The older `key`
        query parameter works too. Your plan decides which markets you get prices for:
        see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/markets`

        Args:
            class_: Values, in lower case: `core`, `prop`, `future`, `special`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            family: Values, in lower case: `moneyline`, `spread`, `total`, `team_total`,
                `player_ou`, `winning_margin`, `outright_winner`, `top_scorer`,
                `win_total`, `top_n_finish`, `make_cut`, `exact_result`, `other`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            scope: Values, in lower case: `game`, `team`, `player`, `competition`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`. Markets without a scope are
                left out.
            settlement: Values, in lower case: `event`, `tournament`, `season`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            sport_id: One sport ID. A sport that doesn't exist returns an empty list.
                `0`, a negative number, or text returns `400`.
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

        Lists the markets that the games of one sport have on one day, without prices.
        `offset` sets the time zone of the day. With `include_counts=1`, each market
        also has the number of games and sportsbooks that match your filters. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. Your plan decides which markets you get prices
        for: see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/sports/{sportID}/markets/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_ids: Market IDs, at most 12, and a repeated ID counts each time. More
                than 12 return `400`. Without it, you get all markets.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            hide_closed_markets: Set to `true` or `1` to list only markets that have an
                open price. Other values are ignored.
            include_counts: Set to `1` to add `event_count`, `open_event_count`, and
                `book_count` to each market. Other values are ignored, `true` too.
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

        Lists the markets that the games of one day have, grouped by sport. `offset`
        sets the time zone of the day. With `include_counts=1`, each market also has the
        number of games and sportsbooks, so you don't have to load the prices. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. Your plan decides which markets you get prices
        for: see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/sports/markets/{date}`

        Args:
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_ids: Market IDs, at most 12, and a repeated ID counts each time. More
                than 12 return `400`. Without it, you get all markets.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            hide_closed_markets: Set to `true` or `1` to list only markets that have an
                open price. Other values are ignored.
            include_counts: Set to `1` to add `event_count`, `open_event_count`, and
                `book_count` to each market. Other values are ignored, `true` too.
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

        Lists the markets that one event has. You can filter by participant, sportsbook,
        `class`, and `family`. With `include_counts=1`, each market also has the number
        of sportsbooks. A wrong `class` or `family` is ignored here, but `GET
        /api/v2/markets` answers it with `400`. Call the API from your server, with your
        key in the `X-TheRundown-Key` header. The older `key` query parameter works too.
        Your plan decides which sportsbooks, markets, and periods you get.

        `GET /api/v2/events/{eventID}/markets`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. More than 12 return `400`. Without it,
                you get all markets of the game, not only `1,2,3`.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has. `0`
                matches no sportsbook here.
            hide_closed: `true` lists only markets with an open price. `false` or no
                value also lists markets whose prices are closed. Every other value,
                such as `0` or `no`, works like `true`. On this route, the name is
                `hide_closed`, not `hide_closed_markets`.
            class_: Values, in lower case: `core`, `prop`, `future`, `special`. With
                several, a market needs one of them. With a second filter, it has to
                match both. Unknown values are ignored, and if none is left, the filter
                has no effect. Markets that aren't classified count as `special`.
            family: Values, in lower case: `moneyline`, `spread`, `total`, `team_total`,
                `player_ou`, `winning_margin`, `outright_winner`, `top_scorer`,
                `win_total`, `top_n_finish`, `make_cut`, `exact_result`, `other`. With
                several, a market needs one of them. With a second filter, it has to
                match both. Unknown values are ignored, and if none is left, the filter
                has no effect.
            include_counts: Set to `1` to add `book_count` to each market: how many
                sportsbooks have it. Other values are ignored, `true` too.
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
        before, during, or after the event. While `meta.has_more` is `true`, older rows
        are left to read: send the same request again with `cursor` set to
        `meta.next_cursor`. Each market is read on its own. `affiliate_ids` is optional
        and takes any number of sportsbook ids; omitted means every sportsbook your plan
        includes.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. The default is `1,2,3`. In-play IDs are
                not added: for prices from during the game, send them too, for example
                `1,2,3,41,42,43,96`.
            affiliate_ids: Sportsbook IDs, any number of them. Without it, you get every
                sportsbook in your plan. IDs outside your plan are left out, and a
                repeated ID counts once. With `main_line=true`, it is required and takes
                one to three IDs, for example `19,23`. If it is then missing, empty,
                `0`, or not a number, the answer is `400` with `affiliate_ids is
                required with main_line=true; pass 1 to 3 sportsbook ids`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. Send the token back unchanged. A
                wrong token, or one from a request with another `main_line` setting,
                returns `400`.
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
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. The default is `1,2,3`. In-play IDs are
                not added: for prices from during the game, send them too, for example
                `1,2,3,41,42,43,96`.
            affiliate_ids: Sportsbook IDs, any number of them. Without it, you get every
                sportsbook in your plan. IDs outside your plan are left out, and a
                repeated ID counts once. With `main_line=true`, it is required and takes
                one to three IDs, for example `19,23`. If it is then missing, empty,
                `0`, or not a number, the answer is `400` with `affiliate_ids is
                required with main_line=true; pass 1 to 3 sportsbook ids`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. Send the token back unchanged. A
                wrong token, or one from a request with another `main_line` setting,
                returns `400`.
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

        Returns the first recorded price of every line of an event, alternate lines
        included, but not which one was the main line. The spread of one NBA game at one
        sportsbook alone can have nearly 100 prices. For the moneyline, spread and total
        that a sportsbook opened with, use [`GET
        /api/v1/sports/{sportID}/openers/{date}`](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
        Call the API from your server, with your key in the `X-TheRundown-Key` header.

        `GET /api/v2/events/{eventID}/markets/opening`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. More than 12 return `400`. The default
                is `1,2,3`, also for soccer and the NHL.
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
            event_id: The `event_id` of the game, from any list of events.
            market_id: Market ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            participant_id: Only this participant, by its `participant_id` from `GET
                /api/v2/markets/participants`, not by the `id` there. For a total
                (market `3`), it is the ID of Over or of Under. On a player prop or a
                team total, one ID has both sides: pick one with `line`, or split the
                points by the first word of `l`.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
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

        Get price history for specific market line prices Call the API from your server,
        with your key in the `X-TheRundown-Key` header. The older `key` query parameter
        works too. You need the Starter plan or higher, and your plan decides how far
        back you can go. Each returned row or chart point costs one data point: the
        `X-Datapoints` header has the total.

        `GET /api/v2/markets/history`

        Args:
            market_line_price_ids: Market line price IDs (max 50). A missing list, more
                than 50 entries, or any non-numeric or empty entry returns HTTP 400.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows across all requested IDs, newest first, default 1000. A
                value above 5000 returns up to 5000 rows; zero, a negative number, or a
                non-numeric value uses 1000. This route has no paging and its
                `meta.has_more` is always `false`: when `meta.count` equals your limit,
                use `from` and `to` to read the older rows.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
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

        Lists the teams, players, or results (such as Over and Under) behind the
        participants of the events and markets you name, without prices. Call the API
        from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

        `GET /api/v2/markets/participants`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            market_ids: Market IDs. Defaults to `1,2,3` when omitted.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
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

        Returns the price changes that were saved after `last_id`, oldest first. A row
        with `change_type: "liquidity"` says that only the size of a price changed: its
        `price` equals its `previous_price`. The new size isn't in the row. Read it from
        the [current
        prices](https://docs.therundown.io/reference/data-model#price-object). Some size
        changes arrive only on the
        [WebSocket](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).

        `GET /api/v2/markets/delta`

        Args:
            last_id: Required. You get the changes after this ID. To begin, take
                `meta.delta_last_id` from a V2 list of events whose response has the
                header `X-Data-Delay-Seconds: 0`. After that, always send the one from
                the last answer. While `meta.has_more` is `true`, there is more to read,
                even after an empty answer. An ID never gets too old. Do not begin with
                `0`.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports. Text,
                or a list such as `2,4`, returns `400`, and `sport_ids` has no effect
                here. Without `market_ids`, the sport also decides which markets you
                get.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            market_ids: Market IDs, at most 12. More than 12 return `400`. The default
                is `1,2,3`, and with the `sport_id` of a soccer league or the NHL
                `1,2,3,563`. Unlike lists of events, this route adds no in-play IDs. For
                the full game before and during play, send `1,2,3,41,42,43`.
            event_id: Only changes of this game, by its `event_id`.
            limit: How many changes to return, 1000 by default. A value above 5000
                counts as 5000. A value below 1, or one that isn't a whole number,
                counts as 1000.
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

        Lists all markets, with `class`, `family`, `scope`, `settlement`, `sports`, and
        `live`. Look up here what a market ID means. With several filters, a market must
        match all of them. An unknown sport ID gives an empty list. Call the API from
        your server, with your key in the `X-TheRundown-Key` header. The older `key`
        query parameter works too. Your plan decides which markets you get prices for:
        see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/markets`

        Args:
            class_: Values, in lower case: `core`, `prop`, `future`, `special`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            family: Values, in lower case: `moneyline`, `spread`, `total`, `team_total`,
                `player_ou`, `winning_margin`, `outright_winner`, `top_scorer`,
                `win_total`, `top_n_finish`, `make_cut`, `exact_result`, `other`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            scope: Values, in lower case: `game`, `team`, `player`, `competition`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`. Markets without a scope are
                left out.
            settlement: Values, in lower case: `event`, `tournament`, `season`. With
                several, a market needs one of them. With a second filter, it has to
                match both. An unknown value returns `400`.
            sport_id: One sport ID. A sport that doesn't exist returns an empty list.
                `0`, a negative number, or text returns `400`.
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

        Lists the markets that the games of one sport have on one day, without prices.
        `offset` sets the time zone of the day. With `include_counts=1`, each market
        also has the number of games and sportsbooks that match your filters. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. Your plan decides which markets you get prices
        for: see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/sports/{sportID}/markets/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_ids: Market IDs, at most 12, and a repeated ID counts each time. More
                than 12 return `400`. Without it, you get all markets.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            hide_closed_markets: Set to `true` or `1` to list only markets that have an
                open price. Other values are ignored.
            include_counts: Set to `1` to add `event_count`, `open_event_count`, and
                `book_count` to each market. Other values are ignored, `true` too.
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

        Lists the markets that the games of one day have, grouped by sport. `offset`
        sets the time zone of the day. With `include_counts=1`, each market also has the
        number of games and sportsbooks, so you don't have to load the prices. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. Your plan decides which markets you get prices
        for: see [Sportsbooks and markets by
        plan](https://docs.therundown.io/rate-limits#sportsbooks-and-markets-by-plan).

        `GET /api/v2/sports/markets/{date}`

        Args:
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_ids: Market IDs, at most 12, and a repeated ID counts each time. More
                than 12 return `400`. Without it, you get all markets.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            hide_closed_markets: Set to `true` or `1` to list only markets that have an
                open price. Other values are ignored.
            include_counts: Set to `1` to add `event_count`, `open_event_count`, and
                `book_count` to each market. Other values are ignored, `true` too.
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

        Lists the markets that one event has. You can filter by participant, sportsbook,
        `class`, and `family`. With `include_counts=1`, each market also has the number
        of sportsbooks. A wrong `class` or `family` is ignored here, but `GET
        /api/v2/markets` answers it with `400`. Call the API from your server, with your
        key in the `X-TheRundown-Key` header. The older `key` query parameter works too.
        Your plan decides which sportsbooks, markets, and periods you get.

        `GET /api/v2/events/{eventID}/markets`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. More than 12 return `400`. Without it,
                you get all markets of the game, not only `1,2,3`.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
            affiliate_ids: Sportsbook IDs. Lists only markets that one of them has. `0`
                matches no sportsbook here.
            hide_closed: `true` lists only markets with an open price. `false` or no
                value also lists markets whose prices are closed. Every other value,
                such as `0` or `no`, works like `true`. On this route, the name is
                `hide_closed`, not `hide_closed_markets`.
            class_: Values, in lower case: `core`, `prop`, `future`, `special`. With
                several, a market needs one of them. With a second filter, it has to
                match both. Unknown values are ignored, and if none is left, the filter
                has no effect. Markets that aren't classified count as `special`.
            family: Values, in lower case: `moneyline`, `spread`, `total`, `team_total`,
                `player_ou`, `winning_margin`, `outright_winner`, `top_scorer`,
                `win_total`, `top_n_finish`, `make_cut`, `exact_result`, `other`. With
                several, a market needs one of them. With a second filter, it has to
                match both. Unknown values are ignored, and if none is left, the filter
                has no effect.
            include_counts: Set to `1` to add `book_count` to each market: how many
                sportsbooks have it. Other values are ignored, `true` too.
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
        before, during, or after the event. While `meta.has_more` is `true`, older rows
        are left to read: send the same request again with `cursor` set to
        `meta.next_cursor`. Each market is read on its own. `affiliate_ids` is optional
        and takes any number of sportsbook ids; omitted means every sportsbook your plan
        includes.

        `GET /api/v2/events/{eventID}/markets/history`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. The default is `1,2,3`. In-play IDs are
                not added: for prices from during the game, send them too, for example
                `1,2,3,41,42,43,96`.
            affiliate_ids: Sportsbook IDs, any number of them. Without it, you get every
                sportsbook in your plan. IDs outside your plan are left out, and a
                repeated ID counts once. With `main_line=true`, it is required and takes
                one to three IDs, for example `19,23`. If it is then missing, empty,
                `0`, or not a number, the answer is `400` with `affiliate_ids is
                required with main_line=true; pass 1 to 3 sportsbook ids`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. Send the token back unchanged. A
                wrong token, or one from a request with another `main_line` setting,
                returns `400`.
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
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. The default is `1,2,3`. In-play IDs are
                not added: for prices from during the game, send them too, for example
                `1,2,3,41,42,43,96`.
            affiliate_ids: Sportsbook IDs, any number of them. Without it, you get every
                sportsbook in your plan. IDs outside your plan are left out, and a
                repeated ID counts once. With `main_line=true`, it is required and takes
                one to three IDs, for example `19,23`. If it is then missing, empty,
                `0`, or not a number, the answer is `400` with `affiliate_ids is
                required with main_line=true; pass 1 to 3 sportsbook ids`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows on each page, default 1000. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Without `main_line`, the limit applies to each requested market,
                and one response carries at most 15,000 rows. With `main_line=true`, it
                applies to the whole response.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor` to read older rows. Send the token back unchanged. A
                wrong token, or one from a request with another `main_line` setting,
                returns `400`.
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

        Returns the first recorded price of every line of an event, alternate lines
        included, but not which one was the main line. The spread of one NBA game at one
        sportsbook alone can have nearly 100 prices. For the moneyline, spread and total
        that a sportsbook opened with, use [`GET
        /api/v1/sports/{sportID}/openers/{date}`](https://docs.therundown.io/guides/historical-odds#the-opening-and-closing-spread-and-total).
        Call the API from your server, with your key in the `X-TheRundown-Key` header.

        `GET /api/v2/events/{eventID}/markets/opening`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: Market IDs, at most 12. More than 12 return `400`. The default
                is `1,2,3`, also for soccer and the NHL.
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
            event_id: The `event_id` of the game, from any list of events.
            market_id: Market ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            participant_id: Only this participant, by its `participant_id` from `GET
                /api/v2/markets/participants`, not by the `id` there. For a total
                (market `3`), it is the ID of Over or of Under. On a player prop or a
                team total, one ID has both sides: pick one with `line`, or split the
                points by the first word of `l`.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`.
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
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

        Get price history for specific market line prices Call the API from your server,
        with your key in the `X-TheRundown-Key` header. The older `key` query parameter
        works too. You need the Starter plan or higher, and your plan decides how far
        back you can go. Each returned row or chart point costs one data point: the
        `X-Datapoints` header has the total.

        `GET /api/v2/markets/history`

        Args:
            market_line_price_ids: Market line price IDs (max 50). A missing list, more
                than 50 entries, or any non-numeric or empty entry returns HTTP 400.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Only rows from this time on, for example `2026-12-20T18:00:00Z`. A
                value in another form, a plain date too, is ignored. The history window
                and the delay of your plan still apply.
            to: Only rows up to this time, for example `2026-12-20T23:00:00Z`. A value
                in another form, a plain date too, is ignored. The history window and
                the delay of your plan still apply.
            limit: Maximum rows across all requested IDs, newest first, default 1000. A
                value above 5000 returns up to 5000 rows; zero, a negative number, or a
                non-numeric value uses 1000. This route has no paging and its
                `meta.has_more` is always `false`: when `meta.count` equals your limit,
                use `from` and `to` to read the older rows.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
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

        Lists the teams, players, or results (such as Over and Under) behind the
        participants of the events and markets you name, without prices. Call the API
        from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

        `GET /api/v2/markets/participants`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            market_ids: Market IDs. Defaults to `1,2,3` when omitted.
            participant_ids: Comma-separated `participant_id` values, for example of
                players. Only the first 99 count.
            participant_type: Only teams, players, or results: `TYPE_TEAM`,
                `TYPE_PLAYER`, or `TYPE_RESULT`. The short forms `team`, `player`, and
                `result` work too. Other values are ignored.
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

        Returns the price changes that were saved after `last_id`, oldest first. A row
        with `change_type: "liquidity"` says that only the size of a price changed: its
        `price` equals its `previous_price`. The new size isn't in the row. Read it from
        the [current
        prices](https://docs.therundown.io/reference/data-model#price-object). Some size
        changes arrive only on the
        [WebSocket](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).

        `GET /api/v2/markets/delta`

        Args:
            last_id: Required. You get the changes after this ID. To begin, take
                `meta.delta_last_id` from a V2 list of events whose response has the
                header `X-Data-Delay-Seconds: 0`. After that, always send the one from
                the last answer. While `meta.has_more` is `true`, there is more to read,
                even after an empty answer. An ID never gets too old. Do not begin with
                `0`.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            sport_id: One sport ID. Without it, you get the changes of all sports. Text,
                or a list such as `2,4`, returns `400`, and `sport_ids` has no effect
                here. Without `market_ids`, the sport also decides which markets you
                get.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            market_ids: Market IDs, at most 12. More than 12 return `400`. The default
                is `1,2,3`, and with the `sport_id` of a soccer league or the NHL
                `1,2,3,563`. Unlike lists of events, this route adds no in-play IDs. For
                the full game before and during play, send `1,2,3,41,42,43`.
            event_id: Only changes of this game, by its `event_id`.
            limit: How many changes to return, 1000 by default. A value above 5000
                counts as 5000. A value below 1, or one that isn't a whole number,
                counts as 1000.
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
