# TrueMagic — 7-Ring Visual Magic Language & Open Worldbuilding (`v0.1`)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-c8a86b?style=flat-square)](https://phatbh4.github.io/TrueMagic-language/)
[![itch.io](https://img.shields.io/badge/Download%20on-itch.io-fa5c5c?style=flat-square&logo=itch.io&logoColor=white)](https://phatbh4.itch.io/truemagic)
[![Ko-fi](https://img.shields.io/badge/Support%20on-Ko--fi-ff5e5b?style=flat-square&logo=ko-fi&logoColor=white)](https://ko-fi.com/truemagiclanguage)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-34d399?style=flat-square)](./LICENSE)
[![Lore License: CC BY 4.0](https://img.shields.io/badge/World%20%26%20Lore-CC%20BY%204.0-60a5fa?style=flat-square)](./LICENSE)
[![Python Simulator](https://img.shields.io/badge/Simulator-Python%20%2B%20pytest-fbbf24?style=flat-square)](#3-quick-start-local)

> 🇻🇳 **Đọc bằng Tiếng Việt:** [README_VI.md](./README_VI.md)

**TrueMagic** is an open-source **Hard Magic visual programming language** (7 concentric astrolabe rings) with a working Python compiler/simulator, an interactive browser studio, a **Game-Ready JSON Pack**, and an optional **CC BY 4.0 fantasy world** ready for novelists, TTRPG GMs, and indie game developers.

> **Core Philosophy:** The heart of TrueMagic is its **logical spell-dataflow grammar** — keeping magic internally consistent and balanced instead of random, disconnected spells. The included world history, hydrology-accurate map, economy, and religions are an **optional starter worldview (`CC BY 4.0`)**: use them as-is, remix them, or push the timeline forward **30,000 years** and let your own *God-Emperor* fight a *Chaos God* — completely up to you!

### Try It Live (Zero Install)
- **Landing & Overview:** https://phatbh4.github.io/TrueMagic-language/
- **TrueMagic Interactive Studio:** https://phatbh4.github.io/TrueMagic-language/truemagic/web/truemagic_studio.html
- **Interactive World Bible, Atlas & Character Builder:** https://phatbh4.github.io/TrueMagic-language/truemagic/web/truemagic_world_bible.html
- **Game-Ready JSON Pack (Godot / Unity / JS):** [`truemagic/specs/game_ready/`](./truemagic/specs/game_ready/README.md) · [Download on itch.io](https://phatbh4.itch.io/truemagic)

<p align="center">
  <img src="./truemagic/Cấu%20trúc%20thế%20giới/Địa%20hình/ban_do_the_gioi_truemagic.jpg" alt="TrueMagic Original Physical World Atlas" width="760" />
</p>

---

## 1. Core Magic System Design

1. **7-Ring Concentric Visual Dataflow (`Astrolabe Grammar`)**
   - **Ring 1** is locked as the `Primary Mana Source`; **Rings 2–7** hold modular runes with circumference-scaled slot capacities (`1, 2, 3, 4, 5, 6, 8`), routing 4 typed context channels: `Energy`, `Position`, `Vector`, and `Entity`.
2. **Aristotelian Four-Quality Algebra & Aether Phase-Shift**
   - The 4 classical elements (*Fire, Air, Water, Earth*) emerge from 2 orthogonal quality axes (*Hot/Cold × Dry/Wet*). Flipping an axis computes exact energetic loss; converging all 4 elements in balance at high pressure triggers a phase shift into **`Aether`**.
3. **Two Invariant Physical Laws**
   - **Energy Conservation:** Every split, loop, or sub-circle draws strictly from the Ring 1 mana budget.
   - **Specificity Has a Cost:** Adding branches, conditions, axis flips, pressure compression, or nested sub-circles raises structural load **`G`**. The caster's stability ratio **`U = G / Cp`** governs 5 live states from *Stable* (`U ≤ 0.85`) to catastrophic **Ring Shatter** (`U > 1.50`).
4. **Epicycle Sub-Functions & Asymmetric Sync Casting ("Living Altar")**
   - Package reusable spell chains as orbiting **Epicycle** sub-circles (with cycle/recursion detection).
   - **Asymmetric Sync (`v0.2` Ports):** Allows a fragile mortal caster with high structural intelligence (`Cp`) to hard-wire their Ring 7 output into a colossal entity's raw mana core (such as an Ancient Dragon's Ring 1), channeling apocalyptic spells at the risk of severe `ΔG` physiological backlash.

---

## 2. Repository Map

```text
TrueMagic-language/
├── index.html                                # Bilingual Landing Page (GitHub Pages)
├── README.md                                 # English Overview (International)
├── README_VI.md                              # Vietnamese Overview
├── LICENSE                                   # Dual License: MIT (Code) + CC BY 4.0 (Lore & Art)
├── .github/ISSUE_TEMPLATE/                   # Community Lore / Item / Bestiary Submission Forms
├── docs/
│   └── language_v2_research_notes.md         # Philosophical & mathematical design notes
└── truemagic/
    ├── docs/                                 # Full Technical Specification (Rings, Math, Glyphs, Ports)
    ├── specs/
    │   ├── truemagic_v0.1.json               # Machine-readable math spec & 33 atomic runes
    │   ├── truemagic_visuals_v0.1.json       # Normalized vector geometry for all 33 glyphs
    │   └── game_ready/                       # Plug-and-play JSON (Items, Resources, Bestiary)
    ├── simulator/                            # Python compiler, validator, math engine & presets
    ├── tests/
    │   └── test_truemagic_compiler.py        # Automated unit tests (pytest)
    ├── Cấu trúc thế giới/                    # 23-doc World Bible, Atlas, 6 SVG Blueprints & Concept Art
    └── web/
        ├── truemagic_studio.html             # Interactive 7-Ring Spell Builder (offline/online)
        └── truemagic_world_bible.html        # Interactive World Bible, Map & 4-Era Character Builder
```

---

## 3. Quick Start (Local)

### Run the Web Tools (No Build Required)
Open `index.html`, `truemagic/web/truemagic_studio.html`, or `truemagic/web/truemagic_world_bible.html` directly in any modern browser.

### Run the Python Compiler & Test Suite
```bash
python -m pytest truemagic/tests
```

---

## 4. Open Creator License & `90% / 10%` Community Bounty

- **Free for Commercial & Indie Use (`CC BY 4.0` + `MIT`):** Write novels, run TTRPG campaigns, or ship commercial indie games using TrueMagic's magic system, JSON data, and worldbuilding — simply credit **TrueMagic**.
- **Community Canon & `90% / 10%` Revenue-Share Policy:** Have a story hook, alchemical item, creature, or spell combo? Submit it via our [GitHub Issue Templates](./.github/ISSUE_TEMPLATE/)! Accepted entries are added to the official canon with full author credit, and **90% of any community donations earmarked for your contribution goes directly back to you** (10% stays to maintain the project).

---

## 5. Support & Contribute

If **TrueMagic** sparks an idea for your novel, world, or indie game:
- ★ **Star this repository** to help more worldbuilders & indie devs discover it.
- 💬 Join [GitHub Discussions](https://github.com/phatbh4/TrueMagic-language/discussions) or open an [Issue](https://github.com/phatbh4/TrueMagic-language/issues) to propose new spell combos, lore entries, or balance tweaks.
- ☕ **Support on Ko-fi:** https://ko-fi.com/truemagiclanguage — helps fund future open-source assets, full English translations, and animated teasers!
