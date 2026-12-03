from __future__ import annotations

import json
from pathlib import Path

import pytest

from simulator.circle import dry_run
from simulator.export import FIXTURES_PATH


def test_golden_fixtures_exist_and_match_current_dsl_version(spec):
    assert FIXTURES_PATH.exists(), "Run python -m simulator.export.generate_golden_fixtures"
    data = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))

    assert data["dsl_version"] == spec["meta"]["version"]
    assert data["case_count"] == len(data["cases"])
    assert data["case_count"] >= 20


def test_golden_fixtures_have_zero_drift_against_dry_run(spec):
    data = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))
    tol = float(data["tolerance"])

    for case in data["cases"]:
        inp = case["input"]
        actual = dry_run(
            inp["circle"],
            target_element=inp["target_element"],
            target_armor=inp["target_armor"],
            spec=spec,
        )
        expected = case["expected"]
        assert set(actual.keys()) == set(expected.keys()), f"Key mismatch in {case['id']}"
        for key, exp_val in expected.items():
            act_val = actual[key]
            if isinstance(exp_val, float):
                assert act_val == pytest.approx(exp_val, abs=tol), f"{case['id']}.{key}"
            else:
                assert act_val == exp_val, f"{case['id']}.{key}"


def test_golden_fixtures_cover_all_18_symbols(spec):
    data = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))
    seen_symbols: set[str] = set()
    for case in data["cases"]:
        circle = case["input"]["circle"]
        if isinstance(circle.get("source"), dict) and circle["source"].get("symbol"):
            seen_symbols.add(circle["source"]["symbol"])
        for elem in circle.get("elements", []):
            seen_symbols.add(elem)
        if isinstance(circle.get("shape"), dict) and circle["shape"].get("symbol"):
            seen_symbols.add(circle["shape"]["symbol"])
        for proc in circle.get("processing", []):
            if isinstance(proc, dict) and proc.get("symbol"):
                seen_symbols.add(proc["symbol"])
        if isinstance(circle.get("impact"), dict) and circle["impact"].get("symbol"):
            seen_symbols.add(circle["impact"]["symbol"])

    all_spec_symbols = {s["id"] for s in spec["symbols"]}
    assert all_spec_symbols.issubset(seen_symbols), f"Missing symbols: {all_spec_symbols - seen_symbols}"
