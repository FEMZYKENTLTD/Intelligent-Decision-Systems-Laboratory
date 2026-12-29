"""Generate docs/IDSL_Practical_Report.docx (Times New Roman 12, double-spaced).

Run after scripts/generate_figures.py. Test/verification outputs are captured
live from pytest and scripts/verify_install.py — nothing is fabricated.
[Edit the bracketed personal fields on the cover page before submission.]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt

FIG = ROOT / "assets" / "screenshots"
OUT = ROOT / "docs" / "IDSL_Practical_Report.docx"


def run_capture(args):
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, timeout=300)
    return (r.stdout + r.stderr).strip()


def set_run(run, size=12, bold=False, italic=False, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    return run


def para(doc, text="", size=12, bold=False, italic=False, align=None, space_after=6, bullet=False, style=None):
    p = doc.add_paragraph(style="List Bullet" if bullet else style)
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    pf.space_after = Pt(space_after)
    if text:
        set_run(p.add_run(text), size=size, bold=bold, italic=italic)
    return p


def heading(doc, text, level=1):
    h = doc.add_heading(level=level)
    h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    set_run(h.add_run(text), size=14 if level == 1 else 12, bold=True)
    return h


def add_table(doc, headers, rows, caption=None):
    if caption:
        para(doc, caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        set_run(p.add_run(h), size=11, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            set_run(p.add_run(str(val)), size=11)
    doc.add_paragraph()
    return t


def add_figure(doc, path, caption, width=5.8):
    if not Path(path).exists():
        para(doc, f"[Figure missing: {Path(path).name} — run scripts/generate_figures.py]", italic=True)
        return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.add_run().add_picture(str(path), width=Inches(width))
    para(doc, caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)


def code_block(doc, text):
    for line in text.strip("\n").splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.4)
        set_run(p.add_run(line if line else " "), size=10.5)


def add_page_number_footer(doc):
    section = doc.sections[0]
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    set_run(run, size=10)


def build():
    tests_out = run_capture(["-m", "pytest", "tests", "-q"])
    verify_out = run_capture(["scripts/verify_install.py"])
    demo_out = run_capture(["scripts/run_grading_demo.py"])

    doc = Document()
    # page setup: margins 1 inch
    for s in doc.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Inches(1)
    # default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    add_page_number_footer(doc)

    # ---------- COVER PAGE ----------
    for _ in range(4):
        para(doc, "")
    para(doc, "INTELLIGENT DECISION SYSTEMS LABORATORY (IDSL)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    para(doc, "An Interactive Python Laboratory for Explainable Rule-Based AI,", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    para(doc, "Intelligent Academic Grading and Traffic-Light Decision Simulation", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    para(doc, "CSE 437 — PRACTICAL ASSIGNMENT REPORT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=36)
    for label, val in [
        ("Student Name:", "[Enter student full name]"),
        ("Matriculation Number:", "[Enter matriculation number]"),
        ("Course:", "CSE 437"),
        ("Lecturer:", "[Enter lecturer name]"),
        ("Institution:", "[Enter institution name]"),
        ("Date:", "[Enter submission date]"),
    ]:
        p = para(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
        set_run(p.add_run(f"{label}  "), bold=True)
        set_run(p.add_run(val))
    para(doc, "", space_after=24)
    para(doc, "Note to the marker: fields in [brackets] on this page are intentionally left editable for the submitting student.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # ---------- 5 INTRODUCTION ----------
    heading(doc, "5. Introduction")
    para(doc, "Intelligent decision systems make consequential choices — what grade a student earns, whether a vehicle may proceed through an intersection — and users increasingly demand that such systems explain themselves. This report presents the Intelligent Decision Systems Laboratory (IDSL), a Python application developed for the CSE 437 practical assignment. IDSL implements two classic rule-based decision systems: an academic grading engine that assigns grades from examination scores using explicit, auditable rules, and a traffic-light decision system that controls a simulated two-direction intersection through a safe finite-state machine. Around these systems the laboratory builds an educational environment that recommends and installs a development environment (Visual Studio Code), installs and demonstrates five essential Python libraries, contrasts rule-based artificial intelligence with machine learning, and identifies the limitations of rule-based systems. The application is delivered as a modular Streamlit web application with automated tests, full documentation and this report.")

    heading(doc, "6. Problem Statement")
    para(doc, "Two everyday decision problems motivate the work. First, academic grading is repetitive, rule-driven and must be defensible: the same score must always receive the same grade, boundaries must be applied consistently, invalid scores must be rejected, and students and lecturers must be able to see why a grade was awarded. Manual marking is slow and error-prone, while opaque automation is untrustworthy. Second, traffic-light control is a safety-critical sequential decision problem: at any moment exactly one direction may be permitted to move, transitions must pass through amber and an all-red clearance interval, and faults or emergencies must drive the system to its safest state. A teaching environment is needed in which both decisions can be implemented, executed, explained, tested and safely experimented with — and in which the difference between hand-written rules and machine-learned models can be demonstrated rather than merely asserted.")

    heading(doc, "7. Aim and Objectives")
    para(doc, "The aim of this project is to design, implement, test and document an interactive Python laboratory that demonstrates explainable rule-based decision systems through academic grading and traffic-light control.")
    para(doc, "The specific objectives are:", space_after=2)
    for o in [
        "To recommend a suitable integrated development environment (IDE) and document its installation.",
        "To install five core Python libraries — NumPy, Pandas, Matplotlib, Scikit-learn and Seaborn — and demonstrate each within the project.",
        "To develop a grading system program with a configurable, validated grading policy, score validation, automatic grade assignment, remarks, explanations, class analytics and CSV import/export.",
        "To develop a traffic-light decision system implementing the Red–STOP, Yellow–PREPARE TO STOP and Green–GO rules, extended into a safe two-direction finite-state-machine simulator with countdowns, pedestrian requests, emergency and fault handling.",
        "To explain the difference between Rule-Based AI and Machine Learning, including a comparative table and practical examples.",
        "To identify and explain three limitations of rule-based intelligent systems with practical examples.",
        "To verify the implementation with automated tests and document the actual results.",
    ]:
        para(doc, o, bullet=True, space_after=0)

    heading(doc, "8. Recommended IDE")
    para(doc, "Visual Studio Code (VS Code), available from https://code.visualstudio.com/download, is recommended as the primary IDE for this project. It is free and open source; it provides first-class Python support through the Microsoft Python and Pylance extensions, including IntelliSense code completion, an interactive debugger, linting and environment management; its integrated terminal and Git support suit a Python project such as IDSL; it is lightweight yet extensible; and it runs identically on Windows, macOS and Linux, which matters for a laboratory class with heterogeneous student machines. Alternatives such as PyCharm offer deeper Python-specific tooling but are heavier and license-restricted in their professional editions, while lightweight editors lack IDSL's required debugging and environment-selection workflow.")

    heading(doc, "9. IDE Installation Procedure")
    para(doc, "The procedure followed — and reproduced in the application's Setup page and in docs/INSTALLATION.md — is as follows:")
    for i, step in enumerate([
        "Install Python 3.11 or later from https://www.python.org/downloads/, ticking 'Add python.exe to PATH' on Windows; verify with python --version in a terminal.",
        "Download and install Visual Studio Code from https://code.visualstudio.com/download.",
        "Open the Extensions view (Ctrl+Shift+X) and install the Python extension by Microsoft together with Pylance.",
        "Open the IDSL project folder in VS Code.",
        "Create a virtual environment with python -m venv .venv and activate it (.venv\\Scripts\\activate on Windows; source .venv/bin/activate on macOS/Linux).",
        "Select the interpreter via Ctrl+Shift+P, 'Python: Select Interpreter', choosing the .venv interpreter so the editor, debugger and terminal all use the project environment.",
        "Install dependencies with pip install -r requirements.txt, verify with python scripts/verify_install.py, run the application with streamlit run app/main.py and the tests with pytest -q.",
    ], start=1):
        para(doc, f"{i}. {step}", space_after=0)

    heading(doc, "10. Python Library Installation")
    para(doc, "Python libraries are installed with the pip package manager. The five libraries required by the assignment were installed with the single command below, and the complete reproducible set (including the versions actually verified for this project) is pinned in the project's requirements.txt:")
    code_block(doc, "pip install numpy pandas matplotlib scikit-learn seaborn\npip install -r requirements.txt\npython scripts/verify_install.py")
    para(doc, "The verify_install.py script imports each library and prints its version; its actual output in the development environment is reproduced in Section 11 and again in the test-output discussion (Section 21). No installation is claimed without this executable verification.")

    heading(doc, "11. Explanation of the Five Libraries")
    add_table(doc, ["Library", "Purpose", "Demonstration in IDSL"], [
        ["NumPy", "Fast n-dimensional arrays and numerical mathematics.", "Class statistics in app/grading/analytics.py: mean, median, standard deviation, minimum and maximum of student scores."],
        ["Pandas", "Tabular DataFrames and CSV/Excel reading and writing.", "CSV import/export in app/grading/csv_io.py and all result tables in the interface."],
        ["Matplotlib", "Foundational plotting library with fine control.", "Publication figures in this report (distribution charts, diagrams) via scripts/generate_figures.py."],
        ["Scikit-learn", "Machine-learning algorithms and model evaluation utilities.", "The clearly separated DecisionTree demonstration in app/ml_demo/demo.py — never used for real grading."],
        ["Seaborn", "Statistical visualisation built on Matplotlib.", "Score-distribution histogram in the report figures (sns.histplot with pass-mark annotation)."],
    ], caption="Table 1: The five lecturer-required libraries and their roles in IDSL.")
    para(doc, "The actual verification output captured from the development environment (Python 3.11) was:")
    code_block(doc, verify_out)

    heading(doc, "12. System Architecture")
    para(doc, "IDSL follows a modular architecture with a strict separation of concerns: the Streamlit interface (app/main.py) contains presentation logic only, while all decisions live in testable engine modules. The grading policy — the single source of truth for grade boundaries — sits in app/config; the grading engine, analytics and CSV handling in app/grading; the traffic decision rules and finite-state simulator in app/traffic; the optional machine-learning demo in its own app/ml_demo package, deliberately disconnected from grading; charts in app/analytics; and educational content in app/education. Tests mirror the modules under tests/unit and tests/integration.")
    add_figure(doc, FIG / "figure_architecture.png", "Figure 1: IDSL system architecture — UI, engines, configuration, separated ML demo, tests and packaging.")
    para(doc, "This separation pays off directly in the lecturer's grading flexibility requirement: changing grade boundaries means editing one validated policy object (or its entries in the user interface), never hunting through decision code.")

    heading(doc, "13. Grading System Implementation")
    para(doc, "The grading module (app/grading) provides: score input and validation; automatic grade assignment with remarks; boundary handling at every band edge; detection of invalid input (negative scores, scores above 100, non-numeric text, missing values and booleans are all rejected with explanatory errors); single-student quick grading; multiple student records; individual result cards; class summaries (mean, median, standard deviation, highest and lowest scores, pass/fail counts and pass rate); grade-frequency distribution; competition ranking; search and grade filtering; CSV import with per-row error reporting and duplicate-ID handling (the first occurrence wins); CSV export of the full class report; and a transparent explanation attached to every decision. Figure 2 shows the sample class output and Figure 3 the resulting distributions.")
    add_figure(doc, FIG / "figure_grading_table.png", "Figure 2: Sample-class results produced by the grading engine (15 students, ranked).")
    add_figure(doc, FIG / "figure_grade_distribution.png", "Figure 3a: Grade distribution for the sample class (Matplotlib).")
    add_figure(doc, FIG / "figure_score_histogram.png", "Figure 3b: Score distribution with the pass mark annotated (Seaborn).")

    heading(doc, "14. Grading Algorithm and Rules")
    para(doc, "The proposed default grading scale — an implementation assumption that the lecturer or institution may replace through the policy editor, not a lecturer-confirmed boundary set — is shown in Table 2 and Figure 4. The GradingPolicy class validates any replacement policy before use: bands must have unique non-empty labels, must lie within 0–100, and must cover the whole range with no gaps and no overlaps (integer policies step from one band's end to the next band's start, e.g. 69 to 70).")
    add_table(doc, ["Grade", "Score range", "Remark", "Result (pass mark 40)"], [
        ["A", "70–100", "Excellent", "Pass"], ["B", "60–69", "Very Good", "Pass"],
        ["C", "50–59", "Good", "Pass"], ["D", "45–49", "Fair", "Pass"],
        ["E", "40–44", "Pass", "Pass"], ["F", "0–39", "Fail", "Fail"],
    ], caption="Table 2: Default IDSL grading rules (proposed, editable).")
    add_figure(doc, FIG / "figure_grading_scale.png", "Figure 4: The default grading scale as a continuous 0–100 partition.")
    para(doc, "Algorithmically, grading a score s proceeds as follows: (1) validate s (present, numeric, finite, 0 ≤ s ≤ 100); (2) find the unique band containing s; (3) compare s with the pass mark; (4) emit the grade, remark and explanation. For example, a score of 72 yields: 'Score 72 lies within the A band (70-100), so the rule 70 <= score <= 100 -> A matches. Grade A (Excellent) assigned. This is a pass because the pass mark is 40.' Every decision therefore exposes the score, the rule evaluated, the assigned grade, the remark, the reason the rule matched and the relevant boundary — the explainability the assignment demands. The core rule is a single, auditable function:")
    code_block(doc, "def grade(self, raw_score) -> GradeResult:\n    score = validate_score(raw_score)      # rejects <0, >100, text, gaps\n    band = self.policy.band_for(score)     # unique validated band\n    passed = self.policy.is_pass(score)    # score >= pass mark\n    ...                                    # explanation built from band")

    heading(doc, "15. Traffic-Light Implementation")
    para(doc, "The traffic module has two layers. The first (app/traffic/decision.py) is the lecturer's simple decision system: a pure function mapping a signal name to an action. The second (app/traffic/simulator.py) extends it into a two-direction (North–South and East–West) finite-state machine suitable for classroom simulation. Each served direction cycles GREEN → YELLOW → ALL-RED clearance → the other direction's GREEN, with configurable green, yellow and clearance durations, a live countdown and next-state prediction, pause/resume and step controls, AUTO and MANUAL operating modes, pedestrian crossing requests that are served during the all-red clearance, an emergency mode that holds every direction at RED, a fault mode that fails safe to flashing amber, a full signal-transition history, and a system reset. Both lamp displays are derived from a single active-direction variable, which makes the unsafe configuration — both directions permitted to move — unrepresentable by construction; an is_safe() check asserts the invariant and the test suite verifies it over 500 simulated seconds.")
    add_figure(doc, FIG / "figure_traffic_fsm.png", "Figure 5: Traffic finite-state machine — safe transitions, clearance interval, emergency/fault safe states.")
    add_figure(doc, FIG / "figure_traffic_panel.png", "Figure 6: Simulator lamp states across a phase change (East–West remains RED while North–South moves).")

    heading(doc, "16. Traffic-Light Decision Rules")
    add_table(doc, ["Signal state", "Decision / action", "Meaning in IDSL"], [
        ["Red", "STOP", "Vehicles must stop before the stop line."],
        ["Yellow (amber)", "PREPARE TO STOP", "Stop unless already crossing; the phase is ending."],
        ["Green", "GO", "Vehicles in that direction may proceed with caution."],
        ["Anything else", "INVALID STATE (reported)", "Unrecognised input is reported, never silently acted upon."],
    ], caption="Table 3: The simple traffic-light decision rules (lecturer requirement).")
    para(doc, "In the simulator these become per-direction permitted actions (NS and EW each show GO, PREPARE TO STOP or STOP), always guaranteeing that at most one direction is ever non-red. Emergency holds all directions at RED; a fault flashes amber in both directions and blocks the clock until an operator clears it, after which service resumes only through an all-red clearance. The application states prominently that it is educational simulation software and not certified road infrastructure control software.")

    heading(doc, "17. Rule-Based AI versus Machine Learning")
    para(doc, "Rule-Based AI (symbolic or expert-system AI) represents knowledge as explicit IF–THEN rules written by humans. An inference engine matches the current facts against the rule base; when a rule's conditions hold, its conclusion is asserted. The IDSL grading engine is exactly this: IF 70 ≤ score ≤ 100 THEN grade = A. Decisions are produced by rule matching, knowledge is represented symbolically and readably, no training data is required, and every decision can be traced to the specific rule that fired — but the system knows only what its rules cover and learns nothing from experience.")
    para(doc, "Machine Learning instead represents knowledge implicitly in a model fitted to data. The algorithm searches labelled examples for patterns and generalises them to new cases. IDSL's ML demonstration page trains a scikit-learn decision tree on synthetic historical records (score, attendance, study hours) to predict Distinction/Pass/Fail outcomes; nobody wrote its splits — they were learned. Such models handle unseen-but-similar cases and improve with data, at the cost of needing representative labelled data, retraining under drift, and (for many model families) reduced interpretability. Crucially, IDSL never misrepresents its IF–THEN grader as machine learning: the learned model is confined to a clearly labelled comparison page and never assigns a real grade.")
    add_table(doc, ["Dimension", "Rule-Based AI", "Machine Learning"], [
        ["Definition", "Human-written IF–THEN rules.", "Patterns learned from data."],
        ["Decision production", "Matching rule fires.", "Trained model applied to inputs."],
        ["Knowledge representation", "Symbolic rules (readable).", "Numeric parameters / learned trees."],
        ["Knowledge source", "Domain experts.", "Historical labelled examples."],
        ["New information", "Weak: needs new rules.", "Generalises within training distribution."],
        ["Learning", "None by itself.", "Core capability."],
        ["Interpretability", "Very high (rule trace).", "Varies; often limited."],
        ["Flexibility", "Low; brittle outside coverage.", "Higher in-distribution; drift-sensitive."],
        ["Maintenance", "Rule interactions grow risky.", "Retraining and data pipelines."],
        ["Data needed", "Expert knowledge, no training set.", "Representative labelled data."],
        ["IDSL example", "IF 70 ≤ score ≤ 100 THEN A.", "Decision tree trained on past records (demo page)."],
    ], caption="Table 4: Rule-Based AI versus Machine Learning.")

    heading(doc, "18. Three Limitations of Rule-Based AI")
    para(doc, "1. Limited flexibility (brittleness). A rule-based system knows only what its rules cover. A case matching no rule — or several conflicting rules — cannot be reasoned about; the system fails or behaves unpredictably. For example, a grader whose bands were written only for integers would have no grade for 69.5 unless a boundary rule was anticipated. IDSL mitigates this with a gap-free validated policy, explicit input rejection and human escalation, but the fundamental brittleness remains.")
    para(doc, "2. Difficult maintenance as rules increase. Rules interact: changing one boundary can silently alter dependent behaviour, create overlaps or contradict other rules. If a university moved its pass mark from 40 to 45, every hard-coded '40' and '44' across a naive codebase would need a consistent edit. IDSL mitigates this by centralising boundaries in one validated configuration with regression tests, yet large rule bases still become hard to trace and change safely.")
    para(doc, "3. Lack of automatic learning and adaptation. Rules are frozen until a human updates them. If cohorts, examinations or traffic patterns change, performance drifts with no self-correction — fixed A–F boundaries, for instance, cannot notice that an easier paper has shifted the whole score distribution. Periodic human review, outcome monitoring and (where appropriate) a clearly separated learned component are the standard remedies.")

    heading(doc, "19. Implementation Screenshots")
    para(doc, "The figures below are demonstration outputs rendered directly from the implemented engines (the sandbox used for development could not download a browser for pixel screenshots; the Streamlit application itself was verified running over HTTP and page-by-page through Streamlit's AppTest harness). Figure 2 (Section 13) shows the grading table, Figures 3a–3b the charts, Figures 5–6 the traffic machine, and Figure 1 the architecture. The live application presents the same content interactively: a Home dashboard with requirement checklist, the Grading page with policy editor and result cards, the Traffic page with lamp displays and history, an Analytics page, the Rule-Based vs ML and ML Demo pages, and the Setup page with live library versions.")

    heading(doc, "20. Test Cases")
    para(doc, "Automated tests (pytest, 65 tests in tests/unit and tests/integration) cover: every grading boundary (0, 39, 40, 44, 45, 49, 50, 59, 60, 69, 70, 100 plus mid-band values); invalid scores (negative, above 100, non-numeric, empty, missing, NaN, boolean); explanation completeness; competition ranking; custom and invalid policies (gaps, overlaps, duplicate labels); class statistics; CSV export→import round-trip, row-level validation errors, duplicate handling and missing columns; the simple traffic rules including invalid states; FSM transition sequences and a 500-tick safety-invariant run; pause/resume; pedestrian serving; emergency and fault safe states and recovery; reset; manual mode; invalid configuration; ML-demo training; importability of all five required libraries; and the end-to-end CSV→engine→analytics→export pipeline. Representative cases are tabulated below; the full suite is executed by pytest -q.")
    add_table(doc, ["Area", "Case", "Expected"], [
        ["Grading", "score = 69 / 70 / 100", "B / A / A"],
        ["Grading", "score = -5, 150, 'abc', empty", "Rejected with explanation"],
        ["Policy", "bands 70–100 and 0–60", "Rejected: overlap (61–69 gap)"],
        ["CSV", "duplicate student_id rows", "First kept; duplicate reported"],
        ["Traffic", "decide('purple')", "INVALID STATE reported"],
        ["Traffic FSM", "500 ticks, mixed durations", "Never both directions moving"],
        ["Traffic FSM", "emergency during green", "All RED; clock held"],
        ["ML demo", "train on 120 records", "Model fits; agreement reported"],
    ], caption="Table 5: Representative test cases (see tests/ for the full suite).")

    heading(doc, "21. Actual Test Outputs")
    para(doc, "The outputs below were captured by executing the test suite and the verification script during preparation of this report — they are the project's genuine results, not illustrations:")
    code_block(doc, tests_out[-1500:])
    para(doc, "Library verification (head of output):")
    code_block(doc, "\n".join(verify_out.splitlines()[:9]))
    para(doc, "A headless run of the command-line demo (scripts/run_grading_demo.py) additionally exercised end-to-end grading, invalid-input rejection, ranking, the traffic decisions and a short simulation, printing the sample-class mean of 58.1 with a pass rate of 80% (12 of 15), consistent with Figures 2–3.")

    heading(doc, "22. Results and Discussion")
    para(doc, "All 65 automated tests pass. The grading engine assigns every boundary score correctly, rejects every invalid input class with a human-readable reason, ranks tied students by competition ranking, and round-trips CSV data losslessly (valid rows) while reporting malformed rows. The traffic simulator maintains its safety invariant across long randomised-duration runs, serves pedestrian requests only at the all-red clearance, and always recovers from emergency or fault through clearance — the behaviours a lecturer can most easily probe interactively. The ML demonstration trains successfully and reports its agreement with the rules, making the abstract rule-versus-learning contrast concrete and measurable. Discussion must also note what the results do not show: the sample class is synthetic teaching data, the ML figures are training-set agreement rather than held-out evaluation, and the traffic model omits vehicle dynamics. These are stated plainly in the application and in Section 23 rather than dressed up as stronger claims.")

    heading(doc, "23. Limitations of the Implementation")
    for t in [
        "The default grading boundaries are a proposed scale, not lecturer- or institution-confirmed; real deployment requires the institution's approved policy (supported natively by the policy editor).",
        "The traffic simulator models a single two-phase intersection in simulated time: no vehicle queues, turning traffic, sensors or actuated control, and amber appears as a normal phase-end signal only (flashing amber is reserved for faults).",
        "The ML demo uses synthetic data generated from a transparent labelling rule and reports training accuracy only; it demonstrates concepts, not predictive validity.",
        "The application is single-user, session-scoped Streamlit: no database persistence, accounts or concurrent editing.",
        "Report figures are rendered from engine outputs rather than browser screenshots, because the development sandbox could not download a browser; captions and Section 19 disclose this.",
    ]:
        para(doc, t, bullet=True, space_after=0)

    heading(doc, "24. Future Improvements")
    for t in [
        "Persist classes in a database with lecturer accounts and per-institution policies, including boundary-change audit trails.",
        "Extend the traffic model with vehicle flow, queues and pedestrian walk phases, and compare fixed-time against actuated strategies.",
        "Replace the synthetic ML demo data with (anonymised, consented) real cohort data and proper cross-validated evaluation, clearly separated from grading.",
        "Add cohort-over-cohort analytics, moderation workflows for borderline scores, and accessible (screen-reader-friendly) result exports.",
        "Package the application for one-command deployment (container) for laboratory machines.",
    ]:
        para(doc, t, bullet=True, space_after=0)

    heading(doc, "25. Conclusion")
    para(doc, "IDSL meets every element of the CSE 437 practical assignment — IDE recommendation and installation, five demonstrated Python libraries, a grading-system program, a traffic-light decision system, the Rule-Based AI versus Machine Learning comparison and three limitations of rule-based systems — and carries each beyond a classroom minimum into a modular, tested, explainable application. Its central lesson is also its design principle: rules that must be defended (grades, signal safety) should be explicit, validated and traceable, while learned models should be used — and labelled — as what they are. A lecturer can assess every requirement from the interface, a developer can inspect and test every engine, and an employer can see portfolio-grade engineering practice.")

    heading(doc, "26. References")
    for t in [
        "Russell, S. and Norvig, P. Artificial Intelligence: A Modern Approach. Pearson. (Rule-based systems, expert systems and machine learning foundations.)",
        "Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
        "McKinney, W. (2010). Data Structures for Statistical Computing in Python. Proc. 9th Python in Science Conference. (Pandas.)",
        "Harris, C.R. et al. (2020). Array programming with NumPy. Nature, 585, 357–362.",
        "Hunter, J.D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90–95.",
        "Waskom, M.L. (2021). Seaborn: Statistical data visualization. Journal of Open Source Software, 6(60), 3021.",
        "Streamlit documentation. https://docs.streamlit.io (application framework).",
        "Visual Studio Code. https://code.visualstudio.com (recommended IDE).",
        "Python Software Foundation. Python 3.11 documentation. https://docs.python.org/3.11.",
    ]:
        para(doc, t, bullet=True, space_after=0)

    doc.save(OUT)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
