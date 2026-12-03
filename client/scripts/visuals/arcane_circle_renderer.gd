class_name ArcaneCircleRenderer
extends Node2D

# ==============================================================================
# IMMUTABLE 5-TIER MAGIC CIRCLE GLYPH GRAMMAR (LOCKED BY GAME DIRECTOR 2026-12-03)
# DO NOT alter any symbol geometry without explicit 2x confirmation from Game Director.
# See: .agents/rules/MAGIC_CIRCLE_GRAMMAR_LOCK.md
# ==============================================================================

const ELEMENT_COLORS := {
	"elem_fire": Color(1.0, 0.365, 0.141),   # #ff5d24
	"elem_water": Color(0.180, 0.769, 1.0),  # #2ec4ff
	"elem_wood": Color(0.173, 0.902, 0.478), # #2ce67a
	"elem_earth": Color(0.910, 0.690, 0.235),# #e8b03c
}

const ELEMENT_CORES := {
	"elem_fire": Color(1.0, 0.953, 0.839),   # #fff3d6
	"elem_water": Color(0.922, 0.984, 1.0),  # #ebfbff
	"elem_wood": Color(0.925, 1.0, 0.949),   # #ecfff2
	"elem_earth": Color(1.0, 0.976, 0.878),  # #fff9e0
}

const ALL_ELEMENTS := ["elem_fire", "elem_water", "elem_wood", "elem_earth"]

var source_symbol: String = "src_std"
var primary_element: String = "elem_fire"
var secondary_element: String = ""
var character_id: String = "char_harmony_scholar"
var shape_symbol: String = "shp_bolt"
var proc_symbol: String = ""
var impact_symbol: String = "imp_blast"
var load_ratio_u: float = 0.5
var cast_progress: float = 0.0
var slot_accent_color: Color = Color(0.32, 0.90, 1.0)
var is_hold_heavy: bool = false
var base_radius: float = 46.0
var is_active: bool = false

var _time_acc: float = 0.0
var _shader_mat: ShaderMaterial = null


static func get_all_16_pattern_keys() -> Array:
	var keys: Array = []
	for e1 in ALL_ELEMENTS:
		keys.append(String(e1))
	for e1 in ALL_ELEMENTS:
		for e2 in ALL_ELEMENTS:
			if e1 != e2:
				keys.append("%s+%s" % [String(e1), String(e2)])
	return keys


static func compute_pattern_key(elements: Array) -> String:
	if elements.is_empty():
		return "elem_fire"
	var e1: String = String(elements[0])
	if elements.size() >= 2:
		var e2: String = String(elements[1])
		if not e2.is_empty() and e2 != "none" and e2 != e1:
			return "%s+%s" % [e1, e2]
	return e1


static func compute_instability_tier(u_val: float) -> int:
	if u_val > 1.50:
		return 3
	if u_val > 1.00:
		return 2
	if u_val > 0.70:
		return 1
	return 0


func _ready() -> void:
	var sh: Shader = load("res://shaders/arcane_circle_instability.gdshader")
	if sh != null:
		_shader_mat = ShaderMaterial.new()
		_shader_mat.shader = sh
		material = _shader_mat


func configure_circle(circle: Dictionary, u_val: float, progress: float, char_id: String, accent_col: Color, hold_heavy: bool = false) -> void:
	source_symbol = String((circle.get("source", {}) as Dictionary).get("symbol", "src_std"))
	var elems: Array = circle.get("elements", ["elem_fire"])
	primary_element = String(elems[0]) if not elems.is_empty() else "elem_fire"
	secondary_element = String(elems[1]) if elems.size() >= 2 and String(elems[1]) != primary_element and String(elems[1]) != "none" else ""
	shape_symbol = String((circle.get("shape", {}) as Dictionary).get("symbol", "shp_bolt"))
	var procs: Array = circle.get("processing", [])
	proc_symbol = String((procs[0] as Dictionary).get("symbol", "")) if not procs.is_empty() else ""
	impact_symbol = String((circle.get("impact", {}) as Dictionary).get("symbol", "imp_blast"))
	character_id = char_id
	load_ratio_u = u_val
	cast_progress = clampf(progress, 0.0, 1.0)
	slot_accent_color = accent_col
	is_hold_heavy = hold_heavy
	is_active = true
	_sync_shader()
	queue_redraw()


