from __future__ import annotations

from typing import Any

from simulator.core.formulas import (
    armor_damage_multiplier,
    capacity_base,
    clamp,
    dot_damage_in_window,
    dot_ticks,
    is_interruptible,
    load_ratio,
    loop_multiplier,
    mana_charge_time,
    mana_load,
    r_load,
    split_multiplier,
    total_loss_rate,
)
from simulator.core.spec import load_spec, symbols_by_id
from simulator.elements.blending import (
    blended_relation_multiplier,
    pair_kind,
    weights_for,
)
from simulator.pipeline.candidates import Candidate


def _interaction_adjustments(
    symbol: dict[str, Any],
    elements: tuple[str, ...],
    mode: str,
    spec: dict[str, Any],
) -> dict[str, Any]:
    """Apply coupled stream-mode stats atomically to preserve their total multiplier."""
    modes = spec["config"]["element_blending"]["modes"]
    scales = (
        (1.0,)
        if len(elements) == 1
        else tuple(modes[mode][key] for key in ("primary_interaction_scale", "secondary_interaction_scale"))
    )
    adjustments: dict[str, Any] = {}
    # ĐL1 couples stream_count and per_stream_mult; partial interaction would lower total damage.
    atomic_mode_targets = {"stream_count", "per_stream_mult", "pierce_targets"}
    for element, scale in zip(elements, scales):
        for effect in symbol.get("element_interactions", {}).get(element, []):
            effect_type = effect["type"]
            target = effect["target"]
            value = effect["value"]
            if effect_type == "set_stat":
                base_value = symbol.get(target)
                if target in atomic_mode_targets or isinstance(value, bool):
                    if scale == 1.0:
                        adjustments[target] = float(value)
                elif isinstance(value, (int, float)) and isinstance(base_value, (int, float)):
                    adjustments[target] = float(base_value) + (float(value) - float(base_value)) * scale
                elif scale == 1.0:
                    adjustments[target] = float(value)
            elif effect_type.startswith("add_"):
                if effect_type == "add_flag":
                    if scale == 1.0 and value:
                        adjustments[f"flag:{target}"] = True
                    continue
                adjustments[target] = adjustments.get(target, 0.0) + float(value) * scale
    return adjustments


