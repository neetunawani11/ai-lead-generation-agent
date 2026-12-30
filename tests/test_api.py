"""API tests using an isolated temporary SQLite database."""

import importlib

from fastapi.testclient import TestClient

from app.config import settings


def test_create_and_list_leads(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "test.db"))
    monkeypatch.setattr(settings, "llm_api_key", None)
    monkeypatch.setattr(settings, "n8n_webhook_url", None)

    import app.main as main_module
    importlib.reload(main_module)

    with TestClient(main_module.app) as client:
        response = client.post(
            "/leads",
            json={
                "name": "Asha Patel",
                "email": "asha@example.com",
                "message": "We are interested in purchasing an AI chatbot urgently.",
            },
        )
        assert response.status_code == 201
        created = response.json()
        assert created["priority"] == "high"
        assert created["score"] == 85
        assert created["source"] == "rules"

        listing = client.get("/leads")
        assert listing.status_code == 200
        assert len(listing.json()) == 1
        assert listing.json()[0]["email"] == "asha@example.com"


def test_rejects_invalid_email(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "invalid.db"))

    import app.main as main_module
    importlib.reload(main_module)

    with TestClient(main_module.app) as client:
        response = client.post(
            "/leads",
            json={
                "name": "Test Person",
                "email": "not-an-email",
                "message": "I would like more information about your service.",
            },
        )
        assert response.status_code == 422


def test_missing_lead_returns_404(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "missing.db"))

    import app.main as main_module
    importlib.reload(main_module)

    with TestClient(main_module.app) as client:
        response = client.get("/leads/999")
        assert response.status_code == 404
