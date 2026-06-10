"""Huyền Không phi tinh: lập tinh bàn (vận - sơn - hướng) cho một tọa hướng.

Thuật toán theo Thẩm thị huyền không học:
- Vận bàn: vận tinh nhập trung cung, phi thuận theo đường lạc thư.
- Hướng bàn: lấy vận tinh tại cung hướng nhập trung; phi thuận nếu sơn cùng
  nguyên long của tinh đó là dương, phi nghịch nếu âm. Sơn bàn tương tự với
  cung tọa. Nếu tinh nhập trung là Ngũ hoàng (5), âm dương lấy theo chính
  sơn tọa/hướng của trạch.
"""

from __future__ import annotations

from dataclasses import dataclass

from .compass import (
    DIR_OF_QUAI,
    mountain_dir,
    mountain_in_dir_with_nguyen,
    mountain_index,
    mountain_is_yang,
    mountain_name,
    mountain_nguyen,
    opposite_mountain,
)

# Đường phi tinh lạc thư: trung cung -> Càn -> Đoài -> Cấn -> Ly -> Khảm -> Khôn -> Chấn -> Tốn
FLIGHT_PATH = ["center", "tay_bac", "tay", "dong_bac", "nam", "bac", "tay_nam", "dong", "dong_nam"]

# Vận hiện hành (hạ nguyên vận 9: 2024-2043)
CURRENT_VAN = 9
VAN_9_RANGE = (2024, 2043)


def _wrap9(n: int) -> int:
    return ((n - 1) % 9) + 1


def fly(start: int, reverse: bool = False) -> dict[str, int]:
    """Phi tinh từ `start` nhập trung cung, thuận hoặc nghịch."""
    step = -1 if reverse else 1
    return {pal: _wrap9(start + step * i) for i, pal in enumerate(FLIGHT_PATH)}


@dataclass(frozen=True)
class Chart:
    van: int
    facing_deg: float
    facing_mountain: str      # tên sơn hướng (ví dụ "Ngọ")
    sitting_mountain: str     # tên sơn tọa (ví dụ "Tý")
    facing_dir: str           # cung hướng (1 trong 8)
    sitting_dir: str          # cung tọa
    van_ban: dict[str, int]   # cung -> vận tinh
    son_ban: dict[str, int]   # cung -> sơn tinh
    huong_ban: dict[str, int] # cung -> hướng tinh

    def stars(self, palace: str) -> tuple[int, int, int]:
        """(sơn tinh, hướng tinh, vận tinh) tại một cung."""
        return self.son_ban[palace], self.huong_ban[palace], self.van_ban[palace]


def _star_layer(van_ban: dict[str, int], anchor_idx: int) -> dict[str, int]:
    pal = mountain_dir(anchor_idx)
    s0 = van_ban[pal]
    if s0 == 5:
        yang = mountain_is_yang(anchor_idx)
    else:
        target_pal = DIR_OF_QUAI[s0]
        m = mountain_in_dir_with_nguyen(target_pal, mountain_nguyen(anchor_idx))
        yang = mountain_is_yang(m)
    return fly(s0, reverse=not yang)


def chart(van: int, facing_deg: float) -> Chart:
    if not 1 <= van <= 9:
        raise ValueError("vận phải trong khoảng 1..9")
    fm = mountain_index(facing_deg)
    sm = opposite_mountain(fm)
    van_ban = fly(van)
    return Chart(
        van=van,
        facing_deg=facing_deg % 360,
        facing_mountain=mountain_name(fm),
        sitting_mountain=mountain_name(sm),
        facing_dir=mountain_dir(fm),
        sitting_dir=mountain_dir(sm),
        van_ban=van_ban,
        son_ban=_star_layer(van_ban, sm),
        huong_ban=_star_layer(van_ban, fm),
    )


def vuong_huong(c: Chart) -> bool:
    """Vượng tinh đáo hướng: hướng tinh tại cung hướng = vận."""
    return c.huong_ban[c.facing_dir] == c.van


def vuong_son(c: Chart) -> bool:
    """Vượng sơn đáo tọa: sơn tinh tại cung tọa = vận."""
    return c.son_ban[c.sitting_dir] == c.van


def thuong_son_ha_thuy(c: Chart) -> bool:
    """Thượng sơn hạ thủy: vượng sơn tinh bay tới hướng VÀ vượng hướng tinh rơi về tọa."""
    return c.son_ban[c.facing_dir] == c.van and c.huong_ban[c.sitting_dir] == c.van
