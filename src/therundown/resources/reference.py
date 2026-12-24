# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Reference data: sportsbooks and season types."""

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

__all__ = ["Reference", "AsyncReference"]


class Reference(SyncResource):
    """Reference data: sportsbooks and season types.

    Reach it as `client.reference`.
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

        Returns currently published sportsbook IDs, names, URLs and overall status. With
        sport_id, status is sport-scoped and status_scope is sport. include=sports adds
        sport_id, status and since for each stored sport row; combine with
        include=regions. Responses without parameters are unchanged. Status data is
        cached for up to 15 seconds. Treat unknown status values as unknown. Health
        labels do not filter odds. No authentication required. No API key is required.
        This reference endpoint consumes zero data points.

        `GET /api/v2/affiliates` This call needs no API key.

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
            "/api/v2/affiliates",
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
        """List all sportsbooks (alias for /affiliates).

        Returns currently published sportsbook IDs, names, URLs and overall status. With
        sport_id, status is sport-scoped and status_scope is sport. include=sports adds
        sport_id, status and since for each stored sport row; combine with
        include=regions. Responses without parameters are unchanged. Status data is
        cached for up to 15 seconds. Treat unknown status values as unknown. Health
        labels do not filter odds. No authentication required. No API key is required.
        This reference endpoint consumes zero data points.

        `GET /api/v2/sportsbooks` This call needs no API key.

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
            "/api/v2/sportsbooks",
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

        List season types per sport No API key is required. This reference endpoint
        consumes zero data points.

        `GET /api/v2/season_types` This call needs no API key.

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
            "/api/v2/season_types",
            response_type=SeasonTypesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncReference(AsyncResource):
    """Reference data: sportsbooks and season types.

    Reach it as `client.reference` on an `AsyncTheRundown`.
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

        Returns currently published sportsbook IDs, names, URLs and overall status. With
        sport_id, status is sport-scoped and status_scope is sport. include=sports adds
        sport_id, status and since for each stored sport row; combine with
        include=regions. Responses without parameters are unchanged. Status data is
        cached for up to 15 seconds. Treat unknown status values as unknown. Health
        labels do not filter odds. No authentication required. No API key is required.
        This reference endpoint consumes zero data points.

        `GET /api/v2/affiliates` This call needs no API key.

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
            "/api/v2/affiliates",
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
        """List all sportsbooks (alias for /affiliates).

        Returns currently published sportsbook IDs, names, URLs and overall status. With
        sport_id, status is sport-scoped and status_scope is sport. include=sports adds
        sport_id, status and since for each stored sport row; combine with
        include=regions. Responses without parameters are unchanged. Status data is
        cached for up to 15 seconds. Treat unknown status values as unknown. Health
        labels do not filter odds. No authentication required. No API key is required.
        This reference endpoint consumes zero data points.

        `GET /api/v2/sportsbooks` This call needs no API key.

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
            "/api/v2/sportsbooks",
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

        List season types per sport No API key is required. This reference endpoint
        consumes zero data points.

        `GET /api/v2/season_types` This call needs no API key.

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
            "/api/v2/season_types",
            response_type=SeasonTypesResponse,
            keyless=True,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
