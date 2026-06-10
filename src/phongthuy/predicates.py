"""Thư viện vị từ (predicate) — phần thực thi của các luật trong corpus.

Mỗi luật YAML trỏ tới một vị từ qua `predicate.fn` + `predicate.args`.
Vị từ nhận Context và trả về danh sách Finding; danh sách rỗng nghĩa là
luật không áp dụng được trên bản vẽ này (thiếu đối tượng).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

from . import batrach, huyenkhong
from .batrach import CAT_STARS, HUNG_STARS, STAR_LABEL
from .compass import DIR_LABEL, dir8_of_bearing, group_of_dir, opposite_dir
from .geometry import dist, faces_point, lateral_offset, rects_adjacent, sector_of_point
from .menh import Menh, cung_menh
from .plan import Door, Fixture, Plan, Room


@dataclass
class Finding:
    ok: bool
    target: str
    detail: str


@dataclass
class Context:
    plan: Plan
    _menh: Optional[Menh] = None
    _chart: Optional[huyenkhong.Chart] = None
    notes: list[str] = field(default_factory=list)

    @property
    def van(self) -> int:
        return self.plan.van or huyenkhong.CURRENT_VAN

    @property
    def menh(self) -> Optional[Menh]:
        if self._menh is None and self.plan.owner:
            self._menh = cung_menh(self.plan.owner.birth_year, self.plan.owner.gender)
        return self._menh

    @property
    def chart(self) -> huyenkhong.Chart:
        if self._chart is None:
            self._chart = huyenkhong.chart(self.van, self.plan.facing_deg)
        return self._chart

    def sector_of(self, pos: tuple[float, float], level: int) -> str:
        return sector_of_point(self.plan.level_bbox(level), pos, self.plan.north_deg)


PREDICATES: dict[str, Callable] = {}


def predicate(name: str):
    def wrap(fn):
        PREDICATES[name] = fn
        return fn
    return wrap


def _star_vi(star: str) -> str:
    return STAR_LABEL[star]


def _sector_vi(s: str) -> str:
    return DIR_LABEL[s]


# ---------------------------------------------------------------------------
# Bát Trạch
# ---------------------------------------------------------------------------

@predicate("bt_cua_chinh_huong_cat")
def bt_cua_chinh_huong_cat(ctx: Context, stars_ok: list[str] | None = None) -> list[Finding]:
    if not ctx.menh:
        return []
    ok_set = set(stars_ok) if stars_ok else CAT_STARS
    out = []
    for door in ctx.plan.doors_of_type("cua_chinh"):
        d8 = dir8_of_bearing(door.facing_deg)
        star = batrach.du_nien(ctx.menh.dir, d8)
        out.append(Finding(
            ok=star in ok_set,
            target=door.id,
            detail=f"cửa chính hướng {_sector_vi(d8)} = {_star_vi(star)} với mệnh {ctx.menh.trigram}",
        ))
    return out


def _toa_finding(ctx: Context, label: str, sector: str, want: str) -> Finding:
    if sector == "trung_cung":
        return Finding(False, label, f"{label} phạm trung cung (không xét cát hung)")
    star = batrach.du_nien(ctx.menh.dir, sector)
    in_want = star in (HUNG_STARS if want == "hung" else CAT_STARS)
    return Finding(
        ok=in_want,
        target=label,
        detail=f"tọa cung {_sector_vi(sector)} = {_star_vi(star)} (yêu cầu cung {'hung' if want == 'hung' else 'cát'})",
    )


@predicate("bt_fixture_toa")
def bt_fixture_toa(ctx: Context, fixture_type: str, want: str) -> list[Finding]:
    if not ctx.menh:
        return []
    out = []
    for f in ctx.plan.fixtures_of_type(fixture_type):
        sector = ctx.sector_of(f.pos, f.level)
        out.append(_toa_finding(ctx, f.id, sector, want))
    return out


@predicate("bt_room_toa")
def bt_room_toa(ctx: Context, room_type: str, want: str) -> list[Finding]:
    if not ctx.menh:
        return []
    out = []
    for r in (rr for rr in ctx.plan.rooms if rr.type == room_type):
        sector = ctx.sector_of(r.rect.center, r.level)
        out.append(_toa_finding(ctx, r.id, sector, want))
    return out


@predicate("bt_fixture_huong")
def bt_fixture_huong(ctx: Context, fixture_type: str, want: str = "cat") -> list[Finding]:
    if not ctx.menh:
        return []
    out = []
    for f in ctx.plan.fixtures_of_type(fixture_type):
        if f.facing_deg is None:
            continue
        d8 = dir8_of_bearing(f.facing_deg)
        star = batrach.du_nien(ctx.menh.dir, d8)
        in_want = star in (CAT_STARS if want == "cat" else HUNG_STARS)
        out.append(Finding(
            ok=in_want,
            target=f.id,
            detail=f"hướng {_sector_vi(d8)} = {_star_vi(star)} (yêu cầu hướng {'cát' if want == 'cat' else 'hung'})",
        ))
    return out


@predicate("bt_trach_menh_hop")
def bt_trach_menh_hop(ctx: Context) -> list[Finding]:
    if not ctx.menh:
        return []
    toa = dir8_of_bearing((ctx.plan.facing_deg + 180) % 360)
    trach_group = group_of_dir(toa)
    label = "Đông tứ trạch" if trach_group == "dong_tu" else "Tây tứ trạch"
    menh_label = "Đông tứ mệnh" if ctx.menh.group == "dong_tu" else "Tây tứ mệnh"
    return [Finding(
        ok=trach_group == ctx.menh.group,
        target="trach",
        detail=f"nhà tọa {_sector_vi(toa)} ({label}) — chủ {menh_label}",
    )]


# ---------------------------------------------------------------------------
# Hình thế (loan đầu) + kiêng kỵ dân gian
# ---------------------------------------------------------------------------

@predicate("ht_doors_not_aligned")
def ht_doors_not_aligned(ctx: Context, a: str = "cua_chinh", b: str = "cua_hau", tol: float = 0.6) -> list[Finding]:
    out = []
    for da in ctx.plan.doors_of_type(a):
        for db in ctx.plan.doors_of_type(b):
            if da.level != db.level:
                continue
            off = lateral_offset(da.pos, db.pos, da.facing_deg, ctx.plan.north_deg)
            out.append(Finding(
                ok=off > tol,
                target=f"{da.id}~{db.id}",
                detail=f"lệch ngang {off:.2f} m (ngưỡng {tol} m)",
            ))
    return out


@predicate("ht_fixture_not_facing")
def ht_fixture_not_facing(
    ctx: Context,
    fixture_type: str,
    target_door_type: Optional[str] = None,
    target_fixture_type: Optional[str] = None,
    max_dist: float = 4.0,
    angle_tol: float = 30.0,
    same_room: bool = False,
) -> list[Finding]:
    out = []
    for f in ctx.plan.fixtures_of_type(fixture_type):
        if f.facing_deg is None:
            continue
        targets: list[tuple[str, tuple[float, float], int, Optional[str]]] = []
        if target_door_type:
            for d in ctx.plan.doors_of_type(target_door_type):
                targets.append((d.id, d.pos, d.level, d.room))
        if target_fixture_type:
            for g in ctx.plan.fixtures_of_type(target_fixture_type):
                room = ctx.plan.room_of_fixture(g)
                targets.append((g.id, g.pos, g.level, room.id if room else None))
        f_room = ctx.plan.room_of_fixture(f)
        for tid, tpos, tlevel, troom in targets:
            if tlevel != f.level:
                continue
            if same_room and f_room and troom and f_room.id != troom:
                continue
            hit = faces_point(f.pos, f.facing_deg, tpos, ctx.plan.north_deg, max_dist, angle_tol)
            out.append(Finding(
                ok=not hit,
                target=f"{f.id}~{tid}",
                detail=("nhìn thẳng vào nhau" if hit else "không đối diện trực tiếp"),
            ))
    return out


@predicate("ht_fixture_attr")
def ht_fixture_attr(ctx: Context, fixture_type: str, attr: str, bad_value: bool = True) -> list[Finding]:
    out = []
    for f in ctx.plan.fixtures_of_type(fixture_type):
        val = bool(f.attrs.get(attr, False))
        out.append(Finding(
            ok=val != bad_value,
            target=f.id,
            detail=f"thuộc tính {attr} = {val}",
        ))
    return out


@predicate("ht_fixture_room_not_adjacent")
def ht_fixture_room_not_adjacent(
    ctx: Context, fixture_type: str, room_type: str, also_attr: Optional[str] = None
) -> list[Finding]:
    out = []
    for f in ctx.plan.fixtures_of_type(fixture_type):
        room = ctx.plan.room_of_fixture(f)
        bad_reasons = []
        if room:
            for other in ctx.plan.rooms:
                if other.type == room_type and other.level == room.level and other.id != room.id:
                    if rects_adjacent(room.rect, other.rect):
                        bad_reasons.append(f"kề {other.id}")
        if also_attr and bool(f.attrs.get(also_attr, False)):
            bad_reasons.append(f"{also_attr} = true")
        out.append(Finding(
            ok=not bad_reasons,
            target=f.id,
            detail="; ".join(bad_reasons) if bad_reasons else "không tiếp giáp",
        ))
    return out


@predicate("ht_not_in_trung_cung")
def ht_not_in_trung_cung(
    ctx: Context, fixture_type: Optional[str] = None, room_type: Optional[str] = None
) -> list[Finding]:
    out = []
    if fixture_type:
        for f in ctx.plan.fixtures_of_type(fixture_type):
            sector = ctx.sector_of(f.pos, f.level)
            out.append(Finding(
                ok=sector != "trung_cung",
                target=f.id,
                detail=f"tọa cung {_sector_vi(sector)}",
            ))
    if room_type:
        for r in (rr for rr in ctx.plan.rooms if rr.type == room_type):
            sector = ctx.sector_of(r.rect.center, r.level)
            out.append(Finding(
                ok=sector != "trung_cung",
                target=r.id,
                detail=f"tâm phòng thuộc cung {_sector_vi(sector)}",
            ))
    return out


@predicate("ht_bed_not_aligned_room_door")
def ht_bed_not_aligned_room_door(ctx: Context, tol: float = 0.6) -> list[Finding]:
    out = []
    for bed in ctx.plan.fixtures_of_type("giuong"):
        room = ctx.plan.room_of_fixture(bed)
        if not room:
            continue
        for d in ctx.plan.doors:
            if d.level != bed.level or d.type not in ("cua_phong", "khac"):
                continue
            if d.room != room.id and not room.rect.contains(d.pos, eps=0.05):
                continue
            off = lateral_offset(d.pos, bed.pos, d.facing_deg, ctx.plan.north_deg)
            out.append(Finding(
                ok=off > tol,
                target=f"{bed.id}~{d.id}",
                detail=f"lệch ngang so với trục cửa {off:.2f} m (ngưỡng {tol} m)",
            ))
    return out


@predicate("ht_stairs_not_aligned_main_door")
def ht_stairs_not_aligned_main_door(ctx: Context, tol: float = 0.6) -> list[Finding]:
    out = []
    for door in ctx.plan.doors_of_type("cua_chinh"):
        for st in ctx.plan.fixtures_of_type("cau_thang"):
            if st.level != door.level:
                continue
            off = lateral_offset(door.pos, st.pos, door.facing_deg, ctx.plan.north_deg)
            out.append(Finding(
                ok=off > tol,
                target=f"{st.id}~{door.id}",
                detail=f"lệch ngang {off:.2f} m (ngưỡng {tol} m)",
            ))
    return out


@predicate("ht_altar_on_top_level")
def ht_altar_on_top_level(ctx: Context) -> list[Finding]:
    out = []
    top = ctx.plan.top_level()
    for f in ctx.plan.fixtures_of_type("ban_tho"):
        out.append(Finding(
            ok=f.level == top,
            target=f.id,
            detail=f"bàn thờ ở tầng {f.level}, tầng cao nhất là {top}",
        ))
    return out


# ---------------------------------------------------------------------------
# Huyền Không phi tinh
# ---------------------------------------------------------------------------

@predicate("hk_vuong_huong")
def hk_vuong_huong(ctx: Context) -> list[Finding]:
    c = ctx.chart
    star = c.huong_ban[c.facing_dir]
    return [Finding(
        ok=star == c.van,
        target="huong",
        detail=f"vận {c.van}, tọa {c.sitting_mountain} hướng {c.facing_mountain}: "
               f"hướng tinh {star} tại cung hướng",
    )]


@predicate("hk_vuong_son")
def hk_vuong_son(ctx: Context) -> list[Finding]:
    c = ctx.chart
    star = c.son_ban[c.sitting_dir]
    return [Finding(
        ok=star == c.van,
        target="toa",
        detail=f"vận {c.van}: sơn tinh {star} tại cung tọa",
    )]


@predicate("hk_khong_thuong_son_ha_thuy")
def hk_khong_thuong_son_ha_thuy(ctx: Context) -> list[Finding]:
    c = ctx.chart
    bad = huyenkhong.thuong_son_ha_thuy(c)
    return [Finding(
        ok=not bad,
        target="trach",
        detail=f"sơn tinh tại hướng = {c.son_ban[c.facing_dir]}, "
               f"hướng tinh tại tọa = {c.huong_ban[c.sitting_dir]} (vận {c.van})",
    )]


def _hk_target_positions(ctx: Context, target: str):
    if target == "cua_chinh":
        return [(d.id, d.pos, d.level) for d in ctx.plan.doors_of_type("cua_chinh")]
    return [(f.id, f.pos, f.level) for f in ctx.plan.fixtures_of_type(target)]


@predicate("hk_tranh_sao")
def hk_tranh_sao(ctx: Context, target: str, stars: list[int], layers: list[str] | None = None) -> list[Finding]:
    layers = layers or ["huong", "son"]
    c = ctx.chart
    out = []
    for tid, pos, level in _hk_target_positions(ctx, target):
        sector = ctx.sector_of(pos, level)
        if sector == "trung_cung":
            continue
        hit = []
        if "huong" in layers and c.huong_ban[sector] in stars:
            hit.append(f"hướng tinh {c.huong_ban[sector]}")
        if "son" in layers and c.son_ban[sector] in stars:
            hit.append(f"sơn tinh {c.son_ban[sector]}")
        out.append(Finding(
            ok=not hit,
            target=tid,
            detail=f"cung {_sector_vi(sector)}: " + (", ".join(hit) if hit else
                   f"sơn {c.son_ban[sector]} / hướng {c.huong_ban[sector]}"),
        ))
    return out


@predicate("hk_tranh_25_dong_cung")
def hk_tranh_25_dong_cung(ctx: Context, targets: list[str]) -> list[Finding]:
    c = ctx.chart
    bad_palaces = {p for p in c.son_ban if p != "center" and {c.son_ban[p], c.huong_ban[p]} == {2, 5}}
    out = []
    for t in targets:
        for tid, pos, level in _hk_target_positions(ctx, t):
            sector = ctx.sector_of(pos, level)
            out.append(Finding(
                ok=sector not in bad_palaces,
                target=tid,
                detail=f"cung {_sector_vi(sector)}"
                       + (" có tổ hợp 2-5" if sector in bad_palaces else ""),
            ))
    return out


# ---------------------------------------------------------------------------
# Quy chuẩn / tiêu chuẩn xây dựng
# ---------------------------------------------------------------------------

@predicate("qc_room_min_area")
def qc_room_min_area(ctx: Context, room_type: str, min_m2: float) -> list[Finding]:
    out = []
    for r in (rr for rr in ctx.plan.rooms if rr.type == room_type):
        out.append(Finding(
            ok=r.rect.area >= min_m2,
            target=r.id,
            detail=f"diện tích {r.rect.area:.1f} m² (tối thiểu {min_m2} m²)",
        ))
    return out


@predicate("qc_unit_min_total_area")
def qc_unit_min_total_area(ctx: Context, min_m2: float) -> list[Finding]:
    total = sum(r.rect.area for r in ctx.plan.rooms)
    return [Finding(
        ok=total >= min_m2,
        target="can_ho",
        detail=f"tổng diện tích sử dụng {total:.1f} m² (tối thiểu {min_m2} m²)",
    )]


@predicate("qc_room_min_clear_height")
def qc_room_min_clear_height(ctx: Context, room_types: list[str], min_m: float) -> list[Finding]:
    out = []
    for r in (rr for rr in ctx.plan.rooms if rr.type in room_types):
        h = ctx.plan.clear_height(r)
        if h is None:
            continue
        out.append(Finding(
            ok=h >= min_m,
            target=r.id,
            detail=f"chiều cao thông thủy {h:.2f} m (tối thiểu {min_m} m)",
        ))
    return out


@predicate("qc_stairs_min_width")
def qc_stairs_min_width(ctx: Context, min_m: float) -> list[Finding]:
    out = []
    for st in ctx.plan.fixtures_of_type("cau_thang"):
        w = st.attrs.get("width_m")
        if w is None:
            continue
        out.append(Finding(
            ok=float(w) >= min_m,
            target=st.id,
            detail=f"bề rộng vế thang {w} m (tối thiểu {min_m} m)",
        ))
    return out


@predicate("qc_ground_floor_min_height")
def qc_ground_floor_min_height(ctx: Context, min_m: float = 3.6, mezzanine_min_m: float = 2.7) -> list[Finding]:
    if 0 not in ctx.plan.levels:
        return []
    h = ctx.plan.default_clear_height_m.get(0)
    if h is None:
        return []
    need = mezzanine_min_m if ctx.plan.has_mezzanine else min_m
    return [Finding(
        ok=h >= need,
        target="tang_tret",
        detail=f"thông thủy tầng trệt {h:.2f} m (tối thiểu {need} m"
               + (", có lửng" if ctx.plan.has_mezzanine else "") + ")",
    )]


@predicate("qc_max_floors")
def qc_max_floors(ctx: Context, max_default: int = 6, max_narrow_alley: int = 4, alley_threshold_m: float = 6.0) -> list[Finding]:
    limit = max_default
    note = ""
    if ctx.plan.alley_width_m is not None and ctx.plan.alley_width_m < alley_threshold_m:
        limit = max_narrow_alley
        note = f" (hẻm rộng {ctx.plan.alley_width_m} m < {alley_threshold_m} m)"
    return [Finding(
        ok=ctx.plan.floors <= limit,
        target="so_tang",
        detail=f"{ctx.plan.floors} tầng, giới hạn {limit} tầng{note}",
    )]


@predicate("qc_room_requires_window")
def qc_room_requires_window(ctx: Context, room_type: str) -> list[Finding]:
    out = []
    for r in (rr for rr in ctx.plan.rooms if rr.type == room_type):
        has = bool(r.attrs.get("window", False))
        out.append(Finding(
            ok=has,
            target=r.id,
            detail="có cửa sổ / chiếu sáng tự nhiên" if has else "không có chiếu sáng tự nhiên",
        ))
    return out
