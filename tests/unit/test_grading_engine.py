import pytest

from app.config.grading_policy import GradeBand, GradingPolicy, GradingPolicyError, default_policy
from app.grading.engine import GradingEngine, InvalidScoreError, StudentRecord, validate_score


@pytest.fixture()
def engine():
    return GradingEngine()


@pytest.mark.parametrize("score,grade", [
    (0, "F"), (39, "F"), (40, "E"), (44, "E"), (45, "D"), (49, "D"),
    (50, "C"), (59, "C"), (60, "B"), (69, "B"), (70, "A"), (100, "A"),
    (85, "A"), (55, "C"),
])
def test_boundaries(engine, score, grade):
    assert engine.grade(score).grade == grade


@pytest.mark.parametrize("bad", [-1, -0.5, 100.1, 101, 150, "abc", "", "  ", None, float("nan"), True])
def test_invalid_scores_rejected(engine, bad):
    with pytest.raises(InvalidScoreError):
        engine.grade(bad)


def test_numeric_string_accepted(engine):
    assert engine.grade("72").grade == "A"
    assert validate_score(" 55 ") == 55.0


def test_explanation_is_complete(engine):
    r = engine.grade(72)
    assert r.rule_evaluated and r.boundary_text == "70-100 (A)"
    assert "72" in r.explanation and "A" in r.explanation and r.remark == "Excellent"
    assert r.passed is True
    assert engine.grade(30).passed is False


def test_multiple_records_and_ranking(engine):
    recs = [StudentRecord("IDSL001", "Ada", 80), StudentRecord("IDSL002", "Bola", 80), StudentRecord("IDSL003", "Chidi", 50)]
    graded = engine.grade_many(recs)
    ranks = {g.student_id: g.rank for g in graded}
    assert ranks == {"IDSL001": 1, "IDSL002": 1, "IDSL003": 3}  # competition ranking


def test_custom_boundaries():
    policy = GradingPolicy.from_bounds(
        [("A", 80, "Excellent"), ("B", 65, "Good"), ("C", 50, "Fair"), ("F", 0, "Fail")],
        pass_grade_min=50)
    custom = GradingEngine(policy)
    assert custom.grade(72).grade == "B"
    assert custom.grade(80).grade == "A"
    assert custom.grade(49).grade == "F"


def test_policy_validation_rejects_gaps_and_overlaps():
    with pytest.raises(GradingPolicyError):
        GradingPolicy(bands=[GradeBand("A", 70, 100, "Excellent"), GradeBand("F", 0, 60, "Fail")])
    with pytest.raises(GradingPolicyError):
        GradingPolicy(bands=[GradeBand("A", 70, 100, "Excellent"), GradeBand("F", 0, 75, "Fail")])
    with pytest.raises(GradingPolicyError):
        GradingPolicy(bands=[GradeBand("A", 70, 90, "Excellent"), GradeBand("F", 0, 69, "Fail")])  # gap at top
    with pytest.raises(GradingPolicyError):
        GradingPolicy(bands=[GradeBand("A", 70, 100, "X"), GradeBand("A", 0, 69, "Y")])  # duplicate label


def test_default_policy_valid():
    pol = default_policy()
    assert [b.grade for b in pol.bands] == ["F", "E", "D", "C", "B", "A"]  # sorted ascending


def test_student_id_format_is_enforced():
    # Correct format: uppercase letters + exactly three digits (IDSL001).
    assert StudentRecord("IDSL001", "Ada", 80).student_id == "IDSL001"
    assert StudentRecord("IDSL015", "Bola", 80).student_id == "IDSL015"
    # IDSL01 (two digits) and every other malformed ID must be rejected.
    for bad in ["IDSL01", "IDSL0001", "IDSL1", "idsl001", "Idsl001", "S1", "IDSL 001", "IDSL-001", "", "001"]:
        with pytest.raises(ValueError):
            StudentRecord(bad, "Ada", 80)
