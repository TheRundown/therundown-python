# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Sportsbook promotions such as boosts."""

from __future__ import annotations

from typing import AsyncIterator, Iterator, Mapping, Optional

from .. import _query as q
from .._pagination import dig, paginate, paginate_async
from .._query import DateInput, IdList
from .._resource import AsyncResource, SyncResource
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    Promotion,
    PromotionsResponse,
)
from ..types import (
    OddsFormat,
    PromotionStatusFilter,
    PromotionType,
)

__all__ = ["Promotions", "AsyncPromotions"]


class Promotions(SyncResource):
    """Sportsbook promotions such as boosts.

    Reach it as `client.promotions`.
    """

    def list(
        self,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        sport_id: Optional[int] = None,
        event_id: Optional[str] = None,
        type: Optional[PromotionType] = None,
        status: Optional[PromotionStatusFilter] = None,
        date: Optional[DateInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PromotionsResponse]:
        """Get sportsbook promotions.

        Read source-reported odds boosts and promotion records, optionally scoped by
        book, event, sport, type or UTC start date. Authenticate with X-TheRundown-Key
        (recommended) or key=. Requires a provisioned Pro, Ultra, Super, Mega, Max or
        Enterprise API subscription; Free, Starter and absent/unknown subscriptions are
        denied. Each returned promotion costs one data point. Filters may each be
        specified once; duplicate parameters are rejected. Results are ordered by
        affiliate_id then promo_id.

        `GET /api/v2/promotions`

        Args:
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            affiliate_ids: Positive affiliate IDs, at most 100 entries. Duplicate IDs
                are deduplicated.
            sport_id: Positive sport ID.
            event_id: Exact event identifier; surrounding whitespace is trimmed.
            type: Promotion category. Omit to include every supported type.
            status: all includes active, suspended, and expired promotions. Default:
                active.
            date: UTC YYYY-MM-DD matching starts_at from midnight inclusive to the next
                midnight exclusive. Excludes records with null starts_at.
            limit: Page size; 1 to 500, default 100. Values outside the range return
                400.
            cursor: Opaque next_cursor from the previous page.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/promotions",
            query=[
                ("odds_format", q.text(odds_format)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("sport_id", q.text(sport_id)),
                ("event_id", q.text(event_id)),
                ("type", q.text(type)),
                ("status", q.text(status)),
                ("date", q.date(date)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
            ],
            response_type=PromotionsResponse,
            operation_id="v2GetPromotions",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def list_all(
        self,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        sport_id: Optional[int] = None,
        event_id: Optional[str] = None,
        type: Optional[PromotionType] = None,
        status: Optional[PromotionStatusFilter] = None,
        date: Optional[DateInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> Iterator[Promotion]:
        """Iterate over every item that `list()` returns, following the cursor from page to
        page.

        Takes the same arguments as `list()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/promotions`

        Args:
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            affiliate_ids: Positive affiliate IDs, at most 100 entries. Duplicate IDs
                are deduplicated.
            sport_id: Positive sport ID.
            event_id: Exact event identifier; surrounding whitespace is trimmed.
            type: Promotion category. Omit to include every supported type.
            status: all includes active, suspended, and expired promotions. Default:
                active.
            date: UTC YYYY-MM-DD matching starts_at from midnight inclusive to the next
                midnight exclusive. Excludes records with null starts_at.
            limit: Page size; 1 to 500, default 100. Values outside the range return
                400.
            cursor: Opaque next_cursor from the previous page.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate(
            lambda cursor: self.list(
                odds_format=odds_format,
                affiliate_ids=affiliate_ids,
                sport_id=sport_id,
                event_id=event_id,
                type=type,
                status=status,
                date=date,
                limit=limit,
                cursor=cursor,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.promotions or [],
            lambda page: dig(page.data, "next_cursor"),
            cursor,
        )


class AsyncPromotions(AsyncResource):
    """Sportsbook promotions such as boosts.

    Reach it as `client.promotions` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        sport_id: Optional[int] = None,
        event_id: Optional[str] = None,
        type: Optional[PromotionType] = None,
        status: Optional[PromotionStatusFilter] = None,
        date: Optional[DateInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PromotionsResponse]:
        """Get sportsbook promotions.

        Read source-reported odds boosts and promotion records, optionally scoped by
        book, event, sport, type or UTC start date. Authenticate with X-TheRundown-Key
        (recommended) or key=. Requires a provisioned Pro, Ultra, Super, Mega, Max or
        Enterprise API subscription; Free, Starter and absent/unknown subscriptions are
        denied. Each returned promotion costs one data point. Filters may each be
        specified once; duplicate parameters are rejected. Results are ordered by
        affiliate_id then promo_id.

        `GET /api/v2/promotions`

        Args:
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            affiliate_ids: Positive affiliate IDs, at most 100 entries. Duplicate IDs
                are deduplicated.
            sport_id: Positive sport ID.
            event_id: Exact event identifier; surrounding whitespace is trimmed.
            type: Promotion category. Omit to include every supported type.
            status: all includes active, suspended, and expired promotions. Default:
                active.
            date: UTC YYYY-MM-DD matching starts_at from midnight inclusive to the next
                midnight exclusive. Excludes records with null starts_at.
            limit: Page size; 1 to 500, default 100. Values outside the range return
                400.
            cursor: Opaque next_cursor from the previous page.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/promotions",
            query=[
                ("odds_format", q.text(odds_format)),
                ("affiliate_ids", q.csv(affiliate_ids)),
                ("sport_id", q.text(sport_id)),
                ("event_id", q.text(event_id)),
                ("type", q.text(type)),
                ("status", q.text(status)),
                ("date", q.date(date)),
                ("limit", q.text(limit)),
                ("cursor", q.text(cursor)),
            ],
            response_type=PromotionsResponse,
            operation_id="v2GetPromotions",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def list_all(
        self,
        *,
        odds_format: Optional[OddsFormat] = None,
        affiliate_ids: Optional[IdList] = None,
        sport_id: Optional[int] = None,
        event_id: Optional[str] = None,
        type: Optional[PromotionType] = None,
        status: Optional[PromotionStatusFilter] = None,
        date: Optional[DateInput] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncIterator[Promotion]:
        """Iterate over every item that `list()` returns, following the cursor from page to
        page.

        Takes the same arguments as `list()`. Each page is one request, made when the
        loop reaches it.

        `GET /api/v2/promotions`

        Args:
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            affiliate_ids: Positive affiliate IDs, at most 100 entries. Duplicate IDs
                are deduplicated.
            sport_id: Positive sport ID.
            event_id: Exact event identifier; surrounding whitespace is trimmed.
            type: Promotion category. Omit to include every supported type.
            status: all includes active, suspended, and expired promotions. Default:
                active.
            date: UTC YYYY-MM-DD matching starts_at from midnight inclusive to the next
                midnight exclusive. Excludes records with null starts_at.
            limit: Page size; 1 to 500, default 100. Values outside the range return
                400.
            cursor: Opaque next_cursor from the previous page.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate_async(
            lambda cursor: self.list(
                odds_format=odds_format,
                affiliate_ids=affiliate_ids,
                sport_id=sport_id,
                event_id=event_id,
                type=type,
                status=status,
                date=date,
                limit=limit,
                cursor=cursor,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.promotions or [],
            lambda page: dig(page.data, "next_cursor"),
            cursor,
        )
