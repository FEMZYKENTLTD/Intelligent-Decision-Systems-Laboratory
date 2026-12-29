"""Configurable grading policy for IDSL.

The grading boundaries live here - and only here - so an institution can
change them (in code, in the Streamlit *Grading Policy* editor, or via JSON)
without touching the grading engine.

Default scale (an implementation assumption, NOT lecturer-confirmed):
    70-100  A  Excellent
    60-69   B  Very Good
    50-59   C  Good
    45-49   D  Fair
    40-44   E  Pass
     0-39   F  Fail
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class GradeBand:
    """One inclusive score band, e.g. 70 <= score <= 100 -> 'A'."""

    grade: str
    min_score: float
    max_score: float
    remark: str
    gpa_point: float = 0.0

    def contains(self, score: float) -> bool:
        return self.min_score <= score <= self.max_score

    @property
    def rule_text(self) -> str:
        return f"{self.min_score:g} <= score <= {self.max_score:g}  ->  {self.grade}"


class GradingPolicyError(ValueError):
    """Raised when a grading policy has gaps, overlaps or invalid bands."""


@dataclass
class GradingPolicy:
    """A validated, gap-free, overlap-free partitioning of [0, 100]."""

    bands: list[GradeBand] = field(default_factory=list)
    pass_grade_min: float = 40.0  # scores >= this count as a pass
    name: str = "IDSL Default Policy (proposed)"

    def __post_init__(self) -> None:
        if not self.bands:
            self.bands = default_bands()
        self.validate()

    # ------------------------------------------------------------------ #
    def validate(self) -> None:
        """Ensure bands are valid, sorted, contiguous and cover 0-100."""
        if not self.bands:
            raise GradingPolicyError("Grading policy must contain at least one band.")
        grades = [b.grade.strip() for b in self.bands]
        if any(not g for g in grades):
            raise GradingPolicyError("Every band needs a non-empty grade label.")
        if len(set(grades)) != len(grades):
            raise GradingPolicyError(f"Duplicate grade labels: {grades}")
        for b in self.bands:
            if b.min_score > b.max_score:
                raise GradingPolicyError(
                    f"Band {b.grade}: min_score ({b.min_score}) > max_score ({b.max_score}).")
            if b.min_score < 0 or b.max_score > 100:
                raise GradingPolicyError(
                    f"Band {b.grade}: scores must lie within 0-100.")
        ordered = sorted(self.bands, key=lambda b: b.min_score)
        if ordered[0].min_score != 0:
            raise GradingPolicyError(
                f"Gap at the bottom: lowest band starts at {ordered[0].min_score:g}, expected 0.")
        if ordered[-1].max_score != 100:
            raise GradingPolicyError(
                f"Gap at the top: highest band ends at {ordered[-1].max_score:g}, expected 100.")
        for low, high in zip(ordered, ordered[1:]):
            expected_next = low.max_score + 1 if _integer_bands(ordered) else low.max_score
            # Integer policies use +1 steps (69 -> 70); continuous policies
            # must share/adjacent boundaries without overlap.
            if _integer_bands(ordered):
                if high.min_score != low.max_score + 1:
                    raise GradingPolicyError(
                        f"Gap or overlap between {low.grade} (ends {low.max_score:g}) and "
                        f"{high.grade} (starts {high.min_score:g}); expected start "
                        f"{low.max_score + 1:g}.")
            else:
                if high.min_score <= low.max_score:
                    raise GradingPolicyError(
                        f"Bands {low.grade} and {high.grade} overlap.")
                if high.min_score > low.max_score:
                    # small epsilon tolerated for float scales; still record order
                    pass
        self.bands = ordered

    # ------------------------------------------------------------------ #
    def band_for(self, score: float) -> GradeBand:
        for band in self.bands:
            if band.contains(score):
                return band
        raise GradingPolicyError(f"No grade band covers score {score}.")

    def is_pass(self, score: float) -> bool:
        return score >= self.pass_grade_min

    def to_rows(self) -> list[dict]:
        return [
            {"grade": b.grade, "min_score": b.min_score, "max_score": b.max_score,
             "remark": b.remark, "gpa_point": b.gpa_point}
            for b in self.bands
        ]

    @classmethod
    def from_bounds(cls, bounds: list[tuple[str, float, str]], pass_grade_min: float = 40.0) -> "GradingPolicy":
        """Build from [(grade, lower_bound, remark), ...] descending thresholds.

        Example: [('A',70,...),('B',60,...),('F',0,...)] - the top band ends
        at 100 and each lower band ends one point below the next threshold
        for integer scales.
        """
        ordered = sorted(bounds, key=lambda t: t[1])
        bands: list[GradeBand] = []
        for i, (grade, lo, remark) in enumerate(ordered):
            hi = 100.0 if i == len(ordered) - 1 else ordered[i + 1][1] - 1
            bands.append(GradeBand(grade=grade, min_score=float(lo), max_score=float(hi), remark=remark))
        return cls(bands=bands, pass_grade_min=pass_grade_min)


def _integer_bands(bands: list[GradeBand]) -> bool:
    return all(float(b.min_score).is_integer() and float(b.max_score).is_integer() for b in bands)


def default_bands() -> list[GradeBand]:
    """The proposed default scale documented in the report (Section 14)."""
    return [
        GradeBand("A", 70, 100, "Excellent", 4.0),
        GradeBand("B", 60, 69, "Very Good", 3.0),
        GradeBand("C", 50, 59, "Good", 2.0),
        GradeBand("D", 45, 49, "Fair", 1.0),
        GradeBand("E", 40, 44, "Pass", 0.5),
        GradeBand("F", 0, 39, "Fail", 0.0),
    ]


def default_policy() -> GradingPolicy:
    return GradingPolicy(bands=default_bands(), pass_grade_min=40.0)
