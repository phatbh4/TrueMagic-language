from __future__ import annotations

import math
from collections.abc import Iterable
from typing import Any


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(value, upper))


def mana_load(mana_in: float, model: dict[str, Any], mana_rated: float = 25.0) -> float:
    base = model["mana_load_per_point_above_threshold"] * max(
        0.0, mana_in - model["mana_load_free_threshold"]
    )
    overpressure = model["mana_load_overpressure_coefficient"] * max(
        0.0,
        (mana_in - mana_rated) / model["mana_load_overpressure_scale"],
    ) ** 2
    return base + overpressure


def mana_charge_time(mana_in: float, charge_rate: float, free_threshold: float) -> float:
    return charge_rate * max(0.0, mana_in - free_threshold)


def capacity_base(character_level: int, model: dict[str, Any]) -> float:
    if character_level < 1:
        raise ValueError("character_level must be at least 1")
    return model["base_capacity_lv1"] + model["capacity_per_character_level"] * (character_level - 1)


def load_ratio(load_g: float, capacity_cp: float) -> float:
    if capacity_cp <= 0:
        raise ValueError("capacity_cp must be positive")
    return load_g / capacity_cp


def r_load(load_ratio_u: float, curve: dict[str, float]) -> float:
    if load_ratio_u < 0:
        raise ValueError("load_ratio_u cannot be negative")
    if load_ratio_u <= curve["tier1_max_u"]:
        return curve["tier1_start_mult"] + (curve["tier1_end_mult"] - curve["tier1_start_mult"]) * load_ratio_u / curve["tier1_max_u"]
    if load_ratio_u <= curve["tier2_max_u"]:
        span = curve["tier2_max_u"] - curve["tier1_max_u"]
        return curve["tier1_end_mult"] + (curve["tier2_end_mult"] - curve["tier1_end_mult"]) * (load_ratio_u - curve["tier1_max_u"]) / span
    return max(curve["tier3_min_mult"], curve["tier2_end_mult"] - curve["tier3_penalty_slope"] * (load_ratio_u - curve["tier2_max_u"]))


def total_loss_rate(
    losses: Iterable[float],
    blend_loss: float,
    dialect_blend_reduction: float,
    instability_loss: float,
    minimum: float,
    maximum: float,
    reduction_cap: float,
) -> float:
    positive = sum(max(value, 0.0) for value in losses)
    reductions = sum(max(-value, 0.0) for value in losses) + dialect_blend_reduction
    base = positive + blend_loss - min(reductions, reduction_cap)
    return clamp(base + instability_loss, minimum, maximum)


def split_multiplier(stream_count: int, base_multiplier: float, refinement_add: float) -> float:
    if stream_count < 1:
        raise ValueError("stream_count must be at least 1")
    per_stream = min(base_multiplier + refinement_add, 1.0 / stream_count)
    return min(1.0, stream_count * per_stream)


def loop_multiplier(pulse_count: int, base_multiplier: float, refinement_add: float) -> float:
    """Temporal loop multiplier obeying DL1 energy conservation (M_loop <= 1.00)."""
    if pulse_count < 1:
        raise ValueError("pulse_count must be at least 1")
    per_pulse = min(base_multiplier + refinement_add, 1.0 / pulse_count)
    return min(1.0, pulse_count * per_pulse)


def is_interruptible(cast_time_sec: float, threshold_sec: float) -> bool:
    if cast_time_sec < 0 or threshold_sec < 0:
        raise ValueError("cast time and interrupt threshold must be non-negative")
    return cast_time_sec > threshold_sec


def dot_ticks(duration_sec: float, tick_interval_sec: float) -> int:
    if duration_sec < 0 or tick_interval_sec <= 0:
        raise ValueError("duration must be non-negative and tick interval positive")
    return math.floor(duration_sec / tick_interval_sec + 1e-12)


def dot_damage_in_window(total_damage: float, duration_sec: float, tick_interval_sec: float, window_sec: float) -> float:
    if window_sec < 0:
        raise ValueError("window_sec cannot be negative")
    ticks = dot_ticks(duration_sec, tick_interval_sec)
    if ticks == 0:
        return 0.0
    landed_ticks = min(ticks, math.floor(window_sec / tick_interval_sec + 1e-12))
    return total_damage * landed_ticks / ticks


def armor_damage_multiplier(armor: float, armor_penetration: float = 0.0) -> float:
    if not 0 <= armor <= 1 or not 0 <= armor_penetration <= 1:
        raise ValueError("armor and armor_penetration must be between 0 and 1")
    return 1.0 - armor * (1.0 - armor_penetration)
