from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

from simulator.circle import CircleModel, SourceSlot, TierSlot, dry_run, validate_circle
from simulator.pipeline.engine import simulate

CIRCLE_SCHEMA_PATH = (
    Path(__file__).resolve().parents[2] / "specs" / "schemas" / "circle_model.schema.json"
)


def test_src_pure_conversion_losses_and_way2_synergy_bonus(spec):
    # Same element: 0.00 conversion loss
    same = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_water"),
            elements=("elem_water",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert same["is_valid"] is True
    assert same["source_conversion_loss"] == pytest.approx(0.0)
    assert same["source_synergy_active"] is False

    # Single-element synergy (Water -> Wood): +0.05 conversion loss
    single_syn = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_water"),
            elements=("elem_wood",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert single_syn["source_conversion_loss"] == pytest.approx(0.05)
    assert single_syn["source_synergy_active"] is False

    # Counter element (Water -> Fire): +0.35 conversion loss
    counter = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_water"),
            elements=("elem_fire",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert counter["source_conversion_loss"] == pytest.approx(0.35)
    assert 0.05 <= counter["l_total"] <= 0.80  # DL1 clamp

    # Rule-Y synergy blend (Fire source -> Fire 70 / Earth 30 + Blast): +0.03 base + 0.04 Fire+Blast
    syn_match = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_earth"),
            elements=("elem_fire", "elem_earth"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    syn_mismatch = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_water"),
            elements=("elem_fire", "elem_earth"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert syn_match["source_synergy_active"] is True
    assert syn_match["source_conversion_loss"] == pytest.approx(0.0)
    assert syn_mismatch["source_synergy_active"] is False
    assert syn_mismatch["source_conversion_loss"] == pytest.approx(0.35)
    assert syn_match["dpm"] > syn_mismatch["dpm"] * 1.5


def test_src_pure_earth_pierce_way2_preserves_m9(spec):
    blast = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_earth"),
            elements=("elem_earth", "elem_fire"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        target_armor=0.0,
        spec=spec,
    )
    pierce_0 = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_earth"),
            elements=("elem_earth", "elem_fire"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_pierce", 1),
        ),
        target_armor=0.0,
        spec=spec,
    )
    blast_40 = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_earth"),
            elements=("elem_earth", "elem_fire"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        target_armor=0.40,
        spec=spec,
    )
    pierce_40 = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_earth"),
            elements=("elem_earth", "elem_fire"),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_pierce", 1),
        ),
        target_armor=0.40,
        spec=spec,
    )
    assert blast["dpm"] > pierce_0["dpm"]
    assert pierce_40["dpm"] >= blast_40["dpm"] * 1.12


def test_src_pure_character_affinity_scales_mana_generation_cost(spec):
    specialist = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_fire"),
            elements=("elem_fire",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
            character_affinity={"elem_fire": 0.85},
        ),
        spec=spec,
    )
    neutral = dry_run(
        CircleModel(
            source=SourceSlot("src_pure", 40.0, "elem_fire"),
            elements=("elem_fire",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert specialist["m_total"] < neutral["m_total"]
    assert specialist["dpm"] > neutral["dpm"]


def test_shp_beam_and_shp_shield_obey_dl1(spec):
    beam = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 30.0),
            elements=("elem_water",),
            shape=TierSlot("shp_beam", 2),
            processing=(),
            impact=TierSlot("imp_pierce", 1),
        ),
        spec=spec,
    )
    assert beam["is_valid"] is True
    assert beam["beam_line_falloff_mults"] == [1.0, 0.75, 0.55]
    assert beam["accuracy_final"] >= 0.95

    shield = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 30.0),
            elements=("elem_earth",),
            shape=TierSlot("shp_shield", 1),
            processing=(),
            impact=TierSlot("imp_blast", 1),
        ),
        spec=spec,
    )
    assert shield["is_valid"] is True
    assert shield["shield_duration_sec"] == pytest.approx(3.5)
    assert shield["barrier_value"] == pytest.approx(shield["s_final_total"] * 0.70)
    assert shield["retaliate_damage"] == pytest.approx(shield["s_final_total"] * 0.30)
    assert shield["barrier_value"] + shield["retaliate_damage"] == pytest.approx(shield["s_final_total"])


def test_prc_loop_and_split_combined_obey_dl1(spec):
    loop_only = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 30.0),
            elements=("elem_wood",),
            shape=TierSlot("shp_bolt", 1),
            processing=(TierSlot("prc_loop", 3),),
            impact=TierSlot("imp_cling", 1),
        ),
        spec=spec,
    )
    assert loop_only["is_valid"] is True
    assert loop_only["loop_pulses"] == 2
    assert loop_only["loop_total_mult"] <= 1.0

    split_and_loop = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 30.0),
            elements=("elem_water",),
            shape=TierSlot("shp_bolt", 1),
            processing=(TierSlot("prc_split", 2), TierSlot("prc_loop", 2)),
            impact=TierSlot("imp_cling", 1),
            character_level=5,
        ),
        spec=spec,
    )
    assert split_and_loop["is_valid"] is True
    assert split_and_loop["split_total_mult"] * split_and_loop["loop_total_mult"] <= 1.0


def test_prc_comp_boosts_power_shrinks_area_and_conflicts_with_prc_split(spec):
    comp_area = simulate(
        elements=("elem_fire",),
        shape="shp_area",
        shape_level=1,
        processing=(("prc_comp", 1),),
        impact="imp_blast",
        impact_level=1,
        mana_in=30.0,
        character_level=4,
        spec=spec,
    )
    plain_area = simulate(
        elements=("elem_fire",),
        shape="shp_area",
        shape_level=1,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=30.0,
        character_level=4,
        spec=spec,
    )
    assert comp_area["power_final"] > plain_area["power_final"]
    assert comp_area["area_radius_m"] == pytest.approx(plain_area["area_radius_m"] * 0.70)
    assert comp_area["load_g"] > plain_area["load_g"]

    conflict = CircleModel(
        source=SourceSlot("src_std", 30.0),
        elements=("elem_fire",),
        shape=TierSlot("shp_bolt", 1),
        processing=(TierSlot("prc_split", 1), TierSlot("prc_comp", 1)),
        impact=TierSlot("imp_blast", 1),
    )
    errors = validate_circle(conflict, spec=spec)
    assert any(
        e.category == "TYPE_COMPATIBILITY_ERROR" and e.code == "ERR_INCOMPATIBLE_SYMBOLS"
        for e in errors
    )
    assert dry_run(conflict, spec=spec)["is_valid"] is False


def test_imp_trig_and_part_b_circle_model_schema(spec):
    schema = json.loads(CIRCLE_SCHEMA_PATH.read_text(encoding="utf-8"))
    circle = CircleModel(
        circle_id="part_b_trap_slot",
        source=SourceSlot("src_pure", 30.0, "elem_wood"),
        elements=("elem_wood", "elem_water"),
        shape=TierSlot("shp_beam", 1),
        processing=(TierSlot("prc_loop", 1), TierSlot("prc_stab", 1)),
        impact=TierSlot("imp_trig", 2),
        character_level=4,
    )
    jsonschema.validate(circle.to_dict(), schema)

    res = dry_run(circle, spec=spec)
    assert res["is_valid"] is True
    assert res["trap_arm_time_sec"] == pytest.approx(0.50)
    assert res["trap_duration_sec"] == pytest.approx(10.0)  # 8.0 + 2.0 elem_wood interaction
    assert res["max_active_traps"] == 3