func _sync_shader() -> void:
	if _shader_mat == null:
		return
	var tier: int = compute_instability_tier(load_ratio_u)
	var pcol: Color = ELEMENT_COLORS.get(primary_element, slot_accent_color)
	_shader_mat.set_shader_parameter("instability_tier", tier)
	_shader_mat.set_shader_parameter("load_ratio_u", load_ratio_u)
	_shader_mat.set_shader_parameter("cast_progress", cast_progress)
	_shader_mat.set_shader_parameter("glow_tint", pcol)


func _process(delta: float) -> void:
	if not is_active:
		return
	var speed_boost: float = 1.0 + cast_progress * 1.4 + (0.8 if compute_instability_tier(load_ratio_u) >= 2 else 0.0)
	_time_acc += delta * speed_boost
	queue_redraw()


# Dual-pass ufotable bloom line helper (outer glow + sharp luminous core)
func _bloom_line(p1: Vector2, p2: Vector2, col: Color, core: Color, w: float, alpha: float = 1.0) -> void:
	draw_line(p1, p2, Color(col.r, col.g, col.b, alpha * 0.35), w * 2.2)
	draw_line(p1, p2, Color(col.r, col.g, col.b, alpha), w)
	if w >= 1.3:
		draw_line(p1, p2, Color(core.r, core.g, core.b, alpha * 0.85), maxf(0.6, w * 0.38))


func _bloom_arc(center: Vector2, r: float, a1: float, a2: float, pts: int, col: Color, core: Color, w: float, alpha: float = 1.0) -> void:
	draw_arc(center, r, a1, a2, pts, Color(col.r, col.g, col.b, alpha * 0.32), w * 2.2)
	draw_arc(center, r, a1, a2, pts, Color(col.r, col.g, col.b, alpha), w)
	if w >= 1.3:
		draw_arc(center, r, a1, a2, pts, Color(core.r, core.g, core.b, alpha * 0.85), maxf(0.6, w * 0.38))


func _bloom_polyline(pts: PackedVector2Array, col: Color, core: Color, w: float, alpha: float = 1.0) -> void:
	draw_polyline(pts, Color(col.r, col.g, col.b, alpha * 0.32), w * 2.2)
	draw_polyline(pts, Color(col.r, col.g, col.b, alpha), w)
	if w >= 1.3:
		draw_polyline(pts, Color(core.r, core.g, core.b, alpha * 0.85), maxf(0.6, w * 0.38))


func _draw_sub_circle(pos: Vector2, sr: float, col: Color, core: Color) -> void:
	draw_circle(pos, sr, Color(0.035, 0.05, 0.10, 0.92))
	_bloom_arc(pos, sr, 0.0, TAU, 16, col, core, 1.4, 0.95)
	draw_arc(pos, sr * 0.72, 0.0, TAU, 12, Color(col.r, col.g, col.b, 0.65), 0.7)


