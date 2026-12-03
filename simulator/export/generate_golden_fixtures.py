from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from simulator.circle import CircleModel, SourceSlot, TierSlot, dry_run
from simulator.core.spec import load_spec

ROOT = Path(__file__).resolve().parents[2]
FIXTURES_PATH = ROOT / "specs" / "fixtures" / "golden_dry_run_cases.json"


def _case(
    case_id: str,
    description: str,
    circle_or_dict: CircleModel | dict[str, Any],
    *,
    target_element: str | None = None,
    target_armor: float = 0.0,
) -> dict[str, Any]:
    input_dict = (
        circle_or_dict.to_dict()
        if isinstance(circle_or_dict, CircleModel)
        else circle_or_dict
    )
    expected = dry_run(
        input_dict,
        target_element=target_element,
        target_armor=target_armor,
    )
    return {
        "id": case_id,
        "description": description,
        "input": {
            "circle": input_dict,
            "target_element": target_element,
            "target_armor": target_armor,
        },
        "expected": expected,
    }


def build_golden_fixtures() -> dict[str, Any]:
    spec = load_spec()

    missing_shape = CircleModel(
        source=SourceSlot("src_std", 20.0),
        elements=("elem_fire",),
        shape=TierSlot("shp_bolt", 1),
        processing=(),
        impact=TierSlot("imp_blast", 1),
    ).to_dict()
    del missing_shape["shape"]

    dup_elem = CircleModel(
        source=SourceSlot("src_std", 20.0),
        elements=("elem_fire",),
        shape=TierSlot("shp_bolt", 1),
        processing=(),
        impact=TierSlot("imp_blast", 1),
    ).to_dict()
    dup_elem["elements"] = ["elem_fire", "elem_fire"]

    cases = [
        _case(
            "partA_01_basic_safe_bolt",
            "Basic 4-tier safe-cast single element Water Bolt + Cling (Instab Tier 0)",
            CircleModel(
                circle_id="starter_water_bolt",
                source=SourceSlot("src_std", 20.0),
                elements=("elem_water",),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_cling", 1),
                character_level=3,
            ),
        ),
        _case(
            "partA_02_blend_70_30_synergy_vs_fire",
            "70/30 Water(primary)+Wood(secondary) synergy blend vs Fire target",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_water", "elem_wood"),
                shape=TierSlot("shp_bolt", 2),
                processing=(TierSlot("prc_stab", 1),),
                impact=TierSlot("imp_cling", 2),
                character_level=3,
            ),
            target_element="elem_fire",
        ),
        _case(
            "partA_03_blend_70_30_reversed_vs_fire",
            "70/30 Wood(primary)+Water(secondary) reversed order vs Fire target",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_wood", "elem_water"),
                shape=TierSlot("shp_bolt", 2),
                processing=(TierSlot("prc_stab", 1),),
                impact=TierSlot("imp_cling", 2),
                character_level=3,
            ),
            target_element="elem_fire",
        ),
        _case(
            "partA_04_area_split_auto_lock_earth",
            "Area + Split auto_lock with Earth (blocks_movement halved duration)",
            CircleModel(
                source=SourceSlot("src_std", 35.0),
                elements=("elem_earth",),
                shape=TierSlot("shp_area", 2),
                processing=(TierSlot("prc_split", 1),),
                impact=TierSlot("imp_blast", 1),
                targeting_mode="auto_lock",
                character_level=3,
            ),
        ),
        _case(
            "partA_05_area_split_manual_aim_water",
            "Area + Split manual_aim with Water (3 streams atomic pair)",
            CircleModel(
                source=SourceSlot("src_std", 35.0),
                elements=("elem_water",),
                shape=TierSlot("shp_area", 2),
                processing=(TierSlot("prc_split", 2),),
                impact=TierSlot("imp_blast", 1),
                targeting_mode="manual_aim",
                character_level=3,
            ),
        ),
        _case(
            "partA_06_m9_pierce_earth_armor40",
            "M9 Earth Pierce vs 40% armor target",
            CircleModel(
                source=SourceSlot("src_std", 40.0),
                elements=("elem_earth",),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_pierce", 2),
                character_level=3,
            ),
            target_armor=0.40,
        ),
        _case(
            "partA_07_dialect_swift",
            "Dialect Swift (0.88x cast, 0.90x Cp, -0.04 power)",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_fire",),
                shape=TierSlot("shp_bolt", 2),
                processing=(),
                impact=TierSlot("imp_blast", 2),
                dialect_id="dialect_swift",
                character_level=3,
            ),
        ),
        _case(
            "partA_08_dialect_ritual_fam5",
            "Dialect Ritual + Familiarity Rank 5 (max cast reduction & Cp bonus)",
            CircleModel(
                source=SourceSlot("src_std", 40.0),
                elements=("elem_fire",),
                shape=TierSlot("shp_area", 2),
                processing=(TierSlot("prc_stab", 2),),
                impact=TierSlot("imp_blast", 2),
                dialect_id="dialect_ritual",
                familiarity_rank=5,
                character_level=3,
            ),
        ),
        _case(
            "partA_09_instab_tier1_resonant",
            "Instability Tier 1 (INSTAB_RESONANT, 0.70 < U <= 1.00)",
            CircleModel(
                source=SourceSlot("src_std", 35.0),
                elements=("elem_fire",),
                shape=TierSlot("shp_area", 2),
                processing=(),
                impact=TierSlot("imp_blast", 2),
                character_level=3,
            ),
        ),
        _case(
            "partA_10_instab_tier2_overloaded",
            "Instability Tier 2 (INSTAB_OVERLOADED, +5% loss, -5% acc, 5% backlash)",
            CircleModel(
                source=SourceSlot("src_std", 40.0),
                elements=("elem_fire", "elem_water"),
                shape=TierSlot("shp_area", 2),
                processing=(TierSlot("prc_split", 1),),
                impact=TierSlot("imp_blast", 2),
                character_level=3,
            ),
        ),
        _case(
            "partA_11_instab_tier3_critical",
            "Instability Tier 3 (INSTAB_CRITICAL, +12% loss, -12% acc, 15% backlash)",
            CircleModel(
                source=SourceSlot("src_std", 40.0),
                elements=("elem_fire", "elem_water"),
                shape=TierSlot("shp_area", 3),
                processing=(TierSlot("prc_split", 2),),
                impact=TierSlot("imp_blast", 3),
                character_level=4,
            ),
        ),
        _case(
            "partA_12_overload_shatter",
            "Overload Shatter (U > 1.50 -> ERR_CRITICAL_OVERLOAD_SHATTER, s_final=0)",
            CircleModel(
                source=SourceSlot("src_std", 46.0),
                elements=("elem_fire", "elem_water"),
                shape=TierSlot("shp_area", 3),
                processing=(TierSlot("prc_split", 3),),
                impact=TierSlot("imp_blast", 3),
                character_level=3,
            ),
        ),
        _case(
            "partB_01_src_pure_single_synergy",
            "Part B src_pure Water -> Wood single (+0.05 conversion loss)",
            CircleModel(
                source=SourceSlot("src_pure", 40.0, "elem_water"),
                elements=("elem_wood",),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_blast", 1),
                character_level=3,
            ),
        ),
        _case(
            "partB_02_src_pure_counter_loss",
            "Part B src_pure Water -> Fire single (+0.35 counter conversion loss)",
            CircleModel(
                source=SourceSlot("src_pure", 40.0, "elem_water"),
                elements=("elem_fire",),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_blast", 1),
                character_level=3,
            ),
        ),
        _case(
            "partB_03_src_pure_way2_fire_blast_affinity",
            "Part B src_pure Way 2 Fire+Blast synergy + 0.85x specialist affinity",
            CircleModel(
                source=SourceSlot("src_pure", 40.0, "elem_fire"),
                elements=("elem_fire", "elem_earth"),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_blast", 1),
                character_affinity={"elem_fire": 0.85},
                character_level=3,
            ),
        ),
        _case(
            "partB_04_src_pure_way2_earth_pierce_armor40",
            "Part B src_pure Way 2 Earth+Pierce (+0.08 armor pen) vs 40% armor",
            CircleModel(
                source=SourceSlot("src_pure", 40.0, "elem_earth"),
                elements=("elem_earth", "elem_fire"),
                shape=TierSlot("shp_bolt", 1),
                processing=(),
                impact=TierSlot("imp_pierce", 1),
                character_level=3,
            ),
            target_armor=0.40,
        ),
        _case(
            "partB_05_shp_beam_instant_line",
            "Part B shp_beam instant line with falloff [1.0, 0.75, 0.55]",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_water",),
                shape=TierSlot("shp_beam", 2),
                processing=(),
                impact=TierSlot("imp_pierce", 1),
                character_level=3,
            ),
        ),
        _case(
            "partB_06_shp_shield_70_30_split",
            "Part B shp_shield 70% barrier + 30% retaliate (DL1 budget)",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_earth",),
                shape=TierSlot("shp_shield", 1),
                processing=(),
                impact=TierSlot("imp_blast", 1),
                character_level=3,
            ),
        ),
        _case(
            "partB_07_prc_split_plus_prc_loop",
            "Part B prc_split + prc_loop combined obeying M_split * M_loop <= 1.00",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_water",),
                shape=TierSlot("shp_bolt", 1),
                processing=(TierSlot("prc_split", 2), TierSlot("prc_loop", 2)),
                impact=TierSlot("imp_cling", 1),
                character_level=5,
            ),
        ),
        _case(
            "partB_08_prc_comp_and_imp_trig",
            "Part B prc_comp + imp_trig Wood trap (10s duration, max 3 traps)",
            CircleModel(
                source=SourceSlot("src_pure", 30.0, "elem_wood"),
                elements=("elem_wood", "elem_water"),
                shape=TierSlot("shp_area", 1),
                processing=(TierSlot("prc_comp", 1), TierSlot("prc_stab", 1)),
                impact=TierSlot("imp_trig", 2),
                character_level=4,
            ),
        ),
        _case(
            "err_01_incompatible_split_comp",
            "TYPE_COMPATIBILITY_ERROR: prc_split incompatible with prc_comp",
            CircleModel(
                source=SourceSlot("src_std", 30.0),
                elements=("elem_fire",),
                shape=TierSlot("shp_bolt", 1),
                processing=(TierSlot("prc_split", 1), TierSlot("prc_comp", 1)),
                impact=TierSlot("imp_blast", 1),
            ),
        ),
        _case(
            "err_02_missing_required_tier",
            "SYNTAX_ERROR: missing tier-3 shape",
            missing_shape,
        ),
        _case(
            "err_03_duplicate_blend_element",
            "TYPE_COMPATIBILITY_ERROR: duplicate element in tier-2 blend",
            dup_elem,
        ),
        _case(
            "err_04_symbol_not_unlocked",
            "RESOURCE_LIMIT_ERROR: roguelike available_symbols blocks locked symbol",
            CircleModel(
                source=SourceSlot("src_std", 20.0),
                elements=("elem_fire",),
                shape=TierSlot("shp_beam", 1),
                processing=(),
                impact=TierSlot("imp_blast", 1),
                available_symbols=("src_std", "elem_fire", "shp_bolt", "imp_blast"),
            ),
        ),
    ]

    return {
        "dsl_version": spec["meta"]["version"],
        "tolerance": 1e-6,
        "case_count": len(cases),
        "cases": cases,
    }


def main() -> None:
    FIXTURES_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = build_golden_fixtures()
    FIXTURES_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {payload['case_count']} golden cases to {FIXTURES_PATH}")


if __name__ == "__main__":
    main()
