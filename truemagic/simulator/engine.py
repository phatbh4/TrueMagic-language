"""TrueMagic v0.1 — Bộ biên dịch & mô phỏng dòng chảy, tải vòng, hiệu ứng ghép và chuyển pha Aether."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from .model import CircleGraph, Edge, ExecutionHost, RingNode, SubCircleDef
from .spec import AETHER_ID, BASE_ELEMENT_IDS, TrueMagicSpec, load_spec
from .validator import INPUT_PORT_NODE_ID, ValidationResult, validate_circle

# 7 Hiệu ứng ghép đồng thời khi 2 Tác Động chạy song song trên CÙNG 1 vành (01A mục 6)
PARALLEL_IMPACT_COMBOS: dict[frozenset[str], tuple[str, str, str]] = {
    frozenset({"Discharge", "Impulse"}): (
        "shockwave",
        "Sóng Xung Kích",
        "Vừa gây sát thương vừa hất văng hoặc kéo gom mục tiêu.",
    ),
    frozenset({"Discharge", "Bind"}): (
        "elemental_shackle",
        "Xiềng Nguyên Tố",
        "Vừa gây sát thương vừa khóa chân mục tiêu tại chỗ.",
    ),
    frozenset({"Discharge", "Conduct"}): (
        "chain_spell",
        "Phép Chuỗi",
        "Trúng mục tiêu đầu rồi chuyền phần năng lượng dư sang mục tiêu kế bên.",
    ),
    frozenset({"Absorb", "Impulse"}): (
        "rebound_shield",
        "Khiên Phản Chấn",
        "Hấp thụ đòn đánh và đẩy bật kẻ tấn công ra xa.",
    ),
    frozenset({"Absorb", "Conduct"}): (
        "aegis_link",
        "Liên Kết Hộ Mệnh",
        "Chia sẻ lớp chắn năng lượng cho đồng minh trong phạm vi.",
    ),
    frozenset({"Bind", "Transmute"}): (
        "prison_field",
        "Vùng Giam Cầm",
        "Biến cả khu vực thành địa hình giữ chân liên tục.",
    ),
    frozenset({"Impulse", "Transmute"}): (
        "seismic_vortex",
        "Sóng Địa Chấn / Bão Cuốn",
        "Xé mặt đất hoặc cuốn vật thể trong vùng theo một hướng.",
    ),
}


@dataclass
class ComboEffect:
    """Một hiệu ứng ghép đồng thời hoặc cực đoan môi trường được phát hiện."""

    id: str
    name_vi: str
    category: str  # "parallel_impact" | "environmental_extreme"
    location: str
    atoms: list[str]
    elements: list[str] = field(default_factory=list)
    description_vi: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name_vi": self.name_vi,
            "category": self.category,
            "location": self.location,
            "atoms": list(self.atoms),
            "elements": list(self.elements),
            "description_vi": self.description_vi,
        }


@dataclass
class SimulationResult:
    """Kết quả đầy đủ sau khi biên dịch và mô phỏng một vòng phép TrueMagic."""

    success: bool
    validation: ValidationResult
    spell_id: str
    spell_name_vi: str
    rings_count: int = 0
    mana_main: float = 0.0
    mana_boost_total: float = 0.0
    mana_total: float = 0.0
    loss_rate: float = 0.0
    effective_energy: float = 0.0
    total_load_g: float = 0.0
    capacity_cp: float = 0.0
    load_ratio_u: float = 0.0
    instability_id: str = "invalid"
    instability_state: str = "Không hợp lệ"
    cast_time_sec: float = 0.0
    focus_stacks: int = 0
    density_mult: float = 1.0
    armor_penetration: float = 0.0
    element_shares: dict[str, float] = field(default_factory=dict)
    aether_activated: bool = False
    breakdown_g: dict[str, float] = field(default_factory=dict)
    combo_effects: list[ComboEffect] = field(default_factory=list)
    trace_vi: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "validation": self.validation.to_dict(),
            "spell_id": self.spell_id,
            "spell_name_vi": self.spell_name_vi,
            "rings_count": self.rings_count,
            "mana_main": self.mana_main,
            "mana_boost_total": self.mana_boost_total,
            "mana_total": self.mana_total,
            "loss_rate": self.loss_rate,
            "effective_energy": self.effective_energy,
            "total_load_g": self.total_load_g,
            "capacity_cp": self.capacity_cp,
            "load_ratio_u": self.load_ratio_u,
            "instability_id": self.instability_id,
            "instability_state": self.instability_state,
            "cast_time_sec": self.cast_time_sec,
            "focus_stacks": self.focus_stacks,
            "density_mult": self.density_mult,
            "armor_penetration": self.armor_penetration,
            "element_shares": dict(self.element_shares),
            "aether_activated": self.aether_activated,
            "breakdown_g": dict(self.breakdown_g),
            "combo_effects": [c.to_dict() for c in self.combo_effects],
            "trace_vi": list(self.trace_vi),
        }


def _merge_element_dists(dists: list[dict[str, float]]) -> dict[str, float]:
    non_empty = [d for d in dists if d]
    if not non_empty:
        return {}
    merged: dict[str, float] = defaultdict(float)
    for d in non_empty:
        for eid, share in d.items():
            merged[eid] += share
    total = sum(merged.values())
    if total <= 0:
        return {}
    return {eid: val / total for eid, val in merged.items() if val > 0}


def _dist_axis_distance(
    dist_a: dict[str, float],
    dist_b: dict[str, float],
    spec: TrueMagicSpec,
) -> int:
    if not dist_a or not dist_b:
        return 0
    elems_a = [e for e in dist_a if spec.is_base_element(e)]
    elems_b = [e for e in dist_b if spec.is_base_element(e)]
    if not elems_a or not elems_b:
        return 0
    if set(elems_a) == set(elems_b):
        return 0
    return max(spec.axis_distance(ea, eb) for ea in elems_a for eb in elems_b)


def _format_elements_vi(dist: dict[str, float], spec: TrueMagicSpec) -> str:
    if not dist:
        return "Thuần (chưa nhuộm)"
    parts = []
    for eid, share in sorted(dist.items()):
        elem = spec.get_element(eid)
        name = elem["name_vi"] if elem else eid
        if len(dist) == 1:
            parts.append(name)
        else:
            parts.append(f"{name} {share * 100:.0f}%")
    return " + ".join(parts)


def _detect_parallel_combos(
    nodes_by_ring: dict[int, list[RingNode]],
    node_elements: dict[str, dict[str, float]],
    scope_prefix: str,
    spec: TrueMagicSpec,
) -> list[ComboEffect]:
    combos: list[ComboEffect] = []
    for ring_idx, r_nodes in sorted(nodes_by_ring.items()):
        atom_to_node = {n.atom_id: n for n in r_nodes}
        atom_set = set(atom_to_node.keys())
        for pair, (cid, cname, cdesc) in PARALLEL_IMPACT_COMBOS.items():
            if pair.issubset(atom_set):
                pair_nodes = [atom_to_node[aid] for aid in sorted(pair)]
                merged = _merge_element_dists([node_elements.get(n.id, {}) for n in pair_nodes])
                elem_ids = sorted(merged.keys())
                elem_label = _format_elements_vi(merged, spec) if merged else ""
                full_name = f"{cname} ({elem_label})" if elem_label else cname
                combos.append(
                    ComboEffect(
                        id=cid,
                        name_vi=full_name,
                        category="parallel_impact",
                        location=f"{scope_prefix}Vòng {ring_idx}",
                        atoms=sorted(pair),
                        elements=elem_ids,
                        description_vi=cdesc,
                    )
                )
    return combos


def _detect_environmental_extremes(
    nodes: list[RingNode],
    scope_label: str,
) -> list[ComboEffect]:
    combos: list[ComboEffect] = []
    by_atom: dict[str, list[RingNode]] = defaultdict(list)
    for n in nodes:
        by_atom[n.atom_id].append(n)

    if "Field" in by_atom and "Extract" in by_atom:
        for ext_node in by_atom["Extract"]:
            target = str(
                ext_node.params.get("element")
                or ext_node.params.get("target")
                or ""
            ).lower()
            has_impulse = "Impulse" in by_atom
            has_shell = "Shell" in by_atom

            if target in ("elem_air", "air", "khí"):
                atoms_used = ["Field", "Extract"]
                if has_impulse:
                    atoms_used.append("Impulse")
                if has_shell:
                    atoms_used.append("Shell")
                if has_impulse and has_shell:
                    desc = (
                        "Rút cạn Khí + đẩy ra biên + giữ Vỏ biên tạo Vùng Chân Không; "
                        "khi thả Vỏ sẽ gây Sập Áp Suất (Implosion) hút nổ vào tâm."
                    )
                    name_vi = "Vùng Chân Không (Sập Áp Suất)"
                else:
                    desc = "Rút cạn Khí trong Vùng tạo Vùng Chân Không (tắt lửa, mất âm thanh)."
                    name_vi = "Vùng Chân Không"
                combos.append(
                    ComboEffect(
                        id="vacuum_zone",
                        name_vi=name_vi,
                        category="environmental_extreme",
                        location=scope_label,
                        atoms=atoms_used,
                        elements=["elem_air"],
                        description_vi=desc,
                    )
                )
            elif target in ("heat", "nhiệt", "elem_fire", "fire"):
                combos.append(
                    ComboEffect(
                        id="absolute_freeze",
                        name_vi="Đóng Băng Tuyệt Đối",
                        category="environmental_extreme",
                        location=scope_label,
                        atoms=["Field", "Extract"],
                        elements=["elem_fire"],
                        description_vi="Rút cạn Nhiệt khỏi Vùng gây đóng băng tức thì.",
                    )
                )
            elif target in ("moisture", "ẩm", "elem_water", "water"):
                combos.append(
                    ComboEffect(
                        id="absolute_drought",
                        name_vi="Khô Hạn Tuyệt Đối",
                        category="environmental_extreme",
                        location=scope_label,
                        atoms=["Field", "Extract"],
                        elements=["elem_water"],
                        description_vi="Rút cạn độ Ẩm khỏi Vùng gây khô cạn tức thì.",
                    )
                )
            elif target in ("elem_earth", "earth", "thổ"):
                combos.append(
                    ComboEffect(
                        id="ground_collapse",
                        name_vi="Sụp Lún Địa Hình",
                        category="environmental_extreme",
                        location=scope_label,
                        atoms=["Field", "Extract"],
                        elements=["elem_earth"],
                        description_vi="Rút cạn Thổ làm sụp lún nền đất trong Vùng.",
                    )
                )
    return combos


def _simulate_graph_flow(
    nodes: list[RingNode],
    edges: list[Edge],
    spec: TrueMagicSpec,
    *,
    initial_element_dist: dict[str, float] | None = None,
    allow_input_port: bool = False,
) -> tuple[
    dict[str, dict[str, float]],
    list[int],
    list[tuple[float, int]],
    int,
]:
    """Mô phỏng lan truyền Tứ Tính, đếm chuỗi Focus, chuyển hóa trục và Bơm Mana Phụ."""
    node_map = {n.id: n for n in nodes}
    in_energy_parents: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e.data_type == "Energy" and e.to_node in node_map:
            in_energy_parents[e.to_node].append(e.from_node)

    ordered_nodes = sorted(nodes, key=lambda n: (n.ring, n.id))
    node_elements: dict[str, dict[str, float]] = {}
    focus_depth: dict[str, int] = {}
    axis_transitions: list[int] = []
    boosts: list[tuple[float, int]] = []

    port_dist = dict(initial_element_dist or {})

    for node in ordered_nodes:
        parents = in_energy_parents.get(node.id, [])
        parent_dists: list[dict[str, float]] = []
        parent_focus_depths: list[int] = []
        for pid in parents:
            if allow_input_port and pid == INPUT_PORT_NODE_ID:
                parent_dists.append(port_dist)
                parent_focus_depths.append(0)
            elif pid in node_elements:
                parent_dists.append(node_elements[pid])
                parent_focus_depths.append(focus_depth.get(pid, 0))

        # Nếu là Vòng Con và nút không có cạnh nối tường minh nhưng nằm ở Vành 2+, kế thừa Cổng Nhận
        if allow_input_port and not parent_dists and port_dist:
            parent_dists.append(port_dist)

        in_dist = _merge_element_dists(parent_dists)
        base_f = max(parent_focus_depths, default=0)
        focus_depth[node.id] = base_f + (1 if node.atom_id == "Focus" else 0)

        if node.atom_id == "src_main":
            node_elements[node.id] = {}
        elif node.atom_id == "Infuse":
            target_elem = str(node.params.get("element", "elem_fire"))
            if not spec.is_base_element(target_elem):
                target_elem = "elem_fire"
            if in_dist:
                d = _dist_axis_distance(in_dist, {target_elem: 1.0}, spec)
                if d > 0:
                    axis_transitions.append(d)
            node_elements[node.id] = {target_elem: 1.0}
        elif node.atom_id == "InvertQuality":
            axis = str(node.params.get("axis", "texture"))
            if in_dist:
                inverted: dict[str, float] = defaultdict(float)
                for eid, share in in_dist.items():
                    if spec.is_base_element(eid):
                        new_eid = spec.invert_quality(eid, axis)
                        inverted[new_eid] += share
                    else:
                        inverted[eid] += share
                axis_transitions.append(1)
                node_elements[node.id] = dict(inverted)
            else:
                node_elements[node.id] = {}
        elif node.atom_id == "Blend":
            non_empty_inputs = [d for d in parent_dists if d]
            if len(non_empty_inputs) >= 2:
                d = _dist_axis_distance(non_empty_inputs[0], non_empty_inputs[1], spec)
                if d > 0:
                    axis_transitions.append(d)
            node_elements[node.id] = in_dist
        elif node.atom_id == "src_boost":
            m_b = float(node.params.get("mana_boost", node.params.get("mana", 0.0)))
            boost_elem = node.params.get("element")
            if boost_elem is not None and spec.is_base_element(str(boost_elem)):
                b_elem = str(boost_elem)
                d = _dist_axis_distance(in_dist, {b_elem: 1.0}, spec)
                boosts.append((m_b, d))
                node_elements[node.id] = {b_elem: 1.0}
            else:
                boosts.append((m_b, 0))
                node_elements[node.id] = in_dist
        else:
            node_elements[node.id] = in_dist

    # Nếu không có cạnh Energy nào nối tới các nút Focus (VD vòng rời rạc), đếm theo vành khác nhau
    max_focus_chain = max(focus_depth.values(), default=0)
    if not edges:
        focus_rings = {n.ring for n in nodes if n.atom_id == "Focus"}
        max_focus_chain = max(max_focus_chain, len(focus_rings))

    return node_elements, axis_transitions, boosts, max_focus_chain


def _compute_final_element_shares(
    nodes: list[RingNode],
    edges: list[Edge],
    node_elements: dict[str, dict[str, float]],
    spec: TrueMagicSpec,
) -> dict[str, float]:
    out_energy_nodes = {e.from_node for e in edges if e.data_type == "Energy"}
    sinks = [
        n
        for n in nodes
        if n.id not in out_energy_nodes and node_elements.get(n.id)
    ]
    if sinks:
        max_sink_ring = max(n.ring for n in sinks)
        top_sinks = [n for n in sinks if n.ring == max_sink_ring]
        return _merge_element_dists([node_elements[n.id] for n in top_sinks])

    colored = [n for n in nodes if node_elements.get(n.id)]
    if not colored:
        return {}
    max_ring = max(n.ring for n in colored)
    return _merge_element_dists([node_elements[n.id] for n in colored if n.ring == max_ring])


def compile_and_simulate(
    circle: CircleGraph,
    host: ExecutionHost | None = None,
    spec: TrueMagicSpec | None = None,
) -> SimulationResult:
    """Biên dịch (kiểm tra tĩnh 3 tầng) và mô phỏng đầy đủ 1 vòng phép TrueMagic v0.1."""
    spec = spec or load_spec()
    eff_host = host or circle.host
    validation = validate_circle(circle, host=eff_host, spec=spec)

    if not validation.is_valid:
        trace_err = [
            f"[BIÊN DỊCH THẤT BẠI] Phép '{circle.name_vi}' có {len(validation.errors)} lỗi:"
        ]
        for idx, err in enumerate(validation.errors, start=1):
            loc_str = f" ({err.location})" if err.location else ""
            trace_err.append(f"  {idx}. [{err.code}/{err.subcode}]{loc_str}: {err.message_vi}")
        return SimulationResult(
            success=False,
            validation=validation,
            spell_id=circle.id,
            spell_name_vi=circle.name_vi,
            trace_vi=trace_err,
        )

    formulas = spec.formulas
    cap_cfg = formulas["capacity_hosts_and_sync"]
    host_cfg = cap_cfg["hosts"][eff_host.host_id]
    sync_cfg = cap_cfg["sync_casters"][str(eff_host.sync_casters)]
    caster_cfg = cap_cfg["caster_tiers"][eff_host.caster_tier]

    axis_load_mult = 1.0 - float(host_cfg["axis_load_discount"])
    axis_loss_mult = 1.0 - float(host_cfg["axis_loss_discount"])
    parallel_overhead = float(formulas["cast_time"]["parallel_node_overhead_sec"])
    axis_cfg = formulas["axis_transition"]["by_distance"]
    boost_cfg = formulas["src_boost_penalty"]
    focus_cfg = formulas["focus_stacking"]
    sc_cfg = formulas["subcircle_nesting"]

    trace_vi: list[str] = [
        f"[KHỞI TẠO] Biên dịch phép '{circle.name_vi}' "
        f"(Môi trường: {host_cfg['name_vi']}, {caster_cfg['name_vi']}, {sync_cfg['name_vi']})."
    ]

    # 1. Mô phỏng luồng trên Vòng Cha
    parent_node_elements, parent_axis_trans, parent_boosts, parent_focus = _simulate_graph_flow(
        circle.nodes, circle.edges, spec
    )

    nodes_by_ring: dict[int, list[RingNode]] = defaultdict(list)
    for n in circle.nodes:
        nodes_by_ring[n.ring].append(n)
    max_ring = max(nodes_by_ring.keys())

    # 2. Tải khung vòng, tải nguyên tử, thời gian niệm & Ổn Định trên Vòng Cha
    g_rings = sum(spec.ring_frame_loads[r] for r in range(1, max_ring + 1))
    g_atoms = 0.0
    stabilize_count = 0
    cast_time_sec = 0.0

    for ring_idx in range(1, max_ring + 1):
        r_nodes = nodes_by_ring.get(ring_idx, [])
        if not r_nodes:
            trace_vi.append(f"[Vòng {ring_idx}] Vành trung chuyển (trống).")
            continue
        r_times = []
        node_labels = []
        for n in r_nodes:
            atom = spec.atoms[n.atom_id]
            g_atoms += float(atom["base_load_g"])
            r_times.append(float(atom["cast_time_sec"]))
            if n.atom_id == "Stabilize":
                stabilize_count += 1
            elem_desc = _format_elements_vi(parent_node_elements.get(n.id, {}), spec)
            if n.atom_id in ("Infuse", "InvertQuality", "Blend", "src_boost"):
                node_labels.append(f"{atom['name_vi']} [{elem_desc}]")
            elif n.atom_id == "Invoke":
                sc_id = str(n.params.get("subcircle_id", ""))
                sc_name = circle.subcircles[sc_id].name_vi if sc_id in circle.subcircles else sc_id
                node_labels.append(f"Gọi Vòng Con ({sc_name})")
            else:
                node_labels.append(atom["name_vi"])

        ring_time = max(r_times) + parallel_overhead * max(0, len(r_nodes) - 1)
        cast_time_sec += ring_time
        trace_vi.append(
            f"[Vòng {ring_idx}] Chạy song song: {', '.join(node_labels)} "
            f"(thời gian vành: {ring_time:.2f}s)."
        )

    # 3. Đệ quy đánh giá các Vòng Con được gọi từ nút Invoke
    g_subcircle = 0.0
    g_boost_subcircles = 0.0
    mana_boost_subcircles = 0.0
    retention = 1.0
    combo_effects: list[ComboEffect] = []

    def evaluate_subcircle_call(
        sc_id: str,
        depth: int,
        in_dist: dict[str, float],
    ) -> None:
        nonlocal g_subcircle, g_boost_subcircles, mana_boost_subcircles, cast_time_sec, retention
        sc = circle.subcircles[sc_id]
        depth_cfg = sc_cfg["by_depth"][str(depth)]
        inner_count = sc.effective_inner_rings_count()

        sc_elements, sc_axis_trans, sc_boosts, sc_focus = _simulate_graph_flow(
            sc.nodes,
            sc.edges,
            spec,
            initial_element_dist=in_dist,
            allow_input_port=True,
        )

        g_inner = sum(sc_cfg["inner_ring_frame_loads"][:inner_count])
        sc_by_ring: dict[int, list[RingNode]] = defaultdict(list)
        for n in sc.nodes:
            sc_by_ring[n.ring].append(n)

        for r_idx in range(1, inner_count + 1):
            r_nodes = sc_by_ring.get(r_idx, [])
            if not r_nodes:
                continue
            r_times = []
            for n in r_nodes:
                atom = spec.atoms[n.atom_id]
                g_inner += float(atom["base_load_g"])
                r_times.append(float(atom["cast_time_sec"]))
            cast_time_sec += max(r_times) + parallel_overhead * max(0, len(r_nodes) - 1)

        for d in sc_axis_trans:
            d_cfg = axis_cfg[str(d)]
            g_inner += float(d_cfg["extra_load_g"]) * axis_load_mult
            retention *= 1.0 - (float(d_cfg["energy_loss_rate"]) * axis_loss_mult)

        if sc_focus >= 1:
            g_inner += float(focus_cfg["load_base"]) * (
                (float(focus_cfg["load_exp_base"]) ** (sc_focus - 1)) - 1.0
            )

        for m_b, d in sc_boosts:
            mana_boost_subcircles += m_b
            d_b = boost_cfg["by_axis_distance"][str(d)]
            pressure_pen = float(boost_cfg["pressure_coeff"]) * (
                (m_b / circle.mana_main) ** float(boost_cfg["pressure_ratio_exponent"])
            )
            axis_pen = float(d_b["extra_load_g"]) * axis_load_mult
            # Phạt src_boost trong Vòng Con nhân đôi độc lập (x2.0), không bị giảm bởi inner_load_multiplier
            g_boost_subcircles += float(boost_cfg["subcircle_penalty_multiplier"]) * (
                pressure_pen + axis_pen
            )
            retention *= 1.0 - (float(d_b["energy_loss_rate"]) * axis_loss_mult)

        g_sub_here = float(depth_cfg["coordination_fee_g"]) + g_inner * float(
            depth_cfg["inner_load_multiplier"]
        )
        g_subcircle += g_sub_here
        cast_time_sec += float(depth_cfg["cast_time_overhead_sec"])

        trace_vi.append(
            f"  ↳ [Vòng Con '{sc.name_vi}' | Độ sâu {depth}] {inner_count} vành nội bộ, "
            f"tải truyền về Vòng Cha: +{g_sub_here:.2f} G."
        )

        # Phát hiện hiệu ứng ghép & cực đoan môi trường trong Vòng Con
        combo_effects.extend(
            _detect_parallel_combos(
                sc_by_ring, sc_elements, f"Vòng Con '{sc.name_vi}' / ", spec
            )
        )
        combo_effects.extend(
            _detect_environmental_extremes(sc.nodes, f"Vòng Con '{sc.name_vi}'")
        )

        # Gọi tiếp Vòng Cháu nếu có nút Invoke bên trong Vòng Con
        for n in sc.nodes:
            if n.atom_id == "Invoke":
                child_id = str(n.params["subcircle_id"])
                evaluate_subcircle_call(child_id, depth + 1, sc_elements.get(n.id, {}))

    for ring_idx in range(1, max_ring + 1):
        for n in nodes_by_ring.get(ring_idx, []):
            if n.atom_id == "Invoke":
                sc_id = str(n.params["subcircle_id"])
                evaluate_subcircle_call(sc_id, 1, parent_node_elements.get(n.id, {}))

    # 4. Ngân sách năng lượng & áp suất Mana (ĐL1 & ĐL2)
    mana_boost_parent = sum(m for m, _ in parent_boosts)
    mana_boost_total = mana_boost_parent + mana_boost_subcircles
    mana_total = circle.mana_main + mana_boost_total

    mp_cfg = formulas["mana_pressure"]
    g_mana_pressure = (mana_total / float(mp_cfg["reference_mana"])) ** float(mp_cfg["exponent"])

    # 5. Tải & hao hụt chuyển hóa trục trên Vòng Cha
    g_axis = 0.0
    for d in parent_axis_trans:
        d_cfg = axis_cfg[str(d)]
        g_axis += float(d_cfg["extra_load_g"]) * axis_load_mult
        retention *= 1.0 - (float(d_cfg["energy_loss_rate"]) * axis_loss_mult)
    if parent_axis_trans:
        trace_vi.append(
            f"[Tứ Tính] Ghi nhận {len(parent_axis_trans)} lần chuyển hóa trục "
            f"(d={parent_axis_trans}), tải trục: +{g_axis:.2f} G."
        )

    # 6. Phạt Bơm Mana Phụ trên Vòng Cha + Vòng Con
    g_boost = g_boost_subcircles
    for m_b, d in parent_boosts:
        d_b = boost_cfg["by_axis_distance"][str(d)]
        pressure_pen = float(boost_cfg["pressure_coeff"]) * (
            (m_b / circle.mana_main) ** float(boost_cfg["pressure_ratio_exponent"])
        )
        axis_pen = float(d_b["extra_load_g"]) * axis_load_mult
        g_boost += pressure_pen + axis_pen
        retention *= 1.0 - (float(d_b["energy_loss_rate"]) * axis_loss_mult)
    if mana_boost_total > 0:
        trace_vi.append(
            f"[Bơm Mana Phụ] Bơm thêm {mana_boost_total:.1f} mana (tổng {mana_total:.1f}), "
            f"phạt tải: +{g_boost:.2f} G."
        )

    # 7. Chồng tầng Nén (Focus) + clamp armor_penetration
    n_focus = parent_focus
    if n_focus >= 1:
        g_focus_stack = float(focus_cfg["load_base"]) * (
            (float(focus_cfg["load_exp_base"]) ** (n_focus - 1)) - 1.0
        )
        density_mult = (
            1.0
            + float(focus_cfg["density_linear"]) * n_focus
            + float(focus_cfg["density_quadratic"]) * n_focus * (n_focus - 1)
        )
        ap_table = focus_cfg["armor_penetration_by_stacks"]
        max_ap = float(focus_cfg["max_armor_penetration"])
        armor_penetration = min(float(ap_table.get(str(n_focus), max_ap)), max_ap)
        trace_vi.append(
            f"[Nén Cực Áp] {n_focus} tầng Nén -> Mật độ x{density_mult:.2f}, "
            f"Xuyên giáp {armor_penetration * 100:.0f}%, tải cộng thêm: +{g_focus_stack:.2f} G."
        )
    else:
        g_focus_stack = 0.0
        density_mult = 1.0
        armor_penetration = 0.0

    # 8. Tổng tải G, Sức chứa Cp & Thang bất ổn U = G / Cp
    total_load_g = (
        g_rings + g_atoms + g_mana_pressure + g_axis + g_boost + g_focus_stack + g_subcircle
    )

    stab_cfg = formulas["stabilize_capacity"]
    stab_ratio_sum = sum(float(stab_cfg["diminishing_decay"]) ** i for i in range(stabilize_count))
    base_cp = (
        eff_host.custom_cp_base
        if eff_host.custom_cp_base is not None
        else float(caster_cfg["cp_base"])
    )
    host_mult = (
        eff_host.custom_cp_multiplier
        if eff_host.custom_cp_multiplier is not None
        else float(host_cfg["cp_multiplier"])
    )
    sync_mult = float(sync_cfg["cp_multiplier"])
    cp_after_stab = base_cp * (1.0 + float(stab_cfg["first_bonus_ratio"]) * stab_ratio_sum)
    capacity_cp = cp_after_stab * host_mult * sync_mult

    load_ratio_u = total_load_g / capacity_cp
    tier = spec.classify_instability(load_ratio_u)

    if tier["id"] == "shattered":
        effective_energy = 0.0
    else:
        effective_energy = mana_total * retention * (1.0 - float(tier["extra_energy_leak"]))
    effective_energy = max(0.0, min(mana_total, effective_energy))
    loss_rate = 1.0 - (effective_energy / mana_total) if mana_total > 0 else 0.0
    loss_rate = max(0.0, min(1.0, loss_rate))

    # 9. Kiểm tra chuyển pha Tinh Chất (Aether)
    element_shares = _compute_final_element_shares(
        circle.nodes, circle.edges, parent_node_elements, spec
    )
    aether_cond = spec.transcendent_phase["activation_conditions"]
    valid_elems = {
        e: share
        for e, share in element_shares.items()
        if e in BASE_ELEMENT_IDS and share > 0
    }
    aether_activated = (
        len(valid_elems) == int(aether_cond["required_distinct_elements"])
        and all(
            share >= float(aether_cond["min_share_per_element"]) - 1e-9
            for share in valid_elems.values()
        )
        and n_focus >= int(aether_cond["min_focus_stacks"])
        and load_ratio_u <= float(aether_cond["max_load_ratio_u"])
    )

    if aether_activated:
        trace_vi.append(
            f"[CHUYỂN PHA TINH CHẤT ({AETHER_ID.upper()})] Hội tụ đủ 4 nguyên tố Tứ Đại + "
            f"{n_focus} tầng Nén (U={load_ratio_u:.3f} <= {aether_cond['max_load_ratio_u']}) -> "
            f"Kích hoạt Tinh Chất Aether (x{spec.transcendent_phase['effects']['damage_multiplier']:.2f} sát thương, "
            f"bỏ qua kháng nguyên tố & giáp thường)!"
        )

    # 10. Hiệu ứng ghép đồng thời & cực đoan môi trường trên Vòng Cha
    parent_combos = _detect_parallel_combos(nodes_by_ring, parent_node_elements, "", spec)
    parent_extremes = _detect_environmental_extremes(circle.nodes, "Vòng Cha")
    all_combos = parent_combos + parent_extremes + combo_effects

    for cb in all_combos:
        trace_vi.append(f"[HIỆU ỨNG GHÉP] {cb.name_vi} tại {cb.location} — {cb.description_vi}")

    trace_vi.append(
        f"[KẾT QUẢ] Tải G={total_load_g:.2f} / Cp={capacity_cp:.2f} -> U={load_ratio_u:.3f} "
        f"({tier['name_vi']}) | Năng lượng hiệu dụng: {effective_energy:.1f}/{mana_total:.1f} "
        f"(hao hụt {loss_rate * 100:.1f}%) | Thời gian niệm: {cast_time_sec:.2f}s."
    )

    return SimulationResult(
        success=True,
        validation=validation,
        spell_id=circle.id,
        spell_name_vi=circle.name_vi,
        rings_count=max_ring,
        mana_main=round(circle.mana_main, 2),
        mana_boost_total=round(mana_boost_total, 2),
        mana_total=round(mana_total, 2),
        loss_rate=round(loss_rate, 4),
        effective_energy=round(effective_energy, 2),
        total_load_g=round(total_load_g, 2),
        capacity_cp=round(capacity_cp, 2),
        load_ratio_u=round(load_ratio_u, 3),
        instability_id=str(tier["id"]),
        instability_state=str(tier["name_vi"]),
        cast_time_sec=round(cast_time_sec, 2),
        focus_stacks=n_focus,
        density_mult=round(density_mult, 2),
        armor_penetration=round(armor_penetration, 2),
        element_shares={k: round(v, 4) for k, v in sorted(element_shares.items())},
        aether_activated=aether_activated,
        breakdown_g={
            "rings": round(g_rings, 2),
            "atoms": round(g_atoms, 2),
            "mana_pressure": round(g_mana_pressure, 2),
            "axis": round(g_axis, 2),
            "boost": round(g_boost, 2),
            "focus_stack": round(g_focus_stack, 2),
            "subcircle": round(g_subcircle, 2),
        },
        combo_effects=all_combos,
        trace_vi=trace_vi,
    )
