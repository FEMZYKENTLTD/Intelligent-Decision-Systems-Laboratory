# Intelligent Decision Systems Laboratory (IDSL)

> An interactive Python-based laboratory for developing, simulating and analysing
> rule-based intelligent decision systems, featuring academic grading automation,
> traffic-light control simulation, explainable decision logic and software
> engineering demonstrations.

**CSE 437 Practical Project** · Python 3.11 · Streamlit · Pytest

**Submitted by:** KERIPE OLUFEMI BENUA (Matriculation Number: 230591272) - Lagos State University, Ojo - CSE 437 - Lecturer: Dr Oloyede - December 21st, 2026

IDSL fulfils every requirement of the CSE 437 practical assignment - recommending
and installing an IDE (Visual Studio Code), installing five Python libraries
(NumPy, Pandas, Matplotlib, Scikit-learn, Seaborn), building a grading-system
program, building a traffic-light decision system, explaining Rule-Based AI vs
Machine Learning, and identifying three limitations of rule-based systems - and
extends each into a tested, documented, portfolio-grade application.

> ⚠️ The traffic simulator is **educational software only**. It is not certified
> road infrastructure control software and must never control real signals.

## Features

### 🎓 Module One - Intelligent Academic Grading System
- Configurable grading policy (edit boundaries in the UI; validated to cover
  0-100 with no gaps/overlaps - no code edits needed)
- Default proposed scale: **A 70-100 · B 60-69 · C 50-59 · D 45-49 · E 40-44 · F 0-39**
  *(implementation assumption, not lecturer-confirmed)*
- Single-score grading with full explanations (score, rule, boundary, remark, why)
- Multiple students, rankings, result cards, search/filter, CSV import/export
  with row-level validation and duplicate detection
- Class analytics: mean, median, standard deviation, min/max, grade distribution,
  pass/fail statistics (NumPy/Pandas), interactive Plotly charts

### 🚦 Module Two - Traffic-Light Decision System & Simulator
- Lecturer's simple rules: Red → STOP, Yellow → PREPARE TO STOP, Green → GO,
  invalid → reported
- Two-direction (NS/EW) finite-state machine with guaranteed safety invariant:
  **the two directions are never permitted to move simultaneously**
- Configurable green/yellow/all-red-clearance durations, countdown, next state,
  pause/resume, step controls, AUTO and MANUAL modes
- Pedestrian requests (served at clearance), emergency hold, fault (flashing
  amber) safe state, reset, full transition history

### 🤖 Rule-Based AI vs Machine Learning
- Dedicated educational module: definitions, comparison table, worked examples,
  and the three limitations of rule-based systems with mitigations
- A **clearly separated** scikit-learn DecisionTree demo (synthetic historical
  data) that never grades real students - learn the contrast, don't confuse them

### ⚙️ Setup & Libraries
- VS Code recommendation with complete installation/interpreter/virtualenv steps
- Live verification that NumPy, Pandas, Matplotlib, Scikit-learn and Seaborn import

## Screenshots / Figures

Captured demonstration outputs are in [`assets/screenshots/`](assets/screenshots/)
(grading table, charts, traffic panel, FSM and architecture diagrams) and embedded
in the academic report (`docs/IDSL_Practical_Report.docx`).

## Technology

Python 3.11 · Streamlit (UI) · NumPy · Pandas · Matplotlib · Seaborn ·
Scikit-learn (ML demo only) · Plotly · Pytest · python-docx (report)

## Architecture

```mermaid
flowchart TD
    UI["Streamlit UI<br/>app/main.py (8 pages)"] --> GE["Grading engine<br/>app/grading/"]
    UI --> TS["Traffic FSM<br/>app/traffic/"]
    UI --> AN["Analytics & charts<br/>app/analytics/"]
    UI --> ED["Education content<br/>app/education/"]
    UI --> ML["ML demo (separated)<br/>app/ml_demo/"]
    GE --> PC["Grading policy config<br/>app/config/"]
    GE --> CSV["CSV import/export (pandas)"]
    TS --> DEC["Simple decision rules"]
    T["tests/ (pytest)"] -.tests.-> GE
    T -.tests.-> TS
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for module boundaries.

## Installation & Execution

```bash
# 1. Clone / unzip, then create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies (verified versions)
pip install -r requirements.txt

# 3. Verify the five required libraries
python scripts/verify_install.py

# 4a. Run the interactive application
streamlit run app/main.py

# 4b. Or run the headless command-line demo
python scripts/run_grading_demo.py

# 5. Run the automated tests
pytest -q
```

**IDE:** Visual Studio Code - https://code.visualstudio.com/download
(full procedure in [`docs/INSTALLATION.md`](docs/INSTALLATION.md)).

## Configuration

Grading boundaries live in one place - `app/config/grading_policy.py`
(`GradingPolicy`) - and can be edited at runtime on the Grading page's
*Grading policy* panel. The policy is validated: bands must cover 0-100
exactly, with unique grade labels and no gaps or overlaps.

Traffic durations are configurable in the simulator UI
(`PhaseConfig`: green / yellow / all-red clearance seconds).

## Project Structure

```
app/
  main.py            Streamlit application (8 pages)
  config/            GradingPolicy - single source of truth for boundaries
  grading/           Engine, analytics, CSV IO, sample data
  traffic/           Simple decision rules + FSM simulator
  ml_demo/           Separated scikit-learn comparison demo
  analytics/         Plotly + Matplotlib/Seaborn charts
  education/         Rule-Based vs ML content
tests/               Unit + integration tests (72 tests)
docs/                Installation, architecture, user guide, report (DOCX)
assets/screenshots/  Demonstration figures
scripts/             verify_install.py · run_grading_demo.py · generate_figures.py · generate_report.py
requirements.txt · pyproject.toml · README.md · LICENSE
```

## Testing

```bash
pytest -q            # 72 tests: grading boundaries & invalid input, policy
                     # validation, CSV round-trip & duplicates, FSM safety
                     # invariant over 500-tick runs, pedestrian/emergency/
                     # fault/manual behaviour, ML demo, library imports
```

See [`docs/TESTING.md`](docs/TESTING.md) and report §20-21 for actual outputs.

## Known Limitations

- Default grade boundaries are **proposed**, not lecturer-confirmed.
- Traffic model = one two-phase intersection in simulated time (no vehicle
  modelling, amber = flashing only as a fault state).
- ML demo uses synthetic data and reports training accuracy; it is a teaching
  comparison, not an evaluation study.
- Single-user Streamlit session state (no database, no accounts).

## Future Improvements

Shared class datasets with persistence, lecturer-confirmed policies per
institution, vehicle-flow modelling in the traffic simulator, proper ML
cross-validation on real anonymised cohorts, and multi-user deployment.

## Contribution

Fork, create a feature branch, add tests with your change, and open a pull
request describing the change. Keep UI logic out of the engines; keep the ML
demo separated from grading.

## Documentation

- [`docs/INSTALLATION.md`](docs/INSTALLATION.md) - IDE, Python, libraries, troubleshooting
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) - design and module map
- [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) - page-by-page usage
- [`docs/TESTING.md`](docs/TESTING.md) - test strategy and results
- [`docs/COMPLIANCE_MATRIX.md`](docs/COMPLIANCE_MATRIX.md) - requirement → evidence
- [`docs/IDSL_Practical_Report.docx`](docs/IDSL_Practical_Report.docx) - CSE 437 report

## License

MIT - see [`LICENSE`](LICENSE).
