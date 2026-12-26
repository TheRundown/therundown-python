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

        Returns one player, inside a `players` array. An unknown ID gives an empty
        array. Call the API from your server, with your key in the `X-TheRundown-Key`
        header. The older `key` query parameter works too. This request uses no data
        points.

        `GET /api/v2/players/{playerID}`

        Args:
            player_id: The player's ID, from a list of players.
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

        Returns one player, inside a `players` array. An unknown ID gives an empty
        array. Call the API from your server, with your key in the `X-TheRundown-Key`
        header. The older `key` query parameter works too. This request uses no data
        points.

        `GET /api/v2/players/{playerID}`

        Args:
            player_id: The player's ID, from a list of players.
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
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
