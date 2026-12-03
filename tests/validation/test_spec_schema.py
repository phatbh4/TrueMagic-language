from __future__ import annotations

import copy
import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "specs" / "current" / "arcane_pipe_v3.2.0-partB.json"
SCHEMA_PATH = ROOT / "specs" / "schemas" / "arcane_pipe_v3.2.0-partB.schema.json"


def test_current_dsl_matches_schema():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(spec, schema)


def test_validation_targets_cover_m1_through_m12(spec):
    assert [target["id"] for target in spec["validation_targets"]] == [f"M{i}" for i in range(1, 13)]


def test_schema_rejects_missing_required_symbol_field(spec):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    malformed = copy.deepcopy(spec)
    del malformed["symbols"][0]["mana_cost"]

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malformed, schema)


def test_schema_rejects_unknown_config_field(spec):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    malformed = copy.deepcopy(spec)
    malformed["config"]["mana_economy"]["unexpected_field"] = 123

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malformed, schema)


def test_schema_rejects_unknown_symbol_field(spec):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    malformed = copy.deepcopy(spec)
    malformed["symbols"][0]["unexpected_field"] = 123

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malformed, schema)


def test_schema_rejects_changed_mana_charge_formula(spec):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    malformed = copy.deepcopy(spec)
    malformed["config"]["mana_economy"]["mana_charge_formula"] = "T_charge = M_in"

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malformed, schema)


@pytest.mark.parametrize(
    ("config_path", "field", "invalid_value"),
    [
        (("load_capacity_model",), "overload_break_ratio", 1.25),
        (("element_blending",), "default_mode", "50_50"),
    ],
)
def test_schema_rejects_changed_business_constants(spec, config_path, field, invalid_value):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    malformed = copy.deepcopy(spec)
    config_block = malformed["config"]
    for key in config_path:
        config_block = config_block[key]
    config_block[field] = invalid_value

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malformed, schema)
