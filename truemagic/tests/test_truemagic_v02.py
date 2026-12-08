"""TrueMagic v0.2 — Bộ kiểm thử tự động cho Tháp Vòng Dọc, Đồng Niệm Lệch (Tế Đàn Sống) & Giả Kim."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

TRUEMAGIC_ROOT = Path(__file__).resolve().parents[1]
if str(TRUEMAGIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TRUEMAGIC_ROOT))

from simulator import (  # noqa: E402
    CircleGraph,
    Edge,
    ExecutionHost,
    RingNode,
    StackGraph,
    compile_and_simulate,
    compile_and_simulate_stack,
    get_all_presets,
    preset_7_dragon_living_altar,
    preset_8_alchemy_storm_blade,
    preset_9_vertical_stack_inferno,
)


class TestTrueMagicV02(unittest.TestCase):
    def test_all_v01_presets_still_pass(self) -> None:
        presets = get_all_presets()
        self.assertEqual(len(presets), 8)
        for pid, circle in presets.items():
            res = compile_and_simulate(circle)
            self.assertTrue(res.success, f"Preset {pid} bị lỗi: {res.validation.errors}")
            self.assertGreater(res.capacity_cp, 0.0)
            self.assertGreater(res.total_load_g, 0.0)

    def test_dragon_living_altar_delta_g_and_neural_backlash(self) -> None:
        # 1. Trong ngưỡng cửa sổ đồng bộ (0.10s <= 0.25s) -> Rồng gánh khung, pháp sư chỉ gánh ΔG
        spell_ok = preset_7_dragon_living_altar()
        res_ok = compile_and_simulate(spell_ok)
        self.assertTrue(res_ok.success, res_ok.validation.errors)
        self.assertGreater(res_ok.dragon_load_g, 10.0)
        self.assertGreater(res_ok.delta_g_caster, 0.0)
        self.assertLess(res_ok.delta_g_caster, res_ok.total_load_g)
        self.assertFalse(res_ok.neural_backlash_warning)
        self.assertEqual(res_ok.sync_desync_penalty_g, 0.0)
        self.assertLessEqual(res_ok.load_ratio_u, 1.0)

        # 2. Lệch nhịp 0.65s > 0.25s -> Cháy Thần Kinh + tăng vọt tải & hao hụt
        host_bad = ExecutionHost(
            host_id="living_altar_dragon",
            caster_tier="standard",
            sync_casters=1,
            sync_desync_sec=0.65,
        )
        res_bad = compile_and_simulate(spell_ok, host=host_bad)
        self.assertTrue(res_bad.success)
        self.assertTrue(res_bad.neural_backlash_warning)
        self.assertGreater(res_bad.sync_desync_penalty_g, 10.0)
        self.assertGreater(res_bad.load_ratio_u, res_ok.load_ratio_u)
        self.assertLess(res_bad.effective_energy, res_ok.effective_energy)

    def test_alchemy_hardware_limits_and_durability(self) -> None:
        blade_spell = preset_8_alchemy_storm_blade()
        res_blade = compile_and_simulate(blade_spell)
        self.assertTrue(res_blade.success, res_blade.validation.errors)
        self.assertIsNotNone(res_blade.alchemy_uses_remaining)
        self.assertGreater(res_blade.alchemy_uses_remaining or 0, 0)

        # Khắc phép 4 vòng lên Nhẫn Giả Kim (trần 2 vòng) -> lỗi HOST_RING_LIMIT_EXCEEDED
        ring_host = ExecutionHost(host_id="alchemy_ring", caster_tier="standard", sync_casters=1)
        res_ring = compile_and_simulate(blade_spell, host=ring_host)
        self.assertFalse(res_ring.success)
        self.assertTrue(res_ring.validation.has_subcode("HOST_RING_LIMIT_EXCEEDED"))

        # Máy Giả Kim Từ Trường (trần 5 vòng, Cp cố định 65) chạy mượt phép 3 vòng, nhưng từ chối phép 7 vòng
        maglev_host = ExecutionHost(host_id="maglev_engine", caster_tier="novice", sync_casters=1)
        res_maglev = compile_and_simulate(blade_spell, host=maglev_host)
        self.assertTrue(res_maglev.success)
        self.assertGreaterEqual(res_maglev.capacity_cp, 65.0)
        self.assertEqual(res_maglev.alchemy_uses_remaining, 50)

        dragon_7ring = preset_7_dragon_living_altar()
        res_maglev_over = compile_and_simulate(dragon_7ring, host=maglev_host)
        self.assertFalse(res_maglev_over.success)
        self.assertTrue(res_maglev_over.validation.has_subcode("HOST_RING_LIMIT_EXCEEDED"))

    def test_vertical_stack_inferno_success(self) -> None:
        stack = preset_9_vertical_stack_inferno()
        res = compile_and_simulate_stack(stack)
        self.assertTrue(res.success, res.validation.errors)
        self.assertEqual(res.floors_count, 2)
        self.assertEqual(len(res.floor_results), 2)
        self.assertGreater(res.final_effective_energy, 0.0)
        self.assertLess(res.final_effective_energy, res.total_mana_in)
        self.assertIn("elem_air", res.final_element_shares)

    def test_vertical_stack_opposite_axis_conflict_and_altar_override(self) -> None:
        stack = preset_9_vertical_stack_inferno()
        # Đổi tầng 2 thành Thủy (đối đỉnh với Hỏa ở tầng 1, d=2)
        for n in stack.floors[1].nodes:
            if n.atom_id == "Infuse":
                n.params["element"] = "elem_water"

        res_hand = compile_and_simulate_stack(stack, host=ExecutionHost("hand_cast", "standard", 1))
        self.assertFalse(res_hand.success)
        self.assertTrue(res_hand.validation.has_subcode("STACK_VERTICAL_AXIS_CONFLICT"))

        # Trên Tế Đàn Chuẩn cho phép nối cặp xung khắc
        res_altar = compile_and_simulate_stack(stack, host=ExecutionHost("altar_standard", "standard", 1))
        self.assertTrue(res_altar.success, res_altar.validation.errors)

    def test_vertical_stack_lower_unstable_and_height_limit(self) -> None:
        # 1. Tầng dưới quá tải (U > 1.0) -> sập tháp
        stack = preset_9_vertical_stack_inferno()
        stack.floors[0].mana_main = 350.0  # Ép áp suất mana khiến tầng 1 vượt U > 1.0
        res_unstable = compile_and_simulate_stack(
            stack, host=ExecutionHost("hand_cast", "novice", 1)
        )
        self.assertFalse(res_unstable.success)
        self.assertTrue(res_unstable.validation.has_subcode("STACK_LOWER_UNSTABLE"))

        # 2. Vượt chiều cao tháp (4 tầng trên hand_cast đơn lẻ -> trần 3 tầng)
        stack_tall = preset_9_vertical_stack_inferno()
        stack_tall.floors = [stack_tall.floors[0], stack_tall.floors[1], stack_tall.floors[1], stack_tall.floors[1]]
        res_tall = compile_and_simulate_stack(
            stack_tall, host=ExecutionHost("hand_cast", "standard", 1)
        )
        self.assertFalse(res_tall.success)
        self.assertTrue(res_tall.validation.has_subcode("STACK_HEIGHT_EXCEEDED"))

    def test_vertical_stack_missing_ports(self) -> None:
        f1 = CircleGraph(
            id="f1_no_top",
            name_vi="Tầng 1 thiếu TopPort",
            mana_main=40.0,
            nodes=[
                RingNode("r1", 1, "src_main"),
                RingNode("r2", 2, "Infuse", {"element": "elem_fire"}),
            ],
            edges=[Edge("r1", "r2", "Energy")],
        )
        f2 = CircleGraph(
            id="f2_no_bot",
            name_vi="Tầng 2 thiếu BottomPort",
            mana_main=40.0,
            nodes=[
                RingNode("r1", 1, "src_main"),
                RingNode("r2", 2, "Discharge"),
            ],
            edges=[Edge("r1", "r2", "Energy")],
        )
        res = compile_and_simulate_stack(StackGraph("bad_stack", "Tháp thiếu cổng", [f1, f2]))
        self.assertFalse(res.success)
        self.assertTrue(res.validation.has_subcode("STACK_MISSING_TOP_PORT"))

    def test_qa_src_boost_on_upper_floor_no_zero_division(self) -> None:
        """QA hồi quy: Bơm Mana Phụ (src_boost) trên Tầng 2 (mana_main=0) dùng eff_mana_main, không chia cho 0."""
        stack = preset_9_vertical_stack_inferno()
        stack.floors[1].nodes.append(
            RingNode("f2_boost", 3, "src_boost", {"mana_boost": 20.0, "element": "elem_air"})
        )
        stack.floors[1].edges.append(Edge("f2_infuse", "f2_boost", "Energy"))
        res = compile_and_simulate_stack(stack)
        self.assertTrue(res.success, res.validation.errors)
        self.assertGreater(res.floor_results[1].mana_boost_total, 0.0)
        self.assertGreater(res.floor_results[1].breakdown_g["boost"], 0.0)

    def test_stack_pipeline_role_lock(self) -> None:
        """Khóa Pipeline: cấm Discharge ở tầng dưới/giữa và bắt buộc nút xả ở tầng đỉnh."""
        # 1. Đặt Discharge ở Tầng 1 -> báo lỗi STACK_PREMATURE_DISCHARGE
        st1 = preset_9_vertical_stack_inferno()
        st1.floors[0].nodes.append(RingNode("f1_bad_dis", 4, "Discharge"))
        st1.floors[0].edges.append(Edge("f1_focus", "f1_bad_dis", "Energy"))
        res1 = compile_and_simulate_stack(st1)
        self.assertFalse(res1.success)
        self.assertTrue(res1.validation.has_subcode("STACK_PREMATURE_DISCHARGE"))

        # 2. Tầng Đỉnh không có nút Tác Động xả -> báo lỗi STACK_TOP_MISSING_TERMINAL
        st2 = preset_9_vertical_stack_inferno()
        st2.floors[1].nodes = [
            RingNode("f2_bot", 1, "BottomPort"),
            RingNode("f2_inf", 2, "Infuse", {"element": "elem_air"}),
            RingNode("f2_fld", 3, "Field"),
        ]
        st2.floors[1].edges = [
            Edge("f2_bot", "f2_inf", "Energy"),
            Edge("f2_inf", "f2_fld", "Energy"),
            Edge("f2_bot", "f2_fld", "Pos"),
        ]
        res2 = compile_and_simulate_stack(st2)
        self.assertFalse(res2.success)
        self.assertTrue(res2.validation.has_subcode("STACK_TOP_MISSING_TERMINAL"))


if __name__ == "__main__":
    unittest.main()
