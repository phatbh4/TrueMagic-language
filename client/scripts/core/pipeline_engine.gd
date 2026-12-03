class_name ArcanePipelineEngine
extends RefCounted

const ATOMIC_MODE_TARGETS := ["stream_count", "per_stream_mult", "pierce_targets"]


static func _interaction_adjustments(
	symbol: Dictionary,
	elements: Array,
	mode: String,
	spec: Dictionary
) -> Dictionary:
	var modes: Dictionary = spec["config"]["element_blending"]["modes"]
	var scales: Array = [1.0]
	if elements.size() == 2:
		var m: Dictionary = modes[mode]
		scales = [float(m["primary_interaction_scale"]), float(m["secondary_interaction_scale"])]
	var adjustments: Dictionary = {}
	var elem_interactions: Dictionary = symbol.get("element_interactions", {})
	for i in range(elements.size()):
		var elem_id: String = String(elements[i])
		var scale: float = float(scales[i])
		var effects: Array = elem_interactions.get(elem_id, [])
		for effect in effects:
			var effect_type: String = String(effect["type"])
			var target: String = String(effect["target"])
			var value: Variant = effect["value"]
			if effect_type == "set_stat":
				var base_val: Variant = symbol.get(target, null)
				if ATOMIC_MODE_TARGETS.has(target) or value is bool:
					if is_equal_approx(scale, 1.0):
						adjustments[target] = float(value)
				elif (value is int or value is float) and (base_val is int or base_val is float):
					adjustments[target] = float(base_val) + (float(value) - float(base_val)) * scale
				elif is_equal_approx(scale, 1.0):
					adjustments[target] = float(value)
			elif effect_type.begins_with("add_"):
				if effect_type == "add_flag":
					if is_equal_approx(scale, 1.0) and bool(value):
						adjustments["flag:" + target] = true
					continue
				adjustments[target] = float(adjustments.get(target, 0.0)) + float(value) * scale
	return adjustments


static func instability_entry(load_ratio_u: float, spec: Dictionary) -> Dictionary:
	var tiers: Array = spec["config"]["load_capacity_model"]["instability_tiers"]
	for tier in tiers:
		var u_min: float = float(tier["u_min"])
		var u_max: float = float(tier["u_max"])
		var tier_idx: int = int(tier["tier"])
		if u_min <= load_ratio_u and load_ratio_u <= u_max and (tier_idx == 0 or load_ratio_u > u_min):
			return tier
	return tiers[tiers.size() - 1]


