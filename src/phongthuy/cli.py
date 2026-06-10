"""CLI: phongthuy check | rules | menh | chart"""

from __future__ import annotations

import argparse
import sys

from .engine import SCHOOLS, load_corpus, evaluate
from .huyenkhong import chart as hk_chart
from .menh import cung_menh
from .plan import load_plan
from .report import to_json, to_markdown


def cmd_check(args: argparse.Namespace) -> int:
    plan = load_plan(args.plan)
    schools = args.schools.split(",") if args.schools else None
    report = evaluate(plan, schools=schools)
    print(to_json(report) if args.json else to_markdown(report))
    if args.strict:
        return 1 if any(r.verdict == "fail" for r in report.results) else 0
    return 0


def cmd_rules(args: argparse.Namespace) -> int:
    rules = load_corpus()
    for r in rules:
        if args.school and r.school != args.school:
            continue
        src = r.sources[0]["ref"] if r.sources else "?"
        print(f"{r.id:8s} [{r.school:11s}] {r.severity:8s} {r.ten}  ({src})")
    return 0


def cmd_menh(args: argparse.Namespace) -> int:
    m = cung_menh(args.year, args.gender)
    group = "Đông tứ mệnh" if m.group == "dong_tu" else "Tây tứ mệnh"
    print(f"{args.gender} {args.year} (năm âm lịch) → quái {m.quai} - {m.trigram} ({group})")
    return 0


def cmd_chart(args: argparse.Namespace) -> int:
    c = hk_chart(args.van, args.facing)
    print(f"Vận {c.van} — tọa {c.sitting_mountain} hướng {c.facing_mountain} ({c.facing_deg:.1f}°)")
    grid = [["dong_nam", "nam", "tay_nam"], ["dong", "center", "tay"], ["dong_bac", "bac", "tay_bac"]]
    for row in grid:
        cells = []
        for pal in row:
            s, h, v = c.son_ban[pal], c.huong_ban[pal], c.van_ban[pal]
            cells.append(f"{s} {h} / {v}")
        print(" | ".join(f"{cell:9s}" for cell in cells))
    print("(mỗi ô: sơn hướng / vận — hàng trên là phía Nam nếu hướng nhà chính Nam)")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="phongthuy",
                                description="Corpus luật phong thủy + quy chuẩn VN kiểm tra được bằng máy")
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("check", help="kiểm tra một bản vẽ JSON")
    pc.add_argument("plan")
    pc.add_argument("--schools", help=f"lọc trường phái, ví dụ: {','.join(SCHOOLS)}")
    pc.add_argument("--json", action="store_true")
    pc.add_argument("--strict", action="store_true", help="exit 1 nếu có luật fail")
    pc.set_defaults(fn=cmd_check)

    pr = sub.add_parser("rules", help="liệt kê luật trong corpus")
    pr.add_argument("--school")
    pr.set_defaults(fn=cmd_rules)

    pm = sub.add_parser("menh", help="tra cung mệnh")
    pm.add_argument("year", type=int)
    pm.add_argument("gender", choices=["nam", "nu"])
    pm.set_defaults(fn=cmd_menh)

    ph = sub.add_parser("chart", help="lập tinh bàn huyền không")
    ph.add_argument("--van", type=int, default=9)
    ph.add_argument("--facing", type=float, required=True, help="phương vị hướng nhà (độ)")
    ph.set_defaults(fn=cmd_chart)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
