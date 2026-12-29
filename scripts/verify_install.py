"""Verify the five lecturer-required libraries (and IDSL extras) import."""
import importlib
import sys

MODULES = ["numpy", "pandas", "matplotlib", "sklearn", "seaborn", "streamlit", "plotly", "pytest"]
failed = []
for name in MODULES:
    try:
        m = importlib.import_module(name)
        print(f"OK    {name:12s} version {getattr(m, '__version__', 'n/a')}")
    except Exception as exc:
        failed.append(name)
        print(f"FAIL  {name:12s} {exc}")
print(f"\nPython {sys.version.split()[0]}")
if failed:
    print("Missing:", ", ".join(failed), "- run: pip install -r requirements.txt")
    raise SystemExit(1)
print("All libraries verified successfully.")
