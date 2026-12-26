"""The models take what the API sends, whatever it is."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import pytest
from pydantic import ValidationError

from conftest import dump
from therundown import Model, models, types
from therundown._parse import parse_as
from therundown.models import (
    MarketDefinition,
    ParlayBookRequest,
    PublicScheduleMeta,
    PublicScheduleResponse,
    Sport,
    SportsResponse,
)


def test_a_model_keeps_what_it_does_not_know():
    raw = {"sports": [{"sport_id": 1, "new": {"a": [1, 2]}}], "page": 2}
    response = SportsResponse.model_validate(raw)
    assert response.sports[0].new == {"a": [1, 2]}
    assert response.sports[0].sport_name is None
    assert dump(response) == raw


def test_numbers_and_text_stand_in_for_each_other():
    assert PublicScheduleMeta(as_of=1796558400, timezone=5.5).timezone == "5.5"
    assert Sport(sport_id="4").sport_id == 4


def test_a_field_named_like_a_python_word():
    for market in (MarketDefinition(class_="x"), MarketDefinition.model_validate({"class": "x"})):
        assert market.model_dump(exclude_unset=True) == {"class_": "x"}
        assert dump(market) == {"class": "x"}


BAD = {"sport_id": {"not": "a number"}, "sport_name": "NBA"}


@pytest.mark.parametrize(
    "kind, data, sport",
    [
        (Sport, BAD, lambda out: out),
        (Optional[Sport], BAD, lambda out: out),
        (List[Sport], [{"sport_id": 1}, BAD], lambda out: out[1]),
        (Dict[str, Sport], {"a": BAD}, lambda out: out["a"]),
        (SportsResponse, {"sports": [BAD], "page": 2}, lambda out: out.sports[0]),
    ],
)
def test_data_that_does_not_fit_is_still_returned(caplog, kind, data, sport):
    caplog.set_level(logging.DEBUG, logger="therundown")
    parsed = parse_as(kind, data)
    assert type(sport(parsed)) is Sport
    assert dump(parsed) == data
    assert "using it unvalidated" in caplog.text


def test_data_of_another_shape_is_returned_as_it_came(caplog):
    caplog.set_level(logging.DEBUG, logger="therundown")
    for data in ("text", 5, None, [1, 2], {"sports": 5}):
        for kind in (SportsResponse, List[Sport], Dict[str, Sport]):
            assert dump(parse_as(kind, data)) == data
    caplog.clear()
    data = {"sports": []}
    assert parse_as(Any, data) is parse_as(None, data) is data
    assert dump(parse_as(SportsResponse, data)) == data
    assert caplog.text == ""


def test_the_fallback_reads_aliases():
    data = {"meta": {"from": "2026-12-06"}, "upcoming": "not a list"}
    parsed = parse_as(PublicScheduleResponse, data)
    assert (parsed.meta.from_, parsed.upcoming) == ("2026-12-06", "not a list")


@pytest.mark.parametrize(
    "body, missing",
    [
        ({}, {("legs",)}),
        ({"legs": [{}]}, {("legs", 0, "event_id"), ("legs", 0, "market_id")}),
        ({"legs": [{"event_id": "e", "market_id": "x"}]}, {("legs", 0, "market_id")}),
    ],
)
def test_a_request_needs_its_required_fields(body, missing):
    with pytest.raises(ValidationError) as info:
        ParlayBookRequest.model_validate(body)
    assert {error["loc"] for error in info.value.errors()} == missing


def test_everything_listed_exists():
    for module, count in ((models, 100), (types, 5)):
        assert len(set(module.__all__)) == len(module.__all__) > count
        assert all(hasattr(module, name) for name in module.__all__)
    assert all(issubclass(getattr(models, name), Model) for name in models.__all__)


def test_player_game_stat_response_reads_did_not_play():
    dnp = models.PlayerGameStatResponse.model_validate(
        {"did_not_play": True, "dnp_reason": "COACH'S DECISION", "stats": []}
    )
    assert dnp.did_not_play is True
    assert dnp.dnp_reason == "COACH'S DECISION"
    played = models.PlayerGameStatResponse.model_validate({"stats": []})
    assert played.did_not_play is None
    assert played.dnp_reason is None
