from __future__ import annotations

import pytest

from simulator.core.formulas import (
    armor_damage_multiplier,
    capacity_base,
    dot_damage_in_window,
    dot_ticks,
    is_interruptible,
    load_ratio,
    mana_charge_time,
    mana_load,
    r_load,
    split_multiplier,
    total_loss_rate,
)


def test_mana_load_and_capacity_scale_from_config(spec):
    model = spec["config"]["load_capacity_model"]
    assert mana_load(10, model) == 0
    assert mana_load(40, model, 25) == pytest.approx(2.15)
    assert mana_load(80, model, 25) == pytest.approx(20.55)
    assert [capacity_base(level, model) for level in (1, 3, 10)] == pytest.approx([11.0, 12.4, 17.3])
    assert mana_charge_time(10, 0.010, 20) == 0
    assert mana_charge_time(20, 0.010, 20) == 0
    assert mana_charge_time(40, 0.010, 20) == pytest.approx(0.20)


def test_load_ratio_and_r_load_piecewise_boundaries(spec):
    curve = spec["config"]["load_capacity_model"]["r_load_curve"]
    assert load_ratio(7, 10) == pytest.approx(0.7)
    assert r_load(0, curve) == pytest.approx(1.0)
    assert r_load(0.7, curve) == pytest.approx(1.15)
    assert r_load(1.0, curve) == pytest.approx(1.20)
    assert r_load(1.25, curve) == pytest.approx(1.0)
    assert r_load(2.0, curve) == pytest.approx(0.6)
    assert r_load(0.7 + 1e-8, curve) == pytest.approx(1.15, abs=1e-6)


def test_loss_components_are_reduced_then_clamped():
    assert total_loss_rate([0.05, 0.14, -0.02], 0.03, 0.02, 0, 0.05, 0.8, 0.08) == pytest.approx(0.18)
    assert total_loss_rate([0.9], 0, 0, 0, 0.05, 0.8, 0.08) == pytest.approx(0.8)
    assert total_loss_rate([0.01], 0, 0, 0, 0.05, 0.8, 0.08) == pytest.approx(0.05)


def test_split_multiplier_obeys_energy_ceiling():
    assert split_multiplier(2, 0.46, 0) == pytest.approx(0.92)
    assert split_multiplier(2, 0.46, 0.2) == pytest.approx(1.0)
    assert split_multiplier(3, 0.31, 0.02) == pytest.approx(0.99)


def test_interrupt_boundary_is_safe_at_or_below_threshold():
    assert not is_interruptible(1.75, 1.75)
    assert is_interruptible(1.750001, 1.75)


def test_dot_ticks_and_damage_windows_use_real_tick_counts():
    assert dot_ticks(4.0, 0.5) == 8
    assert dot_ticks(6.0, 0.5) == 12
    assert dot_damage_in_window(80, 4.0, 0.5, 2.5) == pytest.approx(50)
    assert dot_damage_in_window(80, 4.0, 0.5, 5.0) == pytest.approx(80)


def test_armor_damage_multiplier_applies_penetration():
    assert armor_damage_multiplier(0.4, 0.35) == pytest.approx(0.74)
    assert armor_damage_multiplier(0.4, 0.0) == pytest.approx(0.60)


def test_invalid_formula_domains_are_rejected(spec):
    model = spec["config"]["load_capacity_model"]
    with pytest.raises(ValueError):
        capacity_base(0, model)
    with pytest.raises(ValueError):
        load_ratio(1, 0)
    with pytest.raises(ValueError):
        r_load(-0.1, model["r_load_curve"])
