"""Bộ máy đánh giá: nạp corpus YAML, chạy vị từ, tổng hợp báo cáo.

Verdict của một luật trên một bản vẽ:
- pass: mọi đối tượng liên quan đều đạt
- fail: ít nhất một đối tượng vi phạm
- not_applicable: luật không áp dụng (sai loại công trình, thiếu dữ liệu,
  hoặc bản vẽ không có đối tượng mà luật nhắm tới)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml

from .plan import Plan
from .predicates import PREDICATES, Context, Finding

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CORPUS_DIR = REPO_ROOT / "corpus"

SEVERITIES = {"critical": 1.0, "major": 0.6, "minor": 0.3, "info": 0.1}
SCHOOLS = ["bat_trach", "hinh_the", "huyen_khong", "quy_chuan"]


@dataclass
class Rule:
    id: str
    ten: str
    name_en: str
    school: str
    severity: str
    status: str
    predicate_fn: str
    predicate_args: dict[str, Any]
    rationale_vi: str = ""
    tags: list[str] = field(default_factory=list)
    applies_to: dict[str, Any] = field(default_factory=dict)
    sources: list[dict] = field(default_factory=list)
    tests: list[dict] = field(default_factory=list)

    @property
    def weight(self) -> float:
        return SEVERITIES[self.severity]


@dataclass
class RuleResult:
    rule: Rule
    verdict: str  # pass | fail | not_applicable
    findings: list[Finding] = field(default_factory=list)
    reason: str = ""


@dataclass
class Report:
    plan: Plan
    results: list[RuleResult]
    notes: list[str] = field(default_factory=list)

    def by_school(self, school: str) -> list[RuleResult]:
        return [r for r in self.results if r.rule.school == school]

    def score(self, school: str) -> Optional[float]:
        applicable = [r for r in self.by_school(school) if r.verdict in ("pass", "fail")]
        if not applicable:
            return None
        total = sum(r.rule.weight for r in applicable)
        failed = sum(r.rule.weight for r in applicable if r.verdict == "fail")
        return round(100.0 * (1.0 - failed / total), 1)


def load_corpus(corpus_dir: Path | str = DEFAULT_CORPUS_DIR) -> list[Rule]:
    corpus_dir = Path(corpus_dir)
    rules: list[Rule] = []
    for path in sorted(corpus_dir.rglob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        for raw in doc.get("rules", []):
            rules.append(Rule(
                id=raw["id"],
                ten=raw["ten"],
                name_en=raw.get("name_en", ""),
                school=raw["school"],
                severity=raw["severity"],
                status=raw.get("status", "stable"),
                predicate_fn=raw["predicate"]["fn"],
                predicate_args=raw["predicate"].get("args", {}) or {},
                rationale_vi=raw.get("rationale_vi", ""),
                tags=raw.get("tags", []),
                applies_to=raw.get("applies_to", {}) or {},
                sources=raw.get("sources", []),
                tests=raw.get("tests", []),
            ))
    ids = [r.id for r in rules]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"trùng id luật trong corpus: {sorted(dup)}")
    return rules


def _applicability(rule: Rule, ctx: Context) -> Optional[str]:
    """None nếu áp dụng được, ngược lại trả về lý do not_applicable."""
    bts = rule.applies_to.get("building_types")
    if bts and ctx.plan.building_type not in bts:
        return f"chỉ áp dụng cho {', '.join(bts)}"
    reqs = rule.applies_to.get("requires", [])
    if "owner" in reqs and not ctx.plan.owner:
        return "thiếu thông tin năm sinh / giới tính gia chủ"
    return None


def evaluate_rule(rule: Rule, ctx: Context) -> RuleResult:
    reason = _applicability(rule, ctx)
    if reason:
        return RuleResult(rule=rule, verdict="not_applicable", reason=reason)
    fn = PREDICATES.get(rule.predicate_fn)
    if fn is None:
        raise ValueError(f"luật {rule.id} trỏ tới vị từ chưa đăng ký: {rule.predicate_fn}")
    findings = fn(ctx, **rule.predicate_args)
    if not findings:
        return RuleResult(rule=rule, verdict="not_applicable",
                          reason="bản vẽ không có đối tượng mà luật nhắm tới")
    verdict = "fail" if any(not f.ok for f in findings) else "pass"
    return RuleResult(rule=rule, verdict=verdict, findings=findings)


def evaluate(plan: Plan, rules: Optional[list[Rule]] = None,
             schools: Optional[list[str]] = None) -> Report:
    rules = rules if rules is not None else load_corpus()
    if schools:
        rules = [r for r in rules if r.school in schools]
    ctx = Context(plan=plan)
    notes = [
        "Năm sinh được coi là năm âm lịch; người sinh trước Lập xuân cần lùi 1 năm.",
        f"Tinh bàn Huyền Không lập theo vận {ctx.van}.",
        "Phân cung theo tâm hình bao từng tầng, trung cung = ô giữa lưới cửu cung.",
    ]
    results = [evaluate_rule(r, ctx) for r in rules]
    return Report(plan=plan, results=results, notes=notes)