func _draw_rune_glyph(center: Vector2, rot: float, idx: int, s: float, col: Color) -> void:
	var m: int = idx % 8
	var x_ax: Vector2 = Vector2.RIGHT.rotated(rot)
	var y_ax: Vector2 = Vector2.DOWN.rotated(rot)
	var p := func(lx: float, ly: float) -> Vector2:
		return center + x_ax * (lx * s) + y_ax * (ly * s)
	if m == 0:
		draw_line(p.call(-0.45, -0.5), p.call(0.45, -0.5), col, 0.9)
		draw_line(p.call(0.0, -0.5), p.call(0.0, 0.5), col, 0.9)
	elif m == 1:
		draw_line(p.call(-0.45, -0.5), p.call(0.0, 0.5), col, 0.9)
		draw_line(p.call(0.0, 0.5), p.call(0.45, -0.5), col, 0.9)
		draw_line(p.call(-0.35, 0.0), p.call(0.35, 0.0), col, 0.9)
	elif m == 2:
		draw_line(p.call(-0.4, -0.5), p.call(-0.4, 0.5), col, 0.9)
		draw_line(p.call(-0.4, 0.0), p.call(0.4, -0.35), col, 0.9)
		draw_line(p.call(-0.1, 0.0), p.call(0.45, 0.5), col, 0.9)
	elif m == 3:
		var dm := PackedVector2Array([p.call(0.0, -0.45), p.call(0.38, 0.0), p.call(0.0, 0.45), p.call(-0.38, 0.0), p.call(0.0, -0.45)])
		draw_polyline(dm, col, 0.9)
	elif m == 4:
		draw_line(p.call(0.0, -0.5), p.call(0.0, 0.5), col, 0.9)
		draw_line(p.call(-0.4, -0.5), p.call(0.4, 0.0), col, 0.9)
		draw_line(p.call(0.4, 0.0), p.call(-0.4, 0.5), col, 0.9)
	elif m == 5:
		draw_arc(p.call(0.0, -0.15), s * 0.28, 0.0, TAU, 8, col, 0.9)
		draw_line(p.call(0.0, 0.13), p.call(0.0, 0.5), col, 0.9)
	elif m == 6:
		draw_line(p.call(-0.4, -0.45), p.call(0.4, 0.45), col, 0.9)
		draw_line(p.call(0.4, -0.45), p.call(-0.4, 0.45), col, 0.9)
	else:
		draw_line(p.call(-0.35, -0.45), p.call(0.35, -0.45), col, 0.9)
		draw_line(p.call(-0.35, 0.45), p.call(0.35, 0.45), col, 0.9)
		draw_line(p.call(0.0, -0.45), p.call(0.0, 0.45), col, 0.9)


