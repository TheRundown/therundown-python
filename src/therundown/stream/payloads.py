# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""The payloads carried by the WebSocket streams.

As with the REST types, every field is optional and timestamps are strings exactly as the
API sends them.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import Field

from .._models import Model
from ..models import (
    CricketInningsScore,
    LiveGameState,
    PlayerGameStatResponse,
    PlayFootball,
    PlayMlb,
    PlayParticipant,
    TeamGameStatResponse,
    V1Spread,
    V1Total,
)

__all__ = [
    "MarketPriceUpdate",
    "ScoreTransition",
    "ScoreUpdate",
    "PlayUpdate",
    "GameStatsUpdate",
    "StreamUsage",
    "StreamHeartbeat",
    "V1LineUpdate",
]


class MarketPriceUpdate(Model):
    """One price change for one participant, market, line and sportsbook. Sent on the
    markets stream, on the `markets` and `futures` channels, and bridged onto the V1
    stream.
    """

    id: Optional[int] = None
    """Identifier of the price record. It matches the price `id` in REST responses."""

    event_id: Optional[str] = None
    """Canonical V2 event ID."""

    sport_id: Optional[int] = None
    """Sport ID."""

    affiliate_id: Optional[int] = None
    """Sportsbook ID."""

    market_id: Optional[int] = None
    """Market ID. A live price carries its in-play market ID (for example 41, 42 or 43),
    not the pre-game ID it was requested with.
    """

    period_id: Optional[int] = None
    """Period ID of the market."""

    market_participant_id: Optional[int] = None
    """Identifier of this sportsbook's participant row for the market."""

    normalized_market_participant_id: Optional[int] = None
    """Canonical participant ID. It matches the participant `id` in REST responses."""

    normalized_market_participant_type: Optional[int] = None
    """Canonical participant type: 1 team, 2 player, 3 result such as over or under."""

    line: Optional[str] = None
    """Line value such as "-4.5" or "247.5", or a team or selection name on moneylines and
    futures.
    """

    price: Optional[str] = None
    """Current American odds, such as "-102" or "+220"."""

    previous_price: Optional[str] = None
    """American odds before this update. Left out on a newly opened price."""

    price_delta: Optional[float] = None
    """Change from `previous_price`. Left out when the price is new or unchanged."""

    is_main_line: Optional[bool] = None
    """Whether this is the sportsbook's main line for the market, participant and period.
    """

    updated_at: Optional[str] = None
    """When the price changed, in UTC."""

    closed_at: Optional[str] = None
    """When the price closed, in UTC. Present on a closed price and left out while it is
    open.
    """

    source_id: Optional[str] = None
    """The sportsbook's own identifier for the selection, when available."""

    liquidity_usd: Optional[float] = None
    """Size available or maximum stake in US dollars, on sportsbooks that report it."""


class ScoreTransition(Model):
    """Marks a change of game state that this update reports, such as the start of a
    period. Left out of ordinary updates.
    """

    type: Optional[str] = None
    """What changed, such as `period_start`, `period_end`, `halftime` or `clock_start`. New
    values can be added.
    """

    period: Optional[int] = None
    """The period the change applies to, when there is one."""


