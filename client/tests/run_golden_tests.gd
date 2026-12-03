extends SceneTree

const FIXTURES_PATH := "res://data/golden_dry_run_cases.json"


func _compare_value(case_id: String, key: String, actual: Variant, expected: Variant, tol: float) -> String:
	if key == "errors":
		var act_codes: Array = []
		for e in actual:
			act_codes.append("%s:%s" % [e["category"], e["code"]])
		var exp_codes: Array = []
		for e in expected:
			exp_codes.append("%s:%s" % [e["category"], e["code"]])
		if act_codes != exp_codes:
			return "%s.errors mismatch: got %s, expected %s" % [case_id, str(act_codes), str(exp_codes)]
		return ""
	if expected == null:
		if actual != null:
			return "%s.%s mismatch: got %s, expected null" % [case_id, key, str(actual)]
		return ""
	if expected is float or expected is int:
		if not (actual is float or actual is int):
			return "%s.%s type mismatch: got %s, expected %s" % [case_id, key, str(actual), str(expected)]
		if absf(float(actual) - float(expected)) > tol:
			return "%s.%s float mismatch: got %f, expected %f (tol=%f)" % [case_id, key, float(actual), float(expected), tol]
		return ""
	if actual != expected:
		return "%s.%s mismatch: got %s, expected %s" % [case_id, key, str(actual), str(expected)]
	return ""


func _init() -> void:
	var file := FileAccess.open(FIXTURES_PATH, FileAccess.READ)
	if file == null:
		push_error("Cannot open golden fixtures: " + FIXTURES_PATH)
		quit(1)
		return
	var data: Dictionary = JSON.parse_string(file.get_as_text())
	file.close()

	var tol: float = float(data["tolerance"])
	var spec: Dictionary = ArcaneSpecLoader.load_spec()
	var passed: int = 0
	var failures: Array = []

	for c in data["cases"]:
		var cid: String = String(c["id"])
		var inp: Dictionary = c["input"]
		var expected: Dictionary = c["expected"]
		var actual: Dictionary = ArcaneCircleCompiler.dry_run(
			inp["circle"],
			inp.get("target_element", null),
			float(inp.get("target_armor", 0.0)),
			ArcaneCircleCompiler.DEFAULT_LOW_MANA_EFFICIENCY_LOSS_THRESHOLD,
			spec
		)
		var case_ok: bool = true
		for key in expected.keys():
			if not actual.has(key):
				failures.append("%s missing key: %s" % [cid, key])
				case_ok = false
				continue
			var err_msg: String = _compare_value(cid, String(key), actual[key], expected[key], tol)
			if not err_msg.is_empty():
				failures.append(err_msg)
				case_ok = false
		if case_ok:
			passed += 1

	print("=== Arcane Pipe Godot 4 Golden Parity Tests ===")
	print("DSL Version: %s | Passed: %d / %d" % [String(data["dsl_version"]), passed, data["cases"].size()])
	if not failures.is_empty():
		for f in failures:
			printerr("FAIL: " + f)
		quit(1)
	else:
		print("ALL GOLDEN FIXTURES PASSED!")
		quit(0)
