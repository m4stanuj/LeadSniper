import json
from unittest.mock import MagicMock, patch

from github_lead_scraper import scrape_github_leads


def _mock_response(payload: object) -> MagicMock:
    resp = MagicMock()
    resp.read.return_value = json.dumps(payload).encode("utf-8")
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def test_scrape_github_profiles_does_not_collect_email_addresses(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_testtoken123")
    search_payload = {
        "items": [{
            "login": "alice",
            "html_url": "https://github.com/alice",
            "url": "https://api.github.com/users/alice",
        }]
    }
    profile_payload = {
        "email": "private@example.com",
        "company": "Acme AI",
        "blog": "https://acme.ai",
    }
    captured_urls = []

    def fake_urlopen(req, timeout=10):
        captured_urls.append(req.full_url)
        if "search/users" in req.full_url:
            return _mock_response(search_payload)
        return _mock_response(profile_payload)

    with patch("github_lead_scraper.urllib.request.urlopen", side_effect=fake_urlopen):
        leads = scrape_github_leads("AI+Agency", max_pages=1)

    assert leads == [{
        "Username": "alice",
        "Company": "Acme AI",
        "Website/Blog": "https://acme.ai",
        "GitHub URL": "https://github.com/alice",
    }]
    assert all("events/public" not in url for url in captured_urls)
    assert "Email" not in leads[0]
