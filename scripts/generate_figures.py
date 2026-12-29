"""Generate report figures + dashboard panels from REAL engine outputs.

Run: python scripts/generate_figures.py
Outputs go to assets/screenshots/. Browser screenshots could not be captured
in the sandbox (Chromium download blocked), so these panels render the
actual grading/traffic outputs produced by the application engines.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import seaborn as sns

from app.analytics.charts import save_static_charts
from app.config.grading_policy import default_policy
from app.grading.analytics import summarise
from app.grading.engine import GradingEngine
from app.grading.sample_data import SAMPLE_STUDENTS
from app.traffic.simulator import PhaseConfig, TrafficSimulator

OUT = Path(__file__).resolve().parent.parent / "assets" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid", font_scale=1.05)

engine = GradingEngine()
graded = engine.grade_many(list(SAMPLE_STUDENTS))
summary = summarise(graded, [b.grade for b in default_policy().bands])
scores = [g.score for g in graded]

# 1-2 charts
save_static_charts(summary.grade_distribution, scores, str(OUT / "figure"))

# 3 grading scale bar - narrow bands (E, D) get staggered labels below
# the bar so nothing is congested: grade letter inside, range outside.
fig, ax = plt.subplots(figsize=(10, 3.4))
colors = {"A": "#1E8449", "B": "#2E86AB", "C": "#7FB3D5", "D": "#F2C14E", "E": "#E67E22", "F": "#C0392B"}
for b in default_policy().bands:
    width = b.max_score - b.min_score + 1
    centre = (b.min_score + b.max_score) / 2
    ax.barh(0, width, left=b.min_score, height=0.52, color=colors[b.grade], edgecolor="white", linewidth=1.2)
    ax.text(centre, 0, b.grade, ha="center", va="center", color="white", fontsize=13, weight="bold")
    if width >= 12:  # wide band: range fits inside, under the letter never used
        ax.text(centre, -0.48, f"{b.min_score:g}-{b.max_score:g}", ha="center", va="center",
                color="#16222E", fontsize=10, weight="bold")
    else:  # narrow band (E, D): staggered range labels below with a leader line
        y = -0.62 if b.grade == "D" else -1.02
        ax.plot([centre, centre], [-0.26, y + 0.14], color="#5A6B7B", lw=1)
        ax.text(centre, y, f"{b.min_score:g}-{b.max_score:g}", ha="center", va="center",
                color="#16222E", fontsize=10, weight="bold")
ax.set_xlim(0, 100); ax.set_ylim(-1.35, 0.55); ax.set_yticks([])
ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.tick_params(axis="x", labelsize=9)
ax.set_xlabel("Score", fontsize=11)
ax.set_title("IDSL Default Grading Scale (proposed, editable policy)", fontsize=12)
fig.tight_layout(); fig.savefig(OUT / "figure_grading_scale.png", dpi=200); plt.close(fig)

# 4 traffic lamps panel (real simulator states)
sim = TrafficSimulator(PhaseConfig(6, 2, 2))
snapshots = []
for _ in range(3):
    snapshots.append(sim.snapshot())
    for _ in range(4):
        sim.tick(2)
fig, axes = plt.subplots(1, 3, figsize=(9, 3.6))
for ax, snap in zip(axes, snapshots):
    ax.set_title(f"NS: {snap['ns_action']}\nEW: {snap['ew_action']}\nNext: {snap['next_state']}", fontsize=9)
    ax.axis("off")
    for i, (lamp, key) in enumerate([("RED", "ns_lamp"), ("YELLOW", "ns_lamp"), ("GREEN", "ns_lamp")]):
        on = snap[key] == lamp or (lamp == "RED" and snap[key] == "EMERGENCY")
        col = {"RED": "#FF3B30", "YELLOW": "#FFCC00", "GREEN": "#28D17C"}[lamp] if on else "#3A3A44"
        ax.add_patch(patches.Circle((0.5, 0.75 - 0.25 * i), 0.11, facecolor=col, edgecolor="#222"))
    ax.set_xlim(0.25, 0.75); ax.set_ylim(0.05, 0.95); ax.set_aspect("equal")
fig.suptitle("IDSL Traffic Simulator - North-South lamps (EW is always RED while NS moves)")
fig.tight_layout(); fig.savefig(OUT / "figure_traffic_panel.png", dpi=200); plt.close(fig)

# 5 FSM diagram
fig, ax = plt.subplots(figsize=(8.5, 3.4)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4)
boxes = [("NS GREEN\nGO", "#28D17C", 0.5), ("NS YELLOW\nPREPARE", "#FFCC00", 2.8),
         ("ALL-RED\nCLEARANCE", "#FF3B30", 5.1), ("EW GREEN\nGO", "#28D17C", 7.4)]
for label, col, x in boxes:
    ax.add_patch(patches.FancyBboxPatch((x, 1.6), 1.9, 1.1, boxstyle="round,pad=0.08", facecolor=col, edgecolor="#333"))
    ax.text(x + 0.95, 2.15, label, ha="center", va="center", fontsize=9, weight="bold")
for x in (2.4, 4.7, 7.0):
    ax.annotate("", xy=(x + 0.35, 2.15), xytext=(x, 2.15), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate("", xy=(1.4, 1.5), xytext=(8.3, 1.5), arrowprops=dict(arrowstyle="->", lw=2, color="#555", ls="--"))
ax.text(4.8, 1.25, "EW phase repeats symmetrically (EW GREEN → YELLOW → ALL-RED → NS GREEN …)", ha="center", fontsize=8, color="#555")
for txt, y in [("EMERGENCY / FAULT from any state → held all-red / flashing amber (safe state)", 0.7),
               ("Pedestrian request → served during ALL-RED clearance", 0.25)]:
    ax.text(5, y, txt, ha="center", fontsize=8.5, style="italic")
ax.set_title("Traffic Finite-State Machine - safe transitions only; NS and EW never move together", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "figure_traffic_fsm.png", dpi=200); plt.close(fig)

# 6 results table panel
fig, ax = plt.subplots(figsize=(8.5, 4.6)); ax.axis("off")
rows = [[g.student_id, g.name, f"{g.score:g}", g.grade, g.remark, "Pass" if g.passed else "Fail", str(g.rank)]
        for g in sorted(graded, key=lambda x: x.rank)]
tbl = ax.table(cellText=rows, colLabels=["ID", "Name", "Score", "Grade", "Remark", "Result", "Rank"],
               loc="center", cellLoc="center")
tbl.auto_set_font_size(False); tbl.set_fontsize(8.5); tbl.scale(1, 1.35)
for (r, c), cell in tbl.get_celld().items():
    if r == 0:
        cell.set_facecolor("#14608C"); cell.set_text_props(color="white", weight="bold")
    elif c == 3:
        cell.set_facecolor({"A": "#D5F5E3", "B": "#D6EAF8", "C": "#EBF5FB", "D": "#FEF9E7", "E": "#FDEBD0", "F": "#FADBD8"}.get(rows[r-1][3], "white"))
ax.set_title(f"IDSL Sample Class Results - mean {summary.mean:.1f}, pass rate {summary.pass_rate:.0f}%", fontsize=11, pad=12)
fig.tight_layout(); fig.savefig(OUT / "figure_grading_table.png", dpi=200); plt.close(fig)

# 7 architecture diagram
fig, ax = plt.subplots(figsize=(9, 4.2)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
layers = [("Streamlit UI  (app/main.py - 8 pages)", "#14608C", 4.2),
          ("Grading engine · CSV IO · Analytics", "#2E86AB", 3.2),
          ("Traffic FSM simulator · Decision rules", "#1E8449", 2.2),
          ("Policy config · ML demo (separated) · Charts · Education content", "#7D3C98", 1.2),
          ("Tests (pytest) · DOCX report · ZIP package", "#555555", 0.2)]
for label, col, y in layers:
    ax.add_patch(patches.FancyBboxPatch((1.2, y), 7.6, 0.75, boxstyle="round,pad=0.05", facecolor=col, edgecolor="white"))
    ax.text(5, y + 0.37, label, ha="center", va="center", color="white", fontsize=10, weight="bold")
ax.set_title("IDSL System Architecture - modular, testable, no logic in the UI layer", fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "figure_architecture.png", dpi=200); plt.close(fig)

print("Figures written to", OUT)
for p in sorted(OUT.glob("*.png")):
    print(" ", p.name, p.stat().st_size)
print(f"Sample class: mean={summary.mean:.2f} median={summary.median} pass_rate={summary.pass_rate:.1f}% dist={summary.grade_distribution}")
