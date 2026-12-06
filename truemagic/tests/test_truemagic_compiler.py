"""TrueMagic v0.1 — Bộ kiểm thử đầy đủ cho Bộ Biên Dịch & Mô Phỏng Lõi Python."""

from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

import pytest

# Thêm truemagic/ vào sys.path để import sạch `simulator.*` mà không chạm thư mục gốc Arcane Pipe
TRUEMAGIC_ROOT = Path(__file__).resolve().parents[1]
if str(TRUEMAGIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TRUEMAGIC_ROOT))

from simulator import (  # noqa: E402
    AETHER_ID,
    BASE_ELEMENT_IDS,
    DEAD_CODE,
    INPUT_PORT_NODE_ID,
    PARALLEL_IMPACT_COMBOS,
    RESOURCE_LIMIT_ERROR,
    SYNTAX_ERROR,
    TYPE_COMPATIBILITY_ERROR,
    CircleGraph,
    Edge,
    ExecutionHost,
    RingNode,
    SubCircleDef,
    axis_distance,
    compile_and_simulate,
    get_all_presets,
    invert_quality,
    load_spec,
    preset_1_fire_bolt,
    preset_2_vortex_chain,
    preset_3_hyper_focus_beam,
    preset_4_firebolt_vacuum_subcircle,
    preset_5a_aether_solo_hand,
    preset_5b_aether_altar_stab,
    preset_5c_aether_sync2_altar,
    preset_6_smart_counter_shield,
    validate_circle,
)
from simulator.experiments import verify_math_v0_1 as part2  # noqa: E402


# ---------------------------------------------------------------------------
# 1. Spec & Tứ Tính (axis_distance, InvertQuality cả 2 trục)
# ---------------------------------------------------------------------------
def test_spec_elements_and_invert_quality_both_axes() -> None:
    spec = load_spec()
    assert len(spec.base_elements) == 4
    assert AETHER_ID in spec.all_elements
    assert spec.ring_slots == {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 8}

    # Khoảng cách trục Tứ Tính (0 / 1 / 2)
    assert axis_distance("elem_fire", "elem_fire") == 0
    assert axis_distance("elem_fire", "elem_air") == 1
    assert axis_distance("elem_fire", "elem_earth") == 1
    assert axis_distance("elem_fire", "elem_water") == 2
    assert axis_distance("elem_air", "elem_earth") == 2

    # InvertQuality trục 'heat' (Nóng <-> Lạnh)
    assert invert_quality("elem_fire", "heat") == "elem_earth"
    assert invert_quality("elem_earth", "heat") == "elem_fire"
    assert invert_quality("elem_air", "heat") == "elem_water"
    assert invert_quality("elem_water", "heat") == "elem_air"

    # InvertQuality trục 'texture' (Khô <-> Ẩm)
    assert invert_quality("elem_fire", "texture") == "elem_air"
    assert invert_quality("elem_air", "texture") == "elem_fire"
    assert invert_quality("elem_earth", "texture") == "elem_water"
    assert invert_quality("elem_water", "texture") == "elem_earth"

    # Không cho phép InvertQuality trên aether hoặc trục lạ
    with pytest.raises(ValueError):
        invert_quality(AETHER_ID, "heat")
    with pytest.raises(ValueError):
        invert_quality("elem_fire", "invalid_axis")


# ---------------------------------------------------------------------------
# 2. 6 Phép mẫu & Đối chiếu 100% công thức Phần 2 + JSON round-trip
# ---------------------------------------------------------------------------
def test_presets_match_part2_math_exactly() -> None:
    raw_spec = part2.load_and_validate_spec(part2.SPEC_PATH)
    part2_results = {
        r["id"]: r for r in (part2.evaluate_spell(sp, raw_spec) for sp in part2.build_sample_spells())
    }

    presets = get_all_presets()
    assert len(presets) == 8  # 6 phép mẫu (Phép 5 gồm 3 biến thể 5A/5B/5C)

    for spell_id, circle in presets.items():
        # Kiểm tra JSON serialization round-trip sạch đẹp
        serialized = json.dumps(circle.to_dict(), ensure_ascii=False)
        restored = CircleGraph.from_dict(json.loads(serialized))
        assert restored.to_dict() == circle.to_dict()

        res = compile_and_simulate(restored)
        assert res.success is True, f"Phép mẫu {spell_id} bị lỗi: {res.validation.errors}"
        assert len(res.validation.errors) == 0
        assert len(res.trace_vi) >= 3

        if spell_id in part2_results:
            ref = part2_results[spell_id]
            assert res.rings_count == ref["rings_count"]
            assert res.mana_total == ref["mana_total"]
            assert res.loss_rate == ref["loss_rate"]
            assert res.effective_energy == ref["effective_energy"]
            assert res.total_load_g == ref["total_load_g"]
            assert res.capacity_cp == ref["capacity_cp"]
            assert res.load_ratio_u == ref["load_ratio_u"]
            assert res.instability_id == ref["instability_id"]
            assert res.cast_time_sec == ref["cast_time_sec"]
            assert res.density_mult == ref["density_mult"]
            assert res.armor_penetration == ref["armor_penetration"]
            assert res.aether_activated == ref["aether_activated"]
            assert res.breakdown_g == ref["breakdown_g"]


