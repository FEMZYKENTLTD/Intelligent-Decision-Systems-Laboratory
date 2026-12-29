"""OPTIONAL machine-learning comparison demo - deliberately separate
from the rule-based grading engine.

A scikit-learn DecisionTree is trained on synthetic *historical* student
records (features: score, attendance %, study hours) to predict the
outcome label "Distinction / Pass / Fail". The demo then measures how
often the learned model agrees with the rule-based grading engine.
This never feeds back into real grading decisions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

from app.grading.engine import GradingEngine

FEATURES = ["score", "attendance_pct", "study_hours"]


def generate_history(n: int = 300, seed: int = 42) -> pd.DataFrame:
    """Synthetic historical data with a transparent labelling rule."""
    rng = np.random.default_rng(seed)
    score = rng.integers(0, 101, n).astype(float)
    attendance = np.clip(score * 0.4 + rng.normal(45, 15, n), 0, 100)
    study = np.clip(score * 0.15 + rng.normal(12, 5, n), 0, 40)
    frame = pd.DataFrame({"score": score, "attendance_pct": attendance.round(1),
                          "study_hours": study.round(1)})

    def label(r):
        # Historical outcome definition used only to train the demo model.
        s = 0.6 * r.score + 0.3 * r.attendance_pct + 0.5 * r.study_hours
        return "Distinction" if s >= 68 else ("Pass" if s >= 38 else "Fail")

    frame["outcome"] = frame.apply(label, axis=1)
    return frame


def train_demo_model(frame: pd.DataFrame):
    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(frame[FEATURES], frame["outcome"])
    accuracy = float(model.score(frame[FEATURES], frame["outcome"]))  # train accuracy (demo)
    return model, accuracy


def compare_with_rules(frame: pd.DataFrame, model) -> dict:
    """Agreement between the ML model and the rule-based engine."""
    engine = GradingEngine()
    rule_labels, model_labels = [], []
    for _, r in frame.iterrows():
        g = engine.grade(float(r.score)).grade
        rule_labels.append("Distinction" if g == "A" else ("Pass" if g not in ("F",) else "Fail"))
    model_labels = list(model.predict(frame[FEATURES]))
    agree = sum(1 for a, b in zip(rule_labels, model_labels) if a == b)
    return {
        "agreement_pct": agree / len(frame) * 100 if len(frame) else 0.0,
        "rule_labels": rule_labels, "model_labels": model_labels,
        "feature_importance": dict(zip(FEATURES, model.feature_importances_.round(3))),
        "tree_text": export_text(model, feature_names=FEATURES),
    }


def run_demo(n: int = 300, seed: int = 42) -> dict:
    frame = generate_history(n, seed)
    model, acc = train_demo_model(frame)
    comp = compare_with_rules(frame, model)
    return {"data": frame, "model": model, "train_accuracy": acc, **comp}
