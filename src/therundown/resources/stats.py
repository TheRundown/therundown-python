# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Statistic definitions and box-score statistics for an event."""

from __future__ import annotations

from typing import List, Mapping, Optional

from .. import _query as q
from .._query import IdList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    PlayerGameStatResponse,
    StatDefinition,
    StatsSampleResponse,
    TeamGameStatResponse,
)

__all__ = ["Stats", "AsyncStats"]


class Stats(SyncResource):
    """Statistic definitions and box-score statistics for an event.

    Reach it as `client.stats`.
    """

    def list(
        self,
        *,
        id: Optional[int] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[StatDefinition]]:
        """List all stat definitions.

        Lists statistic definitions, optionally filtered by one stat ID and sport ID.
        Use the returned definition IDs in stats_ids on game and season-stat endpoints.
        Call the API from your server, with your key in the `X-TheRundown-Key` header.
        The older `key` query parameter works too. This request uses no data points.

        `GET /api/v2/stats`

        Args:
            id: Filter by stat ID.
            sport_id: Filter by sport ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/stats",
            query=[
                ("id", q.text(id)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=List[StatDefinition],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def sample(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[StatsSampleResponse]:
        """Get a fixed complete-game stats sample.

        Returns the box score of one finished MLB game, always the same one. It works on
        every plan and uses no data points. Build and test your parser with it. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

        `GET /api/v2/stats/sample`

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
            "/api/v2/stats/sample",
            response_type=StatsSampleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def for_event(
        self,
        event_id: str,
        *,
        stats_ids: Optional[IdList] = None,
        team_id: Optional[int] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[TeamGameStatResponse]]:
        """Get team game stats for an event.

        Returns the statistics of one game, grouped by team. `meta.complete` is `true`
        when the game is over and its box score is complete. If nothing matches, the
        list is empty. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. Your plan
        decides which statistics you get: see [Stats
        Access](https://docs.therundown.io/guides/stats-access). If your plan doesn't
        include them, you get `403`. A `503` means that we couldn't check your access at
        that moment.

        `GET /api/v2/events/{eventID}/stats`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            stats_ids: Stat IDs. Only the first 12 count. `GET /api/v2/stats` lists the
                IDs.
            team_id: Filter by team ID.
            stat_ids: Older name of `stats_ids`. Used only when `stats_ids` is missing.
                Only the first 12 IDs count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/stats", event_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("team_id", q.text(team_id)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[TeamGameStatResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def players_for_event(
        self,
        event_id: str,
        *,
        stats_ids: Optional[IdList] = None,
        player_ids: Optional[IdList] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[PlayerGameStatResponse]]:
        """Get player game stats for an event.

        Returns the statistics of one game, grouped by player: the box score.
        `meta.complete` is `true` when the game is over and its box score is complete.
        Players who didn't play are missing or have `did_not_play` set to `true`: see
        [Players missing from the box
        score](https://docs.therundown.io/guides/scores-and-results#players-missing-from-the-box-score).
        Call the API from your server, with your key in the `X-TheRundown-Key` header.
        The older `key` query parameter works too.

        `GET /api/v2/events/{eventID}/players/stats`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            stats_ids: Stat IDs. Only the first 12 count. `GET /api/v2/stats` lists the
                IDs.
            player_ids: Player IDs. Only the first 6 count. Without it, you get all
                players.
            stat_ids: Older name of `stats_ids`. Used only when `stats_ids` is missing.
                Only the first 12 IDs count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/events/{}/players/stats", event_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("player_ids", q.csv(player_ids)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[PlayerGameStatResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncStats(AsyncResource):
    """Statistic definitions and box-score statistics for an event.

    Reach it as `client.stats` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        *,
        id: Optional[int] = None,
        sport_id: Optional[int] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[StatDefinition]]:
        """List all stat definitions.

        Lists statistic definitions, optionally filtered by one stat ID and sport ID.
        Use the returned definition IDs in stats_ids on game and season-stat endpoints.
        Call the API from your server, with your key in the `X-TheRundown-Key` header.
        The older `key` query parameter works too. This request uses no data points.

        `GET /api/v2/stats`

        Args:
            id: Filter by stat ID.
            sport_id: Filter by sport ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/stats",
            query=[
                ("id", q.text(id)),
                ("sport_id", q.text(sport_id)),
            ],
            response_type=List[StatDefinition],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def sample(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[StatsSampleResponse]:
        """Get a fixed complete-game stats sample.

        Returns the box score of one finished MLB game, always the same one. It works on
        every plan and uses no data points. Build and test your parser with it. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

        `GET /api/v2/stats/sample`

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
            "/api/v2/stats/sample",
            response_type=StatsSampleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def for_event(
        self,
        event_id: str,
        *,
        stats_ids: Optional[IdList] = None,
        team_id: Optional[int] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[TeamGameStatResponse]]:
        """Get team game stats for an event.

        Returns the statistics of one game, grouped by team. `meta.complete` is `true`
        when the game is over and its box score is complete. If nothing matches, the
        list is empty. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. Your plan
        decides which statistics you get: see [Stats
        Access](https://docs.therundown.io/guides/stats-access). If your plan doesn't
        include them, you get `403`. A `503` means that we couldn't check your access at
        that moment.

        `GET /api/v2/events/{eventID}/stats`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            stats_ids: Stat IDs. Only the first 12 count. `GET /api/v2/stats` lists the
                IDs.
            team_id: Filter by team ID.
            stat_ids: Older name of `stats_ids`. Used only when `stats_ids` is missing.
                Only the first 12 IDs count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/stats", event_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("team_id", q.text(team_id)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[TeamGameStatResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def players_for_event(
        self,
        event_id: str,
        *,
        stats_ids: Optional[IdList] = None,
        player_ids: Optional[IdList] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[PlayerGameStatResponse]]:
        """Get player game stats for an event.

        Returns the statistics of one game, grouped by player: the box score.
        `meta.complete` is `true` when the game is over and its box score is complete.
        Players who didn't play are missing or have `did_not_play` set to `true`: see
        [Players missing from the box
        score](https://docs.therundown.io/guides/scores-and-results#players-missing-from-the-box-score).
        Call the API from your server, with your key in the `X-TheRundown-Key` header.
        The older `key` query parameter works too.

        `GET /api/v2/events/{eventID}/players/stats`

        Args:
            event_id: The `event_id` of the game, from any list of events.
            stats_ids: Stat IDs. Only the first 12 count. `GET /api/v2/stats` lists the
                IDs.
            player_ids: Player IDs. Only the first 6 count. Without it, you get all
                players.
            stat_ids: Older name of `stats_ids`. Used only when `stats_ids` is missing.
                Only the first 12 IDs count.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/events/{}/players/stats", event_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("player_ids", q.csv(player_ids)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[PlayerGameStatResponse],
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
