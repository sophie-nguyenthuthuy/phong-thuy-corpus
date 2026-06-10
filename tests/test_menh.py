"""Cung mệnh: đối chiếu với bảng tra phổ thông."""

import pytest

from phongthuy.menh import cung_menh, quai_so


@pytest.mark.parametrize("year,gender,quai,trigram,group", [
    (1984, "nam", 7, "Đoài", "tay_tu"),
    (1984, "nu", 8, "Cấn", "tay_tu"),
    (1985, "nam", 6, "Càn", "tay_tu"),
    (1988, "nam", 3, "Chấn", "dong_tu"),
    (1990, "nam", 1, "Khảm", "dong_tu"),
    (1990, "nu", 8, "Cấn", "tay_tu"),     # quái 5 nữ -> Cấn
    (1986, "nam", 2, "Khôn", "tay_tu"),   # quái 5 nam -> Khôn
    (2000, "nam", 9, "Ly", "dong_tu"),
    (2000, "nu", 6, "Càn", "tay_tu"),
    (1992, "nu", 7, "Đoài", "tay_tu"),
])
def test_known_quai(year, gender, quai, trigram, group):
    m = cung_menh(year, gender)
    assert m.quai == quai
    assert m.trigram == trigram
    assert m.group == group


def test_never_returns_5():
    for year in range(1930, 2030):
        for gender in ("nam", "nu"):
            assert quai_so(year, gender) != 5


def test_male_sequence_decrements():
    # Quái số nam giảm 1 mỗi năm (5 được thế bằng 2)
    seq = [quai_so(y, "nam") for y in range(1984, 1993)]
    assert seq == [7, 6, 2, 4, 3, 2, 1, 9, 8]