def test_presets_semantic_effects_and_preset_6() -> None:
    # Phép 2: Đảo Kết Cấu Khí->Hỏa + hiệu ứng ghép Phép Chuỗi (Hỏa)
    r2 = compile_and_simulate(preset_2_vortex_chain())
    assert r2.element_shares == {"elem_fire": 1.0}
    assert any(c.id == "chain_spell" for c in r2.combo_effects)

    # Phép 3: 3 tầng Nén cực áp -> mật độ x3.25, xuyên giáp 60%, Quá tải
    r3 = compile_and_simulate(preset_3_hyper_focus_beam())
    assert r3.focus_stacks == 3
    assert r3.density_mult == 3.25
    assert r3.armor_penetration == 0.6
    assert r3.instability_id == "overloaded"

    # Phép 4: Phát hiện Vùng Chân Không (Sập Áp Suất) trong Vòng Con
    r4 = compile_and_simulate(preset_4_firebolt_vacuum_subcircle())
    assert any(c.id == "vacuum_zone" for c in r4.combo_effects)

    # Phép 5A / 5B / 5C: Chuyển pha Tinh Chất Aether & hiệu ứng ghép Sóng Xung Kích
    r5a = compile_and_simulate(preset_5a_aether_solo_hand())
    r5b = compile_and_simulate(preset_5b_aether_altar_stab())
    r5c = compile_and_simulate(preset_5c_aether_sync2_altar())
    assert r5a.instability_id == "shattered" and r5a.aether_activated is False
    assert r5b.instability_id == "overloaded" and r5b.aether_activated is True
    assert r5c.instability_id == "strained" and r5c.aether_activated is True
    assert any(c.id == "shockwave" for c in r5c.combo_effects)

    # Phép 6: Khiên Thông Minh Tự Phản Đòn Theo Trạng Thái (5+3 vòng)
    r6 = compile_and_simulate(preset_6_smart_counter_shield())
    assert r6.success is True
    assert r6.rings_count == 5
    assert 0.0 <= r6.loss_rate <= 1.0
    assert r6.load_ratio_u > 0.0
    assert r6.breakdown_g["subcircle"] > 0.0
    assert any("Vòng_Phản_Tứ_Tính" in line for line in r6.trace_vi)


