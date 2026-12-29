# Requirements Compliance Matrix — IDSL

| # | Lecturer / brief requirement | Implementation | Evidence |
|---|---|---|---|
| 1 | Recommend one computer IDE | VS Code recommended with rationale | Setup page; docs/INSTALLATION.md §1; Report §8 |
| 2 | Install a Python IDE | Step-by-step Python + VS Code + extension + interpreter setup | INSTALLATION.md §2–4; Report §9 |
| 3 | Install five Python libraries | NumPy, Pandas, Matplotlib, Scikit-learn, Seaborn via pip + requirements.txt | `scripts/verify_install.py` output; Report §10–11 |
| 4 | Grading system program | Full Grading module (policy, validation, explanations, CSV, analytics) | Grading page; `app/grading/`; Report §13–14 |
| 5 | Simple traffic-light decision system | Red→STOP, Yellow→PREPARE, Green→GO, invalid reported + advanced FSM simulator | Traffic page; `app/traffic/`; Report §15–16 |
| 6 | Rule-Based AI vs Machine Learning | Definitions, how each works, comparison table, examples, separated ML demo | RB-vs-ML page; `app/education/`; Report §17 |
| 7 | Three limitations of Rule-Based AI | Flexibility, maintenance, no learning — each with example + mitigation | RB-vs-ML page; Report §18 |
| — | Modular architecture, tests, ZIP, DOCX report | app/ + tests/ (65 passing) + DOCX + IDSL.zip | README; docs/IDSL_Practical_Report.docx |

Default grading boundaries (A 70–100 … F 0–39) are a proposed, editable policy —
explicitly not presented as lecturer-confirmed.
