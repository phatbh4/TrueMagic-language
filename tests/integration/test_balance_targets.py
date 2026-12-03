from __future__ import annotations

import statistics

import pytest

from simulator.core.formulas import capacity_base, dot_ticks
from simulator.pipeline.area import m8_reference_formations, measure_formation_damage
from simulator.pipeline.candidates import iter_candidates
from simulator.pipeline.engine import simulate, simulate_candidate


def test_m1_energy_conservation_for_declared_candidate_space(benchmark_70_30):
    rows = benchmark_70_30
    failures = [
        row
        for row in rows
        if not 0.05 <= row["loss_total"] <= 0.80
        or row["mana_remaining"] > row["mana_in"] * 0.95 + 1e-9
        or row["split_total_mult"] > 1.0
    ]
    assert not failures, f"{len(failures)} of {len(rows)} candidates violate M1"


def test_m2_r_load_peak_and_top_ten_dpm_load_requirement(benchmark_70_30, spec):
    curve = spec["config"]["load_capacity_model"]["r_load_curve"]
    assert max(simulate_candidate(candidate)["r_load_mult"] for candidate in _curve_candidates()) <= curve["tier2_end_mult"]
    top_ten = sorted(benchmark_70_30, key=lambda row: row["dpm"], reverse=True)[:10]
    violations = [row for row in top_ten if row["load_ratio_u"] > 1.15]
    assert not violations, f"{len(violations)} top-10 DPM candidates have U>1.15"


def test_m3_stability_symbol_share_in_top_twenty(benchmark_70_30):
    valid_rows = [row for row in benchmark_70_30 if not row["overload_shattered"]]
    top_twenty = sorted(valid_rows, key=lambda row: row["dpm"], reverse=True)[:20]
    share = sum(any(symbol == "prc_stab" for symbol, _ in row["processing"]) for row in top_twenty) / len(top_twenty)
    assert 0.30 <= share <= 0.65, f"prc_stab share in top 20 was {share:.1%}"


def test_m4_four_playstyle_groups_with_explicit_primary_classification(benchmark_70_30):
    groups: dict[str, list[float]] = {"Burst": [], "DoT": [], "AoE": [], "Đa luồng": []}
    for row in benchmark_70_30:
        if row["overload_shattered"]:
            continue
        if any(symbol == "prc_split" for symbol, _ in row["processing"]):
            group = "Đa luồng"
        elif row["shape"] == "shp_area":
            group = "AoE"
        elif row["impact"] == "imp_cling":
            group = "DoT"
        else:
            group = "Burst"
        groups[group].append(row["dpm"])
    peaks = {name: max(values) for name, values in groups.items()}
    spread = max(peaks.values()) / min(peaks.values()) - 1.0
    assert spread <= 0.25, f"primary-class peak DPM spread was {spread:.1%}: {peaks}"


def test_m5_no_full_level_three_configuration_in_top_ten(benchmark_70_30):
    valid_rows = [row for row in benchmark_70_30 if not row["overload_shattered"]]
    top_ten = sorted(valid_rows, key=lambda row: row["dpm"], reverse=True)[:10]
    full_level_three = [
        row
        for row in top_ten
        if row["shape_level"] == 3
        and row["impact_level"] == 3
        and all(level == 3 for _, level in row["processing"])
        and bool(row["processing"])
    ]
    assert not full_level_three, f"{len(full_level_three)} full-Lv3 candidates entered top 10"


def test_m6_single_element_dpm_median_and_peak_spread(benchmark_70_30):
    elements = ("elem_fire", "elem_water", "elem_wood", "elem_earth")
    rows_by_element = {
        element: [
            row for row in benchmark_70_30
            if row["elements"] == (element,) and not row["overload_shattered"]
        ]
        for element in elements
    }
    medians = {element: statistics.median(row["dpm"] for row in rows) for element, rows in rows_by_element.items()}
    peaks = {element: max(row["dpm"] for row in rows) for element, rows in rows_by_element.items()}
    median_spread = max(medians.values()) / min(medians.values()) - 1.0
    peak_spread = max(peaks.values()) / min(peaks.values()) - 1.0
    assert median_spread <= 0.18 and peak_spread <= 0.18, (
        f"single-element DPM spread: median={median_spread:.1%}, peak={peak_spread:.1%}"
    )


