from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


SPEC_PATH = Path(__file__).resolve().parents[2] / "specs" / "current" / "arcane_pipe_v3.2.0-partB.json"


@lru_cache(maxsize=1)
def load_spec() -> dict[str, Any]:
    with SPEC_PATH.open(encoding="utf-8") as spec_file:
        return json.load(spec_file)


def symbols_by_id(spec: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    source = spec if spec is not None else load_spec()
    return {symbol["id"]: symbol for symbol in source["symbols"]}
