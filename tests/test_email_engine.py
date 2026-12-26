from unittest.mock import MagicMock, patch

import cold_email_engine
from cold_email_engine import ColdEmailEngine


def test_engine_init_without_credentials(monkeypatch):
    monkeypatch.delenv("GMAIL_ADDRESS", raising=False)
    monkeypatch.delenv("GMAIL_APP_PASSWORD", raising=False)
    engine = ColdEmailEngine()
    assert engine.email_address == ""
    assert engine.app_password == ""
    assert engine.server is None
    assert engine.sent_count == 0
    assert engine.fail_count == 0


def test_smtp_connection_timeout(monkeypatch):
    monkeypatch.setenv("GMAIL_ADDRESS", "sender@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "app-pass")
    engine = ColdEmailEngine()

    with patch("cold_email_engine.smtplib.SMTP", side_effect=TimeoutError("SMTP timed out")):
        assert engine.connect() is False


def test_smtp_connection_success(monkeypatch):
    monkeypatch.setenv("GMAIL_ADDRESS", "sender@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "app-pass")
    engine = ColdEmailEngine()

    mock_smtp = MagicMock()
    with patch("cold_email_engine.smtplib.SMTP", return_value=mock_smtp) as smtp_cls:
        assert engine.connect() is True
        smtp_cls.assert_called_once_with("smtp.gmail.com", 587)
        mock_smtp.starttls.assert_called_once()
        mock_smtp.login.assert_called_once_with("sender@example.com", "app-pass")


def test_template_personalization_fallback(monkeypatch):
    monkeypatch.setenv("GMAIL_ADDRESS", "sender@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "app-pass")
    monkeypatch.setattr(cold_email_engine, "_LLM_MODULE", None)
    engine = ColdEmailEngine()

    subject, body = engine.generate_pitch({"Username": "Anuj", "Company": "M4STCLAW"})
    assert "M4STCLAW" in subject
    assert "Hi Anuj," in body
    assert "at M4STCLAW" in body

    subject_na, body_na = engine.generate_pitch({"Username": "DevUser", "Company": "N/A"})
    assert "at N/A" not in subject_na
    assert "Hi DevUser," in body_na


def test_send_email_requires_explicit_global_and_per_lead_consent(monkeypatch):
    monkeypatch.setenv("GMAIL_ADDRESS", "sender@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "app-pass")
    monkeypatch.delenv("M4ST_ENABLE_OUTBOUND_EMAIL", raising=False)
    engine = ColdEmailEngine()
    engine.server = MagicMock()

    assert engine.send_email(
        "lead@example.com", "Hello", "Body",
        outreach_consent=True, consent_evidence="user opt-in"
    ) is False
    monkeypatch.setenv("M4ST_ENABLE_OUTBOUND_EMAIL", "true")
    assert engine.send_email("lead@example.com", "Hello", "Body") is False
    assert engine.sent_count == 0
    engine.server.send_message.assert_not_called()

    assert engine.send_email(
        "lead@example.com", "Hello", "Body",
        outreach_consent=True, consent_evidence="user opt-in"
    ) is True
    assert engine.sent_count == 1
    assert engine.log[-1]["status"] == "sent"

    engine.server.send_message.side_effect = RuntimeError("Relay error")
    assert engine.send_email(
        "lead2@example.com", "Hello", "Body",
        outreach_consent=True, consent_evidence="user opt-in"
    ) is False
    assert engine.fail_count == 1
    assert engine.log[-1]["status"].startswith("failed:")
