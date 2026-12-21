# Installation Guide — IDSL (CSE 437)

## 1. Recommended IDE: Visual Studio Code

**Download:** https://code.visualstudio.com/download

VS Code is recommended because it is free and open source, has excellent Python
support through the Microsoft Python/Pylance extensions (IntelliSense,
debugging, linting), includes an integrated terminal and Git, is lightweight,
and behaves identically on Windows, macOS and Linux.

## 2. Install Python

1. Download Python 3.11+ from https://www.python.org/downloads/
2. Windows: tick **Add python.exe to PATH** during setup.
3. Verify in a terminal: `python --version`

## 3. Install VS Code + Python extension

1. Install VS Code from the link above.
2. Extensions view (`Ctrl+Shift+X`): install **Python** (Microsoft) and **Pylance**.
3. Open the IDSL project folder in VS Code.

## 4. Virtual environment & interpreter

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

In VS Code: `Ctrl+Shift+P` → *Python: Select Interpreter* → choose `.venv`.

## 5. Install the five required libraries (+ project dependencies)

```bash
pip install numpy pandas matplotlib scikit-learn seaborn   # lecturer requirement
pip install -r requirements.txt                              # full reproducible set
python scripts/verify_install.py                             # proves installation
```

| Library | Purpose in IDSL |
|---|---|
| NumPy | Class statistics (mean/median/stdev) |
| Pandas | CSV import/export, result tables |
| Matplotlib | Report figures |
| Scikit-learn | Separated ML comparison demo |
| Seaborn | Statistical histograms in report |

Additional justified dependencies: Streamlit (UI), Plotly (interactive charts),
Pytest (tests), python-docx (report generation), Pillow (images).

## 6. Run

```bash
streamlit run app/main.py          # interactive application
python scripts/run_grading_demo.py # headless demo
pytest -q                          # tests
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| `python` not recognised (Windows) | Reinstall Python with *Add to PATH*, or use `py -3.11` |
| ModuleNotFoundError | Activate `.venv` first; run `pip install -r requirements.txt` |
| Wrong interpreter in VS Code | Re-select `.venv` interpreter (step 4) |
| Port 8501 in use | `streamlit run app/main.py --server.port 8502` |
| pip version warnings | `pip install --upgrade pip` |
