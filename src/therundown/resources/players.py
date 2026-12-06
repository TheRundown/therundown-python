# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Players."""

from __future__ import annotations

from typing import Mapping, Optional

from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    PlayersResponse,
)

__all__ = ["Players", "AsyncPlayers"]


class Players(SyncResource):
    """Players.

    Reach it as `client.players`.
    """

    def get(
        self,
        player_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlayersResponse]:
        """Get a player by ID.

        Returns normalized player records for a canonical player ID. The response
        retains the players array wrapper even for a single ID; an unknown player
        produces an empty array. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/players/{playerID}`

        Args:
            player_id: Canonical normalized player ID from a players response.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/players/{}", player_id),
            response_type=PlayersResponse,
            operation_id="v2GetPlayerByID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncPlayers(AsyncResource):
    """Players.

    Reach it as `client.players` on an `AsyncTheRundown`.
    """

    async def get(
        self,
        player_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlayersResponse]:
        """Get a player by ID.

        Returns normalized player records for a canonical player ID. The response
        retains the players array wrapper even for a single ID; an unknown player
        produces an empty array. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/players/{playerID}`

        Args:
            player_id: Canonical normalized player ID from a players response.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/players/{}", player_id),
            response_type=PlayersResponse,
            operation_id="v2GetPlayerByID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
