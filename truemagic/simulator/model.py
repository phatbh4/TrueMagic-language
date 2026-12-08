"""TrueMagic v0.2 — Mô hình dữ liệu đồ thị vòng ma pháp & Tháp Vòng Xếp Chồng (JSON from_dict/to_dict an toàn)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def _require_dict(data: Any, label: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"Dữ liệu {label} phải là đối tượng JSON (dict), nhận {type(data).__name__}.")
    return data


def _require_str(data: dict[str, Any], key: str, label: str) -> str:
    if key not in data or data[key] is None or str(data[key]).strip() == "":
        raise ValueError(f"{label} thiếu trường bắt buộc '{key}'.")
    return str(data[key])


def _require_int(data: dict[str, Any], key: str, label: str) -> int:
    if key not in data or data[key] is None or isinstance(data[key], bool):
        raise ValueError(f"{label} thiếu hoặc sai kiểu số nguyên ở trường '{key}'.")
    try:
        return int(data[key])
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{label} có giá trị '{data[key]}' không thể chuyển sang số nguyên ở trường '{key}'."
        ) from exc


def _require_float(data: dict[str, Any], key: str, label: str, default: float | None = None) -> float:
    raw = data.get(key, default)
    if raw is None or isinstance(raw, bool):
        raise ValueError(f"{label} thiếu hoặc sai kiểu số thực ở trường '{key}'.")
    try:
        return float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{label} có giá trị '{raw}' không thể chuyển sang số thực ở trường '{key}'."
        ) from exc


def _require_list(raw: Any, key: str, label: str) -> list[Any]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError(f"{label} có trường '{key}' phải là danh sách (list), nhận {type(raw).__name__}.")
    return raw


@dataclass
class RingNode:
    """Một nút ký hiệu nguyên tử đặt trên 1 vành của Vòng Chính hoặc Vòng Con."""

    id: str
    ring: int
    atom_id: str
    params: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RingNode:
        d = _require_dict(data, "RingNode")
        raw_params = d.get("params")
        if raw_params is None:
            params: dict[str, Any] = {}
        elif isinstance(raw_params, dict):
            params = dict(raw_params)
        else:
            raise ValueError(f"RingNode '{d.get('id', '?')}' có trường 'params' phải là dict.")
        return cls(
            id=_require_str(d, "id", "RingNode"),
            ring=_require_int(d, "ring", "RingNode"),
            atom_id=_require_str(d, "atom_id", "RingNode"),
            params=params,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "ring": self.ring,
            "atom_id": self.atom_id,
            "params": dict(self.params),
        }


@dataclass
class Edge:
    """Cạnh dẫn dòng dữ liệu (Energy/Pos/Dir/Entity) đi từ vành trong ra vành ngoài."""

    from_node: str
    to_node: str
    data_type: str = "Energy"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Edge:
        d = _require_dict(data, "Edge")
        raw_dt = d.get("data_type")
        data_type = "Energy" if raw_dt is None else str(raw_dt)
        return cls(
            from_node=_require_str(d, "from_node", "Edge"),
            to_node=_require_str(d, "to_node", "Edge"),
            data_type=data_type,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_node": self.from_node,
            "to_node": self.to_node,
            "data_type": self.data_type,
        }


@dataclass
class SubCircleDef:
    """Định nghĩa một Vòng Con (Hàm Ma Pháp, tối đa 3 vành nội bộ, không có src_main)."""

    id: str
    name_vi: str
    inputs: list[str] = field(default_factory=lambda: ["Energy"])
    outputs: list[str] = field(default_factory=list)
    nodes: list[RingNode] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    inner_rings_count: int | None = None

    def effective_inner_rings_count(self) -> int:
        if self.inner_rings_count is not None:
            return self.inner_rings_count
        if not self.nodes:
            return 1
        return max(1, max(n.ring for n in self.nodes))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SubCircleDef:
        d = _require_dict(data, "SubCircleDef")
        sc_id = _require_str(d, "id", "SubCircleDef")
        raw_name = d.get("name_vi")
        name_vi = sc_id if raw_name is None else str(raw_name)

        raw_inputs = d.get("inputs")
        if raw_inputs is None:
            inputs = ["Energy"]
        else:
            inputs = [str(t) for t in _require_list(raw_inputs, "inputs", f"SubCircleDef '{sc_id}'")]

        outputs = [
            str(t) for t in _require_list(d.get("outputs"), "outputs", f"SubCircleDef '{sc_id}'")
        ]
        nodes = [
            RingNode.from_dict(n)
            for n in _require_list(d.get("nodes"), "nodes", f"SubCircleDef '{sc_id}'")
        ]
        edges = [
            Edge.from_dict(e)
            for e in _require_list(d.get("edges"), "edges", f"SubCircleDef '{sc_id}'")
        ]

        raw_count = d.get("inner_rings_count")
        inner_count = (
            _require_int(d, "inner_rings_count", f"SubCircleDef '{sc_id}'")
            if raw_count is not None
            else None
        )

        return cls(
            id=sc_id,
            name_vi=name_vi,
            inputs=inputs,
            outputs=outputs,
            nodes=nodes,
            edges=edges,
            inner_rings_count=inner_count,
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "id": self.id,
            "name_vi": self.name_vi,
            "inputs": list(self.inputs),
            "outputs": list(self.outputs),
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
        }
        if self.inner_rings_count is not None:
            out["inner_rings_count"] = self.inner_rings_count
        return out


@dataclass
class ExecutionHost:
    """Môi trường thi triển vòng phép (Niệm Tay, Tế Đàn, Giả Kim, Tế Đàn Sống Cổ Long, Đồng Niệm)."""

    host_id: str = "hand_cast"
    caster_tier: str = "standard"
    sync_casters: int = 1
    custom_cp_base: float | None = None
    custom_cp_multiplier: float | None = None
    sync_desync_sec: float = 0.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ExecutionHost:
        d = _require_dict(data, "ExecutionHost")
        host_id = "hand_cast" if d.get("host_id") is None else str(d["host_id"])
        caster_tier = "standard" if d.get("caster_tier") is None else str(d["caster_tier"])
        sync_casters = (
            1
            if d.get("sync_casters") is None
            else _require_int(d, "sync_casters", "ExecutionHost")
        )
        custom_cp_base = (
            _require_float(d, "custom_cp_base", "ExecutionHost")
            if d.get("custom_cp_base") is not None
            else None
        )
        custom_cp_multiplier = (
            _require_float(d, "custom_cp_multiplier", "ExecutionHost")
            if d.get("custom_cp_multiplier") is not None
            else None
        )
        sync_desync_sec = (
            0.0
            if d.get("sync_desync_sec") is None
            else _require_float(d, "sync_desync_sec", "ExecutionHost")
        )
        return cls(
            host_id=host_id,
            caster_tier=caster_tier,
            sync_casters=sync_casters,
            custom_cp_base=custom_cp_base,
            custom_cp_multiplier=custom_cp_multiplier,
            sync_desync_sec=sync_desync_sec,
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "host_id": self.host_id,
            "caster_tier": self.caster_tier,
            "sync_casters": self.sync_casters,
        }
        if self.custom_cp_base is not None:
            out["custom_cp_base"] = self.custom_cp_base
        if self.custom_cp_multiplier is not None:
            out["custom_cp_multiplier"] = self.custom_cp_multiplier
        if self.sync_desync_sec != 0.0:
            out["sync_desync_sec"] = self.sync_desync_sec
        return out


@dataclass
class CircleGraph:
    """Đồ thị hoàn chỉnh của một Vòng Ma Pháp TrueMagic (tối đa 7 vành + Vòng Con)."""

    id: str
    name_vi: str
    mana_main: float
    nodes: list[RingNode] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    subcircles: dict[str, SubCircleDef] = field(default_factory=dict)
    host: ExecutionHost = field(default_factory=ExecutionHost)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CircleGraph:
        d = _require_dict(data, "CircleGraph")
        circle_id = _require_str(d, "id", "CircleGraph")
        raw_name = d.get("name_vi")
        name_vi = circle_id if raw_name is None else str(raw_name)
        mana_main = _require_float(d, "mana_main", f"CircleGraph '{circle_id}'", default=0.0)

        nodes = [
            RingNode.from_dict(n)
            for n in _require_list(d.get("nodes"), "nodes", f"CircleGraph '{circle_id}'")
        ]
        edges = [
            Edge.from_dict(e)
            for e in _require_list(d.get("edges"), "edges", f"CircleGraph '{circle_id}'")
        ]

        raw_subs = d.get("subcircles")
        subcircles: dict[str, SubCircleDef] = {}
        if raw_subs is None:
            pass
        elif isinstance(raw_subs, dict):
            for sid, sdata in raw_subs.items():
                sdict = _require_dict(sdata, f"SubCircleDef '{sid}'")
                payload = dict(sdict)
                payload.setdefault("id", sid)
                sc = SubCircleDef.from_dict(payload)
                subcircles[sc.id] = sc
        elif isinstance(raw_subs, list):
            for sdata in raw_subs:
                sc = SubCircleDef.from_dict(sdata)
                subcircles[sc.id] = sc
        else:
            raise ValueError(
                f"CircleGraph '{circle_id}' có trường 'subcircles' phải là dict hoặc list."
            )

        raw_host = d.get("host")
        if raw_host is None:
            host = ExecutionHost()
        else:
            host = ExecutionHost.from_dict(raw_host)

        raw_meta = d.get("metadata")
        if raw_meta is None:
            metadata: dict[str, Any] = {}
        elif isinstance(raw_meta, dict):
            metadata = dict(raw_meta)
        else:
            raise ValueError(f"CircleGraph '{circle_id}' có trường 'metadata' phải là dict.")

        return cls(
            id=circle_id,
            name_vi=name_vi,
            mana_main=mana_main,
            nodes=nodes,
            edges=edges,
            subcircles=subcircles,
            host=host,
            metadata=metadata,
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "id": self.id,
            "name_vi": self.name_vi,
            "mana_main": self.mana_main,
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "subcircles": {sid: sc.to_dict() for sid, sc in self.subcircles.items()},
            "host": self.host.to_dict(),
        }
        if self.metadata:
            out["metadata"] = dict(self.metadata)
        return out


@dataclass
class StackGraph:
    """Tháp Vòng Xếp Chồng (v0.2) — Chuỗi 2..7 tầng CircleGraph nối dọc qua TopPort -> BottomPort."""

    id: str
    name_vi: str
    floors: list[CircleGraph] = field(default_factory=list)
    host: ExecutionHost = field(default_factory=ExecutionHost)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StackGraph:
        d = _require_dict(data, "StackGraph")
        stack_id = _require_str(d, "id", "StackGraph")
        raw_name = d.get("name_vi")
        name_vi = stack_id if raw_name is None else str(raw_name)
        floors = [
            CircleGraph.from_dict(f)
            for f in _require_list(d.get("floors"), "floors", f"StackGraph '{stack_id}'")
        ]
        raw_host = d.get("host")
        host = ExecutionHost() if raw_host is None else ExecutionHost.from_dict(raw_host)
        raw_meta = d.get("metadata")
        metadata = dict(raw_meta) if isinstance(raw_meta, dict) else {}
        return cls(id=stack_id, name_vi=name_vi, floors=floors, host=host, metadata=metadata)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "id": self.id,
            "name_vi": self.name_vi,
            "floors": [f.to_dict() for f in self.floors],
            "host": self.host.to_dict(),
        }
        if self.metadata:
            out["metadata"] = dict(self.metadata)
        return out
