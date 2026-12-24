# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Derived odds views: best price, consensus, dislocations, steamers, outliers, sample showcase and same-book parlay prices."""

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
    """Derived odds views: best price, consensus, dislocations, steamers, outliers, sample
    showcase and same-book parlay prices.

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

        Find the best currently open price and ranked matching prices for one event
        market. Authenticate with X-TheRundown-Key (recommended) or key=. Returned
        books, player props, live periods and data delay respect the subscription. API
        Starter+ best-lines access is required; an ineligible plan receives
        {"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}. Each entry in all costs one data point;
        best is not charged a second time.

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
                usually the underdog.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to allow main-line ranking.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. A value above 100 counts as 100. A value below 1, or
                one that isn't a whole number, counts as 25.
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

        Find the best currently open price and ranked matching prices for one event
        market. Authenticate with X-TheRundown-Key (recommended) or key=. Returned
        books, player props, live periods and data delay respect the subscription. API
        Starter+ best-lines access is required; an ineligible plan receives
        {"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}. Each entry in all costs one data point;
        best is not charged a second time.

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
                usually the underdog.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to allow main-line ranking.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. A value above 100 counts as 100. A value below 1, or
                one that isn't a whole number, counts as 25.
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

        Get one best open price per event/market/period/participant group on a sport
        date, with optional ranked alternatives. Authenticate with X-TheRundown-Key
        (recommended) or key=. Returned books, player props, live periods and data delay
        respect the subscription. API Starter+ best-lines access is required;
        history-window restrictions also apply to dated reads. X-Datapoints is the
        number of returned result rows; repeated prices nested within a bulk best-line
        row are not counted again.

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
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to rank main lines by bettor-favorable line,
                then price.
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
                ones, 10000 by default. With a small number, rows and better prices can
                be missing. A value above 20000 counts as 20000. A value below 1, or one
                that isn't a whole number, counts as 10000.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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
            sample_limit: How many prices the route reads, 10000 by default. With a
                small number, rows can be missing. A value above 20000 counts as 20000.
                A value below 1, or one that isn't a whole number, counts as 10000.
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
        """Get cross-venue dislocations.

        Scan a single event for ranked positive-edge dislocations where prediction
        exchanges (such as Kalshi, Polymarket, Polymarket US, Novig, ProphetX, Gemini,
        Matchbook, and Onyx Odds) or retail sportsbooks quote a price richer than the
        de-vigged fair-value sportsbook consensus across all prematch markets
        (moneyline, spread, total, halves/quarters, team totals, player props, and 3-way
        markets). Served from an event-driven in-memory engine (meta.source=memory).
        Authenticate with X-TheRundown-Key (recommended) or key=.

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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
        """Get event cross-venue dislocations.

        Path-parameter equivalent of GET /api/v2/odds/dislocations. Scans a single event
        for ranked positive-edge dislocations across prediction exchanges (such as
        Kalshi, Polymarket, Polymarket US, Novig, ProphetX, Gemini, Matchbook, and Onyx
        Odds) and/or retail sportsbooks versus de-vigged fair-value sportsbook consensus
        across all prematch markets (moneyline, spread, total, halves/quarters, team
        totals, player props, and 3-way). Served from an event-driven in-memory engine
        (meta.source=memory).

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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
        """Get cross-venue dislocations by sport and date.

        Scan an entire prematch sport/date slate for ranked positive-edge dislocations
        across prediction exchanges (such as Kalshi, Polymarket, Polymarket US, Novig,
        ProphetX, Gemini, Matchbook, and Onyx Odds) and/or retail sportsbooks versus
        de-vigged fair-value sportsbook consensus across all prematch markets
        (moneyline, spread, total, halves/quarters, team totals, player props, and
        3-way). Served from an event-driven in-memory engine (meta.source=memory).
        Authenticate with X-TheRundown-Key (recommended) or key=.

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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

        Returns a fixed, marked single-event V2 odds showcase for schema and coverage
        evaluation. Authenticate with X-TheRundown-Key (recommended) or key=. Consumes
        zero data points, so the response has no X-Datapoints header. Accessible even
        after a Free API key reaches its daily or monthly data-point cap.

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

        Find open prices with the largest absolute implied-probability movements in a
        bounded recent window. Authenticate with X-TheRundown-Key (recommended) or key=.
        Returned books, player props, live periods and data delay respect the
        subscription. No extra product-tier gate applies beyond the subscription's
        allowed data. X-Datapoints is the number of returned result rows; repeated
        prices nested within a bulk best-line row are not counted again. Results are
        ordered by move_bps descending, then updated_at descending.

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

        Find open prices with the largest absolute implied-probability movements in a
        bounded recent window. Authenticate with X-TheRundown-Key (recommended) or key=.
        Returned books, player props, live periods and data delay respect the
        subscription. No extra product-tier gate applies beyond the subscription's
        allowed data. X-Datapoints is the number of returned result rows; repeated
        prices nested within a bulk best-line row are not counted again. Results are
        ordered by move_bps descending, then updated_at descending.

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

        Compare one book's open prices against matching prices at other eligible books.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No extra
        product-tier gate applies beyond the subscription's allowed data and date
        window. X-Datapoints is the number of returned result rows; repeated prices
        nested within a bulk best-line row are not counted again.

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
            market_participant_id: Only this side of the market in one game, by its
                `market_participant_id`. Works only with `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Applied only when market_id is supplied.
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

        Compare one book's open prices against matching prices at other eligible books.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No extra
        product-tier gate applies beyond the subscription's allowed data and date
        window. X-Datapoints is the number of returned result rows; repeated prices
        nested within a bulk best-line row are not counted again.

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
            market_participant_id: Only this side of the market in one game, by its
                `market_participant_id`. Works only with `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Applied only when market_id is supplied.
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

        Compare the mathematical combined price across books that currently have every
        requested leg open. This is a read-only calculation and does not place a bet.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No separate Pro
        gate applies; ordinary plan data/period/prop restrictions still apply. A request
        needs 2 to 25 legs. Each returned book costs one data point. The two routes are
        aliases of the same handler.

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

        Compare the mathematical combined price across books that currently have every
        requested leg open. This is a read-only calculation and does not place a bet.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No separate Pro
        gate applies; ordinary plan data/period/prop restrictions still apply. A request
        needs 2 to 25 legs. Each returned book costs one data point. The two routes are
        aliases of the same handler.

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
    """Derived odds views: best price, consensus, dislocations, steamers, outliers, sample
    showcase and same-book parlay prices.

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

        Find the best currently open price and ranked matching prices for one event
        market. Authenticate with X-TheRundown-Key (recommended) or key=. Returned
        books, player props, live periods and data delay respect the subscription. API
        Starter+ best-lines access is required; an ineligible plan receives
        {"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}. Each entry in all costs one data point;
        best is not charged a second time.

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
                usually the underdog.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to allow main-line ranking.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. A value above 100 counts as 100. A value below 1, or
                one that isn't a whole number, counts as 25.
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

        Find the best currently open price and ranked matching prices for one event
        market. Authenticate with X-TheRundown-Key (recommended) or key=. Returned
        books, player props, live periods and data delay respect the subscription. API
        Starter+ best-lines access is required; an ineligible plan receives
        {"error":"Best lines require Starter plan or
        higher","upgrade_url":"/pricing/api"}. Each entry in all costs one data point;
        best is not charged a second time.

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
                usually the underdog.
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to allow main-line ranking.
            include_alternates: Set to `true` to compare alternate lines too. Default:
                false.
            affiliate_ids: IDs of the sportsbooks to compare. Without it, you get every
                sportsbook in your plan.
            limit: How many ranked prices to return, 25 by default. Every side of the
                market counts, so 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. A value above 100 counts as 100. A value below 1, or
                one that isn't a whole number, counts as 25.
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

        Get one best open price per event/market/period/participant group on a sport
        date, with optional ranked alternatives. Authenticate with X-TheRundown-Key
        (recommended) or key=. Returned books, player props, live periods and data delay
        respect the subscription. API Starter+ best-lines access is required;
        history-window restrictions also apply to dated reads. X-Datapoints is the
        number of returned result rows; repeated prices nested within a bulk best-line
        row are not counted again.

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
            participant_type: Only teams (`1`), players (`2`), or results (`3`). `0` or
                no value means all.
            market_participant_id: Only this side of the market in this game, by the
                `market_participant_id` that each price in the answer has.
            side: Which number comes first on a total. Without it, or with `under`, the
                highest does. With `over`, the lowest does, so send it when you look for
                an Over. Between equal numbers, the better price comes first. It does
                not filter: prices for both sides come back.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Omit to rank main lines by bettor-favorable line,
                then price.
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
                ones, 10000 by default. With a small number, rows and better prices can
                be missing. A value above 20000 counts as 20000. A value below 1, or one
                that isn't a whole number, counts as 10000.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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

        Get de-vigged fair-value sportsbook consensus and exchange-price cross-checks
        for prematch two-way markets. Authenticate with X-TheRundown-Key (recommended)
        or key=. Returned books, player props, live periods and data delay respect the
        subscription. Requires Ultra+ API access (Ultra, Super, Mega, Max or
        Enterprise); the web product separately requires Pro+. API denial is
        {"error":"Fair-value consensus requires Ultra plan or
        higher","upgrade_url":"/pricing/api"}; web denial uses Pro and /pricing/plans.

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
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`.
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
            sample_limit: How many prices the route reads, 10000 by default. With a
                small number, rows can be missing. A value above 20000 counts as 20000.
                A value below 1, or one that isn't a whole number, counts as 10000.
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
        """Get cross-venue dislocations.

        Scan a single event for ranked positive-edge dislocations where prediction
        exchanges (such as Kalshi, Polymarket, Polymarket US, Novig, ProphetX, Gemini,
        Matchbook, and Onyx Odds) or retail sportsbooks quote a price richer than the
        de-vigged fair-value sportsbook consensus across all prematch markets
        (moneyline, spread, total, halves/quarters, team totals, player props, and 3-way
        markets). Served from an event-driven in-memory engine (meta.source=memory).
        Authenticate with X-TheRundown-Key (recommended) or key=.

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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
        """Get event cross-venue dislocations.

        Path-parameter equivalent of GET /api/v2/odds/dislocations. Scans a single event
        for ranked positive-edge dislocations across prediction exchanges (such as
        Kalshi, Polymarket, Polymarket US, Novig, ProphetX, Gemini, Matchbook, and Onyx
        Odds) and/or retail sportsbooks versus de-vigged fair-value sportsbook consensus
        across all prematch markets (moneyline, spread, total, halves/quarters, team
        totals, player props, and 3-way). Served from an event-driven in-memory engine
        (meta.source=memory).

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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
        """Get cross-venue dislocations by sport and date.

        Scan an entire prematch sport/date slate for ranked positive-edge dislocations
        across prediction exchanges (such as Kalshi, Polymarket, Polymarket US, Novig,
        ProphetX, Gemini, Matchbook, and Onyx Odds) and/or retail sportsbooks versus
        de-vigged fair-value sportsbook consensus across all prematch markets
        (moneyline, spread, total, halves/quarters, team totals, player props, and
        3-way). Served from an event-driven in-memory engine (meta.source=memory).
        Authenticate with X-TheRundown-Key (recommended) or key=.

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
                spreads need their plus sign, such as `+3.5`, and a pick'em is `+0`. If
                you write the URL yourself, send that as `%2B3.5` or `%2B0`.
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

        Returns a fixed, marked single-event V2 odds showcase for schema and coverage
        evaluation. Authenticate with X-TheRundown-Key (recommended) or key=. Consumes
        zero data points, so the response has no X-Datapoints header. Accessible even
        after a Free API key reaches its daily or monthly data-point cap.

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

        Find open prices with the largest absolute implied-probability movements in a
        bounded recent window. Authenticate with X-TheRundown-Key (recommended) or key=.
        Returned books, player props, live periods and data delay respect the
        subscription. No extra product-tier gate applies beyond the subscription's
        allowed data. X-Datapoints is the number of returned result rows; repeated
        prices nested within a bulk best-line row are not counted again. Results are
        ordered by move_bps descending, then updated_at descending.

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

        Find open prices with the largest absolute implied-probability movements in a
        bounded recent window. Authenticate with X-TheRundown-Key (recommended) or key=.
        Returned books, player props, live periods and data delay respect the
        subscription. No extra product-tier gate applies beyond the subscription's
        allowed data. X-Datapoints is the number of returned result rows; repeated
        prices nested within a bulk best-line row are not counted again. Results are
        ordered by move_bps descending, then updated_at descending.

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

        Compare one book's open prices against matching prices at other eligible books.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No extra
        product-tier gate applies beyond the subscription's allowed data and date
        window. X-Datapoints is the number of returned result rows; repeated prices
        nested within a bulk best-line row are not counted again.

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
            market_participant_id: Only this side of the market in one game, by its
                `market_participant_id`. Works only with `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Applied only when market_id is supplied.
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

        Compare one book's open prices against matching prices at other eligible books.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No extra
        product-tier gate applies beyond the subscription's allowed data and date
        window. X-Datapoints is the number of returned result rows; repeated prices
        nested within a bulk best-line row are not counted again.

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
            market_participant_id: Only this side of the market in one game, by its
                `market_participant_id`. Works only with `market_id`.
            side: Has no effect on this route.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`, and a pick'em is `+0`. If you write the URL yourself, send that
                as `%2B3.5` or `%2B0`. Applied only when market_id is supplied.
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

        Compare the mathematical combined price across books that currently have every
        requested leg open. This is a read-only calculation and does not place a bet.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No separate Pro
        gate applies; ordinary plan data/period/prop restrictions still apply. A request
        needs 2 to 25 legs. Each returned book costs one data point. The two routes are
        aliases of the same handler.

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

        Compare the mathematical combined price across books that currently have every
        requested leg open. This is a read-only calculation and does not place a bet.
        Authenticate with X-TheRundown-Key (recommended) or key=. Returned books, player
        props, live periods and data delay respect the subscription. No separate Pro
        gate applies; ordinary plan data/period/prop restrictions still apply. A request
        needs 2 to 25 legs. Each returned book costs one data point. The two routes are
        aliases of the same handler.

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
