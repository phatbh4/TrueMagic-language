"""TrueMagic v0.2 — Trình kiểm tra tĩnh 3 tầng + cảnh báo DEAD_CODE + phần cứng Giả Kim & Cổng Tháp Dọc."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Any

from .model import CircleGraph, Edge, ExecutionHost, RingNode, SubCircleDef
from .spec import VALID_INVERT_AXES, TrueMagicSpec, load_spec

SYNTAX_ERROR = "SYNTAX_ERROR"
TYPE_COMPATIBILITY_ERROR = "TYPE_COMPATIBILITY_ERROR"
RESOURCE_LIMIT_ERROR = "RESOURCE_LIMIT_ERROR"
DEAD_CODE = "DEAD_CODE"

INPUT_PORT_NODE_ID = "__input__"


@dataclass
class Diagnostic:
    """Một lỗi hoặc cảnh báo có cấu trúc tiếng Việt từ trình kiểm tra tĩnh."""

    code: str
    severity: str  # "error" | "warning"
    subcode: str
    message_vi: str
    location: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "severity": self.severity,
            "subcode": self.subcode,
            "message_vi": self.message_vi,
            "location": self.location,
        }


@dataclass
class ValidationResult:
    """Kết quả kiểm tra tĩnh 3 tầng của một đồ thị vòng phép."""

    errors: list[Diagnostic] = field(default_factory=list)
    warnings: list[Diagnostic] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    def add_error(self, code: str, subcode: str, message_vi: str, location: str = "") -> None:
        self.errors.append(
            Diagnostic(
                code=code,
                severity="error",
                subcode=subcode,
                message_vi=message_vi,
                location=location,
            )
        )

    def add_warning(self, code: str, subcode: str, message_vi: str, location: str = "") -> None:
        self.warnings.append(
            Diagnostic(
                code=code,
                severity="warning",
                subcode=subcode,
                message_vi=message_vi,
                location=location,
            )
        )

    def has_error_code(self, code: str) -> bool:
        return any(e.code == code for e in self.errors)

    def has_subcode(self, subcode: str) -> bool:
        return any(d.subcode == subcode for d in self.errors + self.warnings)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "errors": [e.to_dict() for e in self.errors],
            "warnings": [w.to_dict() for w in self.warnings],
        }


def _check_node_params(
    node: RingNode,
    location: str,
    spec: TrueMagicSpec,
    result: ValidationResult,
    subcircles: dict[str, SubCircleDef],
) -> None:
    if node.atom_id == "Infuse":
        elem = node.params.get("element")
        if elem is not None and not spec.is_base_element(str(elem)):
            result.add_error(
                SYNTAX_ERROR,
                "INVALID_INFUSE_ELEMENT",
                f"Nút Nhuộm Hệ '{node.id}' chọn nguyên tố không hợp lệ '{elem}'. "
                f"Chỉ được chọn 4 nguyên tố Tứ Đại (không được chọn Tinh Chất 'aether').",
                location=location,
            )
    elif node.atom_id == "InvertQuality":
        axis = node.params.get("axis")
        if axis is not None and str(axis) not in VALID_INVERT_AXES:
            result.add_error(
                SYNTAX_ERROR,
                "INVALID_INVERT_AXIS",
                f"Nút Đảo Tính Chất '{node.id}' có trục '{axis}' không hợp lệ "
                f"(chỉ chấp nhận 'heat' hoặc 'texture').",
                location=location,
            )
    elif node.atom_id == "src_boost":
        raw_mana = node.params.get("mana_boost", node.params.get("mana"))
        if raw_mana is None:
            result.add_error(
                RESOURCE_LIMIT_ERROR,
                "INVALID_MANA_BOOST",
                f"Nút Bơm Mana Phụ '{node.id}' thiếu tham số năng lượng 'mana_boost'.",
                location=location,
            )
        else:
            try:
                val = float(raw_mana)
            except (TypeError, ValueError):
                val = -1.0
            if val <= 0:
                result.add_error(
                    RESOURCE_LIMIT_ERROR,
                    "INVALID_MANA_BOOST",
                    f"Nút Bơm Mana Phụ '{node.id}' phải có mana_boost > 0 (nhận {raw_mana}).",
                    location=location,
                )
        elem = node.params.get("element")
        if elem is not None and not spec.is_base_element(str(elem)):
            result.add_error(
                SYNTAX_ERROR,
                "INVALID_BOOST_ELEMENT",
                f"Nút Bơm Mana Phụ '{node.id}' có nguyên tố không hợp lệ '{elem}'.",
                location=location,
            )
    elif node.atom_id == "Invoke":
        sc_id = node.params.get("subcircle_id")
        if not sc_id or str(sc_id) not in subcircles:
            result.add_error(
                SYNTAX_ERROR,
                "UNKNOWN_SUBCIRCLE",
                f"Nút Gọi Vòng Con '{node.id}' tham chiếu Vòng Con không tồn tại: '{sc_id}'.",
                location=location,
            )


def _check_edges(
    edges: list[Edge],
    node_map: dict[str, RingNode],
    scope_label: str,
    spec: TrueMagicSpec,
    result: ValidationResult,
    *,
    allow_input_port: bool = False,
    input_port_types: list[str] | None = None,
) -> None:
    port_types = set(input_port_types or ["Energy"])
    for edge in edges:
        loc = f"{scope_label}: cạnh {edge.from_node} -> {edge.to_node}"
        if edge.data_type not in spec.data_types:
            result.add_error(
                TYPE_COMPATIBILITY_ERROR,
                "UNKNOWN_DATA_TYPE",
                f"Kiểu dữ liệu '{edge.data_type}' trên cạnh không nằm trong chuẩn TrueMagic "
                f"({', '.join(sorted(spec.data_types))}).",
                location=loc,
            )

        dst = node_map.get(edge.to_node)
        if dst is None:
            result.add_error(
                SYNTAX_ERROR,
                "UNKNOWN_EDGE_NODE",
                f"Nút đích '{edge.to_node}' của cạnh không tồn tại.",
                location=loc,
            )

        if allow_input_port and edge.from_node == INPUT_PORT_NODE_ID:
            if dst is not None and dst.ring <= 1:
                result.add_error(
                    SYNTAX_ERROR,
                    "BACKWARD_EDGE",
                    f"Cạnh từ Cổng Nhận (Vành 1) phải đi tới vành ngoài hơn (nhận Vành {dst.ring}).",
                    location=loc,
                )
            if edge.data_type in spec.data_types and edge.data_type not in port_types:
                result.add_error(
                    TYPE_COMPATIBILITY_ERROR,
                    "TYPE_MISMATCH",
                    f"Cổng Nhận của {scope_label} không cung cấp kiểu '{edge.data_type}' "
                    f"(chỉ có {sorted(port_types)}).",
                    location=loc,
                )
            if dst is not None:
                dst_atom = spec.get_atom(dst.atom_id)
                if dst_atom is not None and edge.data_type in spec.data_types:
                    if edge.data_type not in dst_atom["in_types"]:
                        result.add_error(
                            TYPE_COMPATIBILITY_ERROR,
                            "TYPE_MISMATCH",
                            f"Nút đích '{dst.id}' ({dst_atom['name_vi']}) không nhận kiểu "
                            f"'{edge.data_type}' (chỉ nhận {dst_atom['in_types']}).",
                            location=loc,
                        )
            continue

        src = node_map.get(edge.from_node)
        if src is None:
            result.add_error(
                SYNTAX_ERROR,
                "UNKNOWN_EDGE_NODE",
                f"Nút nguồn '{edge.from_node}' của cạnh không tồn tại.",
                location=loc,
            )
            continue
        if dst is None:
            continue

        # Chiều chảy bắt buộc từ trong ra ngoài (from_ring < to_ring)
        if src.ring >= dst.ring:
            result.add_error(
                SYNTAX_ERROR,
                "BACKWARD_EDGE",
                f"Cạnh phải đi từ vành trong ra vành ngoài (from_ring={src.ring} < to_ring={dst.ring}).",
                location=loc,
            )

        # Kiểm tra khớp kiểu dữ liệu giữa out_types(src) và in_types(dst)
        src_atom = spec.get_atom(src.atom_id)
        dst_atom = spec.get_atom(dst.atom_id)
        if src_atom is not None and edge.data_type in spec.data_types:
            if edge.data_type not in src_atom["out_types"]:
                result.add_error(
                    TYPE_COMPATIBILITY_ERROR,
                    "TYPE_MISMATCH",
                    f"Nút nguồn '{src.id}' ({src_atom['name_vi']}) không xuất kiểu "
                    f"'{edge.data_type}' (chỉ xuất {src_atom['out_types']}).",
                    location=loc,
                )
        if dst_atom is not None and edge.data_type in spec.data_types:
            if edge.data_type not in dst_atom["in_types"]:
                result.add_error(
                    TYPE_COMPATIBILITY_ERROR,
                    "TYPE_MISMATCH",
                    f"Nút đích '{dst.id}' ({dst_atom['name_vi']}) không nhận kiểu "
                    f"'{edge.data_type}' (chỉ nhận {dst_atom['in_types']}).",
                    location=loc,
                )


def _validate_host_and_capacity(
    circle: CircleGraph,
    host: ExecutionHost,
    stabilize_count: int,
    spec: TrueMagicSpec,
    result: ValidationResult,
) -> None:
    cap_cfg = spec.formulas["capacity_hosts_and_sync"]
    hosts_map = cap_cfg["hosts"]
    tiers_map = cap_cfg["caster_tiers"]
    sync_map = cap_cfg["sync_casters"]

    if host.host_id not in hosts_map:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "INVALID_HOST",
            f"Môi trường thi triển '{host.host_id}' không tồn tại trong đặc tả.",
            location="ExecutionHost",
        )
        return
    if host.caster_tier not in tiers_map:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "INVALID_CASTER_TIER",
            f"Cấp pháp sư '{host.caster_tier}' không tồn tại trong đặc tả.",
            location="ExecutionHost",
        )
        return
    if str(host.sync_casters) not in sync_map:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "INVALID_SYNC_CASTERS",
            f"Số pháp sư Đồng Niệm '{host.sync_casters}' không hợp lệ (chỉ hỗ trợ 1, 2 hoặc 3).",
            location="ExecutionHost",
        )
        return

    host_cfg = hosts_map[host.host_id]
    if host.custom_cp_base is not None:
        base_cp = host.custom_cp_base
    elif host_cfg.get("fixed_cp") is not None:
        base_cp = float(host_cfg["fixed_cp"])
    else:
        base_cp = float(tiers_map[host.caster_tier]["cp_base"])
    host_mult = (
        host.custom_cp_multiplier
        if host.custom_cp_multiplier is not None
        else float(host_cfg["cp_multiplier"])
    )
    sync_mult = 1.0 if host_cfg.get("is_alchemy") else float(sync_map[str(host.sync_casters)]["cp_multiplier"])
    stab_cfg = spec.formulas["stabilize_capacity"]
    stab_sum = sum(stab_cfg["diminishing_decay"] ** i for i in range(stabilize_count))
    capacity_cp = base_cp * (1.0 + stab_cfg["first_bonus_ratio"] * stab_sum) * host_mult * sync_mult

    if capacity_cp <= 0:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "INVALID_CAPACITY",
            f"Sức chứa tải capacity_cp phải > 0 (tính được {capacity_cp:.2f}).",
            location="ExecutionHost",
        )

    host_max_rings = int(host_cfg.get("max_rings", spec.max_rings))
    if circle.nodes:
        used_max_ring = max(n.ring for n in circle.nodes)
        if used_max_ring > host_max_rings:
            result.add_error(
                RESOURCE_LIMIT_ERROR,
                "HOST_RING_LIMIT_EXCEEDED",
                f"Môi trường '{host_cfg['name_vi']}' chỉ cho phép tối đa {host_max_rings} vòng "
                f"(vòng phép hiện dùng tới Vòng {used_max_ring}).",
                location="ExecutionHost",
            )


def _validate_subcircle_call_graph(
    circle: CircleGraph,
    host: ExecutionHost,
    subcircle_boosts_by_id: dict[str, int],
    spec: TrueMagicSpec,
    result: ValidationResult,
) -> tuple[set[str], int, int]:
    """Kiểm tra đệ quy Vòng Con (A->A, A->B->A), độ sâu lồng tối đa và đếm tổng src_boost theo cây gọi Invoke."""
    sc_calls: dict[str, list[str]] = {}
    for sid, sc in circle.subcircles.items():
        callees: list[str] = []
        for n in sc.nodes:
            if n.atom_id == "Invoke":
                target = n.params.get("subcircle_id")
                if target and str(target) in circle.subcircles:
                    callees.append(str(target))
        sc_calls[sid] = callees

    # 1. Phát hiện chu trình đệ quy trên mọi Vòng Con bằng DFS 3 màu
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {sid: WHITE for sid in circle.subcircles}
    reported_cycles: set[tuple[str, ...]] = set()

    def dfs_cycle(u: str, path: list[str]) -> None:
        color[u] = GRAY
        for v in sc_calls.get(u, []):
            if color[v] == GRAY:
                idx = path.index(v)
                cycle = path[idx:] + [v]
                key = tuple(sorted(set(cycle)))
                if key not in reported_cycles:
                    reported_cycles.add(key)
                    chain_str = " -> ".join(cycle)
                    result.add_error(
                        SYNTAX_ERROR,
                        "SUBCIRCLE_RECURSION",
                        f"Phát hiện đệ quy Vòng Con (cấm gọi vòng tròn): {chain_str}.",
                        location=f"Vòng Con '{u}'",
                    )
            elif color[v] == WHITE:
                dfs_cycle(v, path + [v])
        color[u] = BLACK

    for sid in circle.subcircles:
        if color[sid] == WHITE:
            dfs_cycle(sid, [sid])

    # 2. Tính độ sâu lồng & tổng số src_boost thực tế theo cây gọi Invoke từ Vòng Cha
    max_allowed_depth = spec.max_subcircle_depth(host.host_id, host.sync_casters)
    called_subcircles: set[str] = set()
    max_depth_seen = 0
    invoked_boosts_total = 0

    def walk_call_tree(sc_id: str, depth: int, trail: set[str]) -> None:
        nonlocal max_depth_seen, invoked_boosts_total
        called_subcircles.add(sc_id)
        if depth > max_depth_seen:
            max_depth_seen = depth
        if depth > max_allowed_depth:
            sc_name = circle.subcircles[sc_id].name_vi
            result.add_error(
                RESOURCE_LIMIT_ERROR,
                "SUBCIRCLE_DEPTH_EXCEEDED",
                f"Vòng Con '{sc_name}' đạt độ sâu lồng {depth}, vượt giới hạn tối đa "
                f"{max_allowed_depth} của môi trường hiện tại "
                f"(host={host.host_id}, sync={host.sync_casters}).",
                location=f"Vòng Con '{sc_id}'",
            )
            return
        if sc_id in trail:
            return
        invoked_boosts_total += subcircle_boosts_by_id.get(sc_id, 0)
        next_trail = trail | {sc_id}
        for child_id in sc_calls.get(sc_id, []):
            walk_call_tree(child_id, depth + 1, next_trail)

    for node in circle.nodes:
        if node.atom_id == "Invoke":
            target = node.params.get("subcircle_id")
            if target and str(target) in circle.subcircles:
                walk_call_tree(str(target), 1, set())

    return called_subcircles, max_depth_seen, invoked_boosts_total


def validate_circle(
    circle: CircleGraph,
    host: ExecutionHost | None = None,
    spec: TrueMagicSpec | None = None,
    *,
    allow_bottom_port: bool = False,
) -> ValidationResult:
    """Kiểm tra tĩnh 3 tầng (Cú pháp, Kiểu dữ liệu, Giới hạn tài nguyên) + cảnh báo DEAD_CODE."""
    spec = spec or load_spec()
    eff_host = host or circle.host
    result = ValidationResult()

    # Kiểm tra mana_main > 0 (trừ tầng 2+ dùng BottomPort nhận mana từ tầng dưới)
    if not allow_bottom_port and circle.mana_main <= 0:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "INVALID_MANA_MAIN",
            f"Nguồn Mana Chính (mana_main) phải > 0 (nhận {circle.mana_main}).",
            location="Vòng 1",
        )

    # Tầng 1 & 3 trên Vòng Cha
    node_map: dict[str, RingNode] = {}
    nodes_by_ring: dict[int, list[RingNode]] = defaultdict(list)
    parent_boosts = 0
    stabilize_count = 0

    for node in circle.nodes:
        loc = f"Vòng {node.ring} / nút '{node.id}'"
        if node.id in node_map:
            result.add_error(
                SYNTAX_ERROR,
                "DUPLICATE_NODE_ID",
                f"Trùng mã định danh nút '{node.id}' trên Vòng Cha.",
                location=loc,
            )
        else:
            node_map[node.id] = node

        atom = spec.get_atom(node.atom_id)
        if atom is None:
            result.add_error(
                SYNTAX_ERROR,
                "UNKNOWN_ATOM",
                f"Ký hiệu nguyên tử '{node.atom_id}' không tồn tại trong đặc tả TrueMagic v0.1.",
                location=loc,
            )
            continue

        if node.ring < 1 or node.ring > spec.max_rings:
            result.add_error(
                SYNTAX_ERROR,
                "RING_OUT_OF_RANGE",
                f"Nút '{node.id}' đặt ở Vòng {node.ring} nằm ngoài phạm vi hợp lệ 1..{spec.max_rings}.",
                location=loc,
            )
            continue

        ring1_expected = "BottomPort" if allow_bottom_port else "src_main"
        if node.atom_id == "src_main" and node.ring != 1:
            result.add_error(
                SYNTAX_ERROR,
                "SRC_MAIN_WRONG_RING",
                f"Nguồn Mana Chính 'src_main' chỉ được phép đặt ở Vòng 1 (nhận Vòng {node.ring}).",
                location=loc,
            )
        elif node.atom_id == "BottomPort" and node.ring != 1:
            result.add_error(
                SYNTAX_ERROR,
                "BOTTOM_PORT_WRONG_RING",
                f"Cổng Đáy 'BottomPort' chỉ được phép đặt ở Vòng 1 (nhận Vòng {node.ring}).",
                location=loc,
            )
        elif node.ring == 1 and node.atom_id != ring1_expected:
            result.add_error(
                SYNTAX_ERROR,
                "RING_1_LOCKED",
                f"Vòng 1 bị khóa cứng cho '{ring1_expected}', không thể đặt '{node.atom_id}'.",
                location=loc,
            )

        if node.atom_id == "DefCircle":
            result.add_error(
                SYNTAX_ERROR,
                "DEFCIRCLE_ON_RING",
                "DefCircle dùng để khai báo Vòng Con, không đặt trực tiếp như nút trên vành.",
                location=loc,
            )

        nodes_by_ring[node.ring].append(node)
        if node.atom_id == "src_boost":
            parent_boosts += 1
        elif node.atom_id == "Stabilize":
            stabilize_count += 1

        _check_node_params(node, loc, spec, result, circle.subcircles)

    # Kiểm tra bắt buộc có Vòng 1 với đúng 1 src_main (hoặc BottomPort ở tầng trên)
    ring1_expected = "BottomPort" if allow_bottom_port else "src_main"
    ring1_nodes = nodes_by_ring.get(1, [])
    if not ring1_nodes:
        result.add_error(
            SYNTAX_ERROR,
            "MISSING_RING_1",
            f"Thiếu Vòng 1: mọi vòng phép bắt buộc phải có '{ring1_expected}' tại Vòng 1.",
            location="Vòng 1",
        )
    elif len(ring1_nodes) > 1 or ring1_nodes[0].atom_id != ring1_expected:
        result.add_error(
            SYNTAX_ERROR,
            "RING_1_LOCKED",
            f"Vòng 1 chỉ được chứa duy nhất 1 nút '{ring1_expected}'.",
            location="Vòng 1",
        )

    # Kiểm tra giới hạn ô, chống trùng atom và giới hạn src_boost mỗi vành trên Vòng Cha
    max_boost_per_ring = int(spec.ring_rules["max_src_boost_per_ring"])
    for ring_idx, r_nodes in sorted(nodes_by_ring.items()):
        seen_atoms: set[str] = set()
        used_slots = 0
        boosts_in_ring = 0
        for n in r_nodes:
            atom = spec.get_atom(n.atom_id)
            if atom is None:
                continue
            if n.atom_id in seen_atoms:
                result.add_error(
                    SYNTAX_ERROR,
                    "DUPLICATE_ATOM_IN_RING",
                    f"Không được đặt 2 nút giống hệt nhau ('{n.atom_id}') trên cùng Vòng {ring_idx}.",
                    location=f"Vòng {ring_idx}",
                )
            seen_atoms.add(n.atom_id)
            used_slots += int(atom["slots"])
            if n.atom_id == "src_boost":
                boosts_in_ring += 1

        cap = spec.ring_slots[ring_idx]
        if used_slots > cap:
            result.add_error(
                RESOURCE_LIMIT_ERROR,
                "SLOT_OVERFLOW",
                f"Vòng {ring_idx} dùng {used_slots} ô, vượt quá sức chứa tối đa {cap} ô.",
                location=f"Vòng {ring_idx}",
            )
        if boosts_in_ring > max_boost_per_ring:
            result.add_error(
                RESOURCE_LIMIT_ERROR,
                "SRC_BOOST_RING_LIMIT",
                f"Vòng {ring_idx} có {boosts_in_ring} nút Bơm Mana Phụ (tối đa {max_boost_per_ring}/vành).",
                location=f"Vòng {ring_idx}",
            )

    # Tầng 1 & 2: Kiểm tra cạnh trên Vòng Cha
    _check_edges(circle.edges, node_map, "Vòng Cha", spec, result)

    # Kiểm tra từng Vòng Con
    sc_cfg = spec.formulas["subcircle_nesting"]
    max_inner_rings = int(sc_cfg["max_inner_rings"])
    subcircle_boosts_by_id: dict[str, int] = {}

    for sid, sc in circle.subcircles.items():
        sc_loc = f"Vòng Con '{sc.name_vi}' ({sid})"
        for t in sc.inputs:
            if t not in spec.data_types:
                result.add_error(
                    TYPE_COMPATIBILITY_ERROR,
                    "UNKNOWN_DATA_TYPE",
                    f"Đầu vào Vòng Con '{sc.name_vi}' chứa kiểu dữ liệu không hợp lệ '{t}'.",
                    location=sc_loc,
                )
        for t in sc.outputs:
            if t not in spec.data_types:
                result.add_error(
                    TYPE_COMPATIBILITY_ERROR,
                    "UNKNOWN_DATA_TYPE",
                    f"Đầu ra Vòng Con '{sc.name_vi}' chứa kiểu dữ liệu không hợp lệ '{t}'.",
                    location=sc_loc,
                )

        eff_inner = sc.effective_inner_rings_count()
        if eff_inner < 1 or eff_inner > max_inner_rings:
            result.add_error(
                SYNTAX_ERROR,
                "SUBCIRCLE_INNER_RINGS_EXCEEDED",
                f"Vòng Con '{sc.name_vi}' có {eff_inner} vành nội bộ không hợp lệ "
                f"(chỉ cho phép 1..{max_inner_rings} vành).",
                location=sc_loc,
            )

        sc_node_map: dict[str, RingNode] = {}
        sc_by_ring: dict[int, list[RingNode]] = defaultdict(list)
        sc_boosts = 0

        for n in sc.nodes:
            n_loc = f"{sc_loc} / Vành {n.ring} / nút '{n.id}'"
            if n.id in sc_node_map:
                result.add_error(
                    SYNTAX_ERROR,
                    "DUPLICATE_NODE_ID",
                    f"Trùng mã định danh nút '{n.id}' trong {sc_loc}.",
                    location=n_loc,
                )
            else:
                sc_node_map[n.id] = n

            atom = spec.get_atom(n.atom_id)
            if atom is None:
                result.add_error(
                    SYNTAX_ERROR,
                    "UNKNOWN_ATOM",
                    f"Nguyên tử '{n.atom_id}' không tồn tại trong đặc tả.",
                    location=n_loc,
                )
                continue

            if n.atom_id == "src_main":
                result.add_error(
                    SYNTAX_ERROR,
                    "SUBCIRCLE_HAS_SRC_MAIN",
                    f"Vòng Con '{sc.name_vi}' không được phép chứa 'src_main' (Vành 1 là Cổng Nhận).",
                    location=n_loc,
                )

            if n.atom_id == "DefCircle":
                result.add_error(
                    SYNTAX_ERROR,
                    "DEFCIRCLE_ON_RING",
                    f"DefCircle dùng để khai báo Vòng Con, không được đặt như nút trong Vòng Con '{sc.name_vi}'.",
                    location=n_loc,
                )

            if n.ring < 1 or n.ring > max_inner_rings:
                result.add_error(
                    SYNTAX_ERROR,
                    "SUBCIRCLE_INNER_RINGS_EXCEEDED",
                    f"Nút '{n.id}' trong Vòng Con '{sc.name_vi}' đặt ở Vành {n.ring} "
                    f"(chỉ cho phép 1..{max_inner_rings}).",
                    location=n_loc,
                )
                continue

            if n.ring == 1:
                result.add_error(
                    SYNTAX_ERROR,
                    "SUBCIRCLE_RING_1_RESERVED",
                    f"Vành 1 của Vòng Con '{sc.name_vi}' dành riêng cho Cổng Nhận; "
                    f"nút thao tác '{n.id}' ({n.atom_id}) phải đặt ở Vành 2..{max_inner_rings}.",
                    location=n_loc,
                )
                continue

            sc_by_ring[n.ring].append(n)
            if n.atom_id == "src_boost":
                sc_boosts += 1

            _check_node_params(n, n_loc, spec, result, circle.subcircles)

        for r_idx, r_nodes in sorted(sc_by_ring.items()):
            seen_atoms: set[str] = set()
            boosts_in_r = 0
            for n in r_nodes:
                if n.atom_id in seen_atoms:
                    result.add_error(
                        SYNTAX_ERROR,
                        "DUPLICATE_ATOM_IN_RING",
                        f"Không được đặt 2 nút '{n.atom_id}' giống nhau trên cùng Vành {r_idx} "
                        f"của Vòng Con '{sc.name_vi}'.",
                        location=f"{sc_loc} / Vành {r_idx}",
                    )
                seen_atoms.add(n.atom_id)
                if n.atom_id == "src_boost":
                    boosts_in_r += 1
            if boosts_in_r > max_boost_per_ring:
                result.add_error(
                    RESOURCE_LIMIT_ERROR,
                    "SRC_BOOST_RING_LIMIT",
                    f"Vành {r_idx} của Vòng Con '{sc.name_vi}' có {boosts_in_r} nút src_boost "
                    f"(tối đa {max_boost_per_ring}/vành).",
                    location=f"{sc_loc} / Vành {r_idx}",
                )

        _check_edges(
            sc.edges,
            sc_node_map,
            sc_loc,
            spec,
            result,
            allow_input_port=True,
            input_port_types=sc.inputs,
        )
        subcircle_boosts_by_id[sid] = sc_boosts

    # Kiểm tra đồ thị gọi Vòng Con (đệ quy, độ sâu & tổng src_boost thực tế theo cây gọi Invoke)
    called_subcircles, _, invoked_sub_boosts = _validate_subcircle_call_graph(
        circle, eff_host, subcircle_boosts_by_id, spec, result
    )

    # Kiểm tra tổng số src_boost toàn vòng theo cây gọi thực tế (Vòng Cha + các lần Invoke Vòng Con)
    total_boosts = parent_boosts + invoked_sub_boosts
    max_boosts_total = int(spec.ring_rules["max_src_boost_total"])
    if total_boosts > max_boosts_total:
        result.add_error(
            RESOURCE_LIMIT_ERROR,
            "SRC_BOOST_TOTAL_LIMIT",
            f"Tổng số nút Bơm Mana Phụ thực thi toàn vòng (Vòng Cha + cây gọi Vòng Con = {total_boosts}) "
            f"vượt giới hạn tối đa {max_boosts_total}.",
            location="Toàn vòng",
        )

    # Kiểm tra ExecutionHost & capacity_cp > 0
    _validate_host_and_capacity(circle, eff_host, stabilize_count, spec, result)

    # Cảnh báo DEAD_CODE: nút không tới được, InvertQuality trên dòng thuần & Vòng Con thừa
    if circle.edges and node_map:
        adj: dict[str, list[str]] = defaultdict(list)
        in_energy_parents: dict[str, list[str]] = defaultdict(list)
        for e in circle.edges:
            if e.from_node in node_map and e.to_node in node_map:
                adj[e.from_node].append(e.to_node)
                if e.data_type == "Energy":
                    in_energy_parents[e.to_node].append(e.from_node)
        roots = [
            n.id
            for n in circle.nodes
            if n.atom_id in ("src_main", "BottomPort", "Self") or (
                spec.get_atom(n.atom_id) is not None and len(spec.get_atom(n.atom_id)["in_types"]) == 0
            )
        ]
        visited: set[str] = set()
        q: deque[str] = deque(roots)
        while q:
            cur = q.popleft()
            if cur in visited:
                continue
            visited.add(cur)
            for nxt in adj.get(cur, []):
                if nxt not in visited:
                    q.append(nxt)

        for n in circle.nodes:
            if n.id not in visited:
                result.add_warning(
                    DEAD_CODE,
                    "UNREACHABLE_NODE",
                    f"Nút '{n.id}' ({n.atom_id}) trên Vòng {n.ring} không nhận dòng chảy từ nguồn (mã thừa).",
                    location=f"Vòng {n.ring} / nút '{n.id}'",
                )

        # Kiểm tra InvertQuality chạy trên dòng năng lượng thuần (chưa được Infuse / src_boost nhuộm hệ)
        has_element: dict[str, bool] = {}
        for n in sorted(circle.nodes, key=lambda item: (item.ring, item.id)):
            in_colored = any(has_element.get(pid, False) for pid in in_energy_parents.get(n.id, []))
            if n.atom_id == "Infuse":
                has_element[n.id] = True
            elif n.atom_id == "src_boost" and n.params.get("element") is not None:
                has_element[n.id] = True
            elif n.atom_id == "InvertQuality":
                if not in_colored:
                    result.add_warning(
                        DEAD_CODE,
                        "INVERT_ON_PURE_ENERGY",
                        f"Nút Đảo Tính Chất '{n.id}' trên Vòng {n.ring} chạy trên dòng năng lượng thuần "
                        f"(chưa qua Nhuộm Hệ) nên không tạo hiệu ứng chuyển hóa Tứ Tính.",
                        location=f"Vòng {n.ring} / nút '{n.id}'",
                    )
                has_element[n.id] = in_colored
            else:
                has_element[n.id] = in_colored

    for sid, sc in circle.subcircles.items():
        if sid not in called_subcircles:
            result.add_warning(
                DEAD_CODE,
                "UNUSED_SUBCIRCLE",
                f"Vòng Con '{sc.name_vi}' ({sid}) được định nghĩa nhưng không có nút Invoke nào gọi tới.",
                location=f"Vòng Con '{sid}'",
            )

    return result
