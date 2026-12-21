"""Explainable rule-based grading engine (Module One).

Every decision is produced by evaluating the configured ``GradingPolicy``
and returns a full explanation: score, rule, grade, remark, boundary and
the reason the rule matched. No decision is a black box.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from app.config.grading_policy import GradeBand, GradingPolicy, default_policy


class InvalidScoreError(ValueError):
    """Raised for missing, non-numeric or out-of-range scores."""


def validate_score(raw) -> float:
    """Validate andnormalise a raw score to a float in [0, 100].

    Accepts ints, floats and numeric strings (so CSV imports work).
    Rejects booleans, None, NaN, non-numeric strings, negatives and > 100.
    """
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        raise InvalidScoreError("Score is missing (empty value).")
    if isinstance(raw, bool):
        raise InvalidScoreError(f"Score must be a number, not a boolean: {raw!r}")
    try:
        value = float(str(raw).strip()) if isinstance(raw, str) else float(raw)
    except (TypeError, ValueError):
        raise InvalidScoreError(f"Score is not a number: {raw!r}") from None
    if math.isnan(value) or math.isinf(value):
        raise InvalidScoreError(f"Score is not a finite number: {raw!r}")
    if value < 0:
        raise InvalidScoreError(f"Score cannot be negative: {value:g}")
    if value > 100:
        raise InvalidScoreError(f"Score cannot exceed 100: {value:g}")
    return value


@dataclass(frozen=True)
class GradeResult:
    score: float
    grade: str
    remark: str
    band: GradeBand
    passed: bool
    explanation: str
    rule_evaluated: str

    @property
    def boundary_text(self) -> str:
        return f"{self.band.min_score:g}-{self.band.max_score:g} ({self.band.grade})"


@dataclass
class StudentRecord:
    student_id: str
    name: str
    score: object  # validated on grading
    course: str = "CSE 437"

    def __post_init__(self):
        if not str(self.student_id).strip():
            raise ValueError("student_id must not be empty.")
        if not str(self.name).strip():
            raise ValueError("name must not be empty.")


@dataclass
class GradedStudent:
    student_id: str
    name: str
    course: str
    score: float
    grade: str
    remark: str
    passed: bool
    gpa_point: float
    explanation: str
    rank: int | None = None


class GradingEngine:
    """Rule-based grading engine driven by a :class:`GradingPolicy`."""

    def __init__(self, policy: GradingPolicy | None = None):
        self.policy = policy or default_policy()

    # ------------------------------------------------------------------ #
    def grade(self, raw_score) -> GradeResult:
        """Grade a single score with a full explanation."""
        score = validate_score(raw_score)
        band = self.policy.band_for(score)
        passed = self.policy.is_pass(score)
        explanation = (
            f"Score {score:g} lies within the {band.grade} band "
            f"({band.min_score:g}-{band.max_score:g}), so the rule "
            f"'{band.rule_text}' matches. Grade {band.grade} ({band.remark}) "
            f"assigned. This is a {'pass' if passed else 'fail'} because the "
            f"pass mark is {self.policy.pass_grade_min:g}."
        )
        return GradeResult(
            score=score, grade=band.grade, remark=band.remark, band=band,
            passed=passed, explanation=explanation,
            rule_evaluated=band.rule_text,
        )

    def grade_student(self, record: StudentRecord) -> GradedStudent:
        result = self.grade(record.score)
        return GradedStudent(
            student_id=str(record.student_id).strip(), name=str(record.name).strip(),
            course=record.course, score=result.score, grade=result.grade,
            remark=result.remark, passed=result.passed,
            gpa_point=result.band.gpa_point, explanation=result.explanation,
        )

    def grade_many(self, records: list[StudentRecord]) -> list[GradedStudent]:
        """Grade many records, assign competition ranks (1, 2, 2, 4)."""
        graded = [self.grade_student(r) for r in records]
        ordered = sorted(graded, key=lambda g: g.score, reverse=True)
        rank, prev_score = 0, None
        for i, g in enumerate(ordered, start=1):
            if prev_score is None or g.score != prev_score:
                rank, prev_score = i, g.score
            g.rank = rank
        return graded
