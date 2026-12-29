"""Build IDSL.zip — complete project under one root folder, caches excluded."""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "IDSL.zip"
ROOTNAME = "Intelligent-Decision-Systems-Laboratory"
EXCLUDE_DIRS = {".venv", ".git", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules"}
EXCLUDE_FILES = {"IDSL.zip"}

def included(p: Path) -> bool:
    rel = p.relative_to(ROOT)
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return False
    if p.name in EXCLUDE_FILES or p.suffix == ".pyc":
        return False
    return True

def main():
    if OUT.exists():
        OUT.unlink()
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            if p.is_file() and included(p):
                z.write(p, f"{ROOTNAME}/{p.relative_to(ROOT)}")
                count += 1
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        names = z.namelist()
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes), {count} files, testzip={bad}")
    print(f"All under single root '{ROOTNAME}/': {all(n.startswith(ROOTNAME + '/') for n in names)}")
    for required in ["README.md", "requirements.txt", "docs/IDSL_Practical_Report.docx",
                     "app/main.py", "tests/unit/test_grading_engine.py"]:
        print(f"  {'OK ' if f'{ROOTNAME}/{required}' in names else 'MISSING'} {required}")

if __name__ == "__main__":
    main()
