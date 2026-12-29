"""IDSL - Intelligent Decision Systems Laboratory (Streamlit application).

Pages: Home | Grading System | Traffic Simulator | Analytics |
Rule-Based vs ML | ML Demo (separate) | Setup & Libraries | Docs & About.
Every control performs its stated function; there are no dead buttons.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.analytics.charts import grade_distribution_fig, score_histogram_fig
from app.config.grading_policy import GradeBand, GradingPolicy, GradingPolicyError, default_policy
from app.education.content import COMPARISON_ROWS, LIMITATIONS, ML_DEFINITION, RB_DEFINITION
from app.grading.analytics import summarise
from app.grading.csv_io import CsvImportError, export_csv, import_csv
from app.grading.engine import GradingEngine, InvalidScoreError, StudentRecord
from app.grading.sample_data import SAMPLE_STUDENTS
from app.traffic.decision import decide
from app.traffic.simulator import DISCLAIMER, Mode, PhaseConfig, TrafficSimulator

st.set_page_config(page_title="IDSL - Intelligent Decision Systems Laboratory",
                   page_icon="🧪", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  .ticket{background:linear-gradient(135deg,#0B2C4A,#14608C);color:#fff;border-radius:16px;padding:22px}
  .ticket h1{color:#fff;margin:0} .ticket p{color:#D9EEF9}
  .lampbox{background:#1c1c22;border-radius:18px;padding:18px 10px;text-align:center;width:110px;margin:auto;box-shadow:0 10px 30px rgba(0,0,0,.35)}
  .lamp{width:62px;height:62px;border-radius:50%;margin:8px auto;border:3px solid #333}
  .on-red{background:#FF3B30;box-shadow:0 0 28px #FF3B30}.on-amber{background:#FFCC00;box-shadow:0 0 28px #FFCC00}
  .on-green{background:#28D17C;box-shadow:0 0 28px #28D17C}.off{background:#33333d}
  .small{font-size:.82rem;color:#666}
</style>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- state --
if "policy" not in st.session_state:
    st.session_state.policy = default_policy()
if "students" not in st.session_state:
    st.session_state.students = []  # list[StudentRecord]
if "sim" not in st.session_state:
    st.session_state.sim = TrafficSimulator()
if "auto_run" not in st.session_state:
    st.session_state.auto_run = False


def engine() -> GradingEngine:
    return GradingEngine(st.session_state.policy)


def graded_class():
    return engine().grade_many(st.session_state.students) if st.session_state.students else []


def lamp_html(state_value: str):
    red = "on-red" if state_value == "RED" or state_value == "EMERGENCY" else "off"
    amber = "on-amber" if state_value in ("YELLOW", "FLASHING") else "off"
    green = "on-green" if state_value == "GREEN" else "off"
    return (f'<div class="lampbox"><div class="lamp {red}"></div>'
            f'<div class="lamp {amber}"></div><div class="lamp {green}"></div></div>')


# ------------------------------------------------------------------ pages --
def page_home():
    st.markdown('<div class="ticket"><h1>🧪 Intelligent Decision Systems Laboratory (IDSL)</h1>'
                '<p>An interactive Python laboratory for explainable Rule-Based AI, intelligent '
                'academic grading and interactive traffic-light decision simulation - CSE 437.</p></div>',
                unsafe_allow_html=True)
    st.write("")
    c1, c2, c3, c4 = st.columns(4)
    graded = graded_class()
    c1.metric("Students loaded", len(st.session_state.students))
    if graded:
        s = summarise(graded, [b.grade for b in st.session_state.policy.bands])
        c2.metric("Class average", f"{s.mean:.1f}")
        c3.metric("Pass rate", f"{s.pass_rate:.0f}%")
        c4.metric("Top score", f"{s.maximum:g}")
    else:
        c2.metric("Class average", "-"); c3.metric("Pass rate", "-"); c4.metric("Top score", "-")
    st.markdown("### What this laboratory demonstrates")
    a, b, c = st.columns(3)
    with a:
        st.info("**🎓 Grading System**\n\nConfigurable, explainable rule-based grading with CSV import/export, statistics, rankings and per-student explanations.")
    with b:
        st.success("**🚦 Traffic Simulator**\n\nA safe finite-state machine: NS/EW phases, all-red clearance, pedestrian requests, emergency & fault holds.")
    with c:
        st.warning("**🤖 Rule-Based vs ML**\n\nWhy hand-written rules and learned models differ - plus a clearly separated scikit-learn demo.")
    st.markdown("### Lecturer's requirements - where to find them")
    st.table(pd.DataFrame([
        ["1. Recommend one IDE", "Setup & Libraries page (VS Code)", "✔"],
        ["2. Install a Python IDE", "Setup & Libraries - step-by-step", "✔"],
        ["3. Install five Python libraries", "Setup & Libraries + requirements.txt", "✔"],
        ["4. Grading system program", "Grading System page", "✔"],
        ["5. Traffic-light decision system", "Traffic Simulator page", "✔"],
        ["6. Rule-Based AI vs Machine Learning", "Rule-Based vs ML page", "✔"],
        ["7. Three limitations of Rule-Based AI", "Rule-Based vs ML page", "✔"],
    ], columns=["Requirement", "Location in IDSL", "Done"]))
    st.caption("Default grading boundaries (A 70-100 … F 0-39) are a proposed scale, editable on the Grading page - not lecturer-confirmed boundaries.")
    st.caption(DISCLAIMER)


def page_grading():
    st.header("🎓 Intelligent Academic Grading System")
    pol: GradingPolicy = st.session_state.policy

    with st.expander("⚙️ Grading policy (editable - no code changes needed)", expanded=False):
        st.write("Edit the lower bound of each grade. Bands must still cover 0-100 with no gaps or overlaps; the engine validates before applying.")
        rows = [{"grade": b.grade, "lower_bound": int(b.min_score), "remark": b.remark}
                for b in sorted(pol.bands, key=lambda x: x.min_score, reverse=True)]
        edited = st.data_editor(pd.DataFrame(rows), num_rows="fixed", key="policy_editor")
        pass_mark = st.number_input("Pass mark", 0.0, 100.0, float(pol.pass_grade_min), key="pass_mark_input")
        if st.button("Apply new policy"):
            bounds = [(r.grade, float(r.lower_bound), r.remark) for r in edited.itertuples()]
            try:
                st.session_state.policy = GradingPolicy.from_bounds(bounds, pass_grade_min=float(pass_mark))
                st.success("Policy applied and validated (0-100 fully covered, no gaps/overlaps).")
                st.rerun()
            except GradingPolicyError as exc:
                st.error(f"Policy rejected: {exc}")
        st.table(pd.DataFrame(pol.to_rows()))

    st.subheader("Single-student quick grade")
    col1, col2 = st.columns([1, 2])
    raw = col1.text_input("Enter a score (try 72, -5, 150 or 'abc')", value="72")
    if col2.button("Grade this score"):
        try:
            r = engine().grade(raw)
            st.success(f"**Grade {r.grade} - {r.remark}** · score {r.score:g} · {'PASS' if r.passed else 'FAIL'}")
            st.write(f"**Rule evaluated:** `{r.rule_evaluated}`")
            st.write(f"**Boundary:** {r.boundary_text}")
            st.write(f"**Why:** {r.explanation}")
        except InvalidScoreError as exc:
            st.error(f"Invalid input: {exc}")

    st.divider()
    st.subheader("Class manager")
    c1, c2 = st.columns(2)
    with c1:
        with st.form("add_student"):
            sid = st.text_input("Student ID", "IDSL016", help="Required format: IDSL001 - uppercase letters followed by exactly three digits. IDSL01 will be rejected.")
            name = st.text_input("Student name", "New Student")
            score = st.number_input("Score (0-100)", 0.0, 100.0, 50.0)
            if st.form_submit_button("Add student"):
                if any(s.student_id == sid.strip() for s in st.session_state.students):
                    st.error(f"Duplicate student_id '{sid}' - not added.")
                elif not sid.strip() or not name.strip():
                    st.error("Student ID and name are required.")
                else:
                    try:
                        record = StudentRecord(sid.strip(), name.strip(), float(score))
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        st.session_state.students.append(record)
                        st.success(f"Added {name}."); st.rerun()
    with c2:
        if st.button("Load 15-student sample class"):
            st.session_state.students = list(SAMPLE_STUDENTS); st.rerun()
        if st.button("Clear all students"):
            st.session_state.students = []; st.rerun()
        uploaded = st.file_uploader("Import CSV (student_id,name,score[,course])", type="csv")
        if uploaded is not None:
            text = uploaded.getvalue().decode("utf-8", errors="replace")
            try:
                records, errors = import_csv(text)
                for rec in records:
                    if not any(s.student_id == rec.student_id for s in st.session_state.students):
                        st.session_state.students.append(rec)
                st.success(f"Imported {len(records)} valid record(s).")
                for e in errors:
                    st.warning(e)
                st.rerun()
            except CsvImportError as exc:
                st.error(str(exc))

    graded = graded_class()
    if not graded:
        st.info("No students yet - add one above, load the sample class, or import a CSV.")
        return
    frame = pd.DataFrame([{"ID": g.student_id, "Name": g.name, "Score": g.score, "Grade": g.grade,
                           "Remark": g.remark, "Result": "Pass" if g.passed else "Fail", "Rank": g.rank}
                          for g in graded])
    search = st.text_input("🔎 Search by name or ID (filter is applied to the table below)")
    if search.strip():
        frame = frame[frame["Name"].str.contains(search, case=False, na=False) |
                      frame["ID"].str.contains(search, case=False, na=False)]
    grade_filter = st.multiselect("Filter by grade", sorted(frame["Grade"].unique().tolist()))
    if grade_filter:
        frame = frame[frame["Grade"].isin(grade_filter)]
    st.dataframe(frame, use_container_width=True, hide_index=True)

    s = summarise(graded, [b.grade for b in pol.bands])
    m = st.columns(6)
    m[0].metric("Students", s.count); m[1].metric("Average", f"{s.mean:.1f}")
    m[2].metric("Median", f"{s.median:g}"); m[3].metric("Std dev", f"{s.std_dev:.1f}")
    m[4].metric("Highest", f"{s.maximum:g}"); m[5].metric("Lowest", f"{s.minimum:g}")
    m2 = st.columns(3)
    m2[0].metric("Pass", s.pass_count); m2[1].metric("Fail", s.fail_count); m2[2].metric("Pass rate", f"{s.pass_rate:.1f}%")

    st.download_button("⬇️ Download class report (CSV)", export_csv(graded),
                       file_name="idsl_class_report.csv", mime="text/csv")

    st.subheader("Individual result card")
    pick = st.selectbox("Choose a student", [f"{g.student_id} - {g.name}" for g in graded])
    chosen = next(g for g in graded if f"{g.student_id} - {g.name}" == pick)
    st.success(f"**{chosen.name} ({chosen.student_id})** · Score {chosen.score:g} · "
               f"Grade **{chosen.grade}** ({chosen.remark}) · Rank #{chosen.rank} · "
               f"{'PASS' if chosen.passed else 'FAIL'}")
    st.write(chosen.explanation)


def page_traffic():
    st.header("🚦 Traffic-Light Decision System & Simulator")
    st.warning(DISCLAIMER)
    sim: TrafficSimulator = st.session_state.sim
    snap = sim.snapshot()

    st.subheader("1 · The simple decision rules (lecturer requirement)")
    d = decide(st.selectbox("Try a signal input", ["red", "yellow", "green", "amber", "purple", ""]))
    (st.success if d["valid"] else st.error)(f"**{d['action']}** - {d['explanation']}")

    st.subheader("2 · Two-direction simulation (finite-state machine)")
    cfg_c1, cfg_c2, cfg_c3 = st.columns(3)
    g = cfg_c1.number_input("Green seconds", 3, 60, sim.config.green_seconds)
    y_ = cfg_c2.number_input("Yellow seconds", 1, 10, sim.config.yellow_seconds)
    cl = cfg_c3.number_input("All-red clearance seconds", 1, 10, sim.config.clearance_seconds)
    if st.button("Apply durations & reset simulation"):
        st.session_state.sim = TrafficSimulator(PhaseConfig(int(g), int(y_), int(cl)))
        st.session_state.auto_run = False
        st.rerun()
    sim = st.session_state.sim

    left, right = st.columns(2)
    with left:
        st.markdown("#### North-South")
        st.markdown(lamp_html(snap["ns_lamp"]), unsafe_allow_html=True)
        st.markdown(f'<p style="text-align:center"><b>{snap["ns_action"]}</b></p>', unsafe_allow_html=True)
    with right:
        st.markdown("#### East-West")
        st.markdown(lamp_html(snap["ew_lamp"]), unsafe_allow_html=True)
        st.markdown(f'<p style="text-align:center"><b>{snap["ew_action"]}</b></p>', unsafe_allow_html=True)

    status = [
        ["Current state", snap["state"]], ["Active direction", snap["active_direction"]],
        ["Mode", snap["mode"] + (" (paused)" if snap["paused"] else "")],
        ["Countdown", f"{snap['countdown']}s"], ["Next state", snap["next_state"]],
        ["Pedestrian request", "REQUESTED - pending" if snap["pedestrian_requested"] else "None"],
        ["Pedestrians served", snap["pedestrian_served"]], ["Completed cycles", snap["cycles"]],
        ["Emergency hold", "ACTIVE" if snap["emergency"] else "off"],
        ["Fault (flashing amber)", "ACTIVE" if snap["fault"] else "off"],
        ["Safety invariant (never both GO)", "✔ HELD" if snap["safe"] else "✘ VIOLATED"],
    ]
    st.table(pd.DataFrame(status, columns=["Item", "Value"]))

    b = st.columns(4)
    if b[0].button("▶️ Resume"):
        sim.resume(); st.rerun()
    if b[1].button("⏸️ Pause"):
        sim.pause(); st.rerun()
    if b[2].button("⏩ Step +1s"):
        sim.tick(1); st.rerun()
    if b[3].button("⏩ Step +5s"):
        sim.tick(5); st.rerun()
    b2 = st.columns(4)
    if b2[0].button("🚶 Pedestrian request"):
        sim.request_pedestrian(); st.rerun()
    if b2[1].button("🛑 Emergency hold"):
        sim.trigger_emergency(); st.rerun()
    if b2[2].button("🧯 Clear emergency"):
        sim.clear_emergency(); st.rerun()
    if b2[3].button("🔁 Reset"):
        sim.reset(); st.rerun()
    b3 = st.columns(3)
    if b3[0].button("⚠️ Inject fault"):
        sim.inject_fault(); st.rerun()
    if b3[1].button("✅ Clear fault"):
        sim.clear_fault(); st.rerun()
    mode_now = b3[2].selectbox("Operating mode", ["AUTO", "MANUAL"], index=0 if sim.mode == Mode.AUTO else 1)
    if mode_now != sim.mode.value:
        sim.set_mode(mode_now); st.rerun()
    if st.button("↪️ Manual advance (next safe state)"):
        ok = sim.manual_advance()
        (st.success if ok else st.warning)("Advanced." if ok else "Blocked or wrong mode - see history."); st.rerun()

    auto = st.checkbox("Auto-run simulation (advances 1 second per refresh)", value=st.session_state.auto_run)
    st.session_state.auto_run = auto
    st.subheader("Signal transition history")
    st.text("\n".join(reversed(snap["history"])) if snap["history"] else "No events yet.")
    if auto:
        time.sleep(0.6)
        sim.tick(1)
        st.rerun()


def page_analytics():
    st.header("📊 Analytics & Visualisation")
    if st.session_state.students:
        graded = graded_class()
        pol = st.session_state.policy
        s = summarise(graded, [b.grade for b in pol.bands])
        st.plotly_chart(grade_distribution_fig(s.grade_distribution), use_container_width=True)
        st.plotly_chart(score_histogram_fig([g.score for g in graded], pol.pass_grade_min), use_container_width=True)
        st.write("**Statistics** - "
                 f"mean {s.mean:.1f}, median {s.median:g}, stdev {s.std_dev:.1f}, "
                 f"min {s.minimum:g}, max {s.maximum:g}, pass rate {s.pass_rate:.1f}%")
    else:
        st.info("Load the sample class on the Grading page to see analytics here.")
        if st.button("Load sample class & show charts"):
            st.session_state.students = list(SAMPLE_STUDENTS); st.rerun()
    st.markdown("Charts are drawn with **Plotly** interactively; publication figures in the report use **Matplotlib/Seaborn**.")


def page_vs_ml():
    st.header("🤖 Rule-Based AI versus Machine Learning")
    st.markdown(f"### Rule-Based AI\n{RB_DEFINITION}")
    st.markdown(f"### Machine Learning\n{ML_DEFINITION}")
    st.markdown("### Comparative table")
    st.table(pd.DataFrame(COMPARISON_ROWS, columns=["Dimension", "Rule-Based AI", "Machine Learning"]))
    st.markdown("### Worked examples")
    c1, c2 = st.columns(2)
    with c1:
        st.success("**Rule-based:** the IDSL grader assigns A when 70 ≤ score ≤ 100. The rule is written by a human, fires transparently, and can be inspected word-for-word on the Grading page.")
    with c2:
        st.info("**Machine learning:** the ML Demo page trains a decision tree on historical records. Nobody wrote 'IF attendance > X THEN …' - the tree's splits were learned from data.")
    st.markdown("### Three limitations of Rule-Based Intelligent Systems")
    for lim in LIMITATIONS:
        with st.expander(lim["title"], expanded=True):
            st.write(lim["explanation"])
            st.write(f"**Practical example:** {lim['example']}")
            st.write(f"**Mitigation in IDSL:** {lim['mitigation']}")


def page_ml_demo():
    st.header("🧪 Machine Learning Demo (separate from the grading engine)")
    st.warning("This page is a teaching comparison only. The learned model **never** assigns real grades in IDSL - all actual grading is rule-based and explainable on the Grading page.")
    from app.ml_demo.demo import run_demo
    n = st.slider("Synthetic historical records", 100, 1000, 300, 50)
    if st.button("Train demo model"):
        with st.spinner("Training scikit-learn DecisionTree…"):
            res = run_demo(int(n))
        st.session_state.ml_result = res
    res = st.session_state.get("ml_result")
    if res:
        m = st.columns(4)
        m[0].metric("Records", len(res["data"])); m[1].metric("Train accuracy (demo)", f"{res['train_accuracy']*100:.1f}%")
        m[2].metric("Agreement with rules", f"{res['agreement_pct']:.1f}%"); m[3].metric("Features", ", ".join(res["feature_importance"].keys()))
        st.write("**Feature importances:**", res["feature_importance"])
        st.dataframe(res["data"].head(15), use_container_width=True)
        st.markdown("**Learned decision tree (rules the model discovered from data):**")
        st.code(res["tree_text"], language="text")


def page_setup():
    st.header("⚙️ Setup: Recommended IDE & Five Python Libraries")
    st.markdown("""
