from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "client"


def test_client_data_files_match_specs_byte_for_byte():
    spec_src = ROOT / "specs" / "current" / "arcane_pipe_v3.2.0-partB.json"
    spec_dst = CLIENT / "data" / "arcane_pipe_v3.2.0-partB.json"
    assert spec_dst.exists()
    assert spec_dst.read_bytes() == spec_src.read_bytes()

    fix_src = ROOT / "specs" / "fixtures" / "golden_dry_run_cases.json"
    fix_dst = CLIENT / "data" / "golden_dry_run_cases.json"
    assert fix_dst.exists()
    assert fix_dst.read_bytes() == fix_src.read_bytes()


def test_godot_core_scripts_and_project_exist():
    required = [
        CLIENT / "project.godot",
        CLIENT / "scripts" / "core" / "spec_loader.gd",
        CLIENT / "scripts" / "core" / "formulas.gd",
        CLIENT / "scripts" / "core" / "element_blending.gd",
        CLIENT / "scripts" / "core" / "pipeline_engine.gd",
        CLIENT / "scripts" / "core" / "circle_compiler.gd",
        CLIENT / "scripts" / "visuals" / "arcane_circle_renderer.gd",
        CLIENT / "shaders" / "arcane_circle_instability.gdshader",
        CLIENT / "tests" / "run_golden_tests.gd",
        ROOT / "web" / "arcane_circle_5tier_grammar.html",
        ROOT / ".agents" / "rules" / "MAGIC_CIRCLE_GRAMMAR_LOCK.md",
    ]
    for path in required:
        assert path.exists() and path.stat().st_size > 0, f"Missing file: {path}"