class ScoreUpdate(Model):
    """A score, clock or status change for one event. The `live` channel and the V1 stream
    add `live_game_state`; the `scores` channel leaves it out.
    """

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    event_status: Optional[str] = None
    """Event status. Common values: STATUS_SCHEDULED, STATUS_IN_PROGRESS, STATUS_FINAL,
    STATUS_POSTPONED, STATUS_CANCELED, STATUS_SUSPENDED, STATUS_DELAYED,
    STATUS_RAIN_DELAY, STATUS_HALFTIME, STATUS_END_PERIOD, STATUS_END_OF_REGULATION,
    STATUS_OVERTIME, STATUS_FIRST_HALF, STATUS_SECOND_HALF.
    """

    team_id_away: Optional[int] = None
    """Away team ID. Omitted when zero."""

    team_id_home: Optional[int] = None
    """Home team ID. Omitted when zero."""

    score_away: Optional[int] = None
    """Current away-side score."""

    score_home: Optional[int] = None
    """Current home-side score."""

    winner_away: Optional[int] = None
    """Whether the away side is recorded as the winner."""

    winner_home: Optional[int] = None
    """Whether the home side is recorded as the winner."""

    score_away_by_period: Optional[List[int]] = None
    """Away team's per-period scores, not running totals; index `0` is the first period.
    Overtime periods are appended. Read this array by its own length. Its sum is not
    guaranteed to equal `score_away`; verify before using it.
    """

    score_home_by_period: Optional[List[int]] = None
    """Home team's per-period scores, not running totals; index `0` is the first period.
    Overtime periods are appended. Read this array by its own length. Its sum is not
    guaranteed to equal `score_home`; verify before using it.
    """

    venue_name: Optional[str] = None
    """Arena or stadium name. May be an empty string when unavailable."""

    venue_location: Optional[str] = None
    """City and state. May be an empty string when unavailable."""

    game_clock: Optional[int] = None
    """Game-clock value supplied for the current event state."""

    display_clock: Optional[str] = None
    """Formatted clock text for the current game state."""

    is_clock_running: Optional[bool] = None
    """Clock-running flag when supplied. Omitted when unavailable."""

    game_period: Optional[int] = None
    """Current quarter, half, inning or period."""

    broadcast: Optional[str] = None
    """Listed broadcaster or broadcast information, when available."""

    event_status_detail: Optional[str] = None
    """Human-readable event status detail."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    cricket_score_home_by_period: Optional[List[CricketInningsScore]] = None
    """Home side's score for each innings. Cricket only; `null` until the home side has
    batted.
    """

    cricket_score_away_by_period: Optional[List[CricketInningsScore]] = None
    """Away side's score for each innings. Cricket only; `null` until the away side has
    batted.
    """

    cricket_runs_home: Optional[int] = None
    """Runs scored by the home side. Cricket only; omitted when zero."""

    cricket_runs_away: Optional[int] = None
    """Runs scored by the away side. Cricket only; omitted when zero."""

    cricket_wickets_home: Optional[int] = None
    """Wickets lost by the home side. Cricket only; omitted when zero."""

    cricket_wickets_away: Optional[int] = None
    """Wickets lost by the away side. Cricket only; omitted when zero."""

    cricket_overs_home: Optional[float] = None
    """Overs faced by the home side, such as 8.3 for eight overs and three balls. Cricket
    only; omitted when zero.
    """

    cricket_overs_away: Optional[float] = None
    """Overs faced by the away side, such as 8.3 for eight overs and three balls. Cricket
    only; omitted when zero.
    """

    sport_id: Optional[int] = None
    """Sport ID."""

    live_game_state: Optional[LiveGameState] = None

    transition: Optional[ScoreTransition] = None
    """Marks a change of game state that this update reports, such as the start of a
    period. Left out of ordinary updates.
    """


class PlayUpdate(Model):
    """One play of an event. A play you already received can arrive again with the same
    `play_id` and `sequence`: `revised` marks a correction and `retracted` marks a
    withdrawal.
    """

    play_id: Optional[int] = None
    """Identifier of the play within the event."""

    sequence: Optional[int] = None
    """Position of the play in the timeline. Use with `before_sequence` to page backwards
    or `after_sequence` to fetch newer plays. Key stored plays by `play_id`, because a
    confirmed basket or goal can move to a higher `sequence`. A football play keeps its
    `sequence` when it is confirmed.
    """

    team_id: Optional[int] = None
    """Team the play belongs to. Omitted on plays without a team, such as the end of a
    period.
    """

    period: Optional[int] = None
    """Quarter, half, inning, set, round or period of the play. Omitted on plays outside a
    period.
    """

    half_indicator: Optional[str] = None
    """Baseball half-inning indicator, such as top or bottom."""

    type: Optional[str] = None
    """Play type slug from the source feed (e.g. `pitch` or `play_result` for MLB,
    `jump_shot` or `defensive_rebound` for NBA, `shot` or `face_off` for NHL, `rush` or
    `pass_reception` for NFL).
    """

    result: Optional[str] = None
    """Outcome of the play, where it has one, such as `saved` for a soccer shot."""

    description: Optional[str] = None
    """Human-readable explanation of the play."""

    scoring_play: Optional[bool] = None
    """Whether this play scored."""

    score_value: Optional[int] = None
    """Points/runs/goals credited by this play."""

    score_away_after: Optional[int] = None
    """Away score after this play. Omitted on provisional college football plays. On a
    provisional NFL play it is the game score when the play arrived, so a touchdown can
    show 6 points before the extra point is added.
    """

    score_home_after: Optional[int] = None
    """Home score after this play. Omitted on provisional college football plays. On a
    provisional NFL play it is the game score when the play arrived, so a touchdown can
    show 6 points before the extra point is added.
    """

    display_clock: Optional[str] = None
    """Clock at the moment of the play. Football and basketball send the time left in the
    period, hockey the time played, soccer the match minute. Baseball omits it.
    """

    occurred_at: Optional[str] = None
    """Timestamp at which this play occurred, in UTC."""

    participants: Optional[List[PlayParticipant]] = None
    """Players involved in the play. Omitted when the play names no player."""

    mlb: Optional[PlayMlb] = None
    """Baseball-only play details."""

    football: Optional[PlayFootball] = None
    """NFL/NCAAF-only play details."""

    provisional: Optional[bool] = None
    """`true` while a play waits for confirmation. In football that is most runs, passes,
    kickoffs and punts. In basketball, hockey and soccer it is a basket or a goal. The
    confirmed play keeps its `play_id` and omits this field, but a basketball, hockey or
    soccer play can move to a higher `sequence`. Update by `play_id` rather than append
    a second copy.
    """

    event_id: Optional[str] = None
    """Canonical V2 event ID."""

    sport_id: Optional[int] = None
    """Sport ID."""

    sport: Optional[str] = None
    """Sport slug, such as `nba` or `nhl`."""

    revised: Optional[bool] = None
    """True when this replaces a play that was sent before."""

    retracted: Optional[bool] = None
    """True when a play that was sent before has been withdrawn."""


class GameStatsUpdate(Model):
    """Box-score statistics that changed for one event. Each frame carries the changed
    rows, never the full box score: update each row by its owner and `stat_id`. A frame
    with no rows and `complete` true marks the box score final. A frame with no rows and
    no `complete` asks you to fetch the box score again over REST.
    """

    event_id: Optional[str] = None
    """Canonical V2 event ID."""

    sport_id: Optional[int] = None
    """Sport ID."""

    sport: Optional[str] = None
    """Sport slug, such as `nba` or `nhl`."""

    complete: Optional[bool] = None
    """Whether the box score for the event is final."""

    updated_at: Optional[Union[int, float, str]] = None
    """When the statistics changed: usually a UTC timestamp string, and Unix seconds on a
    frame that asks for a refetch.
    """

    team_stats: Optional[List[TeamGameStatResponse]] = None
    """Teams whose statistics changed. Left out when none did."""

    player_stats: Optional[List[PlayerGameStatResponse]] = None
    """Players whose statistics changed. Left out when none did."""


class StreamUsage(Model):
    """Data point usage for the key, sent in-band on a stream. The numbers match the
    `X-Datapoints-*` response headers of the REST API.
    """

    used: Optional[int] = None
    """Data points used in the current window."""

    remaining: Optional[int] = None
    """Data points left in the current window. Left out on unlimited plans."""

    limit: Optional[int] = None
    """Data points included in the current window. Left out on unlimited plans."""

    period: Optional[str] = None
    """The window: `daily`, `weekly` or `monthly`."""

    reset: Optional[str] = None
    """When the current window resets, in UTC."""

    monthly_used: Optional[int] = None
    """Data points used this calendar month, on plans with a daily window and a monthly
    limit.
    """

    monthly_remaining: Optional[int] = None
    """Data points left this calendar month, on plans with a daily window and a monthly
    limit.
    """

    monthly_limit: Optional[int] = None
    """The monthly limit, on plans with a daily window and a monthly limit."""

    monthly_reset: Optional[str] = None
    """When the monthly limit resets, in UTC."""

    connection_datapoints: Optional[int] = None
    """Data points billed on this connection so far."""


class StreamHeartbeat(Model):
    """The keep-alive the server sends every 15 seconds."""

    now: Optional[str] = None
    """The server's time, in UTC."""