def simulate(
    *,
    elements: tuple[str, ...],
    shape: str,
    shape_level: int,
    processing: tuple[tuple[str, int], ...],
    impact: str,
    impact_level: int,
    mana_in: float = 40.0,
    character_level: int = 3,
    blend_mode: str | None = None,
    dialect_id: str = "dialect_harmony",
    familiarity_rank: int = 0,
    target_element: str | None = None,
    target_armor: float = 0.0,
    targeting_mode: str | None = None,
    source_symbol: str = "src_std",
    source_element: str | None = None,
    source_cost_mult: float = 1.0,
    spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    source = spec if spec is not None else load_spec()
    symbol_map = symbols_by_id(source)
    config = source["config"]
    if blend_mode is None:
        blend_mode = config["element_blending"]["default_mode"]
    mana_rules = config["mana_economy"]
    capacity_model = config["load_capacity_model"]
    if not mana_rules["min_mana_in"] <= mana_in <= mana_rules["max_mana_in"]:
        raise ValueError(f"mana_in must be in [{mana_rules['min_mana_in']}, {mana_rules['max_mana_in']}]")
    if not 1 <= character_level <= len(mana_rules["level_mana_caps"]):
        raise ValueError("character_level is outside configured mana-cap levels")
    level_mana_cap = mana_rules["level_mana_caps"][str(character_level)]
    if mana_in > level_mana_cap:
        raise ValueError(f"mana_in exceeds character level {character_level} cap ({level_mana_cap})")
    if not 0 <= familiarity_rank <= config["familiarity"]["max_rank"]:
        raise ValueError("familiarity_rank is outside configured range")
    if source_symbol not in symbol_map or symbol_map[source_symbol]["tier"] != 1:
        raise ValueError("source_symbol must be a known tier-1 symbol")
    if source_cost_mult <= 0:
        raise ValueError("source_cost_mult must be positive")
    if source_element is not None and (
        source_element not in symbol_map or symbol_map[source_element]["tier"] != 2
    ):
        raise ValueError("source_element must be a known tier-2 element symbol")
    if not elements or any(element not in symbol_map or symbol_map[element]["tier"] != 2 for element in elements):
        raise ValueError("elements must contain one or two known tier-2 symbols")
    if shape not in symbol_map or symbol_map[shape]["tier"] != 3:
        raise ValueError("shape must be a known tier-3 symbol")
    if impact not in symbol_map or symbol_map[impact]["tier"] != 5:
        raise ValueError("impact must be a known tier-5 symbol")
    if not 1 <= shape_level <= 3 or not 1 <= impact_level <= 3:
        raise ValueError("shape_level and impact_level must be in [1, 3]")
    if len(processing) > 2 or len({symbol_id for symbol_id, _ in processing}) != len(processing):
        raise ValueError("processing must contain at most two distinct tier-4 symbols")
    if any(
        symbol_id not in symbol_map
        or symbol_map[symbol_id]["tier"] != 4
        or not 1 <= level <= 3
        for symbol_id, level in processing
    ):
        raise ValueError("processing entries must be valid tier-4 symbol/refinement pairs")
    chosen_ids = {source_symbol, *elements, shape, *(sid for sid, _ in processing), impact}
    for sid in chosen_ids:
        for blocked in symbol_map[sid].get("incompatible_with", []):
            if blocked in chosen_ids:
                raise ValueError(f"Incompatible symbols: {sid} and {blocked}")
    if len(elements) == 2 and not config["element_blending"]["enabled"]:
        raise ValueError("element blending is disabled")

    dialects = {dialect["id"]: dialect for dialect in config["dialects"]}
    if dialect_id not in dialects:
        raise ValueError(f"Unknown dialect: {dialect_id}")
    dialect = dialects[dialect_id]
    weights = weights_for(elements, blend_mode, source)
    element_symbols = [symbol_map[element] for element in elements]
    pair = pair_kind(elements, source)
    overhead = config["element_blending"]["pair_overheads"].get(pair) if pair else None
    blend_cost = overhead["mana_cost_add"] if overhead else 0
    blend_loss = overhead["loss_rate_add"] if overhead else 0.0
    blend_time = overhead["cast_time_add"] if overhead else 0.0
    blend_load = overhead["load_cost_add"] if overhead else 0.0
    element_cost = sum(weight * symbol["mana_cost"] for weight, symbol in zip(weights, element_symbols))
    element_cost = int(element_cost + 0.5) + blend_cost
    element_loss = sum(weight * symbol["loss_rate"] for weight, symbol in zip(weights, element_symbols))
    element_cast = max(symbol["cast_time"] for symbol in element_symbols) + blend_time
    element_power = sum(weight * symbol["power_bonus"] for weight, symbol in zip(weights, element_symbols))
    element_accuracy = sum(weight * symbol["accuracy_mod"] for weight, symbol in zip(weights, element_symbols))
    element_load = sum(weight * symbol["load_cost"] for weight, symbol in zip(weights, element_symbols)) + blend_load

    src_sym = symbol_map[source_symbol]
    shape_symbol = symbol_map[shape]
    impact_symbol = symbol_map[impact]
    shape_refinement = shape_symbol.get("refinement") or {}
    area_radius_m = shape_symbol.get("base_radius_m", 0.0) + shape_refinement.get(
        str(shape_level), {}
    ).get("delta_radius_m", 0.0)
    area_duration_sec = float(shape_symbol.get("area_duration_sec", 0.0))
    shield_duration_sec = float(shape_symbol.get("shield_duration_sec", 0.0))
    selected: list[tuple[dict[str, Any], int]] = [(src_sym, 1), (shape_symbol, shape_level)]
    selected.extend((symbol_map[symbol_id], level) for symbol_id, level in processing)
    selected.append((impact_symbol, impact_level))

    mana_cost = mana_in * source_cost_mult + src_sym["mana_cost"] + element_cost
    loss_components = [src_sym["loss_rate"], element_loss]
    raw_cast_time = src_sym["cast_time"] + element_cast
    load_g = src_sym["load_cost"] + element_load
    power_bonus = element_power
    accuracy_mod = element_accuracy
    capacity_bonus = 0.0
    stream_count = 1
    per_stream_base = 1.0
    split_refinement_add = 0.0
    loop_pulses = 1
    per_pulse_base = 1.0
    loop_refinement_add = 0.0
    duration_sec = float(config["dot_tick_model"].get("duration_sec", impact_symbol.get("duration_sec", 0.0)))
    trap_duration_sec = float(impact_symbol.get("trap_duration_sec", 0.0))
    armor_penetration = float(impact_symbol.get("armor_penetration", 0.0))
    pierce_targets = int(impact_symbol.get("pierce_targets", 1))
    interaction_flags: set[str] = set()

    for symbol, level in selected[1:]:
        level_data = symbol.get("refinement")
        refinement = level_data.get(str(level), {}) if level_data else {}
        stat_loss = symbol["loss_rate"] + refinement.get("delta_loss", 0.0)
        stat_cast = symbol["cast_time"] + refinement.get("delta_cast_time", 0.0)
        stat_load = symbol["load_cost"] + refinement.get("delta_load", 0.0)
        stat_power = symbol["power_bonus"] + refinement.get("delta_power", 0.0)
        stat_accuracy = symbol["accuracy_mod"] + refinement.get("delta_accuracy", 0.0)
        interactions = _interaction_adjustments(symbol, elements, blend_mode, source)
        stat_loss += interactions.get("loss_rate", 0.0)
        stat_cast += interactions.get("cast_time", 0.0)
        stat_load += interactions.get("load_cost", 0.0)
        stat_power += interactions.get("power_bonus", 0.0)
        stat_accuracy += interactions.get("accuracy", 0.0)
        stat_accuracy += interactions.get("accuracy_mod", 0.0)
        interaction_flags.update(
            key.removeprefix("flag:")
            for key, enabled in interactions.items()
            if key.startswith("flag:") and enabled
        )
        capacity_bonus += symbol["capacity_bonus"] + refinement.get("delta_capacity", 0.0)
        capacity_bonus += interactions.get("capacity_bonus", 0.0)
        mana_cost += symbol["mana_cost"]
        loss_components.append(stat_loss)
        raw_cast_time += stat_cast
        load_g += stat_load
        power_bonus += stat_power
        accuracy_mod += stat_accuracy
        if symbol["id"] == "prc_split":
            stream_count = int(interactions.get("stream_count", symbol["stream_count"]))
            per_stream_base = float(interactions.get("per_stream_mult", symbol["per_stream_mult"]))
            if "elem_water" in elements:
                split_refinement_add += refinement.get("per_stream_mult_add", 0.0) * 0.5
            else:
                split_refinement_add += refinement.get("per_stream_mult_add", 0.0)
        if symbol["id"] == "prc_loop":
            loop_pulses = int(interactions.get("loop_pulses", symbol["loop_pulses"]))
            per_pulse_base = float(interactions.get("per_pulse_mult", symbol["per_pulse_mult"]))
            loop_refinement_add += refinement.get("per_pulse_mult_add", 0.0)
        if symbol["id"] == "prc_comp":
            if area_radius_m > 0:
                area_radius_m *= float(symbol.get("area_radius_mult", 1.0))
        if symbol["id"] == impact:
            duration_sec = symbol.get("duration_sec", 0.0) + interactions.get("duration_sec", 0.0)
            trap_duration_sec = symbol.get("trap_duration_sec", 0.0) + interactions.get("trap_duration_sec", 0.0)
            armor_penetration = interactions.get("armor_penetration", armor_penetration)
            armor_penetration += refinement.get("delta_armor_penetration", 0.0)
            pierce_targets = int(interactions.get("pierce_targets", pierce_targets))
        if symbol["id"] == shape:
            area_duration_sec = symbol.get("area_duration_sec", 0.0) + interactions.get(
                "area_duration_sec", 0.0
            )
            shield_duration_sec = symbol.get("shield_duration_sec", 0.0) + interactions.get(
                "shield_duration_sec", 0.0
            )

    area_split = shape == "shp_area" and any(symbol_id == "prc_split" for symbol_id, _ in processing)
    area_rules = config["area_split_rule"]
    if targeting_mode is None:
        targeting_mode = area_rules["default_targeting_mode"]
    if targeting_mode not in area_rules["targeting_modes"]:
        raise ValueError(f"Unknown targeting mode: {targeting_mode}")
    targeting_rules = area_rules["targeting_modes"][targeting_mode]
    combo_load = targeting_rules["combo_load_cost_add"] if area_split else 0.0
    combo_cast = config["area_split_rule"]["combo_cast_time_add"] if area_split else 0.0
    load_g += combo_load
    raw_cast_time += combo_cast
    mana_rated_config = capacity_model["mana_rated"]
    mana_rated = float(mana_rated_config["four_tier_lv1_base"])
    for symbol, level in selected:
        if symbol["tier"] in (3, 5):
            mana_rated += (
                level - 1
            ) * mana_rated_config["refinement_bonus_per_level_above_lv1"]
        if symbol["id"] == "prc_stab":
            mana_rated += mana_rated_config["prc_stab_bonus_by_level"][str(level)]
    mana_load_g = mana_load(mana_in, capacity_model, mana_rated)
    load_g += mana_load_g
    if "blocks_movement" in interaction_flags and area_split:
        area_duration_sec *= area_rules["blocks_movement_duration_mult_with_split"]
    familiarity_capacity = min(
        config["familiarity"]["max_capacity_bonus"],
        config["familiarity"]["capacity_bonus_per_rank"] * familiarity_rank,
    )
    cp_raw = capacity_base(character_level, capacity_model) + capacity_bonus + familiarity_capacity
    capacity_cp = max(capacity_model["min_capacity"], cp_raw * dialect["capacity_mult"])
    load_ratio_u = load_ratio(load_g, capacity_cp)
    instability = next(
        (
            tier
            for tier in capacity_model["instability_tiers"]
            if tier["u_min"] <= load_ratio_u <= tier["u_max"]
            and (tier["tier"] == 0 or load_ratio_u > tier["u_min"])
        ),
        capacity_model["instability_tiers"][-1],
    )
    if load_ratio_u > capacity_model["overload_break_ratio"]:
        overload_shattered = True
    else:
        overload_shattered = False

    # Part B: Tier-1 source_element conversion loss & Rule-Y Way 2 hybrid synergy bonus
    source_conversion_loss = 0.0
    source_synergy_active = False
    src_rules = config.get("source_element_rules")
    if (
        src_rules
        and src_rules.get("enabled")
        and src_sym.get("supports_source_element")
        and source_element is not None
    ):
        synergy_sets = {frozenset(p) for p in config["element_relations"]["synergies"]}
        for elem, weight in zip(elements, weights):
            if source_element == elem:
                continue
            if frozenset((source_element, elem)) in synergy_sets:
                if len(elements) == 1:
                    source_conversion_loss += weight * float(src_rules["single_synergy_conversion_loss"])
            else:
                source_conversion_loss += weight * float(src_rules["counter_conversion_loss"])

        if pair == "synergy_pair" and source_element in elements:
            source_synergy_active = True
            power_bonus += float(src_rules["synergy_base_power_bonus"])
            primary_bonus = src_rules["synergy_primary_t5_bonuses"].get(elements[0], {})
            matched_impact = (
                primary_bonus.get("impact") == impact
                or impact in primary_bonus.get("impacts", [])
            )
            if matched_impact:
                power_bonus += float(primary_bonus.get("power_bonus_add", 0.0))
                if "armor_penetration_add" in primary_bonus:
                    armor_penetration = clamp(
                        armor_penetration + float(primary_bonus["armor_penetration_add"]),
                        0.0,
                        1.0,
                    )
                if impact == "imp_cling" and "cling_slow_percent" in primary_bonus:
                    interaction_flags.add("slow_30_pct")

    loss_total = total_loss_rate(
        loss_components,
        blend_loss + source_conversion_loss,
        dialect["blend_loss_reduction"] if len(elements) == 2 else 0.0,
        instability["extra_loss_rate"],
        mana_rules["min_loss_rate"],
        mana_rules["max_loss_rate"],
        mana_rules["max_loss_reduction"],
    )
    mana_remaining = mana_in * (1.0 - loss_total)
    r_load_mult = r_load(load_ratio_u, capacity_model["r_load_curve"])
    familiarity_cast_reduction = min(
        config["familiarity"]["max_cast_time_reduction"],
        config["familiarity"]["cast_time_reduction_per_rank"] * familiarity_rank,
    )
    charge_time = mana_charge_time(
        mana_in,
        mana_rules["mana_charge_time_per_point_above_threshold"],
        mana_rules["mana_charge_free_threshold"],
    )
    cast_time = (
        raw_cast_time * dialect["cast_time_mult"] * (1.0 - familiarity_cast_reduction)
        + charge_time
    )
    power_and_accuracy = config["power_and_accuracy"]
    power_final = clamp(
        1.0 + power_bonus + dialect["power_bonus_add"],
        power_and_accuracy["min_power_mult"],
        power_and_accuracy["max_power_mult"],
    )
    accuracy_final = clamp(
        power_and_accuracy["base_accuracy"] + accuracy_mod + instability["accuracy_penalty"],
        power_and_accuracy["min_accuracy"],
        power_and_accuracy["max_accuracy"],
    )
    if any(symbol_id == "prc_split" for symbol_id, _ in processing):
        split_mult = split_multiplier(stream_count, per_stream_base, split_refinement_add)
    else:
        stream_count, split_mult = 1, 1.0
    if any(symbol_id == "prc_loop" for symbol_id, _ in processing):
        loop_mult = loop_multiplier(loop_pulses, per_pulse_base, loop_refinement_add)
    else:
        loop_pulses, loop_mult = 1, 1.0
    k_rel = (
        blended_relation_multiplier(elements, blend_mode, target_element, source)
        if target_element is not None
        else 1.0
    )
    strength_before_armor = (
        mana_remaining * power_final * r_load_mult * split_mult * loop_mult * accuracy_final * k_rel
    )
    armor_mult = armor_damage_multiplier(target_armor, armor_penetration)
    final_strength = 0.0 if overload_shattered else strength_before_armor * armor_mult
    barrier_share = float(shape_symbol.get("barrier_share", 0.0)) if shape == "shp_shield" else 0.0
    retaliate_share = float(shape_symbol.get("retaliate_share", 0.0)) if shape == "shp_shield" else 0.0
    barrier_value = final_strength * barrier_share
    retaliate_damage = final_strength * retaliate_share
    dpm = final_strength / mana_cost
    effective_dps = final_strength / (cast_time + config["cast_and_interrupt"]["global_cooldown_sec"])
    dot_interval = config["dot_tick_model"]["tick_interval_sec"]
    ticks = dot_ticks(duration_sec, dot_interval) if impact == "imp_cling" else 0
    def real_damage_at(window_sec: float) -> float:
        if impact == "imp_cling":
            return dot_damage_in_window(final_strength, duration_sec, dot_interval, window_sec)
        if window_sec < 0:
            raise ValueError("window_sec cannot be negative")
        return final_strength

    def dpm_at(window_sec: float) -> float:
        return real_damage_at(window_sec) / mana_cost

    window_metrics = {
        f"{window_sec:.1f}": {
            "real_damage": real_damage_at(window_sec),
            "dpm": dpm_at(window_sec),
        }
        for window_sec in (2.5, 5.0)
    }
    area_split_radius_mult = (
        targeting_rules["sub_zone_radius_mult_by_streams"].get(str(stream_count))
        if area_split
        else None
    )
    area_sub_zone_radius_m = area_radius_m * area_split_radius_mult if area_split_radius_mult else None
    split_stream_mult = split_mult / stream_count

    return {
        "elements": elements,
        "shape": shape,
        "shape_level": shape_level,
        "processing": processing,
        "impact": impact,
        "impact_level": impact_level,
        "mana_in": mana_in,
        "mana_total": mana_cost,
        "mana_rated": mana_rated,
        "loss_total": loss_total,
        "mana_remaining": mana_remaining,
        "load_g": load_g,
        "mana_load_g": mana_load_g,
        "capacity_cp": capacity_cp,
        "load_ratio_u": load_ratio_u,
        "r_load_mult": r_load_mult,
        "instability_tier": instability["tier"],
        "cast_time_sec": cast_time,
        "mana_charge_time_sec": charge_time,
        "is_interruptible": is_interruptible(
            cast_time, config["cast_and_interrupt"]["interrupt_threshold_sec"]
        ),
        "accuracy_final": accuracy_final,
        "power_final": power_final,
        "stream_count": stream_count,
        "split_total_mult": split_mult,
        "s_final_total": final_strength,
        "s_per_stream": final_strength / stream_count,
        "s_final_before_armor": strength_before_armor,
        "target_armor": target_armor,
        "armor_damage_multiplier": armor_mult,
        "dpm": dpm,
        "dps_effective": effective_dps,
        "blend_cost": blend_cost,
        "blend_loss": blend_loss,
        "blend_cast_time": blend_time,
        "blend_load": blend_load,
        "k_rel": k_rel,
        "dot_duration_sec": duration_sec,
        "dot_ticks": ticks,
        "real_damage_at": real_damage_at,
        "dpm_at": dpm_at,
        "window_metrics": window_metrics,
        "dot_damage_window": real_damage_at,
        "overload_shattered": overload_shattered,
        "area_split": area_split,
        "targeting_mode": targeting_mode,
        "area_duration_sec": area_duration_sec,
        "interaction_flags": sorted(interaction_flags),
        "area_radius_m": area_radius_m,
        "area_sub_zone_radius_mult": area_split_radius_mult,
        "area_sub_zone_radius_m": area_sub_zone_radius_m,
        "split_stream_mult": split_stream_mult,
        "overlap_secondary_hit_efficiency": targeting_rules["overlap_secondary_hit_efficiency"],
        "overlap_single_target_mult": (
            min(1.0, split_stream_mult * (1.0 + targeting_rules["overlap_secondary_hit_efficiency"] * (stream_count - 1)))
            if area_split
            else None
        ),
        "armor_penetration": armor_penetration,
        "pierce_targets": pierce_targets,
        "source_symbol": source_symbol,
        "source_element": source_element,
        "source_conversion_loss": source_conversion_loss,
        "source_synergy_active": source_synergy_active,
        "loop_pulses": loop_pulses,
        "loop_total_mult": loop_mult,
        "beam_line_falloff_mults": list(shape_symbol.get("line_falloff_mults", [])) if shape == "shp_beam" else [],
        "shield_duration_sec": shield_duration_sec,
        "barrier_value": barrier_value,
        "retaliate_damage": retaliate_damage,
        "trap_arm_time_sec": float(impact_symbol.get("arm_time_sec", 0.0)) if impact == "imp_trig" else 0.0,
        "trap_duration_sec": trap_duration_sec if impact == "imp_trig" else 0.0,
        "max_active_traps": int(impact_symbol.get("max_active_traps", 0)) if impact == "imp_trig" else 0,
    }


def simulate_candidate(
    candidate: Candidate,
    *,
    mana_in: float = 40.0,
    character_level: int = 3,
    blend_mode: str | None = None,
    dialect_id: str = "dialect_harmony",
    familiarity_rank: int = 0,
    spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return simulate(
        elements=candidate.elements,
        shape=candidate.shape,
        shape_level=candidate.shape_level,
        processing=candidate.processing,
        impact=candidate.impact,
        impact_level=candidate.impact_level,
        mana_in=mana_in,
        character_level=character_level,
        blend_mode=blend_mode,
        dialect_id=dialect_id,
        familiarity_rank=familiarity_rank,
        spec=spec,
    )
