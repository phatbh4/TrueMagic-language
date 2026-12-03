from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from simulator.pipeline.candidates import Candidate

CIRCLE_SCHEMA_VERSION = "1.0.0"


@dataclass(frozen=True)
class SourceSlot:
    symbol: str = "src_std"
    mana_in: float = 40.0
    source_element: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "symbol": self.symbol,
            "mana_in": self.mana_in,
            "source_element": self.source_element,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SourceSlot:
        return cls(
            symbol=data["symbol"],
            mana_in=float(data["mana_in"]),
            source_element=data.get("source_element"),
        )


@dataclass(frozen=True)
class TierSlot:
    symbol: str
    level: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {"symbol": self.symbol, "level": self.level}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TierSlot:
        return cls(symbol=data["symbol"], level=int(data["level"]))


@dataclass(frozen=True)
class CircleModel:
    """Canonical structured data model for a 5-tier visual magic circle."""

    source: SourceSlot
    elements: tuple[str, ...]
    shape: TierSlot
    processing: tuple[TierSlot, ...]
    impact: TierSlot
    targeting_mode: str = "auto_lock"
    dialect_id: str = "dialect_harmony"
    familiarity_rank: int = 0
    character_level: int = 3
    circle_id: str | None = None
    character_affinity: dict[str, float] | None = None
    available_symbols: tuple[str, ...] | None = None
    schema_version: str = CIRCLE_SCHEMA_VERSION

    def to_candidate(self) -> Candidate:
        """Convert to simulator Candidate (order-preserving for 70/30 elements)."""
        return Candidate(
            elements=self.elements,
            shape=self.shape.symbol,
            shape_level=self.shape.level,
            processing=tuple((slot.symbol, slot.level) for slot in self.processing),
            impact=self.impact.symbol,
            impact_level=self.impact.level,
        )

    def structural_signature(self) -> str:
        """Deterministic ring-structure key used to track familiarity across casts."""
        elem_part = "|".join(self.elements)
        proc_part = (
            ",".join(
                f"{slot.symbol}@{slot.level}"
                for slot in sorted(self.processing, key=lambda item: item.symbol)
            )
            or "none"
        )
        src_part = (
            f"{self.source.symbol}:{self.source.source_element}"
            if self.source.source_element
            else self.source.symbol
        )
        return (
            f"{src_part}->{elem_part}->"
            f"{self.shape.symbol}@{self.shape.level}->"
            f"{proc_part}->"
            f"{self.impact.symbol}@{self.impact.level}"
            f"[{self.dialect_id}|{self.targeting_mode}]"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize to canonical JSON-compatible dict matching circle_model.schema.json."""
        return {
            "schema_version": self.schema_version,
            "circle_id": self.circle_id,
            "source": self.source.to_dict(),
            "elements": list(self.elements),
            "shape": self.shape.to_dict(),
            "processing": [slot.to_dict() for slot in self.processing],
            "impact": self.impact.to_dict(),
            "targeting_mode": self.targeting_mode,
            "dialect_id": self.dialect_id,
            "familiarity_rank": self.familiarity_rank,
            "character_level": self.character_level,
            "character_affinity": (
                dict(sorted(self.character_affinity.items()))
                if self.character_affinity is not None
                else None
            ),
            "available_symbols": (
                list(self.available_symbols)
                if self.available_symbols is not None
                else None
            ),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CircleModel:
        raw_affinity = data.get("character_affinity")
        raw_available = data.get("available_symbols")
        return cls(
            schema_version=data.get("schema_version", CIRCLE_SCHEMA_VERSION),
            circle_id=data.get("circle_id"),
            source=SourceSlot.from_dict(data["source"]),
            elements=tuple(data["elements"]),
            shape=TierSlot.from_dict(data["shape"]),
            processing=tuple(TierSlot.from_dict(item) for item in data.get("processing", ())),
            impact=TierSlot.from_dict(data["impact"]),
            targeting_mode=data.get("targeting_mode", "auto_lock"),
            dialect_id=data.get("dialect_id", "dialect_harmony"),
            familiarity_rank=int(data.get("familiarity_rank", 0)),
            character_level=int(data.get("character_level", 3)),
            character_affinity=(
                {k: float(v) for k, v in raw_affinity.items()}
                if raw_affinity is not None
                else None
            ),
            available_symbols=tuple(raw_available) if raw_available is not None else None,
        )

    @classmethod
    def from_json(cls, payload: str) -> CircleModel:
        return cls.from_dict(json.loads(payload))
