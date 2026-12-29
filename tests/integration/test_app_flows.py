"""Integration: CSV -> engine -> analytics -> export -> traffic end-to-end."""
import pytest

from app.config.grading_policy import default_policy
from app.grading.analytics import summarise
from app.grading.csv_io import export_csv, import_csv
from app.grading.engine import GradingEngine
from app.traffic.simulator import PhaseConfig, TrafficSimulator


def test_grading_pipeline_end_to_end():
    csv_text = "student_id,name,score\nIDSL001,Ada,95\nIDSL002,Bola,61\nIDSL003,Chidi,20\n"
    records, errors = import_csv(csv_text)
    assert errors == []
    graded = GradingEngine().grade_many(records)
    summary = summarise(graded, [b.grade for b in default_policy().bands])
    assert summary.pass_rate == pytest.approx(66.666, abs=0.01)
    out = export_csv(graded)
    again, errs = import_csv(out)
    assert errs == [] and len(again) == 3


def test_traffic_long_run_never_unsafe():
    sim = TrafficSimulator(PhaseConfig(green_seconds=4, yellow_seconds=2, clearance_seconds=2))
    for _ in range(500):
        sim.tick(1)
        assert sim.is_safe()
        snap = sim.snapshot()
        assert snap["disclaimer"]
    assert len(sim.history) > 10
