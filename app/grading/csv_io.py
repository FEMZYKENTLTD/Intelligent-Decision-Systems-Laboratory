"""CSV import/export with validation and duplicate handling (pandas-backed)."""
from __future__ import annotations

import csv
import io

import pandas as pd

from app.grading.engine import (
    STUDENT_ID_FORMAT_TEXT,
    GradedStudent,
    InvalidScoreError,
    InvalidStudentIdError,
    StudentRecord,
    validate_score,
    validate_student_id,
)

REQUIRED_COLUMNS = ["student_id", "name", "score"]
OPTIONAL_COLUMNS = ["course"]


class CsvImportError(ValueError):
    pass


def export_csv(students: list[GradedStudent]) -> str:
    """Serialise graded students to CSV text (includes grade + explanation)."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["student_id", "name", "course", "score", "grade", "remark", "passed", "rank", "explanation"])
    for s in students:
        writer.writerow([s.student_id, s.name, s.course, s.score, s.grade, s.remark,
                         "Pass" if s.passed else "Fail", s.rank, s.explanation])
    return buf.getvalue()


def import_csv(text: str) -> tuple[list[StudentRecord], list[str]]:
    """Parse CSV text -> (valid records, list of human-readable errors).

    Rows with missing/invalid scores, missing ids/names, or duplicate
    student_ids (first occurrence wins) are reported, never silently kept.
    """
    try:
        frame = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    except Exception as exc:  # malformed CSV
        raise CsvImportError(f"Could not parse CSV: {exc}") from exc
    frame.columns = [c.strip().lower() for c in frame.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise CsvImportError(
            f"CSV is missing required column(s): {', '.join(missing)}. "
            f"Expected at least: {', '.join(REQUIRED_COLUMNS)}")
    records: list[StudentRecord] = []
    errors: list[str] = []
    seen: set[str] = set()
    for idx, row in frame.iterrows():
        line = int(idx) + 2  # +1 header, +1 for 1-based human lines
        sid = str(row.get("student_id", "")).strip()
        name = str(row.get("name", "")).strip()
        raw_score = str(row.get("score", "")).strip()
        course = str(row.get("course", "CSE 437")).strip() or "CSE 437"
        if not sid or not name:
            errors.append(f"Line {line}: student_id and name are both required (got id={sid!r}, name={name!r}).")
            continue
        try:
            sid = validate_student_id(sid)
        except InvalidStudentIdError as exc:
            errors.append(f"Line {line}: {exc} (required format: {STUDENT_ID_FORMAT_TEXT}).")
            continue
        if sid in seen:
            errors.append(f"Line {line}: duplicate student_id '{sid}' - first occurrence kept, this row skipped.")
            continue
        try:
            score = validate_score(raw_score)
        except InvalidScoreError as exc:
            errors.append(f"Line {line} ({sid}): {exc}")
            continue
        seen.add(sid)
        records.append(StudentRecord(student_id=sid, name=name, score=score, course=course))
    return records, errors
