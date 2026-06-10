"""Đo mức VÊNH giữa hai trường phái trên cùng một quyết định thiết kế.

Câu hỏi chuẩn hóa: "hướng nhà này có lợi cho gia chủ không?"
- Bát Trạch trả lời theo du niên giữa cung mệnh và hướng (cát/hung).
- Huyền Không trả lời theo hướng tinh đáo cung hướng trong vận hiện hành
  (vượng/sinh = cát; 2,3,5,7 thất vận = hung; còn lại = trung tính).

Quét toàn bộ không gian cấu hình rời rạc: 24 sơn hướng x 8 cung mệnh (vận 9).
Kết quả ghi vào docs/BENCHMARK.md. Đây là đo lường ở MỨC LUẬT (rule-level);
đo trên dataset mặt bằng thật (RPLAN + lớp chú thích đồ đạc) là roadmap.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from phongthuy.batrach import CAT_STARS, STAR_LABEL, du_nien
from phongthuy.compass import DIR_LABEL, DIRS8, MOUNTAINS, TRIGRAM_OF_DIR
from phongthuy.huyenkhong import chart

VAN = 9
# Phân loại hướng tinh đáo hướng trong vận 9
HK_CAT = {9, 1}          # vượng khí, sinh khí
HK_HUNG = {2, 3, 5, 7}   # thoái tử khí / sát tinh thất vận
# 4, 6, 8: trung tính (8 là thoái khí gần, chưa coi là hung)


def bt_verdict(menh_dir: str, facing_dir: str) -> str:
    return "cat" if du_nien(menh_dir, facing_dir) in CAT_STARS else "hung"


def hk_verdict(facing_deg: float) -> tuple[str, int]:
    c = chart(VAN, facing_deg)
    star = c.huong_ban[c.facing_dir]
    if star in HK_CAT:
        return "cat", star
    if star in HK_HUNG:
        return "hung", star
    return "trung_tinh", star


def main() -> None:
    rows = []
    pair_counter: Counter[tuple[str, str]] = Counter()

    for idx, (mname, mdir, _, _) in enumerate(MOUNTAINS):
        deg = (337.5 + 15 * idx + 7.5) % 360
        hk, star = hk_verdict(deg)
        for menh_dir in DIRS8:
            bt = bt_verdict(menh_dir, mdir)
            pair_counter[(bt, hk)] += 1
            rows.append((mname, mdir, menh_dir, bt, hk, star))

    total = sum(pair_counter.values())
    agree_cat = pair_counter[("cat", "cat")]
    agree_hung = pair_counter[("hung", "hung")]
    conflict = pair_counter[("cat", "hung")] + pair_counter[("hung", "cat")]
    neutral = total - agree_cat - agree_hung - conflict

    lines = [
        "# Benchmark: mức vênh Bát Trạch vs Huyền Không (vận 9)",
        "",
        "_Sinh tự động bởi `scripts/benchmark_conflicts.py` — chạy lại bằng `make benchmark`._",
        "",
        "Câu hỏi chuẩn hóa cho cả hai trường phái: **\"hướng nhà này có lợi cho gia chủ không?\"**",
        "Quét 24 sơn hướng × 8 cung mệnh = 192 cấu hình, vận 9 (2024–2043).",
        "",
        "## Tổng hợp",
        "",
        "| Kết cục | Số cấu hình | Tỷ lệ |",
        "|---|---|---|",
        f"| Hai trường phái cùng nói **cát** | {agree_cat} | {agree_cat/total:.1%} |",
        f"| Hai trường phái cùng nói **hung** | {agree_hung} | {agree_hung/total:.1%} |",
        f"| **Xung đột trực tiếp** (cát ↔ hung) | {conflict} | {conflict/total:.1%} |",
        f"| Có một bên trung tính | {neutral} | {neutral/total:.1%} |",
        "",
        f"**Tỷ lệ xung đột trực tiếp: {conflict/total:.1%}** — hai hệ luật cùng được",
        "hành nghề rộng rãi cho ra khuyến nghị ngược nhau trên một phần đáng kể",
        "không gian cấu hình. Đây là lý do corpus mã hóa *trường phái như một tham số*",
        "thay vì chọn ngầm một trường phái như các công cụ trước đây.",
        "",
        "## Theo sơn hướng (vận 9)",
        "",
        "| Sơn hướng | Cung | Hướng tinh đáo hướng | HK đánh giá | Số mệnh BT nói cát | Xung đột với HK |",
        "|---|---|---|---|---|---|",
    ]

    for idx, (mname, mdir, _, _) in enumerate(MOUNTAINS):
        deg = (337.5 + 15 * idx + 7.5) % 360
        hk, star = hk_verdict(deg)
        bt_cat = sum(1 for d in DIRS8 if bt_verdict(d, mdir) == "cat")
        if hk == "cat":
            n_conflict = 8 - bt_cat
        elif hk == "hung":
            n_conflict = bt_cat
        else:
            n_conflict = 0
        hk_label = {"cat": "cát", "hung": "hung", "trung_tinh": "trung tính"}[hk]
        lines.append(
            f"| {mname} | {DIR_LABEL[mdir]} ({TRIGRAM_OF_DIR[mdir]}) | {star} | {hk_label} | {bt_cat}/8 | {n_conflict}/8 |"
        )

    lines += [
        "",
        "## Ghi chú phương pháp",
        "",
        "- Bát Trạch luôn chia 8 mệnh thành đúng 4 cát / 4 hung cho mọi hướng",
        "  (cấu trúc đại số của bảng du niên), nên cột 'Số mệnh BT nói cát' luôn là 4/8.",
        "- Huyền Không không phụ thuộc mệnh chủ mà phụ thuộc vận + tọa hướng,",
        "  nên xung đột là *cấu trúc*, không phải nhiễu: với mỗi hướng bị HK chê,",
        "  đúng một nửa số mệnh được Bát Trạch khuyên quay về hướng đó.",
        "- Phân loại hướng tinh: cát = {9, 1}; hung = {2, 3, 5, 7}; trung tính = {4, 6, 8}.",
        "  Đổi quy ước phân loại sẽ đổi con số, không đổi kết luận cấu trúc.",
        "",
    ]

    out = Path(__file__).resolve().parents[1] / "docs" / "BENCHMARK.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"đã ghi {out}")
    print(f"tổng {total} cấu hình — xung đột trực tiếp {conflict} ({conflict/total:.1%})")


if __name__ == "__main__":
    main()