func _draw() -> void:
	if not is_active:
		return
	var pcol: Color = ELEMENT_COLORS.get(primary_element, Color(0.4, 0.85, 1.0))
	var pcore: Color = ELEMENT_CORES.get(primary_element, Color(0.95, 0.98, 1.0))
	var has_blend: bool = not secondary_element.is_empty() and secondary_element != primary_element
	var scol: Color = ELEMENT_COLORS.get(secondary_element, pcol.lightened(0.25)) if has_blend else pcol.lightened(0.25)
	var score: Color = ELEMENT_CORES.get(secondary_element, pcore) if has_blend else pcore
	var tier: int = compute_instability_tier(load_ratio_u)
	var R: float = base_radius * (1.0 + (0.06 * sin(cast_progress * PI) if is_hold_heavy else 0.0))
	var t: float = _time_acc

	# Subtle radial conduit blueprint lines linking all 5 tiers
	var conduit_col := Color(pcol.r, pcol.g, pcol.b, 0.22)
	for i in range(12):
		var a: float = t * 0.12 + TAU * float(i) / 12.0
		draw_line(Vector2.RIGHT.rotated(a) * (R * 0.24), Vector2.RIGHT.rotated(a) * R, conduit_col, 0.7)

	# 72 Astrolabe degree ticks + 36 Rotating Rune Script Band
	var tick_col := Color(pcol.r, pcol.g, pcol.b, 0.45)
	for i in range(72):
		var a: float = t * 0.18 + TAU * float(i) / 72.0
		var tlen: float = 4.5 if i % 6 == 0 else (2.8 if i % 3 == 0 else 1.5)
		draw_line(Vector2.RIGHT.rotated(a) * (R * 1.03), Vector2.RIGHT.rotated(a) * (R * 1.03 + tlen), tick_col, 0.7)

	var r_in: float = R * 0.77
	var r_out: float = R * 0.90
	_bloom_arc(Vector2.ZERO, r_out, 0.0, TAU, 36, pcol, pcore, 1.3, 0.85)
	draw_arc(Vector2.ZERO, r_in, 0.0, TAU, 32, Color(pcol.r, pcol.g, pcol.b, 0.6), 0.8)
	var r_mid: float = (r_in + r_out) * 0.5
	var g_sz: float = (r_out - r_in) * 0.65
	var rune_col := Color(pcore.r, pcore.g, pcore.b, 0.80)
	for i in range(28):
		var a: float = t * 0.22 + TAU * float(i) / 28.0
		_draw_rune_glyph(Vector2.RIGHT.rotated(a) * r_mid, a + PI * 0.5, i, g_sz, rune_col)

	# TIER 1: Source & Center Character Emblem
	_draw_tier1(R * 0.32, t, scol if has_blend else pcol.lightened(0.2), pcore)

	# TIER 2: Primary Element (70% outer) + Optional Secondary Element (30% inner counter-rotating)
	_draw_element_layer(primary_element, R * 0.67, t * 0.42, pcol, pcore, 0.95)
	if has_blend:
		_draw_element_layer(secondary_element, R * 0.46, -t * 0.55, scol, score, 0.90)

	# TIER 3: Shape Architecture
	_draw_tier3(R * 0.77, -t * 0.25, pcol.lightened(0.2), pcore)

	# TIER 4: Processing Anchor Sub-Circles
	if not proc_symbol.is_empty() and proc_symbol != "none":
		_draw_tier4(R * 0.84, t * 0.50, scol if has_blend else pcol.lightened(0.25), pcore, 1.0 if tier >= 2 else 0.0)

	# TIER 5: Impact Heavy Outer Rim + Slot Cast Progress Arc
	var rim_col: Color = Color(1.0, 0.16, 0.22) if tier >= 3 else (Color(1.0, 0.62, 0.18) if tier == 2 else pcol)
	var rim_core: Color = Color(1.0, 0.84, 0.85) if tier >= 3 else pcore
	_draw_tier5(R * 1.02, -t * 0.35, rim_col, rim_core)
	draw_arc(Vector2.ZERO, R * 1.12, -PI * 0.5, -PI * 0.5 + TAU * cast_progress, 40, slot_accent_color, 3.6 if is_hold_heavy else 2.6)

	# Hold-to-Cast converging energy motes (weight feel for Slots 2-4)
	if is_hold_heavy and cast_progress > 0.02:
		var inward_r: float = lerpf(R * 1.42, R * 0.42, cast_progress)
		for i in range(6):
			var a: float = t * 1.5 + TAU * float(i) / 6.0
			draw_circle(Vector2.RIGHT.rotated(a) * inward_r, 2.6, slot_accent_color.lightened(0.25))

	# Instability Tier 2 & 3 lightning fracture sparks
	if tier >= 2:
		var sc: Color = Color(1.0, 0.18, 0.22) if tier >= 3 else Color(1.0, 0.62, 0.18)
		var cnt: int = 10 if tier >= 3 else 6
		for k in range(cnt):
			var a: float = t * 2.6 + TAU * float(k) / float(cnt)
			var p1: Vector2 = Vector2.RIGHT.rotated(a) * (R * 1.05)
			var p2: Vector2 = Vector2.RIGHT.rotated(a + 0.08) * (R * 1.18)
			var p3: Vector2 = Vector2.RIGHT.rotated(a + 0.16) * (R * 1.28)
			_bloom_polyline(PackedVector2Array([p1, p2, p3]), sc, Color.WHITE, 1.7, 0.95)


