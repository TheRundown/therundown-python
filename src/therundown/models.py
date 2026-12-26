# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""The response types of TheRundown API.

Every field is optional and defaults to `None`, because the API leaves out fields that
have no value. A price is `int`, `float` or `str`: the `odds_format` parameter decides
which. Timestamps are strings exactly as the API sends them. Fields this version does not
know are kept and can be read as attributes or through `model_extra`.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import Field

from ._models import Model

__all__ = [
    "Sport",
    "SportsResponse",
    "SportDates",
    "Conference",
    "Division",
    "Team",
    "TeamsResponse",
    "DivisionsResponse",
    "ConferencesResponse",
    "EventsSnapshotMeta",
    "CricketInningsScore",
    "Score",
    "TeamNormalized",
    "Schedule",
    "Pitcher",
    "MarketLinePriceResponse",
    "MarketLinesResponse",
    "MarketParticipantResponse",
    "MarketResponse",
    "PlayParticipant",
    "LastPlayRef",
    "PlayPlayerSummary",
    "LiveGameStateMlb",
    "LiveGameStateFootball",
    "LiveGameStateBasketball",
    "LiveGameStateHockey",
    "LiveGameStateSoccer",
    "LiveGameStateTennis",
    "LiveGameState",
    "Event",
    "EventsResponse",
    "BestAffiliateInfo",
    "BestMoneyline",
    "BestSpread",
    "BestTotal",
    "BestLinePeriod",
    "BestLineResponse",
    "PlayMlb",
    "PlayFootball",
    "Play",
    "PlaysResponse",
    "DeltaMeta",
    "EventDeltaMeta",
    "EventDelta",
    "DeltasResponse",
    "MarketDefinition",
    "AvailableMarket",
    "EventMarket",
    "MarketHistoryMeta",
    "MarketLinePriceHistory",
    "MarketHistoryResponse",
    "OpeningPricesMeta",
    "OpeningPricesPrice",
    "OpeningPricesLine",
    "OpeningPricesMarket",
    "OpeningPricesResponse",
    "ChartMeta",
    "ChartSeriesPoint",
    "ChartSeries",
    "ChartResponse",
    "MarketParticipant",
    "MarketParticipantsResponse",
    "MarketDeltaMeta",
    "MarketDeltaEntry",
    "MarketDeltaResponse",
    "OddsDiscoveryMeta",
    "OddsPrice",
    "BestPriceResponse",
    "BestPricesRow",
    "BestPricesResponse",
    "ConsensusSide",
    "ConsensusContribution",
    "ConsensusExcludedBook",
    "ConsensusExchange",
    "ConsensusMarket",
    "ConsensusResponse",
    "BulkConsensusResponse",
    "DislocationRow",
    "DislocationsResponse",
    "OddsSampleUpgradeOption",
    "OddsSampleResponse",
    "SteamerResponse",
    "OutlierPrice",
    "OutlierResponse",
    "ParlayBookPick",
    "ParlayBookResponse",
    "ParlayLegRequest",
    "ParlayBookRequest",
    "FuturesMeta",
    "FuturesSettlement",
    "FuturesSchedule",
    "FuturesEvent",
    "FuturesEventsResponse",
    "FuturesProgressPhase",
    "FuturesProgress",
    "FuturesLeaderEntry",
    "FuturesLeaderStat",
    "FuturesEventDetail",
    "FuturesEventDetailResponse",
    "Promotion",
    "PromotionsResponse",
    "PlayerNormalized",
    "PlayersResponse",
    "StatDefinition",
    "TeamStats",
    "PlayerStats",
    "PlayerStatResponse",
    "StatsSampleEvent",
    "StatsMeta",
    "TeamGameStats",
    "TeamGameStatResponse",
    "PlayerGameStats",
    "PlayerGameStatResponse",
    "StatsSampleResponse",
    "AffiliateSportStatus",
    "Region",
    "Affiliate",
    "AffiliatesResponse",
    "SeasonTypeSport",
    "SeasonTypesResponse",
    "PublicOddsBook",
    "PublicOddsMeta",
    "PublicOddsOpeningMarketPrice",
    "PublicOddsOpeningMarketLine",
    "PublicOddsOpeningMarketParticipant",
    "PublicOddsOpeningMarket",
    "PublicOddsMarketPrice",
    "PublicOddsMarketLine",
    "PublicOddsMarketParticipant",
    "PublicOddsMarket",
    "PublicOddsEvent",
    "PublicOddsResponse",
    "PublicScheduleMeta",
    "PublicScheduleUpcomingEvent",
    "PublicScheduleFinalEvent",
    "PublicScheduleResponse",
    "PublicScheduleEventMeta",
    "PublicScheduleEventPrice",
    "PublicScheduleEventLine",
    "PublicScheduleEventParticipant",
    "PublicScheduleEventClosingMarket",
    "PublicScheduleEventOpeningMarket",
    "PublicScheduleEventDetail",
    "PublicScheduleEventResponse",
    "PublicTournamentEvent",
    "PublicTournamentResponse",
    "ScheduledEvent",
    "ScheduleResponse",
    "V1EventTeam",
    "V1Moneyline",
    "V1Spread",
    "V1Total",
    "V1LineTeam",
    "V1Line",
    "V1LinePeriods",
    "V1Event",
    "V1EventsResponse",
    "V1MoneylineHistoryPeriods",
    "V1LineHistoryMeta",
    "MoneylineHistoryResponse",
    "V1SpreadHistoryPeriods",
    "SpreadHistoryResponse",
    "V1TotalHistoryPeriods",
    "TotalHistoryResponse",
    "V1TeamTotal",
    "V1TeamTotalHistoryPeriods",
    "TeamTotalHistoryResponse",
]


class Sport(Model):
    """Sport or competition directory entry."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    sport_name: Optional[str] = None
    """Display name of the sport or competition."""


class SportsResponse(Model):
    """Directory response containing available sports."""

    sports: Optional[List[Sport]] = None
    """Sports available in the directory."""


class SportDates(Model):
    """The dates on which one sport has events."""

    dates: Optional[List[Union[int, str]]] = None
    """One entry per day with events, the earliest first. `offset` sets your time zone. The
    list has today and later days, and the day before while one of its events isn't
    finished.
    """


class Conference(Model):
    """Conference directory entry."""

    conference_id: Optional[int] = None
    """Conference identifier within the sport."""

    division_id: Optional[int] = None
    """Division the conference belongs to, when set (for example `1`, FBS, in NCAA
    Football). Omitted otherwise.
    """

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    name: Optional[str] = None
    """Conference display name."""


class Division(Model):
    """Division directory entry."""

    division_id: Optional[int] = None
    """Division identifier within the sport."""

    conference_id: Optional[int] = None
    """Conference identifier within the sport."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    name: Optional[str] = None
    """Division display name."""


class Team(Model):
    """Team or individual-competitor profile."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    name: Optional[str] = None
    """Team or competitor display name."""

    mascot: Optional[str] = None
    """Team nickname or mascot."""

    abbreviation: Optional[str] = None
    """Short display abbreviation for this team or statistical category."""

    ranking: Optional[int] = None
    """Published team ranking; zero or 99 can indicate unranked data."""

    record: Optional[str] = None
    """Formatted team win/loss record, when available."""

    conference: Optional[Conference] = None
    """Conference information for this team, when available."""

    division: Optional[Division] = None
    """Division information for this team, when available."""

    country_code: Optional[str] = None
    """Optional lowercase three-letter nationality code for an athlete represented as a
    team (for example usa). Omitted when unavailable; ordinary team-sport teams are
    unaffected.
    """


class TeamsResponse(Model):
    """Team directory response."""

    teams: Optional[List[Team]] = None
    """Teams or individual competitors associated with the event or line."""


class DivisionsResponse(Model):
    """Division directory response."""

    divisions: Optional[List[Division]] = None
    """Divisions associated with the requested sport."""


class ConferencesResponse(Model):
    """Conference directory response."""

    conferences: Optional[List[Conference]] = None
    """Conferences associated with the requested sport."""


class EventsSnapshotMeta(Model):
    """Metadata attached to an event snapshot."""

    delta_last_id: Optional[Union[int, str]] = None
    """Continuation cursor identifying the last delta included; persist it for the next
    delta request.
    """

    affiliate_visibility_token: Optional[str] = None
    """Stands for the set of sportsbooks that were available when this response was built.
    Send it as `affiliate_visibility_token` with every request for changes. When it is
    out of date, you get `409`: load your data again.
    """


class CricketInningsScore(Model):
    """One side's score in one innings of a cricket match."""

    inning: Optional[int] = None
    """Innings of the match, starting at 1: the side that batted first has `1`, the other
    side `2`.
    """

    runs: Optional[int] = None
    """Runs scored in the innings."""

    wickets: Optional[int] = None
    """Wickets lost in the innings."""

    overs: Optional[float] = None
    """Overs faced in the innings, such as 8.3 for eight overs and three balls."""


class Score(Model):
    """Event score, status and clock information."""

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


