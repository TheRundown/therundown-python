# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Legacy V1 reference data."""

from __future__ import annotations

from typing import Mapping, Optional, Sequence, Union

from .. import _query as q
from .._resource import AsyncResource, SyncResource
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    AffiliatesResponse,
    SeasonTypesResponse,
)
from ..types import (
    AffiliateInclude,
)

__all__ = ["V1Reference", "AsyncV1Reference"]


class V1Reference(SyncResource):
    """Legacy V1 reference data.

    Reach it as `client.v1.reference`.
    """

    def affiliates(
        self,
        *,
        include: Optional[Union[AffiliateInclude, Sequence[AffiliateInclude]]] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[AffiliatesResponse]:
        """List all sportsbooks/affiliates.

        Lists the enabled sportsbooks/affiliates and their public URLs/status. Include
        regions or sport-scoped status when needed. No API key is required. This
        metadata response uses no data points, so it has no `X-Datapoints` header.
        Authenticated requests still follow account and request-rate limits.

        `GET /api/v1/affiliates` This call needs no API key.

        Args:
            include: `regions` adds the regions of each sportsbook, `sports` its status
                in each sport. For both, send `include=regions,sports`.
            sport_id: One sport ID. `status` then tells how each sportsbook is doing in
                that sport, and each entry has `status_scope` set to `sport`. The list
                always has all sportsbooks. `healthy` doesn't mean that a sportsbook
                covers the sport: one without a status of its own there is `healthy`
                too, even for a sport ID that doesn't exist. An empty value, `0`, text,
                or more than one ID returns `400`.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v1/affiliates",
            query=[
                ("include", q.csv(include)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=AffiliatesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def sportsbooks(
        self,
        *,
        include: Optional[Union[AffiliateInclude, Sequence[AffiliateInclude]]] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[AffiliatesResponse]:
        """List all sportsbooks (alias).

        Alias of `/api/v1/affiliates`: lists the enabled sportsbooks and their public
        URLs/status. No API key is required. This metadata response uses no data points,
        so it has no `X-Datapoints` header. Authenticated requests still follow account
        and request-rate limits.

        `GET /api/v1/sportsbooks` This call needs no API key.

        Args:
            include: `regions` adds the regions of each sportsbook, `sports` its status
                in each sport. For both, send `include=regions,sports`.
            sport_id: One sport ID. `status` then tells how each sportsbook is doing in
                that sport, and each entry has `status_scope` set to `sport`. The list
                always has all sportsbooks. `healthy` doesn't mean that a sportsbook
                covers the sport: one without a status of its own there is `healthy`
                too, even for a sport ID that doesn't exist. An empty value, `0`, text,
                or more than one ID returns `400`.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v1/sportsbooks",
            query=[
                ("include", q.csv(include)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=AffiliatesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def season_types(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SeasonTypesResponse]:
        """List season types per sport.

        Lists season types observed for games, grouped by sport metadata. Use the
        returned season type IDs in schedule filters. Unlike `/api/v2/season_types`,
        this V1 path requires authentication. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter. Available to API plans within their
        allowed sportsbooks, periods, live-odds access and data-delay settings. This
        metadata response uses no data points, so it has no `X-Datapoints` header.

        `GET /api/v1/season_types`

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
            "/api/v1/season_types",
            response_type=SeasonTypesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncV1Reference(AsyncResource):
    """Legacy V1 reference data.

    Reach it as `client.v1.reference` on an `AsyncTheRundown`.
    """

    async def affiliates(
        self,
        *,
        include: Optional[Union[AffiliateInclude, Sequence[AffiliateInclude]]] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[AffiliatesResponse]:
        """List all sportsbooks/affiliates.

        Lists the enabled sportsbooks/affiliates and their public URLs/status. Include
        regions or sport-scoped status when needed. No API key is required. This
        metadata response uses no data points, so it has no `X-Datapoints` header.
        Authenticated requests still follow account and request-rate limits.

        `GET /api/v1/affiliates` This call needs no API key.

        Args:
            include: `regions` adds the regions of each sportsbook, `sports` its status
                in each sport. For both, send `include=regions,sports`.
            sport_id: One sport ID. `status` then tells how each sportsbook is doing in
                that sport, and each entry has `status_scope` set to `sport`. The list
                always has all sportsbooks. `healthy` doesn't mean that a sportsbook
                covers the sport: one without a status of its own there is `healthy`
                too, even for a sport ID that doesn't exist. An empty value, `0`, text,
                or more than one ID returns `400`.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v1/affiliates",
            query=[
                ("include", q.csv(include)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=AffiliatesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def sportsbooks(
        self,
        *,
        include: Optional[Union[AffiliateInclude, Sequence[AffiliateInclude]]] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[AffiliatesResponse]:
        """List all sportsbooks (alias).

        Alias of `/api/v1/affiliates`: lists the enabled sportsbooks and their public
        URLs/status. No API key is required. This metadata response uses no data points,
        so it has no `X-Datapoints` header. Authenticated requests still follow account
        and request-rate limits.

        `GET /api/v1/sportsbooks` This call needs no API key.

        Args:
            include: `regions` adds the regions of each sportsbook, `sports` its status
                in each sport. For both, send `include=regions,sports`.
            sport_id: One sport ID. `status` then tells how each sportsbook is doing in
                that sport, and each entry has `status_scope` set to `sport`. The list
                always has all sportsbooks. `healthy` doesn't mean that a sportsbook
                covers the sport: one without a status of its own there is `healthy`
                too, even for a sport ID that doesn't exist. An empty value, `0`, text,
                or more than one ID returns `400`.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v1/sportsbooks",
            query=[
                ("include", q.csv(include)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=AffiliatesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def season_types(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SeasonTypesResponse]:
        """List season types per sport.

        Lists season types observed for games, grouped by sport metadata. Use the
        returned season type IDs in schedule filters. Unlike `/api/v2/season_types`,
        this V1 path requires authentication. Authenticate with `X-TheRundown-Key`
        (recommended) or the `key` query parameter. Available to API plans within their
        allowed sportsbooks, periods, live-odds access and data-delay settings. This
        metadata response uses no data points, so it has no `X-Datapoints` header.

        `GET /api/v1/season_types`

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
            "/api/v1/season_types",
            response_type=SeasonTypesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
