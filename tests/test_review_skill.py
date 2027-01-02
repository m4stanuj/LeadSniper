import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
SPEC = importlib.util.spec_from_file_location("leadsniper_review_rank", ROOT / "scripts" / "rank.py")
RANK_MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RANK_MODULE)
rank = RANK_MODULE.rank


def test_offline_skill_example_runs_from_package_root():
    rows = json.loads(subprocess.check_output(
        [sys.executable, "scripts/rank.py", "references/sample.json"], cwd=ROOT
    ))
    assert len(rows) == 3
    assert rows[0]["score"] > rows[-1]["score"]
    assert rows[0]["matched_services"]


def test_numeric_budget_and_clear_intent_outscore_weak_tutorial():
    payload = {
        "profile": {"services": ["Python backend", "AI automation"]},
        "briefs": [
            {"title": "Hiring a Python developer for CRM automation",
             "body": "Budget $500. Founder needs an integration built next week."},
            {"title": "Just curious about a tutorial", "body": "Student project; no paid work."},
        ],
    }
    rows = rank(payload)
    assert rows[0]["row"] == 1
    assert rows[0]["breakdown"]["budget"] == 15
    assert rows[0]["breakdown"]["authority"] == 10
    assert rows[0]["matched_services"]


def test_budget_word_without_amount_does_not_receive_full_budget_score():
    rows = rank([{"title": "Need a developer; budget is not decided"}])
    assert rows[0]["breakdown"]["budget"] == 4
    assert rows[0]["score"] < 80


def test_missing_profile_and_unknown_fields_are_explicit():
    rows = rank([{"title": "Need help building a website"}])
    assert rows[0]["breakdown"]["service_fit"] == 0
    assert "budget" in rows[0]["missing_information"]
    assert "timeline" in rows[0]["missing_information"]
    assert any("service profile not supplied" in risk for risk in rows[0]["risks"])


def test_exact_duplicates_are_grouped_and_keep_original_row():
    payload = {"profile": {"services": ["AI automation"]}, "briefs": [
        {"title": "Need help building an AI automation"},
        {"title": "  NEED help building an AI automation  "},
    ]}
    rows = rank(payload)
    assert len(rows) == 1
    assert rows[0]["row"] == 1
    assert rows[0]["duplicates"] == [2]


def test_source_url_is_preserved_but_never_fetched():
    rows = rank([{"title": "Need a Python developer", "source_url": "https://example.com/job"}])
    assert rows[0]["source_url"] == "https://example.com/job"


@pytest.mark.parametrize("payload", [
    {"profile": [], "briefs": []},
    {"profile": {"services": "Python"}, "briefs": []},
    {"profile": {}, "briefs": "not an array"},
    {"briefs": [{"title": ""}]},
    {"briefs": [{"title": "Valid", "body": []}]},
])
def test_invalid_payloads_fail_closed(payload):
    with pytest.raises(ValueError):
        rank(payload)


def test_more_than_500_briefs_is_rejected():
    with pytest.raises(ValueError):
        rank([{"title": "x"} for _ in range(501)])