class TeamNormalized(Model):
    """A team or competitor. Its ID is the same for every sportsbook."""

    conference_id: Optional[int] = None
    """Conference ID for the team, when it belongs to one. Omitted otherwise."""

    division_id: Optional[int] = None
    """Division ID for the team, when it belongs to one. Omitted otherwise."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    name: Optional[str] = None
    """Team or competitor display name."""

    mascot: Optional[str] = None
    """Team nickname or mascot."""

    abbreviation: Optional[str] = None
    """Short display abbreviation for this team or statistical category."""

    record: Optional[str] = None
    """Formatted team win/loss record, when available."""

    is_home: Optional[bool] = None
    """Whether this team occupies the home side of the event."""

    is_away: Optional[bool] = None
    """Whether this team occupies the away side of the event."""

    ranking: Optional[int] = None
    """Published team ranking; zero or 99 can indicate unranked data."""

    conference: Optional[Conference] = None
    """Conference information for this team, when available."""

    division: Optional[Division] = None
    """Division information for this team, when available."""

    country_code: Optional[str] = None
    """Optional lowercase three-letter nationality code for an athlete represented as a
    team (for example usa). Omitted when unavailable; ordinary team-sport teams are
    unaffected.
    """


class Schedule(Model):
    """Season, competition, week and attendance metadata for an event."""

    season_type: Optional[str] = None
    """Season-phase name, such as preseason, regular season or postseason."""

    season_year: Optional[int] = None
    """Year identifying the season, which can span two calendar years."""

    conference_competition: Optional[bool] = None
    """Whether the event is classified as a conference competition."""

    conference_name: Optional[str] = None
    """Display name of the conference associated with the event."""

    league_name: Optional[str] = None
    """Display name of the league or competition."""

    event_name: Optional[str] = None
    """Display title of the event."""

    attendance: Optional[str] = None
    """Reported event attendance, when available."""

    event_headline: Optional[str] = None
    """Short event headline, when available."""

    game_number: Optional[int] = None
    """Game number for a true MLB doubleheader. Omitted for ordinary and standalone makeup
    games.
    """

    game_type: Optional[str] = None
    """Structured MLB doubleheader or makeup classification. Omitted for ordinary games.
    Known values: `doubleheader`, `makeup`, `doubleheader_makeup`.
    """

    week: Optional[int] = None
    """Numeric week identifier within the season, when applicable."""

    week_name: Optional[str] = None
    """Display name of the week or round."""

    week_detail: Optional[str] = None
    """Additional week or round detail, when available."""


class Pitcher(Model):
    """Starting pitcher identity and handedness."""

    id: Optional[int] = None
    """Player identifier for the starting pitcher."""

    name: Optional[str] = None
    """Starting pitcher display name."""

    throws_left_handed: Optional[bool] = None
    """Whether the starting pitcher throws left-handed."""

    throws_right_handed: Optional[bool] = None
    """Whether the starting pitcher throws right-handed."""

    bats_left_handed: Optional[bool] = None
    """Whether the starting pitcher bats left-handed."""

    bats_right_handed: Optional[bool] = None
    """Whether the starting pitcher bats right-handed."""


class MarketLinePriceResponse(Model):
    """One sportsbook price for a line or selection."""

    id: Optional[str] = None
    """Identifier of this book line-price record."""

    price: Optional[Union[int, float, str]] = None
    """American odds price. If `closed_at` is set, the line is closed and this is the last
    price before the close.
    """

    price_delta: Optional[float] = None
    """The last change of the price: the new American number minus the old one. A move from
    `+100` to `-110` is `-210`. Left out when the price has never changed, and sometimes
    after the line was closed or opened again.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the primary/main line."""

    source_id: Optional[str] = None
    """The sportsbook's own identifier for this price/selection, when available. Omitted
    when the book does not expose one. For Polymarket (affiliate 26) this encodes
    `<event-slug>-<gamma-market-id>-<clob-token-id>` (parse from the right; the two
    trailing fields are numeric); see the Source identifiers section of the Sportsbook
    reference for the full mapping recipe.
    """

    deep_link: Optional[str] = None
    """Link to this exact selection on the sportsbook, on books that support it (for
    example BetMGM and Kalshi). Omitted when no exact link is available.
    """

    liquidity_usd: Optional[float] = None
    """USD size or max stake, depending on the affiliate. A missing field means no reading
    is stored. Polymarket and Polymarket US can return a stored zero. Read `closed_at`
    for the price's closed status. See [liquidity and max stake by
    book](https://docs.therundown.io/reference/data-model#liquidity-and-max-stake-by-book).
    """

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    closed_at: Optional[str] = None
    """Closing timestamp for a closed current price. Omitted while open; when applying a
    full price object, absence means open and clears any previously stored closure
    timestamp.
    """


class MarketLinesResponse(Model):
    """A participant line or selection and its book prices."""

    id: Optional[str] = None
    """Identifier of this market line."""

    value: Optional[str] = None
    """Line value. For spreads/totals this is numeric; for some prop and special markets it
    can be a method, round, threshold, or other display value. When
    `line_value_is_participant` is true, the participant usually carries the selection.
    """

    selection: Optional[str] = None
    """Not sent today. The side is in the participant's `name`, or in `value`, for example
    `Over 14.5`.
    """

    handicap: Optional[str] = None
    """Not sent today. The number is in `value`."""

    prices: Optional[Dict[str, MarketLinePriceResponse]] = None
    """Prices keyed by affiliate ID."""


class MarketParticipantResponse(Model):
    """Participant within an event market, with available lines."""

    id: Optional[int] = None
    """Stable, joinable participant identifier. Join on this field rather than name to
    avoid shared-name collisions. Its meaning depends on `type`: for `TYPE_TEAM` it is
    the normalized team ID (stable across seasons, matches `event.teams[].team_id`; full
    record at GET /api/v2/teams/{team_id}); for `TYPE_PLAYER` it is the player ID (full
    record at GET /api/v2/players/{player_id}); for `TYPE_RESULT` it is a small outcome
    index (e.g. 0/1 for Over/Under) and is not a team or player resource key.
    """

    type: Optional[str] = None
    """Kind of participant. Determines what `id` points to (team, player, or result
    outcome). Known values: `TYPE_TEAM`, `TYPE_PLAYER`, `TYPE_RESULT`.
    """

    name: Optional[str] = None
    """Display name. Not guaranteed unique across participants: join on `id`, not `name`.
    """

    lines: Optional[List[MarketLinesResponse]] = None
    """Priced lines or thresholds available for this participant."""

    country_code: Optional[str] = None
    """Optional lowercase three-letter nationality code for an athlete represented as a
    team (for example usa). Omitted when unavailable; ordinary team-sport teams are
    unaffected.
    """


class MarketResponse(Model):
    """Market with participants and prices for a specific event"""

    id: Optional[int] = None
    """Event-market association identifier."""

    market_id: Optional[int] = None
    """Market definition identifier returned by the markets directory."""

    period_id: Optional[int] = None
    """The part of the game that this market is for: `0` is the full game, `7` the full
    game in play. See all [period IDs](https://docs.therundown.io/reference/periods).
    """

    name: Optional[str] = None
    """Market display name."""

    market_description: Optional[str] = None
    """Human-readable description of the market and outcome being priced."""

    participants: Optional[List[MarketParticipantResponse]] = None
    """Participants represented in this market."""


class PlayParticipant(Model):
    """Player or team that took part in the play."""

    player_id: Optional[int] = None
    """The player's ID, as on the player routes."""

    name: Optional[str] = None
    """Display name of the play participant."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    role: Optional[str] = None
    """Role of this participant in the play, such as `scorer`, `passer` or `batter`. Tennis
    omits it.
    """

    position: Optional[str] = None
    """Position abbreviation, such as `G`, `QB` or `LW`."""


class LastPlayRef(Model):
    """Short form of the latest confirmed play. While a newer play is provisional, this
    still shows the play before it. It does not include the score after the play.
    """

    display_clock: Optional[str] = None
    """Clock when the play happened. It does not run with the game clock, but it can be
    corrected, usually by a few seconds, when the play is confirmed. The live clock is
    `display_clock` on `live_game_state`.
    """

    play_id: Optional[int] = None
    """Identifier of the play within the event."""

    sequence: Optional[int] = None
    """Ordering value for plays within the event."""

    type: Optional[str] = None
    """Sport-specific play type."""

    result: Optional[str] = None
    """Outcome of the play, where it has one, such as `saved` for a soccer shot."""

    description: Optional[str] = None
    """Human-readable explanation of the play."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    scoring_play: Optional[bool] = None
    """Whether this play produced a score."""

    score_value: Optional[int] = None
    """Points or runs credited for this scoring play."""

    occurred_at: Optional[str] = None
    """Timestamp at which this play occurred, in UTC."""

    participants: Optional[List[PlayParticipant]] = None
    """Players involved in the play. Omitted when the play names no player."""


class PlayPlayerSummary(Model):
    """Compact player profile attached to a play."""

    player_id: Optional[int] = None
    """The player's ID, as on the team and player routes."""

    name: Optional[str] = None
    """Player display name."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""


class LiveGameStateMlb(Model):
    """Baseball-only snapshot"""

    balls: Optional[int] = None
    """Balls in the current baseball count."""

    strikes: Optional[int] = None
    """Strikes in the current baseball count."""

    outs: Optional[int] = None
    """Outs in the current half-inning."""

    on_first: Optional[PlayPlayerSummary] = None
    """Runner on first base. Omitted when the base is empty. When the runner is not
    identified, `player_id` is 0 and `name` is empty.
    """

    on_second: Optional[PlayPlayerSummary] = None
    """Runner on second base. Omitted when the base is empty. When the runner is not
    identified, `player_id` is 0 and `name` is empty.
    """

    on_third: Optional[PlayPlayerSummary] = None
    """Runner on third base. Omitted when the base is empty. When the runner is not
    identified, `player_id` is 0 and `name` is empty.
    """

    current_batter: Optional[PlayPlayerSummary] = None
    """Current batter profile, when supplied."""

    current_pitcher: Optional[PlayPlayerSummary] = None
    """Current pitcher profile, when supplied."""


class LiveGameStateFootball(Model):
    """NFL/NCAAF-only snapshot"""

    possession_team_id: Optional[int] = None
    """Team identifier currently recorded in possession."""

    down: Optional[int] = None
    """Current football down."""

    distance: Optional[int] = None
    """Yards required for the next first down."""

    yard_line: Optional[int] = None
    """Field position supplied for the current football situation."""

    down_distance_text: Optional[str] = None
    """Formatted down-and-distance text."""

    short_down_distance_text: Optional[str] = None
    """Abbreviated down-and-distance text."""

    possession_text: Optional[str] = None
    """Display text describing possession."""

    is_red_zone: Optional[bool] = None
    """Whether the current offense is in the red zone."""

    home_timeouts: Optional[int] = None
    """Remaining home-team timeouts."""

    away_timeouts: Optional[int] = None
    """Remaining away-team timeouts."""


class LiveGameStateBasketball(Model):
    """NBA/WNBA/NCAAB-only snapshot"""

    possession_team_id: Optional[int] = None
    """Team identifier currently recorded in possession."""

    home_timeouts: Optional[int] = None
    """Remaining home-team timeouts. Sent for some college games."""

    away_timeouts: Optional[int] = None
    """Remaining away-team timeouts. Sent for some college games."""

    home_in_bonus: Optional[bool] = None
    """Whether the home team is currently in the bonus. Sent for the NBA and for some
    college games.
    """

    away_in_bonus: Optional[bool] = None
    """Whether the away team is currently in the bonus. Sent for the NBA and for some
    college games.
    """


class LiveGameStateHockey(Model):
    """NHL-only snapshot"""

    possession_team_id: Optional[int] = None
    """Team identifier currently recorded in possession."""

    strength: Optional[str] = None
    """Skaters of both teams, larger number first: `5v5`, `5v4`, `5v3`, `4v4`, `4v3` or
    `3v3`. Sent while the game is in play. Right after a penalty, while the clock is
    stopped, it can briefly say `5v3` instead of `5v4`.
    """

    power_play_team_id: Optional[int] = None
    """Identifier of the team on the power play. Omitted when neither team has one."""

    home_shots_on_goal: Optional[int] = None
    """Recorded home shots on goal."""

    away_shots_on_goal: Optional[int] = None
    """Recorded away shots on goal."""

    home_goalie_pulled: Optional[bool] = None
    """Whether the home goalie is currently pulled. Not sent yet."""

    away_goalie_pulled: Optional[bool] = None
    """Whether the away goalie is currently pulled. Not sent yet."""


class LiveGameStateSoccer(Model):
    """Soccer-only snapshot"""

    home_yellow_cards: Optional[int] = None
    """Yellow cards shown to the home team."""

    away_yellow_cards: Optional[int] = None
    """Yellow cards shown to the away team."""

    home_red_cards: Optional[int] = None
    """Red cards shown to the home team."""

    away_red_cards: Optional[int] = None
    """Red cards shown to the away team."""

    stoppage_time: Optional[int] = None
    """Stoppage time announced for the current half, in minutes. Omitted until it is
    announced.
    """

    home_possession_pct: Optional[float] = None
    """Share of possession held by the home team, in percent."""

    away_possession_pct: Optional[float] = None
    """Share of possession held by the away team, in percent."""

    home_shots: Optional[int] = None
    """Shots by the home team."""

    away_shots: Optional[int] = None
    """Shots by the away team."""

    home_shots_on_target: Optional[int] = None
    """Shots on target by the home team."""

    away_shots_on_target: Optional[int] = None
    """Shots on target by the away team."""

    home_corners: Optional[int] = None
    """Corner kicks taken by the home team."""

    away_corners: Optional[int] = None
    """Corner kicks taken by the away team."""


class LiveGameStateTennis(Model):
    """Tennis-only snapshot"""

    serving_team_id: Optional[int] = None
    """Team ID of the side serving. Matches the event's home or away team ID."""

    away_games: Optional[int] = None
    """Games won by the away side in the current set."""

    home_games: Optional[int] = None
    """Games won by the home side in the current set."""

    away_points: Optional[str] = None
    """Points of the away side in the current game, such as "0", "15", "30", "40" or "AD".
    Omitted during a tiebreak.
    """

    home_points: Optional[str] = None
    """Points of the home side in the current game, such as "0", "15", "30", "40" or "AD".
    Omitted during a tiebreak.
    """

    away_tiebreak: Optional[int] = None
    """Tiebreak points of the away side. Present during a tiebreak."""

    home_tiebreak: Optional[int] = None
    """Tiebreak points of the home side. Present during a tiebreak."""

    status_text: Optional[str] = None
    """Free-text note on the match situation, such as the reason for a suspension."""


class LiveGameState(Model):
    """Real-time game-state snapshot embedded on live event payloads. Requires the live
    game state entitlement (Ultra plan or higher); keys without it never receive this
    field. Sport-specific blocks (`mlb`, `football`, `basketball`, `hockey`, `soccer`,
    `tennis`) are present only for the relevant sport.
    """

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    sport: Optional[str] = None
    """Sport slug: `mlb`, `nba`, `nba-summer`, `ncaab`, `nfl`, `ncaaf`, `nhl`, `wnba`,
    `soccer`, `tennis`, or `ufc`.
    """

    period: Optional[int] = None
    """Current period/inning/quarter number."""

    half_indicator: Optional[str] = None
    """`top` or `bot` in baseball, and `half` at halftime in basketball. Omitted otherwise.
    """

    display_clock: Optional[str] = None
    """Clock display string, for example `12:00`. The last minute of an NBA quarter shows
    tenths instead, for example `5.3`. Omitted when inapplicable or not yet known.
    """

    clock_seconds: Optional[int] = None
    """The same clock in whole seconds, rounded down. Omitted when inapplicable or not yet
    known.
    """

    clock_running: Optional[bool] = None
    """Whether the clock has been observed running. Sent for football, soccer, the NBA, and
    many college basketball games. In the NBA it is `false` during a stoppage. In
    college games it can still be `true` then. Hockey games omit it until the game is
    over, when it is `false`.
    """

    clock_as_of: Optional[str] = None
    """When this clock value was observed, separate from the state row's updated_at."""

    last_play: Optional[LastPlayRef] = None
    """Most recent covered play and its participants."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    mlb: Optional[LiveGameStateMlb] = None
    """Baseball-only snapshot."""

    football: Optional[LiveGameStateFootball] = None
    """NFL/NCAAF-only snapshot."""

    basketball: Optional[LiveGameStateBasketball] = None
    """NBA/WNBA/NCAAB-only snapshot."""

    hockey: Optional[LiveGameStateHockey] = None
    """NHL-only snapshot."""

    soccer: Optional[LiveGameStateSoccer] = None
    """Soccer-only snapshot."""

    tennis: Optional[LiveGameStateTennis] = None
    """Tennis-only snapshot."""


class Event(Model):
    """An event with teams, score, and markets."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in requests and filters, and use it to match
    updates to the event.
    """

    event_uuid: Optional[str] = None
    """An older ID of the event. Don't use it in requests: send `event_id`."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    event_date: Optional[str] = None
    """Scheduled event start time as supplied by the API."""

    rotation_number_away: Optional[int] = None
    """Sportsbook rotation number associated with the away side."""

    rotation_number_home: Optional[int] = None
    """Sportsbook rotation number associated with the home side."""

    score: Optional[Score] = None
    """Event score, clock and status information."""

    teams: Optional[List[TeamNormalized]] = None
    """Teams or individual competitors associated with the event or line."""

    schedule: Optional[Schedule] = None
    """Season, competition and scheduled-event metadata."""

    pitcher_away: Optional[Pitcher] = None
    """Away starting pitcher profile, when known."""

    pitcher_home: Optional[Pitcher] = None
    """Home starting pitcher profile, when known."""

    markets: Optional[List[MarketResponse]] = None
    """Markets and their available participants, lines and book prices."""

    live_game_state: Optional[LiveGameState] = None
    """Sport-specific live game situation; fields are present only where coverage supplies
    them.
    """

    affiliate_source_ids: Optional[Dict[str, str]] = None
    """Map of affiliate ID (as a string) to that sportsbook's own identifier for this
    event, when available. Useful for deep-linking or joining against a book's data. For
    Polymarket (affiliate 26) the value is the Polymarket event slug; see the Source
    identifiers section of the Sportsbook reference.
    """

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The same team objects as `teams`, repeated under the V1 field name for V1-to-V2
    migration parity.
    """

    affiliate_deep_links: Optional[Dict[str, str]] = None
    """Navigation URLs keyed by affiliate ID (as a string). Each URL is the event's page on
    that sportsbook unless `affiliate_deep_link_types` marks it as a catalog fallback.
    Omitted when no links are available.
    """

    affiliate_deep_link_types: Optional[Dict[str, str]] = None
    """Route type for entries in `affiliate_deep_links`, keyed by affiliate ID. `catalog`
    marks a validated sportsbook catalog page used as a fallback; an affiliate ID absent
    from this map has an event-page URL.
    """


class EventsResponse(Model):
    """Event-snapshot response containing an events array."""

    meta: Optional[EventsSnapshotMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    events: Optional[List[Event]] = None
    """Event records matching the requested scope."""


class BestAffiliateInfo(Model):
    """Sportsbook and timestamp supplying a selected best price."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class BestMoneyline(Model):
    """Best available home, away and draw moneyline prices."""

    moneyline_home: Optional[Union[int, float, str]] = None
    """Home-side moneyline odds; 0.0001 indicates off board."""

    moneyline_away: Optional[Union[int, float, str]] = None
    """Away-side moneyline odds; 0.0001 indicates off board."""

    moneyline_draw: Optional[Union[int, float, str]] = None
    """Draw moneyline odds where that outcome is offered."""

    best_affiliate_home: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best home-side price."""

    best_affiliate_away: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best away-side price."""

    best_affiliate_draw: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best draw price."""


class BestSpread(Model):
    """Best available spread handicaps and their prices."""

    point_spread_home: Optional[float] = None
    """Home-side spread handicap."""

    point_spread_away: Optional[float] = None
    """Away-side spread handicap."""

    point_spread_home_money: Optional[Union[int, float, str]] = None
    """Odds offered on the home-side spread."""

    point_spread_away_money: Optional[Union[int, float, str]] = None
    """Odds offered on the away-side spread."""

    best_affiliate_home: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best home-side price."""

    best_affiliate_away: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best away-side price."""


class BestTotal(Model):
    """Best available over and under thresholds and prices."""

    total_over: Optional[float] = None
    """Over-side total threshold."""

    total_under: Optional[float] = None
    """Under-side total threshold."""

    total_over_money: Optional[Union[int, float, str]] = None
    """Odds offered on the over side."""

    total_under_money: Optional[Union[int, float, str]] = None
    """Odds offered on the under side."""

    best_affiliate_over: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best over-side price."""

    best_affiliate_under: Optional[BestAffiliateInfo] = None
    """Sportsbook providing the selected best under-side price."""


class BestLinePeriod(Model):
    """The best moneyline, spread and total for one period of an event."""

    moneyline: Optional[BestMoneyline] = None
    """Moneyline quotes for this period."""

    spread: Optional[BestSpread] = None
    """Spread quotes for this period."""

    total: Optional[BestTotal] = None
    """Total quotes for this period."""


class BestLineResponse(Model):
    """Best available main-market prices for one event."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    moneyline: Optional[BestMoneyline] = None
    """Moneyline quotes for this period."""

    spread: Optional[BestSpread] = None
    """Spread quotes for this period."""

    total: Optional[BestTotal] = None
    """Total quotes for this period."""

    periods: Optional[Dict[str, BestLinePeriod]] = None
    """Not returned today. To compare another period, send `period`."""


class PlayMlb(Model):
    """Baseball-only play details"""

    batter: Optional[PlayPlayerSummary] = None
    """Batter profile for the play."""

    pitcher: Optional[PlayPlayerSummary] = None
    """Pitcher profile for the play."""

    scorer: Optional[PlayPlayerSummary] = None
    """Player profile credited with the score."""

    pitch_speed_mph: Optional[float] = None
    """Pitch velocity in miles per hour, when supplied."""

    exit_velocity_mph: Optional[float] = None
    """Batted-ball exit velocity in miles per hour. Not sent yet."""

    hit_distance_ft: Optional[float] = None
    """Batted-ball travel distance in feet. Not sent yet."""

    launch_angle_deg: Optional[float] = None
    """Batted-ball launch angle in degrees. Not sent yet."""


class PlayFootball(Model):
    """NFL/NCAAF-only play details"""

    start_yard_line: Optional[int] = None
    """Field position at the start of the play, 0 to 100 from the home team's goal line.
    """

    end_yard_line: Optional[int] = None
    """Field position at the end of the play, 0 to 100 from the home team's goal line.
    Omitted while the play is provisional.
    """

    stat_yardage: Optional[int] = None
    """Yardage credited in the play statistics, when supplied."""

    drive_description: Optional[str] = None
    """Football drive description associated with the play."""

    start_down: Optional[int] = None
    """Down at the start of the football play, when the source supplies a valid value from
    1 through 4. Omitted when missing or invalid.
    """

    start_distance: Optional[int] = None
    """Distance to gain at the start of the football play, when supplied. On goal-to-go
    this is the distance to the goal line. Zero means there is no down, as on a kickoff
    or a timeout. Omitted when missing, negative or outside the supported range.
    """

    start_down_distance_text: Optional[str] = None
    """Source-provided starting down-and-distance label, such as 2nd & Goal. Omitted when
    absent or blank.
    """


class Play(Model):
    """A recorded play with sport-specific details and participants."""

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


class PlaysResponse(Model):
    """Event play-by-play response."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    sport: Optional[str] = None
    """Sport name associated with this play feed."""

    plays: Optional[List[Play]] = None
    """Plays in ascending sequence order. Always an array, never null."""

    latest_sequence: Optional[int] = None
    """Highest `sequence` currently available for this event (`0` when it has no plays).
    Present on every response, including empty pages. If your `after_sequence` cursor is
    above this value, lower it to this value so polling resumes.
    """

    latest_play_id: Optional[int] = None
    """`play_id` of the play at `latest_sequence` (`0` when the event has no plays)."""


class DeltaMeta(Model):
    """The cursor for your next request for changes, and what goes with it."""

    delta_last_id: Optional[str] = None
    """Continuation cursor identifying the last delta included; persist it for the next
    delta request.
    """

    affiliate_visibility_token: Optional[str] = None
    """Stands for the set of sportsbooks that were available when this response was built.
    Send it as `affiliate_visibility_token` with every request for changes. When it is
    out of date, you get `409`: load your data again.
    """

    reset_required: Optional[bool] = None
    """Sent only by the delta endpoints. `true` when the request left out
    `affiliate_visibility_token` (HTTP 200, changes included) or sent one that is out of
    date (HTTP 409, no changes). After a 409, replace retained state from a new
    snapshot.
    """

    has_more: Optional[bool] = None
    """`true` when the response reached its limit and more changes are waiting after
    `delta_last_id`: send the next request right away. `false` when you are caught up.
    Event lists do not send this field.
    """


class EventDeltaMeta(Model):
    """Names the kind of change."""

    type: Optional[str] = None
    """What changed: a line (`moneyline`, `spread` or `total`, with live and period
    variants such as `moneyline_live` or `spread_first_half`), a `score`, or an `event`
    (a game's start time or teams changed).
    """


class EventDelta(Model):
    """One change. The members of `data` depend on `meta.type`."""

    meta: Optional[EventDeltaMeta] = None
    """Names the kind of change."""

    data: Optional[Dict[str, Any]] = None
    """The current values as structured JSON, not a JSON-encoded string. The members depend
    on `meta.type`. In a line entry, `0.0001` means that the sportsbook has no open
    line.
    """


class DeltasResponse(Model):
    """Event-delta response and its continuation metadata."""

    meta: Optional[DeltaMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    deltas: Optional[List[EventDelta]] = None
    """Changed records included in this delta page."""


class MarketDefinition(Model):
    """Catalog entry from GET /api/v2/markets. Includes the legacy market fields plus
    classification, sport membership and an in-play-period flag. live_variant_id is
    omitted when no variant exists; period_id can be null. Results are ordered by market
    ID.
    """

    id: Optional[int] = None
    """Market definition identifier."""

    name: Optional[str] = None
    """Market display name."""

    description: Optional[str] = None
    """Human-readable explanation of the market."""

    short_description: Optional[str] = None
    """Short display description of the market."""

    line_value_is_participant: Optional[bool] = None
    """If true, the selection is carried by the participant and line values may be
    placeholders or labels. If false, the line value is meaningful and should be
    displayed when present.
    """

    proposition: Optional[bool] = None
    """Not a player-prop marker. It is `true` for most markets, including the moneyline,
    the spread and the total. Use `class` and `scope` to classify markets.
    """

    period_id: Optional[int] = None
    """Associated period. 0=Full Game, 1=1st Half, 2=2nd Half, 3-6=Quarters/periods, 7=Live
    Full Game, 13-18=Live periods. For tennis, 3/4 represent prematch Set 1/Set 2 and
    15/16 represent live Set 1/Set 2.
    """

    live_variant_id: Optional[int] = None
    """ID of the live/in-play variant of this market."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    class_: Optional[str] = Field(default=None, alias="class")
    """Market classification. Defaults to special when no catalog entry exists. The
    response may contain values outside the current filter vocabulary.
    """

    family: Optional[str] = None
    """Market family. Defaults to other when no catalog entry exists. The response may
    contain values outside the current filter vocabulary.
    """

    scope: Optional[str] = None
    """What the outcome refers to. Omitted when no scope is recorded; no default. The
    response may contain values outside the current filter vocabulary.
    """

    display_group: Optional[str] = None
    """Optional display-group override. Omitted when absent or outside the listed values.
    Known values: `main`, `game`, `team`, `player`.
    """

    settlement: Optional[str] = None
    """When the market settles. Defaults to event when no catalog entry exists. The
    response may contain values outside the current filter vocabulary.
    """

    live: Optional[bool] = None
    """True for a definition whose period_id is an in-play period."""

    sports: Optional[List[int]] = None
    """Full sport membership, sorted by sport ID. Always an array, empty when no membership
    is available. A sport_id filter does not trim it.
    """


class AvailableMarket(Model):
    """A market definition with the number of events that offer it."""

    id: Optional[int] = None
    """Market definition identifier."""

    name: Optional[str] = None
    """Market display name."""

    description: Optional[str] = None
    """Human-readable explanation of the market."""

    short_description: Optional[str] = None
    """Short display description of the market."""

    line_value_is_participant: Optional[bool] = None
    """If true, the selection is carried by the participant and line values may be
    placeholders or labels. If false, the line value is meaningful and should be
    displayed when present.
    """

    proposition: Optional[bool] = None
    """Not a player-prop marker. It is `true` for most markets, including the moneyline,
    the spread and the total. To list player markets, send
    `participant_type=TYPE_PLAYER`.
    """

    period_id: Optional[int] = None
    """Associated period. 0=Full Game, 1=1st Half, 2=2nd Half, 3-6=Quarters/periods, 7=Live
    Full Game, 13-18=Live periods. For tennis, 3/4 represent prematch Set 1/Set 2 and
    15/16 represent live Set 1/Set 2.
    """

    live_variant_id: Optional[int] = None
    """ID of the live/in-play variant of this market."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    event_count: Optional[int] = None
    """Present only with `include_counts=1`. Number of distinct games in the requested date
    window with at least one price for this market after the request's filters.
    """

    open_event_count: Optional[int] = None
    """Present only with `include_counts=1`. Number of those games with at least one
    currently open price after the request's filters.
    """

    book_count: Optional[int] = None
    """Present only with `include_counts=1`. Number of distinct sportsbooks with at least
    one price for this market after the request's filters.
    """


class EventMarket(Model):
    """A market definition with the number of sportsbooks that price it for the event."""

    id: Optional[int] = None
    """Market definition identifier."""

    name: Optional[str] = None
    """Market display name."""

    description: Optional[str] = None
    """Human-readable explanation of the market."""

    short_description: Optional[str] = None
    """Short display description of the market."""

    line_value_is_participant: Optional[bool] = None
    """If true, the selection is carried by the participant and line values may be
    placeholders or labels. If false, the line value is meaningful and should be
    displayed when present.
    """

    proposition: Optional[bool] = None
    """Not a player-prop marker. It is `true` for most markets, including the moneyline,
    the spread and the total. To list player markets, send
    `participant_type=TYPE_PLAYER`.
    """

    period_id: Optional[int] = None
    """Associated period. 0=Full Game, 1=1st Half, 2=2nd Half, 3-6=Quarters/periods, 7=Live
    Full Game, 13-18=Live periods. For tennis, 3/4 represent prematch Set 1/Set 2 and
    15/16 represent live Set 1/Set 2.
    """

    live_variant_id: Optional[int] = None
    """ID of the live/in-play variant of this market."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    book_count: Optional[int] = None
    """Present only with include_counts=1. Number of distinct currently enabled sportsbooks
    with a published price matching all event/market/participant/affiliate and closure
    filters; a book counts once across alternate lines and participants.
    """


class MarketHistoryMeta(Model):
    """Response metadata, including continuation or snapshot information when available."""

    event_id: Optional[str] = None
    """The event's ID. Sent on event history only."""

    count: Optional[int] = None
    """Number of records reported for this response."""

    has_more: Optional[bool] = None
    """On event history, `true` when older rows are left to read. Always `false` on `GET
    /api/v2/markets/history`, which has no paging.
    """

    next_cursor: Optional[str] = None
    """The token for the next page of event history. Sent only when `has_more` is `true`.
    Send it back unchanged as `cursor`.
    """


class MarketLinePriceHistory(Model):
    """One stored update to a sportsbook line price."""

    liquidity_usd: Optional[float] = None
    """USD size or max stake stored with this history row. The field is omitted when no
    reading was recorded. A recorded zero remains a number. See [liquidity and max stake
    by
    book](https://docs.therundown.io/reference/data-model#liquidity-and-max-stake-by-book).
    """

    id: Optional[int] = None
    """Identifier of this market line price history record."""

    market_line_price_id: Optional[int] = None
    """Identifier of the current book price whose stored history is returned."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    market_id: Optional[int] = None
    """Market definition identifier returned by the markets directory."""

    line: Optional[str] = None
    """Line or threshold associated with the price, such as -3.5 or 224.5; empty for
    markets without a numeric line.
    """

    price: Optional[str] = None
    """Quoted odds in the response odds format. Rows from before February 2026 can have
    `0.0001` for a withdrawn line.
    """

    previous_price: Optional[str] = None
    """Price before this change. Omitted on `open` rows, which have none."""

    closed_at: Optional[str] = None
    """Closing timestamp for this history row; omitted if no recorded closure."""

    change_type: Optional[str] = None
    """Type of change: `price` (odds moved on this line), `open` (line first offered),
    `close` (line taken down), `reopen` (line offered again), `main_line` (only the
    main-line flag changed; see `is_main_line`), `liquidity` (only the `liquidity_usd`
    reading changed; `price` equals `previous_price`), or `current` (no history rows
    exist yet for the requested line, so the row reflects the current price). When odds
    and the main-line flag change together the row is a `price` row, so read
    `is_main_line` on every row rather than relying on `change_type` alone.
    """

    is_main_line: Optional[bool] = None
    """Whether this line was the sportsbook's main line when the row was written. Always
    present. To reconstruct main-line moves, keep rows with `is_main_line` = true (or
    pass `main_line=true`), sort by `id`, and each change of `line` for a participant is
    a main-line move at that timestamp.
    """

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class MarketHistoryResponse(Model):
    """Stored market-price history for the requested event or price identifiers."""

    meta: Optional[MarketHistoryMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    history: Optional[List[MarketLinePriceHistory]] = None
    """Stored price updates matching the requested scope and time window."""


class OpeningPricesMeta(Model):
    """Response metadata, including continuation or snapshot information when available."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    count: Optional[int] = None
    """Number of records reported for this response."""


class OpeningPricesPrice(Model):
    """The first price one sportsbook recorded for a line."""

    price: Optional[str] = None
    """Quoted odds in the response odds format. Rows from before February 2026 can have
    `0.0001` for a withdrawn line.
    """

    timestamp: Optional[str] = None
    """Time at which this opening price was recorded, in UTC."""


class OpeningPricesLine(Model):
    """One value of the `lines` map in `OpeningPricesMarket`."""

    participant_id: Optional[int] = None
    """Identifier of the team, player or other participant, interpreted with
    participant_type.
    """

    participant_type: Optional[str] = None
    """Participant category used to interpret participant_id, such as team or player. Known
    values: `TYPE_TEAM`, `TYPE_PLAYER`, `TYPE_RESULT`.
    """

    participant_name: Optional[str] = None
    """Display name of the priced participant."""

    prices: Optional[Dict[str, OpeningPricesPrice]] = None
    """Keyed by affiliate ID."""


class OpeningPricesMarket(Model):
    """One value of the `markets` map in `OpeningPricesResponse`."""

    market_id: Optional[int] = None
    """Market definition identifier returned by the markets directory."""

    market_name: Optional[str] = None
    """Display name of the market."""

    lines: Optional[Dict[str, OpeningPricesLine]] = None
    """The opening prices of each side and line. The key has two parts, such as
    `26999903:+1.5` or `45046225:Over 14.5`. The second part is the line, and only the
    key has it. On a moneyline, it is the name. The first part is the market participant
    ID, not the `participant_id`: that one is in the entry.
    """


class OpeningPricesResponse(Model):
    """Opening-price observations for the requested event markets."""

    meta: Optional[OpeningPricesMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    markets: Optional[Dict[str, OpeningPricesMarket]] = None
    """Keyed by market ID."""


class ChartMeta(Model):
    """Response metadata, including continuation or snapshot information when available."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    market_id: Optional[int] = None
    """Market definition identifier returned by the markets directory."""

    market_name: Optional[str] = None
    """Display name of the market."""


class ChartSeriesPoint(Model):
    """One point of a price history series. The short keys keep long series small."""

    t: Optional[str] = None
    """Timestamp. Points are ordered oldest first."""

    p: Optional[str] = None
    """Price."""

    c: Optional[str] = None
    """Closing timestamp for this history point; omitted if no recorded closure."""

    l: Optional[str] = None
    """Line value the point belongs to (for example "-3.5" or "224.5"; empty for
    moneylines). Select a participant with `participant_id`, then group on `l` or pass
    `main_line=true` to follow that participant's main line.
    """

    m: Optional[bool] = None
    """Whether this line was the main line when the point was written. Always present. With
    `participant_id` and `main_line=true`, each change of `l` across the series is a
    main-line move for that participant.
    """


class ChartSeries(Model):
    """Timestamped prices for one sportsbook chart series."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    data: Optional[List[ChartSeriesPoint]] = None
    """Chart points for this sportsbook, ordered oldest first."""


class ChartResponse(Model):
    """Line-movement chart series and its event/market metadata."""

    meta: Optional[ChartMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    series: Optional[Dict[str, ChartSeries]] = None
    """Keyed by affiliate ID."""


class MarketParticipant(Model):
    """Association between an event market and a team or player participant."""

    id: Optional[int] = None
    """Identifier of this event-market participant association."""

    market_event_id: Optional[int] = None
    """Identifier of the event-market association containing this participant."""

    participant_id: Optional[int] = None
    """Identifier of the team, player or other participant, interpreted with
    participant_type.
    """

    participant_type: Optional[str] = None
    """Participant category used to interpret participant_id, such as team or player. Known
    values: `TYPE_TEAM`, `TYPE_PLAYER`, `TYPE_RESULT`.
    """

    participant_name: Optional[str] = None
    """Display name of the priced participant."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class MarketParticipantsResponse(Model):
    """Market-participant directory response."""

    participants: Optional[List[MarketParticipant]] = None
    """Participants represented in this market."""


class MarketDeltaMeta(Model):
    """Response metadata, including continuation or snapshot information when available."""

    delta_last_id: Optional[Union[int, str]] = None
    """Continuation cursor identifying the last delta included; persist it for the next
    delta request.
    """

    count: Optional[int] = None
    """Number of records reported for this response."""

    has_more: Optional[bool] = None
    """`true` when there is more to read after `delta_last_id`: send the next request right
    away. Go by this, not by the number of changes. One request looks through at most
    1,000,000 IDs of the feed, so with narrow filters a response can be empty and still
    say `true`.
    """

    affiliate_visibility_token: Optional[str] = None
    """Stands for the set of sportsbooks that were available when this response was built.
    Send it as `affiliate_visibility_token` with every request for changes. When it is
    out of date, you get `409`: load your data again.
    """

    reset_required: Optional[bool] = None
    """Sent only by the delta endpoints. `true` when the request left out
    `affiliate_visibility_token` (HTTP 200, changes included) or sent one that is out of
    date (HTTP 409, no changes). After a 409, replace retained state from a new
    snapshot.
    """


class MarketDeltaEntry(Model):
    """A single market line price change entry from the delta feed"""

    id: Optional[int] = None
    """Identifier of this market delta entry record."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

    market_id: Optional[int] = None
    """Market definition identifier returned by the markets directory."""

    market_name: Optional[str] = None
    """Display name of the market."""

    participant_id: Optional[int] = None
    """The participant's ID: the ID of a team, a player, or a result."""

    participant_type: Optional[str] = None
    """Participant category used to interpret participant_id, such as team or player. Known
    values: `TYPE_TEAM`, `TYPE_PLAYER`, `TYPE_RESULT`.
    """

    participant_name: Optional[str] = None
    """Display name of the priced participant."""

    line: Optional[str] = None
    """Line value (e.g., "-4.5" for spread, "224.5" for total, "" for moneyline)."""

    price: Optional[str] = None
    """American odds price as a string (e.g., "-110", "150")."""

    previous_price: Optional[str] = None
    """Price before this change. Omitted on `open` rows, which have none."""

    change_type: Optional[str] = None
    """Type of change: `price`, `open`, `close`, `reopen`, `main_line` (main-line flag
    changed at the same odds), or `liquidity` (size changed at the same odds; `price`
    equals `previous_price`). This delta response omits the size amount.
    """

    is_main_line: Optional[bool] = None
    """Whether this price is on the primary/main line. Always present, so clients can
    switch main lines from the delta feed alone.
    """

    closed_at: Optional[str] = None
    """Closing timestamp for this delta entry; omitted if no recorded closure."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class MarketDeltaResponse(Model):
    """Page of changed market prices and its continuation metadata."""

    meta: Optional[MarketDeltaMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    deltas: Optional[List[MarketDeltaEntry]] = None
    """Changed records included in this delta page."""


class OddsDiscoveryMeta(Model):
    """Response source, freshness, result count and diagnostic metadata."""

    source: Optional[str] = None
    """Source used to serve the response."""

    as_of: Optional[str] = None
    """Latest included price-update time; the current UTC response time when no price rows
    contribute. This is not a guaranteed observation or delivery timestamp.
    """

    count: Optional[int] = None
    """Number of rows returned."""

    sport_id: Optional[int] = None
    """Sport scope for sport/date discovery endpoints."""

    date: Optional[str] = None
    """Event date scope."""

    date_from: Optional[str] = None
    """UTC lower bound used for the event date scope."""

    date_to: Optional[str] = None
    """UTC upper bound used for the event date scope."""

    window_minutes: Optional[int] = None
    """How many minutes back we looked for moves (steamers only)."""

    stale: Optional[bool] = None
    """`true` when the newest price change in the answer is more than 15 minutes old. Left
    out otherwise. A sportsbook that rarely changes its prices can still be right.
    """

    warnings: Optional[List[str]] = None
    """Notes on the answer, for example that its prices are old. Left out when there are
    none.
    """


class OddsPrice(Model):
    """One eligible sportsbook or exchange price with selection identity and timestamps."""

    id: Optional[int] = None
    """Identifier of this price record. Keep it unchanged when linking to the corresponding
    history resource.
    """

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    participant_id: Optional[int] = None
    """Identifier of the team, player or other selection participant."""

    participant_type: Optional[int] = None
    """Numeric participant type, when supplied: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    line: Optional[str] = None
    """The selection. On a spread or a total, the number: `+3.5` or `224.5`. On a player
    prop or a team total, the number with its side: `Over 25.5`. On a moneyline, the
    team's name.
    """

    price: Optional[str] = None
    """Current quoted odds, American by default; odds_format can return decimal, fractional
    or probability representations.
    """

    previous_price: Optional[str] = None
    """Previous recorded price, when available; represented in the requested odds format.
    """

    implied_probability: Optional[float] = None
    """Raw implied win probability calculated from the price, as a fraction from 0 to 1.
    """

    move_bps: Optional[int] = None
    """How far the last change moved the implied probability, in basis points (100 is 1
    percentage point). Never below zero. Left out when it is `0`.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the source book's current main line for the selection."""

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""

    closed_at: Optional[str] = None
    """Timestamp when closed. Omitted while open."""

    indexed_at: Optional[str] = None
    """UTC time the price document was indexed for odds discovery, when supplied."""

    liquidity_usd: Optional[float] = None
    """USD size or maximum stake that the source sends with this price. What it measures
    depends on the source, as listed in [Liquidity and max
    stake](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).
    Left out when the source sends none.
    """


class BestPriceResponse(Model):
    """BestLine response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    best: Optional[OddsPrice] = None
    """Highest-ranked matching open price; omitted when no eligible price is available.
    """

    all: Optional[List[OddsPrice]] = None
    """Matching open prices, best first, up to `limit`. Every side of the market counts, so
    the default of 25 can leave out sportsbooks.
    """


class BestPricesRow(Model):
    """A selection group and its best current price, with optional ranked matches."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    participant_id: Optional[int] = None
    """Identifier of the team, player or other selection participant."""

    participant_type: Optional[int] = None
    """Numeric participant type, when supplied: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    line: Optional[str] = None
    """The line of the best price. On a spread or a total, the number: `+3.5` or `224.5`.
    On a player prop or a team total, the number with its side: `Over 25.5`. On a
    moneyline, the team's name.
    """

    best: Optional[OddsPrice] = None
    """Highest-ranked matching open price; omitted when no eligible price is available.
    """

    all: Optional[List[OddsPrice]] = None
    """Ranked prices for this selection, returned only when include_all=true."""

    book_count: Optional[int] = None
    """Number of distinct sportsbooks with matching prices."""

    price_count: Optional[int] = None
    """Number of matching price rows considered for this selection."""


class BestPricesResponse(Model):
    """BulkBestLine response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    best_lines: Optional[List[BestPricesRow]] = None
    """One best-price row per matching event/market/period/participant group."""


class ConsensusSide(Model):
    """A selection's fair probability and equivalent prices."""

    participant_id: Optional[int] = None
    """Identifier of the team, player or other selection participant."""

    participant_type: Optional[int] = None
    """Numeric participant type, when supplied: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    line: Optional[str] = None
    """The selection. On a spread or a total, the number: `+3.5` or `224.5`. On a player
    prop or a team total, the number with its side: `Over 25.5`. On a moneyline, the
    team's name.
    """

    fair_probability: Optional[float] = None
    """De-vigged consensus probability for this selection, as a fraction from 0 to 1."""

    fair_decimal: Optional[float] = None
    """Reciprocal of fair_probability, expressed as decimal odds."""

    fair_price: Optional[Union[int, float, str]] = None
    """Fair odds, American by default and converted by odds_format; omitted at fair
    probabilities of 0.98 or higher and for non-ok status.
    """


class ConsensusContribution(Model):
    """A sportsbook's accepted two-way quote after removing its margin."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    cluster: Optional[str] = None
    """The group in which this sportsbook counts. Sportsbooks that share a price feed are
    in one group, such as `bovada_bodog`, and only one of them counts. A sportsbook with
    its own feed is a group by itself, such as `affiliate_19`.
    """

    side_a_price: Optional[str] = None
    """The price for the first entry of `sides`, always in American odds, whatever you send
    as `odds_format`.
    """

    side_b_price: Optional[str] = None
    """The price for the second entry of `sides`, always in American odds, whatever you
    send as `odds_format`.
    """

    side_a_fair_probability: Optional[float] = None
    """This sportsbook's probability for the first entry of `sides`, without its margin,
    from 0 to 1.
    """

    side_b_fair_probability: Optional[float] = None
    """This sportsbook's probability for the second entry of `sides`, without its margin,
    from 0 to 1.
    """

    hold_bps: Optional[int] = None
    """This sportsbook's margin in basis points: 1 minus 1 divided by the sum of both
    implied probabilities. With `-110` on both sides, it is `455`, or 4.55%.
    """

    deviation_bps: Optional[int] = None
    """`side_a_fair_probability` minus the `fair_probability` of the first entry of
    `sides`, in basis points (100 is 1 percentage point). Below zero when this
    sportsbook thinks the first side less likely than the consensus does.
    """

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""


class ConsensusExcludedBook(Model):
    """A book that did not qualify for the sportsbook consensus core."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    reason: Optional[str] = None
    """Why it doesn't count: `exchange` (exchanges never do), `sister_book` (another
    sportsbook with the same price feed counts), `incomplete_pair` (one side has no
    price), `invalid_price`, `invalid_overround` (the prices have no margin),
    `excessive_hold` (the margin is too high), `devig_failed` (the margin can't be taken
    out), or `outlier` (too far from the others).
    """

    detail: Optional[str] = None
    """The numbers or the group behind the reason, as text. Sent with `sister_book`,
    `excessive_hold`, and `outlier`.
    """

    deviation_bps: Optional[int] = None
    """Sent with `outlier` only: this sportsbook's fair probability for the first entry of
    `sides` minus the median of the sportsbooks, in basis points (100 is 1 percentage
    point). Below zero when it is lower.
    """


class ConsensusExchange(Model):
    """Exchange quotes and their distance from the sportsbook fair probability."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    side_a_price: Optional[str] = None
    """The price for the first entry of `sides`, always in American odds, whatever you send
    as `odds_format`.
    """

    side_b_price: Optional[str] = None
    """The price for the second entry of `sides`, always in American odds, whatever you
    send as `odds_format`.
    """

    side_a_implied_probability: Optional[float] = None
    """The win probability that `side_a_price` implies, from 0 to 1."""

    side_b_implied_probability: Optional[float] = None
    """The win probability that `side_b_price` implies, from 0 to 1."""

    side_a_liquidity_usd: Optional[float] = None
    """USD size that the exchange reports for `side_a_price`. What it measures depends on
    the exchange, as listed in [Liquidity and max
    stake](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).
    Left out when there is no reading.
    """

    side_b_liquidity_usd: Optional[float] = None
    """USD size that the exchange reports for `side_b_price`. What it measures depends on
    the exchange, as listed in [Liquidity and max
    stake](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).
    Left out when there is no reading.
    """

    side_a_dislocation_bps: Optional[int] = None
    """The `fair_probability` of the first entry of `sides` minus
    `side_a_implied_probability`, in basis points (100 is 1 percentage point). Above
    zero, the exchange pays more than the fair price. Below zero, it pays less. Left out
    when there is no fair price.
    """

    side_b_dislocation_bps: Optional[int] = None
    """The `fair_probability` of the second entry of `sides` minus
    `side_b_implied_probability`, in basis points (100 is 1 percentage point). Above
    zero, the exchange pays more than the fair price. Below zero, it pays less. Left out
    when there is no fair price.
    """

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""


class ConsensusMarket(Model):
    """Consensus values and diagnostics for one prematch two-way event market."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    line: Optional[str] = None
    """The number of the first entry in `sides`, without a plus sign: `4.5` means that the
    first side has `+4.5`. Missing on a moneyline.
    """

    devig_method: Optional[str] = None
    """Method used to remove sportsbook margin: power, multiplicative, shin or curve."""

    book_count: Optional[int] = None
    """How many sportsbooks count. Of those that share a price feed, only one does."""

    independent_book_count: Optional[int] = None
    """The same number as `book_count`, because only one sportsbook of each price feed
    counts.
    """

    total_books_evaluated: Optional[int] = None
    """How many sportsbooks and exchanges have a price for this bet, whether they count or
    not.
    """

    median_hold_bps: Optional[int] = None
    """The median margin (`hold_bps`) of the sportsbooks that count, in basis points."""

    spread_bps: Optional[int] = None
    """The distance between the highest and the lowest fair probability of the sportsbooks
    that count, in basis points.
    """

    std_dev_bps: Optional[int] = None
    """The standard deviation of the fair probabilities of the sportsbooks that count, in
    basis points.
    """

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""

    status: Optional[str] = None
    """`ok`: there is a fair price. `insufficient_books`: not enough sportsbooks count.
    `past_prematch_cutoff`: the scheduled start was more than 10 minutes ago.
    `non_two_way`: the market doesn't have exactly two sides.
    """

    sides: Optional[List[ConsensusSide]] = None
    """The two sides of the bet. Fields that begin with `side_a` belong to the first entry,
    those with `side_b` to the second. The order doesn't tell you who plays at home. The
    fair values are there only when `status` is `ok`.
    """

    contributing_books: Optional[List[ConsensusContribution]] = None
    """The sportsbooks that count. For one game, they are left out with
    `include_books=false`. For a whole day, they are sent only with
    `include_books=true`.
    """

    excluded_books: Optional[List[ConsensusExcludedBook]] = None
    """The sportsbooks and exchanges that don't count, and why. Sent when
    `contributing_books` is.
    """

    exchanges: Optional[List[ConsensusExchange]] = None
    """The prices of exchanges next to the fair price. They have no influence on it. Left
    out with `include_exchanges=false`.
    """


class ConsensusResponse(Model):
    """Consensus response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    consensus: Optional[ConsensusMarket] = None
    """Primary consensus row for the event. Left out when no market matches."""

    markets: Optional[List[ConsensusMarket]] = None
    """Matching consensus market rows; an event response may have more than one line. Left
    out when no market matches.
    """


class BulkConsensusResponse(Model):
    """BulkConsensus response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    consensus: Optional[List[ConsensusMarket]] = None
    """One consensus row per matching market. `null` or an empty array when no market
    matches.
    """


class DislocationRow(Model):
    """Ranked positive-edge price dislocation compared against fair-value sportsbook
    consensus.
    """

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier."""

    market_id: Optional[int] = None
    """Prematch two-way market identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    line: Optional[str] = None
    """The selection. On a spread or a total, the number: `+3.5` or `224.5`. On a player
    prop or a team total, the number with its side: `Over 25.5`. On a moneyline, the
    team's name.
    """

    side: Optional[str] = None
    """Which side of the bet the price is for: `over` or `under`, `yes` or `no`, or a
    letter (`a`, `b`, and `c` in a three-way market). On game totals such as market `3`,
    `a` is Over and `b` is Under. On moneylines and spreads, the letter doesn't tell you
    the team. Read `participant_id` for that.
    """

    participant_id: Optional[int] = None
    """Participant identifier for the dislocated side."""

    participant_type: Optional[int] = None
    """Numeric participant type, when present: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    affiliate_id: Optional[int] = None
    """Venue affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the exchange or sportsbook quoting the price."""

    venue_type: Optional[str] = None
    """Venue classification (exchange or sportsbook)."""

    posted_price: Optional[str] = None
    """The price at this sportsbook or exchange, always in American odds, whatever you send
    as `odds_format`. `posted_decimal` and `posted_implied_probability` give the same
    price in the other two forms.
    """

    posted_decimal: Optional[float] = None
    """Decimal payout multiplier of the quoted price."""

    posted_implied_probability: Optional[float] = None
    """Implied win probability of the quoted price (1 / posted_decimal)."""

    fair_probability: Optional[float] = None
    """De-vigged fair win probability from the sportsbook consensus core."""

    fair_decimal: Optional[float] = None
    """Fair decimal odds (1 / fair_probability)."""

    fair_price: Optional[float] = None
    """The fair price that belongs to `fair_probability`, in American odds or in the format
    you send as `odds_format`.
    """

    dislocation_bps: Optional[int] = None
    """Positive probability edge in basis points."""

    ev_pct: Optional[float] = None
    """Expected value percentage relative to fair_probability."""

    kelly_fraction: Optional[float] = None
    """Full Kelly staking fraction for the dislocation."""

    liquidity_usd: Optional[float] = None
    """USD size the exchange reports for this price. What it measures depends on the venue,
    as listed in [Liquidity and max
    stake](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).
    For Kalshi, Polymarket and Novig it is resting depth across the order book, not the
    stake available at the posted price. It is the newest stored size when the row is
    sent, and the field is left out when that size is missing or zero. Kalshi and Novig
    store a size change at unchanged odds without sending an update, so a WebSocket row
    keeps its size until the row's next update.
    """

    executable_stake_usd: Optional[float] = None
    """Equal to `liquidity_usd` when it is present. For Kalshi, Polymarket and Novig that
    is book-wide depth, so it can be more than you can stake at the posted price.
    """

    estimated_executable_profit_usd: Optional[float] = None
    """Expected profit in USD, `executable_stake_usd` × `ev_pct` / 100, rounded to cents.
    The same venue note as `executable_stake_usd` applies. `sort=profit` ranks by it.
    """

    liquidity_depth_level: Optional[str] = None
    """Always `top_of_book` when `liquidity_usd` is present, whatever the venue measures.
    Read `liquidity_usd` for what the size covers.
    """

    independent_books_used: Optional[int] = None
    """Number of independent sportsbook clusters in the fair consensus."""

    devig_method: Optional[str] = None
    """Margin-removal method used (power, multiplicative, shin, or curve)."""

    updated_at: Optional[str] = None
    """UTC timestamp of the venue quote."""


class DislocationsResponse(Model):
    """Cross-venue dislocations response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    dislocations: Optional[List[DislocationRow]] = None
    """Ranked positive-edge dislocation rows."""


class OddsSampleUpgradeOption(Model):
    """A plan to upgrade to, with its price and what it includes."""

    plan: Optional[str] = None
    """Plan key (starter_weekly, starter, ultra_weekly)."""

    price: Optional[str] = None
    """Display price and cadence."""

    allowance: Optional[str] = None
    """Included data-point allowance for the plan cadence."""

    highlights: Optional[str] = None
    """Summary of capabilities included on the plan."""

    url: Optional[str] = None
    """Relative pricing page URL."""


class OddsSampleResponse(Model):
    """Fixed single-event V2 odds showcase response (0 data points)."""

    sample: Optional[bool] = None
    """Always true; identifies a fixed showcase fixture rather than live odds."""

    description: Optional[str] = None
    """Explanation of the fixed showcase fixture and its evaluation scope."""

    upgrade_options: Optional[List[OddsSampleUpgradeOption]] = None

    event: Optional[Dict[str, Any]] = None
    """Sample event metadata and teams."""

    markets: Optional[List[Dict[str, Any]]] = None
    """Sample Moneyline and Player Points market trees with sharp sportsbooks and
    prediction exchanges.
    """

    openers: Optional[Dict[str, Any]] = None
    """Sample opening line snapshot (Starter+)."""

    closing: Optional[Dict[str, Any]] = None
    """Sample closing line snapshot (Starter+)."""

    consensus: Optional[Dict[str, Any]] = None
    """Sample fair-value sportsbook consensus with exchange cross-checks (Ultra+)."""

    dislocations: Optional[List[DislocationRow]] = None
    """Sample ranked positive-edge cross-venue dislocation rows (Ultra+)."""


class SteamerResponse(Model):
    """Steamer response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    steamers: Optional[List[OddsPrice]] = None
    """Open prices ranked by absolute implied-probability movement over the requested
    window.
    """


class OutlierPrice(Model):
    """A price that sits away from the consensus for its line, with what it was compared
    against.
    """

    id: Optional[int] = None
    """Identifier of this price record. Keep it unchanged when linking to the corresponding
    history resource.
    """

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    market_participant_id: Optional[int] = None
    """The participant in this market at this sportsbook. Every sportsbook has its own
    number.
    """

    participant_id: Optional[int] = None
    """Identifier of the team, player or other selection participant."""

    participant_type: Optional[int] = None
    """Numeric participant type, when supplied: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    line: Optional[str] = None
    """The selection. On a spread or a total, the number: `+3.5` or `224.5`. On a player
    prop or a team total, the number with its side: `Over 25.5`. On a moneyline, the
    team's name.
    """

    price: Optional[str] = None
    """Current quoted odds, American by default; odds_format can return decimal, fractional
    or probability representations.
    """

    previous_price: Optional[str] = None
    """Previous recorded price, when available; represented in the requested odds format.
    """

    implied_probability: Optional[float] = None
    """Raw implied win probability calculated from the price, as a fraction from 0 to 1.
    """

    move_bps: Optional[int] = None
    """How far the last change moved the implied probability, in basis points (100 is 1
    percentage point). Never below zero. Left out when it is `0`.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the source book's current main line for the selection."""

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""

    closed_at: Optional[str] = None
    """Timestamp when closed. Omitted while open."""

    indexed_at: Optional[str] = None
    """UTC time the price document was indexed for odds discovery, when supplied."""

    liquidity_usd: Optional[float] = None
    """USD size or maximum stake that the source sends with this price. What it measures
    depends on the source, as listed in [Liquidity and max
    stake](https://docs.therundown.io/api-reference/v2/websocket#liquidity-and-max-stake).
    Left out when the source sends none.
    """

    consensus_probability: Optional[float] = None
    """Mean raw implied probability of matching prices at other eligible books; this
    outlier peer measure is not the de-vigged consensus endpoint.
    """

    deviation_bps: Optional[int] = None
    """How far this price is from the others: the difference between `implied_probability`
    and `consensus_probability`, in basis points (100 is 1 percentage point). Never
    below zero.
    """

    peer_count: Optional[int] = None
    """Number of matching peer prices used in the outlier calculation."""


class OutlierResponse(Model):
    """Outlier response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    outliers: Optional[List[OutlierPrice]] = None
    """Target-book prices ranked by their distance from the matching peer-book mean implied
    probability.
    """


class ParlayBookPick(Model):
    """A sportsbook with a complete set of eligible legs and its combined mathematical
    price.
    """

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    decimal_odds: Optional[float] = None
    """Product of the selected legs' decimal odds, rounded to four decimal places."""

    american_odds: Optional[float] = None
    """Combined same-book price expressed as American odds."""

    best_same_book_combined_only: Optional[bool] = None
    """Always true: this is the mathematical same-book combined price, not confirmation of
    sportsbook betslip or same-game-parlay eligibility.
    """

    legs: Optional[List[OddsPrice]] = None
    """The selections used for this same-book combined price."""


class ParlayBookResponse(Model):
    """ParlayBook response."""

    meta: Optional[OddsDiscoveryMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    books: Optional[List[ParlayBookPick]] = None
    """Sportsbooks that currently have every requested leg open, sorted by combined decimal
    odds descending.
    """


class ParlayLegRequest(Model):
    """One requested event/market selection in a same-book price calculation."""

    event_id: str
    """Required nonempty event ID for this leg."""

    market_id: int
    """Required market-definition ID for this leg; zero is rejected."""

    period_id: Optional[int] = None
    """Optional market period identifier; defaults to 0 (full game) when omitted."""

    participant_id: Optional[int] = None
    """The team, the player, or the `Over` or `Under` participant of a total. Send it with
    every leg. Without it, the API picks the participant that ranks best, usually the
    underdog on a moneyline.
    """

    participant_type: Optional[int] = None
    """Numeric participant type, when supplied: `1` team, `2` player, `3` result (such as
    Over or Under).
    """

    market_participant_id: Optional[int] = None
    """The participant in this market at one sportsbook. Every sportsbook has its own
    number, so use `participant_id` to compare sportsbooks.
    """

    side: Optional[str] = None
    """Ranking hint for total-style markets (over ranks the lowest line first, under ranks
    the highest line first). It does not choose between Over and Under; pass
    participant_id or line to select the side.
    """

    line: Optional[str] = None
    """The line of the selection, exactly as the event list has it. On a player prop or a
    team total, with its side: `Over 25.5`.
    """

    include_alternates: Optional[bool] = None
    """Whether alternate/extended lines may be considered when an exact line is not
    supplied.
    """


class ParlayBookRequest(Model):
    """ParlayBook request."""

    legs: List[ParlayLegRequest]
    """Between 2 and 25 requested selections; every returned book must have an eligible
    price for every leg.
    """

    affiliate_ids: Optional[List[int]] = None
    """Optional list of sportsbook affiliate IDs to consider; the subscription may further
    restrict the returned set.
    """

    limit: Optional[int] = None
    """Maximum books returned. Missing, below 1 or above 100 uses 25."""


class FuturesMeta(Model):
    """Futures-response continuation metadata."""

    delta_last_id: Optional[Union[int, str]] = None
    """Continuation cursor identifying the last delta included; persist it for the next
    delta request.
    """

    next_cursor: Optional[str] = None
    """The token for the next page. Missing on the last page. Send it back unchanged as
    `cursor`.
    """

    count: Optional[int] = None
    """Number of events on this page (the length of `events`). Always present."""

    has_more: Optional[bool] = None
    """`true` while more pages exist (the same signal as `next_cursor`, as a boolean).
    `false` on the last page. Always present.
    """

    total: Optional[int] = None
    """Number of events that match your filters, on all pages together. It counts events,
    not markets, and is the same on every page.
    """

    affiliate_visibility_token: Optional[str] = None
    """Stands for the set of sportsbooks that were available when this response was built.
    Send it as `affiliate_visibility_token` with every request for changes. When it is
    out of date, you get `409`: load your data again.
    """


class FuturesSettlement(Model):
    """Per-market settlement state for a competition event."""

    status: Optional[str] = None
    """Settlement state. A market with no `settlement` entry at all has not entered
    grading; entries appear with a pre-grading status (e.g. `pending`) as the
    competition nears resolution, and become `settled` once graded. `settled` is the
    only terminal value: treat anything else as grading in progress; the vocabulary may
    grow.
    """

    winning_line: Optional[str] = None
    """Name of the winning participant, once the market is settled. Only markets with one
    winner have it: markets such as Top 10 or Make The Cut are graded per participant.
    """

    winning_participant_id: Optional[int] = None
    """Participant ID of the winner, matching `markets[].participants[].id`. Present once
    settled, for winner-shaped markets only.
    """

    settled_at: Optional[str] = None
    """When the market graded. Present once settled."""


class FuturesSchedule(Model):
    """Trimmed schedule block for a competition event."""

    event_name: Optional[str] = None
    """Human-readable competition name: the display identity of the event."""

    season_year: Optional[int] = None
    """Year identifying the season, which can span two calendar years."""

    league_name: Optional[str] = None
    """League or tour label, when applicable (e.g. `PGA Tour`). Omitted otherwise."""


class FuturesEvent(Model):
    """One competition event. Competitions are intervals: `event_date` is the start and
    `settle_by` the settlement horizon. Futures events have no `teams` array and no
    score block.
    """

    event_id: Optional[str] = None
    """The competition's ID. It stays the same until the competition is over, in lists and
    in updates.
    """

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    event_date: Optional[str] = None
    """When the competition starts (interval start)."""

    settle_by: Optional[str] = None
    """Settlement horizon: when the competition must have graded (interval end)."""

    event_status: Optional[str] = None
    """Event status. The champion boards of most leagues, golf tournaments and some
    regular-season team boards move to `STATUS_IN_PROGRESS` when the competition starts.
    Division, conference and award boards stay `STATUS_SCHEDULED` until they are
    settled. Do not use this field to find open boards: a price without `closed_at` is
    open.
    """

    settlement: Optional[Dict[str, FuturesSettlement]] = None
    """Per-market settlement state, keyed by market ID. Empty (`{}`) until grading begins:
    a market with no entry has not entered grading.
    """

    schedule: Optional[FuturesSchedule] = None
    """Season, competition and scheduled-event metadata."""

    markets: Optional[List[MarketResponse]] = None
    """Future-class markets in the standard V2 market/participant/line/price shape."""


class FuturesEventsResponse(Model):
    """Futures-event listing response."""

    meta: Optional[FuturesMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    events: Optional[List[FuturesEvent]] = None
    """Event records matching the requested scope."""


class FuturesProgressPhase(Model):
    """Where the competition is in its lifecycle right now."""

    status: Optional[str] = None
    """Same status vocabulary as `event_status` elsewhere (e.g. `STATUS_IN_PROGRESS`,
    `STATUS_FINAL`).
    """

    label: Optional[str] = None
    """Human-readable phase label, synthesized for display (never raw upstream text)."""

    unit: Optional[str] = None
    """The unit `current`/`total` are counted in: `round` for golf, `race` for Formula 1,
    an empty string for league standings.
    """

    current: Optional[int] = None
    """Current position within `unit`. `null` when there is no meaningful "current", for
    example in league standings.
    """

    total: Optional[int] = None
    """Total `unit` count for the competition, when known; `null` otherwise."""


class FuturesProgress(Model):
    """The competition's live non-odds state (a leaderboard or a standings table),
    refreshed on its own cycle, independent of the odds board.
    `entries[].participant_id` is the same participant ID space
    `markets[].participants[].id` uses, so a progress row joins directly to a price. See
    [Competition Stats
    (Progress)](https://docs.therundown.io/guides/futures#competition-stats-progress)
    for the full field list per `kind`.
    """

    kind: Optional[str] = None
    """Which document shape `context`/`entries` follow. Live today:
    `stroke_play_leaderboard` (golf), `league_standings` (team-sport championships) and
    `championship_points_table` (Formula 1). More kinds can be added.
    """

    as_of: Optional[str] = None
    """When the document was last refreshed."""

    phase: Optional[FuturesProgressPhase] = None
    """Current competition phase or stage."""

    context: Optional[Dict[str, Any]] = None
    """Kind-specific competition-wide state. `stroke_play_leaderboard`: `cut_score`,
    `cut_count`, `purse`, `round`, `round_state`. `league_standings`: `games_played`,
    the most games any team has played. `championship_points_table`: `races_run`,
    `races_total`, `canceled_races`, `calendar_entries_total`, `standings_races_total`,
    `calendar_all_races_final`.
    """

    entries: Optional[List[Dict[str, Any]]] = None
    """Kind-specific ranked rows. `stroke_play_leaderboard`: `participant_id`, `name`,
    `position`, `tied`, `score_to_par`, `today`, `thru` (a string), `status`, `rounds`,
    `total_strokes`, `movement` (negative means the golfer moved up), `country`.
    `league_standings`: `participant_id`, `name`, `rank`, `wins`, `losses`, `win_pct`
    and `group_rank`, plus fields that not every league has, such as `ties`, `points`,
    `conference`, `division`, `seed`, `games_behind`, `streak`, and (soccer)
    `goal_difference`. `championship_points_table`: `participant_id`, `name`, `rank`,
    `points`, `wins`, `points_behind_leader`, plus `poles`, `starts`, `top5s` and
    `nationality` where available. `participant_id` can be `null` for an entrant we
    can't match.
    """


class FuturesLeaderEntry(Model):
    """One ranked participant within a curated stat."""

    participant_id: Optional[int] = None
    """In `leaders`, a team ID, as in `markets[].participants[].id` and
    `progress.entries[]`. In `player_leaders`, a player ID, as in the participants of
    player prop markets. A team and a player can have the same number.
    """

    name: Optional[str] = None
    """Display name of the ranked entrant."""

    value: Optional[float] = None
    """The stat's value for this participant, in the stat's native unit."""

    rank: Optional[int] = None
    """1-based rank within this stat's top 5. Ascending stats (e.g. ERA) rank the MINIMUM
    value as 1.
    """


class FuturesLeaderStat(Model):
    """One curated stat's top-5 leaderboard."""

    stat: Optional[str] = None
    """House display name (never an upstream stat's raw field name)."""

    stat_id: Optional[int] = None
    """Internal stat identifier, exposed the same way `market_id` is elsewhere."""

    season_year: Optional[int] = None
    """The most recent season with data for this stat, derived per request (never
    hardcoded).
    """

    entries: Optional[List[FuturesLeaderEntry]] = None
    """Top 5 ranked rows for this stat."""


class FuturesEventDetail(Model):
    """Detailed futures event including progress and leaders."""

    event_id: Optional[str] = None
    """The competition's ID. It stays the same until the competition is over, in lists and
    in updates.
    """

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    event_date: Optional[str] = None
    """When the competition starts (interval start)."""

    settle_by: Optional[str] = None
    """Settlement horizon: when the competition must have graded (interval end)."""

    event_status: Optional[str] = None
    """Event status. The champion boards of most leagues, golf tournaments and some
    regular-season team boards move to `STATUS_IN_PROGRESS` when the competition starts.
    Division, conference and award boards stay `STATUS_SCHEDULED` until they are
    settled. Do not use this field to find open boards: a price without `closed_at` is
    open.
    """

    settlement: Optional[Dict[str, FuturesSettlement]] = None
    """Per-market settlement state, keyed by market ID. Empty (`{}`) until grading begins:
    a market with no entry has not entered grading.
    """

    schedule: Optional[FuturesSchedule] = None
    """Season, competition and scheduled-event metadata."""

    markets: Optional[List[MarketResponse]] = None
    """Future-class markets in the standard V2 market/participant/line/price shape."""

    progress: Optional[FuturesProgress] = None
    """Available competition progress and standings information."""

    leaders: Optional[List[FuturesLeaderStat]] = None
    """Optional team-grain season-stats leaderboard, omitted entirely (never an empty
    array) when the sport has no curated stat set or the competition has no resolvable
    team participant. Curated today for NFL, NCAAF, NBA, WNBA, NCAAB, MLB, NHL, MLS,
    EPL, Ligue 1, Bundesliga, La Liga, and Serie A.
    """

    player_leaders: Optional[List[FuturesLeaderStat]] = None
    """Optional PLAYER-grain season-stats leaderboard: the same `{stat, stat_id,
    season_year, entries[]}` shape as `leaders`, but league-wide rather than
    competition-scoped (player season stats carry no team linkage) and keyed on the
    player ID space. Curated today for NFL, NCAAF, NBA, WNBA, NCAAB, MLB, and NHL;
    omitted entirely when the sport has no curated player-stat set or no rows exist yet.
    """


class FuturesEventDetailResponse(Model):
    """Detailed futures-event response."""

    meta: Optional[FuturesMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    events: Optional[List[FuturesEventDetail]] = None
    """A single-element array: one event per request, no paging."""


class Promotion(Model):
    """One source-reported sportsbook promotion."""

    promo_id: Optional[str] = None
    """Source promotion identifier; unique with affiliate_id."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    event_id: Optional[str] = None
    """Event identifier when supplied by the source."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    type: Optional[str] = None
    """Source promotion category: boost, sgp_boost or profit_boost."""

    title: Optional[str] = None
    """Promotion title provided by the source."""

    legs: Optional[List[Dict[str, Any]]] = None
    """Source-supplied promotion legs. Contents vary by promotion type; an empty array is
    valid.
    """

    boosted_price: Optional[Union[int, float, str]] = None
    """Boosted American odds when provided."""

    original_price: Optional[Union[int, float, str]] = None
    """Original American odds; null when unknown."""

    max_stake: Optional[float] = None
    """Source-provided maximum stake; null when unknown."""

    starts_at: Optional[str] = None
    """Source start time in UTC; null when unknown."""

    expires_at: Optional[str] = None
    """Source expiry time in UTC; null when unknown."""

    first_seen: Optional[str] = None
    """First observation in UTC."""

    last_seen: Optional[str] = None
    """Most recent source observation in UTC."""

    status: Optional[str] = None
    """Current promotion status: active, suspended or expired."""


class PromotionsResponse(Model):
    """Promotions response."""

    promotions: Optional[List[Promotion]] = None
    """Returned promotions; an empty result is an empty array."""

    next_cursor: Optional[str] = None
    """The token for the next page. `null` on the last page."""


class PlayerNormalized(Model):
    """A player with team, position, and personal data."""

    id: Optional[int] = None
    """The player's ID."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    first_name: Optional[str] = None
    """Player first name."""

    last_name: Optional[str] = None
    """Player last name."""

    display_name: Optional[str] = None
    """Human-readable display name."""

    weight: Optional[float] = None
    """Player weight in pounds, when available."""

    height: Optional[float] = None
    """Player height in inches, when available."""

    display_weight: Optional[str] = None
    """Formatted weight including its unit."""

    display_height: Optional[str] = None
    """Formatted height including its unit."""

    age: Optional[int] = None
    """Player age in years as stored in the player profile."""

    date_of_birth: Optional[str] = None
    """Player birth date; a time or UTC offset may be included in the supplied string.
    """

    slug: Optional[str] = None
    """URL-friendly player identifier."""

    jersey: Optional[str] = None
    """Jersey number as display text."""

    position: Optional[str] = None
    """Full position name."""

    position_abbreviation: Optional[str] = None
    """Short position abbreviation."""

    debut_year: Optional[int] = None
    """First season year of the player career, when available."""

    birth_place_city: Optional[str] = None
    """City recorded as the player birthplace."""

    birth_place_country: Optional[str] = None
    """Country recorded as the player birthplace."""

    experience_years: Optional[int] = None
    """Number of recorded seasons of player experience."""

    active: Optional[bool] = None
    """`true` for a current player. Use this field, not `status`, to pick the current
    roster.
    """

    status: Optional[str] = None
    """Status text. Former players can still have `Active` here: use `active` to pick
    current players.
    """

    bats: Optional[str] = None
    """MLB only: batting side."""

    throws: Optional[str] = None
    """MLB only: throwing arm."""


class PlayersResponse(Model):
    """Player directory response."""

    players: Optional[List[PlayerNormalized]] = None
    """Player profile records."""


class StatDefinition(Model):
    """Definition, category and display labels for a statistic."""

    id: Optional[int] = None
    """Statistic definition identifier."""

    name: Optional[str] = None
    """Stable name of the statistical category."""

    category: Optional[str] = None
    """Statistical grouping, such as passing, batting or defense."""

    display_name: Optional[str] = None
    """Human-readable display name."""

    abbreviation: Optional[str] = None
    """Short display abbreviation for this team or statistical category."""

    description: Optional[str] = None
    """Human-readable explanation of the statistical category."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""


class TeamStats(Model):
    """One team statistic for the requested season and phase."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    stat_id: Optional[int] = None
    """Statistical definition identifier used to join the stat directory."""

    stat: Optional[StatDefinition] = None
    """Definition and display metadata for this statistical value."""

    season_year: Optional[int] = None
    """Year identifying the season, which can span two calendar years."""

    season_type: Optional[int] = None
    """Numeric season-phase identifier; discover labels through the season-types directory.
    """

    season_type_name: Optional[str] = None
    """Display name of the season phase."""

    value: Optional[float] = None
    """Recorded value for the statistic identified by stat/stat_id; interpret its unit
    using that statistical definition.
    """

    display_value: Optional[str] = None
    """Formatted statistical value for display."""

    per_game_value: Optional[float] = None
    """Per-game average for this statistic in the selected season."""

    per_game_display_value: Optional[str] = None
    """Formatted per-game average for display."""

    rank: Optional[int] = None
    """Rank of this team or player for the statistic in the selected season."""

    rank_display_value: Optional[str] = None
    """Formatted rank for display."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class PlayerStats(Model):
    """One player statistic for the requested season and phase."""

    player_id: Optional[int] = None
    """The player's ID, as on the team and player routes."""

    player: Optional[PlayerNormalized] = None
    """Player profile associated with these statistics."""

    stat_id: Optional[int] = None
    """Statistical definition identifier used to join the stat directory."""

    stat: Optional[StatDefinition] = None
    """Definition and display metadata for this statistical value."""

    season_year: Optional[int] = None
    """Year identifying the season, which can span two calendar years."""

    season_type: Optional[int] = None
    """Numeric season-phase identifier; discover labels through the season-types directory.
    """

    season_type_name: Optional[str] = None
    """Display name of the season phase."""

    value: Optional[float] = None
    """Recorded value for the statistic identified by stat/stat_id; interpret its unit
    using that statistical definition.
    """

    display_value: Optional[str] = None
    """Formatted statistical value for display."""

    per_game_value: Optional[float] = None
    """Per-game average for this statistic in the selected season."""

    per_game_display_value: Optional[str] = None
    """Formatted per-game average for display."""

    rank: Optional[int] = None
    """Rank of this team or player for the statistic in the selected season."""

    rank_display_value: Optional[str] = None
    """Formatted rank for display."""

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""


class PlayerStatResponse(Model):
    """Player profile and associated statistics."""

    player: Optional[PlayerNormalized] = None
    """Player profile associated with these statistics."""

    stats: Optional[List[PlayerStats]] = None
    """Statistical values for the requested team, player or event."""


class StatsSampleEvent(Model):
    """Historical event represented by this sample."""

    event_id: Optional[str] = None
    """The event's ID."""

    sport_id: Optional[int] = None
    """Sport identifier; the supplied fixed sample is MLB (3)."""

    season_year: Optional[int] = None
    """Season year represented by the fixture."""

    date_event: Optional[str] = None
    """Scheduled event start in UTC."""

    event_status: Optional[str] = None
    """Final status of the historical event."""


class StatsMeta(Model):
    """Event-statistics completeness metadata."""

    complete: Optional[bool] = None
    """Whether the available event statistics are marked complete."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""


class TeamGameStats(Model):
    """One team statistic recorded for an event."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    team: Optional[TeamNormalized] = None
    """Team profile associated with these statistics."""

    stat_id: Optional[int] = None
    """Statistical definition identifier used to join the stat directory."""

    stat: Optional[StatDefinition] = None
    """Definition and display metadata for this statistical value."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    value: Optional[str] = None
    """Recorded value for the statistic identified by stat/stat_id; interpret its unit
    using that statistical definition.
    """


class TeamGameStatResponse(Model):
    """Event team-statistics response."""

    team: Optional[TeamNormalized] = None
    """Team profile associated with these statistics."""

    meta: Optional[StatsMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    stats: Optional[List[TeamGameStats]] = None
    """Statistical values for the requested team, player or event."""


class PlayerGameStats(Model):
    """One player statistic recorded for an event."""

    player_id: Optional[int] = None
    """Present on live WebSocket delta rows; REST responses carry the owner once in the
    group's player.id.
    """

    player: Optional[PlayerNormalized] = None
    """Player profile associated with these statistics."""

    stat_id: Optional[int] = None
    """Present on live WebSocket delta rows; use stat.id as the key when normalizing a REST
    baseline.
    """

    stat: Optional[StatDefinition] = None
    """Definition and display metadata for this statistical value."""

    value: Optional[str] = None
    """Recorded value for the statistic identified by stat/stat_id; interpret its unit
    using that statistical definition.
    """

    updated_at: Optional[str] = None
    """Timestamp of the most recent update to this record, in UTC."""

    event_id: Optional[str] = None
    """Canonical event identifier, when included on an event-stat row. The group
    meta.event_id identifies the event for a REST group.
    """


class PlayerGameStatResponse(Model):
    """Event player-statistics response."""

    player: Optional[PlayerNormalized] = None
    """Player profile associated with these statistics."""

    meta: Optional[StatsMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    stats: Optional[List[PlayerGameStats]] = None
    """Statistical values for the requested team, player or event."""

    did_not_play: Optional[bool] = None
    """true if the player dressed but didn't enter the game. Without this field, the API
    doesn't say whether the player took part. false may be added later, so check for
    true.
    """

    dnp_reason: Optional[str] = None
    """The reason, if it's known. Only present together with did_not_play."""


class StatsSampleResponse(Model):
    """Fixed historical complete-game statistics example; this is not live coverage or a
    production-access grant.
    """

    sample: Optional[bool] = None
    """Always true: identifies a fixed sample instead of a live statistics response."""

    description: Optional[str] = None
    """Explanation of the fixed sample and its limitations."""

    event: Optional[StatsSampleEvent] = None
    """Historical event represented by this sample."""

    team_stats: Optional[List[TeamGameStatResponse]] = None
    """Team game-stat groups in the same shape as GET /api/v2/events/{eventID}/stats."""

    player_stats: Optional[List[PlayerGameStatResponse]] = None
    """Player game-stat groups in the same shape as GET
    /api/v2/events/{eventID}/players/stats.
    """


class AffiliateSportStatus(Model):
    """Delivery status for one sportsbook and sport scope."""

    sport_id: Optional[int] = None
    """Sport identifier."""

    status: Optional[str] = None
    """`healthy`, `unhealthy`, or `beta` in this sport. Treat any other value as unknown.
    """

    since: Optional[str] = None
    """When the status last changed, in UTC. `null` when that isn't known."""


class Region(Model):
    """Sportsbook jurisdiction or region entry."""

    id: Optional[int] = None
    """Region or jurisdiction identifier."""

    name: Optional[str] = None
    """Display name of the jurisdiction."""


class Affiliate(Model):
    """Sportsbook or exchange directory entry, with available jurisdiction and health
    metadata.
    """

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

    affiliate_name: Optional[str] = None
    """Display name of the sportsbook or exchange."""

    affiliate_url: Optional[str] = None
    """Public website URL for the sportsbook or exchange."""

    status: Optional[str] = None
    """`healthy`, `unhealthy`, or `beta`, for the sportsbook as a whole. With `sport_id`,
    it is the status in that sport. Treat any other value as unknown.
    """

    status_scope: Optional[str] = None
    """Present only when sport_id scopes status to one sport."""

    sports: Optional[List[AffiliateSportStatus]] = None
    """The status of this sportsbook in each sport. Sent with `include=sports`. An empty
    list means that no status is stored, not that everything works. See [how to read the
    status](https://docs.therundown.io/reference/sportsbooks#current-integration-status).
    """

    regions: Optional[List[Region]] = None
    """Jurisdictions in which this sportsbook is available, when supplied."""


class AffiliatesResponse(Model):
    """Sportsbook and exchange directory response."""

    affiliates: Optional[List[Affiliate]] = None
    """Sportsbook and exchange directory entries."""


class SeasonTypeSport(Model):
    """Season-phase definition for one sport."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    sport_name: Optional[str] = None
    """Display name of the sport or competition."""

    season_type_id: Optional[int] = None
    """Identifier of the season phase, such as preseason, regular season or postseason.
    """

    season_type_name: Optional[str] = None
    """Display name of the season phase."""


class SeasonTypesResponse(Model):
    """Season-phase directory response."""

    season_types: Optional[List[SeasonTypeSport]] = None
    """Season phases grouped by sport."""


class PublicOddsBook(Model):
    """One item of `books` in `PublicOddsMeta`."""

    affiliate_id: Optional[int] = None
    """TheRundown sportsbook or exchange affiliate identifier."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """


class PublicOddsMeta(Model):
    """Response source, freshness, result count and diagnostic metadata."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    as_of: Optional[str] = None
    """UTC generation time of this cached public snapshot; individual record timestamps
    retain their own meaning.
    """

    delay_seconds: Optional[int] = None
    """Required minimum age of the public odds prices, in seconds (600); this does not
    describe the age of all event metadata or score fields.
    """

    books: Optional[List[PublicOddsBook]] = None
    """Public sportsbooks represented in this snapshot, identified by affiliate_id and
    display name.
    """

    in_play_event_ids: Optional[List[str]] = None
    """Event IDs selected for delayed in-play odds; at most three per sport snapshot."""


class PublicOddsOpeningMarketPrice(Model):
    """One value of the `prices` map in `PublicOddsOpeningMarketLine`."""

    id: Optional[str] = None
    """Identifier of this book price record, used by price-history requests."""

    price: Optional[Union[int, float, str]] = None
    """Current price. American by default; an odds_format selection changes its
    representation without changing the selection.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the source book's current main line for the selection."""

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""


class PublicOddsOpeningMarketLine(Model):
    """One item of `lines` in `PublicOddsOpeningMarketParticipant`."""

    id: Optional[str] = None
    """The line's ID."""

    prices: Optional[Dict[str, PublicOddsOpeningMarketPrice]] = None
    """Prices keyed by sportsbook affiliate ID."""

    value: Optional[str] = None
    """Quoted line or selection value as a string, such as a spread handicap, total
    threshold or yes/no outcome; omitted when the market has no line value.
    """


class PublicOddsOpeningMarketParticipant(Model):
    """One item of `participants` in `PublicOddsOpeningMarket`."""

    id: Optional[int] = None
    """The participant's ID: the ID of a team, a player, or a result, as `type` says."""

    type: Optional[str] = None
    """Participant-kind label, such as TYPE_TEAM or TYPE_PLAYER."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    lines: Optional[List[PublicOddsOpeningMarketLine]] = None
    """The participant's lines."""


class PublicOddsOpeningMarket(Model):
    """One item of `opening_markets` in `PublicOddsEvent`."""

    id: Optional[int] = None
    """Event-specific market record identifier; market_id identifies the shared market
    definition.
    """

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    market_description: Optional[str] = None
    """Human-readable explanation of the bet."""

    participants: Optional[List[PublicOddsOpeningMarketParticipant]] = None
    """Selections offered for this market."""


class PublicOddsMarketPrice(Model):
    """One value of the `prices` map in `PublicOddsMarketLine`."""

    id: Optional[str] = None
    """Identifier of this book price record, used by price-history requests."""

    price: Optional[Union[int, float, str]] = None
    """Current price. American by default; an odds_format selection changes its
    representation without changing the selection.
    """

    price_delta: Optional[float] = None
    """Difference in American-odds points from the preceding price; this unit does not
    change with odds_format.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the source book's current main line for the selection."""

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""


class PublicOddsMarketLine(Model):
    """One item of `lines` in `PublicOddsMarketParticipant`."""

    id: Optional[str] = None
    """The line's ID."""

    prices: Optional[Dict[str, PublicOddsMarketPrice]] = None
    """Prices keyed by sportsbook affiliate ID."""

    value: Optional[str] = None
    """Quoted line or selection value as a string, such as a spread handicap, total
    threshold or yes/no outcome; omitted when the market has no line value.
    """


class PublicOddsMarketParticipant(Model):
    """One item of `participants` in `PublicOddsMarket`."""

    id: Optional[int] = None
    """The participant's ID: the ID of a team, a player, or a result, as `type` says."""

    type: Optional[str] = None
    """Participant-kind label, such as TYPE_TEAM or TYPE_PLAYER."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    lines: Optional[List[PublicOddsMarketLine]] = None
    """The participant's lines."""


class PublicOddsMarket(Model):
    """One item of `markets` in `PublicOddsEvent`."""

    id: Optional[int] = None
    """Event-specific market record identifier; market_id identifies the shared market
    definition.
    """

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    market_description: Optional[str] = None
    """Human-readable explanation of the bet."""

    participants: Optional[List[PublicOddsMarketParticipant]] = None
    """Selections offered for this market."""


class PublicOddsEvent(Model):
    """One item of `events` in `PublicOddsResponse`."""

    opening_markets: Optional[List[PublicOddsOpeningMarket]] = None
    """Public-book main lines at opening. NFL and regular-season NCAAF use the documented
    weekly opening anchor rather than the opening of today's main line.
    """

    in_play: Optional[bool] = None
    """`true` for a game in `meta.in_play_event_ids`. Left out otherwise."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    event_uuid: Optional[str] = None
    """An older ID of the event. Don't use it in requests: send `event_id`."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    event_date: Optional[str] = None
    """Scheduled event start in UTC."""

    score: Optional[Score] = None
    """Event status, scores and venue/broadcast metadata available for this snapshot."""

    teams: Optional[List[TeamNormalized]] = None
    """Teams or individual competitors associated with the event."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season and fixture metadata."""

    markets: Optional[List[PublicOddsMarket]] = None
    """The main lines of the sportsbooks in `meta.books`, at least 10 minutes old: pregame
    markets for games that haven't started, and in-play markets for games in
    `meta.in_play_event_ids`. The list is empty for all other games, and while none of
    these sportsbooks has a price.
    """


class PublicOddsResponse(Model):
    """PublicOdds response."""

    meta: Optional[PublicOddsMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    events: Optional[List[PublicOddsEvent]] = None
    """Event records in this public snapshot; the price-delay requirement applies to odds
    fields.
    """


class PublicScheduleMeta(Model):
    """Response source, freshness, result count and diagnostic metadata."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    as_of: Optional[str] = None
    """UTC generation time of this cached public snapshot; individual record timestamps
    retain their own meaning.
    """

    from_: Optional[str] = Field(default=None, alias="from")
    """First date included in the snapshot, in its declared timezone."""

    to: Optional[str] = None
    """Last date included in the snapshot, in its declared timezone."""

    timezone: Optional[str] = None
    """Timezone used to choose the snapshot's calendar-day window (America/Chicago)."""

    ranking_source: Optional[str] = None
    """Which poll the team rankings come from. Sent for college basketball only."""


class PublicScheduleUpcomingEvent(Model):
    """One item of `upcoming` in `PublicScheduleResponse`."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    event_date: Optional[str] = None
    """Scheduled event start in UTC."""

    neutral_site: Optional[bool] = None
    """True when the game is played at a neutral site. Omitted otherwise."""

    score: Optional[Score] = None
    """Event status, scores and venue/broadcast metadata available for this snapshot."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season and fixture metadata."""


class PublicScheduleFinalEvent(Model):
    """One item of `finals` in `PublicScheduleResponse`."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    event_date: Optional[str] = None
    """Scheduled event start in UTC."""

    neutral_site: Optional[bool] = None
    """True when the game was played at a neutral site. Omitted otherwise."""

    score: Optional[Score] = None
    """Event status, scores and venue/broadcast metadata available for this snapshot."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season and fixture metadata."""


class PublicScheduleResponse(Model):
    """PublicSchedule response."""

    meta: Optional[PublicScheduleMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    upcoming: Optional[List[PublicScheduleUpcomingEvent]] = None
    """Upcoming or in-progress schedule entries within the public window; no live odds are
    attached by the schedule list.
    """

    finals: Optional[List[PublicScheduleFinalEvent]] = None
    """Finished events of the past seven days."""


class PublicScheduleEventMeta(Model):
    """Response source, freshness, result count and diagnostic metadata."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    as_of: Optional[str] = None
    """UTC generation time of this cached public snapshot; individual record timestamps
    retain their own meaning.
    """

    from_: Optional[str] = Field(default=None, alias="from")
    """First date included in the snapshot, in its declared timezone."""

    to: Optional[str] = None
    """Last date included in the snapshot, in its declared timezone."""

    timezone: Optional[str] = None
    """Timezone used to choose the snapshot's calendar-day window (America/Chicago)."""

    ranking_source: Optional[str] = None
    """Which poll the team rankings come from. Sent for college basketball only."""


class PublicScheduleEventPrice(Model):
    """One value of the `prices` map in `PublicScheduleEventLine`."""

    id: Optional[str] = None
    """Identifier of this book price record, used by price-history requests."""

    price: Optional[Union[int, float, str]] = None
    """Current price. American by default; an odds_format selection changes its
    representation without changing the selection.
    """

    is_main_line: Optional[bool] = None
    """Whether this is the source book's current main line for the selection."""

    updated_at: Optional[str] = None
    """UTC timestamp of the source price update."""


class PublicScheduleEventLine(Model):
    """One item of `lines` in `PublicScheduleEventParticipant`."""

    id: Optional[str] = None
    """The line's ID."""

    prices: Optional[Dict[str, PublicScheduleEventPrice]] = None
    """Prices keyed by sportsbook affiliate ID."""

    value: Optional[str] = None
    """Quoted line or selection value as a string, such as a spread handicap, total
    threshold or yes/no outcome; omitted when the market has no line value.
    """


class PublicScheduleEventParticipant(Model):
    """One item of `participants` in `PublicScheduleEventClosingMarket`."""

    id: Optional[int] = None
    """The participant's ID: the ID of a team, a player, or a result, as `type` says."""

    type: Optional[str] = None
    """Participant-kind label, such as TYPE_TEAM or TYPE_PLAYER."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    lines: Optional[List[PublicScheduleEventLine]] = None
    """The participant's lines."""


class PublicScheduleEventClosingMarket(Model):
    """One item of `closing_markets` in `PublicScheduleEventDetail`."""

    id: Optional[int] = None
    """Event-specific market record identifier; market_id identifies the shared market
    definition.
    """

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    market_description: Optional[str] = None
    """Human-readable explanation of the bet."""

    participants: Optional[List[PublicScheduleEventParticipant]] = None
    """Selections offered for this market."""


class PublicScheduleEventOpeningMarket(Model):
    """One item of `opening_markets` in `PublicScheduleEventDetail`."""

    id: Optional[int] = None
    """Event-specific market record identifier; market_id identifies the shared market
    definition.
    """

    market_id: Optional[int] = None
    """TheRundown market-definition identifier."""

    period_id: Optional[int] = None
    """Market period identifier; 0 is full game."""

    name: Optional[str] = None
    """Display name of the team, competition, book or market represented by this object.
    """

    market_description: Optional[str] = None
    """Human-readable explanation of the bet."""

    participants: Optional[List[PublicScheduleEventParticipant]] = None
    """Selections offered for this market."""


class PublicScheduleEventDetail(Model):
    """The selected public schedule entry."""

    closing_markets: Optional[List[PublicScheduleEventClosingMarket]] = None
    """Public-book main lines at close, priced from the last recorded price at or before
    kickoff; omitted while the final's line cache is not yet available.
    """

    opening_markets: Optional[List[PublicScheduleEventOpeningMarket]] = None
    """Public-book main lines at opening. NFL and regular-season NCAAF use the documented
    weekly opening anchor rather than the opening of today's main line.
    """

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    event_date: Optional[str] = None
    """Scheduled event start in UTC."""

    neutral_site: Optional[bool] = None
    """True when the game is played at a neutral site. Omitted otherwise."""

    score: Optional[Score] = None
    """Event status, scores and venue/broadcast metadata available for this snapshot."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season and fixture metadata."""


class PublicScheduleEventResponse(Model):
    """PublicScheduleEvent response."""

    meta: Optional[PublicScheduleEventMeta] = None
    """Response source, freshness, result count and diagnostic metadata."""

    list: Optional[str] = None
    """Schedule collection containing this event: upcoming or finals."""

    event: Optional[PublicScheduleEventDetail] = None
    """The selected public schedule entry."""


class PublicTournamentEvent(Model):
    """One item of `events` in `PublicTournamentResponse`."""

    event_id: Optional[str] = None
    """TheRundown event identifier."""

    event_uuid: Optional[str] = None
    """An older ID of the event. Don't use it in requests: send `event_id`."""

    sport_id: Optional[int] = None
    """TheRundown sport or league identifier; see the Sports reference."""

    event_date: Optional[str] = None
    """Scheduled event start in UTC."""

    score: Optional[Score] = None
    """Event status, scores and venue/broadcast metadata available for this snapshot."""

    teams: Optional[List[TeamNormalized]] = None
    """Teams or individual competitors associated with the event."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season and fixture metadata."""

    markets: Optional[List[Dict[str, Any]]] = None
    """Always empty: this route has no odds."""


class PublicTournamentResponse(Model):
    """PublicTournament response."""

    meta: Optional[Dict[str, Any]] = None
    """Always an empty object on this route."""

    events: Optional[List[PublicTournamentEvent]] = None
    """Tournament fixtures and score state included in the cached public schedule."""


class ScheduledEvent(Model):
    """A scheduled event, without prices."""

    id: Optional[str] = None
    """Schedule row identifier."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    event_uuid: Optional[str] = None
    """An older ID of the event. Only the V1 schedule uses it, for paging
    (`last_event_uuid`). In all other requests, send `event_id`.
    """

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    season_type: Optional[str] = None
    """Season-phase name, such as preseason, regular season or postseason."""

    season_year: Optional[int] = None
    """Year identifying the season, which can span two calendar years."""

    away_team_id: Optional[int] = None
    """The away team's ID."""

    home_team_id: Optional[int] = None
    """The home team's ID."""

    away_team: Optional[str] = None
    """Display name of the away team."""

    home_team: Optional[str] = None
    """Display name of the home team."""

    date_event: Optional[str] = None
    """Scheduled event start time in UTC."""

    neutral_site: Optional[bool] = None
    """Whether the event is listed at a neutral venue."""

    conference_competition: Optional[bool] = None
    """Whether the event is classified as a conference competition."""

    league_name: Optional[str] = None
    """Display name of the league or competition."""

    away_score: Optional[int] = None
    """Recorded away-side score."""

    home_score: Optional[int] = None
    """Recorded home-side score."""

    winner_away: Optional[int] = None
    """Same as `winner_away` on the score object."""

    winner_home: Optional[int] = None
    """Same as `winner_home` on the score object."""

    headline: Optional[str] = None
    """Event headline, when available. Omitted otherwise."""

    event_name: Optional[str] = None
    """Display title of the event."""

    game_number: Optional[int] = None
    """Game number for a true MLB doubleheader. Omitted for ordinary and standalone makeup
    games.
    """

    game_type: Optional[str] = None
    """Structured MLB doubleheader or makeup classification. Omitted for ordinary games.
    Known values: `doubleheader`, `makeup`, `doubleheader_makeup`.
    """

    broadcast: Optional[str] = None
    """Listed broadcaster or broadcast information, when available."""

    event_location: Optional[str] = None
    """Venue or event location, when supplied."""

    attendance: Optional[int] = None
    """Reported event attendance, when available."""

    pitcher_home: Optional[Pitcher] = None
    """Home starting pitcher profile, when known."""

    pitcher_away: Optional[Pitcher] = None
    """Away starting pitcher profile, when known."""

    updated_at: Optional[str] = None
    """Last update time of the event record. Omitted when unknown."""

    event_status: Optional[str] = None
    """Event status, for example `STATUS_SCHEDULED`. Omitted when empty."""

    event_status_detail: Optional[str] = None
    """Human-readable status detail. Omitted when empty."""

    away_team_detail: Optional[TeamNormalized] = None
    """The away team."""

    home_team_detail: Optional[TeamNormalized] = None
    """The home team."""


class ScheduleResponse(Model):
    """A list of scheduled events."""

    schedules: Optional[List[ScheduledEvent]] = None
    """Scheduled events matching the requested sport and window."""


class V1EventTeam(Model):
    """One item of `teams` in `V1Event`."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    team_normalized_id: Optional[int] = None
    """The team's ID in `teams_normalized`. It is the same for every sportsbook."""

    name: Optional[str] = None
    """Team or competitor display name in this event."""

    is_home: Optional[bool] = None
    """Whether this team occupies the home side of the event."""

    is_away: Optional[bool] = None
    """Whether this team occupies the away side of the event."""


class V1Moneyline(Model):
    """A moneyline in V1 format."""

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


class V1Spread(Model):
    """A spread in V1 format, with alternate spreads when there are any."""

    line_id: Optional[int] = None
    """Line identifier, as used by the V1 line routes."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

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

    date_updated: Optional[str] = None
    """Timestamp of this recorded odds update, in UTC."""

    format: Optional[str] = None
    """Odds-format name used for this V1 price record."""

    extended_spreads: Optional[List[V1Spread]] = None
    """Alternate spread quotes associated with this update, when supplied."""

    event_date: Optional[str] = None
    """Scheduled event start time, when populated."""

    period_id: Optional[int] = None
    """Period identifier for this history row, when populated."""

    period_description: Optional[str] = None
    """Human-readable period description, when populated."""

    extended_spreads_fingerprint: Optional[str] = None
    """Fingerprint of the serialized alternate-line set; null when no fingerprint is
    stored.
    """


class V1Total(Model):
    """A total in V1 format, with alternate totals when there are any."""

    line_id: Optional[int] = None
    """Line identifier, as used by the V1 line routes."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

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

    date_updated: Optional[str] = None
    """Timestamp of this recorded odds update, in UTC."""

    format: Optional[str] = None
    """Odds-format name used for this V1 price record."""

    extended_totals: Optional[List[V1Total]] = None
    """Alternate total quotes associated with this update, when supplied."""

    event_date: Optional[str] = None
    """Scheduled event start time, when populated."""

    period_id: Optional[int] = None
    """Period identifier for this history row, when populated."""

    period_description: Optional[str] = None
    """Human-readable period description, when populated."""

    extended_totals_fingerprint: Optional[str] = None
    """Fingerprint of the serialized alternate-line set; null when no fingerprint is
    stored.
    """


class V1LineTeam(Model):
    """One item of `teams` in `V1Line`."""

    team_id: Optional[int] = None
    """Team identifier returned by the team and roster endpoints."""

    team_normalized_id: Optional[int] = None
    """The team's ID in `teams_normalized`. It is the same for every sportsbook."""

    name: Optional[str] = None
    """Team or competitor display name."""

    is_home: Optional[bool] = None
    """Whether this team occupies the home side of the event."""

    is_away: Optional[bool] = None
    """Whether this team occupies the away side of the event."""


class V1Line(Model):
    """One sportsbook's line in V1 format."""

    line_id: Optional[int] = None
    """The line's ID in V1, for the V1 line history routes."""

    moneyline: Optional[V1Moneyline] = None
    """Moneyline quotes for this period. `null` when the API can't confirm which team a
    price belongs to. This can happen in college basketball games at a neutral site.
    """

    spread: Optional[V1Spread] = None
    """Spread quotes for this period. `null` when the API can't confirm which team a price
    belongs to. This can happen in college basketball games at a neutral site.
    """

    total: Optional[V1Total] = None
    """Total quotes for this period."""

    affiliate: Optional[Affiliate] = None
    """Sportsbook metadata associated with this line."""

    teams: Optional[List[V1LineTeam]] = None
    """Teams or individual competitors associated with the event or line."""

    period_id: Optional[int] = None
    """The part of the game, as a [period
    ID](https://docs.therundown.io/reference/periods). Sent with `include=all_periods`,
    but not for the full game (`0`).
    """

    period_description: Optional[str] = None
    """The name of the period, such as `PERIOD_FIRST_HALF`. Sent with
    `include=all_periods`.
    """


class V1LinePeriods(Model):
    """V1 lines by period: the full game, its parts, and in play."""

    period_full_game: Optional[V1Line] = None
    """Full game sportsbook lines; omitted when that segment has no data."""

    period_first_half: Optional[V1Line] = None
    """First half sportsbook lines; omitted when that segment has no data."""

    period_second_half: Optional[V1Line] = None
    """Second half sportsbook lines; omitted when that segment has no data."""

    period_first_period: Optional[V1Line] = None
    """First period sportsbook lines; omitted when that segment has no data."""

    period_second_period: Optional[V1Line] = None
    """Second period sportsbook lines; omitted when that segment has no data."""

    period_third_period: Optional[V1Line] = None
    """Third period sportsbook lines; omitted when that segment has no data."""

    period_fourth_period: Optional[V1Line] = None
    """Fourth period sportsbook lines; omitted when that segment has no data."""

    period_live_full_game: Optional[V1Line] = None
    """Live full game sportsbook lines; omitted when that segment has no data."""

    period_live_first_half: Optional[V1Line] = None
    """Live first half sportsbook lines; omitted when that segment has no data."""

    period_live_second_half: Optional[V1Line] = None
    """Live second half sportsbook lines; omitted when that segment has no data."""

    period_live_first_period: Optional[V1Line] = None
    """Live first period sportsbook lines; omitted when that segment has no data."""

    period_live_second_period: Optional[V1Line] = None
    """Live second period sportsbook lines; omitted when that segment has no data."""

    period_live_third_period: Optional[V1Line] = None
    """Live third period sportsbook lines; omitted when that segment has no data."""

    period_live_fourth_period: Optional[V1Line] = None
    """Live fourth period sportsbook lines; omitted when that segment has no data."""


class V1Event(Model):
    """An event in V1 format, with teams, score, and lines."""

    affiliate_deep_links: Optional[Dict[str, str]] = None
    """Navigation URLs keyed by affiliate ID (as a string). Each URL is the event's page on
    that sportsbook unless `affiliate_deep_link_types` marks it as a catalog fallback.
    Omitted when no links are available.
    """

    affiliate_deep_link_types: Optional[Dict[str, str]] = None
    """Route type for entries in `affiliate_deep_links`, keyed by affiliate ID. `catalog`
    marks a validated sportsbook catalog page used as a fallback; an affiliate ID absent
    from this map has an event-page URL.
    """

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    event_uuid: Optional[str] = None
    """An older ID of the event. Only the V1 schedule uses it, for paging
    (`last_event_uuid`). In all other requests, send `event_id`.
    """

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    event_date: Optional[str] = None
    """Scheduled event start time as supplied by the API."""

    rotation_number_away: Optional[int] = None
    """Sportsbook rotation number associated with the away side."""

    rotation_number_home: Optional[int] = None
    """Sportsbook rotation number associated with the home side."""

    score: Optional[Score] = None
    """Event score, clock and status information."""

    teams: Optional[List[V1EventTeam]] = None
    """Teams or individual competitors associated with the event or line."""

    teams_normalized: Optional[List[TeamNormalized]] = None
    """The event's teams or competitors. Their IDs are the same for every sportsbook."""

    schedule: Optional[Schedule] = None
    """Season, competition and scheduled-event metadata."""

    lines: Optional[Dict[str, V1Line]] = None
    """Lines keyed by affiliate ID."""

    line_periods: Optional[Dict[str, V1LinePeriods]] = None
    """Period-specific lines keyed by affiliate ID (when `include=all_periods`)."""

    pitcher_away: Optional[Pitcher] = None
    """Away starting pitcher profile, when known."""

    pitcher_home: Optional[Pitcher] = None
    """Home starting pitcher profile, when known."""


class V1EventsResponse(Model):
    """Events in V1 format, from a list or a request for changes."""

    meta: Optional[DeltaMeta] = None
    """Response metadata, including continuation or snapshot information when available.
    """

    events: Optional[List[V1Event]] = None
    """Event records matching the requested scope."""


class V1MoneylineHistoryPeriods(Model):
    """History rows grouped by supported period; empty period groups are omitted."""

    period_full_game: Optional[List[V1Moneyline]] = None
    """History rows for full game."""

    period_first_half: Optional[List[V1Moneyline]] = None
    """History rows for first half."""

    period_second_half: Optional[List[V1Moneyline]] = None
    """History rows for second half."""

    period_first_period: Optional[List[V1Moneyline]] = None
    """History rows for first period."""

    period_second_period: Optional[List[V1Moneyline]] = None
    """History rows for second period."""

    period_third_period: Optional[List[V1Moneyline]] = None
    """History rows for third period."""

    period_fourth_period: Optional[List[V1Moneyline]] = None
    """History rows for fourth period."""

    period_live_full_game: Optional[List[V1Moneyline]] = None
    """History rows for live full game."""


class V1LineHistoryMeta(Model):
    """Paging state of this response. Missing when the line has no rows."""

    has_more: Optional[bool] = None
    """`true` when older rows are left to read."""

    next_cursor: Optional[str] = None
    """Token for the next page. Present only when `has_more` is `true`."""


class MoneylineHistoryResponse(Model):
    """Moneyline history for one V1 line."""

    moneylines: Optional[List[V1Moneyline]] = None
    """Full-game history rows. An empty array when no row matches, for example when
    `affiliate_ids` leaves out the line's sportsbook. Left out when a grouped response
    is requested.
    """

    moneyline_periods: Optional[V1MoneylineHistoryPeriods] = None
    """History grouped by period when include=all_periods is requested."""

    meta: Optional[V1LineHistoryMeta] = None


class V1SpreadHistoryPeriods(Model):
    """History rows grouped by supported period; empty period groups are omitted."""

    period_full_game: Optional[List[V1Spread]] = None
    """History rows for full game."""

    period_first_half: Optional[List[V1Spread]] = None
    """History rows for first half."""

    period_second_half: Optional[List[V1Spread]] = None
    """History rows for second half."""

    period_first_period: Optional[List[V1Spread]] = None
    """History rows for first period."""

    period_second_period: Optional[List[V1Spread]] = None
    """History rows for second period."""

    period_third_period: Optional[List[V1Spread]] = None
    """History rows for third period."""

    period_fourth_period: Optional[List[V1Spread]] = None
    """History rows for fourth period."""

    period_live_full_game: Optional[List[V1Spread]] = None
    """History rows for live full game."""


class SpreadHistoryResponse(Model):
    """Spread history for one V1 line."""

    spreads: Optional[List[V1Spread]] = None
    """Full-game history rows. An empty array when no row matches, for example when
    `affiliate_ids` leaves out the line's sportsbook. Left out when a grouped response
    is requested.
    """

    spread_periods: Optional[V1SpreadHistoryPeriods] = None
    """History grouped by period when include=all_periods is requested."""

    meta: Optional[V1LineHistoryMeta] = None


class V1TotalHistoryPeriods(Model):
    """History rows grouped by supported period; empty period groups are omitted."""

    period_full_game: Optional[List[V1Total]] = None
    """History rows for full game."""

    period_first_half: Optional[List[V1Total]] = None
    """History rows for first half."""

    period_second_half: Optional[List[V1Total]] = None
    """History rows for second half."""

    period_first_period: Optional[List[V1Total]] = None
    """History rows for first period."""

    period_second_period: Optional[List[V1Total]] = None
    """History rows for second period."""

    period_third_period: Optional[List[V1Total]] = None
    """History rows for third period."""

    period_fourth_period: Optional[List[V1Total]] = None
    """History rows for fourth period."""

    period_live_full_game: Optional[List[V1Total]] = None
    """History rows for live full game."""


class TotalHistoryResponse(Model):
    """Total history for one V1 line."""

    totals: Optional[List[V1Total]] = None
    """Full-game history rows. An empty array when no row matches, for example when
    `affiliate_ids` leaves out the line's sportsbook. Left out when a grouped response
    is requested.
    """

    total_periods: Optional[V1TotalHistoryPeriods] = None
    """History grouped by period when include=all_periods is requested."""

    meta: Optional[V1LineHistoryMeta] = None


class V1TeamTotal(Model):
    """V1 total history row for a specific team. All V1 total fields are retained."""

    line_id: Optional[int] = None
    """Line identifier, as used by the V1 line routes."""

    event_id: Optional[str] = None
    """The event's ID. Send it unchanged in other requests."""

    sport_id: Optional[int] = None
    """Sport identifier returned by the sports directory."""

    affiliate_id: Optional[int] = None
    """Sportsbook or exchange identifier returned by the affiliates directory."""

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

    date_updated: Optional[str] = None
    """Timestamp of this recorded odds update, in UTC."""

    format: Optional[str] = None
    """Odds-format name used for this V1 price record."""

    extended_totals: Optional[List[V1Total]] = None
    """Alternate total quotes associated with this update, when supplied."""

    event_date: Optional[str] = None
    """Scheduled event start time, when populated."""

    period_id: Optional[int] = None
    """Period identifier for this history row, when populated."""

    period_description: Optional[str] = None
    """Human-readable period description, when populated."""

    extended_totals_fingerprint: Optional[str] = None
    """Fingerprint of the serialized alternate-line set; null when no fingerprint is
    stored.
    """

    team_id: Optional[int] = None
    """Team identifier whose scoring total this row prices."""


class V1TeamTotalHistoryPeriods(Model):
    """Team-total history rows grouped by supported public period name."""

    period_full_game: Optional[List[V1TeamTotal]] = None
    """Team-total rows for full game."""

    period_first_half: Optional[List[V1TeamTotal]] = None
    """Team-total rows for first half."""

    period_second_half: Optional[List[V1TeamTotal]] = None
    """Team-total rows for second half."""

    period_first_period: Optional[List[V1TeamTotal]] = None
    """Team-total rows for first period."""

    period_second_period: Optional[List[V1TeamTotal]] = None
    """Team-total rows for second period."""

    period_third_period: Optional[List[V1TeamTotal]] = None
    """Team-total rows for third period."""

    period_fourth_period: Optional[List[V1TeamTotal]] = None
    """Team-total rows for fourth period."""

    period_live_full_game: Optional[List[V1TeamTotal]] = None
    """Team-total rows for live full game."""


class TeamTotalHistoryResponse(Model):
    """Team total history for one V1 line."""

    team_totals_away: Optional[List[V1TeamTotal]] = None
    """Full-game away team-total rows; omitted when empty."""

    team_totals_home: Optional[List[V1TeamTotal]] = None
    """Full-game home team-total rows; omitted when empty."""

    team_total_periods_away: Optional[V1TeamTotalHistoryPeriods] = None
    """Away team-total history grouped by period when include=all_periods is requested.
    """

    team_total_periods_home: Optional[V1TeamTotalHistoryPeriods] = None
    """Home team-total history grouped by period when include=all_periods is requested.
    """