class V1LineUpdate(Model):
    """A legacy V1 line change. The frame's `meta.type` names the line family, such as
    `moneyline`, `spread_live` or `total_first_half_live`, and decides which price
    fields are present: `moneyline_*`, `point_spread_*` or `total_*`.
    """

    line_id: Optional[int] = None
    """Line identifier, as used by the V1 line routes."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

    moneyline_away: Optional[Union[int, float, str]] = None
    """The away team's price. `0.0001` means that it is closed."""

    moneyline_away_delta: Optional[float] = None
    """Signed change in away-side moneyline odds from the preceding stored update."""

    moneyline_home: Optional[Union[int, float, str]] = None
    """The home team's price. `0.0001` means that it is closed."""

    moneyline_home_delta: Optional[float] = None
    """Signed change in home-side moneyline odds from the preceding stored update."""

    moneyline_draw: Optional[Union[int, float, str]] = None
    """Draw moneyline (soccer, UFC)."""

    moneyline_draw_delta: Optional[float] = None
    """Signed change in draw moneyline odds where that outcome is offered from the
    preceding stored update.
    """

    date_updated: Optional[str] = None
    """Timestamp of this recorded odds update, in UTC."""

    format: Optional[str] = None
    """Odds-format name used for this V1 price record."""

    event_date: Optional[str] = None
    """Scheduled event start time, when populated."""

    period_id: Optional[int] = None
    """Period identifier for this history row, when populated."""

    period_description: Optional[str] = None
    """Human-readable period description, when populated."""

    point_spread_away: Optional[float] = None
    """Away-side spread handicap."""

    point_spread_away_delta: Optional[float] = None
    """Signed change in away-side spread handicap from the preceding stored update."""

    point_spread_home: Optional[float] = None
    """Home-side spread handicap."""

    point_spread_home_delta: Optional[float] = None
    """Signed change in home-side spread handicap from the preceding stored update."""

    point_spread_away_money: Optional[Union[int, float, str]] = None
    """The price of the away team's spread. `0.0001` means that it is closed, even if the
    spread still shows a number.
    """

    point_spread_away_money_delta: Optional[float] = None
    """Signed change in odds offered on the away-side spread from the preceding stored
    update.
    """

    point_spread_home_money: Optional[Union[int, float, str]] = None
    """The price of the home team's spread. `0.0001` means that it is closed, even if the
    spread still shows a number.
    """

    point_spread_home_money_delta: Optional[float] = None
    """Signed change in odds offered on the home-side spread from the preceding stored
    update.
    """

    extended_spreads: Optional[List[V1Spread]] = None
    """Alternate spread quotes associated with this update, when supplied."""

    extended_spreads_fingerprint: Optional[str] = None
    """Fingerprint of the serialized alternate-line set; null when no fingerprint is
    stored.
    """

    total_over: Optional[float] = None
    """Over-side total threshold."""

    total_over_delta: Optional[float] = None
    """Signed change in over-side total threshold from the preceding stored update."""

    total_under: Optional[float] = None
    """Under-side total threshold."""

    total_under_delta: Optional[float] = None
    """Signed change in under-side total threshold from the preceding stored update."""

    total_over_money: Optional[Union[int, float, str]] = None
    """The price of the over. `0.0001` means that it is closed, even if the total still
    shows a number.
    """

    total_over_money_delta: Optional[float] = None
    """Signed change in odds offered on the over side from the preceding stored update.
    """

    total_under_money: Optional[Union[int, float, str]] = None
    """The price of the under. `0.0001` means that it is closed, even if the total still
    shows a number.
    """

    total_under_money_delta: Optional[float] = None
    """Signed change in odds offered on the under side from the preceding stored update.
    """

    extended_totals: Optional[List[V1Total]] = None
    """Alternate total quotes associated with this update, when supplied."""

    extended_totals_fingerprint: Optional[str] = None
    """Fingerprint of the serialized alternate-line set; null when no fingerprint is
    stored.
    """

    team_id: Optional[int] = None
    """Team identifier whose scoring total this row prices."""

    rotation_number_away: Optional[int] = None
    """Rotation number of the away side."""

    rotation_number_home: Optional[int] = None
    """Rotation number of the home side."""
