# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Legacy V1 line history and best lines."""

from __future__ import annotations

from typing import Dict, Mapping, Optional, Union

from .. import _query as q
from .._query import IdList, StringList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    BestLineResponse,
    MoneylineHistoryResponse,
    SpreadHistoryResponse,
    TeamTotalHistoryResponse,
    TotalHistoryResponse,
)
from ..types import (
    LineInclude,
    OddsFormat,
    Period,
)

__all__ = ["V1Lines", "AsyncV1Lines"]


class V1Lines(SyncResource):
    """Legacy V1 line history and best lines.

    Reach it as `client.v1.lines`.
    """

    def best(
        self,
        *,
        event_ids: StringList,
        odds_format: Optional[OddsFormat] = None,
        period: Optional[Period] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, BestLineResponse]]:
        """Get best lines for multiple events.

        Compares the eligible sportsbooks and returns the best moneyline, spread and
        total for each requested event and period. Results are keyed by event ID; events
        without any qualifying priced market are omitted. Requires Starter or higher for
        best-lines access; a refusal returns `{"error":"Best lines require Starter plan
        or higher","upgrade_url":"/pricing/api"}`. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter.

        `GET /api/v1/lines/best`

        Args:
            event_ids: Required comma-separated event IDs. At most 50 entries per
                request; omission or an empty value returns 400.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            period: V1 period to compare. Unknown values fall back to period_full_game.
                Default: period_full_game.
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
            "/api/v1/lines/best",
            query=[
                ("event_ids", q.csv(event_ids)),
                ("odds_format", q.text(odds_format)),
                ("period", q.text(period)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=Dict[str, BestLineResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def moneyline(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MoneylineHistoryResponse]:
        """Get moneyline price history for a line.

        Returns recorded moneyline price changes for one sportsbook line, newest first.
        Without `include`, the response contains full-game pregame history. Each page
        has up to `limit` rows per period, 1,000 by default. While `meta.has_more` is
        `true`, older rows are left: send the same request again with `cursor` set to
        `meta.next_cursor`. A page can hold fewer rows than `limit` and still have more,
        so stop only when `has_more` is `false`. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter.

        `GET /api/v1/lines/{id}/moneyline`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/lines/{}/moneyline", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=MoneylineHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def spread(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SpreadHistoryResponse]:
        """Get spread price history for a line.

        Returns recorded spread and handicap price changes for one sportsbook line,
        newest first. Without `include`, the response contains full-game pregame
        history. Each page has up to `limit` rows per period, 1,000 by default. While
        `meta.has_more` is `true`, older rows are left: send the same request again with
        `cursor` set to `meta.next_cursor`. A page can hold fewer rows than `limit` and
        still have more, so stop only when `has_more` is `false`.

        `GET /api/v1/lines/{id}/spread`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/lines/{}/spread", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=SpreadHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def total(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TotalHistoryResponse]:
        """Get total (over/under) price history for a line.

        Returns recorded over/under total price changes for one sportsbook line, newest
        first. Without `include`, the response contains full-game pregame history. Each
        page has up to `limit` rows per period, 1,000 by default. While `meta.has_more`
        is `true`, older rows are left: send the same request again with `cursor` set to
        `meta.next_cursor`. A page can hold fewer rows than `limit` and still have more,
        so stop only when `has_more` is `false`.

        `GET /api/v1/lines/{id}/total`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/lines/{}/total", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=TotalHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def team_total(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamTotalHistoryResponse]:
        """Get team totals for a line.

        Returns team-total price data associated with one sportsbook line, including
        eligible period data when requested. The line ID is scoped to one sportsbook.
        Authenticate with `X-TheRundown-Key` (recommended) or the `key` query parameter.
        Available to API plans within their allowed sportsbooks, periods, live-odds
        access and data-delay settings. Usage follows the plan data-point rules; this
        legacy route can omit `X-Datapoints`.

        `GET /api/v1/lines/{id}/team_total`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Set to `all_periods` to include period team totals and, with live
                odds access, in-play team totals (returned under
                `period_live_full_game`). For full in-play team-total history use `GET
                /api/v2/events/{eventID}/markets/history?market_ids=96`.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/lines/{}/team_total", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=TeamTotalHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncV1Lines(AsyncResource):
    """Legacy V1 line history and best lines.

    Reach it as `client.v1.lines` on an `AsyncTheRundown`.
    """

    async def best(
        self,
        *,
        event_ids: StringList,
        odds_format: Optional[OddsFormat] = None,
        period: Optional[Period] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, BestLineResponse]]:
        """Get best lines for multiple events.

        Compares the eligible sportsbooks and returns the best moneyline, spread and
        total for each requested event and period. Results are keyed by event ID; events
        without any qualifying priced market are omitted. Requires Starter or higher for
        best-lines access; a refusal returns `{"error":"Best lines require Starter plan
        or higher","upgrade_url":"/pricing/api"}`. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter.

        `GET /api/v1/lines/best`

        Args:
            event_ids: Required comma-separated event IDs. At most 50 entries per
                request; omission or an empty value returns 400.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            period: V1 period to compare. Unknown values fall back to period_full_game.
                Default: period_full_game.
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
            "/api/v1/lines/best",
            query=[
                ("event_ids", q.csv(event_ids)),
                ("odds_format", q.text(odds_format)),
                ("period", q.text(period)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=Dict[str, BestLineResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def moneyline(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[MoneylineHistoryResponse]:
        """Get moneyline price history for a line.

        Returns recorded moneyline price changes for one sportsbook line, newest first.
        Without `include`, the response contains full-game pregame history. Each page
        has up to `limit` rows per period, 1,000 by default. While `meta.has_more` is
        `true`, older rows are left: send the same request again with `cursor` set to
        `meta.next_cursor`. A page can hold fewer rows than `limit` and still have more,
        so stop only when `has_more` is `false`. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter.

        `GET /api/v1/lines/{id}/moneyline`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/lines/{}/moneyline", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=MoneylineHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def spread(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SpreadHistoryResponse]:
        """Get spread price history for a line.

        Returns recorded spread and handicap price changes for one sportsbook line,
        newest first. Without `include`, the response contains full-game pregame
        history. Each page has up to `limit` rows per period, 1,000 by default. While
        `meta.has_more` is `true`, older rows are left: send the same request again with
        `cursor` set to `meta.next_cursor`. A page can hold fewer rows than `limit` and
        still have more, so stop only when `has_more` is `false`.

        `GET /api/v1/lines/{id}/spread`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/lines/{}/spread", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=SpreadHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def total(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TotalHistoryResponse]:
        """Get total (over/under) price history for a line.

        Returns recorded over/under total price changes for one sportsbook line, newest
        first. Without `include`, the response contains full-game pregame history. Each
        page has up to `limit` rows per period, 1,000 by default. While `meta.has_more`
        is `true`, older rows are left: send the same request again with `cursor` set to
        `meta.next_cursor`. A page can hold fewer rows than `limit` and still have more,
        so stop only when `has_more` is `false`.

        `GET /api/v1/lines/{id}/total`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Without `include`, only the pregame full-game price history is
                returned. With `include=all_periods`, rows are grouped by period
                (`period_full_game`, halves, quarters/periods) and in-play rows are
                returned under `period_live_full_game` (live full game, halves, and
                quarters/periods together; tell them apart by `period_id` and
                `period_description`). Live rows require a subscription with live odds
                access.
            limit: Rows per period on one page, newest first. A value above 5000 returns
                up to 5000 rows; zero, a negative number, or a non-numeric value uses
                1000. Default: 1000.
            cursor: Page token. Leave it out for the first page. While `meta.has_more`
                is `true`, send the same request again with `cursor` set to
                `meta.next_cursor`. A token works only on the same endpoint and with the
                same `include` setting; any other token returns HTTP 400.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/lines/{}/total", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=TotalHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def team_total(
        self,
        line_id: Union[int, str],
        *,
        odds_format: Optional[OddsFormat] = None,
        include: Optional[LineInclude] = None,
        affiliate_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamTotalHistoryResponse]:
        """Get team totals for a line.

        Returns team-total price data associated with one sportsbook line, including
        eligible period data when requested. The line ID is scoped to one sportsbook.
        Authenticate with `X-TheRundown-Key` (recommended) or the `key` query parameter.
        Available to API plans within their allowed sportsbooks, periods, live-odds
        access and data-delay settings. Usage follows the plan data-point rules; this
        legacy route can omit `X-Datapoints`.

        `GET /api/v1/lines/{id}/team_total`

        Args:
            line_id: Line ID (`line_id`) from a V1 event response. Each line ID belongs
                to one sportsbook.
            odds_format: Odds representation for supported REST prices. Omit the
                parameter or use `american` to preserve the existing American format.
                Supported values are `american`, `decimal`, `fractional`, and
                `probability` (a 0..1 fraction). Fractional odds are reduced ratio
                strings. Decimal and probability values preserve the source number or
                numeric-string type. Default: american.
            include: Set to `all_periods` to include period team totals and, with live
                odds access, in-play team totals (returned under
                `period_live_full_game`). For full in-play team-total history use `GET
                /api/v2/events/{eventID}/markets/history?market_ids=96`.
            affiliate_ids: Optional comma-separated sportsbook IDs, intersected with the
                plan's allowed books. Since a line belongs to one sportsbook, excluding
                that book yields no eligible prices. Omit for the plan's eligible
                sportsbooks.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/lines/{}/team_total", line_id),
            query=[
                ("odds_format", q.text(odds_format)),
                ("include", q.text(include)),
                ("affiliate_ids", q.csv(affiliate_ids)),
            ],
            response_type=TeamTotalHistoryResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
