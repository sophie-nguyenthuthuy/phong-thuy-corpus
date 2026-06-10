from pathlib import Path

from phongthuy.engine import evaluate
from phongthuy.plan import load_plan
from phongthuy.report import to_json, to_markdown

REPO = Path(__file__).resolve().parents[1]


def test_full_evaluation_and_report():
    plan = load_plan(REPO / "examples" / "nha_ong_thuan.json")
    report = evaluate(plan)
    md = to_markdown(report)
    assert "Bát Trạch" in md
    assert "điểm" in md
    js = to_json(report)
    assert "nha_ong_thuan" in js
    # nhà thuận: điểm bát trạch phải tuyệt đối
    assert report.score("bat_trach") == 100.0
    assert report.score("hinh_the") == 100.0


def test_nghich_scores_lower():
    thuan = evaluate(load_plan(REPO / "examples" / "nha_ong_thuan.json"))
    nghich = evaluate(load_plan(REPO / "examples" / "nha_ong_nghich.json"))
    for school in ("bat_trach", "hinh_the", "quy_chuan"):
        assert nghich.score(school) < thuan.score(school)


def test_missing_owner_makes_batrach_na():
    plan = load_plan(REPO / "examples" / "can_ho_van8.json")
    report = evaluate(plan)
    bt = report.by_school("bat_trach")
    assert bt and all(r.verdict == "not_applicable" for r in bt)
    assert report.score("bat_trach") is None
