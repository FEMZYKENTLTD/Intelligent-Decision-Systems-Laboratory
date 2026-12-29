import pytest

from app.config.grading_policy import default_policy
from app.grading.analytics import summarise
from app.grading.csv_io import CsvImportError, export_csv, import_csv
from app.grading.engine import GradingEngine, StudentRecord

ENGINE = GradingEngine()


def graded(scores):
    recs = [StudentRecord(f"IDSL{i:03d}", f"Student {i}", s) for i, s in enumerate(scores)]
    return ENGINE.grade_many(recs)


def test_class_statistics():
    s = summarise(graded([100, 50, 0, 70]), [b.grade for b in default_policy().bands])
    assert s.count == 4 and s.mean == 55.0 and s.median == 60.0
    assert s.minimum == 0 and s.maximum == 100
    assert s.pass_count == 3 and s.fail_count == 1 and s.pass_rate == 75.0
    assert s.grade_distribution["A"] == 2 and s.grade_distribution["F"] == 1


def test_summarise_empty_raises():
    with pytest.raises(ValueError):
        summarise([], ["A", "F"])


def test_csv_export_import_roundtrip():
    g = graded([87, 42])
    text = export_csv(g)
    assert "Student 0" in text  # data-driven, no hardcoding
    assert "87" in text and ",A," in text
    records, errors = import_csv(text)
    assert errors == []
    assert [r.score for r in records] == [87.0, 42.0]


def test_csv_import_validation_and_duplicates():
    text = ("student_id,name,score\n"
            "IDSL001,Ada,80\n"
            "IDSL002,Bola,not-a-number\n"
            "IDSL001,Ada Again,90\n"
            "IDSL003,,50\n"
            "IDSL004,Chidi,150\n"
            "IDSL005,Dara,\n"
            "IDSL01,Tunde,70\n")
    records, errors = import_csv(text)
    assert [r.student_id for r in records] == ["IDSL001"]
    assert len(errors) == 6
    assert any("duplicate" in e for e in errors)
    assert any("IDSL001 format" in e for e in errors)  # IDSL01 rejected: wrong format


def test_csv_import_missing_column():
    with pytest.raises(CsvImportError):
        import_csv("name,score\nAda,80\n")
