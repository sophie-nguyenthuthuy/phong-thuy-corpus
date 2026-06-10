"""Mô hình dữ liệu mặt bằng (plan graph) và nạp từ JSON.

Xem schema/plan.schema.json và docs/SCHEMA.md cho đặc tả đầy đủ.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from .geometry import Rect, bbox_union

ROOM_TYPES = {
    "phong_khach", "phong_ngu", "bep", "wc", "phong_tho", "phong_an",
    "hanh_lang", "kho", "san", "san_thuong", "ban_cong", "gieng_troi", "khac",
}
FIXTURE_TYPES = {"bep_nau", "giuong", "ban_tho", "guong", "cau_thang", "ban_lam_viec", "khac"}
DOOR_TYPES = {"cua_chinh", "cua_hau", "cua_phong", "cua_wc", "cua_so", "khac"}
BUILDING_TYPES = {"nha_ong", "can_ho", "biet_thu", "khac"}


@dataclass
class Room:
    id: str
    type: str
    rect: Rect
    level: int
    clear_height_m: Optional[float] = None
    attrs: dict[str, Any] = field(default_factory=dict)


@dataclass
class Door:
    id: str
    type: str
    pos: tuple[float, float]
    facing_deg: float
    level: int
    room: Optional[str] = None  # phòng mà cửa thuộc về / mở vào
    attrs: dict[str, Any] = field(default_factory=dict)


@dataclass
class Fixture:
    id: str
    type: str
    pos: tuple[float, float]
    level: int
    facing_deg: Optional[float] = None
    room: Optional[str] = None
    attrs: dict[str, Any] = field(default_factory=dict)


@dataclass
class Owner:
    birth_year: int
    gender: str  # nam | nu


@dataclass
class Plan:
    id: str
    building_type: str
    facing_deg: float
    north_deg: float
    floors: int
    levels: list[int]
    rooms: list[Room]
    doors: list[Door]
    fixtures: list[Fixture]
    owner: Optional[Owner] = None
    van: Optional[int] = None
    alley_width_m: Optional[float] = None
    has_mezzanine: bool = False
    default_clear_height_m: dict[int, float] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)

    # ---- truy vấn ----
    def rooms_of_type(self, t: str, level: Optional[int] = None) -> list[Room]:
        return [r for r in self.rooms if r.type == t and (level is None or r.level == level)]

    def fixtures_of_type(self, t: str) -> list[Fixture]:
        return [f for f in self.fixtures if f.type == t]

    def doors_of_type(self, t: str) -> list[Door]:
        return [d for d in self.doors if d.type == t]

    def room_by_id(self, rid: str) -> Optional[Room]:
        for r in self.rooms:
            if r.id == rid:
                return r
        return None

    def room_of_point(self, p: tuple[float, float], level: int) -> Optional[Room]:
        for r in self.rooms:
            if r.level == level and r.rect.contains(p):
                return r
        return None

    def room_of_fixture(self, f: Fixture) -> Optional[Room]:
        if f.room:
            return self.room_by_id(f.room)
        return self.room_of_point(f.pos, f.level)

    def level_bbox(self, level: int) -> Rect:
        rects = [r.rect for r in self.rooms if r.level == level]
        return bbox_union(rects)

    def top_level(self) -> int:
        return max(self.levels)

    def clear_height(self, room: Room) -> Optional[float]:
        if room.clear_height_m is not None:
            return room.clear_height_m
        return self.default_clear_height_m.get(room.level)


def _rect(d: dict) -> Rect:
    return Rect(float(d["x"]), float(d["y"]), float(d["w"]), float(d["h"]))


def load_plan(data: dict | str | Path) -> Plan:
    if isinstance(data, (str, Path)):
        data = json.loads(Path(data).read_text(encoding="utf-8"))

    meta = data.get("meta", {})
    for key in ("facing_deg",):
        if key not in meta:
            raise ValueError(f"meta.{key} là bắt buộc")
    bt = meta.get("building_type", "khac")
    if bt not in BUILDING_TYPES:
        raise ValueError(f"building_type không hợp lệ: {bt}")

    rooms: list[Room] = []
    doors: list[Door] = []
    fixtures: list[Fixture] = []
    levels: list[int] = []
    heights: dict[int, float] = {}

    for lv in data.get("levels", []):
        idx = int(lv["level"])
        levels.append(idx)
        if "clear_height_m" in lv:
            heights[idx] = float(lv["clear_height_m"])
        for r in lv.get("rooms", []):
            if r["type"] not in ROOM_TYPES:
                raise ValueError(f"loại phòng không hợp lệ: {r['type']}")
            rooms.append(Room(
                id=r["id"], type=r["type"], rect=_rect(r), level=idx,
                clear_height_m=r.get("clear_height_m"), attrs=r.get("attrs", {}),
            ))
        for d in lv.get("doors", []):
            if d["type"] not in DOOR_TYPES:
                raise ValueError(f"loại cửa không hợp lệ: {d['type']}")
            doors.append(Door(
                id=d["id"], type=d["type"], pos=(float(d["pos"][0]), float(d["pos"][1])),
                facing_deg=float(d["facing_deg"]), level=idx, room=d.get("room"),
                attrs=d.get("attrs", {}),
            ))
        for f in lv.get("fixtures", []):
            if f["type"] not in FIXTURE_TYPES:
                raise ValueError(f"loại đồ đạc không hợp lệ: {f['type']}")
            fixtures.append(Fixture(
                id=f["id"], type=f["type"], pos=(float(f["pos"][0]), float(f["pos"][1])),
                level=idx, facing_deg=f.get("facing_deg"), room=f.get("room"),
                attrs=f.get("attrs", {}),
            ))

    owner = None
    if "owner" in data and data["owner"]:
        owner = Owner(birth_year=int(data["owner"]["birth_year"]), gender=data["owner"]["gender"])

    return Plan(
        id=data.get("id", "plan"),
        building_type=bt,
        facing_deg=float(meta["facing_deg"]),
        north_deg=float(meta.get("north_deg", 0.0)),
        floors=int(meta.get("floors", len(levels) or 1)),
        levels=sorted(levels),
        rooms=rooms,
        doors=doors,
        fixtures=fixtures,
        owner=owner,
        van=meta.get("van"),
        alley_width_m=meta.get("alley_width_m"),
        has_mezzanine=bool(meta.get("has_mezzanine", False)),
        default_clear_height_m=heights,
        meta=meta,
    )
