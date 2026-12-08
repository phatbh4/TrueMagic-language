"""TrueMagic v0.2 — Nạp đặc tả JSON, tra cứu nguyên tử, Tứ Tính và phân loại tải."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

SPEC_PATH = Path(__file__).resolve().parents[1] / "specs" / "truemagic_v0.2.json"

BASE_ELEMENT_IDS: tuple[str, ...] = (
    "elem_fire",
    "elem_air",
    "elem_water",
    "elem_earth",
)
AETHER_ID = "aether"
VALID_INVERT_AXES: tuple[str, ...] = ("heat", "texture")


@dataclass(frozen=True)
class TrueMagicSpec:
    """Bản đặc tả TrueMagic v0.1 đã nạp và lập chỉ mục tra cứu nhanh."""

    raw: dict[str, Any]
    atoms: dict[str, dict[str, Any]]
    base_elements: dict[str, dict[str, Any]]
    transcendent_phase: dict[str, Any]
    all_elements: dict[str, dict[str, Any]]
    coords_to_element: dict[tuple[int, int], str]
    ring_slots: dict[int, int]
    ring_frame_loads: dict[int, float]
    data_types: frozenset[str]
    max_rings: int
    ring_rules: dict[str, Any]
    formulas: dict[str, Any]

    def get_atom(self, atom_id: str) -> dict[str, Any] | None:
        return self.atoms.get(atom_id)

    def get_element(self, elem_id: str) -> dict[str, Any] | None:
        return self.all_elements.get(elem_id)

    def is_base_element(self, elem_id: str) -> bool:
        return elem_id in self.base_elements

    def get_element_coords(self, elem_id: str) -> tuple[int, int]:
        elem = self.all_elements.get(elem_id)
        if elem is None:
            raise ValueError(f"Nguyên tố không tồn tại trong đặc tả: {elem_id!r}")
        return int(elem["heat"]), int(elem["texture"])

    def element_from_coords(self, heat: int, texture: int) -> str:
        elem_id = self.coords_to_element.get((heat, texture))
        if elem_id is None:
            raise ValueError(f"Không có nguyên tố tương ứng tọa độ ({heat}, {texture})")
        return elem_id

    def axis_distance(self, elem_a: str, elem_b: str) -> int:
        """Tính khoảng cách trục Tứ Tính d(A, B) = (|heat_A - heat_B| + |texture_A - texture_B|) / 2."""
        if elem_a == elem_b:
            return 0
        ha, ta = self.get_element_coords(elem_a)
        hb, tb = self.get_element_coords(elem_b)
        return (abs(ha - hb) + abs(ta - tb)) // 2

    def invert_quality(self, elem_id: str, axis: str) -> str:
        """Đảo 1 trục Tứ Tính ('heat' hoặc 'texture') cho 4 nguyên tố cơ bản."""
        if axis not in VALID_INVERT_AXES:
            raise ValueError(
                f"Trục đảo không hợp lệ: {axis!r}. Chỉ chấp nhận 'heat' hoặc 'texture'."
            )
        if not self.is_base_element(elem_id):
            raise ValueError(
                f"Chỉ có thể Đảo Tính Chất trên 4 nguyên tố Tứ Đại, nhận: {elem_id!r}"
            )
        heat, texture = self.get_element_coords(elem_id)
        if axis == "heat":
            return self.element_from_coords(-heat, texture)
        return self.element_from_coords(heat, -texture)

    def classify_instability(self, load_ratio_u: float) -> dict[str, Any]:
        """Phân loại trạng thái bất ổn theo chỉ số U = G / Cp."""
        if load_ratio_u < 0:
            raise ValueError(f"Chỉ số bất ổn load_ratio_u không được âm (nhận {load_ratio_u})")
        tiers = self.formulas["instability_scale"]["tiers"]
        for tier in tiers:
            min_u = tier["min_u"]
            max_u = tier["max_u"]
            if max_u is None:
                if load_ratio_u > min_u:
                    return tier
            else:
                if tier["max_inclusive"]:
                    if min_u <= load_ratio_u <= max_u:
                        return tier
                else:
                    if min_u <= load_ratio_u < max_u:
                        return tier
        return tiers[-1]

    def max_subcircle_depth(self, host_id: str, sync_casters: int) -> int:
        sc_cfg = self.formulas["subcircle_nesting"]
        allow_depth_3 = host_id != "hand_cast" or sync_casters >= 2
        if allow_depth_3:
            return int(sc_cfg["max_depth_altar_or_sync_v0_2"])
        return int(sc_cfg["max_depth_solo_v0_1"])

    def max_stack_height(self, host_id: str, sync_casters: int) -> int:
        hosts = self.formulas["capacity_hosts_and_sync"]["hosts"]
        host_cfg = hosts.get(host_id, {})
        base_h = int(host_cfg.get("max_stack_height", 3))
        if host_id == "hand_cast" and sync_casters >= 2:
            vs_cfg = self.formulas.get("vertical_stack", {})
            return int(vs_cfg.get("max_height_sync_or_altar", 5))
        return base_h


@lru_cache(maxsize=4)
def load_spec(path: str | Path | None = None) -> TrueMagicSpec:
    """Nạp và lập chỉ mục file đặc tả truemagic_v0.1.json."""
    target = Path(path) if path is not None else SPEC_PATH
    with target.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    atoms = {a["id"]: a for a in raw["atoms"]}
    base_elements = {e["id"]: e for e in raw["elements"]["base_elements"]}
    transcendent = raw["elements"]["transcendent_phase"]
    all_elements = dict(base_elements)
    all_elements[transcendent["id"]] = transcendent

    coords_to_element = {
        (int(e["heat"]), int(e["texture"])): eid for eid, e in all_elements.items()
    }

    slots_by_ring = raw["rings"]["slots_by_ring"]
    ring_slots = {int(r["ring"]): int(r["max_slots"]) for r in slots_by_ring}
    ring_frame_loads = {int(r["ring"]): float(r["frame_load_g"]) for r in slots_by_ring}
    data_types = frozenset(dt["id"] for dt in raw["data_types"])

    return TrueMagicSpec(
        raw=raw,
        atoms=atoms,
        base_elements=base_elements,
        transcendent_phase=transcendent,
        all_elements=all_elements,
        coords_to_element=coords_to_element,
        ring_slots=ring_slots,
        ring_frame_loads=ring_frame_loads,
        data_types=data_types,
        max_rings=int(raw["rings"]["max_rings"]),
        ring_rules=dict(raw["rings"]["rules"]),
        formulas=dict(raw["formulas"]),
    )


def axis_distance(elem_a: str, elem_b: str, spec: TrueMagicSpec | None = None) -> int:
    """Hàm tiện ích tính khoảng cách trục Tứ Tính (0, 1 hoặc 2)."""
    return (spec or load_spec()).axis_distance(elem_a, elem_b)


def invert_quality(elem_id: str, axis: str, spec: TrueMagicSpec | None = None) -> str:
    """Hàm tiện ích đảo trục 'heat' hoặc 'texture' cho nguyên tố Tứ Đại."""
    return (spec or load_spec()).invert_quality(elem_id, axis)
