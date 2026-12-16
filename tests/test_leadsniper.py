"""Smoke and regression tests for LeadSniper modules."""
import importlib
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_github_lead_scraper_imports_and_headers():
    mod = importlib.import_module("github_lead_scraper")
    assert hasattr(mod, "os")
    assert callable(mod.scrape_github_leads)
    assert callable(mod.get_email_from_events)


def test_fresh_gig_scanner_keywords():
    mod = importlib.import_module("fresh_gig_scanner")
    assert "python" in mod.SKILL_KEYWORDS
    assert len(mod.SUBREDDITS_AND_QUERIES) >= 5


def test_openwork_config_empty_does_not_resolve_to_cwd(monkeypatch):
    monkeypatch.delenv("OPENWORK_CONFIG", raising=False)
    mod = importlib.reload(importlib.import_module("leadsniper"))
    assert mod._M4ST_ROOT is None

    email_mod = importlib.reload(importlib.import_module("cold_email_engine"))
    assert email_mod._M4ST_ROOT is None


def test_export_leads_handles_mixed_keys(tmp_path):
    mod = importlib.import_module("leadsniper")
    mixed = [
        {"platform": "reddit", "author": "alice", "title": "Need automation", "score": 80},
        {"platform": "github", "username": "bob", "email": "bob@example.com", "followers": 12, "score": 54},
    ]
    base = str(tmp_path / "mixed_leads")
    json_file, csv_file = mod.export_leads(mixed, base_name=base)
    assert os.path.exists(json_file)
    assert os.path.exists(csv_file)

    import csv

    with open(csv_file, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["author"] == "alice"
    assert rows[1]["email"] == "bob@example.com"
