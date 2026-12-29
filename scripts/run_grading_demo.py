"""Command-line grading demo (no Streamlit needed): python scripts/run_grading_demo.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.grading.csv_io import export_csv
from app.grading.engine import GradingEngine
from app.grading.sample_data import SAMPLE_STUDENTS
from app.grading.analytics import summarise
from app.config.grading_policy import default_policy
from app.traffic.decision import decide
from app.traffic.simulator import PhaseConfig, TrafficSimulator

engine = GradingEngine()
print("=== Single-score explanations ===")
for s in (95, 69, 40, 39):
    r = engine.grade(s)
    print(f"{s:>3} -> {r.grade} ({r.remark}): {r.explanation}")
print("\n=== Invalid inputs ===")
for bad in (-5, 150, "abc"):
    try:
        engine.grade(bad)
    except Exception as e:
        print(f"{bad!r} rejected: {e}")
print("\n=== Sample class ===")
graded = engine.grade_many(list(SAMPLE_STUDENTS))
for g in sorted(graded, key=lambda x: x.rank):
    print(f"#{g.rank} {g.student_id} {g.name:16s} {g.score:g} -> {g.grade}")
s = summarise(graded, [b.grade for b in default_policy().bands])
print(f"\nMean {s.mean:.1f} · Median {s.median:g} · Pass {s.pass_count}/{s.count} ({s.pass_rate:.0f}%)")
print("\n=== Traffic decisions ===")
for sig in ("red", "yellow", "green", "purple"):
    d = decide(sig)
    print(f"{sig:8s} -> {d['action']}")
sim = TrafficSimulator(PhaseConfig(3, 2, 2))
print("\n=== Traffic simulation (8 ticks) ===")
for _ in range(8):
    print(sim.snapshot()["ns_lamp"], sim.snapshot()["ew_lamp"], sim.snapshot()["next_state"])
    sim.tick(2)
print("\nCSV report preview (first 3 lines):")
print("\n".join(export_csv(graded).splitlines()[:3]))
