"""La bàn: 8 hướng, 24 sơn, quái hậu thiên.

Quy ước: phương vị (bearing) tính bằng độ, 0 = chính Bắc, tăng theo chiều
kim đồng hồ (90 = Đông). Mọi hướng trong corpus là hướng la bàn thực.
"""

from __future__ import annotations

# 8 hướng, thứ tự theo chiều kim đồng hồ từ Bắc
DIRS8 = ["bac", "dong_bac", "dong", "dong_nam", "nam", "tay_nam", "tay", "tay_bac"]

DIR_LABEL = {
    "bac": "Bắc",
    "dong_bac": "Đông Bắc",
    "dong": "Đông",
    "dong_nam": "Đông Nam",
    "nam": "Nam",
    "tay_nam": "Tây Nam",
    "tay": "Tây",
    "tay_bac": "Tây Bắc",
    "trung_cung": "Trung cung",
}

# Hậu thiên bát quái: hướng <-> quái là song ánh, nên nội bộ dùng hướng làm khoá
TRIGRAM_OF_DIR = {
    "bac": "Khảm",
    "dong_bac": "Cấn",
    "dong": "Chấn",
    "dong_nam": "Tốn",
    "nam": "Ly",
    "tay_nam": "Khôn",
    "tay": "Đoài",
    "tay_bac": "Càn",
}

# Quái số (cửu tinh đồ lạc thư) -> hướng của cung tương ứng (5 không có hướng)
DIR_OF_QUAI = {
    1: "bac",
    2: "tay_nam",
    3: "dong",
    4: "dong_nam",
    6: "tay_bac",
    7: "tay",
    8: "dong_bac",
    9: "nam",
}

DONG_TU = {"bac", "nam", "dong", "dong_nam"}  # Đông tứ (Khảm Ly Chấn Tốn)
TAY_TU = {"tay_bac", "tay_nam", "dong_bac", "tay"}  # Tây tứ (Càn Khôn Cấn Đoài)


def dir8_of_bearing(deg: float) -> str:
    """Hướng (1 trong 8) của một phương vị la bàn."""
    idx = int(round((deg % 360) / 45.0)) % 8
    return DIRS8[idx]


def group_of_dir(d: str) -> str:
    return "dong_tu" if d in DONG_TU else "tay_tu"


# ---------------------------------------------------------------------------
# 24 sơn (mỗi sơn 15 độ, Nhâm bắt đầu tại 337.5)
# Mỗi cung 3 sơn theo thứ tự kim đồng hồ: địa nguyên - thiên nguyên - nhân nguyên
# Âm dương theo Thẩm thị huyền không:
#   dương: Càn Khôn Cấn Tốn / Giáp Canh Nhâm Bính / Dần Thân Tỵ Hợi
#   âm:    Tý Ngọ Mão Dậu / Ất Tân Đinh Quý / Thìn Tuất Sửu Mùi
# ---------------------------------------------------------------------------

MOUNTAINS = [
    # (tên, hướng/cung, nguyên, dương?)
    ("Nhâm", "bac", "dia", True),
    ("Tý", "bac", "thien", False),
    ("Quý", "bac", "nhan", False),
    ("Sửu", "dong_bac", "dia", False),
    ("Cấn", "dong_bac", "thien", True),
    ("Dần", "dong_bac", "nhan", True),
    ("Giáp", "dong", "dia", True),
    ("Mão", "dong", "thien", False),
    ("Ất", "dong", "nhan", False),
    ("Thìn", "dong_nam", "dia", False),
    ("Tốn", "dong_nam", "thien", True),
    ("Tỵ", "dong_nam", "nhan", True),
    ("Bính", "nam", "dia", True),
    ("Ngọ", "nam", "thien", False),
    ("Đinh", "nam", "nhan", False),
    ("Mùi", "tay_nam", "dia", False),
    ("Khôn", "tay_nam", "thien", True),
    ("Thân", "tay_nam", "nhan", True),
    ("Canh", "tay", "dia", True),
    ("Dậu", "tay", "thien", False),
    ("Tân", "tay", "nhan", False),
    ("Tuất", "tay_bac", "dia", False),
    ("Càn", "tay_bac", "thien", True),
    ("Hợi", "tay_bac", "nhan", True),
]


def mountain_index(deg: float) -> int:
    """Chỉ số sơn (0-23) của một phương vị; sơn Nhâm bắt đầu tại 337.5 độ."""
    return int(((deg - 337.5) % 360) // 15)


def mountain_name(idx: int) -> str:
    return MOUNTAINS[idx % 24][0]


def mountain_dir(idx: int) -> str:
    return MOUNTAINS[idx % 24][1]


def mountain_nguyen(idx: int) -> str:
    return MOUNTAINS[idx % 24][2]


def mountain_is_yang(idx: int) -> bool:
    return MOUNTAINS[idx % 24][3]


def mountain_in_dir_with_nguyen(d: str, nguyen: str) -> int:
    """Sơn thuộc cung `d` có cùng nguyên long `nguyen`."""
    for i, (_, md, ng, _) in enumerate(MOUNTAINS):
        if md == d and ng == nguyen:
            return i
    raise ValueError(f"không tìm thấy sơn {nguyen} trong cung {d}")


def opposite_mountain(idx: int) -> int:
    return (idx + 12) % 24


def opposite_dir(d: str) -> str:
    return DIRS8[(DIRS8.index(d) + 4) % 8]