# ---------------------------------------------------------------------------
# 3. Các ca lỗi tĩnh 3 tầng + cảnh báo DEAD_CODE
# ---------------------------------------------------------------------------
def test_error_missing_or_invalid_ring_1() -> None:
    no_r1 = CircleGraph(
        id="ERR_no_r1",
        name_vi="Thiếu Vòng 1",
        mana_main=40.0,
        nodes=[RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"})],
    )
    res = validate_circle(no_r1)
    assert not res.is_valid
    assert res.has_error_code(SYNTAX_ERROR)
    assert res.has_subcode("MISSING_RING_1")

    wrong_r1 = CircleGraph(
        id="ERR_wrong_r1",
        name_vi="Sai Vòng 1",
        mana_main=40.0,
        nodes=[RingNode("r1_inf", 1, "Infuse", {"element": "elem_fire"})],
    )
    res2 = validate_circle(wrong_r1)
    assert not res2.is_valid
    assert res2.has_subcode("RING_1_LOCKED")


def test_error_slot_overflow() -> None:
    # Vòng 2 tối đa 2 ô, đặt Blend (2 ô) + Infuse (1 ô) = 3 ô -> lỗi
    c = CircleGraph(
        id="ERR_slot",
        name_vi="Tràn ô Vòng 2",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_blend", 2, "Blend"),
            RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"}),
        ],
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_error_code(RESOURCE_LIMIT_ERROR)
    assert res.has_subcode("SLOT_OVERFLOW")


def test_error_duplicate_atom_same_ring() -> None:
    c = CircleGraph(
        id="ERR_dup",
        name_vi="Trùng nút cùng vành",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_a", 2, "Focus"),
            RingNode("r2_b", 2, "Focus"),
        ],
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_error_code(SYNTAX_ERROR)
    assert res.has_subcode("DUPLICATE_ATOM_IN_RING")


def test_error_backward_and_same_ring_edges() -> None:
    c = CircleGraph(
        id="ERR_edge_dir",
        name_vi="Cạnh đi ngược",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r2_foc", 2, "Focus"),
            RingNode("r3_dis", 3, "Discharge"),
        ],
        edges=[
            Edge("r1", "r2_inf", "Energy"),
            Edge("r2_inf", "r2_foc", "Energy"),  # cùng vành -> cấm
            Edge("r3_dis", "r2_inf", "Energy"),  # đi ngược vào trong -> cấm
        ],
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_error_code(SYNTAX_ERROR)
    assert res.has_subcode("BACKWARD_EDGE")


def test_error_type_mismatch() -> None:
    # src_main chỉ xuất Energy, không xuất Pos; Scan chỉ nhận Pos, không nhận Energy
    c = CircleGraph(
        id="ERR_type",
        name_vi="Sai kiểu dữ liệu",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_scan", 2, "Scan"),
        ],
        edges=[Edge("r1", "r2_scan", "Energy")],
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_error_code(TYPE_COMPATIBILITY_ERROR)
    assert res.has_subcode("TYPE_MISMATCH")


def test_error_subcircle_recursion_direct_and_indirect() -> None:
    # Trực tiếp: A -> A
    sc_self = SubCircleDef(
        id="sc_a",
        name_vi="Vòng_A",
        nodes=[RingNode("a_inv", 2, "Invoke", {"subcircle_id": "sc_a"})],
    )
    c1 = CircleGraph(
        id="ERR_rec_direct",
        name_vi="Đệ quy trực tiếp",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "Invoke", {"subcircle_id": "sc_a"}),
        ],
        edges=[Edge("r1", "r2_inv", "Energy")],
        subcircles={"sc_a": sc_self},
    )
    res1 = validate_circle(c1)
    assert not res1.is_valid
    assert res1.has_error_code(SYNTAX_ERROR)
    assert res1.has_subcode("SUBCIRCLE_RECURSION")

    # Gián tiếp: A -> B -> A
    sc_a = SubCircleDef(
        id="sc_a",
        name_vi="Vòng_A",
        nodes=[RingNode("a_inv", 2, "Invoke", {"subcircle_id": "sc_b"})],
    )
    sc_b = SubCircleDef(
        id="sc_b",
        name_vi="Vòng_B",
        nodes=[RingNode("b_inv", 2, "Invoke", {"subcircle_id": "sc_a"})],
    )
    c2 = CircleGraph(
        id="ERR_rec_indirect",
        name_vi="Đệ quy gián tiếp",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "Invoke", {"subcircle_id": "sc_a"}),
        ],
        edges=[Edge("r1", "r2_inv", "Energy")],
        subcircles={"sc_a": sc_a, "sc_b": sc_b},
    )
    res2 = validate_circle(c2)
    assert not res2.is_valid
    assert res2.has_subcode("SUBCIRCLE_RECURSION")


def test_error_subcircle_depth_solo_vs_altar() -> None:
    # Chuỗi 3 tầng: Cha -> SC1 (depth 1) -> SC2 (depth 2) -> SC3 (depth 3)
    sc3 = SubCircleDef(id="sc3", name_vi="Tầng_3", nodes=[RingNode("s3_d", 2, "Discharge")])
    sc2 = SubCircleDef(
        id="sc2", name_vi="Tầng_2", nodes=[RingNode("s2_i", 2, "Invoke", {"subcircle_id": "sc3"})]
    )
    sc1 = SubCircleDef(
        id="sc1", name_vi="Tầng_1", nodes=[RingNode("s1_i", 2, "Invoke", {"subcircle_id": "sc2"})]
    )
    c = CircleGraph(
        id="TEST_depth3",
        name_vi="Lồng 3 tầng",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_i", 2, "Invoke", {"subcircle_id": "sc1"}),
        ],
        edges=[Edge("r1", "r2_i", "Energy")],
        subcircles={"sc1": sc1, "sc2": sc2, "sc3": sc3},
    )

    # Niệm tay đơn lẻ: tối đa 2 tầng -> phải bị chặn
    res_solo = validate_circle(c, host=ExecutionHost("hand_cast", "standard", 1))
    assert not res_solo.is_valid
    assert res_solo.has_error_code(RESOURCE_LIMIT_ERROR)
    assert res_solo.has_subcode("SUBCIRCLE_DEPTH_EXCEEDED")

    # Tế Đàn hoặc Đồng Niệm 2 người: mở khóa 3 tầng -> hợp lệ
    res_altar = compile_and_simulate(c, host=ExecutionHost("altar_standard", "standard", 1))
    assert res_altar.success is True
    res_sync = compile_and_simulate(c, host=ExecutionHost("hand_cast", "standard", 2))
    assert res_sync.success is True


