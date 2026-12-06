# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Keyless, delayed odds and schedules. These calls need no API key."""

from __future__ import annotations

from typing import Mapping, Optional

from .. import _query as q
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    PublicOddsResponse,
    PublicScheduleEventResponse,
    PublicScheduleResponse,
    PublicTournamentResponse,
)
from ..types import (
    OddsFormat,
)

__all__ = ["Public", "AsyncPublic"]


class Public(SyncResource):
    """Keyless, delayed odds and schedules. These calls need no API key.

    Reach it as `client.public`.
    """

    def odds(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicOddsResponse]:
        """Get public delayed odds.

        Get keyless, deliberately limited odds with prices delayed by at least 10
        minutes. Only books 19 (DraftKings), 22 (BetMGM), and 23 (FanDuel) are exposed,
        at most 40 events and three delayed in-play games per sport. Upcoming games
        normally cover today through six days ahead in America/Chicago. Sport 45 is
        schedule-only, so its markets arrays are empty. Snapshot scope filters are
        ignored; odds_format changes presentation only.

        `GET /api/v2/public/odds/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/public/odds/{}", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicOddsResponse,
            keyless=True,
            operation_id="v2GetPublicOdds",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def schedule(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicScheduleResponse]:
        """Get public schedule and finals.

        Get a keyless cached schedule without odds or bookmaker data:
        upcoming/in-progress games today through six days ahead, plus completed games
        from the past seven days in America/Chicago. Coupe de France (sport 45) looks 21
        days ahead. FBS/Division I filters apply to NCAAF/NCAAB. Snapshots are built in
        five-minute generations; the newest available generation within 30 minutes may
        be served. Scope query filters are ignored. No authentication or data-point
        billing applies.

        `GET /api/v2/public/schedule/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/public/schedule/{}", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicScheduleResponse,
            keyless=True,
            operation_id="v2GetPublicSchedule",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def schedule_event(
        self,
        sport_id: int,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicScheduleEventResponse]:
        """Get one public schedule event.

        Get one event from the keyless schedule snapshot. The list field identifies
        upcoming or finals. A final may include the three public books' opening_markets
        and closing_markets for full-game markets 1/2/3; a missing book/market/side is
        omitted, and the final's line cache can take about an hour to warm. The route
        does not read live database prices and returns 404 when the event is outside the
        stored window. No authentication or data-point billing applies.

        `GET /api/v2/public/schedule/{sportID}/events/{eventID}` This call needs no API
        key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: Event ID present in the cached public schedule; letters, numbers,
                underscore or hyphen,1 to 64 characters.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/public/schedule/{}/events/{}", sport_id, event_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicScheduleEventResponse,
            keyless=True,
            operation_id="v2GetPublicScheduleEvent",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def tournament(
        self,
        tournament: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicTournamentResponse]:
        """Get a public tournament schedule.

        Get the allowlisted tournament's fixture schedule and scores without odds,
        markets or entitled live-game-state data. The current allowlist is fifa (FIFA
        World Cup 2026, June 11, July 19 inclusive UTC). The whole response is cached 15
        seconds; score overlay has its own 10-second cache. This is a cached public
        schedule/score route, not a real-time priced data feed. No authentication or
        data-point billing applies. Sport/tournament and book allowlists are fixed;
        requesting a wider scope does not expand them.

        `GET /api/v2/public/tournament/{tournament}` This call needs no API key.

        Args:
            tournament: Allowlisted tournament slug; currently only fifa.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/public/tournament/{}", tournament),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicTournamentResponse,
            keyless=True,
            operation_id="v2GetPublicTournament",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncPublic(AsyncResource):
    """Keyless, delayed odds and schedules. These calls need no API key.

    Reach it as `client.public` on an `AsyncTheRundown`.
    """

    async def odds(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicOddsResponse]:
        """Get public delayed odds.

        Get keyless, deliberately limited odds with prices delayed by at least 10
        minutes. Only books 19 (DraftKings), 22 (BetMGM), and 23 (FanDuel) are exposed,
        at most 40 events and three delayed in-play games per sport. Upcoming games
        normally cover today through six days ahead in America/Chicago. Sport 45 is
        schedule-only, so its markets arrays are empty. Snapshot scope filters are
        ignored; odds_format changes presentation only.

        `GET /api/v2/public/odds/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/public/odds/{}", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicOddsResponse,
            keyless=True,
            operation_id="v2GetPublicOdds",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def schedule(
        self,
        sport_id: int,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicScheduleResponse]:
        """Get public schedule and finals.

        Get a keyless cached schedule without odds or bookmaker data:
        upcoming/in-progress games today through six days ahead, plus completed games
        from the past seven days in America/Chicago. Coupe de France (sport 45) looks 21
        days ahead. FBS/Division I filters apply to NCAAF/NCAAB. Snapshots are built in
        five-minute generations; the newest available generation within 30 minutes may
        be served. Scope query filters are ignored. No authentication or data-point
        billing applies.

        `GET /api/v2/public/schedule/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/public/schedule/{}", sport_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicScheduleResponse,
            keyless=True,
            operation_id="v2GetPublicSchedule",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def schedule_event(
        self,
        sport_id: int,
        event_id: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicScheduleEventResponse]:
        """Get one public schedule event.

        Get one event from the keyless schedule snapshot. The list field identifies
        upcoming or finals. A final may include the three public books' opening_markets
        and closing_markets for full-game markets 1/2/3; a missing book/market/side is
        omitted, and the final's line cache can take about an hour to warm. The route
        does not read live database prices and returns 404 when the event is outside the
        stored window. No authentication or data-point billing applies.

        `GET /api/v2/public/schedule/{sportID}/events/{eventID}` This call needs no API
        key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: Event ID present in the cached public schedule; letters, numbers,
                underscore or hyphen,1 to 64 characters.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/public/schedule/{}/events/{}", sport_id, event_id),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicScheduleEventResponse,
            keyless=True,
            operation_id="v2GetPublicScheduleEvent",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def tournament(
        self,
        tournament: str,
        *,
        odds_format: Optional[OddsFormat] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[PublicTournamentResponse]:
        """Get a public tournament schedule.

        Get the allowlisted tournament's fixture schedule and scores without odds,
        markets or entitled live-game-state data. The current allowlist is fifa (FIFA
        World Cup 2026, June 11, July 19 inclusive UTC). The whole response is cached 15
        seconds; score overlay has its own 10-second cache. This is a cached public
        schedule/score route, not a real-time priced data feed. No authentication or
        data-point billing applies. Sport/tournament and book allowlists are fixed;
        requesting a wider scope does not expand them.

        `GET /api/v2/public/tournament/{tournament}` This call needs no API key.

        Args:
            tournament: Allowlisted tournament slug; currently only fifa.
            odds_format: Odds representation for REST prices. Absent or american
                preserves the existing response. Fractional odds are reduced ratio
                strings; decimal and probability retain each source field's
                number/string type. Probability is a 0..1 fraction. Off-board
                placeholders (including 0 and 0.0001), nulls and nonnumeric sentinel
                strings stay unchanged. Numeric values with absolute value below 100 are
                not converted. Default: american.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/public/tournament/{}", tournament),
            query=[
                ("odds_format", q.text(odds_format)),
            ],
            response_type=PublicTournamentResponse,
            keyless=True,
            operation_id="v2GetPublicTournament",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
