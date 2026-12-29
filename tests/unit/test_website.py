"""Website tests: the GitHub Pages site must stay interactive and complete."""
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[2] / "site" / "index.html"


@pytest.fixture(scope="module")
def html():
    return SITE.read_text(encoding="utf-8")


def test_site_file_exists(html):
    assert len(html) > 5000


def test_no_long_dashes_anywhere(html):
    assert "\u2014" not in html and "\u2013" not in html


def test_grading_lab_controls_present(html):
    for element_id in ["qScore", "gradeBtn", "gradeResult", "addBtn", "sampleBtn",
                       "clearBtn", "csvBtn", "classTable", "classStats", "policyBtn"]:
        assert f'id="{element_id}"' in html, element_id


def test_traffic_lab_controls_present(html):
    for element_id in ["tPlay", "tStep1", "tStep5", "tPed", "tEmerg", "tFault",
                       "tReset", "tHistory", "tDecide"]:
        assert f'id="{element_id}"' in html, element_id


def test_full_rule_based_vs_ml_section(html):
    for text in ["Comparative table", "Knowledge representation", "Interpretability",
                 "Limited flexibility", "Difficult maintenance", "Lack of automatic learning"]:
        assert text in html, text


def test_interactive_js_engines_present(html):
    for fn in ["function gradeFromScore", "function createSim", "function trainDemo",
               "function buildTree", "function decideSignal"]:
        assert fn in html, fn
