class_name ArcaneCircleCompiler
extends RefCounted

const DEFAULT_LOW_MANA_EFFICIENCY_LOSS_THRESHOLD := 0.40


static func _err(category: String, code: String, message: String, field: String) -> Dictionary:
	return {
		"category": category,
		"code": code,
		"message": message,
		"field": field,
	}


static func _is_valid_int_level(val: Variant, valid_levels: Array) -> bool:
	if val is bool:
		return false
	if val is int:
		return valid_levels.has(val)
	if val is float and is_equal_approx(val, round(val)):
		return valid_levels.has(int(val))
	return false


static func structural_signature(circle: Dictionary) -> String:
	var src: Dictionary = circle["source"]
	var src_sym: String = String(src["symbol"])
	var src_elem: Variant = src.get("source_element", null)
	var src_part: String = src_sym + ":" + String(src_elem) if src_elem != null and not String(src_elem).is_empty() else src_sym

	var elem_strs: PackedStringArray = PackedStringArray()
	for e in circle["elements"]:
		elem_strs.append(String(e))
	var elem_part: String = "|".join(elem_strs)

	var shape: Dictionary = circle["shape"]
	var shape_part: String = String(shape["symbol"]) + "@" + str(int(shape["level"]))

	var proc_list: Array = (circle.get("processing", []) as Array).duplicate()
	proc_list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return String(a["symbol"]) < String(b["symbol"]))
	var proc_strs: PackedStringArray = PackedStringArray()
	for p in proc_list:
		proc_strs.append(String(p["symbol"]) + "@" + str(int(p["level"])))
	var proc_part: String = ",".join(proc_strs) if proc_strs.size() > 0 else "none"

	var imp: Dictionary = circle["impact"]
	var imp_part: String = String(imp["symbol"]) + "@" + str(int(imp["level"]))

	var dialect_id: String = String(circle.get("dialect_id", "dialect_harmony"))
	var targeting_mode: String = String(circle.get("targeting_mode", "auto_lock"))
	return "%s->%s->%s->%s->%s[%s|%s]" % [src_part, elem_part, shape_part, proc_part, imp_part, dialect_id, targeting_mode]