def test_error_subcircle_inner_rings_and_src_main() -> None:
    sc_bad = SubCircleDef(
        id="sc_bad",
        name_vi="Vòng_Con_Lỗi",
        nodes=[
            RingNode("s_r1", 1, "src_main"),
            RingNode("s_r4", 4, "Discharge"),
        ],
    )
    c = CircleGraph(
        id="ERR_sc_rules",
        name_vi="Vòng con sai quy tắc",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "Invoke", {"subcircle_id": "sc_bad"}),
        ],
        edges=[Edge("r1", "r2_inv", "Energy")],
        subcircles={"sc_bad": sc_bad},
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_subcode("SUBCIRCLE_HAS_SRC_MAIN")
    assert res.has_subcode("SUBCIRCLE_INNER_RINGS_EXCEEDED")


def test_error_src_boost_limits_and_subcircle_x2_penalty() -> None:
    # Tổng 3 src_boost (2 ở Vòng Cha + 1 ở Vòng Con) -> bị chặn
    sc_boost = SubCircleDef(
        id="sc_b",
        name_vi="Vòng_Bơm",
        nodes=[
            RingNode("sb_boost", 2, "src_boost", {"mana_boost": 20.0, "element": "elem_air"}),
            RingNode("sb_dis", 3, "Discharge"),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sb_boost", "Energy"),
            Edge("sb_boost", "sb_dis", "Energy"),
        ],
    )
    c_too_many = CircleGraph(
        id="ERR_boost_3",
        name_vi="Quá 2 Bơm Mana Phụ",
        mana_main=60.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_b1", 2, "src_boost", {"mana_boost": 20.0, "element": "elem_fire"}),
            RingNode("r3_b2", 3, "src_boost", {"mana_boost": 20.0, "element": "elem_fire"}),
            RingNode("r4_inv", 4, "Invoke", {"subcircle_id": "sc_b"}),
        ],
        edges=[
            Edge("r1", "r2_b1", "Energy"),
            Edge("r2_b1", "r3_b2", "Energy"),
            Edge("r3_b2", "r4_inv", "Energy"),
        ],
        subcircles={"sc_b": sc_boost},
    )
    res = validate_circle(c_too_many)
    assert not res.is_valid
    assert res.has_error_code(RESOURCE_LIMIT_ERROR)
    assert res.has_subcode("SRC_BOOST_TOTAL_LIMIT")

    # Kiểm chứng phạt src_boost trong Vòng Con nhân đôi độc lập x2.0 so với Vòng Cha
    c_parent = CircleGraph(
        id="BOOST_parent",
        name_vi="Bơm ở Vòng Cha",
        mana_main=60.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r3_b", 3, "src_boost", {"mana_boost": 30.0, "element": "elem_air"}),
            RingNode("r4_dis", 4, "Discharge"),
        ],
        edges=[
            Edge("r1", "r2_inf", "Energy"),
            Edge("r2_inf", "r3_b", "Energy"),
            Edge("r3_b", "r4_dis", "Energy"),
        ],
    )
    sc_b_check = SubCircleDef(
        id="sc_b_check",
        name_vi="Vòng_Bơm_Kiểm",
        nodes=[
            RingNode("sb_b", 2, "src_boost", {"mana_boost": 30.0, "element": "elem_air"}),
            RingNode("sb_d", 3, "Discharge"),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sb_b", "Energy"),
            Edge("sb_b", "sb_d", "Energy"),
        ],
    )
    c_sub = CircleGraph(
        id="BOOST_sub",
        name_vi="Bơm trong Vòng Con",
        mana_main=60.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r3_inv", 3, "Invoke", {"subcircle_id": "sc_b_check"}),
        ],
        edges=[
            Edge("r1", "r2_inf", "Energy"),
            Edge("r2_inf", "r3_inv", "Energy"),
        ],
        subcircles={"sc_b_check": sc_b_check},
    )
    rp = compile_and_simulate(c_parent)
    rs = compile_and_simulate(c_sub)
    assert rp.success and rs.success
    assert abs(rs.breakdown_g["boost"] - rp.breakdown_g["boost"] * 2.0) <= 0.02


