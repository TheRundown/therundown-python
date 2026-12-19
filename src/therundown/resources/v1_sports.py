# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Legacy V1 sports, dates and schedules."""

from __future__ import annotations

from typing import AsyncIterator, Iterator, Mapping, Optional, Sequence, Union

from .. import _query as q
from .._pagination import last_item_cursor, paginate, paginate_async
from .._query import DateInput
from .._resource import AsyncResource, SyncResource, path
from .._response import APIResult
from .._types import RequestOptions
from ..models import (
    ConferencesResponse,
    DivisionsResponse,
    ScheduledEvent,
    ScheduleResponse,
    SportDates,
    SportsResponse,
    TeamsResponse,
)
from ..types import (
    DateFormat,
    ScheduleInclude,
    SortOrder,
)

__all__ = ["V1Sports", "AsyncV1Sports"]


class V1Sports(SyncResource):
    """Legacy V1 sports, dates and schedules.

    Reach it as `client.v1.sports`.
    """

    def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportsResponse]:
        """List all sports.

        Lists the sport IDs and names used by the API. Use these IDs in sport-scoped
        paths. No API key is required. This metadata response uses no data points, so it
        has no `X-Datapoints` header. Authenticated requests still follow account and
        request-rate limits.

        `GET /api/v1/sports` This call needs no API key.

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
            "/api/v1/sports",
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

        Lists the caller-local dates with upcoming events for one exact sport, retaining
        the previous local date while any of its events is unfinished. Use these date
        values to choose a dated events request. Canceled events count unless explicitly
        excluded. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header.

        `GET /api/v1/sports/{sportID}/dates`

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
            path("/api/v1/sports/{}/dates", sport_id),
            query=[
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=SportDates,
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

        Lists normalized teams or individual competitors for one exact sport ID, with
        available conference/division metadata. An unknown sport returns an empty teams
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/teams`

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
            path("/api/v1/sports/{}/teams", sport_id),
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

        Lists the divisions defined for one sport. Use the returned division IDs to
        filter event schedules and dated event listings. Unknown sports return an empty
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/divisions`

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
            path("/api/v1/sports/{}/divisions", sport_id),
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

        Lists the conferences defined for one sport. Use the returned conference IDs to
        filter event schedules and dated event listings. Unknown sports return an empty
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/conferences`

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
            path("/api/v1/sports/{}/conferences", sport_id),
            response_type=ConferencesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def schedule(
        self,
        sport_id: int,
        *,
        limit: Optional[int] = None,
        season_year: Optional[int] = None,
        season_type_id: Optional[int] = None,
        from_: Optional[DateInput] = None,
        team_id: Optional[int] = None,
        last_event_uuid: Optional[str] = None,
        sort: Optional[SortOrder] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        include: Optional[Union[ScheduleInclude, Sequence[ScheduleInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ScheduleResponse]:
        """Get event schedule for a sport.

        Lists scheduled event metadata without sportsbook prices. Use it to discover
        event IDs, normalized teams and start times before requesting odds. The
        exclusive `last_event_uuid` cursor pages the schedule in event-UUID order.
        Without a cursor, `from` bounds start times in the selected sort direction; with
        a cursor, the UUID bound replaces that date bound. Authenticate with
        `X-TheRundown-Key` (recommended) or the `key` query parameter.

        `GET /api/v1/sports/{sportID}/schedule`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            limit: Maximum schedule entries per page; defaults to 50. Values above 500
                are clamped to 500; non-numeric or less-than-one values fall back to 50.
            season_year: Optional season year stored on the event (which can differ from
                calendar year). Omit for all season years.
            season_type_id: Optional season type ID from /api/v1/season_types. Omit for
                all season types.
            from_: Inclusive event-start bound in YYYY-MM-DD form when no cursor is
                supplied; defaults to current time. An invalid value falls back to
                current time. Ignored when last_event_uuid is supplied.
            team_id: Optional normalized team ID; keeps events where this is either the
                away or home team.
            last_event_uuid: Exclusive UUID cursor from the last schedule row of the
                previous page. Use the same sort and filters on subsequent pages.
            sort: Schedule order in event-UUID order. Use asc for later events or desc
                for earlier events. Omitted defaults to asc; only desc selects
                descending order.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Adds away_team_detail and
                home_team_detail for normalized teams.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return self._client._request(
            "GET",
            path("/api/v1/sports/{}/schedule", sport_id),
            query=[
                ("limit", q.text(limit)),
                ("season_year", q.text(season_year)),
                ("season_type_id", q.text(season_type_id)),
                ("from", q.date(from_)),
                ("team_id", q.text(team_id)),
                ("last_event_uuid", q.text(last_event_uuid)),
                ("sort", q.text(sort)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("include", q.repeat(include)),
            ],
            response_type=ScheduleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def schedule_all(
        self,
        sport_id: int,
        *,
        limit: Optional[int] = None,
        season_year: Optional[int] = None,
        season_type_id: Optional[int] = None,
        from_: Optional[DateInput] = None,
        team_id: Optional[int] = None,
        last_event_uuid: Optional[str] = None,
        sort: Optional[SortOrder] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        include: Optional[Union[ScheduleInclude, Sequence[ScheduleInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> Iterator[ScheduledEvent]:
        """Iterate over every item that `schedule()` returns, following the cursor from
        page to page.

        Takes the same arguments as `schedule()`. Each page is one request, made when
        the loop reaches it.

        `GET /api/v1/sports/{sportID}/schedule`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            limit: Maximum schedule entries per page; defaults to 50. Values above 500
                are clamped to 500; non-numeric or less-than-one values fall back to 50.
            season_year: Optional season year stored on the event (which can differ from
                calendar year). Omit for all season years.
            season_type_id: Optional season type ID from /api/v1/season_types. Omit for
                all season types.
            from_: Inclusive event-start bound in YYYY-MM-DD form when no cursor is
                supplied; defaults to current time. An invalid value falls back to
                current time. Ignored when last_event_uuid is supplied.
            team_id: Optional normalized team ID; keeps events where this is either the
                away or home team.
            last_event_uuid: Exclusive UUID cursor from the last schedule row of the
                previous page. Use the same sort and filters on subsequent pages.
            sort: Schedule order in event-UUID order. Use asc for later events or desc
                for earlier events. Omitted defaults to asc; only desc selects
                descending order.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Adds away_team_detail and
                home_team_detail for normalized teams.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate(
            lambda cursor: self.schedule(
                sport_id,
                limit=limit,
                season_year=season_year,
                season_type_id=season_type_id,
                from_=from_,
                team_id=team_id,
                last_event_uuid=cursor,
                sort=sort,
                conference_id=conference_id,
                division_id=division_id,
                include=include,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.schedules or [],
            lambda page: last_item_cursor(page.data.schedules, "event_uuid"),
            last_event_uuid,
        )


class AsyncV1Sports(AsyncResource):
    """Legacy V1 sports, dates and schedules.

    Reach it as `client.v1.sports` on an `AsyncTheRundown`.
    """

    async def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[SportsResponse]:
        """List all sports.

        Lists the sport IDs and names used by the API. Use these IDs in sport-scoped
        paths. No API key is required. This metadata response uses no data points, so it
        has no `X-Datapoints` header. Authenticated requests still follow account and
        request-rate limits.

        `GET /api/v1/sports` This call needs no API key.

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
            "/api/v1/sports",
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

        Lists the caller-local dates with upcoming events for one exact sport, retaining
        the previous local date while any of its events is unfinished. Use these date
        values to choose a dated events request. Canceled events count unless explicitly
        excluded. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header.

        `GET /api/v1/sports/{sportID}/dates`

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
            path("/api/v1/sports/{}/dates", sport_id),
            query=[
                ("offset", q.text(offset)),
                ("format", q.text(format)),
                ("exclude_canceled", q.flag_true(exclude_canceled)),
            ],
            response_type=SportDates,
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

        Lists normalized teams or individual competitors for one exact sport ID, with
        available conference/division metadata. An unknown sport returns an empty teams
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/teams`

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
            path("/api/v1/sports/{}/teams", sport_id),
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

        Lists the divisions defined for one sport. Use the returned division IDs to
        filter event schedules and dated event listings. Unknown sports return an empty
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/divisions`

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
            path("/api/v1/sports/{}/divisions", sport_id),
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

        Lists the conferences defined for one sport. Use the returned conference IDs to
        filter event schedules and dated event listings. Unknown sports return an empty
        list. Authenticate with `X-TheRundown-Key` (recommended) or the `key` query
        parameter. Available to API plans within their allowed sportsbooks, periods,
        live-odds access and data-delay settings. This metadata response uses no data
        points, so it has no `X-Datapoints` header. Authenticated requests still follow
        account and request-rate limits.

        `GET /api/v1/sports/{sportID}/conferences`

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
            path("/api/v1/sports/{}/conferences", sport_id),
            response_type=ConferencesResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    async def schedule(
        self,
        sport_id: int,
        *,
        limit: Optional[int] = None,
        season_year: Optional[int] = None,
        season_type_id: Optional[int] = None,
        from_: Optional[DateInput] = None,
        team_id: Optional[int] = None,
        last_event_uuid: Optional[str] = None,
        sort: Optional[SortOrder] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        include: Optional[Union[ScheduleInclude, Sequence[ScheduleInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> APIResult[ScheduleResponse]:
        """Get event schedule for a sport.

        Lists scheduled event metadata without sportsbook prices. Use it to discover
        event IDs, normalized teams and start times before requesting odds. The
        exclusive `last_event_uuid` cursor pages the schedule in event-UUID order.
        Without a cursor, `from` bounds start times in the selected sort direction; with
        a cursor, the UUID bound replaces that date bound. Authenticate with
        `X-TheRundown-Key` (recommended) or the `key` query parameter.

        `GET /api/v1/sports/{sportID}/schedule`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            limit: Maximum schedule entries per page; defaults to 50. Values above 500
                are clamped to 500; non-numeric or less-than-one values fall back to 50.
            season_year: Optional season year stored on the event (which can differ from
                calendar year). Omit for all season years.
            season_type_id: Optional season type ID from /api/v1/season_types. Omit for
                all season types.
            from_: Inclusive event-start bound in YYYY-MM-DD form when no cursor is
                supplied; defaults to current time. An invalid value falls back to
                current time. Ignored when last_event_uuid is supplied.
            team_id: Optional normalized team ID; keeps events where this is either the
                away or home team.
            last_event_uuid: Exclusive UUID cursor from the last schedule row of the
                previous page. Use the same sort and filters on subsequent pages.
            sort: Schedule order in event-UUID order. Use asc for later events or desc
                for earlier events. Omitted defaults to asc; only desc selects
                descending order.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Adds away_team_detail and
                home_team_detail for normalized teams.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An `APIResult`: `data` is the parsed body and `response` has the status,
            headers and usage.
        """
        return await self._client._request(
            "GET",
            path("/api/v1/sports/{}/schedule", sport_id),
            query=[
                ("limit", q.text(limit)),
                ("season_year", q.text(season_year)),
                ("season_type_id", q.text(season_type_id)),
                ("from", q.date(from_)),
                ("team_id", q.text(team_id)),
                ("last_event_uuid", q.text(last_event_uuid)),
                ("sort", q.text(sort)),
                ("conference_id", q.text(conference_id)),
                ("division_id", q.text(division_id)),
                ("include", q.repeat(include)),
            ],
            response_type=ScheduleResponse,
            options=RequestOptions(timeout, max_retries, extra_headers),
        )

    def schedule_all(
        self,
        sport_id: int,
        *,
        limit: Optional[int] = None,
        season_year: Optional[int] = None,
        season_type_id: Optional[int] = None,
        from_: Optional[DateInput] = None,
        team_id: Optional[int] = None,
        last_event_uuid: Optional[str] = None,
        sort: Optional[SortOrder] = None,
        conference_id: Optional[int] = None,
        division_id: Optional[int] = None,
        include: Optional[Union[ScheduleInclude, Sequence[ScheduleInclude]]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncIterator[ScheduledEvent]:
        """Iterate over every item that `schedule()` returns, following the cursor from
        page to page.

        Takes the same arguments as `schedule()`. Each page is one request, made when
        the loop reaches it.

        `GET /api/v1/sports/{sportID}/schedule`

        Args:
            sport_id: Sport ID, such as 2 for NFL, 4 for NBA or 6 for NHL. The sports
                list returns every ID.
            limit: Maximum schedule entries per page; defaults to 50. Values above 500
                are clamped to 500; non-numeric or less-than-one values fall back to 50.
            season_year: Optional season year stored on the event (which can differ from
                calendar year). Omit for all season years.
            season_type_id: Optional season type ID from /api/v1/season_types. Omit for
                all season types.
            from_: Inclusive event-start bound in YYYY-MM-DD form when no cursor is
                supplied; defaults to current time. An invalid value falls back to
                current time. Ignored when last_event_uuid is supplied.
            team_id: Optional normalized team ID; keeps events where this is either the
                away or home team.
            last_event_uuid: Exclusive UUID cursor from the last schedule row of the
                previous page. Use the same sort and filters on subsequent pages.
            sort: Schedule order in event-UUID order. Use asc for later events or desc
                for earlier events. Omitted defaults to asc; only desc selects
                descending order.
            conference_id: Filter events where either normalized team belongs to this
                conference ID. Omit for all conferences.
            division_id: Filter events where either normalized team belongs to this
                division ID. Omit for all divisions.
            include: Optional expansions. Repeat `include` for combinations (for example
                `include=teams&include=all_periods`); comma-separated combinations are
                not parsed by this legacy handler. Adds away_team_detail and
                home_team_detail for normalized teams.
            timeout: Seconds allowed for each attempt of this call.
            max_retries: How many times this call is tried again after a failure.
            extra_headers: Extra request headers for this call.

        Returns:
            An iterator over every item, fetching pages as needed.
        """
        return paginate_async(
            lambda cursor: self.schedule(
                sport_id,
                limit=limit,
                season_year=season_year,
                season_type_id=season_type_id,
                from_=from_,
                team_id=team_id,
                last_event_uuid=cursor,
                sort=sort,
                conference_id=conference_id,
                division_id=division_id,
                include=include,
                timeout=timeout,
                max_retries=max_retries,
                extra_headers=extra_headers,
            ),
            lambda page: page.data.schedules or [],
            lambda page: last_item_cursor(page.data.schedules, "event_uuid"),
            last_event_uuid,
        )
