# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""Every resource of the API, for the sync and the async client."""

from __future__ import annotations

from typing import Any

from .events import AsyncEvents, Events
from .futures import AsyncFutures, Futures
from .markets import AsyncMarkets, Markets
from .odds import AsyncOdds, Odds
from .players import AsyncPlayers, Players
from .promotions import AsyncPromotions, Promotions
from .public import AsyncPublic, Public
from .reference import AsyncReference, Reference
from .sports import AsyncSports, Sports
from .stats import AsyncStats, Stats
from .teams import AsyncTeams, Teams
from .v1_events import AsyncV1Events, V1Events
from .v1_lines import AsyncV1Lines, V1Lines
from .v1_reference import AsyncV1Reference, V1Reference
from .v1_sports import AsyncV1Sports, V1Sports

__all__ = [
    "Sports",
    "AsyncSports",
    "Events",
    "AsyncEvents",
    "Markets",
    "AsyncMarkets",
    "Odds",
    "AsyncOdds",
    "Futures",
    "AsyncFutures",
    "Promotions",
    "AsyncPromotions",
    "Teams",
    "AsyncTeams",
    "Players",
    "AsyncPlayers",
    "Stats",
    "AsyncStats",
    "Reference",
    "AsyncReference",
    "Public",
    "AsyncPublic",
    "V1Sports",
    "AsyncV1Sports",
    "V1Events",
    "AsyncV1Events",
    "V1Lines",
    "AsyncV1Lines",
    "V1Reference",
    "AsyncV1Reference",
    "V1",
    "AsyncV1",
    "Resources",
    "AsyncResources",
]


class V1:
    """The legacy V1 API, which returns line-based odds. New integrations should use the V2
    resources on the client itself.
    """

    sports: V1Sports
    """Legacy V1 sports, dates and schedules."""
    events: V1Events
    """Legacy V1 events with line-based odds, and V1 deltas."""
    lines: V1Lines
    """Legacy V1 line history and best lines."""
    reference: V1Reference
    """Legacy V1 reference data."""

    def __init__(self, client: Any) -> None:
        self.sports = V1Sports(client)
        self.events = V1Events(client)
        self.lines = V1Lines(client)
        self.reference = V1Reference(client)


class Resources:
    """Every resource of the API. The client extends this class."""

    sports: Sports
    """Sports, the dates that have events, and each sport's teams, divisions and
    conferences.
    """
    events: Events
    """Events with their markets and prices, opening and closing lines, play-by-play and
    event deltas.
    """
    markets: Markets
    """Market definitions, the markets available for a date or an event, price history and
    market deltas.
    """
    odds: Odds
    """Derived odds views: best price, consensus, dislocations, steamers, outliers, sample
    showcase and same-book parlay prices.
    """
    futures: Futures
    """Futures and outright competitions such as championship and tournament winners."""
    promotions: Promotions
    """Sportsbook promotions such as boosts."""
    teams: Teams
    """A team, its players and its season statistics."""
    players: Players
    """Players."""
    stats: Stats
    """Statistic definitions and box-score statistics for an event."""
    reference: Reference
    """Reference data: sportsbooks and season types."""
    public: Public
    """Keyless, delayed odds and schedules. These calls need no API key."""
    v1: V1
    """The legacy V1 API."""

    def _init_resources(self) -> None:
        self.sports = Sports(self)
        self.events = Events(self)
        self.markets = Markets(self)
        self.odds = Odds(self)
        self.futures = Futures(self)
        self.promotions = Promotions(self)
        self.teams = Teams(self)
        self.players = Players(self)
        self.stats = Stats(self)
        self.reference = Reference(self)
        self.public = Public(self)
        self.v1 = V1(self)


class AsyncV1:
    """The legacy V1 API, which returns line-based odds. New integrations should use the V2
    resources on the client itself.
    """

    sports: AsyncV1Sports
    """Legacy V1 sports, dates and schedules."""
    events: AsyncV1Events
    """Legacy V1 events with line-based odds, and V1 deltas."""
    lines: AsyncV1Lines
    """Legacy V1 line history and best lines."""
    reference: AsyncV1Reference
    """Legacy V1 reference data."""

    def __init__(self, client: Any) -> None:
        self.sports = AsyncV1Sports(client)
        self.events = AsyncV1Events(client)
        self.lines = AsyncV1Lines(client)
        self.reference = AsyncV1Reference(client)


class AsyncResources:
    """Every resource of the API. The async client extends this class."""

    sports: AsyncSports
    """Sports, the dates that have events, and each sport's teams, divisions and
    conferences.
    """
    events: AsyncEvents
    """Events with their markets and prices, opening and closing lines, play-by-play and
    event deltas.
    """
    markets: AsyncMarkets
    """Market definitions, the markets available for a date or an event, price history and
    market deltas.
    """
    odds: AsyncOdds
    """Derived odds views: best price, consensus, dislocations, steamers, outliers, sample
    showcase and same-book parlay prices.
    """
    futures: AsyncFutures
    """Futures and outright competitions such as championship and tournament winners."""
    promotions: AsyncPromotions
    """Sportsbook promotions such as boosts."""
    teams: AsyncTeams
    """A team, its players and its season statistics."""
    players: AsyncPlayers
    """Players."""
    stats: AsyncStats
    """Statistic definitions and box-score statistics for an event."""
    reference: AsyncReference
    """Reference data: sportsbooks and season types."""
    public: AsyncPublic
    """Keyless, delayed odds and schedules. These calls need no API key."""
    v1: AsyncV1
    """The legacy V1 API."""

    def _init_resources(self) -> None:
        self.sports = AsyncSports(self)
        self.events = AsyncEvents(self)
        self.markets = AsyncMarkets(self)
        self.odds = AsyncOdds(self)
        self.futures = AsyncFutures(self)
        self.promotions = AsyncPromotions(self)
        self.teams = AsyncTeams(self)
        self.players = AsyncPlayers(self)
        self.stats = AsyncStats(self)
        self.reference = AsyncReference(self)
        self.public = AsyncPublic(self)
        self.v1 = AsyncV1(self)
