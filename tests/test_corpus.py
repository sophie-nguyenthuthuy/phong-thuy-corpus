"""Kiểm tra chất lượng corpus + chạy toàn bộ test case khai báo trong luật.

Mọi luật PHẢI có: nguồn trích dẫn, ít nhất một test case, severity hợp lệ,
vị từ đã đăng ký. Test case của luật được chạy thật trên các bản vẽ mẫu
trong examples/ và đối chiếu verdict.
"""

from pathlib import Path

import pytest

from phongthuy.engine import SEVERITIES, evaluate_rule, load_corpus
from phongthuy.plan import load_plan
from phongthuy.predicates import PREDICATES, Context

REPO = Path(__file__).resolve().parents[1]
RULES = load_corpus()
FIXTURE_DIR = REPO / "examples"

_plans = {}


def plan_ctx(name: str) -> Context:
    if name not in _plans:
        _plans[name] = load_plan(FIXTURE_DIR / f"{name}.json")
    return Context(plan=_plans[name])


def test_corpus_not_empty():
    assert len(RULES) >= 30


@pytest.mark.parametrize("rule", RULES, ids=lambda r: r.id)
def test_rule_metadata(rule):
    assert rule.id and rule.ten and rule.school
    assert rule.severity in SEVERITIES
    assert rule.status in ("stable", "needs_review", "draft")
    assert rule.predicate_fn in PREDICATES, f"vị từ chưa đăng ký: {rule.predicate_fn}"
    assert rule.sources, f"{rule.id} thiếu nguồn trích dẫn"
    for s in rule.sources:
        assert s.get("type") in ("classical", "folk", "regulation", "standard", "academic")
        assert s.get("ref")
    assert rule.tests, f"{rule.id} thiếu test case"


@pytest.mark.parametrize(
    "rule,case",
    [(r, t) for r in RULES for t in r.tests],
    ids=lambda x: x.id if hasattr(x, "id") else f"{x['fixture']}={x['expect']}",
)
def test_rule_cases(rule, case):
    ctx = plan_ctx(case["fixture"])
    result = evaluate_rule(rule, ctx)
    assert result.verdict == case["expect"], (
        f"{rule.id} trên {case['fixture']}: muốn {case['expect']}, "
        f"được {result.verdict} — "
        + "; ".join(f"{f.target}: {f.detail}" for f in result.findings)
    )


def test_all_fixture_files_load():
    for p in FIXTURE_DIR.glob("*.json"):
        load_plan(p)
