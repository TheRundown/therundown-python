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

        Lists the sports and leagues with their IDs. Use these IDs as `sportID` in
        requests for schedules, odds, and statistics. You don't need an API key, and the
        request uses no data points.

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

        Lists the coming days with games for one sport, and the day before while one of
        its games isn't finished. Days are UTC days unless you send `offset`. A day in
        the list can still have no prices at a sportsbook. Call the API from your
        server, with your key in the `X-TheRundown-Key` header. The older `key` query
        parameter works too. This request uses no data points.

        `GET /api/v2/sports/{sportID}/dates`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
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

        Lists the days with games for several sports in one request. `offset` sets your
        time zone. Each sport ID has its own `dates` array, so you can ask for events
        only on days with games. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

        `GET /api/v2/sports/dates`

        Args:
            sport_ids: Sport IDs. Required: without it, the answer is `400`.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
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

        Lists the teams or athletes of a sport, with conference, division, and ranking
        where we have them. An unknown sport ID gives an empty `teams` array. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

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
        schedule or team data. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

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
        organize league coverage. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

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

        Lists the sports and leagues with their IDs. Use these IDs as `sportID` in
        requests for schedules, odds, and statistics. You don't need an API key, and the
        request uses no data points.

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

        Lists the coming days with games for one sport, and the day before while one of
        its games isn't finished. Days are UTC days unless you send `offset`. A day in
        the list can still have no prices at a sportsbook. Call the API from your
        server, with your key in the `X-TheRundown-Key` header. The older `key` query
        parameter works too. This request uses no data points.

        `GET /api/v2/sports/{sportID}/dates`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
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

        Lists the days with games for several sports in one request. `offset` sets your
        time zone. Each sport ID has its own `dates` array, so you can ask for events
        only on days with games. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

        `GET /api/v2/sports/dates`

        Args:
            sport_ids: Sport IDs. Required: without it, the answer is `400`.
            offset: Minutes behind UTC for the date boundary. Positive in the United
                States, negative for time zones ahead of UTC. US zone values change with
                daylight saving time (daylight / standard), so use the value in effect
                on the date you request. Eastern `240` / `300`, Central `300` / `360`,
                Mountain `360` / `420`, Pacific `420` / `480`. Without this, the API day
                boundary is midnight UTC. Default: 0.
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

        Lists the teams or athletes of a sport, with conference, division, and ranking
        where we have them. An unknown sport ID gives an empty `teams` array. Call the
        API from your server, with your key in the `X-TheRundown-Key` header. The older
        `key` query parameter works too. This request uses no data points.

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
        schedule or team data. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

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
        organize league coverage. Call the API from your server, with your key in the
        `X-TheRundown-Key` header. The older `key` query parameter works too. This
        request uses no data points.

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
            options=RequestOptions(timeout, max_retries, extra_headers),
        )
