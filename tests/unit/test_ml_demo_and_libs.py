import importlib

import pytest

from app.ml_demo.demo import FEATURES, run_demo


def test_ml_demo_trains_and_is_separate():
    res = run_demo(n=120, seed=7)
    assert 0.0 < res["train_accuracy"] <= 1.0
    assert 0.0 <= res["agreement_pct"] <= 100.0
    assert set(res["feature_importance"]) == set(FEATURES)
    assert "score" in res["tree_text"]


@pytest.mark.parametrize("mod", ["numpy", "pandas", "matplotlib", "sklearn", "seaborn"])
def test_five_lecturer_libraries_importable(mod):
    module = importlib.import_module(mod)
    assert getattr(module, "__version__", None)
