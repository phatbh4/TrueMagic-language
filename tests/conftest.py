from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def spec():
    from simulator.core.spec import load_spec

    return load_spec()


@pytest.fixture(scope="session")
def benchmark_70_30():
    from simulator.pipeline.candidates import iter_candidates
    from simulator.pipeline.engine import simulate_candidate

    return [
        simulate_candidate(candidate, blend_mode="70_30", dialect_id="dialect_harmony")
        for candidate in iter_candidates("70_30")
    ]
