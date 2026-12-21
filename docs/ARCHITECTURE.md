# Architecture — IDSL

## Design principles
Separation of concerns (UI ≠ engines), one configurable source of truth for
grading boundaries, safety-by-construction in the traffic FSM, full
explainability of every grade, and a hard separation between the rule-based
grader and the optional ML demo.

## Modules
| Module | Responsibility |
|---|---|
| `app/config/grading_policy.py` | `GradeBand`, `GradingPolicy` (validated 0–100 coverage), default scale |
| `app/grading/engine.py` | Score validation, `GradingEngine`, explanations, ranking |
| `app/grading/analytics.py` | NumPy class statistics, grade distribution |
| `app/grading/csv_io.py` | Pandas CSV import (row errors, duplicates) & export |
| `app/grading/sample_data.py` | Labelled 15-student sample class |
| `app/traffic/decision.py` | Lecturer's Red/Yellow/Green → STOP/PREPARE/GO rules |
| `app/traffic/simulator.py` | Two-direction FSM, clearance, emergency/fault, history |
| `app/ml_demo/demo.py` | Sklearn DecisionTree comparison (never grades) |
| `app/analytics/charts.py` | Plotly UI charts; Matplotlib/Seaborn figures |
| `app/education/content.py` | RB-vs-ML table, limitations, definitions |
| `app/main.py` | Streamlit presentation layer only (8 pages) |

## Grading data flow
Raw score → `validate_score` (reject missing/non-numeric/<0/>100) →
`policy.band_for` → `GradeResult` (grade, remark, rule, boundary, explanation)
→ optional class analytics (NumPy) → CSV export / charts.

## Traffic safety argument
States per phase: GREEN → YELLOW → ALL_RED (clearance) → other-direction GREEN.
`signals()` derives both directions from a single active-direction variable, so
both-moving is unrepresentable; `is_safe()` asserts the invariant each tick.
Emergency holds ALL_RED; fault holds FLASHING amber — both are safe states and
recovery re-enters via ALL_RED clearance. Tests run 500 ticks asserting the
invariant continuously.

## Explainability
Every `GradeResult` carries its matched rule text and a sentence naming the
score, band and pass mark — rendered verbatim in the UI and CSV export.
