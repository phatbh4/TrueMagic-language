r"""
TrueMagic v0.1 — Script kiểm chứng đặc tả JSON và mô phỏng toán học cân bằng 5 phép mẫu.
Chạy trực tiếp: python d:\Code\arcane-language\truemagic\simulator\experiments\verify_math_v0_1.py
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT_DIR / "specs" / "truemagic_v0.1.json"


@dataclass
class SubCircleSpec:
    name_vi: str
    depth: int
    inner_rings: list[list[str]]  # Vành 1 là Cổng Nhận (rỗng hoặc đánh dấu), Vành 2-3 chứa nguyên tử
    axis_transitions: list[int] = field(default_factory=list)
    boosts: list[tuple[float, int]] = field(default_factory=list)  # (mana_boost, axis_distance)
    focus_stacks: int = 0


@dataclass
class SpellSpec:
    id: str
    name_vi: str
    mana_main: float
    rings: dict[int, list[str]]  # ring_index (1..7) -> danh sách atom_id
    axis_transitions: list[int] = field(default_factory=list)  # khoảng cách trục d in {0, 1, 2}
    boosts: list[tuple[float, int]] = field(default_factory=list)  # (mana_boost, axis_distance)
    focus_stacks: int = 0
    subcircles: list[SubCircleSpec] = field(default_factory=list)
    element_shares: dict[str, float] = field(default_factory=dict)  # tỷ lệ các nguyên tố cuối luồng
    caster_tier: str = "standard"
    host: str = "hand_cast"
    sync_casters: int = 1


def load_and_validate_spec(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        spec = json.load(f)

    # 1. Kiểm tra 7 vòng & sức chứa ô [1, 2, 3, 4, 5, 6, 8]
    rings = spec["rings"]["slots_by_ring"]
    assert len(rings) == 7, "Phải có đúng 7 vòng"
    expected_slots = [1, 2, 3, 4, 5, 6, 8]
    actual_slots = [r["max_slots"] for r in rings]
    assert actual_slots == expected_slots, f"Sai bảng sức chứa ô: {actual_slots}"
    assert rings[0]["locked_atom"] == "src_main", "Vòng 1 phải khóa cứng src_main"

    # 2. Kiểm tra 4 nguyên tố Tứ Đại + Tinh Chất Aether
    base_elems = spec["elements"]["base_elements"]
    assert len(base_elems) == 4, "Phải có đúng 4 nguyên tố Tứ Đại"
    coords = {(e["heat"], e["texture"]) for e in base_elems}
    assert coords == {(1, 1), (1, -1), (-1, -1), (-1, 1)}, f"Tọa độ Tứ Tính không hợp lệ: {coords}"
    aether = spec["elements"]["transcendent_phase"]
    assert aether["id"] == "aether" and aether["selectable_by_infuse"] is False

    # 3. Kiểm tra danh mục nguyên tử
    atoms = spec["atoms"]
    atom_ids = [a["id"] for a in atoms]
    assert len(atom_ids) == len(set(atom_ids)), "Trùng id nguyên tử trong spec"
    required_fields = {"id", "name_vi", "slots", "base_load_g", "cast_time_sec", "in_types", "out_types"}
    for a in atoms:
        missing = required_fields - set(a.keys())
        assert not missing, f"Nguyên tử {a.get('id')} thiếu trường: {missing}"
        assert a["slots"] in (0, 1, 2), f"Nguyên tử {a['id']} có slots không hợp lệ: {a['slots']}"

    return spec


def validate_spell_structure(spell: SpellSpec, spec: dict[str, Any]) -> None:
    if spell.mana_main <= 0:
        raise ValueError(f"[{spell.id}] mana_main phải > 0 (nhận {spell.mana_main})")
    for m_b, _ in spell.boosts:
        if m_b <= 0:
            raise ValueError(f"[{spell.id}] mana Bơm Phụ phải > 0 (nhận {m_b})")

    atom_map = {a["id"]: a for a in spec["atoms"]}
    ring_caps = {r["ring"]: r["max_slots"] for r in spec["rings"]["slots_by_ring"]}
    sc_cfg = spec["formulas"]["subcircle_nesting"]

    assert 1 in spell.rings and spell.rings[1] == ["src_main"], (
        f"[{spell.id}] Vòng 1 bắt buộc chỉ chứa src_main"
    )
    assert max(spell.rings.keys()) <= 7, f"[{spell.id}] Vượt quá 7 vòng"

    parent_boosts = 0
    for ring_idx, atoms in spell.rings.items():
        # Không trùng ký hiệu trên cùng 1 vành
        assert len(atoms) == len(set(atoms)), f"[{spell.id}] Trùng ký hiệu trên Vòng {ring_idx}: {atoms}"
        used_slots = sum(atom_map[a]["slots"] for a in atoms)
        assert used_slots <= ring_caps[ring_idx], (
            f"[{spell.id}] Vòng {ring_idx} vượt quá số ô ({used_slots}/{ring_caps[ring_idx]})"
        )
        boosts_in_ring = sum(1 for a in atoms if a == "src_boost")
        assert boosts_in_ring <= 1, f"[{spell.id}] Quá 1 src_boost trên Vòng {ring_idx}"
        parent_boosts += boosts_in_ring

    if parent_boosts != len(spell.boosts):
        raise ValueError(
            f"[{spell.id}] Số nút src_boost trên Vòng Cha ({parent_boosts}) không khớp danh sách boosts ({len(spell.boosts)})"
        )

    # Kiểm tra ràng buộc Vòng Con (độ sâu theo host/sync và tổng số src_boost toàn vòng)
    allow_depth_3 = spell.host != "hand_cast" or spell.sync_casters >= 2
    max_depth = sc_cfg["max_depth_altar_or_sync_v0_2"] if allow_depth_3 else sc_cfg["max_depth_solo_v0_1"]

    subcircle_boosts_total = 0
    for sc in spell.subcircles:
        if sc.depth < 1 or sc.depth > max_depth:
            raise ValueError(
                f"[{spell.id}] Vòng Con '{sc.name_vi}' có độ sâu depth={sc.depth} vượt giới hạn tối đa {max_depth} "
                f"(host={spell.host}, sync={spell.sync_casters})"
            )
        if len(sc.inner_rings) > sc_cfg["max_inner_rings"]:
            raise ValueError(
                f"[{spell.id}] Vòng Con '{sc.name_vi}' vượt tối đa {sc_cfg['max_inner_rings']} vòng nội bộ"
            )
        sc_boosts_atoms = 0
        for inner_idx, inner_atoms in enumerate(sc.inner_rings, start=1):
            b_in_inner = sum(1 for a in inner_atoms if a == "src_boost")
            if b_in_inner > 1:
                raise ValueError(
                    f"[{spell.id}] Vòng Con '{sc.name_vi}' Vành {inner_idx} có quá 1 src_boost"
                )
            sc_boosts_atoms += b_in_inner
        for m_b, _ in sc.boosts:
            if m_b <= 0:
                raise ValueError(f"[{spell.id}] mana Bơm Phụ trong Vòng Con phải > 0 (nhận {m_b})")
        if sc_boosts_atoms != len(sc.boosts):
            raise ValueError(
                f"[{spell.id}] Vòng Con '{sc.name_vi}' có số nút src_boost ({sc_boosts_atoms}) "
                f"không khớp danh sách boosts ({len(sc.boosts)})"
            )
        subcircle_boosts_total += sc_boosts_atoms

    total_boosts = parent_boosts + subcircle_boosts_total
    max_boosts_total = spec["rings"]["rules"]["max_src_boost_total"]
    if total_boosts > max_boosts_total:
        raise ValueError(
            f"[{spell.id}] Tổng số src_boost toàn vòng (Vòng Cha + Vòng Con = {total_boosts}) "
            f"vượt giới hạn tối đa {max_boosts_total}"
        )


def classify_instability(u: float, spec: dict[str, Any]) -> dict[str, Any]:
    if u < 0:
        raise ValueError(f"Chỉ số bất ổn load_ratio_u không được âm (nhận {u})")
    for tier in spec["formulas"]["instability_scale"]["tiers"]:
        min_u = tier["min_u"]
        max_u = tier["max_u"]
        if max_u is None:
            if u > min_u:
                return tier
        else:
            if tier["max_inclusive"]:
                if min_u <= u <= max_u:
                    return tier
            else:
                if min_u <= u < max_u:
                    return tier
    return spec["formulas"]["instability_scale"]["tiers"][-1]


def evaluate_spell(spell: SpellSpec, spec: dict[str, Any]) -> dict[str, Any]:
    validate_spell_structure(spell, spec)

    atom_map = {a["id"]: a for a in spec["atoms"]}
    ring_frame_map = {r["ring"]: r["frame_load_g"] for r in spec["rings"]["slots_by_ring"]}
    formulas = spec["formulas"]

    host_cfg = formulas["capacity_hosts_and_sync"]["hosts"][spell.host]
    sync_cfg = formulas["capacity_hosts_and_sync"]["sync_casters"][str(spell.sync_casters)]
    caster_cfg = formulas["capacity_hosts_and_sync"]["caster_tiers"][spell.caster_tier]

    axis_load_mult = 1.0 - host_cfg["axis_load_discount"]
    axis_loss_mult = 1.0 - host_cfg["axis_loss_discount"]

    # 1. Ngân sách năng lượng
    mana_boost_total = sum(m for m, _ in spell.boosts)
    for sc in spell.subcircles:
        mana_boost_total += sum(m for m, _ in sc.boosts)
    mana_total = spell.mana_main + mana_boost_total

    # 2. Tải khung vòng & tải nguyên tử trên Vòng Cha
    max_ring = max(spell.rings.keys())
    g_rings = sum(ring_frame_map[r] for r in range(1, max_ring + 1))

    g_atoms = 0.0
    stabilize_count = 0
    cast_time_sec = 0.0
    parallel_overhead = formulas["cast_time"]["parallel_node_overhead_sec"]

    for ring_idx in range(1, max_ring + 1):
        atoms = spell.rings.get(ring_idx, [])
        if not atoms:
            continue
        ring_times = []
        for aid in atoms:
            atom = atom_map[aid]
            g_atoms += atom["base_load_g"]
            ring_times.append(atom["cast_time_sec"])
            if aid == "Stabilize":
                stabilize_count += 1
        cast_time_sec += max(ring_times) + parallel_overhead * max(0, len(atoms) - 1)

    # 3. Tải áp suất năng lượng
    mp_cfg = formulas["mana_pressure"]
    g_mana_pressure = (mana_total / mp_cfg["reference_mana"]) ** mp_cfg["exponent"]

    # 4. Tải và hao hụt chuyển hóa trục Tứ Tính
    axis_cfg = formulas["axis_transition"]["by_distance"]
    g_axis = 0.0
    retention = 1.0
    for d in spell.axis_transitions:
        d_cfg = axis_cfg[str(d)]
        g_axis += d_cfg["extra_load_g"] * axis_load_mult
        retention *= 1.0 - (d_cfg["energy_loss_rate"] * axis_loss_mult)

    # 5. Phạt Bơm Mana Phụ trên Vòng Cha
    boost_cfg = formulas["src_boost_penalty"]
    g_boost = 0.0
    for m_b, d in spell.boosts:
        d_b = boost_cfg["by_axis_distance"][str(d)]
        pressure_pen = boost_cfg["pressure_coeff"] * ((m_b / spell.mana_main) ** boost_cfg["pressure_ratio_exponent"])
        axis_pen = d_b["extra_load_g"] * axis_load_mult
        g_boost += pressure_pen + axis_pen
        retention *= 1.0 - (d_b["energy_loss_rate"] * axis_loss_mult)

    # 6. Chồng tầng Nén (Focus) + clamp armor_penetration
    focus_cfg = formulas["focus_stacking"]
    n_focus = spell.focus_stacks
    if n_focus >= 1:
        g_focus_stack = focus_cfg["load_base"] * ((focus_cfg["load_exp_base"] ** (n_focus - 1)) - 1.0)
        density_mult = 1.0 + focus_cfg["density_linear"] * n_focus + focus_cfg["density_quadratic"] * n_focus * (n_focus - 1)
        ap_table = focus_cfg["armor_penetration_by_stacks"]
        max_ap = focus_cfg["max_armor_penetration"]
        armor_penetration = min(ap_table.get(str(n_focus), max_ap), max_ap)
    else:
        g_focus_stack = 0.0
        density_mult = 1.0
        armor_penetration = 0.0

    # 7. Vòng Con (Sub-circles) — tách phạt src_boost trong Vòng Con để chịu đúng hệ số x2.0 độc lập
    sc_cfg = formulas["subcircle_nesting"]
    g_subcircle = 0.0
    for sc in spell.subcircles:
        depth_cfg = sc_cfg["by_depth"][str(sc.depth)]
        g_inner = sum(sc_cfg["inner_ring_frame_loads"][: len(sc.inner_rings)])
        for inner_atoms in sc.inner_rings:
            if not inner_atoms:
                continue
            r_times = []
            for aid in inner_atoms:
                g_inner += atom_map[aid]["base_load_g"]
                r_times.append(atom_map[aid]["cast_time_sec"])
            cast_time_sec += max(r_times) + parallel_overhead * max(0, len(inner_atoms) - 1)
        for d in sc.axis_transitions:
            d_cfg = axis_cfg[str(d)]
            g_inner += d_cfg["extra_load_g"] * axis_load_mult
            retention *= 1.0 - (d_cfg["energy_loss_rate"] * axis_loss_mult)
        if sc.focus_stacks >= 1:
            g_inner += focus_cfg["load_base"] * ((focus_cfg["load_exp_base"] ** (sc.focus_stacks - 1)) - 1.0)

        g_sc_boost_penalty = 0.0
        for m_b, d in sc.boosts:
            d_b = boost_cfg["by_axis_distance"][str(d)]
            pressure_pen = boost_cfg["pressure_coeff"] * ((m_b / spell.mana_main) ** boost_cfg["pressure_ratio_exponent"])
            axis_pen = d_b["extra_load_g"] * axis_load_mult
            g_sc_boost_penalty += boost_cfg["subcircle_penalty_multiplier"] * (pressure_pen + axis_pen)
            retention *= 1.0 - (d_b["energy_loss_rate"] * axis_loss_mult)

        g_boost += g_sc_boost_penalty
        g_subcircle += depth_cfg["coordination_fee_g"] + g_inner * depth_cfg["inner_load_multiplier"]
        cast_time_sec += depth_cfg["cast_time_overhead_sec"]

    # 8. Tổng tải G & Sức chứa Cp
    total_load_g = g_rings + g_atoms + g_mana_pressure + g_axis + g_boost + g_focus_stack + g_subcircle

    stab_cfg = formulas["stabilize_capacity"]
    stab_ratio_sum = sum(stab_cfg["diminishing_decay"] ** i for i in range(stabilize_count))
    cp_after_stab = caster_cfg["cp_base"] * (1.0 + stab_cfg["first_bonus_ratio"] * stab_ratio_sum)
    capacity_cp = cp_after_stab * host_cfg["cp_multiplier"] * sync_cfg["cp_multiplier"]
    if capacity_cp <= 0:
        raise ValueError(f"[{spell.id}] capacity_cp phải > 0 (nhận {capacity_cp})")

    load_ratio_u = total_load_g / capacity_cp
    tier = classify_instability(load_ratio_u, spec)

    # Rò rỉ năng lượng khi quá tải / nguy kịch / vỡ vòng (tuân thủ ĐL1)
    if tier["id"] == "shattered":
        effective_energy = 0.0
    else:
        effective_energy = mana_total * retention * (1.0 - tier["extra_energy_leak"])

    loss_rate = 1.0 - (effective_energy / mana_total) if mana_total > 0 else 0.0

    # 9. Kiểm tra điều kiện chuyển pha Tinh Chất (Aether)
    aether_cond = spec["elements"]["transcendent_phase"]["activation_conditions"]
    valid_elems = {
        e: share
        for e, share in spell.element_shares.items()
        if e in {"elem_fire", "elem_air", "elem_water", "elem_earth"} and share > 0
    }
    aether_activated = (
        len(valid_elems) == aether_cond["required_distinct_elements"]
        and all(share >= aether_cond["min_share_per_element"] for share in valid_elems.values())
        and n_focus >= aether_cond["min_focus_stacks"]
        and load_ratio_u <= aether_cond["max_load_ratio_u"]
    )

    # Kiểm chứng ĐL1
    assert 0.0 <= effective_energy <= mana_total + 1e-9, "Vi phạm ĐL1 Bảo toàn năng lượng!"

    return {
        "id": spell.id,
        "name_vi": spell.name_vi,
        "rings_count": max_ring,
        "mana_total": round(mana_total, 2),
        "loss_rate": round(loss_rate, 4),
        "effective_energy": round(effective_energy, 2),
        "total_load_g": round(total_load_g, 2),
        "capacity_cp": round(capacity_cp, 2),
        "load_ratio_u": round(load_ratio_u, 3),
        "instability_id": tier["id"],
        "instability_state": tier["name_vi"],
        "cast_time_sec": round(cast_time_sec, 2),
        "density_mult": round(density_mult, 2),
        "armor_penetration": round(armor_penetration, 2),
        "aether_activated": aether_activated,
        "breakdown_g": {
            "rings": round(g_rings, 2),
            "atoms": round(g_atoms, 2),
            "mana_pressure": round(g_mana_pressure, 2),
            "axis": round(g_axis, 2),
            "boost": round(g_boost, 2),
            "focus_stack": round(g_focus_stack, 2),
            "subcircle": round(g_subcircle, 2),
        },
    }


def build_sample_spells() -> list[SpellSpec]:
    # 1. Đạn Hỏa cơ bản (3 vòng)
    s1 = SpellSpec(
        id="S1_fire_bolt",
        name_vi="1. Đạn Hỏa cơ bản (3 vòng)",
        mana_main=40.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Point"],
            3: ["Propel", "Discharge"],
        },
        element_shares={"elem_fire": 1.0},
    )

    # 2. Lốc Xoáy Gom Địch & Nổ Chuỗi (5 vòng, có Đảo Kết Cấu Khí->Hỏa d=1)
    s2 = SpellSpec(
        id="S2_vortex_chain",
        name_vi="2. Lốc Xoáy Gom Địch & Nổ Chuỗi (5 vòng)",
        mana_main=60.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Scan"],
            3: ["Field", "Impulse"],
            4: ["InvertQuality", "Fork"],
            5: ["Discharge", "Conduct"],
        },
        axis_transitions=[1],
        element_shares={"elem_fire": 1.0},
    )

    # 3. Tia Nén Cực Áp 3 tầng (5 vòng, 3 lần Nén)
    s3 = SpellSpec(
        id="S3_hyper_focus_beam",
        name_vi="3. Tia Nén Cực Áp 3 tầng (5 vòng)",
        mana_main=80.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Point"],
            3: ["Focus", "Propel"],
            4: ["Focus"],
            5: ["Focus", "Discharge"],
        },
        focus_stacks=3,
        element_shares={"elem_fire": 1.0},
    )

    # 4. Đạn Hỏa Gọi Vòng Con Chân Không (4 vòng + Vòng Con 3 vòng)
    vacuum_sc = SubCircleSpec(
        name_vi="Vòng_Chân_Không",
        depth=1,
        inner_rings=[
            [],  # Vành 1: Cổng Nhận
            ["Field", "Extract", "Impulse"],  # Vành 2
            ["Shell"],  # Vành 3
        ],
    )
    s4 = SpellSpec(
        id="S4_firebolt_vacuum_subcircle",
        name_vi="4. Đạn Hỏa Gọi Vòng Con Chân Không (4+3 vòng)",
        mana_main=70.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Point"],
            3: ["Propel", "When"],
            4: ["Invoke"],
        },
        subcircles=[vacuum_sc],
        element_shares={"elem_fire": 1.0},
    )

    # 5A. Đại Ma Pháp 4 Nguyên Tố -> Tinh Chất Aether (7 vòng) — 1 pháp sư đơn lẻ niệm tay
    s5_solo = SpellSpec(
        id="S5A_aether_solo_hand",
        name_vi="5A. Đại Ma Pháp Aether (7 vòng — 1 người niệm tay)",
        mana_main=100.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Fork"],
            3: ["InvertQuality", "src_boost"],
            4: ["Infuse", "Blend", "Focus"],
            5: ["Blend", "Focus", "Field"],
            6: ["Blend", "Focus", "Stabilize"],
            7: ["Discharge", "Impulse"],
        },
        axis_transitions=[1, 1, 1, 2],  # 3 chuyển hóa kề + 1 hợp nhất đối đỉnh 4 hệ
        boosts=[(40.0, 2)],  # Bơm Thủy (d=2 xung khắc Hỏa)
        focus_stacks=3,
        element_shares={"elem_fire": 0.25, "elem_air": 0.25, "elem_water": 0.25, "elem_earth": 0.25},
        host="hand_cast",
        sync_casters=1,
    )

    # 5B. Đại Ma Pháp Aether — 1 pháp sư trên Tế Đàn Chuẩn + 3 nút Ổn Định
    s5_altar_stab = SpellSpec(
        id="S5B_aether_altar_stab",
        name_vi="5B. Đại Ma Pháp Aether (7 vòng — Tế Đàn + 3 Ổn Định)",
        mana_main=100.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Fork"],
            3: ["InvertQuality", "src_boost"],
            4: ["Infuse", "Blend", "Focus"],
            5: ["Blend", "Focus", "Field", "Stabilize"],
            6: ["Blend", "Focus", "Stabilize"],
            7: ["Discharge", "Impulse", "Stabilize"],
        },
        axis_transitions=[1, 1, 1, 2],
        boosts=[(40.0, 2)],
        focus_stacks=3,
        element_shares={"elem_fire": 0.25, "elem_air": 0.25, "elem_water": 0.25, "elem_earth": 0.25},
        host="altar_standard",
        sync_casters=1,
    )

    # 5C. Đại Ma Pháp Aether — Đồng Niệm 2 người trên Tế Đàn Chuẩn
    s5_sync_altar = SpellSpec(
        id="S5C_aether_sync2_altar",
        name_vi="5C. Đại Ma Pháp Aether (7 vòng — Tế Đàn + Đồng Niệm 2 người)",
        mana_main=100.0,
        rings={
            1: ["src_main"],
            2: ["Infuse", "Fork"],
            3: ["InvertQuality", "src_boost"],
            4: ["Infuse", "Blend", "Focus"],
            5: ["Blend", "Focus", "Field"],
            6: ["Blend", "Focus", "Stabilize"],
            7: ["Discharge", "Impulse", "SyncPort"],
        },
        axis_transitions=[1, 1, 1, 2],
        boosts=[(40.0, 2)],
        focus_stacks=3,
        element_shares={"elem_fire": 0.25, "elem_air": 0.25, "elem_water": 0.25, "elem_earth": 0.25},
        host="altar_standard",
        sync_casters=2,
    )

    return [s1, s2, s3, s4, s5_solo, s5_altar_stab, s5_sync_altar]


def run_edge_case_tests(spec: dict[str, Any]) -> None:
    """Kiểm chứng các guard trường hợp biên và phạt x2.0 của src_boost trong Vòng Con."""
    # 1. Chặn mana_main <= 0
    for bad_mana in (0.0, -10.0):
        bad_spell = SpellSpec(
            id="EDGE_bad_mana",
            name_vi="Bad Mana",
            mana_main=bad_mana,
            rings={1: ["src_main"], 2: ["Infuse"]},
        )
        try:
            evaluate_spell(bad_spell, spec)
            raise AssertionError(f"Phải chặn mana_main={bad_mana}")
        except ValueError:
            pass

    # 2. Chặn load_ratio_u < 0 trong classify_instability
    try:
        classify_instability(-0.01, spec)
        raise AssertionError("Phải chặn load_ratio_u < 0")
    except ValueError:
        pass

    # 3. Chặn SubCircle depth=3 khi niệm tay đơn lẻ; cho phép trên Tế Đàn
    sc_depth3 = SubCircleSpec(name_vi="SC_D3", depth=3, inner_rings=[[], ["Discharge"]])
    solo_d3 = SpellSpec(
        id="EDGE_solo_d3",
        name_vi="Solo Depth 3",
        mana_main=50.0,
        rings={1: ["src_main"], 2: ["Invoke"]},
        subcircles=[sc_depth3],
        host="hand_cast",
        sync_casters=1,
    )
    try:
        evaluate_spell(solo_d3, spec)
        raise AssertionError("Phải chặn depth=3 khi niệm tay đơn lẻ")
    except ValueError:
        pass

    altar_d3 = SpellSpec(
        id="EDGE_altar_d3",
        name_vi="Altar Depth 3",
        mana_main=50.0,
        rings={1: ["src_main"], 2: ["Invoke"]},
        subcircles=[sc_depth3],
        host="altar_standard",
        sync_casters=1,
    )
    res_altar_d3 = evaluate_spell(altar_d3, spec)
    assert res_altar_d3["total_load_g"] > 0

    # 4. Chặn tổng src_boost (Vòng Cha + Vòng Con) > 2
    sc_with_boost = SubCircleSpec(
        name_vi="SC_Boost",
        depth=1,
        inner_rings=[[], ["src_boost", "Discharge"]],
        boosts=[(20.0, 1)],
    )
    too_many_boosts = SpellSpec(
        id="EDGE_too_many_boosts",
        name_vi="Too Many Boosts",
        mana_main=60.0,
        rings={1: ["src_main"], 2: ["src_boost"], 3: ["src_boost"], 4: ["Invoke"]},
        boosts=[(20.0, 0), (20.0, 1)],
        subcircles=[sc_with_boost],
    )
    try:
        evaluate_spell(too_many_boosts, spec)
        raise AssertionError("Phải chặn tổng src_boost (Vòng Cha + Vòng Con) > 2")
    except ValueError:
        pass

    # 5. Khẳng định phạt src_boost trong Vòng Con đúng bằng x2.0 so với trên Vòng Cha (không bị giảm bởi 0.75)
    parent_boost_spell = SpellSpec(
        id="EDGE_parent_boost",
        name_vi="Parent Boost",
        mana_main=60.0,
        rings={1: ["src_main"], 2: ["src_boost"], 3: ["Discharge"]},
        boosts=[(30.0, 1)],
    )
    sub_boost_spell = SpellSpec(
        id="EDGE_sub_boost",
        name_vi="Sub Boost",
        mana_main=60.0,
        rings={1: ["src_main"], 2: ["Invoke"]},
        subcircles=[
            SubCircleSpec(
                name_vi="SC_Boost_Check",
                depth=1,
                inner_rings=[[], ["src_boost", "Discharge"]],
                boosts=[(30.0, 1)],
            )
        ],
    )
    r_parent = evaluate_spell(parent_boost_spell, spec)
    r_sub = evaluate_spell(sub_boost_spell, spec)
    expected_sub_boost = round(r_parent["breakdown_g"]["boost"] * 2.0, 2)
    assert abs(r_sub["breakdown_g"]["boost"] - expected_sub_boost) <= 0.02, (
        f"Phạt src_boost trong Vòng Con phải đúng x2.0 ({expected_sub_boost}), nhận {r_sub['breakdown_g']['boost']}"
    )

    # 6. Clamp armor_penetration khi focus_stacks >= 5 (không KeyError)
    focus_5 = SpellSpec(
        id="EDGE_focus_5",
        name_vi="Focus 5",
        mana_main=60.0,
        rings={1: ["src_main"], 2: ["Focus"], 3: ["Focus"], 4: ["Focus"], 5: ["Focus"], 6: ["Focus", "Discharge"]},
        focus_stacks=5,
    )
    r_f5 = evaluate_spell(focus_5, spec)
    assert r_f5["armor_penetration"] == 0.85, f"Phải clamp armor_penetration=0.85, nhận {r_f5['armor_penetration']}"


def main() -> None:
    spec = load_and_validate_spec(SPEC_PATH)
    print(f"[OK] Đặc tả hợp lệ: {SPEC_PATH}")
    print(f"     Tổng số nguyên tử: {len(spec['atoms'])} | Số vòng tối đa: {spec['rings']['max_rings']}\n")

    spells = build_sample_spells()
    results = [evaluate_spell(sp, spec) for sp in spells]

    header = (
        f"{'Phép mẫu':<58} | {'Mana':>5} | {'Hao hụt':>7} | {'E_eff':>6} | "
        f"{'Tải G':>6} | {'Cp':>6} | {'U':>6} | {'Trạng thái':<10} | {'Niệm(s)':>7} | {'Aether':<6}"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r['name_vi']:<58} | {r['mana_total']:>5.1f} | {r['loss_rate']*100:>6.1f}% | "
            f"{r['effective_energy']:>6.1f} | {r['total_load_g']:>6.2f} | {r['capacity_cp']:>6.2f} | "
            f"{r['load_ratio_u']:>6.3f} | {r['instability_state']:<10} | {r['cast_time_sec']:>7.2f} | "
            f"{'CÓ' if r['aether_activated'] else 'Không':<6}"
        )

    print("\n--- Chi tiết phân rã tải G ---")
    for r in results:
        b = r["breakdown_g"]
        print(
            f"{r['id']:<28} -> rings={b['rings']}, atoms={b['atoms']}, mana={b['mana_pressure']}, "
            f"axis={b['axis']}, boost={b['boost']}, focus={b['focus_stack']}, sub={b['subcircle']} "
            f"| density={r['density_mult']}x, armor_pen={int(r['armor_penetration']*100)}%"
        )

    # Kiểm chứng các điều kiện bắt buộc
    by_id = {r["id"]: r for r in results}
    assert by_id["S1_fire_bolt"]["load_ratio_u"] < 0.75, "Phép 1 phải ở mức Ổn định (U < 0.75)"
    assert 0.75 <= by_id["S2_vortex_chain"]["load_ratio_u"] <= 1.0, "Phép 2 phải ở mức Căng tải (0.75 <= U <= 1.0)"
    assert 1.0 < by_id["S3_hyper_focus_beam"]["load_ratio_u"] <= 1.25, "Phép 3 phải ở mức Quá tải (1.0 < U <= 1.25)"
    assert by_id["S3_hyper_focus_beam"]["density_mult"] >= 3.0, "Phép 3 phải tăng mạnh mật độ đơn mục tiêu (>= 3.0x)"
    assert by_id["S4_firebolt_vacuum_subcircle"]["load_ratio_u"] <= 1.0, "Phép 4 phải kiểm soát được (U <= 1.0)"
    assert by_id["S5A_aether_solo_hand"]["load_ratio_u"] > 1.25, "Phép 5A đơn lẻ phải Nguy kịch/Vỡ vòng (U > 1.25)"
    assert by_id["S5A_aether_solo_hand"]["aether_activated"] is False, "Phép 5A không được kích hoạt Aether"
    assert by_id["S5B_aether_altar_stab"]["load_ratio_u"] <= 1.25 and by_id["S5B_aether_altar_stab"]["aether_activated"] is True
    assert by_id["S5C_aether_sync2_altar"]["load_ratio_u"] <= 1.0 and by_id["S5C_aether_sync2_altar"]["aether_activated"] is True

    run_edge_case_tests(spec)
    print("\n[PASS] Toàn bộ 9 tiêu chí 5 phép mẫu + 6 kiểm chứng biên & phạt x2.0 Vòng Con đều đạt!")


if __name__ == "__main__":
    main()