static func validate_circle(data: Dictionary, spec: Dictionary = {}) -> Array:
	var source_spec: Dictionary = spec if not spec.is_empty() else ArcaneSpecLoader.load_spec()
	var symbol_map: Dictionary = ArcaneSpecLoader.symbols_by_id(source_spec)
	var config: Dictionary = source_spec["config"]
	var pipeline_rules: Dictionary = config["pipeline_rules"]
	var type_sigs: Dictionary = config["type_system"]["tier_signatures"]
	var mana_rules: Dictionary = config["mana_economy"]
	var valid_ref_levels: Array = []
	for lv in pipeline_rules["refinement_levels"]:
		valid_ref_levels.append(int(lv))

	var errors: Array = []
	var selected_ids: Array = []

	# Tier 1: Source
	var raw_source: Variant = data.get("source", null)
	var mana_in: Variant = null
	if not (raw_source is Dictionary) or not raw_source.has("symbol") or String(raw_source["symbol"]).is_empty():
		errors.append(_err("SYNTAX_ERROR", "ERR_MISSING_REQUIRED_TIER", "Tier 1 (source) is required.", "source"))
	else:
		var src_id: String = String(raw_source["symbol"])
		if not symbol_map.has(src_id):
			errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Unknown tier-1 symbol: " + src_id, "source.symbol"))
		else:
			var src_sym: Dictionary = symbol_map[src_id]
			if int(src_sym["tier"]) != 1:
				errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "Expected tier 1 for " + src_id, "source.symbol"))
			elif src_sym["input_type"] != type_sigs["1"]["in"] or src_sym["output_type"] != type_sigs["1"]["out"]:
				errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Tier-1 type mismatch: " + src_id, "source.symbol"))
			else:
				selected_ids.append(src_id)
		var raw_mana: Variant = raw_source.get("mana_in", null)
		if raw_mana == null or raw_mana is bool or not (raw_mana is int or raw_mana is float):
			errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_MANA_OUT_OF_RANGE", "source.mana_in must be a number.", "source.mana_in"))
		else:
			mana_in = float(raw_mana)
			if mana_in < float(mana_rules["min_mana_in"]) or mana_in > float(mana_rules["max_mana_in"]):
				errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_MANA_OUT_OF_RANGE", "mana_in out of range.", "source.mana_in"))

	# Tier 2: Elements
	var raw_elements: Variant = data.get("elements", null)
	if not (raw_elements is Array) or raw_elements.is_empty():
		errors.append(_err("SYNTAX_ERROR", "ERR_MISSING_REQUIRED_TIER", "Tier 2 (elements) required.", "elements"))
	else:
		if raw_elements.size() > int(config["element_blending"]["max_elements"]):
			errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Too many tier-2 elements.", "elements"))
		var seen_e: Dictionary = {}
		var has_dup_e: bool = false
		for e in raw_elements:
			if seen_e.has(e):
				has_dup_e = true
			seen_e[e] = true
		if not bool(config["element_blending"]["allow_duplicate_element"]) and has_dup_e:
			errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_DUPLICATE_BLEND_ELEMENT", "Duplicate tier-2 element.", "elements"))
		for i in range(raw_elements.size()):
			var eid: String = String(raw_elements[i])
			if not symbol_map.has(eid):
				errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Unknown element: " + eid, "elements[%d]" % i))
			elif int(symbol_map[eid]["tier"]) != 2:
				errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "Expected tier 2 for " + eid, "elements[%d]" % i))
			else:
				selected_ids.append(eid)

	# Helper for Tier 3 & Tier 5
	for pair in [["shape", 3], ["impact", 5]]:
		var field_name: String = pair[0]
		var expected_tier: int = pair[1]
		var raw_slot: Variant = data.get(field_name, null)
		if not (raw_slot is Dictionary) or not raw_slot.has("symbol") or String(raw_slot["symbol"]).is_empty():
			errors.append(_err("SYNTAX_ERROR", "ERR_MISSING_REQUIRED_TIER", "Tier %d (%s) required." % [expected_tier, field_name], field_name))
			continue
		var sid: String = String(raw_slot["symbol"])
		if not _is_valid_int_level(raw_slot.get("level", null), valid_ref_levels):
			errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_REFINEMENT_LEVEL", "Invalid refinement level.", field_name + ".level"))
		if not symbol_map.has(sid):
			errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Unknown symbol: " + sid, field_name + ".symbol"))
		elif int(symbol_map[sid]["tier"]) != expected_tier:
			errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "Wrong tier for " + sid, field_name + ".symbol"))
		else:
			selected_ids.append(sid)

	# Tier 4: Processing
	var raw_proc: Variant = data.get("processing", [])
	if not (raw_proc is Array):
		errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "processing must be an Array.", "processing"))
	else:
		if raw_proc.size() > int(pipeline_rules["max_tier4_symbols"]):
			errors.append(_err("SYNTAX_ERROR", "ERR_EXCEED_MAX_TIER4", "Exceed max tier-4 symbols.", "processing"))
		var seen_t4: Dictionary = {}
		for i in range(raw_proc.size()):
			var slot: Variant = raw_proc[i]
			if not (slot is Dictionary) or not slot.has("symbol"):
				errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "Invalid processing slot.", "processing[%d]" % i))
				continue
			var sid: String = String(slot["symbol"])
			if not _is_valid_int_level(slot.get("level", null), valid_ref_levels):
				errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_REFINEMENT_LEVEL", "Invalid tier-4 level.", "processing[%d].level" % i))
			if not bool(pipeline_rules["allow_duplicate_tier4"]) and seen_t4.has(sid):
				errors.append(_err("SYNTAX_ERROR", "ERR_DUPLICATE_TIER4_SYMBOL", "Duplicate tier-4 symbol: " + sid, "processing[%d].symbol" % i))
			seen_t4[sid] = true
			if not symbol_map.has(sid):
				errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_TYPE_MISMATCH", "Unknown tier-4 symbol: " + sid, "processing[%d].symbol" % i))
			elif int(symbol_map[sid]["tier"]) != 4:
				errors.append(_err("SYNTAX_ERROR", "ERR_INVALID_TIER_ORDER", "Wrong tier for " + sid, "processing[%d].symbol" % i))
			else:
				selected_ids.append(sid)

	# Pairwise incompatibility
	var reported_pairs: Dictionary = {}
	for sid in selected_ids:
		for blocked in symbol_map[sid].get("incompatible_with", []):
			if selected_ids.has(blocked):
				var a: String = sid if String(sid) < String(blocked) else String(blocked)
				var b: String = String(blocked) if String(sid) < String(blocked) else sid
				var key: String = a + "|" + b
				if not reported_pairs.has(key):
					reported_pairs[key] = true
					errors.append(_err("TYPE_COMPATIBILITY_ERROR", "ERR_INCOMPATIBLE_SYMBOLS", "Incompatible symbols: %s & %s" % [a, b], "symbols"))

	# Character level mana cap
	var char_level: int = int(data.get("character_level", 3))
	var level_caps: Dictionary = mana_rules["level_mana_caps"]
	if not level_caps.has(str(char_level)):
		errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_EXCEED_LEVEL_MANA_CAP", "Invalid character_level.", "character_level"))
	elif mana_in != null and float(mana_in) > float(level_caps[str(char_level)]):
		errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_EXCEED_LEVEL_MANA_CAP", "mana_in exceeds level cap.", "source.mana_in"))

	# Roguelike available_symbols filter
	var available: Variant = data.get("available_symbols", null)
	if available is Array:
		for sid in selected_ids:
			if not available.has(sid):
				errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_SYMBOL_NOT_UNLOCKED", "Symbol not unlocked: " + String(sid), "available_symbols"))

	return errors


