"""The response and request models: lenient parsing, aliases and the fallback parser."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import pytest
from pydantic import BaseModel, ValidationError

import therundown
from therundown import Model
from therundown import models as models_module
from therundown import types as types_module
from therundown._parse import parse_as
from therundown.models import (
    FuturesEvent,
    FuturesEventsResponse,
    MarketDefinition,
    ParlayBookRequest,
    ParlayLegRequest,
    PublicScheduleMeta,
    PublicScheduleResponse,
    Sport,
    SportsResponse,
)

# ---- lenient models ----------------------------------------------------------------------------


def test_every_model_derives_from_the_shared_base() -> None:
    assert issubclass(Sport, Model)
    assert issubclass(ParlayBookRequest, Model)
    assert issubclass(Model, BaseModel)
    assert Model.model_config["extra"] == "allow"


def test_unknown_fields_are_kept() -> None:
    sport = Sport.model_validate({"sport_id": 4, "sport_name": "NBA", "brand_new": {"a": [1, 2]}})
    assert sport.sport_id == 4
    assert sport.brand_new == {"a": [1, 2]}  # type: ignore[attr-defined]
    assert sport.model_extra == {"brand_new": {"a": [1, 2]}}


def test_unknown_fields_in_nested_models_are_kept() -> None:
    response = SportsResponse.model_validate({"sports": [{"sport_id": 1, "x": "y"}], "page": 2})
    assert response.sports is not None
    assert response.sports[0].model_extra == {"x": "y"}
    assert response.model_extra == {"page": 2}


def test_unknown_fields_survive_a_dump() -> None:
    raw = {"sports": [{"sport_id": 1, "x": "y"}], "page": 2}
    response = SportsResponse.model_validate(raw)
    assert response.model_dump(mode="json", by_alias=True, exclude_unset=True) == raw


def test_a_number_where_a_string_is_expected_is_accepted() -> None:
    meta = PublicScheduleMeta.model_validate({"as_of": 1796558400, "timezone": 5.5})
    assert meta.as_of == "1796558400"
    assert meta.timezone == "5.5"


def test_a_string_number_where_an_int_is_expected_is_accepted() -> None:
    sport = Sport.model_validate({"sport_id": "4"})
    assert sport.sport_id == 4


def test_missing_fields_default_to_none() -> None:
    sport = Sport.model_validate({})
    assert sport.sport_id is None
    assert sport.sport_name is None


def test_models_can_be_built_from_python_names() -> None:
    sport = Sport(sport_id=4, sport_name="NBA")
    assert sport.model_dump(exclude_none=True) == {"sport_id": 4, "sport_name": "NBA"}


def test_protected_namespace_names_are_not_a_problem() -> None:
    # The base class turns the protected `model_` namespace off, so such a field can exist.
    assert Model.model_config["protected_namespaces"] == ()


# ---- keyword aliases -----------------------------------------------------------------------------


def test_class_field_uses_a_trailing_underscore_with_an_alias() -> None:
    field = MarketDefinition.model_fields["class_"]
    assert field.alias == "class"
    market = MarketDefinition.model_validate({"class": "special", "market_id": 1})
    assert market.class_ == "special"
    assert "class" not in (market.model_extra or {})


def test_from_field_uses_a_trailing_underscore_with_an_alias() -> None:
    assert PublicScheduleMeta.model_fields["from_"].alias == "from"
    meta = PublicScheduleMeta.model_validate({"from": "2026-12-06", "to": "2026-12-13"})
    assert meta.from_ == "2026-12-06"
    assert meta.to == "2026-12-13"


def test_alias_fields_can_be_filled_by_python_name_too() -> None:
    assert MarketDefinition(class_="special").class_ == "special"
    assert PublicScheduleMeta(from_="2026-12-06").from_ == "2026-12-06"
    assert MarketDefinition.model_validate({"class_": "x"}).class_ == "x"


def test_dump_by_alias_restores_wire_names() -> None:
    market = MarketDefinition.model_validate({"class": "special", "market_id": 1})
    assert market.model_dump(by_alias=True, exclude_none=True) == {
        "class": "special",
        "market_id": 1,
    }
    assert market.model_dump(exclude_none=True) == {"class_": "special", "market_id": 1}
    meta = PublicScheduleMeta.model_validate({"from": "a"})
    assert meta.model_dump(mode="json", by_alias=True, exclude_unset=True) == {"from": "a"}
    assert meta.model_dump_json(by_alias=True, exclude_unset=True) == '{"from":"a"}'


def test_aliased_fields_work_inside_nested_responses() -> None:
    response = PublicScheduleResponse.model_validate({"meta": {"from": "2026-12-06"}})
    assert response.meta is not None
    assert response.meta.from_ == "2026-12-06"


# ---- the fallback parser ---------------------------------------------------------------------------


def test_parse_as_any_returns_the_data_untouched() -> None:
    data = {"a": [1, 2]}
    assert parse_as(Any, data) is data
    assert parse_as(None, data) is data


def test_parse_as_builds_models_from_valid_data() -> None:
    result = parse_as(SportsResponse, {"sports": [{"sport_id": 4}]})
    assert isinstance(result, SportsResponse)
    assert result.sports is not None and result.sports[0].sport_id == 4


def test_parse_as_falls_back_for_a_string_where_an_object_is_expected() -> None:
    result = parse_as(FuturesEventsResponse, {"meta": "oops", "events": [{"event_id": "a"}]})
    assert isinstance(result, FuturesEventsResponse)
    assert result.meta == "oops"
    assert result.events is not None
    assert isinstance(result.events[0], FuturesEvent)
    assert result.events[0].event_id == "a"


def test_parse_as_fallback_keeps_unknown_fields_and_aliases() -> None:
    result = parse_as(
        PublicScheduleResponse,
        {"meta": {"from": "2026-12-06", "extra": 1}, "upcoming": "not a list", "other": True},
    )
    assert isinstance(result, PublicScheduleResponse)
    assert isinstance(result.meta, PublicScheduleMeta)
    assert result.meta.from_ == "2026-12-06"
    assert result.meta.model_extra == {"extra": 1}
    assert result.upcoming == "not a list"
    assert result.other is True  # type: ignore[attr-defined]


def test_parse_as_fallback_builds_nested_lists_of_models() -> None:
    result = parse_as(
        SportsResponse, {"sports": [{"sport_id": 1, "sport_name": ["bad"]}, {"sport_id": 2}]}
    )
    assert isinstance(result, SportsResponse)
    assert result.sports is not None
    assert [type(item) for item in result.sports] == [Sport, Sport]
    assert result.sports[0].sport_name == ["bad"]
    assert result.sports[1].sport_id == 2


def test_parse_as_fallback_for_list_and_dict_types() -> None:
    listed = parse_as(List[Sport], [{"sport_id": 1, "sport_name": {"x": 1}}, {"sport_id": 2}])
    assert [type(item) for item in listed] == [Sport, Sport]
    mapped = parse_as(Dict[str, Sport], {"a": {"sport_id": 1, "sport_name": {"x": 1}}})
    assert isinstance(mapped["a"], Sport)
    optional = parse_as(Optional[Sport], {"sport_id": 1, "sport_name": {"x": 1}})
    assert isinstance(optional, Sport)


def test_parse_as_never_raises_on_shapes_it_cannot_hold() -> None:
    for data in ("garbage", 5, None, [1, 2, 3], {"sports": 5}, [], {}):
        parse_as(SportsResponse, data)
        parse_as(List[Sport], data)
        parse_as(Dict[str, Sport], data)


def test_parse_as_returns_non_object_data_as_it_came() -> None:
    assert parse_as(SportsResponse, "garbage") == "garbage"
    assert parse_as(SportsResponse, [1, 2]) == [1, 2]


def test_parse_as_logs_the_fallback_at_debug_level(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG, logger="therundown"):
        parse_as(FuturesEventsResponse, {"meta": "oops"})
    assert any("unvalidated" in record.getMessage() for record in caplog.records)
    caplog.clear()
    with caplog.at_level(logging.DEBUG, logger="therundown"):
        parse_as(FuturesEventsResponse, {"events": []})
    assert caplog.records == []


async def test_a_response_of_the_wrong_shape_still_returns_a_result(make_driver: Any) -> None:
    from conftest import json_response

    driver = make_driver([json_response({"meta": "oops", "events": [{"event_id": "a"}]})])
    result = await driver.call("futures.list", 4)
    assert result.response.status == 200
    assert isinstance(result.data, FuturesEventsResponse)
    assert result.data.events is not None and result.data.events[0].event_id == "a"


# ---- exports ---------------------------------------------------------------------------------------


def test_models_all_is_importable() -> None:
    assert len(models_module.__all__) > 100
    assert len(set(models_module.__all__)) == len(models_module.__all__)
    for name in models_module.__all__:
        assert hasattr(models_module, name), name


def test_models_all_names_are_models() -> None:
    for name in models_module.__all__:
        assert issubclass(getattr(models_module, name), BaseModel), name


def test_types_all_is_importable() -> None:
    assert len(types_module.__all__) > 5
    assert len(set(types_module.__all__)) == len(types_module.__all__)
    for name in types_module.__all__:
        assert hasattr(types_module, name), name


def test_star_imports_work() -> None:
    namespace: Dict[str, Any] = {}
    exec("from therundown.models import *\nfrom therundown.types import *", namespace)
    assert namespace["Sport"] is Sport
    assert "OddsFormat" in namespace


def test_top_level_model_export() -> None:
    assert therundown.Model is Model
    assert therundown.models is models_module
    assert therundown.types is types_module


# ---- request models --------------------------------------------------------------------------------


def test_parlay_request_requires_legs() -> None:
    with pytest.raises(ValidationError) as info:
        ParlayBookRequest.model_validate({})
    assert info.value.errors()[0]["loc"] == ("legs",)
    with pytest.raises(ValidationError):
        ParlayBookRequest()  # type: ignore[call-arg]


def test_parlay_leg_requires_event_id_and_market_id() -> None:
    with pytest.raises(ValidationError) as info:
        ParlayLegRequest.model_validate({})
    assert {error["loc"] for error in info.value.errors()} == {("event_id",), ("market_id",)}
    with pytest.raises(ValidationError):
        ParlayLegRequest.model_validate({"event_id": "e"})
    with pytest.raises(ValidationError):
        ParlayLegRequest.model_validate({"market_id": 1})


def test_parlay_leg_does_not_require_period_id() -> None:
    leg = ParlayLegRequest.model_validate({"event_id": "e", "market_id": 1})
    assert leg.period_id is None
    assert leg.model_dump(exclude_none=True) == {"event_id": "e", "market_id": 1}
    assert "period_id" not in ParlayLegRequest.model_json_schema()["required"]
    assert set(ParlayLegRequest.model_json_schema()["required"]) == {"event_id", "market_id"}


def test_parlay_request_with_nested_legs() -> None:
    request = ParlayBookRequest.model_validate(
        {
            "legs": [
                {"event_id": "e1", "market_id": 1},
                {"event_id": "e2", "market_id": 2, "period_id": 0},
            ],
            "affiliate_ids": [19, 23],
            "limit": 10,
        }
    )
    assert [leg.event_id for leg in request.legs] == ["e1", "e2"]
    assert request.legs[1].period_id == 0
    assert request.affiliate_ids == [19, 23]
    assert request.limit == 10


def test_parlay_request_keeps_unknown_fields_in_the_body() -> None:
    request = ParlayBookRequest.model_validate(
        {"legs": [{"event_id": "e", "market_id": 1, "future": "x"}], "novel": 1}
    )
    dumped = request.model_dump(mode="json", by_alias=True, exclude_none=True)
    assert dumped == {"legs": [{"event_id": "e", "market_id": 1, "future": "x"}], "novel": 1}


def test_parlay_leg_rejects_a_bad_type_for_a_required_field() -> None:
    with pytest.raises(ValidationError):
        ParlayLegRequest.model_validate({"event_id": "e", "market_id": "not a number"})
