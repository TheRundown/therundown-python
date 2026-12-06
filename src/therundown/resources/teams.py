# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""A team, its players and its season statistics."""

from __future__ import annotations

from typing import List, Mapping, Optional, Union

from .. import _query as q
from .._query import IdList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    PlayersResponse,
    PlayerStatResponse,
    TeamsResponse,
    TeamStats,
)

__all__ = ["Teams", "AsyncTeams"]


class Teams(SyncResource):
    """A team, its players and its season statistics.

    Reach it as `client.teams`.
    """

    def get(
        self,
        team_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamsResponse]:
        """Get a team by ID.

        Returns normalized team records for a canonical team ID, including conference,
        division and ranking metadata when available. Unknown IDs return an empty teams
        array. Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/teams/{teamID}/`

        Args:
            team_id: Normalized team ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/teams/{}/", team_id),
            response_type=TeamsResponse,
            operation_id="v2GetTeamByID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def players(
        self,
        team_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlayersResponse]:
        """Get players for a team.

        Returns normalized players currently associated with a canonical team ID. Use
        the player IDs for participant filters and player statistics; unknown team IDs
        return an empty players array. Authenticate server-side using X-TheRundown-Key,
        or the legacy key query parameter. Availability, bookmaker/period filters,
        history depth and data delay follow the API key's plan. This endpoint consumes
        zero data points.

        `GET /api/v2/teams/{teamID}/players`

        Args:
            team_id: Normalized team ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/teams/{}/players", team_id),
            response_type=PlayersResponse,
            operation_id="v2GetPlayersByTeam",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def stats(
        self,
        team_id: int,
        *,
        stats_ids: Optional[IdList] = None,
        year: Optional[int] = None,
        season_type: Optional[Union[int, str]] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[TeamStats]]:
        """Get season stats for a team.

        Returns team season aggregates for a canonical team. Without year, the
        new-account policy uses the current league season; legacy policy uses the
        current calendar year. season_type defaults to regular season (2). Authenticate
        server-side using X-TheRundown-Key, or the legacy key query parameter.
        Availability, bookmaker/period filters, history depth and data delay follow the
        API key's plan.

        `GET /api/v2/teams/{teamID}/stats`

        Args:
            team_id: Canonical normalized team ID from a teams response.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            year: Season year as an integer. Omit for the key policy's current league
                season (legacy policy: current calendar year). Invalid integers return
                400 text/plain: Invalid year parameter.
            season_type: Season type ID, default 2 (regular season). Use the
                season_types reference to discover source-specific values.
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
            path("/api/v2/teams/{}/stats", team_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("year", q.text(year)),
                ("season_type", q.text(season_type)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[TeamStats],
            operation_id="v2GetTeamStats",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def player_stats(
        self,
        team_id: int,
        *,
        stats_ids: Optional[IdList] = None,
        player_ids: Optional[IdList] = None,
        year: Optional[int] = None,
        season_type: Optional[Union[int, str]] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[PlayerStatResponse]]:
        """Get player season stats for a team.

        Returns season aggregates for players on a canonical team, optionally filtered
        by player and stat IDs. Without year, the current league season is selected for
        a policy-governed key; legacy policy uses the calendar year. Authenticate
        server-side using X-TheRundown-Key, or the legacy key query parameter.
        Availability, bookmaker/period filters, history depth and data delay follow the
        API key's plan.

        `GET /api/v2/teams/{teamID}/players/stats`

        Args:
            team_id: Canonical normalized team ID from a teams response.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            player_ids: Player IDs. Only the first six nonempty IDs are used; omit to
                include all matching players.
            year: Season year as an integer. Omit for the key policy's current league
                season (legacy policy: current calendar year). Invalid integers return
                400 text/plain: Invalid year parameter.
            season_type: Season type ID, default 2 (regular season). Use the
                season_types reference to discover source-specific values.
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
            path("/api/v2/teams/{}/players/stats", team_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("player_ids", q.csv(player_ids)),
                ("year", q.text(year)),
                ("season_type", q.text(season_type)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[PlayerStatResponse],
            operation_id="v2GetPlayerStatsByTeam",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncTeams(AsyncResource):
    """A team, its players and its season statistics.

    Reach it as `client.teams` on an `AsyncTheRundown`.
    """

    async def get(
        self,
        team_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamsResponse]:
        """Get a team by ID.

        Returns normalized team records for a canonical team ID, including conference,
        division and ranking metadata when available. Unknown IDs return an empty teams
        array. Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/teams/{teamID}/`

        Args:
            team_id: Normalized team ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/teams/{}/", team_id),
            response_type=TeamsResponse,
            operation_id="v2GetTeamByID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def players(
        self,
        team_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PlayersResponse]:
        """Get players for a team.

        Returns normalized players currently associated with a canonical team ID. Use
        the player IDs for participant filters and player statistics; unknown team IDs
        return an empty players array. Authenticate server-side using X-TheRundown-Key,
        or the legacy key query parameter. Availability, bookmaker/period filters,
        history depth and data delay follow the API key's plan. This endpoint consumes
        zero data points.

        `GET /api/v2/teams/{teamID}/players`

        Args:
            team_id: Normalized team ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/teams/{}/players", team_id),
            response_type=PlayersResponse,
            operation_id="v2GetPlayersByTeam",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def stats(
        self,
        team_id: int,
        *,
        stats_ids: Optional[IdList] = None,
        year: Optional[int] = None,
        season_type: Optional[Union[int, str]] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[TeamStats]]:
        """Get season stats for a team.

        Returns team season aggregates for a canonical team. Without year, the
        new-account policy uses the current league season; legacy policy uses the
        current calendar year. season_type defaults to regular season (2). Authenticate
        server-side using X-TheRundown-Key, or the legacy key query parameter.
        Availability, bookmaker/period filters, history depth and data delay follow the
        API key's plan.

        `GET /api/v2/teams/{teamID}/stats`

        Args:
            team_id: Canonical normalized team ID from a teams response.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            year: Season year as an integer. Omit for the key policy's current league
                season (legacy policy: current calendar year). Invalid integers return
                400 text/plain: Invalid year parameter.
            season_type: Season type ID, default 2 (regular season). Use the
                season_types reference to discover source-specific values.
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
            path("/api/v2/teams/{}/stats", team_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("year", q.text(year)),
                ("season_type", q.text(season_type)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[TeamStats],
            operation_id="v2GetTeamStats",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def player_stats(
        self,
        team_id: int,
        *,
        stats_ids: Optional[IdList] = None,
        player_ids: Optional[IdList] = None,
        year: Optional[int] = None,
        season_type: Optional[Union[int, str]] = None,
        stat_ids: Optional[IdList] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[List[PlayerStatResponse]]:
        """Get player season stats for a team.

        Returns season aggregates for players on a canonical team, optionally filtered
        by player and stat IDs. Without year, the current league season is selected for
        a policy-governed key; legacy policy uses the calendar year. Authenticate
        server-side using X-TheRundown-Key, or the legacy key query parameter.
        Availability, bookmaker/period filters, history depth and data delay follow the
        API key's plan.

        `GET /api/v2/teams/{teamID}/players/stats`

        Args:
            team_id: Canonical normalized team ID from a teams response.
            stats_ids: Statistic definition IDs, in requested order; only the first 12
                nonempty IDs are used. Takes precedence over the legacy stat_ids alias.
            player_ids: Player IDs. Only the first six nonempty IDs are used; omit to
                include all matching players.
            year: Season year as an integer. Omit for the key policy's current league
                season (legacy policy: current calendar year). Invalid integers return
                400 text/plain: Invalid year parameter.
            season_type: Season type ID, default 2 (regular season). Use the
                season_types reference to discover source-specific values.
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
            path("/api/v2/teams/{}/players/stats", team_id),
            query=[
                ("stats_ids", q.csv(stats_ids)),
                ("player_ids", q.csv(player_ids)),
                ("year", q.text(year)),
                ("season_type", q.text(season_type)),
                ("stat_ids", q.csv(stat_ids)),
            ],
            response_type=List[PlayerStatResponse],
            operation_id="v2GetPlayerStatsByTeam",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
