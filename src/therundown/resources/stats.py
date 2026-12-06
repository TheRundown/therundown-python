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
        Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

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
            operation_id="v2GetAllStats",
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

        Returns a fixed, marked complete-game statistics fixture for schema and parser
        evaluation. It is not live data, grants no production-data entitlement, and
        should not be polled. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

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
            operation_id="v2GetStatsSample",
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

        Returns team game statistics grouped by team for one event. The completion
        metadata identifies a fully processed game box; empty matching data remains an
        empty list. Authenticate server-side using X-TheRundown-Key, or the legacy key
        query parameter. Availability, bookmaker/period filters, history depth and data
        delay follow the API key's plan. Production statistics use the key's game,
        season, history and live-stat capabilities; see [Stats
        Access](https://docs.therundown.io/guides/stats-access).

        `GET /api/v2/events/{eventID}/stats`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            team_id: Filter by team ID.
            stat_ids: Legacy alias of stats_ids. Used only when stats_ids is absent; at
                most 12 nonempty IDs.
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
            operation_id="v2GetStatsByEvent",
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

        Returns player game statistics grouped by player for one event. Each group
        carries the player identity once and event-specific completion metadata; use
        this for an event box score. Authenticate server-side using X-TheRundown-Key, or
        the legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. Production statistics use the
        key's game, season, history and live-stat capabilities; see [Stats
        Access](https://docs.therundown.io/guides/stats-access).

        `GET /api/v2/events/{eventID}/players/stats`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            player_ids: Player IDs. Only the first six nonempty IDs are used; omit to
                include all matching players.
            stat_ids: Legacy alias of stats_ids. Used only when stats_ids is absent; at
                most 12 nonempty IDs.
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
            operation_id="v2GetPlayerStatsByEvent",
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
        Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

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
            operation_id="v2GetAllStats",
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

        Returns a fixed, marked complete-game statistics fixture for schema and parser
        evaluation. It is not live data, grants no production-data entitlement, and
        should not be polled. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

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
            operation_id="v2GetStatsSample",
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

        Returns team game statistics grouped by team for one event. The completion
        metadata identifies a fully processed game box; empty matching data remains an
        empty list. Authenticate server-side using X-TheRundown-Key, or the legacy key
        query parameter. Availability, bookmaker/period filters, history depth and data
        delay follow the API key's plan. Production statistics use the key's game,
        season, history and live-stat capabilities; see [Stats
        Access](https://docs.therundown.io/guides/stats-access).

        `GET /api/v2/events/{eventID}/stats`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            team_id: Filter by team ID.
            stat_ids: Legacy alias of stats_ids. Used only when stats_ids is absent; at
                most 12 nonempty IDs.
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
            operation_id="v2GetStatsByEvent",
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

        Returns player game statistics grouped by player for one event. Each group
        carries the player identity once and event-specific completion metadata; use
        this for an event box score. Authenticate server-side using X-TheRundown-Key, or
        the legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. Production statistics use the
        key's game, season, history and live-stat capabilities; see [Stats
        Access](https://docs.therundown.io/guides/stats-access).

        `GET /api/v2/events/{eventID}/players/stats`

        Args:
            event_id: Canonical V2 event ID from the `event_id` field returned by event
                endpoints.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            player_ids: Player IDs. Only the first six nonempty IDs are used; omit to
                include all matching players.
            stat_ids: Legacy alias of stats_ids. Used only when stats_ids is absent; at
                most 12 nonempty IDs.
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
            operation_id="v2GetPlayerStatsByEvent",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
