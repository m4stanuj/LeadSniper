import json
import urllib.error
from unittest.mock import MagicMock, patch

from github_lead_scraper import get_email_from_events, scrape_github_leads


def _mock_response(payload: object) -> MagicMock:
    resp = MagicMock()
    resp.read.return_value = json.dumps(payload).encode("utf-8")
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def test_event_payload_parsing_skips_noreply():
    events = [
        {"type": "WatchEvent", "payload": {}},
        {
            "type": "PushEvent",
            "payload": {
                "commits": [
                    {"author": {"email": "12345+user@users.noreply.github.com"}},
                    {"author": {"email": "founder@example.com"}},
                ]
            },
        },
    ]
    with patch("github_lead_scraper.urllib.request.urlopen", return_value=_mock_response(events)):
        email = get_email_from_events("octocat", {"User-Agent": "test"})
    assert email == "founder@example.com"


def test_event_payload_handles_network_error():
    with patch(
        "github_lead_scraper.urllib.request.urlopen",
        side_effect=urllib.error.URLError("timeout"),
    ):
        assert get_email_from_events("octocat", {"User-Agent": "test"}) is None


def test_scrape_github_leads_uses_token_and_event_fallback(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_testtoken123")
    search_payload = {
        "items": [
            {
                "login": "alice",
                "html_url": "https://github.com/alice",
                "url": "https://api.github.com/users/alice",
            }
        ]
    }
    user_payload = {
        "email": None,
        "company": "Acme AI",
        "blog": "https://acme.ai",
    }
    events_payload = [
        {"type": "PushEvent", "payload": {"commits": [{"author": {"email": "alice@acme.ai"}}]}}
    ]

    captured_headers = []

    def fake_urlopen(req, timeout=10):
        captured_headers.append(dict(req.header_items()))
        if "search/users" in req.full_url:
            return _mock_response(search_payload)
        if "events/public" in req.full_url:
            return _mock_response(events_payload)
        return _mock_response(user_payload)

    with (
        patch("github_lead_scraper.urllib.request.urlopen", side_effect=fake_urlopen),
        patch("github_lead_scraper.time.sleep"),
    ):
        leads = scrape_github_leads("AI+Agency", max_pages=1)

    assert len(leads) == 1
    assert leads[0] == {
        "Username": "alice",
        "Email": "alice@acme.ai",
        "Company": "Acme AI",
        "Website/Blog": "https://acme.ai",
        "GitHub URL": "https://github.com/alice",
    }
    assert captured_headers[0].get("Authorization") == "Bearer ghp_testtoken123"
