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

        Returns the futures of a sport, for example who wins a tournament or the season.
        Each event in the answer is a competition with its futures markets, prices, and
        results. The lists of games by date don't contain competitions. Futures are in
        early access, and you need the Ultra plan or higher. A competition has a start,
        `event_date`, and a day by which it must be decided, `settle_by`. It has no
        `teams` and no score. Its name is in `schedule.event_name`.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Start of the period, as a time such as `2026-12-20T18:00:00Z` or as
                `YYYY-MM-DD` (then `offset` sets when the day begins). You get the
                competitions whose `settle_by` is at or after it. The default is now.
                With `include_settled=true`, or with a `to` in the past, there is no
                start by default.
            to: End of the period, as a time or as `YYYY-MM-DD` (then the whole day
                counts, and `offset` sets when it begins). You get the competitions
                whose `event_date`, their start, is at or before it. Without it, there
                is no end.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Futures on one page, 50 by default. A value above 200 counts as 200.
                `0`, a negative number, or a value that isn't a whole number returns
                `400`.
            cursor: Page token. Leave it out for the first page. For the next one, send
                `meta.next_cursor` of the last answer unchanged.
            include_settled: Set to `true`, in lower case, to get settled markets too,
                with the result in `settlement`, and competitions that are finished or
                canceled. The list then has no start by default, so limit it with `from`
                and `to`.
            market_ids: IDs of futures markets, for example `1141`, the tournament
                winner. `GET /api/v2/markets?class=future` lists them all. Without it,
                you get every futures market. With IDs of game markets, the competitions
                come back without markets.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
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
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Start of the period, as a time such as `2026-12-20T18:00:00Z` or as
                `YYYY-MM-DD` (then `offset` sets when the day begins). You get the
                competitions whose `settle_by` is at or after it. The default is now.
                With `include_settled=true`, or with a `to` in the past, there is no
                start by default.
            to: End of the period, as a time or as `YYYY-MM-DD` (then the whole day
                counts, and `offset` sets when it begins). You get the competitions
                whose `event_date`, their start, is at or before it. Without it, there
                is no end.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Futures on one page, 50 by default. A value above 200 counts as 200.
                `0`, a negative number, or a value that isn't a whole number returns
                `400`.
            cursor: Page token. Leave it out for the first page. For the next one, send
                `meta.next_cursor` of the last answer unchanged.
            include_settled: Set to `true`, in lower case, to get settled markets too,
                with the result in `settlement`, and competitions that are finished or
                canceled. The list then has no start by default, so limit it with `from`
                and `to`.
            market_ids: IDs of futures markets, for example `1141`, the tournament
                winner. `GET /api/v2/markets?class=future` lists them all. Without it,
                you get every futures market. With IDs of game markets, the competitions
                come back without markets.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
                Default: false.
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

        Returns one competition with its futures markets, in the same form as `GET
        /api/v2/sports/{sportID}/futures`. It can have three more fields: `progress`,
        `leaders`, and `player_leaders`. Futures are in early access, and you need the
        Ultra plan or higher. `progress` is the current state of the competition: a golf
        leaderboard, the standings of a league, or the points table in Formula 1. It's
        updated separately from the prices.

        `GET /api/v2/sports/{sportID}/futures/{eventID}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: IDs of futures markets. Without it, you get every futures
                market.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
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

        Returns the futures of a sport, for example who wins a tournament or the season.
        Each event in the answer is a competition with its futures markets, prices, and
        results. The lists of games by date don't contain competitions. Futures are in
        early access, and you need the Ultra plan or higher. A competition has a start,
        `event_date`, and a day by which it must be decided, `settle_by`. It has no
        `teams` and no score. Its name is in `schedule.event_name`.

        `GET /api/v2/sports/{sportID}/futures`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Start of the period, as a time such as `2026-12-20T18:00:00Z` or as
                `YYYY-MM-DD` (then `offset` sets when the day begins). You get the
                competitions whose `settle_by` is at or after it. The default is now.
                With `include_settled=true`, or with a `to` in the past, there is no
                start by default.
            to: End of the period, as a time or as `YYYY-MM-DD` (then the whole day
                counts, and `offset` sets when it begins). You get the competitions
                whose `event_date`, their start, is at or before it. Without it, there
                is no end.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Futures on one page, 50 by default. A value above 200 counts as 200.
                `0`, a negative number, or a value that isn't a whole number returns
                `400`.
            cursor: Page token. Leave it out for the first page. For the next one, send
                `meta.next_cursor` of the last answer unchanged.
            include_settled: Set to `true`, in lower case, to get settled markets too,
                with the result in `settlement`, and competitions that are finished or
                canceled. The list then has no start by default, so limit it with `from`
                and `to`.
            market_ids: IDs of futures markets, for example `1141`, the tournament
                winner. `GET /api/v2/markets?class=future` lists them all. Without it,
                you get every futures market. With IDs of game markets, the competitions
                come back without markets.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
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
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            from_: Start of the period, as a time such as `2026-12-20T18:00:00Z` or as
                `YYYY-MM-DD` (then `offset` sets when the day begins). You get the
                competitions whose `settle_by` is at or after it. The default is now.
                With `include_settled=true`, or with a `to` in the past, there is no
                start by default.
            to: End of the period, as a time or as `YYYY-MM-DD` (then the whole day
                counts, and `offset` sets when it begins). You get the competitions
                whose `event_date`, their start, is at or before it. Without it, there
                is no end.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            limit: Futures on one page, 50 by default. A value above 200 counts as 200.
                `0`, a negative number, or a value that isn't a whole number returns
                `400`.
            cursor: Page token. Leave it out for the first page. For the next one, send
                `meta.next_cursor` of the last answer unchanged.
            include_settled: Set to `true`, in lower case, to get settled markets too,
                with the result in `settlement`, and competitions that are finished or
                canceled. The list then has no start by default, so limit it with `from`
                and `to`.
            market_ids: IDs of futures markets, for example `1141`, the tournament
                winner. `GET /api/v2/markets?class=future` lists them all. Without it,
                you get every futures market. With IDs of game markets, the competitions
                come back without markets.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
                Default: false.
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

        Returns one competition with its futures markets, in the same form as `GET
        /api/v2/sports/{sportID}/futures`. It can have three more fields: `progress`,
        `leaders`, and `player_leaders`. Futures are in early access, and you need the
        Ultra plan or higher. `progress` is the current state of the competition: a golf
        leaderboard, the standings of a league, or the points table in Formula 1. It's
        updated separately from the prices.

        `GET /api/v2/sports/{sportID}/futures/{eventID}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_ids: IDs of futures markets. Without it, you get every futures
                market.
            affiliate_ids: Comma-separated [sportsbook
                IDs](https://docs.therundown.io/reference/sportsbooks), for example
                `19,23` for DraftKings and FanDuel. In V2 lists of events, single
                events, and their opening and closing lines, `0` returns games and
                scores without prices.
            line_scope: `all` returns every line. `main` returns only main lines, closed
                ones too. Default: all.
            include_live: Futures usually have no in-play version, so this rarely
                changes anything. `false`, in lower case, keeps the API from adding
                in-play market IDs. Default: true.
            hide_closed: `true` leaves closed prices out. `false` or no value keeps
                them. Every other value, such as `0` or `no`, leaves them out too.
                Whether the list has settled futures is up to `include_settled`.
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