### Recommended IDE - Visual Studio Code (VS Code)
Download: https://code.visualstudio.com/download

**Why VS Code:** free and open-source; first-class Python support via the Microsoft Python
extension (IntelliSense, debugging, linting); integrated terminal and Git; lightweight yet
extensible; runs identically on Windows, macOS and Linux; ubiquitous in industry and academia.

**Installation procedure**
1. Install **Python 3.11+** from https://www.python.org/downloads/ (tick *Add python.exe to PATH* on Windows).
2. Install **VS Code** from the link above.
3. In VS Code open the Extensions view (`Ctrl+Shift+X`), install **Python** (Microsoft) and **Pylance**.
4. Open this project folder, create a virtual environment: `python -m venv .venv`
5. Activate it - Windows: `.venv\\Scripts\\activate` · macOS/Linux: `source .venv/bin/activate`
6. Select the interpreter: `Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv`.
7. Install dependencies: `pip install -r requirements.txt`
8. Verify: `python scripts/verify_install.py` and run the app: `streamlit run app/main.py`
""")
    st.markdown("### The five lecturer-required libraries (verified live below)")
    st.code("pip install numpy pandas matplotlib scikit-learn seaborn", language="bash")
    libs = [
        ("NumPy", "numpy", "Fast n-dimensional arrays and numerical maths - IDSL uses it for class statistics (mean/median/stdev)."),
        ("Pandas", "pandas", "Tabular dataframes - CSV import/export and result tables in the grading module."),
        ("Matplotlib", "matplotlib", "Core plotting library - publication figures in the DOCX report."),
        ("Scikit-learn", "sklearn", "Machine-learning toolkit - the DecisionTree in the separate ML demo."),
        ("Seaborn", "seaborn", "Statistical visualisation on Matplotlib - report histograms."),
    ]
    rows = []
    for label, mod, purpose in libs:
        try:
            m = __import__(mod)
            rows.append([label, getattr(m, "__version__", "installed"), "✔ importable", purpose])
        except Exception as exc:  # pragma: no cover
            rows.append([label, "NOT FOUND", f"✘ {exc}", purpose])
    st.table(pd.DataFrame(rows, columns=["Library", "Version in this environment", "Check", "Purpose in IDSL"]))
    st.caption("Additional project dependencies (Streamlit UI, Plotly charts, Pytest tests, python-docx report generation) are listed in requirements.txt with a stated purpose each.")


def page_about():
    st.header("📚 Documentation & About")
    st.markdown("""