static func _empty_payload(errors: Array) -> Dictionary:
	return {
		"is_valid": false,
		"errors": errors,
		"warnings": [],
		"m_in": null,
		"m_total": null,
		"l_total": null,
		"m_rem": null,
		"load_g": null,
		"mana_rated": null,
		"mana_charge_time_sec": null,
		"capacity_cp": null,
		"load_ratio_u": null,
		"r_load_mult": null,
		"instability_tier": null,
		"instability_id": null,
		"instability_visual_state": null,
		"backlash_damage_ratio": null,
		"backlash_damage": null,
		"overload_shattered": null,
		"cast_time_sec": null,
		"targeting_mode": null,
		"is_interruptible": null,
		"accuracy_final": null,
		"stream_count": null,
		"split_total_mult": null,
		"s_final_total": null,
		"s_per_stream": null,
		"dot_ticks": null,
		"area_duration_sec": null,
		"s_per_tick": null,
		"dpm": null,
		"dps_effective": null,
		"structural_signature": null,
		"radicals": [],
	}


static func dry_run(
	circle: Dictionary,
	target_element: Variant = null,
	target_armor: float = 0.0,
	low_mana_efficiency_loss_threshold: float = DEFAULT_LOW_MANA_EFFICIENCY_LOSS_THRESHOLD,
	spec: Dictionary = {}
) -> Dictionary:
	var source_spec: Dictionary = spec if not spec.is_empty() else ArcaneSpecLoader.load_spec()
	var pre_errors: Array = validate_circle(circle, source_spec)
	if not pre_errors.is_empty():
		return _empty_payload(pre_errors)

	var src: Dictionary = circle["source"]
	var src_elem: Variant = src.get("source_element", null)
	var source_cost_mult: float = 1.0
	var affinity: Variant = circle.get("character_affinity", null)
	if src_elem != null and affinity is Dictionary and affinity.has(src_elem):
		source_cost_mult = float(affinity[src_elem])

	var sim: Dictionary = ArcanePipelineEngine.simulate({
		"elements": circle["elements"],
		"shape": circle["shape"]["symbol"],
		"shape_level": int(circle["shape"]["level"]),
		"processing": circle.get("processing", []),
		"impact": circle["impact"]["symbol"],
		"impact_level": int(circle["impact"]["level"]),
		"mana_in": float(src["mana_in"]),
		"character_level": int(circle.get("character_level", 3)),
		"dialect_id": String(circle.get("dialect_id", "dialect_harmony")),
		"familiarity_rank": int(circle.get("familiarity_rank", 0)),
		"target_element": target_element,
		"target_armor": target_armor,
		"targeting_mode": String(circle.get("targeting_mode", source_spec["config"]["area_split_rule"]["default_targeting_mode"])),
		"source_symbol": String(src["symbol"]),
		"source_element": src_elem,
		"source_cost_mult": source_cost_mult,
		"extra_cp_bonus": float(circle.get("extra_cp_bonus", 0.0)),
	}, source_spec)

	var errors: Array = []
	if bool(sim["overload_shattered"]):
		errors.append(_err("RESOURCE_LIMIT_ERROR", "ERR_CRITICAL_OVERLOAD_SHATTER", "Load ratio exceeds shatter limit.", "load_ratio_u"))

	var warnings: Array = []
	if bool(sim["is_interruptible"]):
		warnings.append("WARN_INTERRUPT_RISK_ABOVE_1_75S")
	if float(sim["load_ratio_u"]) > 1.0:
		warnings.append("WARN_OVERLOAD_U_ABOVE_1_00")
	if float(sim["loss_total"]) >= low_mana_efficiency_loss_threshold:
		warnings.append("WARN_LOW_MANA_EFFICIENCY")
	if bool(sim["area_split"]):
		warnings.append("WARN_AREA_SPLIT_OVERLAP_CAPPED")

	var ticks: int = int(sim["dot_ticks"])
	var s_per_tick: float = float(sim["s_final_total"]) / float(ticks) if ticks > 0 else 0.0

	var symbol_map: Dictionary = ArcaneSpecLoader.symbols_by_id(source_spec)
	var ordered_ids: Array = [String(src["symbol"])]
	for e in circle["elements"]:
		ordered_ids.append(String(e))
	ordered_ids.append(String(circle["shape"]["symbol"]))
	for p in circle.get("processing", []):
		ordered_ids.append(String(p["symbol"]))
	ordered_ids.append(String(circle["impact"]["symbol"]))
	var radicals: Array = []
	for sid in ordered_ids:
		for rad in symbol_map[sid].get("radicals", []):
			if not radicals.has(rad):
				radicals.append(rad)

	return {
		"is_valid": errors.is_empty(),
		"errors": errors,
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
		"instability_id": sim["instability_id"],
		"instability_visual_state": sim["instability_visual_state"],
		"backlash_damage_ratio": sim["backlash_damage_ratio"],
		"backlash_damage": sim["backlash_damage"],
		"overload_shattered": sim["overload_shattered"],
		"cast_time_sec": sim["cast_time_sec"],
		"targeting_mode": sim["targeting_mode"],
		"is_interruptible": sim["is_interruptible"],
		"accuracy_final": sim["accuracy_final"],
		"stream_count": sim["stream_count"],
		"split_total_mult": sim["split_total_mult"],
		"s_final_total": sim["s_final_total"],
		"s_per_stream": sim["s_per_stream"],
		"dot_ticks": ticks,
		"area_duration_sec": sim["area_duration_sec"],
		"s_per_tick": s_per_tick,
		"dpm": sim["dpm"],
		"dps_effective": sim["dps_effective"],
		"structural_signature": structural_signature(circle),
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