def test_error_mana_and_capacity_non_positive() -> None:
    c_bad_mana = CircleGraph(
        id="ERR_mana0",
        name_vi="Mana 0",
        mana_main=0.0,
        nodes=[RingNode("r1", 1, "src_main")],
    )
    assert validate_circle(c_bad_mana).has_subcode("INVALID_MANA_MAIN")

    c_bad_boost = CircleGraph(
        id="ERR_boost0",
        name_vi="Mana boost <= 0",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_b", 2, "src_boost", {"mana_boost": -5.0}),
        ],
        edges=[Edge("r1", "r2_b", "Energy")],
    )
    assert validate_circle(c_bad_boost).has_subcode("INVALID_MANA_BOOST")

    c_bad_cp = CircleGraph(
        id="ERR_cp0",
        name_vi="Capacity <= 0",
        mana_main=50.0,
        nodes=[RingNode("r1", 1, "src_main")],
        host=ExecutionHost(custom_cp_base=0.0),
    )
    assert validate_circle(c_bad_cp).has_subcode("INVALID_CAPACITY")


def test_dead_code_warnings_and_all_parallel_combos() -> None:
    # DEAD_CODE: nút r3_unused không có cạnh vào + Vòng Con sc_unused không được gọi
    sc_unused = SubCircleDef(id="sc_unused", name_vi="Vòng_Thừa", nodes=[RingNode("u1", 2, "Discharge")])
    c = CircleGraph(
        id="WARN_dead",
        name_vi="Cảnh báo mã thừa",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inf", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r3_dis", 3, "Discharge"),
            RingNode("r3_unused", 3, "Focus"),
        ],
        edges=[
            Edge("r1", "r2_inf", "Energy"),
            Edge("r2_inf", "r3_dis", "Energy"),
        ],
        subcircles={"sc_unused": sc_unused},
    )
    res = compile_and_simulate(c)
    assert res.success is True
    assert any(w.code == DEAD_CODE and w.subcode == "UNREACHABLE_NODE" for w in res.validation.warnings)
    assert any(w.code == DEAD_CODE and w.subcode == "UNUSED_SUBCIRCLE" for w in res.validation.warnings)

    # Kiểm tra đủ 7 cặp hiệu ứng ghép đồng thời trên cùng 1 vành
    for pair, (combo_id, _, _) in PARALLEL_IMPACT_COMBOS.items():
        a1, a2 = sorted(pair)
        combo_circle = CircleGraph(
            id=f"COMBO_{combo_id}",
            name_vi=f"Test {combo_id}",
            mana_main=50.0,
            nodes=[
                RingNode("r1", 1, "src_main"),
                RingNode("r2_inf", 2, "Infuse", {"element": "elem_water"}),
                RingNode("r3_a", 3, a1),
                RingNode("r3_b", 3, a2),
            ],
            edges=[
                Edge("r1", "r2_inf", "Energy"),
                Edge("r2_inf", "r3_a", "Energy"),
                Edge("r2_inf", "r3_b", "Energy"),
            ],
        )
        r = compile_and_simulate(combo_circle)
        assert r.success is True
        assert any(cb.id == combo_id for cb in r.combo_effects), f"Thiếu hiệu ứng ghép {combo_id}"


