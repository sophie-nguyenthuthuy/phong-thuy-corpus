"""Hình học mặt bằng: hệ tọa độ mét, phân cung, kiểm tra thẳng hàng/đối diện.

Hệ tọa độ: trục +y của bản vẽ chỉ về phương vị la bàn `north_deg`
(mặc định 0 nghĩa là +y = chính Bắc). Mọi `facing_deg` của cửa/đồ đạc
là phương vị la bàn tuyệt đối.

Phân cung: tâm là tâm hình bao (bounding box) của tầng; ô trung tâm của
lưới cửu cung (1/3 mỗi chiều) là trung cung; phần còn lại chia 8 múi 45 độ.
Đây là một quy ước trong nhiều quy ước hành nghề — xem docs/METHODOLOGY.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .compass import dir8_of_bearing


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + self.w / 2, self.y + self.h / 2)

    @property
    def area(self) -> float:
        return self.w * self.h

    def contains(self, p: tuple[float, float], eps: float = 1e-9) -> bool:
        return self.x - eps <= p[0] <= self.x2 + eps and self.y - eps <= p[1] <= self.y2 + eps


def bbox_union(rects: list[Rect]) -> Rect:
    if not rects:
        raise ValueError("không có phòng nào để tính hình bao")
    x1 = min(r.x for r in rects)
    y1 = min(r.y for r in rects)
    x2 = max(r.x2 for r in rects)
    y2 = max(r.y2 for r in rects)
    return Rect(x1, y1, x2 - x1, y2 - y1)


def rects_adjacent(a: Rect, b: Rect, min_shared: float = 0.3, eps: float = 1e-6) -> bool:
    """Hai phòng kề nhau (chung cạnh tường dài >= min_shared mét)."""
    y_overlap = min(a.y2, b.y2) - max(a.y, b.y)
    x_overlap = min(a.x2, b.x2) - max(a.x, b.x)
    if (abs(a.x2 - b.x) < eps or abs(b.x2 - a.x) < eps) and y_overlap >= min_shared:
        return True
    if (abs(a.y2 - b.y) < eps or abs(b.y2 - a.y) < eps) and x_overlap >= min_shared:
        return True
    return False


def bearing_of_vector(dx: float, dy: float, north_deg: float = 0.0) -> float:
    """Phương vị la bàn của một vectơ trong tọa độ bản vẽ."""
    return (math.degrees(math.atan2(dx, dy)) + north_deg) % 360


def vector_of_bearing(bearing: float, north_deg: float = 0.0) -> tuple[float, float]:
    """Vectơ đơn vị trong tọa độ bản vẽ ứng với một phương vị la bàn."""
    t = math.radians(bearing - north_deg)
    return (math.sin(t), math.cos(t))


def angle_diff(a: float, b: float) -> float:
    d = abs((a - b) % 360)
    return min(d, 360 - d)


def dist(p: tuple[float, float], q: tuple[float, float]) -> float:
    return math.hypot(p[0] - q[0], p[1] - q[1])


def sector_of_point(bbox: Rect, p: tuple[float, float], north_deg: float = 0.0) -> str:
    """Cung (1 trong 8, hoặc 'trung_cung') của một điểm trong mặt bằng tầng."""
    cx, cy = bbox.center
    third = Rect(bbox.x + bbox.w / 3, bbox.y + bbox.h / 3, bbox.w / 3, bbox.h / 3)
    if third.contains(p):
        return "trung_cung"
    return dir8_of_bearing(bearing_of_vector(p[0] - cx, p[1] - cy, north_deg))


def lateral_offset(
    p1: tuple[float, float], p2: tuple[float, float], axis_bearing: float, north_deg: float = 0.0
) -> float:
    """Khoảng lệch ngang giữa hai điểm so với một trục phương vị (kiểm tra thẳng hàng)."""
    ux, uy = vector_of_bearing(axis_bearing, north_deg)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    return abs(ux * dy - uy * dx)


def faces_point(
    pos: tuple[float, float],
    facing_deg: float,
    target: tuple[float, float],
    north_deg: float = 0.0,
    max_dist: float = 4.0,
    angle_tol: float = 30.0,
) -> bool:
    """Một vật tại `pos` quay mặt `facing_deg` có 'nhìn thẳng' vào `target` không."""
    d = dist(pos, target)
    if d < 1e-9 or d > max_dist:
        return False
    b = bearing_of_vector(target[0] - pos[0], target[1] - pos[1], north_deg)
    return angle_diff(b, facing_deg) <= angle_tol