def test_m7_official_blend_diversity_count(spec):
    modes = spec["config"]["element_blending"]["modes"]
    assert sum(1 for _ in iter_candidates("70_30")) == modes["70_30"]["total_valid_combinations"]


def test_m8_area_split_modes_and_four_mob_gain(spec):
    common = dict(
        elements=("elem_fire",),
        shape_level=1,
        processing=(("prc_split", 1),),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    area_only = simulate(
        elements=common["elements"],
        shape="shp_area",
        shape_level=1,
        processing=(),
        impact=common["impact"],
        impact_level=common["impact_level"],
        mana_in=common["mana_in"],
        character_level=common["character_level"],
        spec=spec,
    )
    modes = ("auto_lock", "manual_aim")
    formations = {formation.formation_id: formation for formation in m8_reference_formations()}

    boss_area = measure_formation_damage(area_only, formations["single_boss_center"])
    for mode in modes:
        area_split = simulate(shape="shp_area", targeting_mode=mode, **common)
        bolt_split = simulate(shape="shp_bolt", targeting_mode=mode, **common)
        boss_split = measure_formation_damage(area_split, formations["single_boss_center"])
        assert boss_split["total_damage"] <= boss_area["total_damage"]
        gains = {}
        for formation_id in (
            "four_mobs_two_clusters_5_5m",
            "four_mobs_broad_cluster_4_5m",
        ):
            formation = formations[formation_id]
            area_damage = measure_formation_damage(area_split, formation)
            bolt_damage = measure_formation_damage(bolt_split, formation)
            gains[formation_id] = area_damage["total_damage"] / bolt_damage["total_damage"] - 1.0
        assert all(gain >= 0.15 for gain in gains.values()), f"{mode} four-mob AoE gains: {gains}"


def test_m9_pierce_is_worse_at_zero_armor_and_at_least_twelve_percent_better_at_40(spec):
    base = dict(
        elements=("elem_wood",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    blast = simulate(impact="imp_blast", impact_level=1, target_armor=0.0, **base)
    pierce = simulate(impact="imp_pierce", impact_level=1, target_armor=0.0, **base)
    blast_at_40 = simulate(impact="imp_blast", impact_level=1, target_armor=0.4, **base)
    pierce_at_40 = simulate(impact="imp_pierce", impact_level=1, target_armor=0.4, **base)
    zero_armor_pierce_lead = pierce["s_final_total"] / blast["s_final_total"] - 1.0
    forty_armor_pierce_lead = pierce_at_40["s_final_total"] / blast_at_40["s_final_total"] - 1.0
    assert zero_armor_pierce_lead < 0 and forty_armor_pierce_lead >= 0.12, (
        f"pierce lead: {zero_armor_pierce_lead:.1%} at 0% armor, "
        f"{forty_armor_pierce_lead:.1%} at 40%"
    )


def test_m10_dot_timing_against_burst_at_short_and_long_windows(spec):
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
    blast = simulate(
        elements=("elem_wood",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )
    tick_interval = spec["config"]["dot_tick_model"]["tick_interval_sec"]
    assert dot_ticks(cling["dot_duration_sec"], tick_interval) == 10
    assert cling["dot_damage_window"](2.5) < blast["s_final_total"]
    assert cling["dpm_at"](2.5) < blast["dpm_at"](2.5)
    assert cling["dpm_at"](5.0) > blast["dpm_at"](5.0), (
        f"5s DoT DPM={cling['dpm_at'](5.0):.6f}, burst DPM={blast['dpm_at'](5.0):.6f}"
    )


def test_m11_safe_cast_share_and_top_ten_burst_interruptibility(benchmark_70_30, spec):
    threshold = spec["config"]["cast_and_interrupt"]["interrupt_threshold_sec"]
    valid_rows = [row for row in benchmark_70_30 if not row["overload_shattered"]]
    safe_share = sum(row["cast_time_sec"] <= threshold for row in valid_rows) / len(valid_rows)
    burst = [row for row in valid_rows if row["impact"] != "imp_cling"]
    top_ten = sorted(burst, key=lambda row: row["dpm"], reverse=True)[:10]
    unsafe_count = sum(row["cast_time_sec"] <= threshold for row in top_ten)
    assert safe_share >= 0.38 and unsafe_count == 0, (
        f"safe-cast share was {safe_share:.1%}; {unsafe_count} of top 10 burst candidates "
        f"are at/below {threshold:.2f}s"
    )


def test_m12_low_mana_dps_dpm_and_capacity_progression(spec):
    """M_in=18 is a Game Director-approved natural crossover: heavy DPM is +0.87%, capped at +1.0%."""
    efficiency_by_mana = {}
    for mana_in in (10, 15, 18, 20):
        four_tier = []
        five_tier_heavy = []
        for candidate in iter_candidates("70_30"):
            if len(candidate.elements) != 1 or candidate.shape != "shp_bolt" or candidate.impact != "imp_blast":
                continue
            if candidate.shape_level != 1 or candidate.impact_level != 1:
                continue
            if not candidate.processing:
                four_tier.append(simulate_candidate(candidate, mana_in=mana_in, character_level=1))
            elif any(level >= 2 for _, level in candidate.processing):
                five_tier_heavy.append(simulate_candidate(candidate, mana_in=mana_in, character_level=1))
        efficiency_by_mana[mana_in] = (
            max(four_tier, key=lambda row: row["dps_effective"]),
            max(five_tier_heavy, key=lambda row: row["dps_effective"]),
            max(four_tier, key=lambda row: row["dpm"]),
            max(five_tier_heavy, key=lambda row: row["dpm"]),
        )
    capacity_by_level = [
        capacity_base(level, spec["config"]["load_capacity_model"])
        for level in (1, 3, 10)
    ]
    assert all(
        four["dps_effective"] > five["dps_effective"]
        for four, five, _, _ in efficiency_by_mana.values()
    ), (
        "best 4-tier/heavy 5-tier effective DPS by mana: "
        + str({
            mana: (four["dps_effective"], five["dps_effective"])
            for mana, (four, five, _, _) in efficiency_by_mana.items()
        })
    )
    dpm_values = {
        mana: (four["dpm"], five["dpm"])
        for mana, (_, _, four, five) in efficiency_by_mana.items()
    }
    assert dpm_values[10][0] > dpm_values[10][1]
    assert dpm_values[15][0] > dpm_values[15][1]
    assert (dpm_values[18][1] - dpm_values[18][0]) / dpm_values[18][0] <= 0.01
    assert dpm_values[20][0] < dpm_values[20][1]
    assert capacity_by_level == pytest.approx([11.0, 12.4, 17.3])


@pytest.mark.parametrize("mana_in", [80, 100])
def test_m12_rated_mana_shatters_overfilled_level_ten_circle(mana_in, spec):
    result = simulate(
        elements=("elem_fire",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=mana_in,
        character_level=10,
        spec=spec,
    )
    assert result["load_ratio_u"] > 1.50
    assert result["overload_shattered"]


def test_m12_benchmarks_respect_level_caps(spec):
    for mana_in in (10, 30):
        simulate(
            elements=("elem_fire",),
            shape="shp_bolt",
            shape_level=1,
            processing=(),
            impact="imp_blast",
            impact_level=1,
            mana_in=mana_in,
            character_level=1,
            spec=spec,
        )
    simulate(
        elements=("elem_fire",),
        shape="shp_bolt",
        shape_level=1,
        processing=(),
        impact="imp_blast",
        impact_level=1,
        mana_in=40,
        character_level=3,
        spec=spec,
    )


def _curve_candidates():
    for candidate in iter_candidates("70_30"):
        yield candidate
