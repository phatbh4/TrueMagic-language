"""TrueMagic v0.1 — 6 phép mẫu hoàn chỉnh dạng CircleGraph (5 phép mẫu Phần 2 + Khiên Thông Minh)."""

from __future__ import annotations

from .model import CircleGraph, Edge, ExecutionHost, RingNode, StackGraph, SubCircleDef
from .validator import INPUT_PORT_NODE_ID


def preset_1_fire_bolt() -> CircleGraph:
    """1. Đạn Hỏa cơ bản (3 vòng)."""
    return CircleGraph(
        id="S1_fire_bolt",
        name_vi="1. Đạn Hỏa cơ bản (3 vòng)",
        mana_main=40.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r2_point", 2, "Point"),
            RingNode("r3_propel", 3, "Propel"),
            RingNode("r3_discharge", 3, "Discharge"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r1_src", "r2_point", "Energy"),
            Edge("r2_infuse", "r3_propel", "Energy"),
            Edge("r2_infuse", "r3_discharge", "Energy"),
            Edge("r2_point", "r3_discharge", "Pos"),
        ],
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def preset_2_vortex_chain() -> CircleGraph:
    """2. Lốc Xoáy Gom Địch & Nổ Chuỗi (5 vòng, Đảo Kết Cấu Khí->Hỏa + Phép Chuỗi)."""
    return CircleGraph(
        id="S2_vortex_chain",
        name_vi="2. Lốc Xoáy Gom Địch & Nổ Chuỗi (5 vòng)",
        mana_main=60.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_air"}),
            RingNode("r2_scan", 2, "Scan"),
            RingNode("r3_field", 3, "Field"),
            RingNode("r3_impulse", 3, "Impulse", {"mode": "pull"}),
            RingNode("r4_invert", 4, "InvertQuality", {"axis": "texture"}),
            RingNode("r4_fork", 4, "Fork", {"ratio": [0.5, 0.5]}),
            RingNode("r5_discharge", 5, "Discharge"),
            RingNode("r5_conduct", 5, "Conduct"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r2_infuse", "r3_field", "Energy"),
            Edge("r2_scan", "r3_field", "Pos"),
            Edge("r2_infuse", "r3_impulse", "Energy"),
            Edge("r2_scan", "r3_impulse", "Pos"),
            Edge("r3_field", "r4_invert", "Energy"),
            Edge("r3_field", "r4_fork", "Energy"),
            Edge("r4_invert", "r5_discharge", "Energy"),
            Edge("r3_field", "r5_discharge", "Pos"),
            Edge("r4_invert", "r5_conduct", "Energy"),
            Edge("r3_impulse", "r5_conduct", "Entity"),
        ],
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def preset_3_hyper_focus_beam() -> CircleGraph:
    """3. Tia Nén Cực Áp 3 tầng (5 vòng, 3 lần Focus nối tiếp)."""
    return CircleGraph(
        id="S3_hyper_focus_beam",
        name_vi="3. Tia Nén Cực Áp 3 tầng (5 vòng)",
        mana_main=80.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r2_point", 2, "Point"),
            RingNode("r3_focus_1", 3, "Focus"),
            RingNode("r3_propel", 3, "Propel"),
            RingNode("r4_focus_2", 4, "Focus"),
            RingNode("r5_focus_3", 5, "Focus"),
            RingNode("r5_discharge", 5, "Discharge"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r1_src", "r2_point", "Energy"),
            Edge("r2_infuse", "r3_focus_1", "Energy"),
            Edge("r2_infuse", "r3_propel", "Energy"),
            Edge("r3_focus_1", "r4_focus_2", "Energy"),
            Edge("r4_focus_2", "r5_focus_3", "Energy"),
            Edge("r4_focus_2", "r5_discharge", "Energy"),
            Edge("r3_propel", "r5_discharge", "Pos"),
        ],
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def preset_4_firebolt_vacuum_subcircle() -> CircleGraph:
    """4. Đạn Hỏa Gọi Vòng Con Chân Không (4 vòng + Vòng Con 3 vòng)."""
    vacuum_sc = SubCircleDef(
        id="sub_vacuum_zone",
        name_vi="Vòng_Chân_Không",
        inputs=["Energy", "Pos"],
        outputs=[],
        inner_rings_count=3,
        nodes=[
            RingNode("sc_r2_field", 2, "Field"),
            RingNode("sc_r2_extract", 2, "Extract", {"element": "elem_air"}),
            RingNode("sc_r2_impulse", 2, "Impulse", {"mode": "push_out"}),
            RingNode("sc_r3_shell", 3, "Shell", {"duration_sec": 1.5}),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sc_r2_field", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_field", "Pos"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_extract", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_extract", "Pos"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_impulse", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_impulse", "Pos"),
            Edge("sc_r2_field", "sc_r3_shell", "Energy"),
            Edge("sc_r2_field", "sc_r3_shell", "Pos"),
        ],
    )
    return CircleGraph(
        id="S4_firebolt_vacuum_subcircle",
        name_vi="4. Đạn Hỏa Gọi Vòng Con Chân Không (4+3 vòng)",
        mana_main=70.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r2_point", 2, "Point"),
            RingNode("r3_propel", 3, "Propel"),
            RingNode("r3_when", 3, "When", {"event": "on_hit"}),
            RingNode("r4_invoke", 4, "Invoke", {"subcircle_id": "sub_vacuum_zone"}),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r1_src", "r2_point", "Energy"),
            Edge("r2_infuse", "r3_propel", "Energy"),
            Edge("r2_infuse", "r3_when", "Energy"),
            Edge("r2_point", "r3_when", "Pos"),
            Edge("r3_when", "r4_invoke", "Energy"),
            Edge("r3_when", "r4_invoke", "Pos"),
        ],
        subcircles={vacuum_sc.id: vacuum_sc},
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def _build_aether_base_nodes_edges() -> tuple[list[RingNode], list[Edge]]:
    nodes = [
        RingNode("r1_src", 1, "src_main"),
        RingNode("r2_infuse_fire", 2, "Infuse", {"element": "elem_fire"}),
        RingNode("r2_fork", 2, "Fork"),
        RingNode("r3_invert_air", 3, "InvertQuality", {"axis": "texture"}),
        RingNode("r3_boost_water", 3, "src_boost", {"mana_boost": 40.0, "element": "elem_water"}),
        RingNode("r4_infuse_earth", 4, "Infuse", {"element": "elem_earth"}),
        RingNode("r4_blend_fa", 4, "Blend"),
        RingNode("r4_focus_1", 4, "Focus"),
        RingNode("r5_blend_we", 5, "Blend"),
        RingNode("r5_focus_2", 5, "Focus"),
        RingNode("r5_field", 5, "Field"),
        RingNode("r6_blend_all", 6, "Blend"),
        RingNode("r6_focus_3", 6, "Focus"),
        RingNode("r6_stab_1", 6, "Stabilize"),
        RingNode("r7_discharge", 7, "Discharge"),
        RingNode("r7_impulse", 7, "Impulse", {"mode": "collapse"}),
    ]
    edges = [
        Edge("r1_src", "r2_infuse_fire", "Energy"),
        Edge("r1_src", "r2_fork", "Energy"),
        Edge("r2_infuse_fire", "r3_invert_air", "Energy"),
        Edge("r2_infuse_fire", "r3_boost_water", "Energy"),
        Edge("r2_fork", "r4_infuse_earth", "Energy"),
        Edge("r2_infuse_fire", "r4_blend_fa", "Energy"),
        Edge("r3_invert_air", "r4_blend_fa", "Energy"),
        Edge("r2_infuse_fire", "r4_focus_1", "Energy"),
        Edge("r3_boost_water", "r5_blend_we", "Energy"),
        Edge("r4_infuse_earth", "r5_blend_we", "Energy"),
        Edge("r4_focus_1", "r5_focus_2", "Energy"),
        Edge("r4_blend_fa", "r5_field", "Energy"),
        Edge("r4_blend_fa", "r6_blend_all", "Energy"),
        Edge("r5_blend_we", "r6_blend_all", "Energy"),
        Edge("r5_focus_2", "r6_focus_3", "Energy"),
        Edge("r5_field", "r6_stab_1", "Energy"),
        Edge("r6_blend_all", "r7_discharge", "Energy"),
        Edge("r5_field", "r7_discharge", "Pos"),
        Edge("r6_blend_all", "r7_impulse", "Energy"),
        Edge("r5_field", "r7_impulse", "Pos"),
    ]
    return nodes, edges


def preset_5a_aether_solo_hand() -> CircleGraph:
    """5A. Đại Ma Pháp Aether (7 vòng — 1 người niệm tay, sẽ Vỡ vòng)."""
    nodes, edges = _build_aether_base_nodes_edges()
    return CircleGraph(
        id="S5A_aether_solo_hand",
        name_vi="5A. Đại Ma Pháp Aether (7 vòng — 1 người niệm tay)",
        mana_main=100.0,
        nodes=nodes,
        edges=edges,
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def preset_5b_aether_altar_stab() -> CircleGraph:
    """5B. Đại Ma Pháp Aether (7 vòng — Tế Đàn Chuẩn + 3 nút Ổn Định)."""
    nodes, edges = _build_aether_base_nodes_edges()
    nodes.append(RingNode("r5_stab_2", 5, "Stabilize"))
    nodes.append(RingNode("r7_stab_3", 7, "Stabilize"))
    edges.append(Edge("r4_focus_1", "r5_stab_2", "Energy"))
    edges.append(Edge("r6_blend_all", "r7_stab_3", "Energy"))
    return CircleGraph(
        id="S5B_aether_altar_stab",
        name_vi="5B. Đại Ma Pháp Aether (7 vòng — Tế Đàn + 3 Ổn Định)",
        mana_main=100.0,
        nodes=nodes,
        edges=edges,
        host=ExecutionHost(host_id="altar_standard", caster_tier="standard", sync_casters=1),
    )


def preset_5c_aether_sync2_altar() -> CircleGraph:
    """5C. Đại Ma Pháp Aether (7 vòng — Tế Đàn Chuẩn + Đồng Niệm 2 người)."""
    nodes, edges = _build_aether_base_nodes_edges()
    nodes.append(RingNode("r7_sync", 7, "SyncPort"))
    edges.append(Edge("r6_blend_all", "r7_sync", "Energy"))
    return CircleGraph(
        id="S5C_aether_sync2_altar",
        name_vi="5C. Đại Ma Pháp Aether (7 vòng — Tế Đàn + Đồng Niệm 2 người)",
        mana_main=100.0,
        nodes=nodes,
        edges=edges,
        host=ExecutionHost(host_id="altar_standard", caster_tier="standard", sync_casters=2),
    )


def preset_6_smart_counter_shield() -> CircleGraph:
    """6. Khiên Thông Minh Tự Phản Đòn Theo Trạng Thái (5 vòng + Vòng Con Phản Tứ Tính)."""
    counter_sc = SubCircleDef(
        id="sub_counter_element",
        name_vi="Vòng_Phản_Tứ_Tính",
        inputs=["Energy", "Entity"],
        outputs=[],
        inner_rings_count=3,
        nodes=[
            RingNode("sc_r2_sense", 2, "SenseState", {"check": "is_hot"}),
            RingNode("sc_r2_branch", 2, "BranchIf", {"condition": "target_is_hot"}),
            RingNode("sc_r3_invert_water", 3, "InvertQuality", {"axis": "texture"}),
            RingNode("sc_r3_bind", 3, "Bind"),
            RingNode("sc_r3_infuse_fire", 3, "Infuse", {"element": "elem_fire"}),
            RingNode("sc_r3_discharge", 3, "Discharge"),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sc_r2_sense", "Entity"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_branch", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_r2_branch", "Entity"),
            Edge("sc_r2_branch", "sc_r3_invert_water", "Energy"),
            Edge("sc_r2_branch", "sc_r3_bind", "Energy"),
            Edge("sc_r2_sense", "sc_r3_bind", "Entity"),
            Edge("sc_r2_branch", "sc_r3_infuse_fire", "Energy"),
            Edge("sc_r2_branch", "sc_r3_discharge", "Energy"),
        ],
    )
    return CircleGraph(
        id="S6_smart_counter_shield",
        name_vi="6. Khiên Thông Minh Tự Phản Đòn Theo Trạng Thái (5+3 vòng)",
        mana_main=50.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_earth"}),
            RingNode("r2_self", 2, "Self"),
            RingNode("r3_shell", 3, "Shell"),
            RingNode("r3_anchor", 3, "Anchor"),
            RingNode("r3_fork", 3, "Fork", {"ratio": [0.7, 0.3]}),
            RingNode("r4_absorb", 4, "Absorb"),
            RingNode("r4_when", 4, "When", {"event": "on_hit_received"}),
            RingNode("r5_invoke", 5, "Invoke", {"subcircle_id": "sub_counter_element"}),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r2_infuse", "r3_shell", "Energy"),
            Edge("r2_self", "r3_shell", "Pos"),
            Edge("r2_infuse", "r3_anchor", "Energy"),
            Edge("r2_self", "r3_anchor", "Entity"),
            Edge("r2_infuse", "r3_fork", "Energy"),
            Edge("r3_fork", "r4_absorb", "Energy"),
            Edge("r3_anchor", "r4_absorb", "Entity"),
            Edge("r3_fork", "r4_when", "Energy"),
            Edge("r3_shell", "r4_when", "Pos"),
            Edge("r4_when", "r5_invoke", "Energy"),
            Edge("r4_when", "r5_invoke", "Pos"),
        ],
        subcircles={counter_sc.id: counter_sc},
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def get_all_presets() -> dict[str, CircleGraph]:
    """Trả về toàn bộ các phép mẫu TrueMagic v0.1 (gồm 6 phép mẫu + biến thể 5A/5B/5C)."""
    spells = [
        preset_1_fire_bolt(),
        preset_2_vortex_chain(),
        preset_3_hyper_focus_beam(),
        preset_4_firebolt_vacuum_subcircle(),
        preset_5a_aether_solo_hand(),
        preset_5b_aether_altar_stab(),
        preset_5c_aether_sync2_altar(),
        preset_6_smart_counter_shield(),
    ]
    return {sp.id: sp for sp in spells}


def preset_7_dragon_living_altar() -> CircleGraph:
    """7 (v0.2). Tế Đàn Sống — Đồng Niệm Lệch Cổ Long (7 vòng, tách tải ΔG)."""
    dragon_branch_sc = SubCircleDef(
        id="sub_priest_flare",
        name_vi="Nhánh Tùy Biến Tư Tế",
        inputs=["Energy", "Pos"],
        outputs=["Energy"],
        inner_rings_count=2,
        nodes=[
            RingNode("sc_focus", 2, "Focus"),
            RingNode("sc_discharge", 2, "Discharge"),
        ],
        edges=[
            Edge(INPUT_PORT_NODE_ID, "sc_focus", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_discharge", "Energy"),
            Edge(INPUT_PORT_NODE_ID, "sc_discharge", "Pos"),
        ],
    )
    return CircleGraph(
        id="S7_dragon_living_altar",
        name_vi="7. Tế Đàn Sống — Đồng Niệm Lệch Cổ Long (7 vòng)",
        mana_main=160.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse_fire", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("r2_scan", 2, "Scan"),
            RingNode("r3_field", 3, "Field"),
            RingNode("r3_propel", 3, "Propel"),
            RingNode("r4_focus1", 4, "Focus"),
            RingNode("r4_fork", 4, "Fork", {"ratio": [0.6, 0.4]}),
            RingNode("r5_invert", 5, "InvertQuality", {"axis": "texture"}),
            RingNode("r5_invoke", 5, "Invoke", {"subcircle_id": "sub_priest_flare"}),
            RingNode("r6_stab", 6, "Stabilize"),
            RingNode("r6_focus2", 6, "Focus"),
            RingNode("r7_discharge", 7, "Discharge"),
            RingNode("r7_impulse", 7, "Impulse"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse_fire", "Energy"),
            Edge("r2_infuse_fire", "r3_field", "Energy"),
            Edge("r2_scan", "r3_field", "Pos"),
            Edge("r2_infuse_fire", "r3_propel", "Energy"),
            Edge("r3_field", "r4_focus1", "Energy"),
            Edge("r3_field", "r4_fork", "Energy"),
            Edge("r4_focus1", "r5_invert", "Energy"),
            Edge("r4_fork", "r5_invoke", "Energy"),
            Edge("r3_field", "r5_invoke", "Pos"),
            Edge("r5_invert", "r6_stab", "Energy"),
            Edge("r5_invert", "r6_focus2", "Energy"),
            Edge("r6_focus2", "r7_discharge", "Energy"),
            Edge("r3_field", "r7_discharge", "Pos"),
            Edge("r6_focus2", "r7_impulse", "Energy"),
            Edge("r3_field", "r7_impulse", "Pos"),
        ],
        subcircles={dragon_branch_sc.id: dragon_branch_sc},
        host=ExecutionHost(
            host_id="living_altar_dragon",
            caster_tier="standard",
            sync_casters=1,
            sync_desync_sec=0.10,
        ),
    )


def preset_8_alchemy_storm_blade() -> CircleGraph:
    """8 (v0.2). Kiệt Tác Kiếm Giả Kim 3 Vòng — Lưỡi Đao Sét (giới hạn 3 vòng nghệ thuật & độ bền)."""
    return CircleGraph(
        id="S8_alchemy_storm_blade",
        name_vi="8. Kiệt Tác Kiếm Giả Kim 3 Vòng — Lưỡi Đao Sét",
        mana_main=45.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_air"}),
            RingNode("r2_self", 2, "Self"),
            RingNode("r3_shell", 3, "Shell"),
            RingNode("r3_discharge", 3, "Discharge"),
            RingNode("r3_conduct", 3, "Conduct"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r2_infuse", "r3_shell", "Energy"),
            Edge("r2_self", "r3_shell", "Pos"),
            Edge("r2_infuse", "r3_discharge", "Energy"),
            Edge("r2_self", "r3_discharge", "Pos"),
            Edge("r2_infuse", "r3_conduct", "Energy"),
            Edge("r2_self", "r3_conduct", "Entity"),
        ],
        host=ExecutionHost(host_id="alchemy_blade", caster_tier="standard", sync_casters=1),
    )


def preset_9_vertical_stack_inferno() -> StackGraph:
    """9 (v0.2). Tháp Vòng 2 Tầng — Hỏa Ngục Liên Hoàn (TopPort -> BottomPort)."""
    floor_1 = CircleGraph(
        id="S9_floor1_fire_core",
        name_vi="Tầng 1: Lõi Hỏa Tích Tụ",
        mana_main=70.0,
        nodes=[
            RingNode("f1_src", 1, "src_main"),
            RingNode("f1_infuse", 2, "Infuse", {"element": "elem_fire"}),
            RingNode("f1_scan", 2, "Scan"),
            RingNode("f1_focus", 3, "Focus"),
            RingNode("f1_top", 4, "TopPort"),
        ],
        edges=[
            Edge("f1_src", "f1_infuse", "Energy"),
            Edge("f1_infuse", "f1_focus", "Energy"),
            Edge("f1_focus", "f1_top", "Energy"),
            Edge("f1_scan", "f1_top", "Pos"),
        ],
    )
    floor_2 = CircleGraph(
        id="S9_floor2_air_shockwave",
        name_vi="Tầng 2: Bão Khí Xung Kích",
        mana_main=0.0,
        nodes=[
            RingNode("f2_bot", 1, "BottomPort"),
            RingNode("f2_infuse", 2, "Infuse", {"element": "elem_air"}),
            RingNode("f2_field", 3, "Field"),
            RingNode("f2_discharge", 4, "Discharge"),
            RingNode("f2_impulse", 4, "Impulse"),
        ],
        edges=[
            Edge("f2_bot", "f2_infuse", "Energy"),
            Edge("f2_infuse", "f2_field", "Energy"),
            Edge("f2_bot", "f2_field", "Pos"),
            Edge("f2_field", "f2_discharge", "Energy"),
            Edge("f2_field", "f2_discharge", "Pos"),
            Edge("f2_field", "f2_impulse", "Energy"),
            Edge("f2_field", "f2_impulse", "Pos"),
        ],
    )
    return StackGraph(
        id="S9_vertical_stack_inferno",
        name_vi="9. Tháp Vòng 2 Tầng — Hỏa Ngục Liên Hoàn",
        floors=[floor_1, floor_2],
        host=ExecutionHost(host_id="hand_cast", caster_tier="standard", sync_casters=1),
    )


def preset_11_alchemy_bearing_armor() -> CircleGraph:
    """11 (v0.2). Áo Giáp Giả Kim 2 Vòng — Giáp Hộ Mệnh Thổ (vòng bi + lót cách nhiệt, tự do sửa Vòng 2)."""
    return CircleGraph(
        id="S11_alchemy_bearing_armor",
        name_vi="11. Áo Giáp Giả Kim 2 Vòng — Giáp Hộ Mệnh",
        mana_main=35.0,
        nodes=[
            RingNode("r1_src", 1, "src_main"),
            RingNode("r2_infuse", 2, "Infuse", {"element": "elem_earth"}),
            RingNode("r2_shell", 2, "Shell"),
        ],
        edges=[
            Edge("r1_src", "r2_infuse", "Energy"),
            Edge("r1_src", "r2_shell", "Energy"),
        ],
        host=ExecutionHost(host_id="alchemy_armor", caster_tier="standard", sync_casters=1),
    )


def get_v02_presets() -> dict[str, CircleGraph]:
    """Trả về các phép mẫu đơn vòng mới của TrueMagic v0.2."""
    spells = [
        preset_7_dragon_living_altar(),
        preset_8_alchemy_storm_blade(),
        preset_11_alchemy_bearing_armor(),
    ]
    return {sp.id: sp for sp in spells}
