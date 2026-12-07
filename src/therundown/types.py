# Generated from the OpenAPI file by codegen/generate.py. Change the generator or naming.yaml, not this file.
"""The values the API accepts for parameters that take one of a fixed set."""

from __future__ import annotations

from typing import Literal

__all__ = [
    "DateFormat",
    "OddsFormat",
    "ParticipantType",
    "LineScope",
    "EventInclude",
    "Period",
    "AffiliateInclude",
    "V1EventInclude",
    "LineInclude",
    "SortOrder",
    "ScheduleInclude",
    "V1EventsInclude",
    "TotalSide",
    "DevigMethod",
    "VenueType",
    "DislocationSort",
    "PromotionType",
    "PromotionStatusFilter",
]

DateFormat = Literal["iso8601", "epoch"]

OddsFormat = Literal["american", "decimal", "fractional", "probability"]

ParticipantType = Literal["TYPE_TEAM", "TYPE_PLAYER", "TYPE_RESULT"]

LineScope = Literal["all", "main"]

EventInclude = Literal["teams", "all_periods"]

Period = Literal[
    "period_full_game",
    "period_first_half",
    "period_second_half",
    "period_first_period",
    "period_second_period",
    "period_third_period",
    "period_fourth_period",
    "period_live_full_game",
    "period_live_first_half",
    "period_live_second_half",
    "period_live_first_period",
    "period_live_second_period",
    "period_live_third_period",
    "period_live_fourth_period",
]

AffiliateInclude = Literal["regions", "sports"]

V1EventInclude = Literal["all_periods", "teams", "scores", "score"]

LineInclude = Literal["all_periods"]

SortOrder = Literal["asc", "desc"]

ScheduleInclude = Literal["teams"]

V1EventsInclude = Literal["all_periods", "teams"]

TotalSide = Literal["over", "under"]

DevigMethod = Literal["power", "multiplicative", "shin", "curve"]

VenueType = Literal["exchange", "sportsbook", "all"]

DislocationSort = Literal["edge", "ev", "profit"]

PromotionType = Literal["boost", "sgp_boost", "profit_boost"]

PromotionStatusFilter = Literal["active", "suspended", "expired", "all"]