# ---------------------------------------------------------------------------
# 4. Fuzzing / Property-Based Test (seed cố định, 5.000 vòng ngẫu nhiên)
# ---------------------------------------------------------------------------
def _generate_random_circle(rng: random.Random, idx: int) -> CircleGraph:
    spec = load_spec()
    ring_atoms_pool = [
        aid
        for aid, a in spec.atoms.items()
        if aid not in ("src_main", "DefCircle") and a["version"] == "0.1"
    ]
    all_types = sorted(spec.data_types)

    # 35% cố tình sinh ca hợp lệ chuẩn; 65% sinh tự do có thể dính lỗi đa dạng
    guided_valid = rng.random() < 0.35

    mana_main = rng.uniform(10.0, 150.0) if (guided_valid or rng.random() > 0.05) else rng.choice([0.0, -15.0])
    num_rings = rng.randint(2, 7)

    nodes: list[RingNode] = []
    edges: list[Edge] = []
    subcircles: dict[str, SubCircleDef] = {}

    # Vòng 1
    if guided_valid or rng.random() > 0.05:
        nodes.append(RingNode("r1_src", 1, "src_main"))
    else:
        # Cố tình bỏ Vòng 1 hoặc đặt sai atom
        if rng.random() < 0.5:
            nodes.append(RingNode("r1_bad", 1, "Infuse", {"element": "elem_fire"}))

    boosts_used = 0
    nodes_by_ring: dict[int, list[RingNode]] = {1: list(nodes)}

    for r in range(2, num_rings + 1):
        cap = spec.ring_slots[r]
        used_slots = 0
        used_atoms: set[str] = set()
        r_nodes: list[RingNode] = []
        target_count = rng.randint(1, min(4, cap))

        for k in range(target_count):
            aid = rng.choice(ring_atoms_pool)
            if guided_valid:
                # Lọc để tuân thủ slot, không trùng atom, không quá 2 src_boost
                candidates = [
                    a
                    for a in ring_atoms_pool
                    if a not in used_atoms
                    and used_slots + int(spec.atoms[a]["slots"]) <= cap
                    and (a != "src_boost" or boosts_used < 2)
                ]
                if not candidates:
                    break
                aid = rng.choice(candidates)

            params: dict[str, object] = {}
            if aid == "Infuse":
                params["element"] = (
                    rng.choice(BASE_ELEMENT_IDS)
                    if (guided_valid or rng.random() > 0.08)
                    else AETHER_ID
                )
            elif aid == "InvertQuality":
                params["axis"] = rng.choice(["heat", "texture"])
            elif aid == "src_boost":
                boosts_used += 1
                params["mana_boost"] = (
                    round(rng.uniform(5.0, 50.0), 1)
                    if (guided_valid or rng.random() > 0.1)
                    else 0.0
                )
                params["element"] = rng.choice(BASE_ELEMENT_IDS)
            elif aid == "Extract":
                params["element"] = rng.choice(BASE_ELEMENT_IDS)
            elif aid == "Invoke":
                sc_id = f"sc_{idx}_{r}_{k}"
                sc_nodes = [
                    RingNode(f"{sc_id}_n1", 2, rng.choice(["Field", "Focus", "Discharge", "Bind"])),
                ]
                if not guided_valid and rng.random() < 0.12:
                    # Cố tình tạo đệ quy tự gọi
                    sc_nodes.append(RingNode(f"{sc_id}_rec", 3, "Invoke", {"subcircle_id": sc_id}))
                subcircles[sc_id] = SubCircleDef(
                    id=sc_id,
                    name_vi=f"VòngCon_{r}_{k}",
                    inputs=["Energy", "Pos"],
                    nodes=sc_nodes,
                )
                params["subcircle_id"] = sc_id

            node = RingNode(f"r{r}_n{k}", r, aid, params)
            r_nodes.append(node)
            nodes.append(node)
            used_atoms.add(aid)
            used_slots += int(spec.atoms[aid]["slots"])

        nodes_by_ring[r] = r_nodes

    # Sinh cạnh nối từ trong ra ngoài (và thỉnh thoảng cài cạnh ngược hoặc sai kiểu ở chế độ tự do)
    for r in range(2, num_rings + 1):
        prev_nodes = [n for pr in range(1, r) for n in nodes_by_ring.get(pr, [])]
        if not prev_nodes:
            continue
        for dst in nodes_by_ring.get(r, []):
            dst_atom = spec.get_atom(dst.atom_id)
            if dst_atom is None:
                continue
            if guided_valid:
                # Chỉ nối cạnh đúng kiểu dữ liệu và đi từ trong ra ngoài
                for dtype in dst_atom["in_types"]:
                    compat_srcs = [
                        s
                        for s in prev_nodes
                        if dtype in spec.atoms[s.atom_id]["out_types"]
                    ]
                    if compat_srcs and rng.random() < 0.65:
                        src = rng.choice(compat_srcs)
                        edges.append(Edge(src.id, dst.id, dtype))
            else:
                src = rng.choice(prev_nodes)
                dtype = rng.choice(all_types)
                if rng.random() < 0.08:
                    edges.append(Edge(dst.id, src.id, dtype))  # cạnh đi ngược
                else:
                    edges.append(Edge(src.id, dst.id, dtype))

    host = ExecutionHost(
        host_id=rng.choice(["hand_cast", "altar_standard"]),
        caster_tier=rng.choice(["novice", "standard", "archmage"]),
        sync_casters=rng.choice([1, 2, 3]),
    )

    return CircleGraph(
        id=f"FUZZ_{idx}",
        name_vi=f"Vòng Ngẫu Nhiên #{idx}",
        mana_main=round(mana_main, 2),
        nodes=nodes,
        edges=edges,
        subcircles=subcircles,
        host=host,
    )