**Project:** Intelligent Decision Systems Laboratory (IDSL) - CSE 437 practical.
**Aim:** demonstrate explainable rule-based decision systems through (1) an academic grading
engine and (2) a safe-by-construction traffic-light finite-state machine, then contrast
rules with machine learning.

**Run locally**
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app/main.py
pytest -q
```

**Repository layout** - `app/config` (grading policy) · `app/grading` (engine, analytics, CSV)
· `app/traffic` (decision rules + FSM simulator) · `app/ml_demo` (separated sklearn demo) ·
`app/analytics` (charts) · `app/education` (comparison content) · `tests/` · `docs/` (guides +
`IDSL_Practical_Report.docx`) · `assets/screenshots`.

**Known limitations:** default grade boundaries are proposed, not lecturer-confirmed; the
traffic simulator models one intersection with two phases in simulated time; the ML demo uses
synthetic data and reports training accuracy only.
    """)
    st.markdown(f"*{DISCLAIMER}*")


PAGES = {
    "🏠 Home Dashboard": page_home,
    "🎓 Grading System": page_grading,
    "🚦 Traffic Simulator": page_traffic,
    "📊 Analytics": page_analytics,
    "🤖 Rule-Based vs ML": page_vs_ml,
    "🧪 ML Demo (separate)": page_ml_demo,
    "⚙️ Setup & Libraries": page_setup,
    "📚 Docs & About": page_about,
}

with st.sidebar:
    st.markdown("## 🧪 IDSL")
    st.caption("Intelligent Decision Systems Laboratory · CSE 437")
    choice = st.radio("Navigate", list(PAGES.keys()))
    st.divider()
    st.caption("Rule-based grading boundaries are editable on the Grading page. The ML demo never grades real students.")

PAGES[choice]()