func _draw_tier1(rad: float, t: float, col: Color, core: Color) -> void:
	_bloom_arc(Vector2.ZERO, rad * 0.72, 0.0, TAU, 24, col, core, 1.6, 0.95)
	draw_arc(Vector2.ZERO, rad * 0.56, 0.0, TAU, 20, Color(col.r, col.g, col.b, 0.70), 0.8)
	if source_symbol == "src_pure":
		for i in range(8):
			var a: float = t * 0.5 + TAU * float(i) / 8.0
			var l: float = rad * (1.04 if i % 2 == 0 else 0.86)
			var pts := PackedVector2Array([
				Vector2.RIGHT.rotated(a - 0.14) * (rad * 0.70),
				Vector2.RIGHT.rotated(a) * l,
				Vector2.RIGHT.rotated(a + 0.14) * (rad * 0.70),
			])
			_bloom_polyline(pts, col, core, 1.3, 0.95)
	var er: float = rad * 0.48
	var rot: float = -t * 0.35
	if character_id == "char_pyro_geo":
		_bloom_arc(Vector2.ZERO, er * 0.88, 0.0, TAU, 18, col, core, 1.4, 0.95)
		draw_arc(Vector2.ZERO, er * 0.38, 0.0, TAU, 12, core, 1.2)
		for i in range(6):
			var a: float = rot + TAU * float(i) / 6.0
			_bloom_line(Vector2.RIGHT.rotated(a) * (er * 0.38), Vector2.RIGHT.rotated(a) * (er * 0.96), col, core, 1.3, 0.95)
	elif character_id == "char_hydro_flora":
		for i in range(3):
			var a: float = rot + TAU * float(i) / 3.0
			var cpos: Vector2 = Vector2.RIGHT.rotated(a) * (er * 0.42)
			_bloom_arc(cpos, er * 0.42, a - 0.4, a + 2.3, 10, col, core, 1.4, 0.95)
	else:
		for i in range(8):
			var a: float = rot + TAU * float(i) / 8.0
			var l: float = er if i % 2 == 0 else er * 0.55
			_bloom_line(Vector2.ZERO, Vector2.RIGHT.rotated(a) * l, col, core, 1.3, 0.95)
		draw_arc(Vector2.ZERO, er * 0.50, 0.0, TAU, 16, col, 1.1)


func _draw_element_layer(elem_id: String, rad: float, rot: float, col: Color, core: Color, alpha: float) -> void:
	match elem_id:
		"elem_fire":
			for i in range(12):
				var a: float = rot + TAU * float(i) / 12.0
				var tip: float = rad * (1.14 if i % 2 == 0 else 1.02)
				var pts := PackedVector2Array([
					Vector2.RIGHT.rotated(a - 0.14) * (rad * 0.84),
					Vector2.RIGHT.rotated(a) * tip,
					Vector2.RIGHT.rotated(a + 0.14) * (rad * 0.84),
				])
				_bloom_polyline(pts, col, core, 1.5, alpha)
			for k in range(2):
				var tri := PackedVector2Array()
				for i in range(4):
					tri.append(Vector2.RIGHT.rotated(rot + float(k) * PI / 3.0 + TAU * float(i % 3) / 3.0) * (rad * 0.84))
				draw_polyline(tri, Color(col.r, col.g, col.b, alpha * 0.65), 0.9)
		"elem_water":
			for i in range(6):
				var a: float = rot + TAU * float(i) / 6.0
				_bloom_arc(Vector2.ZERO, rad * 0.94, a, a + 0.72, 10, col, core, 1.6, alpha)
				draw_arc(Vector2.ZERO, rad * 0.76, a + 0.25, a + 0.85, 8, Color(col.r, col.g, col.b, alpha * 0.75), 1.1)
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0
				var pos: Vector2 = Vector2.RIGHT.rotated(a) * (rad * 0.94)
				_bloom_arc(pos, 4.2, a + 0.5, a + PI * 1.5, 8, col, core, 1.3, alpha)
		"elem_wood":
			for k in range(2):
				var rr: float = rad * (0.96 if k == 0 else 0.78)
				var hex := PackedVector2Array()
				for i in range(7):
					hex.append(Vector2.RIGHT.rotated(rot + float(k) * PI / 6.0 + TAU * float(i % 6) / 6.0) * rr)
				_bloom_polyline(hex, col, core, 1.4, alpha)
			for i in range(6):
				var a: float = rot + TAU * float(i) / 6.0
				var p_in: Vector2 = Vector2.RIGHT.rotated(a) * (rad * 0.72)
				var p_tip: Vector2 = Vector2.RIGHT.rotated(a) * (rad * 1.12)
				var side: Vector2 = Vector2.RIGHT.rotated(a + PI * 0.5) * (rad * 0.14)
				var mid: Vector2 = p_in.lerp(p_tip, 0.5)
				_bloom_polyline(PackedVector2Array([p_in, mid - side, p_tip, mid + side, p_in]), col, core, 1.3, alpha)
		"elem_earth":
			for k in range(2):
				var sq := PackedVector2Array()
				var base_a: float = rot + float(k) * PI * 0.25
				for i in range(5):
					sq.append(Vector2.RIGHT.rotated(base_a + TAU * float(i % 4) / 4.0) * (rad * 0.98))
				_bloom_polyline(sq, col, core, 1.6, alpha)
			for i in range(16):
				var a: float = rot + TAU * float(i) / 16.0
				draw_line(Vector2.RIGHT.rotated(a) * (rad * 0.74), Vector2.RIGHT.rotated(a) * (rad * 0.84), Color(col.r, col.g, col.b, alpha * 0.75), 2.0)