def test_fuzz_5000_random_circles_property_based() -> None:
    rng = random.Random(20261203)
    total = 5000
    valid_count = 0
    invalid_count = 0
    error_code_counts: Counter[str] = Counter()
    instability_counts: Counter[str] = Counter()

    for i in range(total):
        circle = _generate_random_circle(rng, i)
        res = compile_and_simulate(circle)

        if res.success:
            valid_count += 1
            assert 0.0 <= res.loss_rate <= 1.0, f"loss_rate ngoài [0,1]: {res.loss_rate}"
            assert res.load_ratio_u >= 0.0, f"load_ratio_u âm: {res.load_ratio_u}"
            assert 0.0 <= res.effective_energy <= res.mana_total + 1e-6, "Vi phạm ĐL1"
            assert res.cast_time_sec > 0.0
            instability_counts[res.instability_id] += 1
        else:
            invalid_count += 1
            assert len(res.validation.errors) >= 1
            seen_codes = {e.code for e in res.validation.errors}
            for code in seen_codes:
                error_code_counts[code] += 1

    print(
        f"\n[FUZZ 5000] Hợp lệ: {valid_count} | Bị chặn: {invalid_count} | "
        f"Lỗi theo tầng: {dict(error_code_counts)} | "
        f"Phân bố bất ổn (hợp lệ): {dict(instability_counts)}"
    )

    assert valid_count + invalid_count == total
    assert valid_count >= 1000, f"Cần ít nhất 1000 vòng hợp lệ, nhận {valid_count}"
    assert error_code_counts[SYNTAX_ERROR] > 0
    assert error_code_counts[TYPE_COMPATIBILITY_ERROR] > 0
    assert error_code_counts[RESOURCE_LIMIT_ERROR] > 0


# ---------------------------------------------------------------------------
# 5. Regression tests cho 3 lỗi Trung bình + 1 Nhẹ từ QA
# ---------------------------------------------------------------------------
def test_regression_src_boost_counted_by_invoke_call_tree() -> None:
    # 1 Vòng Con chứa 1 src_boost nhưng bị Invoke 3 lần -> tổng thực thi = 3 > 2 -> phải bị chặn
    sc_one_boost = SubCircleDef(
        id="sc_boost_1",
        name_vi="Vòng_Bơm_Đơn",
        nodes=[
            RingNode("sb_b", 2, "src_boost", {"mana_boost": 15.0, "element": "elem_fire"}),
            RingNode("sb_d", 3, "Discharge"),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sb_b", "Energy"),
            Edge("sb_b", "sb_d", "Energy"),
        ],
    )
    c_bypass = CircleGraph(
        id="REG_boost_invoke_3x",
        name_vi="Lách giới hạn bơm bằng Invoke 3 lần",
        mana_main=60.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "Invoke", {"subcircle_id": "sc_boost_1"}),
            RingNode("r3_inv", 3, "Invoke", {"subcircle_id": "sc_boost_1"}),
            RingNode("r4_inv", 4, "Invoke", {"subcircle_id": "sc_boost_1"}),
        ],
        edges=[
            Edge("r1", "r2_inv", "Energy"),
            Edge("r2_inv", "r3_inv", "Energy"),
            Edge("r3_inv", "r4_inv", "Energy"),
        ],
        subcircles={"sc_boost_1": sc_one_boost},
    )
    res_bypass = validate_circle(c_bypass)
    assert not res_bypass.is_valid
    assert res_bypass.has_error_code(RESOURCE_LIMIT_ERROR)
    assert res_bypass.has_subcode("SRC_BOOST_TOTAL_LIMIT")

    # Ngược lại: Vòng Cha có 2 src_boost + 1 Vòng Con KHÔNG ĐƯỢC GỌI chứa 1 src_boost -> hợp lệ
    c_unused_ok = CircleGraph(
        id="REG_boost_unused_sc",
        name_vi="Vòng Con thừa không tính vào tổng src_boost thực thi",
        mana_main=60.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_b1", 2, "src_boost", {"mana_boost": 15.0, "element": "elem_fire"}),
            RingNode("r3_b2", 3, "src_boost", {"mana_boost": 15.0, "element": "elem_fire"}),
            RingNode("r4_d", 4, "Discharge"),
        ],
        edges=[
            Edge("r1", "r2_b1", "Energy"),
            Edge("r2_b1", "r3_b2", "Energy"),
            Edge("r3_b2", "r4_d", "Energy"),
        ],
        subcircles={"sc_boost_1": sc_one_boost},
    )
    res_ok = validate_circle(c_unused_ok)
    assert res_ok.is_valid
    assert res_ok.has_subcode("UNUSED_SUBCIRCLE")


