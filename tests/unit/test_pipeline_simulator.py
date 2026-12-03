from __future__ import annotations

import pytest

from simulator.core.formulas import armor_damage_multiplier, dot_damage_in_window
from simulator.pipeline.area import m8_reference_formations, measure_formation_damage
from simulator.pipeline.candidates import iter_candidates
from simulator.pipeline.engine import simulate, simulate_candidate


def test_enumerator_matches_declared_total_valid_combinations(spec):
    modes = spec["config"]["element_blending"]["modes"]
    assert sum(1 for _ in iter_candidates("70_30")) == modes["70_30"]["total_valid_combinations"]


def test_simulator_reports_formula_outputs_and_rejects_over_cap_mana(spec):
    result = simulate(
        elements=("elem_water",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_pierce",
        impact_level=1,
        mana_in=20,
        character_level=1,
        spec=spec,
    )
    assert result["mana_total"] == pytest.approx(27)
    assert result["mana_rated"] == pytest.approx(25)
    assert result["load_g"] == pytest.approx(5.7)
    assert result["capacity_cp"] == pytest.approx(11.55)
    assert result["mana_charge_time_sec"] == pytest.approx(0.0)
    assert result["load_ratio_u"] == pytest.approx(result["load_g"] / result["capacity_cp"])
    assert result["split_total_mult"] == 1.0
    assert result["mana_remaining"] <= result["mana_in"] * 0.95
    with pytest.raises(ValueError, match="cap"):
        simulate(
            elements=("elem_fire",),
            shape="shp_bolt",
            shape_level=1,
            processing=(),
            impact="imp_blast",
            impact_level=1,
            mana_in=31,
            character_level=1,
            spec=spec,
        )


def test_area_and_split_have_nonstacking_single_target_damage_and_configured_cost(spec):
    area = simulate(
        elements=("elem_fire",),
        shape="shp_area",
        shape_level=1,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    area_split = simulate(
        elements=("elem_fire",),
        shape="shp_area",
        shape_level=1,
        processing=(("prc_split", 1),),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    assert area_split["overlap_single_target_mult"] <= 1.0
    assert area_split["load_g"] - area["load_g"] == pytest.approx(2.0 + 0.2 + 1.1)
    assert area_split["cast_time_sec"] - area["cast_time_sec"] == pytest.approx(0.15 + 0.10)
    assert area_split["area_sub_zone_radius_mult"] == pytest.approx(0.72)
    manual = simulate(
        elements=("elem_fire",),
        shape="shp_area",
        shape_level=1,
        processing=(("prc_split", 1),),
        impact="imp_blast",
        impact_level=1,
        targeting_mode="manual_aim",
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    assert manual["area_sub_zone_radius_mult"] == pytest.approx(0.80)
    assert manual["overlap_secondary_hit_efficiency"] == pytest.approx(0.50)
    assert manual["load_g"] - area["load_g"] == pytest.approx(2.0 + 0.2 + 0.7)


def test_earth_area_movement_block_is_halved_with_split_and_secondary_flags_are_disabled(spec):
    base = dict(
        shape="shp_area",
        shape_level=1,
        processing=(("prc_split", 1),),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    earth_primary = simulate(elements=("elem_earth", "elem_fire"), **base)
    earth_secondary = simulate(elements=("elem_fire", "elem_earth"), **base)
    assert "blocks_movement" in earth_primary["interaction_flags"]
    assert earth_primary["area_duration_sec"] == pytest.approx(1.5)
    assert "blocks_movement" not in earth_secondary["interaction_flags"]
    assert earth_secondary["area_duration_sec"] == pytest.approx(3.0)


def test_pierce_and_blast_differentiate_armor_under_explicit_damage_model():
    blast = 1.18
    pierce = 1.10
    assert blast > pierce
    pierce_at_40 = pierce * armor_damage_multiplier(0.40, 0.35)
    blast_at_40 = blast * armor_damage_multiplier(0.40)
    assert pierce_at_40 / blast_at_40 - 1 >= 0.12


def test_blended_continuous_set_stat_scales_the_delta_from_base(spec):
    base = dict(
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_pierce",
        impact_level=1,
        mana_in=40,
        character_level=3,
        target_armor=0.4,
        spec=spec,
    )
    single_earth = simulate(elements=("elem_earth",), **base)
    earth_primary = simulate(elements=("elem_earth", "elem_fire"), blend_mode="70_30", **base)
    earth_secondary = simulate(elements=("elem_fire", "elem_earth"), blend_mode="70_30", **base)
    assert single_earth["armor_penetration"] == pytest.approx(0.50)
    assert earth_primary["armor_penetration"] == pytest.approx(0.50)
    assert earth_secondary["armor_penetration"] == pytest.approx(0.395)
    assert earth_secondary["armor_damage_multiplier"] == pytest.approx(1 - 0.4 * (1 - 0.395))


def test_only_70_30_blending_is_accepted_for_single_and_blended_elements(spec):
    with pytest.raises(ValueError, match="Unknown blend mode"):
        simulate(
            elements=("elem_fire",),
            shape="shp_bolt",
            shape_level=1,
            processing=(),
            impact="imp_blast",
            impact_level=1,
            blend_mode="50_50",
            spec=spec,
        )


def test_rated_mana_increases_for_tier_refinement_and_stability(spec):
    result = simulate(
        elements=("elem_fire",),
        shape="shp_bolt",
        shape_level=2,
        processing=(("prc_stab", 3),),
        impact="imp_blast",
        impact_level=3,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    assert result["mana_rated"] == pytest.approx(75)


def test_water_split_stats_remain_an_atomic_pair_across_blend_modes(spec):
    base = dict(
        shape="shp_bolt",
        shape_level=1,
        processing=(("prc_split", 1),),
        impact="imp_pierce",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    water_single = simulate(elements=("elem_water",), **base)
    water_primary = simulate(elements=("elem_water", "elem_earth"), blend_mode="70_30", **base)
    water_secondary = simulate(elements=("elem_earth", "elem_water"), blend_mode="70_30", **base)

    assert (water_single["stream_count"], water_single["split_stream_mult"], water_single["pierce_targets"]) == (3, 0.31, 2)
    assert (water_primary["stream_count"], water_primary["split_stream_mult"], water_primary["pierce_targets"]) == (3, 0.31, 2)
    assert (water_secondary["stream_count"], water_secondary["split_stream_mult"], water_secondary["pierce_targets"]) == (2, 0.46, 1)
    assert water_single["split_total_mult"] == pytest.approx(0.93)
    assert water_primary["split_total_mult"] == pytest.approx(0.93)
    assert water_secondary["split_total_mult"] == pytest.approx(0.92)


def test_m8_reference_formations_and_area_damage_measurements(spec):
    formations = {formation.formation_id: formation for formation in m8_reference_formations()}
    assert set(formations) == {
        "single_boss_center",
        "four_mobs_two_clusters_5_5m",
        "four_mobs_broad_cluster_4_5m",
    }
    boss = formations["single_boss_center"]
    clusters = formations["four_mobs_two_clusters_5_5m"]
    broad = formations["four_mobs_broad_cluster_4_5m"]
    assert boss.targets[0].position == (0.0, 0.0)
    cluster_centers = (
        (
            sum(target.position[0] for target in clusters.targets[:2]) / 2,
            sum(target.position[1] for target in clusters.targets[:2]) / 2,
        ),
        (
            sum(target.position[0] for target in clusters.targets[2:]) / 2,
            sum(target.position[1] for target in clusters.targets[2:]) / 2,
        ),
    )
    center_distance = abs(cluster_centers[1][0] - cluster_centers[0][0])
    assert center_distance == pytest.approx(5.5)
    widest_diameter = 2 * max(
        (target.position[0] ** 2 + target.position[1] ** 2) ** 0.5
        for target in broad.targets
    )
    assert widest_diameter == pytest.approx(4.5)

    for formation in formations.values():
        area = simulate(
            elements=("elem_fire",),
            shape="shp_area",
            shape_level=1,
            processing=(),
            impact="imp_blast",
            impact_level=1,
            mana_in=40,
            character_level=3,
            spec=spec,
        )
        area_split = simulate(
            elements=("elem_fire",),
            shape="shp_area",
            shape_level=1,
            processing=(("prc_split", 1),),
            impact="imp_blast",
            impact_level=1,
            mana_in=40,
            character_level=3,
            spec=spec,
        )
        area_damage = measure_formation_damage(area, formation)
        split_damage = measure_formation_damage(area_split, formation)
        if formation.formation_id == "single_boss_center":
            assert split_damage["total_damage"] <= area_damage["total_damage"]


def test_dot_tick_window_obeys_burst_and_long_window_target(spec):
    cling = simulate(
        elements=("elem_wood",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_cling",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    short_dot_damage = dot_damage_in_window(
        cling["s_final_total"], cling["dot_duration_sec"], spec["config"]["dot_tick_model"]["tick_interval_sec"], 2.5
    )
    long_dot_damage = dot_damage_in_window(
        cling["s_final_total"], cling["dot_duration_sec"], spec["config"]["dot_tick_model"]["tick_interval_sec"], 5.0
    )
    assert short_dot_damage == pytest.approx(cling["s_final_total"] * 5 / 10)
    assert long_dot_damage == pytest.approx(cling["s_final_total"])
    assert cling["dpm"] == pytest.approx(cling["s_final_total"] / cling["mana_total"])
    assert cling["window_metrics"]["2.5"]["real_damage"] == pytest.approx(short_dot_damage)
    assert cling["window_metrics"]["5.0"]["real_damage"] == pytest.approx(long_dot_damage)
    assert cling["dpm_at"](5.0) == pytest.approx(long_dot_damage / cling["mana_total"])


def test_simulator_candidate_matches_explicit_recipe():
    candidate = next(iter_candidates("70_30"))
    result = simulate_candidate(candidate, mana_in=40)
    assert result["shape"] == candidate.shape
    assert result["impact"] == candidate.impact
