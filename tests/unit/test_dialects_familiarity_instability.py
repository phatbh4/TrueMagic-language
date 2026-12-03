from __future__ import annotations

import pytest

from simulator.circle import CircleModel, SourceSlot, TierSlot, dry_run
from simulator.pipeline.engine import simulate


def test_dialects_apply_cast_capacity_power_and_blend_loss_rules(spec):
    common = dict(
        elements=("elem_water", "elem_wood"),
        shape="shp_bolt",
        shape_level=2,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=30.0,
        character_level=3,
        familiarity_rank=0,
        spec=spec,
    )
    harmony = simulate(dialect_id="dialect_harmony", **common)
    swift = simulate(dialect_id="dialect_swift", **common)
    ritual = simulate(dialect_id="dialect_ritual", **common)

    # T_charge = 0.010 * (30 - 20) = 0.10s is added AFTER dialect cast multiplier
    t_charge = harmony["mana_charge_time_sec"]
    assert t_charge == pytest.approx(0.10)
    raw_cast = harmony["cast_time_sec"] - t_charge
    assert swift["cast_time_sec"] == pytest.approx(raw_cast * 0.88 + t_charge)
    assert ritual["cast_time_sec"] == pytest.approx(raw_cast * 1.15 + t_charge)

    # Capacity multiplier relative to Cp_raw (harmony = 1.05, swift = 0.90, ritual = 1.15)
    cp_raw = harmony["capacity_cp"] / 1.05
    assert swift["capacity_cp"] == pytest.approx(cp_raw * 0.90)
    assert ritual["capacity_cp"] == pytest.approx(cp_raw * 1.15)

    # Power bonus delta: swift -0.04, ritual +0.05 relative to harmony (0.00)
    assert swift["power_final"] == pytest.approx(harmony["power_final"] - 0.04)
    assert ritual["power_final"] == pytest.approx(harmony["power_final"] + 0.05)

    # Harmony blend_loss_reduction (-0.02) applies on 2-element blend, NOT on single element
    assert harmony["loss_total"] == pytest.approx(swift["loss_total"] - 0.02)

    single_common = dict(common, elements=("elem_water",))
    single_harmony = simulate(dialect_id="dialect_harmony", **single_common)
    single_swift = simulate(dialect_id="dialect_swift", **single_common)
    assert single_harmony["loss_total"] == pytest.approx(single_swift["loss_total"])


def test_familiarity_ranks_0_to_5_scale_cast_time_and_capacity(spec):
    results = [
        simulate(
            elements=("elem_fire",),
            shape="shp_bolt",
            shape_level=2,
            processing=(),
            impact="imp_blast",
            impact_level=2,
            mana_in=30.0,
            character_level=3,
            dialect_id="dialect_harmony",
            familiarity_rank=rank,
            spec=spec,
        )
        for rank in range(6)
    ]

    t_charge = results[0]["mana_charge_time_sec"]
    raw_cast_rank0 = results[0]["cast_time_sec"] - t_charge
    base_cp_rank0 = results[0]["capacity_cp"]

    for rank, res in enumerate(results):
        expected_cast = raw_cast_rank0 * (1.0 - 0.015 * rank) + t_charge
        expected_cp = base_cp_rank0 + (0.25 * rank) * 1.05  # dialect_harmony capacity_mult
        assert res["cast_time_sec"] == pytest.approx(expected_cast)
        assert res["capacity_cp"] == pytest.approx(expected_cp)

    # Rank 5 hits exact configured caps: -7.5% raw cast time, +1.25 Cp_raw
    assert results[5]["cast_time_sec"] == pytest.approx(raw_cast_rank0 * (1.0 - 0.075) + t_charge)
    assert results[5]["capacity_cp"] == pytest.approx(base_cp_rank0 + 1.25 * 1.05)

    with pytest.raises(ValueError):
        simulate(
            elements=("elem_fire",),
            shape="shp_bolt",
            shape_level=1,
            processing=(),
            impact="imp_blast",
            impact_level=1,
            familiarity_rank=6,
            spec=spec,
        )


