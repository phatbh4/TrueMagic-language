from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from simulator.core.spec import load_spec, symbols_by_id
from simulator.pipeline.engine import simulate
from simulator.circle.model import CircleModel, SourceSlot, TierSlot

DEFAULT_LOW_MANA_EFFICIENCY_LOSS_THRESHOLD = 0.40


@dataclass(frozen=True)
class ValidationErrorItem:
    category: str
    code: str
    message: str
    field: str

    def to_dict(self) -> dict[str, str]:
        return {
            "category": self.category,
            "code": self.code,
            "message": self.message,
            "field": self.field,
        }


def _instability_entry(load_ratio_u: float, spec: dict[str, Any]) -> dict[str, Any]:
    tiers = spec["config"]["load_capacity_model"]["instability_tiers"]
    return next(
        (
            tier
            for tier in tiers
            if tier["u_min"] <= load_ratio_u <= tier["u_max"]
            and (tier["tier"] == 0 or load_ratio_u > tier["u_min"])
        ),
        tiers[-1],
    )


def _extract_raw_dict(circle_or_dict: CircleModel | dict[str, Any]) -> dict[str, Any]:
    if isinstance(circle_or_dict, CircleModel):
        return circle_or_dict.to_dict()
    return circle_or_dict


def validate_circle(
    circle_or_dict: CircleModel | dict[str, Any],
    *,
    spec: dict[str, Any] | None = None,
) -> list[ValidationErrorItem]:
    """Validate a CircleModel or raw dict against DSL 3.1.1-partA rules.

    Emits structured errors under the three official categories:
    SYNTAX_ERROR, TYPE_COMPATIBILITY_ERROR, and RESOURCE_LIMIT_ERROR.
    """
    source_spec = spec if spec is not None else load_spec()
    symbol_map = symbols_by_id(source_spec)
    config = source_spec["config"]
    pipeline_rules = config["pipeline_rules"]
    type_sigs = config["type_system"]["tier_signatures"]
    mana_rules = config["mana_economy"]
    valid_ref_levels = set(pipeline_rules["refinement_levels"])

    data = _extract_raw_dict(circle_or_dict)
    errors: list[ValidationErrorItem] = []

    # Optional explicit tier_order check (if caller supplies an ordered tier sequence)
    if "tier_order" in data and data["tier_order"] is not None:
        order = list(data["tier_order"])
        if order != sorted(order) or len(order) != len(set(order)):
            errors.append(
                ValidationErrorItem(
                    category="SYNTAX_ERROR",
                    code="ERR_INVALID_TIER_ORDER",
                    message=f"Tiers must appear in strictly ascending order 1..5, got {order}.",
                    field="tier_order",
                )
            )

    selected_symbol_ids: list[str] = []

    # Tier 1: Source (required)
    raw_source = data.get("source")
    mana_in: float | None = None
    if not isinstance(raw_source, dict) or not raw_source.get("symbol"):
        errors.append(
            ValidationErrorItem(
                category="SYNTAX_ERROR",
                code="ERR_MISSING_REQUIRED_TIER",
                message="Tier 1 (source) is required.",
                field="source",
            )
        )
    else:
        src_sym_id = raw_source["symbol"]
        if src_sym_id not in symbol_map:
            errors.append(
                ValidationErrorItem(
                    category="TYPE_COMPATIBILITY_ERROR",
                    code="ERR_TYPE_MISMATCH",
                    message=f"Unknown tier-1 symbol '{src_sym_id}'.",
                    field="source.symbol",
                )
            )
        else:
            src_sym = symbol_map[src_sym_id]
            if src_sym["tier"] != 1:
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_INVALID_TIER_ORDER",
                        message=f"Symbol '{src_sym_id}' belongs to tier {src_sym['tier']}, expected tier 1.",
                        field="source.symbol",
                    )
                )
            elif (
                src_sym["input_type"] != type_sigs["1"]["in"]
                or src_sym["output_type"] != type_sigs["1"]["out"]
            ):
                errors.append(
                    ValidationErrorItem(
                        category="TYPE_COMPATIBILITY_ERROR",
                        code="ERR_TYPE_MISMATCH",
                        message=f"Symbol '{src_sym_id}' does not match tier-1 type signature.",
                        field="source.symbol",
                    )
                )
            else:
                selected_symbol_ids.append(src_sym_id)

        raw_mana = raw_source.get("mana_in")
        if raw_mana is None or isinstance(raw_mana, bool) or not isinstance(raw_mana, (int, float)):
            errors.append(
                ValidationErrorItem(
                    category="RESOURCE_LIMIT_ERROR",
                    code="ERR_MANA_OUT_OF_RANGE",
                    message="source.mana_in must be a number.",
                    field="source.mana_in",
                )
            )
        else:
            mana_in = float(raw_mana)
            if not mana_rules["min_mana_in"] <= mana_in <= mana_rules["max_mana_in"]:
                errors.append(
                    ValidationErrorItem(
                        category="RESOURCE_LIMIT_ERROR",
                        code="ERR_MANA_OUT_OF_RANGE",
                        message=(
                            f"mana_in={mana_in} outside [{mana_rules['min_mana_in']}, "
                            f"{mana_rules['max_mana_in']}]."
                        ),
                        field="source.mana_in",
                    )
                )

    # Tier 2: Elements (required, 1 or 2 distinct tier-2 symbols)
    raw_elements = data.get("elements")
    if not isinstance(raw_elements, (list, tuple)) or len(raw_elements) == 0:
        errors.append(
            ValidationErrorItem(
                category="SYNTAX_ERROR",
                code="ERR_MISSING_REQUIRED_TIER",
                message="Tier 2 (elements) requires 1 or 2 element symbols.",
                field="elements",
            )
        )
    else:
        max_elems = config["element_blending"]["max_elements"]
        if len(raw_elements) > max_elems:
            errors.append(
                ValidationErrorItem(
                    category="TYPE_COMPATIBILITY_ERROR",
                    code="ERR_TYPE_MISMATCH",
                    message=f"Tier 2 supports at most {max_elems} elements, got {len(raw_elements)}.",
                    field="elements",
                )
            )
        if (
            not config["element_blending"]["allow_duplicate_element"]
            and len(set(raw_elements)) != len(raw_elements)
        ):
            errors.append(
                ValidationErrorItem(
                    category="TYPE_COMPATIBILITY_ERROR",
                    code="ERR_DUPLICATE_BLEND_ELEMENT",
                    message=f"Duplicate element in tier-2 blend: {list(raw_elements)}.",
                    field="elements",
                )
            )
        for idx, elem_id in enumerate(raw_elements):
            if elem_id not in symbol_map:
                errors.append(
                    ValidationErrorItem(
                        category="TYPE_COMPATIBILITY_ERROR",
                        code="ERR_TYPE_MISMATCH",
                        message=f"Unknown tier-2 element '{elem_id}'.",
                        field=f"elements[{idx}]",
                    )
                )
                continue
            elem_sym = symbol_map[elem_id]
            if elem_sym["tier"] != 2:
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_INVALID_TIER_ORDER",
                        message=f"Symbol '{elem_id}' belongs to tier {elem_sym['tier']}, expected tier 2.",
                        field=f"elements[{idx}]",
                    )
                )
            elif (
                elem_sym["input_type"] != type_sigs["2"]["in"]
                or elem_sym["output_type"] != type_sigs["2"]["out"]
            ):
                errors.append(
                    ValidationErrorItem(
                        category="TYPE_COMPATIBILITY_ERROR",
                        code="ERR_TYPE_MISMATCH",
                        message=f"Symbol '{elem_id}' does not match tier-2 type signature.",
                        field=f"elements[{idx}]",
                    )
                )
            else:
                selected_symbol_ids.append(elem_id)

    # Helper for Tier 3 & Tier 5 (required single slot with refinement level 1..3)
    def _validate_single_tiered_slot(
        field_name: str,
        expected_tier: int,
    ) -> None:
        raw_slot = data.get(field_name)
        if not isinstance(raw_slot, dict) or not raw_slot.get("symbol"):
            errors.append(
                ValidationErrorItem(
                    category="SYNTAX_ERROR",
                    code="ERR_MISSING_REQUIRED_TIER",
                    message=f"Tier {expected_tier} ({field_name}) is required.",
                    field=field_name,
                )
            )
            return
        sym_id = raw_slot["symbol"]
        level = raw_slot.get("level")
        if isinstance(level, bool) or not isinstance(level, int) or level not in valid_ref_levels:
            errors.append(
                ValidationErrorItem(
                    category="SYNTAX_ERROR",
                    code="ERR_INVALID_REFINEMENT_LEVEL",
                    message=f"{field_name}.level must be in {sorted(valid_ref_levels)}, got {level!r}.",
                    field=f"{field_name}.level",
                )
            )
        if sym_id not in symbol_map:
            errors.append(
                ValidationErrorItem(
                    category="TYPE_COMPATIBILITY_ERROR",
                    code="ERR_TYPE_MISMATCH",
                    message=f"Unknown tier-{expected_tier} symbol '{sym_id}'.",
                    field=f"{field_name}.symbol",
                )
            )
            return
        sym = symbol_map[sym_id]
        if sym["tier"] != expected_tier:
            errors.append(
                ValidationErrorItem(
                    category="SYNTAX_ERROR",
                    code="ERR_INVALID_TIER_ORDER",
                    message=f"Symbol '{sym_id}' belongs to tier {sym['tier']}, expected tier {expected_tier}.",
                    field=f"{field_name}.symbol",
                )
            )
            return
        sig = type_sigs[str(expected_tier)]
        if sym["input_type"] != sig["in"] or sym["output_type"] != sig["out"]:
            errors.append(
                ValidationErrorItem(
                    category="TYPE_COMPATIBILITY_ERROR",
                    code="ERR_TYPE_MISMATCH",
                    message=f"Symbol '{sym_id}' does not match tier-{expected_tier} type signature.",
                    field=f"{field_name}.symbol",
                )
            )
            return
        selected_symbol_ids.append(sym_id)

    _validate_single_tiered_slot("shape", 3)

    # Tier 4: Processing (optional, 0..2 distinct tier-4 symbols)
    raw_proc = data.get("processing", [])
    if not isinstance(raw_proc, (list, tuple)):
        errors.append(
            ValidationErrorItem(
                category="SYNTAX_ERROR",
                code="ERR_INVALID_TIER_ORDER",
                message="processing must be a list of tier-4 slots.",
                field="processing",
            )
        )
    else:
        if len(raw_proc) > pipeline_rules["max_tier4_symbols"]:
            errors.append(
                ValidationErrorItem(
                    category="SYNTAX_ERROR",
                    code="ERR_EXCEED_MAX_TIER4",
                    message=(
                        f"Tier 4 allows at most {pipeline_rules['max_tier4_symbols']} symbols, "
                        f"got {len(raw_proc)}."
                    ),
                    field="processing",
                )
            )
        seen_t4: set[str] = set()
        for idx, raw_slot in enumerate(raw_proc):
            if not isinstance(raw_slot, dict) or not raw_slot.get("symbol"):
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_INVALID_TIER_ORDER",
                        message=f"processing[{idx}] must specify a symbol.",
                        field=f"processing[{idx}]",
                    )
                )
                continue
            sym_id = raw_slot["symbol"]
            level = raw_slot.get("level")
            if isinstance(level, bool) or not isinstance(level, int) or level not in valid_ref_levels:
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_INVALID_REFINEMENT_LEVEL",
                        message=f"processing[{idx}].level must be in {sorted(valid_ref_levels)}, got {level!r}.",
                        field=f"processing[{idx}].level",
                    )
                )
            if not pipeline_rules["allow_duplicate_tier4"] and sym_id in seen_t4:
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_DUPLICATE_TIER4_SYMBOL",
                        message=f"Duplicate tier-4 symbol '{sym_id}'.",
                        field=f"processing[{idx}].symbol",
                    )
                )
            seen_t4.add(sym_id)
            if sym_id not in symbol_map:
                errors.append(
                    ValidationErrorItem(
                        category="TYPE_COMPATIBILITY_ERROR",
                        code="ERR_TYPE_MISMATCH",
                        message=f"Unknown tier-4 symbol '{sym_id}'.",
                        field=f"processing[{idx}].symbol",
                    )
                )
                continue
            sym = symbol_map[sym_id]
            if sym["tier"] != 4:
                errors.append(
                    ValidationErrorItem(
                        category="SYNTAX_ERROR",
                        code="ERR_INVALID_TIER_ORDER",
                        message=f"Symbol '{sym_id}' belongs to tier {sym['tier']}, expected tier 4.",
                        field=f"processing[{idx}].symbol",
                    )
                )
                continue
            sig = type_sigs["4"]
            if sym["input_type"] != sig["in"] or sym["output_type"] != sig["out"]:
                errors.append(
                    ValidationErrorItem(
                        category="TYPE_COMPATIBILITY_ERROR",
                        code="ERR_TYPE_MISMATCH",
                        message=f"Symbol '{sym_id}' does not match tier-4 type signature.",
                        field=f"processing[{idx}].symbol",
                    )
                )
                continue
            selected_symbol_ids.append(sym_id)

    _validate_single_tiered_slot("impact", 5)

    # Pairwise incompatibility check from spec's incompatible_with lists
    selected_set = set(selected_symbol_ids)
    reported_pairs: set[tuple[str, str]] = set()
    for sym_id in selected_symbol_ids:
        for blocked in symbol_map[sym_id].get("incompatible_with", []):
            if blocked in selected_set:
                pair = tuple(sorted((sym_id, blocked)))
                if pair not in reported_pairs:
                    reported_pairs.add(pair)
                    errors.append(
                        ValidationErrorItem(
                            category="TYPE_COMPATIBILITY_ERROR",
                            code="ERR_INCOMPATIBLE_SYMBOLS",
                            message=f"Symbols '{pair[0]}' and '{pair[1]}' are incompatible.",
                            field="symbols",
                        )
                    )

    # Character level & level mana cap
    char_level = data.get("character_level", 3)
    level_caps = mana_rules["level_mana_caps"]
    if isinstance(char_level, bool) or not isinstance(char_level, int) or str(char_level) not in level_caps:
        errors.append(
            ValidationErrorItem(
                category="RESOURCE_LIMIT_ERROR",
                code="ERR_EXCEED_LEVEL_MANA_CAP",
                message=f"character_level={char_level!r} is outside configured levels 1..{len(level_caps)}.",
                field="character_level",
            )
        )
    elif mana_in is not None and mana_in > level_caps[str(char_level)]:
        errors.append(
            ValidationErrorItem(
                category="RESOURCE_LIMIT_ERROR",
                code="ERR_EXCEED_LEVEL_MANA_CAP",
                message=(
                    f"mana_in={mana_in} exceeds level-{char_level} mana cap "
                    f"({level_caps[str(char_level)]})."
                ),
                field="source.mana_in",
            )
        )

    # Dialect, targeting_mode, familiarity_rank
    valid_dialects = {d["id"] for d in config["dialects"]}
    dialect_id = data.get("dialect_id", "dialect_harmony")
    if dialect_id not in valid_dialects:
        errors.append(
            ValidationErrorItem(
                category="TYPE_COMPATIBILITY_ERROR",
                code="ERR_TYPE_MISMATCH",
                message=f"Unknown dialect_id '{dialect_id}'.",
                field="dialect_id",
            )
        )

    valid_targeting = set(config["area_split_rule"]["targeting_modes"].keys())
    targeting_mode = data.get("targeting_mode", config["area_split_rule"]["default_targeting_mode"])
    if targeting_mode not in valid_targeting:
        errors.append(
            ValidationErrorItem(
                category="TYPE_COMPATIBILITY_ERROR",
                code="ERR_TYPE_MISMATCH",
                message=f"Unknown targeting_mode '{targeting_mode}'.",
                field="targeting_mode",
            )
        )

    fam_rank = data.get("familiarity_rank", 0)
    max_rank = config["familiarity"]["max_rank"]
    if isinstance(fam_rank, bool) or not isinstance(fam_rank, int) or not 0 <= fam_rank <= max_rank:
        errors.append(
            ValidationErrorItem(
                category="RESOURCE_LIMIT_ERROR",
                code="ERR_MANA_OUT_OF_RANGE",
                message=f"familiarity_rank must be an integer in [0, {max_rank}], got {fam_rank!r}.",
                field="familiarity_rank",
            )
        )

    # Roguelike inventory filter (optional; active only when available_symbols is provided)
    available = data.get("available_symbols")
    if available is not None:
        available_set = set(available)
        for sym_id in selected_symbol_ids:
            if sym_id not in available_set:
                errors.append(
                    ValidationErrorItem(
                        category="RESOURCE_LIMIT_ERROR",
                        code="ERR_SYMBOL_NOT_UNLOCKED",
                        message=f"Symbol '{sym_id}' is not in available_symbols for this run.",
                        field="available_symbols",
                    )
                )

    return errors


