from __future__ import annotations

import copy
import json
from pathlib import Path

import jsonschema
import pytest

from simulator.circle import CircleModel, SourceSlot, TierSlot, dry_run, validate_circle
from simulator.pipeline.engine import simulate

CIRCLE_SCHEMA_PATH = (
    Path(__file__).resolve().parents[2] / "specs" / "schemas" / "circle_model.schema.json"
)


def _sample_circle(**overrides) -> CircleModel:
    defaults = dict(
        circle_id="deck_slot_1",
        source=SourceSlot(symbol="src_std", mana_in=30.0, source_element=None),
        elements=("elem_water", "elem_wood"),
        shape=TierSlot("shp_bolt", 1),
        processing=(TierSlot("prc_stab", 1),),
        impact=TierSlot("imp_cling", 2),
        targeting_mode="auto_lock",
        dialect_id="dialect_harmony",
        familiarity_rank=2,
        character_level=3,
    )
    defaults.update(overrides)
    return CircleModel(**defaults)


def test_circle_model_roundtrip_matches_json_schema():
    schema = json.loads(CIRCLE_SCHEMA_PATH.read_text(encoding="utf-8"))
    circle = _sample_circle(
        character_affinity={"elem_water": 0.9, "elem_wood": 1.0},
        available_symbols=("src_std", "elem_water", "elem_wood", "shp_bolt", "prc_stab", "imp_cling"),
    )

    payload = circle.to_json()
    parsed_dict = json.loads(payload)
    jsonschema.validate(parsed_dict, schema)

    restored = CircleModel.from_json(payload)
    assert restored == circle
    assert restored.to_dict() == circle.to_dict()


def test_circle_schema_rejects_unknown_field():
    schema = json.loads(CIRCLE_SCHEMA_PATH.read_text(encoding="utf-8"))
    bad = _sample_circle().to_dict()
    bad["unexpected_ui_flag"] = True

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)


def test_structural_signature_tracks_ring_structure_not_runtime_state():
    base = _sample_circle()
    same_structure_diff_runtime = _sample_circle(
        circle_id="deck_slot_2",
        source=SourceSlot(symbol="src_std", mana_in=20.0),
        familiarity_rank=5,
        character_level=6,
    )
    swapped_blend_order = _sample_circle(elements=("elem_wood", "elem_water"))
    diff_processing_order = _sample_circle(
        processing=(TierSlot("prc_stab", 1), TierSlot("prc_split", 1))
    )
    same_processing_reordered = _sample_circle(
        processing=(TierSlot("prc_split", 1), TierSlot("prc_stab", 1))
    )

    assert base.structural_signature() == same_structure_diff_runtime.structural_signature()
    assert base.structural_signature() != swapped_blend_order.structural_signature()
    assert diff_processing_order.structural_signature() == same_processing_reordered.structural_signature()


def test_dry_run_exposes_all_spec_required_outputs_and_matches_simulate(spec):
    circle = _sample_circle()
    result = dry_run(circle, target_element="elem_fire", target_armor=0.25, spec=spec)
    sim = simulate(
        elements=circle.elements,
        shape=circle.shape.symbol,
        shape_level=circle.shape.level,
        processing=tuple((slot.symbol, slot.level) for slot in circle.processing),
        impact=circle.impact.symbol,
        impact_level=circle.impact.level,
        mana_in=circle.source.mana_in,
        character_level=circle.character_level,
        dialect_id=circle.dialect_id,
        familiarity_rank=circle.familiarity_rank,
        target_element="elem_fire",
        target_armor=0.25,
        targeting_mode=circle.targeting_mode,
        spec=spec,
    )

    required_keys = set(spec["config"]["dry_run_ui_spec"]["required_outputs"])
    assert required_keys.issubset(result.keys())
    assert result["is_valid"] is True
    assert result["errors"] == []
    assert result["m_in"] == pytest.approx(sim["mana_in"])
    assert result["m_total"] == pytest.approx(sim["mana_total"])
    assert result["l_total"] == pytest.approx(sim["loss_total"])
    assert result["m_rem"] == pytest.approx(sim["mana_remaining"])
    assert result["load_g"] == pytest.approx(sim["load_g"])
    assert result["capacity_cp"] == pytest.approx(sim["capacity_cp"])
    assert result["load_ratio_u"] == pytest.approx(sim["load_ratio_u"])
    assert result["s_final_total"] == pytest.approx(sim["s_final_total"])
    assert result["dpm"] == pytest.approx(sim["dpm"])
    assert result["dps_effective"] == pytest.approx(sim["dps_effective"])
    assert result["s_per_tick"] == pytest.approx(sim["s_final_total"] / sim["dot_ticks"])
    assert result["radicals"]


