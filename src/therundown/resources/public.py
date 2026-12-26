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

        Returns a small set of odds without an API key. The prices are at least 10
        minutes old. You get DraftKings (`19`), BetMGM (`22`), and FanDuel (`23`), and
        per sport at most 40 events and at most three games in play. Upcoming games
        normally cover today through six days ahead in America/Chicago. These three
        books have not priced sport 45, so its markets arrays are empty. Filters are
        ignored; only `odds_format` works.

        `GET /api/v2/public/odds/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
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

        Returns a schedule without an API key and without odds: games in play, games of
        today and the next six days, and finished games of the past seven days. Days are
        days in the America/Chicago time zone. Coupe de France (sport 45) looks 21 days
        ahead. FBS/Division I filters apply to NCAAF/NCAAB. We build it every five
        minutes, and an answer can be up to 30 minutes old. Filters are ignored. The
        request uses no data points. You can't add other sports or sportsbooks.

        `GET /api/v2/public/schedule/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: This route has no odds, so the format changes nothing. An
                unknown value returns `400`. Default: american.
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

        Returns one event of the public schedule, without an API key. `list` says
        whether it is in `upcoming` or `finals`. A finished game can have
        `opening_markets` and `closing_markets` of the three public sportsbooks for the
        moneyline, spread, and total; they can arrive up to about an hour after the end.
        What a sportsbook didn't offer is left out. An event outside the days of the
        schedule gives `404`. The request uses no data points. You can't add other
        sports or sportsbooks.

        `GET /api/v2/public/schedule/{sportID}/events/{eventID}` This call needs no API
        key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: The `event_id` of a game in the public schedule. Letters, numbers,
                `_`, and `-`, 64 characters at most.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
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

        Returns the games and scores of a tournament, without an API key and without
        odds. The only tournament is `fifa` (FIFA World Cup 2026, June 11 to July 19,
        UTC days). We cache the answer for 15 seconds and the scores for 10 seconds. The
        request uses no data points. You can't add other sports or sportsbooks. In the
        default odds format, every `200` carries an `ETag`. Send it back in
        `If-None-Match`, and an unchanged response returns `304` with no body.

        `GET /api/v2/public/tournament/{tournament}` This call needs no API key.

        Args:
            tournament: The name of the tournament. Only `fifa` is available.
            odds_format: This route has no odds, so the format changes nothing. An
                unknown value returns `400`. Default: american.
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

        Returns a small set of odds without an API key. The prices are at least 10
        minutes old. You get DraftKings (`19`), BetMGM (`22`), and FanDuel (`23`), and
        per sport at most 40 events and at most three games in play. Upcoming games
        normally cover today through six days ahead in America/Chicago. These three
        books have not priced sport 45, so its markets arrays are empty. Filters are
        ignored; only `odds_format` works.

        `GET /api/v2/public/odds/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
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

        Returns a schedule without an API key and without odds: games in play, games of
        today and the next six days, and finished games of the past seven days. Days are
        days in the America/Chicago time zone. Coupe de France (sport 45) looks 21 days
        ahead. FBS/Division I filters apply to NCAAF/NCAAB. We build it every five
        minutes, and an answer can be up to 30 minutes old. Filters are ignored. The
        request uses no data points. You can't add other sports or sportsbooks.

        `GET /api/v2/public/schedule/{sportID}` This call needs no API key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            odds_format: This route has no odds, so the format changes nothing. An
                unknown value returns `400`. Default: american.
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

        Returns one event of the public schedule, without an API key. `list` says
        whether it is in `upcoming` or `finals`. A finished game can have
        `opening_markets` and `closing_markets` of the three public sportsbooks for the
        moneyline, spread, and total; they can arrive up to about an hour after the end.
        What a sportsbook didn't offer is left out. An event outside the days of the
        schedule gives `404`. The request uses no data points. You can't add other
        sports or sportsbooks.

        `GET /api/v2/public/schedule/{sportID}/events/{eventID}` This call needs no API
        key.

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            event_id: The `event_id` of a game in the public schedule. Letters, numbers,
                `_`, and `-`, 64 characters at most.
            odds_format: The format of the odds: `american` (default), `decimal`,
                `fractional` (for example `10/11`), or `probability` (from 0 to 1). An
                empty, repeated, or unknown value returns `400`. See [which fields
                change](https://docs.therundown.io/guides/odds-formats#what-changes).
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

        Returns the games and scores of a tournament, without an API key and without
        odds. The only tournament is `fifa` (FIFA World Cup 2026, June 11 to July 19,
        UTC days). We cache the answer for 15 seconds and the scores for 10 seconds. The
        request uses no data points. You can't add other sports or sportsbooks. In the
        default odds format, every `200` carries an `ETag`. Send it back in
        `If-None-Match`, and an unchanged response returns `304` with no body.

        `GET /api/v2/public/tournament/{tournament}` This call needs no API key.

        Args:
            tournament: The name of the tournament. Only `fifa` is available.
            odds_format: This route has no odds, so the format changes nothing. An
                unknown value returns `400`. Default: american.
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
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
