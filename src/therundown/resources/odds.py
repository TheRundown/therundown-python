# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Best prices, consensus, +EV (positive expected value), steamers, outliers, sample odds and same-book parlay prices."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Union

from .. import _query as q
from .._query import DateInput, IdList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    BestPriceResponse,
    BestPricesResponse,
    BulkConsensusResponse,
    ConsensusResponse,
    DislocationsResponse,
    OddsSampleResponse,
    OutlierResponse,
    ParlayBookRequest,
    ParlayBookResponse,
    SteamerResponse,
)
from ..types import (
    DevigMethod,
    DislocationSort,
    OddsFormat,
    TotalSide,
    VenueType,
)

__all__ = ["Odds", "AsyncOdds"]


class Odds(SyncResource):
    """Best prices, consensus, +EV (positive expected value), steamers, outliers, sample
    odds and same-book parlay prices.

    Reach it as `client.odds`.
    """

    def best_line(
        self,
        *,
        event_id: str,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPriceResponse]:
        """Get best price.

        Returns the best open price for one market of one game, and in `all` every
        matching price, best first. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}`.

        `GET /api/v2/odds/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. Without it, the route looks at the full
                game (`0`). A market on a part of the game needs its own period: for the
                first-half moneyline (`market_id=4`), send `1`. For a game in progress,
                leave `period_id` out: when the route finds no open price, it answers
                from the in-play version of the market. With `period_id`, even `0` or an
                empty value, it looks only at that period.
            participant_id: Only this team, player, or result. Without it, all are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog. On a player prop or a team total, one ID has both
                the over and the under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, `best` can still be the other side, so pick the side with `line`
                instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`, and on a player prop or a team total `line` too. A
                value above 100 counts as 100. A value below 1, or one that isn't a
                whole number, counts as 25.
            include_live: Set it to `false` to leave out in-play prices. By default,
                when the route finds no open price and the request has no `period_id`,
                it answers from the in-play version of the market. An answer never mixes
                the two. Each price names its own `market_id` and `period_id`, and
                `meta.warnings` says when the in-play version was used. The limits of
                your plan and all other filters still apply.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/best-line",
            query=[
                ("event_id", q.text(event_id)),
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=BestPriceResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def best_line_for_event(
        self,
        event_id: str,
        *,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPriceResponse]:
        """Get best price for an event.

        Returns the best open price for one market of one game, and in `all` every
        matching price, best first. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}`.

        `GET /api/v2/events/{eventID}/odds/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. Without it, the route looks at the full
                game (`0`). A market on a part of the game needs its own period: for the
                first-half moneyline (`market_id=4`), send `1`. For a game in progress,
                leave `period_id` out: when the route finds no open price, it answers
                from the in-play version of the market. With `period_id`, even `0` or an
                empty value, it looks only at that period.
            participant_id: Only this team, player, or result. Without it, all are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog. On a player prop or a team total, one ID has both
                the over and the under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, `best` can still be the other side, so pick the side with `line`
                instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`, and on a player prop or a team total `line` too. A
                value above 100 counts as 100. A value below 1, or one that isn't a
                whole number, counts as 25.
            include_live: Set it to `false` to leave out in-play prices. By default,
                when the route finds no open price and the request has no `period_id`,
                it answers from the in-play version of the market. An answer never mixes
                the two. Each price names its own `market_id` and `period_id`, and
                `meta.warnings` says when the in-play version was used. The limits of
                your plan and all other filters still apply.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/best-line", event_id),
            query=[
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=BestPriceResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def best_lines(
        self,
        sport_id: int,
        date: DateInput,
        *,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        include_all: Optional[bool] = None,
        all_limit: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPricesResponse]:
        """Get best prices by sport and date.

        Returns the best open price of every team, player, or result in one market, for
        all games of a sport on one day. On a player prop or a team total, the over and
        the under of a player or team share one row. With `include_all=true`, each row
        lists the next best prices too. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed.

        `GET /api/v2/sports/{sportID}/odds/best-lines/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. The default, `0`, is the full game. A
                market on a part of the game needs its own period: for the first-half
                moneyline (`market_id=4`), send `1`. For games in progress, ask for the
                in-play market with its period, for example `market_id=41` and
                `period_id=7`.
            participant_id: Only this team, player, or result, in every game of the day.
                On a player prop or a team total, one ID has both the over and the
                under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, the over and the under share one row, and `best` can be either,
                so pick the side with `line` instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked, by the better number first, then by price.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            include_all: Set to `true` to list the next best prices under each row too.
                `all_limit` sets how many. Default: false.
            all_limit: How many ranked prices each row lists with `include_all=true`, 5
                by default. A value above 25 counts as 25. A value below 1, or one that
                isn't a whole number, counts as 5.
            sample_limit: How many prices the route reads before it looks for the best
                ones, 10000 by default. It starts with the earliest games. If the number
                is too small, the latest games are missing, without a warning, and the
                last game can have a wrong best price. So send 20000 with
                `include_alternates=true`. A value above 20000 counts as 20000. A value
                below 1, or one that isn't a whole number, counts as 10000.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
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
            path("/api/v2/sports/{}/odds/best-lines/{}", sport_id, q.date(date)),
            query=[
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include_all", q.boolean(include_all)),
                ("all_limit", q.text(all_limit)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
                ("offset", q.text(offset)),
            ],
            response_type=BestPricesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def consensus(
        self,
        *,
        event_id: str,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConsensusResponse]:
        """Get fair-value consensus.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/odds/consensus`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: true.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/consensus",
            query=[
                ("event_id", q.text(event_id)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
            ],
            response_type=ConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def consensus_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConsensusResponse]:
        """Get event fair-value consensus.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/events/{eventID}/odds/consensus`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: true.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/consensus", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
            ],
            response_type=ConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def consensus_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BulkConsensusResponse]:
        """Get fair-value consensus by sport and date.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/sports/{sportID}/odds/consensus/{date}`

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
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: false.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            sample_limit: How many prices the route reads, 10000 by default. It starts
                with the earliest games. If the number is too small, the latest games
                are missing, without a warning. So send 20000 with
                `include_alternates=true`. A value above 20000 counts as 20000. A value
                below 1, or one that isn't a whole number, counts as 10000.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/consensus/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=BulkConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def dislocations(
        self,
        *,
        event_id: str,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices by event ID.

        Pass `event_id` in the query to compare the prices for one game. A price has
        [+EV](https://docs.therundown.io/guides/plus-ev) when it pays more than the
        [fair odds](https://docs.therundown.io/guides/fair-value-consensus). The API
        ranks prices by probability edge unless you set `sort=ev` for expected return or
        `sort=profit` for estimated profit in dollars. Set `venue_type=sportsbook` for
        sportsbooks or `venue_type=all` to include them alongside exchanges.

        `GET /api/v2/odds/dislocations`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/dislocations",
            query=[
                ("event_id", q.text(event_id)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def dislocations_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices for one event.

        Pass `eventID` in the path. You get the same +EV prices as a [request with
        `event_id` in the
        query](https://docs.therundown.io/api-reference/generated/v2-odds/get-ev). A
        price has [+EV](https://docs.therundown.io/guides/plus-ev) when it pays more
        than the [fair odds](https://docs.therundown.io/guides/fair-value-consensus).
        The API ranks prices by probability edge unless you set `sort=ev` for expected
        return or `sort=profit` for estimated profit in dollars.

        `GET /api/v2/events/{eventID}/odds/dislocations`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/dislocations", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def dislocations_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        offset: Optional[int] = None,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices by sport and date.

        Compare prematch prices for all games on one date. Set `offset` to choose when
        the day starts. A price has [+EV](https://docs.therundown.io/guides/plus-ev)
        when it pays more than the [fair
        odds](https://docs.therundown.io/guides/fair-value-consensus). The API ranks
        prices by probability edge unless you set `sort=ev` for expected return or
        `sort=profit` for estimated profit in dollars. Set `venue_type=sportsbook` for
        sportsbooks or `venue_type=all` to include them alongside exchanges.

        `GET /api/v2/sports/{sportID}/odds/dislocations/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            sample_limit: Has no effect on this route. Use `limit` to cap the number of
                rows.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/dislocations/{}", sport_id, q.date(date)),
            query=[
                ("offset", q.text(offset)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def sample(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OddsSampleResponse]:
        """Get a fixed V2 odds showcase sample.

        Returns a fixed sample: the odds of one game in the V2 format, so you can see
        what the API has. You need a valid key (`X-TheRundown-Key` header, or the older
        `key` query parameter). The request uses no data points, so the response has no
        `X-Datapoints` header. A Free key can load it even after it has used up its data
        points for the day or the month.

        `GET /api/v2/odds/sample`

        Args:
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/sample",
            response_type=OddsSampleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def steamers(
        self,
        *,
        sport_id: int,
        odds_format: Optional[OddsFormat] = None,
        date: Optional[str] = None,
        offset: Optional[int] = None,
        window_minutes: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SteamerResponse]:
        """Get steamers.

        Returns the open prices that moved most in the last `window_minutes`. A move is
        the change in the chance of winning that the price stands for. Send your key in
        the `X-TheRundown-Key` header (recommended) or as the `key` query parameter.
        Your plan decides which sportsbooks, player props, and in-play periods you get,
        and how much the data is delayed. Every plan can use this route. Each row costs
        one data point. The biggest move (`move_bps`) comes first, and between equal
        moves the newest.

        `GET /api/v2/odds/steamers`

        Args:
            sport_id: The sport ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            date: The day, as `YYYY-MM-DD`. Without it, you get today. `offset` sets
                when the day begins. Without `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: How many minutes to look back, 5 by default. A value above
                120 counts as 120. A value below 1, or one that isn't a whole number,
                counts as 5.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/steamers",
            query=[
                ("sport_id", q.text(sport_id)),
                ("odds_format", q.text(odds_format)),
                ("date", q.text(date)),
                ("offset", q.text(offset)),
                ("window_minutes", q.text(window_minutes)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
            ],
            response_type=SteamerResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def steamers_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        window_minutes: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SteamerResponse]:
        """Get steamers by sport and date.

        Returns the open prices that moved most in the last `window_minutes`. A move is
        the change in the chance of winning that the price stands for. Send your key in
        the `X-TheRundown-Key` header (recommended) or as the `key` query parameter.
        Your plan decides which sportsbooks, player props, and in-play periods you get,
        and how much the data is delayed. Every plan can use this route. Each row costs
        one data point. The biggest move (`move_bps`) comes first, and between equal
        moves the newest.

        `GET /api/v2/sports/{sportID}/odds/steamers/{date}`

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
            window_minutes: How many minutes to look back, 5 by default. A value above
                120 counts as 120. A value below 1, or one that isn't a whole number,
                counts as 5.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/steamers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("window_minutes", q.text(window_minutes)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
            ],
            response_type=SteamerResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def outliers(
        self,
        *,
        sport_id: int,
        affiliate_id: int,
        odds_format: Optional[OddsFormat] = None,
        date: Optional[str] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        min_peers: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OutlierResponse]:
        """Get outliers.

        Shows where the open prices of one sportsbook differ from the average of the
        other sportsbooks. Send your key in the `X-TheRundown-Key` header (recommended)
        or as the `key` query parameter. Your plan decides which sportsbooks, player
        props, and in-play periods you get, and how much the data is delayed. Every plan
        can use this route, within its history window. Each row costs one data point.
        The average is taken from the prices as they are, with the sportsbooks' margin
        in them.

        `GET /api/v2/odds/outliers`

        Args:
            sport_id: The sport ID. Required.
            affiliate_id: The sportsbook whose prices you want to compare with the
                others, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            date: The day, as `YYYY-MM-DD`. Without it, you get today. `offset` sets
                when the day begins. Without `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: The market to look at, by its ID. Without it, the route looks at
                all markets, alternate lines included, and the filters for period,
                participant, and line have no effect.
            period_id: Period of the market, used only with `market_id`. Without it, or
                with an invalid value, the route uses the full game (`0`). A market on a
                part of the game needs its own period: for the first-half moneyline
                (`market_id=4`), send `1`. Default: 0.
            participant_id: Only this team, player, or result. `0` or no value means
                all. Works only with `market_id`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all. Works only with `market_id`.
            market_participant_id: Only this team, player, or result in one game, by the
                `market_participant_id` it has at this sportsbook. Works only with
                `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Works only with `market_id`.
            include_alternates: Set to `true` to look at alternate lines too. Works only
                with `market_id`: without it, they are always included. Has no effect
                when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            min_peers: How many other sportsbooks need a price, 2 by default. A value
                below 1, or one that isn't a whole number, counts as 2. With only two,
                one odd price moves the average a lot, and such rows often come first.
                Send 5 or more for a steadier comparison.
            sample_limit: How many prices of the sportsbook the route reads before it
                ranks them, 1000 by default. With a small number, rows can be missing. A
                value above 5000 counts as 5000. A value below 1, or one that isn't a
                whole number, counts as 1000.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/odds/outliers",
            query=[
                ("sport_id", q.text(sport_id)),
                ("affiliate_id", q.text(affiliate_id)),
                ("odds_format", q.text(odds_format)),
                ("date", q.text(date)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("min_peers", q.text(min_peers)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=OutlierResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def outliers_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        affiliate_id: int,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        min_peers: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OutlierResponse]:
        """Get outliers by sport and date.

        Shows where the open prices of one sportsbook differ from the average of the
        other sportsbooks. Send your key in the `X-TheRundown-Key` header (recommended)
        or as the `key` query parameter. Your plan decides which sportsbooks, player
        props, and in-play periods you get, and how much the data is delayed. Every plan
        can use this route, within its history window. Each row costs one data point.
        The average is taken from the prices as they are, with the sportsbooks' margin
        in them.

        `GET /api/v2/sports/{sportID}/odds/outliers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            affiliate_id: The sportsbook whose prices you want to compare with the
                others, by its ID. Required.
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
            market_id: The market to look at, by its ID. Without it, the route looks at
                all markets, alternate lines included, and the filters for period,
                participant, and line have no effect.
            period_id: Period of the market, used only with `market_id`. Without it, or
                with an invalid value, the route uses the full game (`0`). A market on a
                part of the game needs its own period: for the first-half moneyline
                (`market_id=4`), send `1`. Default: 0.
            participant_id: Only this team, player, or result. `0` or no value means
                all. Works only with `market_id`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all. Works only with `market_id`.
            market_participant_id: Only this team, player, or result in one game, by the
                `market_participant_id` it has at this sportsbook. Works only with
                `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Works only with `market_id`.
            include_alternates: Set to `true` to look at alternate lines too. Works only
                with `market_id`: without it, they are always included. Has no effect
                when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            min_peers: How many other sportsbooks need a price, 2 by default. A value
                below 1, or one that isn't a whole number, counts as 2. With only two,
                one odd price moves the average a lot, and such rows often come first.
                Send 5 or more for a steadier comparison.
            sample_limit: How many prices of the sportsbook the route reads before it
                ranks them, 1000 by default. With a small number, rows can be missing. A
                value above 5000 counts as 5000. A value below 1, or one that isn't a
                whole number, counts as 1000.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/outliers/{}", sport_id, q.date(date)),
            query=[
                ("affiliate_id", q.text(affiliate_id)),
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("min_peers", q.text(min_peers)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=OutlierResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def parlay_book(
        self,
        body: Union[ParlayBookRequest, Mapping[str, Any]],
        *,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ParlayBookResponse]:
        """Find a same-book parlay price.

        Returns the combined price of a parlay at each sportsbook that has all of its
        legs open. It's the product of the single prices. The API places no bet, and the
        sportsbook may not accept this parlay. Send your key in the `X-TheRundown-Key`
        header (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. Every plan can use this route. A request needs 2 to 25 legs. Each
        sportsbook in the answer costs one data point.

        `POST /api/v2/odds/parlay-book`

        Args:
            body: The request body: the model, or a plain dict of the same shape.
            affiliate_ids: Sportsbook IDs. You rarely need it, because the request body
                has `affiliate_ids` too. If you send both, only sportsbooks in both
                lists count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "POST",
            "/api/v2/odds/parlay-book",
            query=[
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            body=body,
            response_type=ParlayBookResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def best_parlay_book(
        self,
        body: Union[ParlayBookRequest, Mapping[str, Any]],
        *,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ParlayBookResponse]:
        """Find a same-book parlay price (alias).

        Returns the combined price of a parlay at each sportsbook that has all of its
        legs open. It's the product of the single prices. The API places no bet, and the
        sportsbook may not accept this parlay. Send your key in the `X-TheRundown-Key`
        header (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. Every plan can use this route. A request needs 2 to 25 legs. Each
        sportsbook in the answer costs one data point.

        `POST /api/v2/parlays/best-book`

        Args:
            body: The request body: the model, or a plain dict of the same shape.
            affiliate_ids: Sportsbook IDs. You rarely need it, because the request body
                has `affiliate_ids` too. If you send both, only sportsbooks in both
                lists count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "POST",
            "/api/v2/parlays/best-book",
            query=[
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            body=body,
            response_type=ParlayBookResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncOdds(AsyncResource):
    """Best prices, consensus, +EV (positive expected value), steamers, outliers, sample
    odds and same-book parlay prices.

    Reach it as `client.odds` on an `AsyncTheRundown`.
    """

    async def best_line(
        self,
        *,
        event_id: str,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPriceResponse]:
        """Get best price.

        Returns the best open price for one market of one game, and in `all` every
        matching price, best first. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}`.

        `GET /api/v2/odds/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. Without it, the route looks at the full
                game (`0`). A market on a part of the game needs its own period: for the
                first-half moneyline (`market_id=4`), send `1`. For a game in progress,
                leave `period_id` out: when the route finds no open price, it answers
                from the in-play version of the market. With `period_id`, even `0` or an
                empty value, it looks only at that period.
            participant_id: Only this team, player, or result. Without it, all are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog. On a player prop or a team total, one ID has both
                the over and the under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, `best` can still be the other side, so pick the side with `line`
                instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`, and on a player prop or a team total `line` too. A
                value above 100 counts as 100. A value below 1, or one that isn't a
                whole number, counts as 25.
            include_live: Set it to `false` to leave out in-play prices. By default,
                when the route finds no open price and the request has no `period_id`,
                it answers from the in-play version of the market. An answer never mixes
                the two. Each price names its own `market_id` and `period_id`, and
                `meta.warnings` says when the in-play version was used. The limits of
                your plan and all other filters still apply.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/best-line",
            query=[
                ("event_id", q.text(event_id)),
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=BestPriceResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def best_line_for_event(
        self,
        event_id: str,
        *,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        include_live: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPriceResponse]:
        """Get best price for an event.

        Returns the best open price for one market of one game, and in `all` every
        matching price, best first. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. You need the Starter plan or higher. Other keys get `403`:
        `{"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}`.

        `GET /api/v2/events/{eventID}/odds/best-line`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. Without it, the route looks at the full
                game (`0`). A market on a part of the game needs its own period: for the
                first-half moneyline (`market_id=4`), send `1`. For a game in progress,
                leave `period_id` out: when the route finds no open price, it answers
                from the in-play version of the market. With `period_id`, even `0` or an
                empty value, it looks only at that period.
            participant_id: Only this team, player, or result. Without it, all are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog. On a player prop or a team total, one ID has both
                the over and the under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, `best` can still be the other side, so pick the side with `line`
                instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`, and on a player prop or a team total `line` too. A
                value above 100 counts as 100. A value below 1, or one that isn't a
                whole number, counts as 25.
            include_live: Set it to `false` to leave out in-play prices. By default,
                when the route finds no open price and the request has no `period_id`,
                it answers from the in-play version of the market. An answer never mixes
                the two. Each price names its own `market_id` and `period_id`, and
                `meta.warnings` says when the in-play version was used. The limits of
                your plan and all other filters still apply.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/best-line", event_id),
            query=[
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
                ("include_live", q.boolean(include_live)),
            ],
            response_type=BestPriceResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def best_lines(
        self,
        sport_id: int,
        date: DateInput,
        *,
        market_id: int,
        odds_format: Optional[OddsFormat] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        include_all: Optional[bool] = None,
        all_limit: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BestPricesResponse]:
        """Get best prices by sport and date.

        Returns the best open price of every team, player, or result in one market, for
        all games of a sport on one day. On a player prop or a team total, the over and
        the under of a player or team share one row. With `include_all=true`, each row
        lists the next best prices too. Send your key in the `X-TheRundown-Key` header
        (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed.

        `GET /api/v2/sports/{sportID}/odds/best-lines/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            market_id: The market to compare, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            period_id: Period of the market. The default, `0`, is the full game. A
                market on a part of the game needs its own period: for the first-half
                moneyline (`market_id=4`), send `1`. For games in progress, ask for the
                in-play market with its period, for example `market_id=41` and
                `period_id=7`.
            participant_id: Only this team, player, or result, in every game of the day.
                On a player prop or a team total, one ID has both the over and the
                under: pick one with `line`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only the prices with this `market_participant_id`.
                Every sportsbook has its own numbers, so you get only one sportsbook. To
                compare sportsbooks, use `participant_id`.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back. On a player prop or a team
                total, the over and the under share one row, and `best` can be either,
                so pick the side with `line` instead.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Without it, the main lines are
                ranked, by the better number first, then by price.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            include_all: Set to `true` to list the next best prices under each row too.
                `all_limit` sets how many. Default: false.
            all_limit: How many ranked prices each row lists with `include_all=true`, 5
                by default. A value above 25 counts as 25. A value below 1, or one that
                isn't a whole number, counts as 5.
            sample_limit: How many prices the route reads before it looks for the best
                ones, 10000 by default. It starts with the earliest games. If the number
                is too small, the latest games are missing, without a warning, and the
                last game can have a wrong best price. So send 20000 with
                `include_alternates=true`. A value above 20000 counts as 20000. A value
                below 1, or one that isn't a whole number, counts as 10000.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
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
            path("/api/v2/sports/{}/odds/best-lines/{}", sport_id, q.date(date)),
            query=[
                ("market_id", q.text(market_id)),
                ("odds_format", q.text(odds_format)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("include_all", q.boolean(include_all)),
                ("all_limit", q.text(all_limit)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
                ("offset", q.text(offset)),
            ],
            response_type=BestPricesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def consensus(
        self,
        *,
        event_id: str,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConsensusResponse]:
        """Get fair-value consensus.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/odds/consensus`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: true.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/consensus",
            query=[
                ("event_id", q.text(event_id)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
            ],
            response_type=ConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def consensus_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConsensusResponse]:
        """Get event fair-value consensus.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/events/{eventID}/odds/consensus`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: true.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/consensus", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
            ],
            response_type=ConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def consensus_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        include_books: Optional[bool] = None,
        include_exchanges: Optional[bool] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[BulkConsensusResponse]:
        """Get fair-value consensus by sport and date.

        Returns the fair value of markets with two sides, before the start of a game:
        each side's chance of winning without the sportsbooks' margin, and the price
        that fits it. It's the average of several sportsbooks. Exchanges don't count,
        but the answer shows how their prices compare with it. Use it for moneylines,
        spreads, and totals, not for player props or team totals. A sportsbook counts
        only if it has a price on both sides and a margin of at most 15%.

        `GET /api/v2/sports/{sportID}/odds/consensus/{date}`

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
            market_id: A pre-match market with two sides. The default is `1`, the
                moneyline. An in-play market returns `400`.
            period_id: Period of the market. Without it, or with an invalid value, the
                route uses the full game (`0`). A market on a part of the game needs its
                own period: for the first-half moneyline (`market_id=4`), send `1`.
                Default: 0.
            line: Exact line to match, such as `214.5` for a total. Leave it out on a
                spread: the two teams have different lines, such as `+4.5` and `-4.5`,
                so one of them is missing and there is no fair value. To get every
                number of a spread, send `include_alternates=true`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            include_books: Whether to list the sportsbooks that the fair value uses, and
                why others were left out. Default: false.
            include_exchanges: Whether to compare the prices of exchanges with the fair
                value too. The fair value itself never uses exchange prices. Default:
                true.
            participant_id: Has no effect on this route. A consensus always compares all
                sides of the market.
            participant_type: Has no effect on this route. A consensus always compares
                all sides of the market.
            market_participant_id: Has no effect on this route. A consensus always
                compares all sides of the market.
            side: Has no effect on this route. A consensus always compares all sides of
                the market.
            sample_limit: How many prices the route reads, 10000 by default. It starts
                with the earliest games. If the number is too small, the latest games
                are missing, without a warning. So send 20000 with
                `include_alternates=true`. A value above 20000 counts as 20000. A value
                below 1, or one that isn't a whole number, counts as 10000.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/consensus/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("include_books", q.boolean(include_books)),
                ("include_exchanges", q.boolean(include_exchanges)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=BulkConsensusResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def dislocations(
        self,
        *,
        event_id: str,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices by event ID.

        Pass `event_id` in the query to compare the prices for one game. A price has
        [+EV](https://docs.therundown.io/guides/plus-ev) when it pays more than the
        [fair odds](https://docs.therundown.io/guides/fair-value-consensus). The API
        ranks prices by probability edge unless you set `sort=ev` for expected return or
        `sort=profit` for estimated profit in dollars. Set `venue_type=sportsbook` for
        sportsbooks or `venue_type=all` to include them alongside exchanges.

        `GET /api/v2/odds/dislocations`

        Args:
            event_id: The `event_id` of the game, from any list of events. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/dislocations",
            query=[
                ("event_id", q.text(event_id)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def dislocations_for_event(
        self,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices for one event.

        Pass `eventID` in the path. You get the same +EV prices as a [request with
        `event_id` in the
        query](https://docs.therundown.io/api-reference/generated/v2-odds/get-ev). A
        price has [+EV](https://docs.therundown.io/guides/plus-ev) when it pays more
        than the [fair odds](https://docs.therundown.io/guides/fair-value-consensus).
        The API ranks prices by probability edge unless you set `sort=ev` for expected
        return or `sort=profit` for estimated profit in dollars.

        `GET /api/v2/events/{eventID}/odds/dislocations`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/odds/dislocations", event_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def dislocations_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        offset: Optional[int] = None,
        odds_format: Optional[OddsFormat] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        venue_type: Optional[VenueType] = None,
        min_edge_bps: Optional[int] = None,
        min_liquidity_usd: Optional[float] = None,
        sort: Optional[DislocationSort] = None,
        devig: Optional[DevigMethod] = None,
        min_books: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DislocationsResponse]:
        """Get +EV (positive expected value) prices by sport and date.

        Compare prematch prices for all games on one date. Set `offset` to choose when
        the day starts. A price has [+EV](https://docs.therundown.io/guides/plus-ev)
        when it pays more than the [fair
        odds](https://docs.therundown.io/guides/fair-value-consensus). The API ranks
        prices by probability edge unless you set `sort=ev` for expected return or
        `sort=profit` for estimated profit in dollars. Set `venue_type=sportsbook` for
        sportsbooks or `venue_type=all` to include them alongside exchanges.

        `GET /api/v2/sports/{sportID}/odds/dislocations/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
                `posted_price` always stays American. `posted_decimal` and
                `posted_implied_probability` give the same price in the other two forms.
            market_id: A pre-match market. Without it, the route looks at all of them:
                moneyline, spread, total, halves, quarters, team totals, player props,
                and three-way. An in-play market returns `400`.
            period_id: The period of the market. `0` is the full game. Without it, the
                route looks at all pre-match periods. An in-play period returns `400`.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. On
                a player prop or a team total, the line names the side too: `Over 25.5`,
                `Under 25.5`, `Yes`, or `No`. The number alone finds nothing there. If
                you write the URL yourself, send `Over%2025.5`, `%2B3.5`, or `%2B0`.
            include_alternates: Set to `true` to look at alternate lines too. Has no
                effect when you send `line`. Default: false.
            affiliate_ids: Sportsbook IDs. Keeps only the rows of these sportsbooks and
                exchanges. The fair value still comes from every eligible sportsbook, so
                you can ask for one exchange alone.
            venue_type: Whose prices to compare with the fair value: `exchange`
                (default), `sportsbook`, or `all`. An unknown value returns `400`.
            min_edge_bps: The smallest difference in probability to list, in hundredths
                of a percentage point: `50`, the default, is half a percentage point.
                Takes whole numbers from 0; anything else returns `400`.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: What comes first: the largest difference (`edge`, the default), the
                highest expected value (`ev`), or the highest estimated profit
                (`profit`). An unknown value returns `400`.
            devig: How to take the sportsbook's margin out of its prices. An unknown
                value returns `400`. Default: power.
            min_books: How many independent sportsbooks a consensus needs, 3 by default.
                A value above 20 counts as 20. A value below 3, or one that isn't a
                whole number, counts as 3.
            sample_limit: Has no effect on this route. Use `limit` to cap the number of
                rows.
            limit: How many rows to return, 250 by default. A value above 1000 counts as
                1000. A value below 1, or one that isn't a whole number, counts as 250.
                `meta.as_of` is the newest of all matching rows, also the ones past the
                limit.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/dislocations/{}", sport_id, q.date(date)),
            query=[
                ("offset", q.text(offset)),
                ("odds_format", q.text(odds_format)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("venue_type", q.text(venue_type)),
                ("min_edge_bps", q.text(min_edge_bps)),
                ("min_liquidity_usd", q.text(min_liquidity_usd)),
                ("sort", q.text(sort)),
                ("devig", q.text(devig)),
                ("min_books", q.text(min_books)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=DislocationsResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def sample(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OddsSampleResponse]:
        """Get a fixed V2 odds showcase sample.

        Returns a fixed sample: the odds of one game in the V2 format, so you can see
        what the API has. You need a valid key (`X-TheRundown-Key` header, or the older
        `key` query parameter). The request uses no data points, so the response has no
        `X-Datapoints` header. A Free key can load it even after it has used up its data
        points for the day or the month.

        `GET /api/v2/odds/sample`

        Args:
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/sample",
            response_type=OddsSampleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def steamers(
        self,
        *,
        sport_id: int,
        odds_format: Optional[OddsFormat] = None,
        date: Optional[str] = None,
        offset: Optional[int] = None,
        window_minutes: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SteamerResponse]:
        """Get steamers.

        Returns the open prices that moved most in the last `window_minutes`. A move is
        the change in the chance of winning that the price stands for. Send your key in
        the `X-TheRundown-Key` header (recommended) or as the `key` query parameter.
        Your plan decides which sportsbooks, player props, and in-play periods you get,
        and how much the data is delayed. Every plan can use this route. Each row costs
        one data point. The biggest move (`move_bps`) comes first, and between equal
        moves the newest.

        `GET /api/v2/odds/steamers`

        Args:
            sport_id: The sport ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            date: The day, as `YYYY-MM-DD`. Without it, you get today. `offset` sets
                when the day begins. Without `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: How many minutes to look back, 5 by default. A value above
                120 counts as 120. A value below 1, or one that isn't a whole number,
                counts as 5.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/steamers",
            query=[
                ("sport_id", q.text(sport_id)),
                ("odds_format", q.text(odds_format)),
                ("date", q.text(date)),
                ("offset", q.text(offset)),
                ("window_minutes", q.text(window_minutes)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
            ],
            response_type=SteamerResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def steamers_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        window_minutes: Optional[int] = None,
        affiliate_ids: Optional[IdList] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SteamerResponse]:
        """Get steamers by sport and date.

        Returns the open prices that moved most in the last `window_minutes`. A move is
        the change in the chance of winning that the price stands for. Send your key in
        the `X-TheRundown-Key` header (recommended) or as the `key` query parameter.
        Your plan decides which sportsbooks, player props, and in-play periods you get,
        and how much the data is delayed. Every plan can use this route. Each row costs
        one data point. The biggest move (`move_bps`) comes first, and between equal
        moves the newest.

        `GET /api/v2/sports/{sportID}/odds/steamers/{date}`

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
            window_minutes: How many minutes to look back, 5 by default. A value above
                120 counts as 120. A value below 1, or one that isn't a whole number,
                counts as 5.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/steamers/{}", sport_id, q.date(date)),
            query=[
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("window_minutes", q.text(window_minutes)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("limit", q.text(limit)),
            ],
            response_type=SteamerResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def outliers(
        self,
        *,
        sport_id: int,
        affiliate_id: int,
        odds_format: Optional[OddsFormat] = None,
        date: Optional[str] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        min_peers: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OutlierResponse]:
        """Get outliers.

        Shows where the open prices of one sportsbook differ from the average of the
        other sportsbooks. Send your key in the `X-TheRundown-Key` header (recommended)
        or as the `key` query parameter. Your plan decides which sportsbooks, player
        props, and in-play periods you get, and how much the data is delayed. Every plan
        can use this route, within its history window. Each row costs one data point.
        The average is taken from the prices as they are, with the sportsbooks' margin
        in them.

        `GET /api/v2/odds/outliers`

        Args:
            sport_id: The sport ID. Required.
            affiliate_id: The sportsbook whose prices you want to compare with the
                others, by its ID. Required.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
            date: The day, as `YYYY-MM-DD`. Without it, you get today. `offset` sets
                when the day begins. Without `offset`, it begins at midnight UTC.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: The market to look at, by its ID. Without it, the route looks at
                all markets, alternate lines included, and the filters for period,
                participant, and line have no effect.
            period_id: Period of the market, used only with `market_id`. Without it, or
                with an invalid value, the route uses the full game (`0`). A market on a
                part of the game needs its own period: for the first-half moneyline
                (`market_id=4`), send `1`. Default: 0.
            participant_id: Only this team, player, or result. `0` or no value means
                all. Works only with `market_id`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all. Works only with `market_id`.
            market_participant_id: Only this team, player, or result in one game, by the
                `market_participant_id` it has at this sportsbook. Works only with
                `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Works only with `market_id`.
            include_alternates: Set to `true` to look at alternate lines too. Works only
                with `market_id`: without it, they are always included. Has no effect
                when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            min_peers: How many other sportsbooks need a price, 2 by default. A value
                below 1, or one that isn't a whole number, counts as 2. With only two,
                one odd price moves the average a lot, and such rows often come first.
                Send 5 or more for a steadier comparison.
            sample_limit: How many prices of the sportsbook the route reads before it
                ranks them, 1000 by default. With a small number, rows can be missing. A
                value above 5000 counts as 5000. A value below 1, or one that isn't a
                whole number, counts as 1000.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/odds/outliers",
            query=[
                ("sport_id", q.text(sport_id)),
                ("affiliate_id", q.text(affiliate_id)),
                ("odds_format", q.text(odds_format)),
                ("date", q.text(date)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("min_peers", q.text(min_peers)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=OutlierResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def outliers_by_date(
        self,
        sport_id: int,
        date: DateInput,
        *,
        affiliate_id: int,
        odds_format: Optional[OddsFormat] = None,
        offset: Optional[int] = None,
        market_id: Optional[int] = None,
        period_id: Optional[int] = None,
        participant_id: Optional[int] = None,
        participant_type: Optional[int] = None,
        market_participant_id: Optional[int] = None,
        side: Optional[TotalSide] = None,
        line: Optional[Union[int, str]] = None,
        include_alternates: Optional[bool] = None,
        affiliate_ids: Optional[IdList] = None,
        min_peers: Optional[int] = None,
        sample_limit: Optional[int] = None,
        limit: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[OutlierResponse]:
        """Get outliers by sport and date.

        Shows where the open prices of one sportsbook differ from the average of the
        other sportsbooks. Send your key in the `X-TheRundown-Key` header (recommended)
        or as the `key` query parameter. Your plan decides which sportsbooks, player
        props, and in-play periods you get, and how much the data is delayed. Every plan
        can use this route, within its history window. Each row costs one data point.
        The average is taken from the prices as they are, with the sportsbooks' margin
        in them.

        `GET /api/v2/sports/{sportID}/odds/outliers/{date}`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            date: The day, as `YYYY-MM-DD`. `offset` sets when it begins. Without
                `offset`, it begins at midnight UTC.
            affiliate_id: The sportsbook whose prices you want to compare with the
                others, by its ID. Required.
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
            market_id: The market to look at, by its ID. Without it, the route looks at
                all markets, alternate lines included, and the filters for period,
                participant, and line have no effect.
            period_id: Period of the market, used only with `market_id`. Without it, or
                with an invalid value, the route uses the full game (`0`). A market on a
                part of the game needs its own period: for the first-half moneyline
                (`market_id=4`), send `1`. Default: 0.
            participant_id: Only this team, player, or result. `0` or no value means
                all. Works only with `market_id`.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all. Works only with `market_id`.
            market_participant_id: Only this team, player, or result in one game, by the
                `market_participant_id` it has at this sportsbook. Works only with
                `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. On a player prop or a team total, the line names
                the side too: `Over 25.5`, `Under 25.5`, `Yes`, or `No`. The number
                alone finds nothing there. Positive spreads need their plus sign, such
                as `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send
                `Over%2025.5`, `%2B3.5`, or `%2B0`. Works only with `market_id`.
            include_alternates: Set to `true` to look at alternate lines too. Works only
                with `market_id`: without it, they are always included. Has no effect
                when you send `line`. Default: false.
            affiliate_ids: IDs of the sportsbooks to use. Without it, you get every
                sportsbook in your plan. Entries that are empty or not a number are
                ignored.
            min_peers: How many other sportsbooks need a price, 2 by default. A value
                below 1, or one that isn't a whole number, counts as 2. With only two,
                one odd price moves the average a lot, and such rows often come first.
                Send 5 or more for a steadier comparison.
            sample_limit: How many prices of the sportsbook the route reads before it
                ranks them, 1000 by default. With a small number, rows can be missing. A
                value above 5000 counts as 5000. A value below 1, or one that isn't a
                whole number, counts as 1000.
            limit: How many rows to return, 25 by default. A value above 100 counts as
                100. A value below 1, or one that isn't a whole number, counts as 25.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/odds/outliers/{}", sport_id, q.date(date)),
            query=[
                ("affiliate_id", q.text(affiliate_id)),
                ("odds_format", q.text(odds_format)),
                ("offset", q.text(offset)),
                ("market_id", q.text(market_id)),
                ("period_id", q.text(period_id)),
                ("participant_id", q.text(participant_id)),
                ("participant_type", q.text(participant_type)),
                ("market_participant_id", q.text(market_participant_id)),
                ("side", q.text(side)),
                ("line", q.text(line)),
                ("include_alternates", q.boolean(include_alternates)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("min_peers", q.text(min_peers)),
                ("sample_limit", q.text(sample_limit)),
                ("limit", q.text(limit)),
            ],
            response_type=OutlierResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def parlay_book(
        self,
        body: Union[ParlayBookRequest, Mapping[str, Any]],
        *,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ParlayBookResponse]:
        """Find a same-book parlay price.

        Returns the combined price of a parlay at each sportsbook that has all of its
        legs open. It's the product of the single prices. The API places no bet, and the
        sportsbook may not accept this parlay. Send your key in the `X-TheRundown-Key`
        header (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. Every plan can use this route. A request needs 2 to 25 legs. Each
        sportsbook in the answer costs one data point.

        `POST /api/v2/odds/parlay-book`

        Args:
            body: The request body: the model, or a plain dict of the same shape.
            affiliate_ids: Sportsbook IDs. You rarely need it, because the request body
                has `affiliate_ids` too. If you send both, only sportsbooks in both
                lists count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "POST",
            "/api/v2/odds/parlay-book",
            query=[
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            body=body,
            response_type=ParlayBookResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def best_parlay_book(
        self,
        body: Union[ParlayBookRequest, Mapping[str, Any]],
        *,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ParlayBookResponse]:
        """Find a same-book parlay price (alias).

        Returns the combined price of a parlay at each sportsbook that has all of its
        legs open. It's the product of the single prices. The API places no bet, and the
        sportsbook may not accept this parlay. Send your key in the `X-TheRundown-Key`
        header (recommended) or as the `key` query parameter. Your plan decides which
        sportsbooks, player props, and in-play periods you get, and how much the data is
        delayed. Every plan can use this route. A request needs 2 to 25 legs. Each
        sportsbook in the answer costs one data point.

        `POST /api/v2/parlays/best-book`

        Args:
            body: The request body: the model, or a plain dict of the same shape.
            affiliate_ids: Sportsbook IDs. You rarely need it, because the request body
                has `affiliate_ids` too. If you send both, only sportsbooks in both
                lists count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "POST",
            "/api/v2/parlays/best-book",
            query=[
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            body=body,
            response_type=ParlayBookResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
