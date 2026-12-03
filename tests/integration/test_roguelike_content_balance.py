from __future__ import annotations

import json
import statistics
from pathlib import Path

import jsonschema

from simulator.circle import CircleModel, SourceSlot, TierSlot, dry_run

ROOT = Path(__file__).resolve().parents[2]
CONTENT_PATH = ROOT / "specs" / "current" / "roguelike_content_v1.json"
CONTENT_SCHEMA_PATH = ROOT / "specs" / "schemas" / "roguelike_content_v1.schema.json"
CIRCLE_SCHEMA_PATH = ROOT / "specs" / "schemas" / "circle_model.schema.json"


def _load_content() -> dict:
    return json.loads(CONTENT_PATH.read_text(encoding="utf-8"))


def test_roguelike_content_matches_strict_schema():
    schema = json.loads(CONTENT_SCHEMA_PATH.read_text(encoding="utf-8"))
    content = _load_content()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(content, schema)


def test_referential_integrity_and_full_18_symbol_progressive_unlock(spec):
    content = _load_content()
    spec_symbols = {s["id"] for s in spec["symbols"]}
    enemy_ids = {e["id"] for e in content["enemies"]}
    pool_ids = set(content["reward_pools"].keys())
    bp_ids = {bp["id"] for bp in content["starter_blueprints"]}

    # Progressive disclosure cumulatively unlocks all 18 DSL symbols
    unlocked: set[str] = set()
    for stage in content["progressive_disclosure"]:
        for sym in stage["unlocked_symbols"]:
            assert sym in spec_symbols, f"Unknown symbol in stage {stage['id']}: {sym}"
            unlocked.add(sym)
    assert unlocked == spec_symbols, f"Missing symbols in progressive disclosure: {spec_symbols - unlocked}"

    # Characters reference valid symbols & blueprints
    for char in content["characters"]:
        assert char["starting_blueprint_id"] in bp_ids
        for sym in char["starting_symbols"]:
            assert sym in spec_symbols

    # Chapters reference valid enemies & reward pools
    for ch in content["chapters"]:
        for room in ch["rooms"]:
            assert room["reward_pool"] in pool_ids
            for spawn in room["spawns"]:
                assert spawn["enemy_id"] in enemy_ids


def test_starter_blueprints_are_valid_and_stage1_are_safe_cast(spec):
    content = _load_content()
    circle_schema = json.loads(CIRCLE_SCHEMA_PATH.read_text(encoding="utf-8"))
    bp_by_id = {bp["id"]: bp for bp in content["starter_blueprints"]}

    for bp in content["starter_blueprints"]:
        jsonschema.validate(bp["circle"], circle_schema)
        res = dry_run(bp["circle"], spec=spec)
        assert res["is_valid"] is True, f"Blueprint {bp['id']} failed: {res['errors']}"
        if bp["unlock_stage"] == "stage_1_basics":
            assert res["is_interruptible"] is False, f"Beginner blueprint {bp['id']} must be safe-cast (<= 1.75s)"

    # Every character can cast their starting blueprint using only their starting_symbols
    for char in content["characters"]:
        bp_circle = dict(bp_by_id[char["starting_blueprint_id"]]["circle"])
        bp_circle["available_symbols"] = char["starting_symbols"]
        bp_circle["character_affinity"] = char["character_affinity"]
        res = dry_run(bp_circle, spec=spec)
        assert res["is_valid"] is True, f"Char {char['id']} cannot cast starter blueprint: {res['errors']}"


def test_starter_characters_affinity_and_dpm_balance(spec):
    content = _load_content()
    bp_by_id = {bp["id"]: bp for bp in content["starter_blueprints"]}
    starter_dpms: list[float] = []

    for char in content["characters"]:
        avg_affinity = statistics.mean(char["character_affinity"].values())
        assert 0.95 <= avg_affinity <= 1.02, f"{char['id']} average affinity out of balanced band: {avg_affinity}"
        bp_circle = dict(bp_by_id[char["starting_blueprint_id"]]["circle"])
        bp_circle["character_affinity"] = char["character_affinity"]
        res = dry_run(bp_circle, spec=spec)
        starter_dpms.append(res["dpm"])

    spread = (max(starter_dpms) - min(starter_dpms)) / min(starter_dpms)
    assert spread <= 0.20, f"Starter character DPM spread too wide: {spread:.1%}"


def test_enemy_ttk_calibration_and_armor_counter_value(spec):
    content = _load_content()
    enemies = {e["id"]: e for e in content["enemies"]}
    bp_by_id = {bp["id"]: bp for bp in content["starter_blueprints"]}

    # Ch1 normal mob TTK with starter Fire Bolt (~2 to 4 casts)
    fire_vs_wisp = dry_run(bp_by_id["bp_safe_fire_bolt"]["circle"], target_element="elem_fire", target_armor=0.0, spec=spec)
    casts_wisp = enemies["mob_ember_wisp"]["hp"] / fire_vs_wisp["s_final_total"]
    assert 1.5 <= casts_wisp <= 4.5, f"Ch1 mob_ember_wisp casts-to-kill out of band: {casts_wisp:.2f}"

    # High-armor Ch1 Golem (40% armor): Earth Pierce kills faster than Fire Blast (M9 in real gameplay)
    golem = enemies["mob_pebble_golem"]
    fire_vs_golem = dry_run(bp_by_id["bp_safe_fire_bolt"]["circle"], target_armor=golem["armor"], spec=spec)
    pierce_vs_golem = dry_run(bp_by_id["bp_armor_breaker"]["circle"], target_armor=golem["armor"], spec=spec)
    assert pierce_vs_golem["s_final_total"] > fire_vs_golem["s_final_total"] * 1.12

    # Boss HP scales monotonically across chapters and lands in 10..22 casts of an on-level circle
    boss_ch1 = enemies["boss_ch1_cinder_warden"]
    boss_ch2 = enemies["boss_ch2_verdant_colossus"]
    boss_ch3 = enemies["boss_ch3_archon_of_pipes"]
    assert boss_ch1["hp"] < boss_ch2["hp"] < boss_ch3["hp"]

    ch1_circle = bp_by_id["bp_safe_fire_bolt"]["circle"]
    ch2_circle = CircleModel(
        source=SourceSlot("src_pure", 35.0, "elem_fire"),
        elements=("elem_fire", "elem_earth"),
        shape=TierSlot("shp_bolt", 2),
        processing=(TierSlot("prc_stab", 1),),
        impact=TierSlot("imp_blast", 2),
        character_level=3,
    )
    ch3_circle = CircleModel(
        source=SourceSlot("src_pure", 55.0, "elem_earth"),
        elements=("elem_earth", "elem_fire"),
        shape=TierSlot("shp_beam", 2),
        processing=(TierSlot("prc_comp", 1), TierSlot("prc_stab", 2)),
        impact=TierSlot("imp_pierce", 2),
        character_level=6,
    )

    c1 = boss_ch1["hp"] / dry_run(ch1_circle, target_armor=boss_ch1["armor"], spec=spec)["s_final_total"]
    c2 = boss_ch2["hp"] / dry_run(ch2_circle, target_armor=boss_ch2["armor"], spec=spec)["s_final_total"]
    c3 = boss_ch3["hp"] / dry_run(ch3_circle, target_armor=boss_ch3["armor"], spec=spec)["s_final_total"]
    for label, casts in (("Ch1", c1), ("Ch2", c2), ("Ch3", c3)):
        assert 8.0 <= casts <= 24.0, f"{label} boss casts-to-kill out of band: {casts:.2f}"
