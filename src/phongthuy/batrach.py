"""Bát Trạch: du niên (8 sao) giữa cung mệnh và 8 hướng.

Bảng cặp quái -> sao theo Bát Trạch Minh Kính (đại du niên ca quyết),
biểu diễn bằng hướng hậu thiên (mỗi quái một hướng).
"""

from __future__ import annotations

from .compass import DIRS8

# Cặp hướng -> sao. Phục vị là chính hướng cung mệnh.
_PAIRS = {
    "sinh_khi": [("bac", "dong_nam"), ("dong", "nam"), ("tay_bac", "tay"), ("tay_nam", "dong_bac")],
    "thien_y": [("bac", "dong"), ("dong_nam", "nam"), ("tay_bac", "dong_bac"), ("tay_nam", "tay")],
    "dien_nien": [("bac", "nam"), ("dong", "dong_nam"), ("tay_bac", "tay_nam"), ("dong_bac", "tay")],
    "tuyet_menh": [("bac", "tay_nam"), ("dong", "tay"), ("dong_nam", "dong_bac"), ("tay_bac", "nam")],
    "ngu_quy": [("bac", "dong_bac"), ("tay_bac", "dong"), ("tay_nam", "dong_nam"), ("nam", "tay")],
    "luc_sat": [("bac", "tay_bac"), ("nam", "tay_nam"), ("dong", "dong_bac"), ("dong_nam", "tay")],
    "hoa_hai": [("bac", "tay"), ("dong", "tay_nam"), ("tay_bac", "dong_nam"), ("nam", "dong_bac")],
}

STAR_LABEL = {
    "sinh_khi": "Sinh Khí",
    "thien_y": "Thiên Y",
    "dien_nien": "Diên Niên",
    "phuc_vi": "Phục Vị",
    "tuyet_menh": "Tuyệt Mệnh",
    "ngu_quy": "Ngũ Quỷ",
    "luc_sat": "Lục Sát",
    "hoa_hai": "Họa Hại",
}

CAT_STARS = {"sinh_khi", "thien_y", "dien_nien", "phuc_vi"}
HUNG_STARS = {"tuyet_menh", "ngu_quy", "luc_sat", "hoa_hai"}

_TABLE: dict[tuple[str, str], str] = {}
for _star, _pairs in _PAIRS.items():
    for _a, _b in _pairs:
        _TABLE[(_a, _b)] = _star
        _TABLE[(_b, _a)] = _star
for _d in DIRS8:
    _TABLE[(_d, _d)] = "phuc_vi"


def du_nien(menh_dir: str, target_dir: str) -> str:
    """Sao du niên giữa cung mệnh `menh_dir` và hướng/cung `target_dir`."""
    return _TABLE[(menh_dir, target_dir)]


def star_map(menh_dir: str) -> dict[str, str]:
    """Toàn bộ 8 hướng -> sao cho một cung mệnh."""
    return {d: du_nien(menh_dir, d) for d in DIRS8}
