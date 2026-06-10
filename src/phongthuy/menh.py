"""Cung mệnh (quái mệnh) theo năm sinh và giới tính.

Công thức phổ thông (áp dụng cho mọi năm, kể cả sau 2000):
  S = căn số (digital root) của năm sinh
  Nam: quái = 11 - S (rút gọn về 1..9); Nữ: quái = S + 4 (rút gọn về 1..9)
  Nếu quái = 5: nam về Khôn (2), nữ về Cấn (8).

LƯU Ý: năm sinh tính theo năm ÂM LỊCH (mốc Lập xuân). Corpus nhận năm dương
lịch và mặc định coi là năm âm lịch tương ứng; người sinh tháng 1 - đầu
tháng 2 dương lịch cần tự trừ 1 năm. Engine phát cảnh báo về giả định này.
"""

from __future__ import annotations

from dataclasses import dataclass

from .compass import DIR_OF_QUAI, TRIGRAM_OF_DIR, group_of_dir


def digital_root(n: int) -> int:
    n = abs(int(n))
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n


def quai_so(birth_year: int, gender: str) -> int:
    """Quái số 1..9 (5 đã được quy về 2/8 theo giới tính)."""
    if gender not in ("nam", "nu"):
        raise ValueError("gender phải là 'nam' hoặc 'nu'")
    s = digital_root(birth_year)
    if gender == "nam":
        q = 11 - s
    else:
        q = s + 4
    q = digital_root(q)
    if q == 5:
        q = 2 if gender == "nam" else 8
    return q


@dataclass(frozen=True)
class Menh:
    birth_year: int
    gender: str
    quai: int           # 1..9 (không bao giờ là 5)
    dir: str            # hướng cung mệnh (khoá nội bộ)
    trigram: str        # tên quái hiển thị (Khảm, Ly, ...)
    group: str          # dong_tu | tay_tu


def cung_menh(birth_year: int, gender: str) -> Menh:
    q = quai_so(birth_year, gender)
    d = DIR_OF_QUAI[q]
    return Menh(
        birth_year=birth_year,
        gender=gender,
        quai=q,
        dir=d,
        trigram=TRIGRAM_OF_DIR[d],
        group=group_of_dir(d),
    )
