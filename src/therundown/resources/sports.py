# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Sports, the dates that have events, and each sport's teams, divisions and conferences."""

from __future__ import annotations

from typing import Dict, Mapping, Optional

from .. import _query as q
from .._query import IdList
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    ConferencesResponse,
    DivisionsResponse,
    SportDates,
    SportsResponse,
    TeamsResponse,
)
from ..types import (
    DateFormat,
)

__all__ = ["Sports", "AsyncSports"]


class Sports(SyncResource):
    """Sports, the dates that have events, and each sport's teams, divisions and
    conferences.

    Reach it as `client.sports`.
    """

    def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportsResponse]:
        """List all sports.

        Lists supported sports and league IDs. Use this keyless reference list to select
        sportID values for schedule, odds and statistics requests. No API key is
        required. This reference endpoint consumes zero data points.

        `GET /api/v2/sports` This call needs no API key.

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
            "/api/v2/sports",
            response_type=SportsResponse,
            keyless=True,
            operation_id="v2GetSports",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def dates(
        self,
        sport_id: int,
        *,
        offset: Optional[int] = None,
        format: Optional[DateFormat] = None,
        exclude_canceled: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportDates]:
        """Get available dates for a sport.

        Lists upcoming caller-local event dates for one exact sport, retaining the
        previous local date while an event on it remains unfinished. Use these dates to
        discover the next slate. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/dates`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            offset: UTC offset in minutes for the date boundary. US zone values change
                with daylight saving time (daylight / standard), so use the value in
                effect on the date you request. Eastern `240` / `300`, Central `300` /
                `360`, Mountain `360` / `420`, Pacific `420` / `480`. Without this, the
                API day boundary is midnight UTC. Default: 0.
            format: Date format: `iso8601` returns date strings, `epoch` returns Unix
                timestamps. Default: iso8601.
            exclude_canceled: Set to `true` to leave out events whose status is
                `STATUS_CANCELED` or `STATUS_CANCELLED`, so a day that holds only
                canceled events is not listed. Any other value is ignored. By default
                canceled events count toward the listed dates.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/dates", sport_id),
            query=[
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=SportDates,
            operation_id="v2GetDatesBySportID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def dates_for_sports(
        self,
        *,
        sport_ids: IdList,
        offset: Optional[int] = None,
        format: Optional[DateFormat] = None,
        exclude_canceled: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, SportDates]]:
        """Get available dates for multiple sports.

        Lists available caller-local dates for multiple sport IDs in one request. Each
        sport ID maps to an object containing its dates array; use the returned dates
        before requesting a dated slate. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/dates`

        Args:
            sport_ids: Sport IDs. Whitespace is trimmed, blank entries are ignored and
                duplicates are removed. Omitting the parameter or leaving it empty
                returns HTTP 400.
            offset: UTC offset in minutes for the date boundary. US zone values change
                with daylight saving time (daylight / standard), so use the value in
                effect on the date you request. Eastern `240` / `300`, Central `300` /
                `360`, Mountain `360` / `420`, Pacific `420` / `480`. Without this, the
                API day boundary is midnight UTC. Default: 0.
            format: Date format: `iso8601` returns date strings, `epoch` returns Unix
                timestamps. Default: iso8601.
            exclude_canceled: Set to `true` to leave out events whose status is
                `STATUS_CANCELED` or `STATUS_CANCELLED`, so a day that holds only
                canceled events is not listed. Any other value is ignored. By default
                canceled events count toward the listed dates.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            "/api/v2/sports/dates",
            query=[
                ("sport_ids", q.csv(sport_ids)),
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=Dict[str, SportDates],
            operation_id="v2GetDatesBySportIDs",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def teams(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamsResponse]:
        """Get teams for a sport.

        Lists normalized teams or athletes for a sport, including available conference,
        division and ranking metadata. Unknown sport IDs return an empty teams array.
        Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/{sportID}/teams`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/teams", sport_id),
            response_type=TeamsResponse,
            operation_id="v2GetTeamsBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def divisions(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DivisionsResponse]:
        """Get divisions for a sport.

        Lists divisions used by teams in one sport. Use division IDs and names to group
        schedule or team data. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/divisions`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/divisions", sport_id),
            response_type=DivisionsResponse,
            operation_id="v2GetDivisionsBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def conferences(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConferencesResponse]:
        """Get conferences for a sport.

        Lists conferences used by teams in one sport. Use conference IDs and names to
        organize league coverage. Authenticate server-side using X-TheRundown-Key, or
        the legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/conferences`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v2/sports/{}/conferences", sport_id),
            response_type=ConferencesResponse,
            operation_id="v2GetConferencesBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )


class AsyncSports(AsyncResource):
    """Sports, the dates that have events, and each sport's teams, divisions and
    conferences.

    Reach it as `client.sports` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportsResponse]:
        """List all sports.

        Lists supported sports and league IDs. Use this keyless reference list to select
        sportID values for schedule, odds and statistics requests. No API key is
        required. This reference endpoint consumes zero data points.

        `GET /api/v2/sports` This call needs no API key.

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
            "/api/v2/sports",
            response_type=SportsResponse,
            keyless=True,
            operation_id="v2GetSports",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def dates(
        self,
        sport_id: int,
        *,
        offset: Optional[int] = None,
        format: Optional[DateFormat] = None,
        exclude_canceled: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportDates]:
        """Get available dates for a sport.

        Lists upcoming caller-local event dates for one exact sport, retaining the
        previous local date while an event on it remains unfinished. Use these dates to
        discover the next slate. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/dates`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            offset: UTC offset in minutes for the date boundary. US zone values change
                with daylight saving time (daylight / standard), so use the value in
                effect on the date you request. Eastern `240` / `300`, Central `300` /
                `360`, Mountain `360` / `420`, Pacific `420` / `480`. Without this, the
                API day boundary is midnight UTC. Default: 0.
            format: Date format: `iso8601` returns date strings, `epoch` returns Unix
                timestamps. Default: iso8601.
            exclude_canceled: Set to `true` to leave out events whose status is
                `STATUS_CANCELED` or `STATUS_CANCELLED`, so a day that holds only
                canceled events is not listed. Any other value is ignored. By default
                canceled events count toward the listed dates.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/dates", sport_id),
            query=[
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=SportDates,
            operation_id="v2GetDatesBySportID",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def dates_for_sports(
        self,
        *,
        sport_ids: IdList,
        offset: Optional[int] = None,
        format: Optional[DateFormat] = None,
        exclude_canceled: Optional[bool] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[Dict[str, SportDates]]:
        """Get available dates for multiple sports.

        Lists available caller-local dates for multiple sport IDs in one request. Each
        sport ID maps to an object containing its dates array; use the returned dates
        before requesting a dated slate. Authenticate server-side using
        X-TheRundown-Key, or the legacy key query parameter. Availability,
        bookmaker/period filters, history depth and data delay follow the API key's
        plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/dates`

        Args:
            sport_ids: Sport IDs. Whitespace is trimmed, blank entries are ignored and
                duplicates are removed. Omitting the parameter or leaving it empty
                returns HTTP 400.
            offset: UTC offset in minutes for the date boundary. US zone values change
                with daylight saving time (daylight / standard), so use the value in
                effect on the date you request. Eastern `240` / `300`, Central `300` /
                `360`, Mountain `360` / `420`, Pacific `420` / `480`. Without this, the
                API day boundary is midnight UTC. Default: 0.
            format: Date format: `iso8601` returns date strings, `epoch` returns Unix
                timestamps. Default: iso8601.
            exclude_canceled: Set to `true` to leave out events whose status is
                `STATUS_CANCELED` or `STATUS_CANCELLED`, so a day that holds only
                canceled events is not listed. Any other value is ignored. By default
                canceled events count toward the listed dates.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            "/api/v2/sports/dates",
            query=[
                ("sport_ids", q.csv(sport_ids)),
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=Dict[str, SportDates],
            operation_id="v2GetDatesBySportIDs",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def teams(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[TeamsResponse]:
        """Get teams for a sport.

        Lists normalized teams or athletes for a sport, including available conference,
        division and ranking metadata. Unknown sport IDs return an empty teams array.
        Authenticate server-side using X-TheRundown-Key, or the legacy key query
        parameter. Availability, bookmaker/period filters, history depth and data delay
        follow the API key's plan. This endpoint consumes zero data points.

        `GET /api/v2/sports/{sportID}/teams`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/teams", sport_id),
            response_type=TeamsResponse,
            operation_id="v2GetTeamsBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def divisions(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[DivisionsResponse]:
        """Get divisions for a sport.

        Lists divisions used by teams in one sport. Use division IDs and names to group
        schedule or team data. Authenticate server-side using X-TheRundown-Key, or the
        legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/divisions`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/divisions", sport_id),
            response_type=DivisionsResponse,
            operation_id="v2GetDivisionsBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def conferences(
        self,
        sport_id: int,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ConferencesResponse]:
        """Get conferences for a sport.

        Lists conferences used by teams in one sport. Use conference IDs and names to
        organize league coverage. Authenticate server-side using X-TheRundown-Key, or
        the legacy key query parameter. Availability, bookmaker/period filters, history
        depth and data delay follow the API key's plan. This endpoint consumes zero data
        points.

        `GET /api/v2/sports/{sportID}/conferences`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v2/sports/{}/conferences", sport_id),
            response_type=ConferencesResponse,
            operation_id="v2GetConferencesBySport",
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
