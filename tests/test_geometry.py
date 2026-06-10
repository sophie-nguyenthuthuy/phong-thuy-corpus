from phongthuy.compass import dir8_of_bearing, mountain_index, mountain_name
from phongthuy.geometry import (
    Rect, bbox_union, faces_point, lateral_offset, rects_adjacent, sector_of_point,
)


def test_dir8():
    assert dir8_of_bearing(0) == "bac"
    assert dir8_of_bearing(44) == "dong_bac"
    assert dir8_of_bearing(90) == "dong"
    assert dir8_of_bearing(180) == "nam"
    assert dir8_of_bearing(359) == "bac"
    assert dir8_of_bearing(202.4) == "nam"
    assert dir8_of_bearing(202.6) == "tay_nam"


def test_mountains():
    assert mountain_name(mountain_index(0)) == "Tý"
    assert mountain_name(mountain_index(180)) == "Ngọ"
    assert mountain_name(mountain_index(300)) == "Tuất"
    assert mountain_name(mountain_index(315)) == "Càn"
    assert mountain_name(mountain_index(45)) == "Cấn"
    assert mountain_name(mountain_index(338)) == "Nhâm"


def test_sector_trung_cung():
    bbox = Rect(0, 0, 4, 20)
    assert sector_of_point(bbox, (2, 10)) == "trung_cung"
    assert sector_of_point(bbox, (2, 9.5)) == "trung_cung"
    assert sector_of_point(bbox, (2, 14)) == "bac"
    assert sector_of_point(bbox, (2, 2)) == "nam"      # phía -y là Nam khi north_deg=0
    assert sector_of_point(bbox, (0.7, 8.6)) == "tay_nam"
    assert sector_of_point(bbox, (3.3, 10.2)) == "dong"


def test_sector_with_rotated_north():
    bbox = Rect(0, 0, 10, 10)
    # north_deg=90: trục +y của bản vẽ chỉ về hướng Đông
    assert sector_of_point(bbox, (5, 9), north_deg=90) == "dong"


def test_adjacency():
    a = Rect(0, 0, 4, 4)
    assert rects_adjacent(a, Rect(4, 1, 2, 2))
    assert rects_adjacent(a, Rect(0, 4, 4, 2))
    assert not rects_adjacent(a, Rect(5, 0, 2, 2))
    # chỉ chạm mép 0.1m < min_shared 0.3m -> không tính là kề
    assert not rects_adjacent(a, Rect(4, 3.9, 2, 2), min_shared=0.3)


def test_lateral_offset():
    assert abs(lateral_offset((2, 0), (2, 20), 180) - 0.0) < 1e-9
    assert abs(lateral_offset((2, 0), (0.5, 20), 180) - 1.5) < 1e-9
    assert abs(lateral_offset((2, 0), (0.5, 20), 0) - 1.5) < 1e-9


def test_faces_point():
    assert faces_point((2, 9.5), 180, (2, 6))
    assert not faces_point((2, 9.5), 0, (2, 6))           # quay lưng
    assert not faces_point((2, 9.5), 180, (2, 1))          # quá xa (>4m)
    assert faces_point((2, 9.5), 180, (1.7, 8.4))          # lệch ~16 độ vẫn tính
    assert not faces_point((2, 9.5), 180, (0.2, 9.0))      # lệch quá 30 độ


def test_bbox_union():
    b = bbox_union([Rect(0, 0, 4, 6), Rect(0, 6, 1.5, 2.5), Rect(0, 10, 4, 10)])
    assert (b.x, b.y, b.w, b.h) == (0, 0, 4, 20)