func _draw_tier3(rad: float, rot: float, col: Color, core: Color) -> void:
	match shape_symbol:
		"shp_bolt":
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0
				_bloom_line(Vector2.RIGHT.rotated(a) * (rad * 0.55), Vector2.RIGHT.rotated(a) * (rad * 1.06), col, core, 1.4, 0.90)
				var chev := PackedVector2Array([
					Vector2.RIGHT.rotated(a - 0.12) * (rad * 0.84),
					Vector2.RIGHT.rotated(a) * (rad * 1.04),
					Vector2.RIGHT.rotated(a + 0.12) * (rad * 0.84),
				])
				_bloom_polyline(chev, col, core, 1.4, 0.90)
		"shp_area":
			_bloom_arc(Vector2.ZERO, rad * 0.96, 0.0, TAU, 32, col, core, 1.3, 0.85)
			for i in range(6):
				var a: float = rot + TAU * float(i) / 6.0
				_bloom_line(Vector2.RIGHT.rotated(a) * (rad * 0.74), Vector2.RIGHT.rotated(a) * (rad * 1.02), col, core, 1.3, 0.85)
		"shp_beam":
			var dir: Vector2 = Vector2.RIGHT.rotated(rot)
			var perp: Vector2 = dir.rotated(PI * 0.5)
			_bloom_line(-dir * rad * 1.12 - perp * 5.0, dir * rad * 1.12 - perp * 5.0, col, core, 1.5, 0.92)
			_bloom_line(-dir * rad * 1.12 + perp * 5.0, dir * rad * 1.12 + perp * 5.0, col, core, 1.5, 0.92)
			_bloom_line(-dir * rad * 0.85 - perp * 10.0, -dir * rad * 0.85 + perp * 10.0, col, core, 1.4, 0.90)
			_bloom_line(dir * rad * 0.85 - perp * 10.0, dir * rad * 0.85 + perp * 10.0, col, core, 1.4, 0.90)
		"shp_shield":
			for k in range(2):
				var rr: float = rad * (1.0 if k == 0 else 0.88)
				var hex := PackedVector2Array()
				for i in range(7):
					hex.append(Vector2.RIGHT.rotated(rot + TAU * float(i % 6) / 6.0) * rr)
				_bloom_polyline(hex, col, core, 1.7, 0.95)