@pytest.mark.parametrize(
    ("mutator", "expected_category", "expected_code"),
    [
        (lambda d: d.pop("shape"), "SYNTAX_ERROR", "ERR_MISSING_REQUIRED_TIER"),
        (
            lambda d: d["shape"].update({"symbol": "imp_blast"}),
            "SYNTAX_ERROR",
            "ERR_INVALID_TIER_ORDER",
        ),
        (
            lambda d: d.update(
                {"processing": [{"symbol": "prc_split", "level": 1}, {"symbol": "prc_split", "level": 2}]}
            ),
            "SYNTAX_ERROR",
            "ERR_DUPLICATE_TIER4_SYMBOL",
        ),
        (
            lambda d: d.update(
                {
                    "processing": [
                        {"symbol": "prc_split", "level": 1},
                        {"symbol": "prc_stab", "level": 1},
                        {"symbol": "prc_stab", "level": 2},
                    ]
                }
            ),
            "SYNTAX_ERROR",
            "ERR_EXCEED_MAX_TIER4",
        ),
        (
            lambda d: d["impact"].update({"level": 4}),
            "SYNTAX_ERROR",
            "ERR_INVALID_REFINEMENT_LEVEL",
        ),
        (
            lambda d: d["impact"].update({"symbol": "imp_unknown"}),
            "TYPE_COMPATIBILITY_ERROR",
            "ERR_TYPE_MISMATCH",
        ),
        (
            lambda d: d.update({"elements": ["elem_fire", "elem_fire"]}),
            "TYPE_COMPATIBILITY_ERROR",
            "ERR_DUPLICATE_BLEND_ELEMENT",
        ),
        (
            lambda d: d["source"].update({"mana_in": 5.0}),
            "RESOURCE_LIMIT_ERROR",
            "ERR_MANA_OUT_OF_RANGE",
        ),
        (
            lambda d: (d["source"].update({"mana_in": 40.0}), d.update({"character_level": 1})),
            "RESOURCE_LIMIT_ERROR",
            "ERR_EXCEED_LEVEL_MANA_CAP",
        ),
    ],
)
def test_validate_circle_covers_syntax_type_and_resource_errors(
    spec, mutator, expected_category, expected_code
):
    raw = _sample_circle().to_dict()
    mutator(raw)
    errors = validate_circle(raw, spec=spec)
    assert any(e.category == expected_category and e.code == expected_code for e in errors)

    out = dry_run(raw, spec=spec)
    assert out["is_valid"] is False
    assert any(e["code"] == expected_code for e in out["errors"])


def test_validate_circle_detects_incompatible_symbols_from_spec(spec):
    custom_spec = copy.deepcopy(spec)
    for sym in custom_spec["symbols"]:
        if sym["id"] == "shp_bolt":
            sym["incompatible_with"] = ["imp_cling"]
            break

    errors = validate_circle(_sample_circle(), spec=custom_spec)
    assert any(
        e.category == "TYPE_COMPATIBILITY_ERROR" and e.code == "ERR_INCOMPATIBLE_SYMBOLS"
        for e in errors
    )


def test_available_symbols_filter_enforces_roguelike_unlocks(spec):
    locked_circle = _sample_circle(
        available_symbols=("src_std", "elem_water", "shp_bolt", "imp_blast")
    )
    errors = validate_circle(locked_circle, spec=spec)
    missing_codes = [e for e in errors if e.code == "ERR_SYMBOL_NOT_UNLOCKED"]
    assert len(missing_codes) == 3  # elem_wood, prc_stab, imp_cling

    unlocked_circle = _sample_circle(
        available_symbols=("src_std", "elem_water", "elem_wood", "shp_bolt", "prc_stab", "imp_cling")
    )
    assert validate_circle(unlocked_circle, spec=spec) == []


def test_dry_run_emits_all_four_warning_flags(spec):
    # Heavy area + split + blast circle with counter blend to trigger all 4 warnings without shattering
    circle = CircleModel(
        source=SourceSlot(symbol="src_std", mana_in=40.0),
        elements=("elem_fire", "elem_water"),
        shape=TierSlot("shp_area", 3),
        processing=(TierSlot("prc_split", 2),),
        impact=TierSlot("imp_blast", 3),
        targeting_mode="auto_lock",
        dialect_id="dialect_harmony",
        character_level=5,
    )
    result = dry_run(circle, spec=spec)
    assert "WARN_INTERRUPT_RISK_ABOVE_1_75S" in result["warnings"]
    assert "WARN_OVERLOAD_U_ABOVE_1_00" in result["warnings"]
    assert "WARN_LOW_MANA_EFFICIENCY" in result["warnings"]
    assert "WARN_AREA_SPLIT_OVERLAP_CAPPED" in result["warnings"]
