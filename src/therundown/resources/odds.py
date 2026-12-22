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
            event_id: The unique event ID.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Initial/exact period ID, default 0 (full game). Presence is
                authoritative: supplying period_id=0, an empty value, or an invalid
                value prevents live-twin fallback; empty/invalid input retains the
                existing parser default 0. Only when this parameter is omitted,
                include_live is not literal false, and the fully filtered original
                result is empty may the handler retry a declared live-market twin.
            participant_id: Participant to price. Without it, all participants are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                allow main-line ranking.
            include_alternates: Include alternate and extended lines. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            limit: Maximum ranked prices to return. Every side of the market counts, so
                the default of 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. To get more rows, raise `limit`.
            include_live: After the requested market/period yields no eligible prices,
                allow an automatic retry against its catalog-declared live market twin
                only when period_id is entirely absent. Only literal false disables this
                retry. Does not combine base and live prices, replace a nonempty base
                result, or bypass sportsbook, participant, alternate-line, delay, prop
                or live-odds entitlements. Default: true.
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
            event_id: The unique event ID.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Initial/exact period ID, default 0 (full game). Presence is
                authoritative: supplying period_id=0, an empty value, or an invalid
                value prevents live-twin fallback; empty/invalid input retains the
                existing parser default 0. Only when this parameter is omitted,
                include_live is not literal false, and the fully filtered original
                result is empty may the handler retry a declared live-market twin.
            participant_id: Participant to price. Without it, all participants are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                allow main-line ranking.
            include_alternates: Include alternate and extended lines. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            limit: Maximum ranked prices to return. Every side of the market counts, so
                the default of 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. To get more rows, raise `limit`.
            include_live: After the requested market/period yields no eligible prices,
                allow an automatic retry against its catalog-declared live market twin
                only when period_id is entirely absent. Only literal false disables this
                retry. Does not combine base and live prices, replace a nonempty base
                result, or bypass sportsbook, participant, alternate-line, delay, prop
                or live-odds entitlements. Default: true.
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
            date: Event date in YYYY-MM-DD format or Unix epoch timestamp.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Market period. Defaults to the full-game period.
            participant_id: Optional participant to price across all events on the date.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                rank main lines by bettor-favorable line, then price.
            include_alternates: Include alternate and extended lines in the ranking
                pool. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            include_all: Include ranked matching prices under each best-line row.
                Default: false.
            all_limit: Maximum ranked prices per best-line row when include_all=true.
                Default: 5.
            sample_limit: Maximum raw price rows to inspect before grouping. Default:
                10000.
            limit: Maximum best-line rows to return. Default: 250.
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
            event_id: Required event identifier.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: true.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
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
            event_id: Event identifier.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: true.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: false.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
            sample_limit: Raw candidate read cap. Missing/invalid/below 1 uses 10000;
                capped at 20000. Default: 10000.
            limit: Maximum consensus rows. Missing/invalid/below 1 uses 250; capped at
                1000. Default: 250.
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
            event_id: Required event identifier.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets are rejected with 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods are rejected with 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points
                (non-negative integer). Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations. Defaults to edge
                (dislocation_bps descending).
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books required for consensus.
                Missing/invalid/below 3 uses 3; values above 20 are capped at 20.
                Default: 3.
            limit: Maximum dislocation rows to return. Missing/invalid/below 1 uses 250;
                capped at 1000. `meta.as_of` is the newest of all matching rows, also
                the ones past the limit. Default: 250.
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
            event_id: Canonical V2 event identifier.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets return 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods return 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points.
                Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations (edge, ev, profit). Defaults
                to edge.
            devig: Method to remove sportsbook margin. Default: power.
            min_books: Minimum independent books required for consensus (3..20).
                Defaults to 3.
            limit: Maximum dislocation rows to return (1..1000). Defaults to 250.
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
            date: Target slate date in YYYY-MM-DD format.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets return 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods return 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points.
                Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations (edge, ev, profit). Defaults
                to edge.
            devig: Method to remove sportsbook margin. Default: power.
            min_books: Minimum independent books required for consensus (3..20).
                Defaults to 3.
            sample_limit: Has no effect on this route. Use `limit` to cap the number of
                rows.
            limit: Maximum dislocation rows to return (1..1000). Defaults to 250.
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
            sport_id: Required positive sport or league ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            date: Event date as YYYY-MM-DD or Unix epoch timestamp. Omit for today,
                interpreted with offset.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: Lookback in minutes. Omitted, malformed or below 1 uses 5;
                values above 120 are capped at 120. A busy sport reaches the limit of
                5,000 prices sooner. Default: 5.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: Lookback in minutes. Omitted, malformed or below 1 uses 5;
                values above 120 are capped at 120. A busy sport reaches the limit of
                5,000 prices sooner. Default: 5.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            sport_id: Required positive sport or league ID.
            affiliate_id: Required positive affiliate ID of the target book to compare
                with its peers.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            date: Event date as YYYY-MM-DD or Unix epoch timestamp. Omit for today,
                interpreted with offset.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Optional positive market ID. When supplied,
                period/participant/line/side/include_alternates filters below apply.
            period_id: Period ID; omitted or malformed uses 0 (full game). Applied only
                when market_id is supplied. Default: 0.
            participant_id: Optional exact participant ID. 0 or omission does not
                restrict participant. Applied only when market_id is supplied.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type. Applied only when
                market_id is supplied.
            market_participant_id: Optional exact market participant ID. Applied only
                when market_id is supplied.
            side: Use over or under to rank total lines from the bettor's perspective;
                omit for price-only selection. Applied only when market_id is supplied.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Applied
                only when market_id is supplied.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Applied only when market_id is
                supplied. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            min_peers: Minimum eligible peer prices. Omitted, malformed or below 1 uses
                2. Default: 2.
            sample_limit: Maximum target-book candidates read before ranking. Omitted,
                malformed or below 1 uses 1000; capped at 5000. Default: 1000.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            affiliate_id: Required positive affiliate ID of the target book to compare
                with its peers.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Optional positive market ID. When supplied,
                period/participant/line/side/include_alternates filters below apply.
            period_id: Period ID; omitted or malformed uses 0 (full game). Applied only
                when market_id is supplied. Default: 0.
            participant_id: Optional exact participant ID. 0 or omission does not
                restrict participant. Applied only when market_id is supplied.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type. Applied only when
                market_id is supplied.
            market_participant_id: Optional exact market participant ID. Applied only
                when market_id is supplied.
            side: Use over or under to rank total lines from the bettor's perspective;
                omit for price-only selection. Applied only when market_id is supplied.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Applied
                only when market_id is supplied.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Applied only when market_id is
                supplied. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            min_peers: Minimum eligible peer prices. Omitted, malformed or below 1 uses
                2. Default: 2.
            sample_limit: Maximum target-book candidates read before ranking. Omitted,
                malformed or below 1 uses 1000; capped at 5000. Default: 1000.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            affiliate_ids: Additional comma-separated affiliate filter read by the
                shared access filter. Intersects body affiliate_ids and plan-allowed
                books; omit to use only body/plan filters.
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
            affiliate_ids: Additional comma-separated affiliate filter read by the
                shared access filter. Intersects body affiliate_ids and plan-allowed
                books; omit to use only body/plan filters.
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
            event_id: The unique event ID.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Initial/exact period ID, default 0 (full game). Presence is
                authoritative: supplying period_id=0, an empty value, or an invalid
                value prevents live-twin fallback; empty/invalid input retains the
                existing parser default 0. Only when this parameter is omitted,
                include_live is not literal false, and the fully filtered original
                result is empty may the handler retry a declared live-market twin.
            participant_id: Participant to price. Without it, all participants are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                allow main-line ranking.
            include_alternates: Include alternate and extended lines. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            limit: Maximum ranked prices to return. Every side of the market counts, so
                the default of 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. To get more rows, raise `limit`.
            include_live: After the requested market/period yields no eligible prices,
                allow an automatic retry against its catalog-declared live market twin
                only when period_id is entirely absent. Only literal false disables this
                retry. Does not combine base and live prices, replace a nonempty base
                result, or bypass sportsbook, participant, alternate-line, delay, prop
                or live-odds entitlements. Default: true.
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
            event_id: The unique event ID.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Initial/exact period ID, default 0 (full game). Presence is
                authoritative: supplying period_id=0, an empty value, or an invalid
                value prevents live-twin fallback; empty/invalid input retains the
                existing parser default 0. Only when this parameter is omitted,
                include_live is not literal false, and the fully filtered original
                result is empty may the handler retry a declared live-market twin.
            participant_id: Participant to price. Without it, all participants are
                ranked together, and `best` can be either side. On a moneyline that is
                usually the underdog.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                allow main-line ranking.
            include_alternates: Include alternate and extended lines. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            limit: Maximum ranked prices to return. Every side of the market counts, so
                the default of 25 can leave out sportsbooks. To rank one side, add
                `participant_id`. To get more rows, raise `limit`.
            include_live: After the requested market/period yields no eligible prices,
                allow an automatic retry against its catalog-declared live market twin
                only when period_id is entirely absent. Only literal false disables this
                retry. Does not combine base and live prices, replace a nonempty base
                result, or bypass sportsbook, participant, alternate-line, delay, prop
                or live-odds entitlements. Default: true.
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
            date: Event date in YYYY-MM-DD format or Unix epoch timestamp.
            market_id: Market ID to price.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            period_id: Market period. Defaults to the full-game period.
            participant_id: Optional participant to price across all events on the date.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type.
            market_participant_id: Exact market participant row to price.
            side: Use over or under to rank total-style markets by bettor-favorable line
                before price.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Omit to
                rank main lines by bettor-favorable line, then price.
            include_alternates: Include alternate and extended lines in the ranking
                pool. Default: false.
            affiliate_ids: Sportsbook affiliate IDs to include.
            include_all: Include ranked matching prices under each best-line row.
                Default: false.
            all_limit: Maximum ranked prices per best-line row when include_all=true.
                Default: 5.
            sample_limit: Maximum raw price rows to inspect before grouping. Default:
                10000.
            limit: Maximum best-line rows to return. Default: 250.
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
            event_id: Required event identifier.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: true.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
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
            event_id: Event identifier.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: true.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Prematch two-way market ID. Defaults to 1 (moneyline); a live
                market is rejected.
            period_id: Period ID; omitted or malformed uses 0 (full game). Default: 0.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books. Missing/invalid/below 3 uses 3; values
                above 20 are capped at 20. Default: 3.
            include_books: Include accepted book contributions and excluded-book
                reasons. Default: false.
            include_exchanges: Include exchange-price dislocation cross-checks;
                exchanges do not vote in the sportsbook core. Default: true.
            participant_id: Parsed by the shared query helper but ignored for consensus;
                both opposing sides must be retained. Do not use this as a consensus
                selector.
            participant_type: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            market_participant_id: Parsed by the shared query helper but ignored for
                consensus; both opposing sides must be retained. Do not use this as a
                consensus selector.
            side: Parsed by the shared query helper but ignored for consensus; both
                opposing sides must be retained. Do not use this as a consensus
                selector.
            sample_limit: Raw candidate read cap. Missing/invalid/below 1 uses 10000;
                capped at 20000. Default: 10000.
            limit: Maximum consensus rows. Missing/invalid/below 1 uses 250; capped at
                1000. Default: 250.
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
            event_id: Required event identifier.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets are rejected with 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods are rejected with 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points
                (non-negative integer). Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations. Defaults to edge
                (dislocation_bps descending).
            devig: Method to remove sportsbook margin. Unsupported values return 400.
                Default: power.
            min_books: Minimum independent books required for consensus.
                Missing/invalid/below 3 uses 3; values above 20 are capped at 20.
                Default: 3.
            limit: Maximum dislocation rows to return. Missing/invalid/below 1 uses 250;
                capped at 1000. `meta.as_of` is the newest of all matching rows, also
                the ones past the limit. Default: 250.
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
            event_id: Canonical V2 event identifier.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets return 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods return 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points.
                Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations (edge, ev, profit). Defaults
                to edge.
            devig: Method to remove sportsbook margin. Default: power.
            min_books: Minimum independent books required for consensus (3..20).
                Defaults to 3.
            limit: Maximum dislocation rows to return (1..1000). Defaults to 250.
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
            date: Target slate date in YYYY-MM-DD format.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            odds_format: Odds representation for REST prices (american, decimal,
                fractional, probability). Default: american.
            market_id: Optional prematch market ID. Omit to scan all prematch markets
                (moneyline, spread, total, halves/quarters, team totals, player props,
                and 3-way); live markets return 400.
            period_id: Optional non-live period ID (0 is full game). Omit to scan all
                non-live periods; live periods return 400.
            line: Exact line to match. Keeps only the rows at this line; both sides are
                still priced, also when the other side has another line. Positive
                spreads need their plus sign, such as `+3.5`. If you write the URL
                yourself, send that as `%2B3.5`.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified. Default: false.
            affiliate_ids: Positive affiliate IDs. Keeps only the rows of these venues.
                Fair value is still priced from every eligible sportsbook, so one
                exchange alone returns its rows.
            venue_type: Target venue class to score against sportsbook fair consensus.
                Defaults to exchange.
            min_edge_bps: Minimum positive probability dislocation in basis points.
                Defaults to 50.
            min_liquidity_usd: Minimum `liquidity_usd` for exchange rows. With a value
                above `0`, exchange rows below it or without a size are left out.
                Matchbook (`16`) and Onyx Odds (`38`) send no size, so set `0` to get
                their rows. Sportsbook rows are not filtered. Defaults to 100.
            sort: Ranking order for returned dislocations (edge, ev, profit). Defaults
                to edge.
            devig: Method to remove sportsbook margin. Default: power.
            min_books: Minimum independent books required for consensus (3..20).
                Defaults to 3.
            sample_limit: Has no effect on this route. Use `limit` to cap the number of
                rows.
            limit: Maximum dislocation rows to return (1..1000). Defaults to 250.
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
            sport_id: Required positive sport or league ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            date: Event date as YYYY-MM-DD or Unix epoch timestamp. Omit for today,
                interpreted with offset.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: Lookback in minutes. Omitted, malformed or below 1 uses 5;
                values above 120 are capped at 120. A busy sport reaches the limit of
                5,000 prices sooner. Default: 5.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            window_minutes: Lookback in minutes. Omitted, malformed or below 1 uses 5;
                values above 120 are capped at 120. A busy sport reaches the limit of
                5,000 prices sooner. Default: 5.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            sport_id: Required positive sport or league ID.
            affiliate_id: Required positive affiliate ID of the target book to compare
                with its peers.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            date: Event date as YYYY-MM-DD or Unix epoch timestamp. Omit for today,
                interpreted with offset.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Optional positive market ID. When supplied,
                period/participant/line/side/include_alternates filters below apply.
            period_id: Period ID; omitted or malformed uses 0 (full game). Applied only
                when market_id is supplied. Default: 0.
            participant_id: Optional exact participant ID. 0 or omission does not
                restrict participant. Applied only when market_id is supplied.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type. Applied only when
                market_id is supplied.
            market_participant_id: Optional exact market participant ID. Applied only
                when market_id is supplied.
            side: Use over or under to rank total lines from the bettor's perspective;
                omit for price-only selection. Applied only when market_id is supplied.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Applied
                only when market_id is supplied.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Applied only when market_id is
                supplied. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            min_peers: Minimum eligible peer prices. Omitted, malformed or below 1 uses
                2. Default: 2.
            sample_limit: Maximum target-book candidates read before ranking. Omitted,
                malformed or below 1 uses 1000; capped at 5000. Default: 1000.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            date: Event date as YYYY-MM-DD or Unix epoch timestamp.
            affiliate_id: Required positive affiliate ID of the target book to compare
                with its peers.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
            market_id: Optional positive market ID. When supplied,
                period/participant/line/side/include_alternates filters below apply.
            period_id: Period ID; omitted or malformed uses 0 (full game). Applied only
                when market_id is supplied. Default: 0.
            participant_id: Optional exact participant ID. 0 or omission does not
                restrict participant. Applied only when market_id is supplied.
            participant_type: Numeric participant type: `1` team, `2` player, `3`
                result. `0` or omission does not restrict the type. Applied only when
                market_id is supplied.
            market_participant_id: Optional exact market participant ID. Applied only
                when market_id is supplied.
            side: Use over or under to rank total lines from the bettor's perspective;
                omit for price-only selection. Applied only when market_id is supplied.
            line: Exact line to match. Positive spreads need their plus sign, such as
                `+3.5`. If you write the URL yourself, send that as `%2B3.5`. Applied
                only when market_id is supplied.
            include_alternates: Consider alternate/extended lines when no exact line is
                specified; malformed values use false. Applied only when market_id is
                supplied. Default: false.
            affiliate_ids: Positive affiliate IDs, intersected with the caller's allowed
                books. Invalid or blank list entries are ignored.
            min_peers: Minimum eligible peer prices. Omitted, malformed or below 1 uses
                2. Default: 2.
            sample_limit: Maximum target-book candidates read before ranking. Omitted,
                malformed or below 1 uses 1000; capped at 5000. Default: 1000.
            limit: Maximum returned rows. Omitted, malformed or below 1 uses 25; values
                above 100 are capped at 100. Default: 25.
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
            affiliate_ids: Additional comma-separated affiliate filter read by the
                shared access filter. Intersects body affiliate_ids and plan-allowed
                books; omit to use only body/plan filters.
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
            affiliate_ids: Additional comma-separated affiliate filter read by the
                shared access filter. Intersects body affiliate_ids and plan-allowed
                books; omit to use only body/plan filters.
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