static func simulate(params: Dictionary, spec: Dictionary = {}) -> Dictionary:
	var source: Dictionary = spec if not spec.is_empty() else ArcaneSpecLoader.load_spec()
	var symbol_map: Dictionary = ArcaneSpecLoader.symbols_by_id(source)
	var config: Dictionary = source["config"]
	var mana_rules: Dictionary = config["mana_economy"]
	var capacity_model: Dictionary = config["load_capacity_model"]

	var elements: Array = params["elements"]
	var shape: String = String(params["shape"])
	var shape_level: int = int(params["shape_level"])
	var processing: Array = params.get("processing", [])
	var impact: String = String(params["impact"])
	var impact_level: int = int(params["impact_level"])
	var mana_in: float = float(params.get("mana_in", 40.0))
	var character_level: int = int(params.get("character_level", 3))
	var blend_mode: String = String(params.get("blend_mode", config["element_blending"]["default_mode"]))
	var dialect_id: String = String(params.get("dialect_id", "dialect_harmony"))
	var familiarity_rank: int = int(params.get("familiarity_rank", 0))
	var target_element: Variant = params.get("target_element", null)
	var target_armor: float = float(params.get("target_armor", 0.0))
	var targeting_mode: String = String(params.get("targeting_mode", config["area_split_rule"]["default_targeting_mode"]))
	var source_symbol: String = String(params.get("source_symbol", "src_std"))
	var source_element: Variant = params.get("source_element", null)
	var source_cost_mult: float = float(params.get("source_cost_mult", 1.0))

	var dialect: Dictionary = {}
	for d in config["dialects"]:
		if d["id"] == dialect_id:
			dialect = d
			break

	var weights: Array = ArcaneBlending.weights_for(elements, blend_mode, source)
	var pk: String = ArcaneBlending.pair_kind(elements, source)
	var overhead: Variant = config["element_blending"]["pair_overheads"].get(pk, null) if not pk.is_empty() else null
	var blend_cost: int = int(overhead["mana_cost_add"]) if overhead != null else 0
	var blend_loss: float = float(overhead["loss_rate_add"]) if overhead != null else 0.0
	var blend_time: float = float(overhead["cast_time_add"]) if overhead != null else 0.0
	var blend_load: float = float(overhead["load_cost_add"]) if overhead != null else 0.0

	var elem_cost_f: float = 0.0
	var elem_loss: float = 0.0
	var elem_cast_max: float = 0.0
	var elem_power: float = 0.0
	var elem_acc: float = 0.0
	var elem_load_sum: float = 0.0
	for i in range(elements.size()):
		var esym: Dictionary = symbol_map[elements[i]]
		var w: float = float(weights[i])
		elem_cost_f += w * float(esym["mana_cost"])
		elem_loss += w * float(esym["loss_rate"])
		elem_cast_max = maxf(elem_cast_max, float(esym["cast_time"]))
		elem_power += w * float(esym["power_bonus"])
		elem_acc += w * float(esym["accuracy_mod"])
		elem_load_sum += w * float(esym["load_cost"])
	var element_cost: int = int(elem_cost_f + 0.5) + blend_cost
	var element_cast: float = elem_cast_max + blend_time
	var element_load: float = elem_load_sum + blend_load

	var src_sym: Dictionary = symbol_map[source_symbol]
	var shape_symbol: Dictionary = symbol_map[shape]
	var impact_symbol: Dictionary = symbol_map[impact]

	var shape_ref_all: Variant = shape_symbol.get("refinement", null)
	var shape_ref_lv: Dictionary = shape_ref_all.get(str(shape_level), {}) if shape_ref_all is Dictionary else {}
	var area_radius_m: float = float(shape_symbol.get("base_radius_m", 0.0)) + float(shape_ref_lv.get("delta_radius_m", 0.0))
	var area_duration_sec: float = float(shape_symbol.get("area_duration_sec", 0.0))
	var shield_duration_sec: float = float(shape_symbol.get("shield_duration_sec", 0.0))

	var selected: Array = [
		{"sym": src_sym, "lv": 1},
		{"sym": shape_symbol, "lv": shape_level},
	]
	for p in processing:
		selected.append({"sym": symbol_map[p["symbol"]], "lv": int(p["level"])})
	selected.append({"sym": impact_symbol, "lv": impact_level})

	var mana_cost: float = mana_in * source_cost_mult + float(src_sym["mana_cost"]) + float(element_cost)
	var loss_components: Array = [float(src_sym["loss_rate"]), elem_loss]
	var raw_cast_time: float = float(src_sym["cast_time"]) + element_cast
	var load_g: float = float(src_sym["load_cost"]) + element_load
	var power_bonus: float = elem_power
	var accuracy_mod: float = elem_acc
	var capacity_bonus: float = 0.0
	var stream_count: int = 1
	var per_stream_base: float = 1.0
	var split_refinement_add: float = 0.0
	var loop_pulses: int = 1
	var per_pulse_base: float = 1.0
	var loop_refinement_add: float = 0.0
	var duration_sec: float = float(config["dot_tick_model"].get("duration_sec", impact_symbol.get("duration_sec", 0.0)))
	var trap_duration_sec: float = float(impact_symbol.get("trap_duration_sec", 0.0))
	var armor_penetration: float = float(impact_symbol.get("armor_penetration", 0.0))
	var pierce_targets: int = int(impact_symbol.get("pierce_targets", 1))
	var interaction_flags: Dictionary = {}

	var has_split: bool = false
	var has_loop: bool = false
	for idx in range(1, selected.size()):
		var entry: Dictionary = selected[idx]
		var sym: Dictionary = entry["sym"]
		var lv: int = int(entry["lv"])
		var sym_id: String = String(sym["id"])
		var ref_all: Variant = sym.get("refinement", null)
		var ref: Dictionary = ref_all.get(str(lv), {}) if ref_all is Dictionary else {}
		var stat_loss: float = float(sym["loss_rate"]) + float(ref.get("delta_loss", 0.0))
		var stat_cast: float = float(sym["cast_time"]) + float(ref.get("delta_cast_time", 0.0))
		var stat_load: float = float(sym["load_cost"]) + float(ref.get("delta_load", 0.0))
		var stat_power: float = float(sym["power_bonus"]) + float(ref.get("delta_power", 0.0))
		var stat_acc: float = float(sym["accuracy_mod"]) + float(ref.get("delta_accuracy", 0.0))
		var inter: Dictionary = _interaction_adjustments(sym, elements, blend_mode, source)
		stat_loss += float(inter.get("loss_rate", 0.0))
		stat_cast += float(inter.get("cast_time", 0.0))
		stat_load += float(inter.get("load_cost", 0.0))
		stat_power += float(inter.get("power_bonus", 0.0))
		stat_acc += float(inter.get("accuracy", 0.0)) + float(inter.get("accuracy_mod", 0.0))
		for k in inter.keys():
			var ks: String = String(k)
			if ks.begins_with("flag:") and bool(inter[k]):
				interaction_flags[ks.substr(5)] = true
		capacity_bonus += float(sym["capacity_bonus"]) + float(ref.get("delta_capacity", 0.0)) + float(inter.get("capacity_bonus", 0.0))
		mana_cost += float(sym["mana_cost"])
		loss_components.append(stat_loss)
		raw_cast_time += stat_cast
		load_g += stat_load
		power_bonus += stat_power
		accuracy_mod += stat_acc

		if sym_id == "prc_split":
			has_split = true
			stream_count = int(inter.get("stream_count", sym["stream_count"]))
			per_stream_base = float(inter.get("per_stream_mult", sym["per_stream_mult"]))
			var mult_add: float = float(ref.get("per_stream_mult_add", 0.0))
			if elements.has("elem_water"):
				split_refinement_add += mult_add * 0.5
			else:
				split_refinement_add += mult_add
		if sym_id == "prc_loop":
			has_loop = true
			loop_pulses = int(inter.get("loop_pulses", sym["loop_pulses"]))
			per_pulse_base = float(inter.get("per_pulse_mult", sym["per_pulse_mult"]))
			loop_refinement_add += float(ref.get("per_pulse_mult_add", 0.0))
		if sym_id == "prc_comp" and area_radius_m > 0.0:
			area_radius_m *= float(sym.get("area_radius_mult", 1.0))
		if sym_id == impact:
			duration_sec = float(sym.get("duration_sec", 0.0)) + float(inter.get("duration_sec", 0.0))
			trap_duration_sec = float(sym.get("trap_duration_sec", 0.0)) + float(inter.get("trap_duration_sec", 0.0))
			armor_penetration = float(inter.get("armor_penetration", armor_penetration)) + float(ref.get("delta_armor_penetration", 0.0))
			pierce_targets = int(inter.get("pierce_targets", pierce_targets))
		if sym_id == shape:
			area_duration_sec = float(sym.get("area_duration_sec", 0.0)) + float(inter.get("area_duration_sec", 0.0))
			shield_duration_sec = float(sym.get("shield_duration_sec", 0.0)) + float(inter.get("shield_duration_sec", 0.0))

	var area_split: bool = shape == "shp_area" and has_split
	var area_rules: Dictionary = config["area_split_rule"]
	var targeting_rules: Dictionary = area_rules["targeting_modes"][targeting_mode]
	if area_split:
		load_g += float(targeting_rules["combo_load_cost_add"])
		raw_cast_time += float(area_rules["combo_cast_time_add"])
	if interaction_flags.has("blocks_movement") and area_split:
		area_duration_sec *= float(area_rules["blocks_movement_duration_mult_with_split"])

	var mr_cfg: Dictionary = capacity_model["mana_rated"]
	var mana_rated: float = float(mr_cfg["four_tier_lv1_base"])
	for entry in selected:
		var sym: Dictionary = entry["sym"]
		var lv: int = int(entry["lv"])
		var tier_num: int = int(sym["tier"])
		if tier_num == 3 or tier_num == 5:
			mana_rated += float(lv - 1) * float(mr_cfg["refinement_bonus_per_level_above_lv1"])
		if sym["id"] == "prc_stab":
			mana_rated += float(mr_cfg["prc_stab_bonus_by_level"][str(lv)])
	var mana_load_g: float = ArcaneFormulas.mana_load(mana_in, capacity_model, mana_rated)
	load_g += mana_load_g

	var fam_cfg: Dictionary = config["familiarity"]
	var fam_cap: float = minf(float(fam_cfg["max_capacity_bonus"]), float(fam_cfg["capacity_bonus_per_rank"]) * float(familiarity_rank))
	var extra_cp_bonus: float = float(params.get("extra_cp_bonus", 0.0))
	var cp_raw: float = ArcaneFormulas.capacity_base(character_level, capacity_model) + capacity_bonus + fam_cap + extra_cp_bonus
	var capacity_cp: float = maxf(float(capacity_model["min_capacity"]), cp_raw * float(dialect["capacity_mult"]))
	var load_ratio_u: float = ArcaneFormulas.load_ratio(load_g, capacity_cp)
	var instab: Dictionary = instability_entry(load_ratio_u, source)
	var overload_shattered: bool = load_ratio_u > float(capacity_model["overload_break_ratio"])

	var source_conversion_loss: float = 0.0
	var source_synergy_active: bool = false
	var src_rules: Variant = config.get("source_element_rules", null)
	if (
		src_rules is Dictionary
		and bool(src_rules.get("enabled", false))
		and bool(src_sym.get("supports_source_element", false))
		and source_element != null
	):
		var src_e: String = String(source_element)
		for i in range(elements.size()):
			var e: String = String(elements[i])
			var w: float = float(weights[i])
			if src_e == e:
				continue
			if ArcaneBlending.is_synergy_pair(src_e, e, source):
				if elements.size() == 1:
					source_conversion_loss += w * float(src_rules["single_synergy_conversion_loss"])
			else:
				source_conversion_loss += w * float(src_rules["counter_conversion_loss"])
		if pk == "synergy_pair" and elements.has(src_e):
			source_synergy_active = true
			power_bonus += float(src_rules["synergy_base_power_bonus"])
			var p_bonus: Dictionary = src_rules["synergy_primary_t5_bonuses"].get(elements[0], {})
			var matched: bool = String(p_bonus.get("impact", "")) == impact or (p_bonus.get("impacts", []) as Array).has(impact)
			if matched:
				power_bonus += float(p_bonus.get("power_bonus_add", 0.0))
				if p_bonus.has("armor_penetration_add"):
					armor_penetration = ArcaneFormulas.clamp_f(armor_penetration + float(p_bonus["armor_penetration_add"]), 0.0, 1.0)
				if impact == "imp_cling" and p_bonus.has("cling_slow_percent"):
					interaction_flags["slow_30_pct"] = true

	var dialect_blend_red: float = float(dialect["blend_loss_reduction"]) if elements.size() == 2 else 0.0
	var loss_total: float = ArcaneFormulas.total_loss_rate(
		loss_components,
		blend_loss + source_conversion_loss,
		dialect_blend_red,
		float(instab["extra_loss_rate"]),
		float(mana_rules["min_loss_rate"]),
		float(mana_rules["max_loss_rate"]),
		float(mana_rules["max_loss_reduction"])
	)
	var mana_remaining: float = mana_in * (1.0 - loss_total)
	var r_load_mult: float = ArcaneFormulas.r_load(load_ratio_u, capacity_model["r_load_curve"])
	var fam_cast_red: float = minf(float(fam_cfg["max_cast_time_reduction"]), float(fam_cfg["cast_time_reduction_per_rank"]) * float(familiarity_rank))
	var charge_time: float = ArcaneFormulas.mana_charge_time(
		mana_in,
		float(mana_rules["mana_charge_time_per_point_above_threshold"]),
		float(mana_rules["mana_charge_free_threshold"])
	)
	var cast_time: float = raw_cast_time * float(dialect["cast_time_mult"]) * (1.0 - fam_cast_red) + charge_time

	var pa: Dictionary = config["power_and_accuracy"]
	var power_final: float = ArcaneFormulas.clamp_f(1.0 + power_bonus + float(dialect["power_bonus_add"]), float(pa["min_power_mult"]), float(pa["max_power_mult"]))
	var accuracy_final: float = ArcaneFormulas.clamp_f(float(pa["base_accuracy"]) + accuracy_mod + float(instab["accuracy_penalty"]), float(pa["min_accuracy"]), float(pa["max_accuracy"]))
	var split_mult: float = ArcaneFormulas.split_multiplier(stream_count, per_stream_base, split_refinement_add) if has_split else 1.0
	if not has_split:
		stream_count = 1
	var loop_mult: float = ArcaneFormulas.loop_multiplier(loop_pulses, per_pulse_base, loop_refinement_add) if has_loop else 1.0
	if not has_loop:
		loop_pulses = 1
	var k_rel: float = ArcaneBlending.blended_relation_multiplier(elements, blend_mode, String(target_element), source) if target_element != null else 1.0
	var strength_before_armor: float = mana_remaining * power_final * r_load_mult * split_mult * loop_mult * accuracy_final * k_rel
	var armor_mult: float = ArcaneFormulas.armor_damage_multiplier(target_armor, armor_penetration)
	var final_strength: float = 0.0 if overload_shattered else strength_before_armor * armor_mult
	var barrier_value: float = final_strength * float(shape_symbol.get("barrier_share", 0.0)) if shape == "shp_shield" else 0.0
	var retaliate_damage: float = final_strength * float(shape_symbol.get("retaliate_share", 0.0)) if shape == "shp_shield" else 0.0
	var dpm: float = final_strength / mana_cost
	var dps_effective: float = final_strength / (cast_time + float(config["cast_and_interrupt"]["global_cooldown_sec"]))
	var ticks: int = ArcaneFormulas.dot_ticks(duration_sec, float(config["dot_tick_model"]["tick_interval_sec"])) if impact == "imp_cling" else 0

	var falloff: Array = []
	if shape == "shp_beam":
		for v in shape_symbol.get("line_falloff_mults", []):
			falloff.append(float(v))

	return {
		"mana_in": mana_in,
		"mana_total": mana_cost,
		"mana_rated": mana_rated,
		"loss_total": loss_total,
		"mana_remaining": mana_remaining,
		"load_g": load_g,
		"capacity_cp": capacity_cp,
		"load_ratio_u": load_ratio_u,
		"r_load_mult": r_load_mult,
		"instability_tier": int(instab["tier"]),
		"instability_id": String(instab["id"]),
		"instability_visual_state": String(instab["visual_state"]),
		"backlash_damage_ratio": float(instab["backlash_damage_ratio"]),
		"backlash_damage": mana_in * float(instab["backlash_damage_ratio"]),
		"cast_time_sec": cast_time,
		"mana_charge_time_sec": charge_time,
		"is_interruptible": ArcaneFormulas.is_interruptible(cast_time, float(config["cast_and_interrupt"]["interrupt_threshold_sec"])),
		"accuracy_final": accuracy_final,
		"stream_count": stream_count,
		"split_total_mult": split_mult,
		"s_final_total": final_strength,
		"s_per_stream": final_strength / float(stream_count),
		"dpm": dpm,
		"dps_effective": dps_effective,
		"dot_ticks": ticks,
		"overload_shattered": overload_shattered,
		"area_split": area_split,
		"targeting_mode": targeting_mode,
		"area_duration_sec": area_duration_sec,
		"source_symbol": source_symbol,
		"source_element": source_element,
		"source_conversion_loss": source_conversion_loss,
		"source_synergy_active": source_synergy_active,
		"loop_pulses": loop_pulses,
		"loop_total_mult": loop_mult,
		"beam_line_falloff_mults": falloff,
		"shield_duration_sec": shield_duration_sec,
		"barrier_value": barrier_value,
		"retaliate_damage": retaliate_damage,
		"trap_arm_time_sec": float(impact_symbol.get("arm_time_sec", 0.0)) if impact == "imp_trig" else 0.0,
		"trap_duration_sec": trap_duration_sec if impact == "imp_trig" else 0.0,
		"max_active_traps": int(impact_symbol.get("max_active_traps", 0)) if impact == "imp_trig" else 0,
	}
