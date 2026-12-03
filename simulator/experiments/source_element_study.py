from __future__ import annotations

import statistics
from dataclasses import dataclass
from typing import Any

from simulator.core.formulas import armor_damage_multiplier, clamp, dot_damage_in_window, total_loss_rate
from simulator.core.spec import load_spec, symbols_by_id
from simulator.elements.blending import pair_kind, weights_for
from simulator.pipeline.candidates import iter_candidates
from simulator.pipeline.engine import simulate

ELEMENTS = ("elem_fire", "elem_water", "elem_wood", "elem_earth")
SYNERGY_PAIRS = {
    frozenset(("elem_water", "elem_wood")),
    frozenset(("elem_fire", "elem_earth")),
}


@dataclass(frozen=True)
class ExperimentPreset:
    name: str
    counter_conversion_loss: float
    synergy_t5_power_bonus: float
    single_synergy_conversion_loss: float = 0.0
    hybrid_way2: bool = False
    affinity_specialist_cost_mult: float = 0.85
    affinity_weak_cost_mult: float = 1.20


PRESETS = (
    ExperimentPreset(
        name="A_Conservative",
        counter_conversion_loss=0.25,
        synergy_t5_power_bonus=0.06,
    ),
    ExperimentPreset(
        name="B_Balanced",
        counter_conversion_loss=0.35,
        synergy_t5_power_bonus=0.10,
    ),
    ExperimentPreset(
        name="C_HighRiskHighReward",
        counter_conversion_loss=0.45,
        synergy_t5_power_bonus=0.15,
    ),
    ExperimentPreset(
        name="AB_Hybrid_Way2_DirectorDraft",
        counter_conversion_loss=0.35,
        synergy_t5_power_bonus=0.03,
        single_synergy_conversion_loss=0.05,
        hybrid_way2=True,
    ),
)


def _pair_relation(src: str, dst: str) -> str:
    if src == dst:
        return "same"
    if frozenset((src, dst)) in SYNERGY_PAIRS:
        return "synergy"
    return "counter"


def conversion_loss_and_synergy_active(
    source_element: str,
    target_elements: tuple[str, ...],
    preset: ExperimentPreset,
    spec: dict[str, Any],
) -> tuple[float, bool, str]:
    """Compute Tier 1 -> Tier 2 conversion loss and whether Rule-Y synergy bonus activates."""
    weights = weights_for(target_elements, "70_30", spec)
    conv_loss = 0.0
    for elem, weight in zip(target_elements, weights):
        rel = _pair_relation(source_element, elem)
        if rel == "counter":
            conv_loss += weight * preset.counter_conversion_loss
        elif rel == "synergy" and len(target_elements) == 1:
            conv_loss += weight * preset.single_synergy_conversion_loss

    t2_pair = pair_kind(target_elements, spec)
    synergy_active = t2_pair == "synergy_pair" and source_element in target_elements

    if len(target_elements) == 1:
        rel = _pair_relation(source_element, target_elements[0])
        case_label = f"single_{rel}"
    elif t2_pair == "synergy_pair":
        case_label = "blend_synergy_source_match" if synergy_active else "blend_synergy_source_mismatch"
    else:
        if source_element == target_elements[0]:
            case_label = "blend_counter_match_primary70"
        elif source_element == target_elements[1]:
            case_label = "blend_counter_match_secondary30"
        else:
            case_label = "blend_counter_match_other"

    return conv_loss, synergy_active, case_label


