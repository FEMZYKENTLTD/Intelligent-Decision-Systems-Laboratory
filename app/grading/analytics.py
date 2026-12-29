"""Class-performance analytics for the grading module (NumPy-backed)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.grading.engine import GradedStudent


@dataclass(frozen=True)
class ClassSummary:
    count: int
    mean: float
    median: float
    std_dev: float  # population stdev; 0.0 for n < 2
    minimum: float
    maximum: float
    pass_count: int
    fail_count: int
    pass_rate: float  # percent
    grade_distribution: dict[str, int]  # grade -> count, policy order


def simulate_distribution_base(grades_order: list[str]) -> dict[str, int]:
    return {g: 0 for g in grades_order}


def summarise(students: list[GradedStudent], grades_order: list[str]) -> ClassSummary:
    if not students:
        raise ValueError("Cannot summarise an empty class.")
    scores = np.array([s.score for s in students], dtype=float)
    dist = simulate_distribution_base(grades_order)
    for s in students:
        dist[s.grade] = dist.get(s.grade, 0) + 1
    passes = sum(1 for s in students if s.passed)
    return ClassSummary(
        count=len(students),
        mean=float(np.mean(scores)),
        median=float(np.median(scores)),
        std_dev=float(np.std(scores, ddof=0)) if len(scores) > 1 else 0.0,
        minimum=float(np.min(scores)),
        maximum=float(np.max(scores)),
        pass_count=passes,
        fail_count=len(students) - passes,
        pass_rate=passes / len(students) * 100.0,
        grade_distribution=dist,
    )
