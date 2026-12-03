from __future__ import annotations

from itertools import permutations
from typing import Any


ELEMENTS = ("elem_fire", "elem_water", "elem_wood", "elem_earth")


def weights_for(elements: tuple[str, ...], mode: str, spec: dict[str, Any]) -> tuple[float, ...]:
    modes = spec["config"]["element_blending"]["modes"]
    if mode not in modes:
        raise ValueError(f"Unknown blend mode: {mode}")
    if len(elements) == 1:
        return (1.0,)
    if len(elements) != 2 or elements[0] == elements[1]:
        raise ValueError("A blend requires exactly two distinct elements")
    blend = modes[mode]
    if mode == "70_30" and (elements[0], elements[1]) not in tuple(permutations(ELEMENTS, 2)):
        raise ValueError("70/30 blend elements must be distinct known elements")
    return (blend["primary_weight"], blend["secondary_weight"])


def pair_kind(elements: tuple[str, ...], spec: dict[str, Any]) -> str | None:
    if len(elements) == 1:
        return None
    relations = spec["config"]["element_relations"]
    synergies = {frozenset(pair) for pair in relations["synergies"]}
    return "synergy_pair" if frozenset(elements) in synergies else "counter_pair"


def element_options(mode: str) -> tuple[tuple[str, ...], ...]:
    if mode == "70_30":
        return tuple((element,) for element in ELEMENTS) + tuple(permutations(ELEMENTS, 2))
    raise ValueError(f"Unknown blend mode: {mode}")


def relation_multiplier(element: str, target_element: str, spec: dict[str, Any]) -> float:
    relation = spec["config"]["element_relations"]
    multipliers = relation["multipliers"]
    if element == target_element:
        return multipliers["neutral"]
    if relation["counters"].get(element) == target_element:
        return multipliers["counter"]
    if relation["counters"].get(target_element) == element:
        return multipliers["countered"]
    return multipliers["neutral"]


def blended_relation_multiplier(
    elements: tuple[str, ...], mode: str, target_element: str, spec: dict[str, Any]
) -> float:
    if target_element not in ELEMENTS:
        raise ValueError(f"Unknown target element: {target_element}")
    weights = weights_for(elements, mode, spec)
    base = sum(
        weight * relation_multiplier(element, target_element, spec)
        for element, weight in zip(elements, weights)
    )
    pair = pair_kind(elements, spec)
    bonus = spec["config"]["element_blending"]["pair_overheads"][pair]["blend_synergy_rel_bonus"] if pair else 0.0
    return min(spec["config"]["element_blending"]["max_blended_k_rel"], base + bonus)
