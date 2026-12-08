# TrueMagic Game-Ready Pack (`v0.2`) — Hướng Dẫn Tích Hợp / Quickstart Guide

> **License:** `MIT` (Code, Spec & Spell Presets JSON) + `CC BY 4.0` (Worldbuilding, Items & Bestiary JSON) — Free for commercial & non-commercial indie games, TTRPGs, and novels (just credit `TrueMagic — github.com/phatbh4/TrueMagic-language`).

## Nội Dung Gói `v0.2` / Included Files
- `truemagic_v0.2.json` — Complete `v0.2` mathematical rules, 33 atoms, 4+1 elements, Vertical Stack rules, Asymmetric Sync (`ΔG` split & `0.25s` Neural Backlash), and Alchemy hardware caps (`2 / 3 / 5` rings).
- `truemagic_presets_v0.2.json` — **14 verified compile-ready spell presets** (12 single circles including Ancient Dragon Living Altar, 3-Ring Bearing Blade, 2-Ring Bearing Armor, Tower Levitation-Torque Bearing + 2 Vertical Stacks: 2-Floor & 5-Floor).
- `tower_levitation_bearing.json` — Standalone JSON for the 5-ring Air Levitation-Torque Bearing spell used by Early-Era Mage Towers.
- `truemagic_items_and_resources.json` — 9 regional/strategic resources + 15 items (including Ripcord-Bearing Longsword, Insulated Bearing Armor, Early Arcane Staff/Musket, Apex-Creature Glyph Tiles, Unified Overheating Law & Mag-Lev WIP).
- `truemagic_bestiary.json` — Magical creatures (including **Ancient Dragon / Living Altar**), Early-Era 5-Floor & 7-Floor Strategic Mage Towers, and environmental hazards.

---

## 1. Godot 4 (GDScript) — Load Presets & Items
```gdscript
var file = FileAccess.open("res://truemagic_presets_v0.2.json", FileAccess.READ)
var presets = JSON.parse_string(file.get_as_text())
for sp in presets["single_circle_presets"]:
    print(sp["name_en"], "— U =", sp["reference_metrics"]["load_ratio_u"])
```

## 2. Unity (C#) — Load with `Newtonsoft.Json`
```csharp
var json = Resources.Load<TextAsset>("truemagic_items_and_resources").text;
// Deserialize items & check rings_max (2/3/5), fixed_cp, and overheating risks
```

## 3. Web / JavaScript (Browser or Node.js)
```js
const presets = await fetch('./truemagic/specs/game_ready/truemagic_presets_v0.2.json').then(r => r.json());
console.log("Vertical stacks:", presets.vertical_stack_presets.map(s => s.name_en));
```

## 4. Core Balance Rule (`U = G / Cp`)
- `U < 0.75`: **Stable**
- `0.75 <= U <= 1.00`: **Strained** (optimal tactical peak; max safe threshold for lower floors in a Vertical Stack)
- `1.00 < U <= 1.25`: **Overloaded** (`5%` energy leak, `2.5×` alchemy wear; still holds Aether)
- `1.25 < U <= 1.50`: **Critical** (`15%` leak, `5×` alchemy wear)
- `U > 1.50`: **Shattered** (total collapse & backlash!)
