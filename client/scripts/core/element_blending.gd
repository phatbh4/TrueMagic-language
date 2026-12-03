class_name ArcaneBlending
extends RefCounted


static func weights_for(elements: Array, mode: String, spec: Dictionary) -> Array:
	var modes: Dictionary = spec["config"]["element_blending"]["modes"]
	assert(modes.has(mode), "Unknown blend mode: " + mode)
	if elements.size() == 1:
		return [1.0]
	var blend: Dictionary = modes[mode]
	return [float(blend["primary_weight"]), float(blend["secondary_weight"])]


static func is_synergy_pair(elem_a: String, elem_b: String, spec: Dictionary) -> bool:
	var synergies: Array = spec["config"]["element_relations"]["synergies"]
	for pair in synergies:
		if (pair[0] == elem_a and pair[1] == elem_b) or (pair[0] == elem_b and pair[1] == elem_a):
			return true
	return false


static func pair_kind(elements: Array, spec: Dictionary) -> String:
	if elements.size() <= 1:
		return ""
	if is_synergy_pair(String(elements[0]), String(elements[1]), spec):
		return "synergy_pair"
	return "counter_pair"


static func relation_multiplier(element: String, target_element: String, spec: Dictionary) -> float:
	var rel: Dictionary = spec["config"]["element_relations"]
	var mults: Dictionary = rel["multipliers"]
	if element == target_element:
		return float(mults["neutral"])
	var counters: Dictionary = rel["counters"]
	if counters.get(element, "") == target_element:
		return float(mults["counter"])
	if counters.get(target_element, "") == element:
		return float(mults["countered"])
	return float(mults["neutral"])


static func blended_relation_multiplier(
	elements: Array,
	mode: String,
	target_element: String,
	spec: Dictionary
) -> float:
	var weights: Array = weights_for(elements, mode, spec)
	var base: float = 0.0
	for i in range(elements.size()):
		base += float(weights[i]) * relation_multiplier(String(elements[i]), target_element, spec)
	var pk: String = pair_kind(elements, spec)
	var bonus: float = 0.0
	if not pk.is_empty():
		bonus = float(spec["config"]["element_blending"]["pair_overheads"][pk]["blend_synergy_rel_bonus"])
	return minf(float(spec["config"]["element_blending"]["max_blended_k_rel"]), base + bonus)