def evaluate_with_source_element(
    base_sim: dict[str, Any],
    source_element: str,
    preset: ExperimentPreset,
    spec: dict[str, Any],
    source_cost_mult: float = 1.0,
) -> dict[str, Any]:
    """Apply proposed Tier-1 source_element conversion loss and Rule-Y Tier-5 synergy bonus
    on top of an already-computed 3.1.1-partA simulation result (respecting DL1 & clamps)."""
    mana_rules = spec["config"]["mana_economy"]
    power_rules = spec["config"]["power_and_accuracy"]

    conv_loss, synergy_active, case_label = conversion_loss_and_synergy_active(
        source_element, base_sim["elements"], preset, spec
    )

    # Apply conversion loss inside the exact DL1 clamp [0.05, 0.80]
    new_loss = clamp(
        base_sim["loss_total"] + conv_loss,
        mana_rules["min_loss_rate"],
        mana_rules["max_loss_rate"],
    )
    new_m_rem = base_sim["mana_in"] * (1.0 - new_loss)

    # Apply Rule-Y synergy power bonus inside power clamp [0.50, 2.00]
    bonus = preset.synergy_t5_power_bonus if synergy_active else 0.0
    extra_armor_pen = 0.0
    if synergy_active and preset.hybrid_way2:
        primary_elem = base_sim["elements"][0]
        impact = base_sim["impact"]
        if primary_elem == "elem_fire" and impact == "imp_blast":
            bonus += 0.04
        elif primary_elem == "elem_earth" and impact == "imp_pierce":
            extra_armor_pen = 0.08
        elif primary_elem == "elem_wood" and impact == "imp_cling":
            bonus += 0.04
        elif primary_elem == "elem_water" and impact in ("imp_cling", "imp_pierce"):
            bonus += 0.04

    new_power = clamp(
        base_sim["power_final"] + bonus,
        power_rules["min_power_mult"],
        power_rules["max_power_mult"],
    )
    new_armor_pen = clamp(base_sim["armor_penetration"] + extra_armor_pen, 0.0, 1.0)

    if base_sim["overload_shattered"] or base_sim["mana_remaining"] <= 0 or base_sim["power_final"] <= 0:
        new_s_final = 0.0
    else:
        scale = (new_m_rem / base_sim["mana_remaining"]) * (new_power / base_sim["power_final"])
        new_s_final = base_sim["s_final_total"] * scale

    # Character affinity scales mana_in generation cost at Tier 1 (default 1.0 = neutral)
    effective_mana_total = base_sim["mana_in"] * source_cost_mult + (base_sim["mana_total"] - base_sim["mana_in"])
    new_dpm = new_s_final / effective_mana_total
    new_dps = new_s_final / (base_sim["cast_time_sec"] + spec["config"]["cast_and_interrupt"]["global_cooldown_sec"])

    return {
        "case_label": case_label,
        "conv_loss": conv_loss,
        "synergy_active": synergy_active,
        "loss_total": new_loss,
        "m_rem": new_m_rem,
        "power_final": new_power,
        "s_final_total": new_s_final,
        "armor_penetration": new_armor_pen,
        "dpm": new_dpm,
        "dps_effective": new_dps,
        "mana_total": effective_mana_total,
        "dot_duration_sec": base_sim["dot_duration_sec"],
        "impact": base_sim["impact"],
        "overload_shattered": base_sim["overload_shattered"],
        "elements": base_sim["elements"],
        "source_element": source_element,
    }