func _draw_tier4(rad: float, rot: float, col: Color, core: Color, unstable_shift: float) -> void:
	var sr: float = maxf(5.5, rad * 0.12)
	match proc_symbol:
		"prc_split":
			for i in range(3):
				var a: float = rot + TAU * float(i) / 3.0 + unstable_shift * (0.08 if i % 2 == 0 else -0.06)
				var pos: Vector2 = Vector2.RIGHT.rotated(a) * rad
				_draw_sub_circle(pos, sr, col, core)
				var d: Vector2 = Vector2.RIGHT.rotated(a)
				var p: Vector2 = d.rotated(PI * 0.5)
				_bloom_line(pos - d * sr * 0.55, pos, col, core, 1.3, 0.95)
				_bloom_line(pos, pos + d * sr * 0.55 - p * sr * 0.4, col, core, 1.3, 0.95)
				_bloom_line(pos, pos + d * sr * 0.55 + p * sr * 0.4, col, core, 1.3, 0.95)
		"prc_stab":
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0 + PI * 0.25
				var pos: Vector2 = Vector2.RIGHT.rotated(a) * rad
				_draw_sub_circle(pos, sr * 0.92, col, core)
				var hs: float = sr * 0.42
				draw_rect(Rect2(pos - Vector2(hs, hs), Vector2(hs * 2.0, hs * 2.0)), core, false, 1.2)
		"prc_loop":
			for i in range(3):
				var a: float = rot + TAU * float(i) / 3.0
				_bloom_arc(Vector2.ZERO, rad, a, a + 1.55, 12, col, core, 1.4, 0.90)
				_draw_sub_circle(Vector2.RIGHT.rotated(a + 1.55) * rad, sr * 0.85, col, core)
		"prc_comp":
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0
				var pos: Vector2 = Vector2.RIGHT.rotated(a) * rad
				_draw_sub_circle(pos, sr, col, core)
				var d: Vector2 = Vector2.RIGHT.rotated(a)
				var p: Vector2 = d.rotated(PI * 0.5)
				_bloom_line(pos + d * sr * 0.55, pos - d * sr * 0.55, col, core, 1.3, 0.95)
				_bloom_line(pos - d * sr * 0.55, pos - p * sr * 0.4, col, core, 1.3, 0.95)
				_bloom_line(pos - d * sr * 0.55, pos + p * sr * 0.4, col, core, 1.3, 0.95)


func _draw_tier5(rad: float, rot: float, col: Color, core: Color) -> void:
	_bloom_arc(Vector2.ZERO, rad, 0.0, TAU, 40, col, core, 2.2, 1.0)
	draw_arc(Vector2.ZERO, rad * 0.93, 0.0, TAU, 36, Color(col.r, col.g, col.b, 0.70), 0.9)
	match impact_symbol:
		"imp_blast":
			for i in range(16):
				var a: float = rot + TAU * float(i) / 16.0
				var l: float = rad * (1.24 if i % 2 == 0 else 1.11)
				_bloom_line(Vector2.RIGHT.rotated(a) * rad, Vector2.RIGHT.rotated(a) * l, col, core, 1.6, 0.95)
			for i in range(8):
				var a: float = rot + TAU * float(i) / 8.0 + PI / 8.0
				_draw_sub_circle(Vector2.RIGHT.rotated(a) * (rad * 1.04), rad * 0.06, col, core)
		"imp_pierce":
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0
				var d: Vector2 = Vector2.RIGHT.rotated(a)
				var p: Vector2 = d.rotated(PI * 0.5)
				var spear := PackedVector2Array([d * rad * 0.88 - p * 5.0, d * rad * 1.30, d * rad * 0.88 + p * 5.0, d * rad * 0.88 - p * 5.0])
				_bloom_polyline(spear, col, core, 1.7, 1.0)
				_bloom_line(d * rad * 0.82, d * rad * 1.34, col, core, 1.5, 1.0)
		"imp_cling":
			for i in range(6):
				var a: float = rot + TAU * float(i) / 6.0
				var hpos: Vector2 = Vector2.RIGHT.rotated(a) * (rad * 1.06)
				_bloom_arc(hpos, rad * 0.13, a - 0.5, a + PI * 1.25, 10, col, core, 1.5, 0.95)
				_draw_sub_circle(Vector2.RIGHT.rotated(a) * rad, rad * 0.06, col, core)
		"imp_trig":
			for i in range(4):
				var a: float = rot + TAU * float(i) / 4.0
				var d: Vector2 = Vector2.RIGHT.rotated(a)
				var p: Vector2 = d.rotated(PI * 0.5)
				var dm := PackedVector2Array([d * rad * 0.92, d * rad * 1.10 - p * 6.5, d * rad * 1.26, d * rad * 1.10 + p * 6.5, d * rad * 0.92])
				_bloom_polyline(dm, col, core, 1.6, 0.98)
				_draw_sub_circle(d * rad * 1.10, rad * 0.05, col, core)
