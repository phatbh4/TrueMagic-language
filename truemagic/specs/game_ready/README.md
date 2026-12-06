# TrueMagic Game-Ready Pack (`v0.1`) — Hướng Dẫn Tích Hợp / Quickstart Guide

> **License:** `CC BY 4.0` — Free for commercial & non-commercial indie games, TTRPGs, and novels (just credit `TrueMagic — github.com/phatbh4/TrueMagic-language`).

## Nội Dung Gói / Included Files
- `truemagic_items_and_resources.json` — 8 strategic/regional resources + 10 items & consumables with standardized `dong_khac` pricing, ring limits, and mandatory physical trade-offs.
- `truemagic_bestiary.json` — Magical creatures (*Ley-Shell Tortoise*, *Azure-Vein Wyrm*, *Null-Wax Grazer*) & environmental hazards with `cp_threshold`, `shatter_u`, and `luu_tinh_decay_sec` timers.
- Core spell-compiler specs: `../truemagic_v0.1.json` & `../truemagic_visuals_v0.1.json`.

---

## 1. Godot 4 (GDScript) — Load in 5 Lines
```gdscript
var file = FileAccess.open("res://truemagic_items_and_resources.json", FileAccess.READ)
var data = JSON.parse_string(file.get_as_text())
for item in data["items"]:
    print(item["name_en"], "—", item["price_dong_khac"], "Đồng Khắc")
```

## 2. Unity (C#) — Load with `JsonUtility` or `Newtonsoft.Json`
```csharp
var json = Resources.Load<TextAsset>("truemagic_bestiary").text;
// Deserialize creatures & use creature.shatter_u (1.50f) and creature.luu_tinh_decay_sec
```

## 3. Web / JavaScript (Browser or Node.js)
```js
const pack = await fetch('./truemagic/specs/game_ready/truemagic_items_and_resources.json').then(r => r.json());
const illegalItems = pack.items.filter(i => i.category.includes('illegal') || i.category === 'contraband');
```

## 4. Core Balance Rule (`U = G / Cp`)
- `U <= 0.80`: Stable cast
- `0.80 < U <= 1.10`: Strained (higher fatigue / Hollow-Vein risk on repeated shifts)
- `1.10 < U <= 1.50`: Critical jitter / phase drift
- `U > 1.50`: **Ring Shatter** (immediate backlash explosion!)
