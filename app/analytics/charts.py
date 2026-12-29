"""Chart helpers (Plotly for the UI, Matplotlib/Seaborn for static figures)."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns


def grade_distribution_fig(distribution: dict[str, int]):
    frame = pd.DataFrame({"Grade": list(distribution.keys()), "Students": list(distribution.values())})
    fig = px.bar(frame, x="Grade", y="Students", color="Grade", title="Grade Distribution",
                 text="Students", color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(xaxis_title="Grade", yaxis_title="Number of students", showlegend=False)
    return fig


def score_histogram_fig(scores: list[float], pass_mark: float = 40.0):
    frame = pd.DataFrame({"score": scores})
    fig = px.histogram(frame, x="score", nbins=10, title="Score Distribution",
                       color_discrete_sequence=["#2E86AB"])
    fig.add_vline(x=pass_mark, line_dash="dash", line_color="crimson",
                  annotation_text=f"Pass mark {pass_mark:g}")
    fig.update_layout(xaxis_title="Score", yaxis_title="Students")
    return fig


def save_static_charts(distribution: dict[str, int], scores: list[float], out_prefix: str) -> dict[str, str]:
    """Save publication figures ▲ used in the DOCX report (Matplotlib + Seaborn)."""
    sns.set_theme(style="whitegrid", font_scale=1.1)
    paths = {}
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(list(distribution.keys()), list(distribution.values()), color="#2E86AB", edgecolor="white")
    ax.set_xlabel("Grade"); ax.set_ylabel("Number of students"); ax.set_title("IDSL - Grade Distribution")
    for i, v in enumerate(distribution.values()):
        ax.text(i, v + 0.05, str(v), ha="center", va="bottom")
    fig.tight_layout(); p = f"{out_prefix}_grade_distribution.png"; fig.savefig(p, dpi=200); plt.close(fig); paths["distribution"] = p

    fig, ax = plt.subplots(figsize=(7, 4.2))
    sns.histplot(scores, bins=10, color="#2E86AB", edgecolor="white", ax=ax)
    ax.axvline(40, color="crimson", linestyle="--", label="Pass mark (40)")
    ax.set_xlabel("Score"); ax.set_ylabel("Students"); ax.set_title("IDSL - Score Distribution"); ax.legend()
    fig.tight_layout(); p = f"{out_prefix}_score_histogram.png"; fig.savefig(p, dpi=200); plt.close(fig); paths["histogram"] = p
    return paths
