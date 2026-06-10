"""Du niên Bát Trạch: đối chiếu bảng chuẩn Khảm / Càn / Chấn."""

from phongthuy.batrach import CAT_STARS, HUNG_STARS, du_nien, star_map
from phongthuy.compass import DIRS8

KHAM_TABLE = {
    "dong_nam": "sinh_khi", "dong": "thien_y", "nam": "dien_nien", "bac": "phuc_vi",
    "tay_nam": "tuyet_menh", "dong_bac": "ngu_quy", "tay_bac": "luc_sat", "tay": "hoa_hai",
}

CAN_TABLE = {  # mệnh Càn (Tây tứ)
    "tay": "sinh_khi", "dong_bac": "thien_y", "tay_nam": "dien_nien", "tay_bac": "phuc_vi",
    "nam": "tuyet_menh", "dong": "ngu_quy", "bac": "luc_sat", "dong_nam": "hoa_hai",
}

CHAN_TABLE = {  # mệnh Chấn (Đông tứ)
    "nam": "sinh_khi", "bac": "thien_y", "dong_nam": "dien_nien", "dong": "phuc_vi",
    "tay": "tuyet_menh", "tay_bac": "ngu_quy", "dong_bac": "luc_sat", "tay_nam": "hoa_hai",
}


def test_kham_table():
    assert star_map("bac") == KHAM_TABLE


def test_can_table():
    assert star_map("tay_bac") == CAN_TABLE


def test_chan_table():
    assert star_map("dong") == CHAN_TABLE


def test_each_menh_has_8_distinct_stars():
    for menh in DIRS8:
        stars = set(star_map(menh).values())
        assert stars == CAT_STARS | HUNG_STARS


def test_symmetry():
    # Du niên đối xứng: sao(a,b) == sao(b,a)
    for a in DIRS8:
        for b in DIRS8:
            assert du_nien(a, b) == du_nien(b, a)
