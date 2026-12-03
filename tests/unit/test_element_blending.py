from __future__ import annotations

import pytest

from simulator.elements.blending import (
    blended_relation_multiplier,
    element_options,
    pair_kind,
    weights_for,
)


def test_configured_blend_configuration_counts(spec):
    assert len(element_options("70_30")) == spec["config"]["element_blending"]["modes"]["70_30"]["total_t2_configs"]
    with pytest.raises(ValueError, match="Unknown blend mode"):
        element_options("50_50")


def test_official_70_30_preserves_order_and_applies_primary_secondary_weights(spec):
    assert pair_kind(("elem_water", "elem_wood"), spec) == "synergy_pair"
    assert weights_for(("elem_water", "elem_wood"), "70_30", spec) == pytest.approx((0.7, 0.3))
    assert blended_relation_multiplier(("elem_water", "elem_wood"), "70_30", "elem_fire", spec) == pytest.approx(1.185)
    assert blended_relation_multiplier(("elem_wood", "elem_water"), "70_30", "elem_fire", spec) == pytest.approx(0.965)


def test_blended_relations_stay_below_single_element_hard_counter(spec):
    for elements in element_options("70_30"):
        if len(elements) == 1:
            continue
        for target in ("elem_fire", "elem_water", "elem_wood", "elem_earth"):
            assert blended_relation_multiplier(elements, "70_30", target, spec) < 1.30


def test_blended_multipliers_reduce_matchup_variance_by_required_amount(spec):
    targets = ("elem_fire", "elem_water", "elem_wood", "elem_earth")
    singles = [
        blended_relation_multiplier((element,), "70_30", target, spec)
        for element in targets
        for target in targets
    ]
    blends = [
        blended_relation_multiplier(elements, mode, target, spec)
        for mode in ("70_30",)
        for elements in element_options(mode)
        if len(elements) == 2
        for target in targets
    ]
    single_var = _variance(singles)
    blend_var = _variance(blends)
    drop = 1.0 - blend_var / single_var
    assert drop >= 0.30, f"matchup variance reduction was {drop:.1%}"


def _variance(values):
    mean = sum(values) / len(values)
    return sum((value - mean) ** 2 for value in values) / len(values)
