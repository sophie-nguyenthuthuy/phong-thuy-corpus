"""Xuất báo cáo Markdown / JSON."""

from __future__ import annotations

import json

from .engine import SCHOOLS, Report

SCHOOL_LABEL = {
    "bat_trach": "Bát Trạch",
    "hinh_the": "Hình thế / kiêng kỵ",
    "huyen_khong": "Huyền Không phi tinh",
    "quy_chuan": "Quy chuẩn - tiêu chuẩn XD",
}

VERDICT_ICON = {"pass": "✅", "fail": "❌", "not_applicable": "·"}


def to_markdown(report: Report) -> str:
    plan = report.plan
    lines = [f"# Báo cáo kiểm tra: {plan.id}", ""]
    lines.append(f"- Loại công trình: `{plan.building_type}` — hướng nhà {plan.facing_deg:.0f}°")
    if plan.owner:
        from .menh import cung_menh
        m = cung_menh(plan.owner.birth_year, plan.owner.gender)
        group = "Đông tứ mệnh" if m.group == "dong_tu" else "Tây tứ mệnh"
        lines.append(f"- Gia chủ: {plan.owner.gender} {plan.owner.birth_year} → mệnh {m.trigram} ({group})")
    lines.append("")

    for school in SCHOOLS:
        results = report.by_school(school)
        if not results:
            continue
        score = report.score(school)
        score_txt = f" — điểm {score}/100" if score is not None else ""
        lines.append(f"## {SCHOOL_LABEL[school]}{score_txt}")
        lines.append("")
        lines.append("| Luật | Kết quả | Mức độ | Chi tiết |")
        lines.append("|---|---|---|---|")
        for r in results:
            icon = VERDICT_ICON[r.verdict]
            if r.verdict == "not_applicable":
                detail = r.reason
            else:
                bad = [f for f in r.findings if not f.ok]
                shown = bad if bad else r.findings[:1]
                detail = "; ".join(f"{f.target}: {f.detail}" for f in shown)
            lines.append(f"| {r.rule.id} {r.rule.ten} | {icon} {r.verdict} | {r.rule.severity} | {detail} |")
        lines.append("")

    lines.append("## Ghi chú phương pháp")
    for n in report.notes:
        lines.append(f"- {n}")
    lines.append("")
    lines.append("> Báo cáo sinh tự động từ corpus luật mở; không thay thế tư vấn chuyên môn.")
    return "\n".join(lines)


def to_json(report: Report) -> str:
    out = {
        "plan": report.plan.id,
        "building_type": report.plan.building_type,
        "facing_deg": report.plan.facing_deg,
        "scores": {s: report.score(s) for s in SCHOOLS},
        "notes": report.notes,
        "results": [
            {
                "rule": r.rule.id,
                "ten": r.rule.ten,
                "school": r.rule.school,
                "severity": r.rule.severity,
                "verdict": r.verdict,
                "reason": r.reason,
                "findings": [
                    {"ok": f.ok, "target": f.target, "detail": f.detail} for f in r.findings
                ],
            }
            for r in report.results
        ],
    }
    return json.dumps(out, ensure_ascii=False, indent=2)