def run_study() -> dict[str, Any]:
    spec = load_spec()
    # Precompute all 13,824 base candidates at standard benchmark (M_in=40, Lv3)
    base_results = [
        simulate(
            elements=c.elements,
            shape=c.shape,
            shape_level=c.shape_level,
            processing=c.processing,
            impact=c.impact,
            impact_level=c.impact_level,
            mana_in=40.0,
            character_level=3,
            spec=spec,
        )
        for c in iter_candidates("70_30")
    ]
    valid_base = [r for r in base_results if not r["overload_shattered"]]

    # Baseline 3.1.1-partA comparison (neutral source)
    single_base = [r["dpm"] for r in valid_base if len(r["elements"]) == 1]
    syn_base = [r["dpm"] for r in valid_base if pair_kind(r["elements"], spec) == "synergy_pair"]
    cnt_base = [r["dpm"] for r in valid_base if pair_kind(r["elements"], spec) == "counter_pair"]

    report: dict[str, Any] = {
        "total_candidates": len(base_results),
        "valid_non_shattered": len(valid_base),
        "baseline_3_1_1_neutral": {
            "single_median_dpm": statistics.median(single_base),
            "single_peak_dpm": max(single_base),
            "synergy_blend_median_dpm": statistics.median(syn_base),
            "synergy_blend_peak_dpm": max(syn_base),
            "counter_blend_median_dpm": statistics.median(cnt_base),
            "counter_blend_peak_dpm": max(cnt_base),
        },
        "presets": {},
    }

    for preset in PRESETS:
        by_case: dict[str, list[float]] = {}
        syn_by_primary: dict[str, list[float]] = {e: [] for e in ELEMENTS}
        single_same_by_elem: dict[str, list[float]] = {e: [] for e in ELEMENTS}
        dl1_violations = 0
        top20_pool: list[tuple[float, str, tuple[str, ...], str]] = []

        for base in valid_base:
            for src in ELEMENTS:
                res = evaluate_with_source_element(base, src, preset, spec)
                if not (0.05 - 1e-9 <= res["loss_total"] <= 0.80 + 1e-9) or res["m_rem"] > 0.95 * base["mana_in"] + 1e-9:
                    dl1_violations += 1
                by_case.setdefault(res["case_label"], []).append(res["dpm"])
                if res["case_label"] == "blend_synergy_source_match":
                    syn_by_primary[res["elements"][0]].append(res["dpm"])
                if res["case_label"] == "single_same":
                    single_same_by_elem[res["elements"][0]].append(res["dpm"])
                top20_pool.append((res["dpm"], res["case_label"], res["elements"], src))

        top20_pool.sort(key=lambda x: x[0], reverse=True)
        top20 = top20_pool[:20]
        top20_share: dict[str, int] = {}
        for _, label, _, _ in top20:
            top20_share[label] = top20_share.get(label, 0) + 1

        # Spread among 4 primary elements for synergy_source_match (check M6-like balance <= 18%)
        syn_medians = {e: statistics.median(v) for e, v in syn_by_primary.items()}
        syn_peaks = {e: max(v) for e, v in syn_by_primary.items()}
        syn_med_spread = (max(syn_medians.values()) - min(syn_medians.values())) / min(syn_medians.values())
        syn_peak_spread = (max(syn_peaks.values()) - min(syn_peaks.values())) / min(syn_peaks.values())

        # Compare synergy_source_match vs single_same
        single_med = statistics.median(by_case["single_same"])
        single_peak = max(by_case["single_same"])
        syn_match_med = statistics.median(by_case["blend_synergy_source_match"])
        syn_match_peak = max(by_case["blend_synergy_source_match"])

        # Character affinity check on a representative Fire specialist vs Water specialist
        sample_fire = next(
            r for r in valid_base
            if r["elements"] == ("elem_fire",) and r["shape"] == "shp_bolt" and r["shape_level"] == 1
            and r["processing"] == () and r["impact"] == "imp_blast" and r["impact_level"] == 1
        )
        aff_spec = evaluate_with_source_element(sample_fire, "elem_fire", preset, spec, preset.affinity_specialist_cost_mult)
        aff_neut = evaluate_with_source_element(sample_fire, "elem_fire", preset, spec, 1.0)
        aff_weak = evaluate_with_source_element(sample_fire, "elem_fire", preset, spec, preset.affinity_weak_cost_mult)

        # M9 check under synergy blend (Earth 70 / Fire 30 with Earth source: Pierce vs Blast at 0% and 40% armor)
        earth_blast_base = next(
            r for r in valid_base
            if r["elements"] == ("elem_earth", "elem_fire") and r["shape"] == "shp_bolt" and r["shape_level"] == 1
            and r["processing"] == () and r["impact"] == "imp_blast" and r["impact_level"] == 1
        )
        earth_pierce_base = next(
            r for r in valid_base
            if r["elements"] == ("elem_earth", "elem_fire") and r["shape"] == "shp_bolt" and r["shape_level"] == 1
            and r["processing"] == () and r["impact"] == "imp_pierce" and r["impact_level"] == 1
        )
        eb = evaluate_with_source_element(earth_blast_base, "elem_earth", preset, spec)
        ep = evaluate_with_source_element(earth_pierce_base, "elem_earth", preset, spec)
        eb_dpm_40 = eb["dpm"] * armor_damage_multiplier(0.40, eb["armor_penetration"])
        ep_dpm_40 = ep["dpm"] * armor_damage_multiplier(0.40, ep["armor_penetration"])

        # M10 check under synergy blend (Wood 70 / Water 30 with Wood source: Cling vs Blast at 2.5s and 5.0s)
        wood_blast_base = next(
            r for r in valid_base
            if r["elements"] == ("elem_wood", "elem_water") and r["shape"] == "shp_bolt" and r["shape_level"] == 1
            and r["processing"] == () and r["impact"] == "imp_blast" and r["impact_level"] == 1
        )
        wood_cling_base = next(
            r for r in valid_base
            if r["elements"] == ("elem_wood", "elem_water") and r["shape"] == "shp_bolt" and r["shape_level"] == 1
            and r["processing"] == () and r["impact"] == "imp_cling" and r["impact_level"] == 1
        )
        wb = evaluate_with_source_element(wood_blast_base, "elem_wood", preset, spec)
        wc = evaluate_with_source_element(wood_cling_base, "elem_wood", preset, spec)
        tick_iv = spec["config"]["dot_tick_model"]["tick_interval_sec"]
        wc_dpm_2_5 = dot_damage_in_window(wc["s_final_total"], wc["dot_duration_sec"], tick_iv, 2.5) / wc["mana_total"]
        wc_dpm_5_0 = dot_damage_in_window(wc["s_final_total"], wc["dot_duration_sec"], tick_iv, 5.0) / wc["mana_total"]

        report["presets"][preset.name] = {
            "params": {
                "counter_conversion_loss": preset.counter_conversion_loss,
                "synergy_t5_power_bonus": preset.synergy_t5_power_bonus,
                "single_synergy_conversion_loss": preset.single_synergy_conversion_loss,
                "hybrid_way2": preset.hybrid_way2,
            },
            "m9_earth70_fire30_check": {
                "blast_dpm_armor0": round(eb["dpm"], 4),
                "pierce_dpm_armor0": round(ep["dpm"], 4),
                "blast_wins_armor0": eb["dpm"] > ep["dpm"],
                "blast_dpm_armor40": round(eb_dpm_40, 4),
                "pierce_dpm_armor40": round(ep_dpm_40, 4),
                "pierce_gain_armor40_pct": round((ep_dpm_40 - eb_dpm_40) / eb_dpm_40 * 100, 2),
            },
            "m10_wood70_water30_check": {
                "blast_dpm": round(wb["dpm"], 4),
                "cling_dpm_2_5s": round(wc_dpm_2_5, 4),
                "cling_dpm_5_0s": round(wc_dpm_5_0, 4),
                "burst_wins_2_5s": wb["dpm"] > wc_dpm_2_5,
                "dot_wins_5_0s": wc_dpm_5_0 > wb["dpm"],
            },
            "dl1_violations": dl1_violations,
            "case_summary": {
                label: {
                    "count": len(vals),
                    "median_dpm": round(statistics.median(vals), 4),
                    "peak_dpm": round(max(vals), 4),
                    "vs_single_same_median_pct": round((statistics.median(vals) - single_med) / single_med * 100, 2),
                    "vs_single_same_peak_pct": round((max(vals) - single_peak) / single_peak * 100, 2),
                }
                for label, vals in sorted(by_case.items())
            },
            "synergy_vs_single_same_median_pct": round((syn_match_med - single_med) / single_med * 100, 2),
            "synergy_vs_single_same_peak_pct": round((syn_match_peak - single_peak) / single_peak * 100, 2),
            "synergy_4elem_median_spread_pct": round(syn_med_spread * 100, 2),
            "synergy_4elem_peak_spread_pct": round(syn_peak_spread * 100, 2),
            "top20_composition": top20_share,
            "affinity_sample_dpm": {
                "specialist_0.85x": round(aff_spec["dpm"], 4),
                "neutral_1.00x": round(aff_neut["dpm"], 4),
                "weak_1.20x": round(aff_weak["dpm"], 4),
            },
        }

    return report


if __name__ == "__main__":
    import json

    print(json.dumps(run_study(), indent=2, ensure_ascii=False))
