shader_type canvas_item;

// 4-Tier Instability Shader for Arcane Pipe Magic Circles
// tier 0: Safe (U <= 0.70) — calm luminous flow
// tier 1: Resonant (0.70 < U <= 1.00) — golden-bright harmonic pulse
// tier 2: Overloaded (1.00 < U <= 1.50) — high-frequency jitter + amber/crimson crackle
// tier 3: Shatter Risk (U > 1.50) — violent distortion + crimson warning flash

uniform int instability_tier = 0;
uniform float load_ratio_u = 0.5;
uniform float cast_progress = 0.0;
uniform vec4 glow_tint : source_color = vec4(0.35, 0.85, 1.0, 1.0);

void vertex() {
	if (instability_tier >= 2) {
		float amp = (instability_tier == 2) ? 1.8 : 3.8;
		float freq = (instability_tier == 2) ? 42.0 : 68.0;
		VERTEX.x += sin(TIME * freq + VERTEX.y * 0.25) * amp;
		VERTEX.y += cos(TIME * (freq * 1.13) + VERTEX.x * 0.25) * amp;
	}
}

void fragment() {
	vec4 col = COLOR;
	if (instability_tier == 1) {
		// Resonant harmonic shimmer
		float pulse = 0.88 + 0.22 * sin(TIME * 7.5 + cast_progress * 6.2831);
		col.rgb = mix(col.rgb, col.rgb * 1.25 + vec3(0.10, 0.08, 0.02), 0.35) * pulse;
	} else if (instability_tier == 2) {
		// Overloaded amber-orange crackle
		float crackle = 0.5 + 0.5 * sin(TIME * 28.0 + UV.x * 18.0 + UV.y * 14.0);
		vec3 overload_col = vec3(1.0, 0.52, 0.14);
		col.rgb = mix(col.rgb, overload_col, 0.30 + 0.28 * crackle);
	} else if (instability_tier >= 3) {
		// Critical shatter flash
		float flash = step(0.45, fract(TIME * 8.0));
		col.rgb = mix(col.rgb, vec3(1.0, 0.18, 0.22), 0.55 + 0.35 * flash);
	}
	COLOR = col;
}
