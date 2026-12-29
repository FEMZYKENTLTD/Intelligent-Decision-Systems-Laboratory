# User Guide - IDSL

Run: `streamlit run app/main.py`, then use the sidebar.

## 🏠 Home Dashboard
Overview metrics (students, average, pass rate, top score) once a class is
loaded, and a checklist mapping each lecturer requirement to its page.

## 🎓 Grading System
- **Grading policy**: edit lower bounds/pass mark and *Apply* - invalid policies
  (gaps/overlaps) are rejected with an explanation. Default: A 70-100, B 60-69,
  C 50-59, D 45-49, E 40-44, F 0-39 (proposed scale).
- **Quick grade**: type any value (e.g. `72`, `-5`, `abc`) for an explained
  decision or a clear invalid-input error.
- **Class manager**: add students (IDs must match the IDSL001 format - uppercase letters plus exactly three digits, so IDSL01 is rejected; duplicate IDs also rejected), load the 15-student
  sample class, clear, or import CSV with headers `student_id,name,score[,course]`
  (row errors are listed; first duplicate wins).
- Search/filter the table; view statistics; pick a student for a result card;
  download the full class report CSV.

## 🚦 Traffic Simulator
1. Try the simple decision rules (including invalid inputs like `purple`).
2. Set green/yellow/clearance seconds, *Apply & reset*.
3. Drive the simulation: Pause/Resume, Step +1s/+5s, auto-run checkbox,
   AUTO/MANUAL modes (+*Manual advance*), Pedestrian request, Emergency hold &
   clear, Inject/Clear fault, Reset. Watch lamps, countdown, next state and the
   transition history. The safety line always reads *HELD*.

## 📊 Analytics
Grade distribution and score histogram for the loaded class, with statistics.

## 🤖 Rule-Based vs ML (+ 🧪 ML Demo)
Definitions, comparison table, worked examples, and the three limitations of
rule-based systems. The ML Demo page trains a decision tree on synthetic
historical data and reports its agreement with the rules - it never assigns
real grades.

## ⚙️ Setup & Libraries / 📚 Docs & About
VS Code procedure, the five libraries with live import/version checks, run
commands and limitations.