def test_all_four_instability_tiers_and_overload_shatter(spec):
    # Tier 0: INSTAB_STABLE (U <= 0.70)
    t0 = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 20.0),
            elements=("elem_water",),
            shape=TierSlot("shp_bolt", 1),
            processing=(),
            impact=TierSlot("imp_cling", 1),
            character_level=3,
        ),
        spec=spec,
    )
    assert 0.0 <= t0["load_ratio_u"] <= 0.70
    assert t0["instability_tier"] == 0
    assert t0["instability_id"] == "INSTAB_STABLE"
    assert t0["instability_visual_state"] == "steady_glow"
    assert t0["backlash_damage_ratio"] == 0.0
    assert t0["backlash_damage"] == 0.0
    assert t0["is_valid"] is True

    # Tier 1: INSTAB_RESONANT (0.70 < U <= 1.00)
    t1 = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 35.0),
            elements=("elem_fire",),
            shape=TierSlot("shp_area", 2),
            processing=(),
            impact=TierSlot("imp_blast", 2),
            character_level=3,
        ),
        spec=spec,
    )
    assert 0.70 < t1["load_ratio_u"] <= 1.00
    assert t1["instability_tier"] == 1
    assert t1["instability_id"] == "INSTAB_RESONANT"
    assert t1["instability_visual_state"] == "bright_pulse"
    assert t1["backlash_damage_ratio"] == 0.0
    assert "WARN_OVERLOAD_U_ABOVE_1_00" not in t1["warnings"]

    # Tier 2: INSTAB_OVERLOADED (1.00 < U <= 1.25)
    t2_circle = CircleModel(
        source=SourceSlot("src_std", 40.0),
        elements=("elem_fire", "elem_water"),
        shape=TierSlot("shp_area", 2),
        processing=(TierSlot("prc_split", 1),),
        impact=TierSlot("imp_blast", 2),
        character_level=3,
    )
    t2 = dry_run(t2_circle, spec=spec)
    assert 1.00 < t2["load_ratio_u"] <= 1.25
    assert t2["instability_tier"] == 2
    assert t2["instability_id"] == "INSTAB_OVERLOADED"
    assert t2["instability_visual_state"] == "flicker_sparks"
    assert t2["backlash_damage_ratio"] == pytest.approx(0.05)
    assert t2["backlash_damage"] == pytest.approx(40.0 * 0.05)
    assert "WARN_OVERLOAD_U_ABOVE_1_00" in t2["warnings"]
    assert t2["is_valid"] is True

    # Compare same circle at higher character level (Tier 1) to verify exact Tier 2 penalties (+5% loss, -5% acc)
    t2_as_stable = dry_run(
        CircleModel(
            source=t2_circle.source,
            elements=t2_circle.elements,
            shape=t2_circle.shape,
            processing=t2_circle.processing,
            impact=t2_circle.impact,
            character_level=10,
        ),
        spec=spec,
    )
    assert t2_as_stable["instability_tier"] in (0, 1)
    assert t2["l_total"] == pytest.approx(t2_as_stable["l_total"] + 0.05)
    assert t2["accuracy_final"] == pytest.approx(t2_as_stable["accuracy_final"] - 0.05)

    # Tier 3: INSTAB_CRITICAL (1.25 < U <= 1.50)
    t3_circle = CircleModel(
        source=SourceSlot("src_std", 40.0),
        elements=("elem_fire", "elem_water"),
        shape=TierSlot("shp_area", 3),
        processing=(TierSlot("prc_split", 2),),
        impact=TierSlot("imp_blast", 3),
        character_level=4,
    )
    t3 = dry_run(t3_circle, spec=spec)
    assert 1.25 < t3["load_ratio_u"] <= 1.50
    assert t3["instability_tier"] == 3
    assert t3["instability_id"] == "INSTAB_CRITICAL"
    assert t3["instability_visual_state"] == "fracture_red_arc"
    assert t3["backlash_damage_ratio"] == pytest.approx(0.15)
    assert t3["backlash_damage"] == pytest.approx(40.0 * 0.15)
    assert t3["is_valid"] is True

    # Shatter: U > 1.50 -> ERR_CRITICAL_OVERLOAD_SHATTER, s_final_total == 0
    shattered = dry_run(
        CircleModel(
            source=SourceSlot("src_std", 46.0),
            elements=("elem_fire", "elem_water"),
            shape=TierSlot("shp_area", 3),
            processing=(TierSlot("prc_split", 3),),
            impact=TierSlot("imp_blast", 3),
            character_level=3,
        ),
        spec=spec,
    )
    assert shattered["load_ratio_u"] > 1.50
    assert shattered["overload_shattered"] is True
    assert shattered["s_final_total"] == 0.0
    assert shattered["is_valid"] is False
    assert any(e["code"] == "ERR_CRITICAL_OVERLOAD_SHATTER" for e in shattered["errors"])
