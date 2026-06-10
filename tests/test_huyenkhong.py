"""Tinh bàn Huyền Không: đối chiếu các cách cục đã công bố.

- Vận 8 tọa Tý hướng Ngọ: song tinh đáo hướng (8,8 tại cung Ly).
- Vận 8 tọa Thìn hướng Tuất: thượng sơn hạ thủy.
- Vận 9: cả 24 sơn đều là song tinh đáo hướng hoặc song tinh đáo tọa
  (đặc tính đã công bố của vận 9 — dùng làm integration test).
"""

from phongthuy.compass import MOUNTAINS
from phongthuy.huyenkhong import chart, fly, thuong_son_ha_thuy, vuong_huong, vuong_son


def test_fly_forward():
    assert fly(5) == {
        "center": 5, "tay_bac": 6, "tay": 7, "dong_bac": 8, "nam": 9,
        "bac": 1, "tay_nam": 2, "dong": 3, "dong_nam": 4,
    }


def test_fly_reverse():
    assert fly(5, reverse=True)["tay_bac"] == 4
    assert fly(1, reverse=True)["dong_nam"] == 2  # 1 -> 9 8 7 6 5 4 3 2


def test_van8_ty_son_ngo_huong():
    # Tọa Tý hướng Ngọ (hướng 180°), vận 8: song tinh đáo hướng tại Ly
    c = chart(8, 180)
    assert c.facing_mountain == "Ngọ"
    assert c.sitting_mountain == "Tý"
    assert c.stars("nam") == (8, 8, 3)   # sơn 8, hướng 8, vận 3
    assert c.stars("bac") == (9, 7, 4)
    assert vuong_huong(c)
    assert not thuong_son_ha_thuy(c)


def test_van8_thin_son_tuat_huong_la_thuong_son_ha_thuy():
    # Vận 8 tọa Thìn hướng Tuất (300°) — cách thượng sơn hạ thủy kinh điển
    c = chart(8, 300)
    assert c.facing_mountain == "Tuất"
    assert c.sitting_mountain == "Thìn"
    assert thuong_son_ha_thuy(c)
    assert not vuong_huong(c)
    assert not vuong_son(c)


def test_van9_ty_huong_vuong():
    # Vận 9 tọa Ngọ hướng Tý: hướng tinh 9 đáo cung Khảm
    c = chart(9, 0)
    assert c.facing_mountain == "Tý"
    assert c.huong_ban["bac"] == 9
    assert vuong_huong(c)


def test_van9_all_mountains_song_tinh():
    # Đặc tính vận 9: mọi tọa hướng đều song tinh đáo hướng hoặc đáo tọa
    for idx in range(24):
        deg = (337.5 + 15 * idx + 7.5) % 360  # tâm mỗi sơn
        c = chart(9, deg)
        son_h, huong_h, _ = c.stars(c.facing_dir)
        son_t, huong_t, _ = c.stars(c.sitting_dir)
        dao_huong = son_h == 9 and huong_h == 9
        dao_toa = son_t == 9 and huong_t == 9
        assert dao_huong or dao_toa, f"sơn {MOUNTAINS[idx][0]} không song tinh"


def test_chart_layers_are_permutations():
    for van in range(1, 10):
        for deg in (0, 45, 100, 200, 300):
            c = chart(van, deg)
            for layer in (c.van_ban, c.son_ban, c.huong_ban):
                assert sorted(layer.values()) == list(range(1, 10))
