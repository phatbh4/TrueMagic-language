class_name ArcaneContentLoader
extends RefCounted

const DEFAULT_CONTENT_PATH := "res://data/roguelike_content_v1.json"
static var _cached_content: Dictionary = {}


static func load_content(path: String = DEFAULT_CONTENT_PATH) -> Dictionary:
	if path == DEFAULT_CONTENT_PATH and not _cached_content.is_empty():
		return _cached_content
	var file := FileAccess.open(path, FileAccess.READ)
	assert(file != null, "Failed to open Roguelike content at: " + path)
	var text := file.get_as_text()
	file.close()
	var parsed: Variant = JSON.parse_string(text)
	assert(parsed is Dictionary, "Invalid JSON in Roguelike content: " + path)
	if path == DEFAULT_CONTENT_PATH:
		_cached_content = parsed
	return parsed


static func get_character(char_id: String, content: Dictionary = {}) -> Dictionary:
	var src: Dictionary = content if not content.is_empty() else load_content()
	for c in src["characters"]:
		if c["id"] == char_id:
			return c
	return {}


static func get_enemy(enemy_id: String, content: Dictionary = {}) -> Dictionary:
	var src: Dictionary = content if not content.is_empty() else load_content()
	for e in src["enemies"]:
		if e["id"] == enemy_id:
			return e
	return {}


static func get_blueprint(bp_id: String, content: Dictionary = {}) -> Dictionary:
	var src: Dictionary = content if not content.is_empty() else load_content()
	for bp in src["starter_blueprints"]:
		if bp["id"] == bp_id:
			return bp
	return {}


static func get_room(chapter_num: int, room_num: int, content: Dictionary = {}) -> Dictionary:
	var src: Dictionary = content if not content.is_empty() else load_content()
	for ch in src["chapters"]:
		if int(ch["chapter"]) == chapter_num:
			for r in ch["rooms"]:
				if int(r["room"]) == room_num:
					return r
	return {}
