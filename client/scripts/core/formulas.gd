class_name ArcaneFormulas
extends RefCounted


static func clamp_f(value: float, lower: float, upper: float) -> float:
	return maxf(lower, minf(value, upper))


static func mana_load(mana_in: float, model: Dictionary, mana_rated: float = 25.0) -> float:
	var base: float = float(model["mana_load_per_point_above_threshold"]) * maxf(
		0.0, mana_in - float(model["mana_load_free_threshold"])
	)
	var over_x: float = maxf(0.0, (mana_in - mana_rated) / float(model["mana_load_overpressure_scale"]))
	var overpressure: float = float(model["mana_load_overpressure_coefficient"]) * over_x * over_x
	return base + overpressure


static func mana_charge_time(mana_in: float, charge_rate: float, free_threshold: float) -> float:
	return charge_rate * maxf(0.0, mana_in - free_threshold)


static func capacity_base(character_level: int, model: Dictionary) -> float:
	assert(character_level >= 1, "character_level must be at least 1")
	return float(model["base_capacity_lv1"]) + float(model["capacity_per_character_level"]) * float(character_level - 1)


static func load_ratio(load_g: float, capacity_cp: float) -> float:
	assert(capacity_cp > 0.0, "capacity_cp must be positive")
	return load_g / capacity_cp


static func r_load(load_ratio_u: float, curve: Dictionary) -> float:
	assert(load_ratio_u >= 0.0, "load_ratio_u cannot be negative")
	var t1_max: float = float(curve["tier1_max_u"])
	var t1_start: float = float(curve["tier1_start_mult"])
	var t1_end: float = float(curve["tier1_end_mult"])
	if load_ratio_u <= t1_max:
		return t1_start + (t1_end - t1_start) * load_ratio_u / t1_max
	var t2_max: float = float(curve["tier2_max_u"])
	var t2_end: float = float(curve["tier2_end_mult"])
	if load_ratio_u <= t2_max:
		var span: float = t2_max - t1_max
		return t1_end + (t2_end - t1_end) * (load_ratio_u - t1_max) / span
	return maxf(
		float(curve["tier3_min_mult"]),
		t2_end - float(curve["tier3_penalty_slope"]) * (load_ratio_u - t2_max)
	)


static func total_loss_rate(
	losses: Array,
	blend_loss: float,
	dialect_blend_reduction: float,
	instability_loss: float,
	minimum: float,
	maximum: float,
	reduction_cap: float
) -> float:
	var positive: float = 0.0
	var reductions: float = dialect_blend_reduction
	for raw_val in losses:
		var v: float = float(raw_val)
		if v > 0.0:
			positive += v
		elif v < 0.0:
			reductions += -v
	var base: float = positive + blend_loss - minf(reductions, reduction_cap)
	return clamp_f(base + instability_loss, minimum, maximum)


static func split_multiplier(stream_count: int, base_multiplier: float, refinement_add: float) -> float:
	assert(stream_count >= 1, "stream_count must be at least 1")
	var per_stream: float = minf(base_multiplier + refinement_add, 1.0 / float(stream_count))
	return minf(1.0, float(stream_count) * per_stream)


static func loop_multiplier(pulse_count: int, base_multiplier: float, refinement_add: float) -> float:
	assert(pulse_count >= 1, "pulse_count must be at least 1")
	var per_pulse: float = minf(base_multiplier + refinement_add, 1.0 / float(pulse_count))
	return minf(1.0, float(pulse_count) * per_pulse)


static func is_interruptible(cast_time_sec: float, threshold_sec: float) -> bool:
	return cast_time_sec > threshold_sec


static func dot_ticks(duration_sec: float, tick_interval_sec: float) -> int:
	return int(floor(duration_sec / tick_interval_sec + 1e-12))


static func armor_damage_multiplier(armor: float, armor_penetration: float = 0.0) -> float:
	return 1.0 - armor * (1.0 - armor_penetration)