def test_regression_subcircle_structural_guards() -> None:
    # 1. DefCircle trong SubCircleDef.nodes -> DEFCIRCLE_ON_RING
    # 2. inner_rings_count = 0 -> SUBCIRCLE_INNER_RINGS_EXCEEDED
    # 3. Nút thao tác đặt ở Vành 1 của Vòng Con -> SUBCIRCLE_RING_1_RESERVED
    sc_bad = SubCircleDef(
        id="sc_struct_bad",
        name_vi="Vòng_Con_Sai_Cấu_Trúc",
        inner_rings_count=0,
        nodes=[
            RingNode("sc_r1_op", 1, "Focus"),
            RingNode("sc_r2_def", 2, "DefCircle"),
        ],
    )
    c = CircleGraph(
        id="REG_sc_struct",
        name_vi="Kiểm tra cấu trúc Vòng Con",
        mana_main=50.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "Invoke", {"subcircle_id": "sc_struct_bad"}),
        ],
        edges=[Edge("r1", "r2_inv", "Energy")],
        subcircles={"sc_struct_bad": sc_bad},
    )
    res = validate_circle(c)
    assert not res.is_valid
    assert res.has_subcode("SUBCIRCLE_INNER_RINGS_EXCEEDED")
    assert res.has_subcode("SUBCIRCLE_RING_1_RESERVED")
    assert res.has_subcode("DEFCIRCLE_ON_RING")


def test_regression_from_dict_safe_on_malformed_and_none() -> None:
    # Các trường tùy chọn là None không gây crash
    c = CircleGraph.from_dict(
        {
            "id": "SAFE_NONE",
            "name_vi": None,
            "mana_main": 30,
            "nodes": None,
            "edges": None,
            "subcircles": None,
            "host": None,
            "metadata": None,
        }
    )
    assert c.id == "SAFE_NONE"
    assert c.nodes == [] and c.edges == [] and c.subcircles == {}

    sc = SubCircleDef.from_dict(
        {
            "id": "sc_none",
            "inputs": None,
            "outputs": None,
            "nodes": None,
            "edges": None,
        }
    )
    assert sc.inputs == ["Energy"] and sc.outputs == [] and sc.nodes == []

    # Dữ liệu thiếu trường / sai kiểu -> raise ValueError tiếng Việt rõ ràng
    with pytest.raises(ValueError):
        CircleGraph.from_dict("not_a_dict")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        CircleGraph.from_dict({"mana_main": 40})  # thiếu id
    with pytest.raises(ValueError):
        RingNode.from_dict({"id": "n1", "ring": "hai", "atom_id": "Focus"})
    with pytest.raises(ValueError):
        Edge.from_dict({"from_node": "a"})  # thiếu to_node
    with pytest.raises(ValueError):
        CircleGraph.from_dict({"id": "c1", "mana_main": "abc"})


def test_warning_invert_on_pure_energy() -> None:
    c = CircleGraph(
        id="WARN_invert_pure",
        name_vi="Đảo tính chất trên năng lượng thuần",
        mana_main=40.0,
        nodes=[
            RingNode("r1", 1, "src_main"),
            RingNode("r2_inv", 2, "InvertQuality", {"axis": "texture"}),
            RingNode("r3_dis", 3, "Discharge"),
        ],
        edges=[
            Edge("r1", "r2_inv", "Energy"),
            Edge("r2_inv", "r3_dis", "Energy"),
        ],
    )
    res = compile_and_simulate(c)
    assert res.success is True
    assert any(
        w.code == DEAD_CODE and w.subcode == "INVERT_ON_PURE_ENERGY"
        for w in res.validation.warnings
    )
