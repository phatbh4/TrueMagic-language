from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterator

from simulator.elements.blending import element_options


@dataclass(frozen=True)
class Candidate:
    elements: tuple[str, ...]
    shape: str
    shape_level: int
    processing: tuple[tuple[str, int], ...]
    impact: str
    impact_level: int


def iter_candidates(mode: str = "70_30", *, include_part_b: bool = False) -> Iterator[Candidate]:
    shapes = ("shp_bolt", "shp_area", "shp_beam", "shp_shield") if include_part_b else ("shp_bolt", "shp_area")
    procs = ("prc_split", "prc_stab", "prc_loop", "prc_comp") if include_part_b else ("prc_split", "prc_stab")
    impacts = ("imp_blast", "imp_pierce", "imp_cling", "imp_trig") if include_part_b else ("imp_blast", "imp_pierce", "imp_cling")

    processing_options: list[tuple[tuple[str, int], ...]] = [()]
    for symbol in procs:
        processing_options.extend((((symbol, level),) for level in (1, 2, 3)))
    for first, second in combinations(procs, 2):
        if {first, second} == {"prc_split", "prc_comp"}:
            continue
        processing_options.extend(
            ((first, first_level), (second, second_level))
            for first_level in (1, 2, 3)
            for second_level in (1, 2, 3)
        )
    for elements in element_options(mode):
        for shape in shapes:
            for shape_level in (1, 2, 3):
                for processing in processing_options:
                    for impact in impacts:
                        for impact_level in (1, 2, 3):
                            yield Candidate(elements, shape, shape_level, processing, impact, impact_level)
