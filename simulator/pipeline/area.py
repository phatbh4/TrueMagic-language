from __future__ import annotations

from dataclasses import dataclass
from math import hypot
from typing import Any


Point = tuple[float, float]


@dataclass(frozen=True)
class Target:
    target_id: str
    position: Point


@dataclass(frozen=True)
class Formation:
    formation_id: str
    targets: tuple[Target, ...]
    area_center: Point
    sub_zone_centers: tuple[Point, ...]
    bolt_hit_target_ids: tuple[str, ...]


def m8_reference_formations() -> tuple[Formation, ...]:
    cluster_targets = (
        Target("west_1", (-2.75, -0.35)),
        Target("west_2", (-2.75, 0.35)),
        Target("east_1", (2.75, -0.35)),
        Target("east_2", (2.75, 0.35)),
    )
    broad_targets = (
        Target("north", (0.0, 2.25)),
        Target("east", (2.25, 0.0)),
        Target("south", (0.0, -2.25)),
        Target("west", (-2.25, 0.0)),
    )
    return (
        Formation(
            "single_boss_center",
            (Target("boss", (0.0, 0.0)),),
            (0.0, 0.0),
            ((0.0, 0.0), (0.0, 0.0)),
            ("boss",),
        ),
        Formation(
            "four_mobs_two_clusters_5_5m",
            cluster_targets,
            (0.0, 0.0),
            ((-2.75, 0.0), (2.75, 0.0)),
            ("west_1", "east_1"),
        ),
        Formation(
            "four_mobs_broad_cluster_4_5m",
            broad_targets,
            (0.0, 0.0),
            ((-1.125, 1.125), (1.125, -1.125)),
            ("north", "south"),
        ),
    )


def measure_formation_damage(result: dict[str, Any], formation: Formation) -> dict[str, Any]:
    targets = {target.target_id: target.position for target in formation.targets}
    damage_by_target = {target_id: 0.0 for target_id in targets}
    if result["shape"] == "shp_area" and result["area_split"]:
        centers = formation.sub_zone_centers
        if len(centers) != result["stream_count"]:
            raise ValueError(
                f"Formation has {len(centers)} sub-zone centers for {result['stream_count']} streams"
            )
        base_strength = result["s_final_total"] / result["split_total_mult"]
        stream_mult = result["split_stream_mult"]
        radius = result["area_sub_zone_radius_m"]
        overlap_efficiency = result["overlap_secondary_hit_efficiency"]
        for target_id, position in targets.items():
            overlap_count = sum(_distance(position, center) <= radius for center in centers)
            if overlap_count:
                multiplier = min(1.0, stream_mult * (1.0 + overlap_efficiency * (overlap_count - 1)))
                damage_by_target[target_id] = base_strength * multiplier
    elif result["shape"] == "shp_area":
        radius = result["area_radius_m"]
        for target_id, position in targets.items():
            if _distance(position, formation.area_center) <= radius:
                damage_by_target[target_id] = result["s_final_total"]
    else:
        if result["stream_count"] != len(formation.bolt_hit_target_ids):
            raise ValueError(
                f"Formation assigns {len(formation.bolt_hit_target_ids)} bolt hits for {result['stream_count']} streams"
            )
        per_stream_damage = result["s_final_total"] / result["stream_count"]
        for target_id in formation.bolt_hit_target_ids:
            if target_id not in damage_by_target:
                raise ValueError(f"Unknown bolt target in formation: {target_id}")
            damage_by_target[target_id] = per_stream_damage

    return {
        "formation_id": formation.formation_id,
        "total_damage": sum(damage_by_target.values()),
        "targets_hit": sum(damage > 0 for damage in damage_by_target.values()),
        "damage_by_target": damage_by_target,
    }


def _distance(left: Point, right: Point) -> float:
    return hypot(left[0] - right[0], left[1] - right[1])
