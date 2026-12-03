class_name ArcaneSpecLoader
extends RefCounted

const DEFAULT_SPEC_PATH := "res://data/arcane_pipe_v3.2.0-partB.json"
static var _cached_spec: Dictionary = {}


static func load_spec(path: String = DEFAULT_SPEC_PATH) -> Dictionary:
	if path == DEFAULT_SPEC_PATH and not _cached_spec.is_empty():
		return _cached_spec
	var file := FileAccess.open(path, FileAccess.READ)
	assert(file != null, "Failed to open DSL spec at: " + path)
	var text := file.get_as_text()
	file.close()
	var parsed: Variant = JSON.parse_string(text)
	assert(parsed is Dictionary, "Invalid JSON in DSL spec: " + path)
	if path == DEFAULT_SPEC_PATH:
		_cached_spec = parsed
	return parsed


static func symbols_by_id(spec: Dictionary = {}) -> Dictionary:
	var source: Dictionary = spec if not spec.is_empty() else load_spec()
	var result: Dictionary = {}
	for sym in source["symbols"]:
		result[sym["id"]] = sym
	return result