def _empty_dry_run_payload(errors: list[ValidationErrorItem]) -> dict[str, Any]:
    return {
        "is_valid": False,
        "errors": [item.to_dict() for item in errors],
        "warnings": [],
        "m_in": None,
        "m_total": None,
        "l_total": None,
        "m_rem": None,
        "load_g": None,
        "mana_rated": None,
        "mana_charge_time_sec": None,
        "capacity_cp": None,
        "load_ratio_u": None,
        "r_load_mult": None,
        "instability_tier": None,
        "instability_id": None,
        "instability_visual_state": None,
        "backlash_damage_ratio": None,
        "backlash_damage": None,
        "overload_shattered": None,
        "cast_time_sec": None,
        "targeting_mode": None,
        "is_interruptible": None,
        "accuracy_final": None,
        "stream_count": None,
        "split_total_mult": None,
        "s_final_total": None,
        "s_per_stream": None,
        "dot_ticks": None,
        "area_duration_sec": None,
        "s_per_tick": None,
        "dpm": None,
        "dps_effective": None,
        "structural_signature": None,
        "radicals": [],
    }


def dry_run(
    circle_or_dict: CircleModel | dict[str, Any],
    *,
    target_element: str | None = None,
    target_armor: float = 0.0,
    low_mana_efficiency_loss_threshold: float = DEFAULT_LOW_MANA_EFFICIENCY_LOSS_THRESHOLD,
    spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate and simulate a magic circle, returning the full dry_run_ui_spec payload."""
    source_spec = spec if spec is not None else load_spec()
    pre_errors = validate_circle(circle_or_dict, spec=source_spec)
    if pre_errors:
        return _empty_dry_run_payload(pre_errors)

    circle = (
        circle_or_dict
        if isinstance(circle_or_dict, CircleModel)
        else CircleModel.from_dict(circle_or_dict)
    )
    source_cost_mult = 1.0
    if (
        circle.source.source_element
        and circle.character_affinity
        and circle.source.source_element in circle.character_affinity
    ):
        source_cost_mult = float(circle.character_affinity[circle.source.source_element])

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
        target_element=target_element,
        target_armor=target_armor,
        targeting_mode=circle.targeting_mode,
        source_symbol=circle.source.symbol,
        source_element=circle.source.source_element,
        source_cost_mult=source_cost_mult,
        spec=source_spec,
    )

    instability = _instability_entry(sim["load_ratio_u"], source_spec)
    errors: list[ValidationErrorItem] = []
    if sim["overload_shattered"]:
        break_ratio = source_spec["config"]["load_capacity_model"]["overload_break_ratio"]
        errors.append(
            ValidationErrorItem(
                category="RESOURCE_LIMIT_ERROR",
                code="ERR_CRITICAL_OVERLOAD_SHATTER",
                message=(
                    f"Load ratio U={sim['load_ratio_u']:.3f} exceeds shatter limit "
                    f"{break_ratio:.2f}."
                ),
                field="load_ratio_u",
            )
        )

    warnings: list[str] = []
    if sim["is_interruptible"]:
        warnings.append("WARN_INTERRUPT_RISK_ABOVE_1_75S")
    if sim["load_ratio_u"] > 1.0:
        warnings.append("WARN_OVERLOAD_U_ABOVE_1_00")
    if sim["loss_total"] >= low_mana_efficiency_loss_threshold:
        warnings.append("WARN_LOW_MANA_EFFICIENCY")
    if sim["area_split"]:
        warnings.append("WARN_AREA_SPLIT_OVERLAP_CAPPED")

    s_per_tick = sim["s_final_total"] / sim["dot_ticks"] if sim["dot_ticks"] > 0 else 0.0
    backlash_ratio = float(instability["backlash_damage_ratio"])

    symbol_map = symbols_by_id(source_spec)
    radicals: list[str] = []
    ordered_ids = [
        circle.source.symbol,
        *circle.elements,
        circle.shape.symbol,
        *(slot.symbol for slot in circle.processing),
        circle.impact.symbol,
    ]
    for sym_id in ordered_ids:
        for rad in symbol_map[sym_id].get("radicals", []):
            if rad not in radicals:
                radicals.append(rad)

    return {
        "is_valid": len(errors) == 0,
        "errors": [item.to_dict() for item in errors],
        "warnings": warnings,
        "m_in": sim["mana_in"],
        "m_total": sim["mana_total"],
        "l_total": sim["loss_total"],
        "m_rem": sim["mana_remaining"],
        "load_g": sim["load_g"],
        "mana_rated": sim["mana_rated"],
        "mana_charge_time_sec": sim["mana_charge_time_sec"],
        "capacity_cp": sim["capacity_cp"],
        "load_ratio_u": sim["load_ratio_u"],
        "r_load_mult": sim["r_load_mult"],
        "instability_tier": sim["instability_tier"],
        "instability_id": instability["id"],
        "instability_visual_state": instability["visual_state"],
        "backlash_damage_ratio": backlash_ratio,
        "backlash_damage": sim["mana_in"] * backlash_ratio,
        "overload_shattered": sim["overload_shattered"],
        "cast_time_sec": sim["cast_time_sec"],
        "targeting_mode": sim["targeting_mode"],
        "is_interruptible": sim["is_interruptible"],
        "accuracy_final": sim["accuracy_final"],
        "stream_count": sim["stream_count"],
        "split_total_mult": sim["split_total_mult"],
        "s_final_total": sim["s_final_total"],
        "s_per_stream": sim["s_per_stream"],
        "dot_ticks": sim["dot_ticks"],
        "area_duration_sec": sim["area_duration_sec"],
        "s_per_tick": s_per_tick,
        "dpm": sim["dpm"],
        "dps_effective": sim["dps_effective"],
        "structural_signature": circle.structural_signature(),
        "radicals": radicals,
        "source_symbol": sim["source_symbol"],
        "source_element": sim["source_element"],
        "source_conversion_loss": sim["source_conversion_loss"],
        "source_synergy_active": sim["source_synergy_active"],
        "loop_pulses": sim["loop_pulses"],
        "loop_total_mult": sim["loop_total_mult"],
        "beam_line_falloff_mults": sim["beam_line_falloff_mults"],
        "shield_duration_sec": sim["shield_duration_sec"],
        "barrier_value": sim["barrier_value"],
        "retaliate_damage": sim["retaliate_damage"],
        "trap_arm_time_sec": sim["trap_arm_time_sec"],
        "trap_duration_sec": sim["trap_duration_sec"],
        "max_active_traps": sim["max_active_traps"],
    }
