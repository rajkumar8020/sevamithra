from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_submit_feedback_and_reject_pii(tmp_path: Path, monkeypatch) -> None:
    """POST /api/feedback saves valid feedback and blocks Aadhaar/PAN numbers."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'feedback_test.db'}")
    get_settings.cache_clear()

    try:
        client = TestClient(app)

        bad = client.post(
            "/api/feedback",
            json={
                "session_id": "fb-1",
                "category": "escalation",
                "message": "My Aadhaar is 1234 5678 9012 please help",
            },
        )
        assert bad.status_code == 422

        good = client.post(
            "/api/feedback",
            json={
                "session_id": "fb-1",
                "category": "scheme_data",
                "scheme_id": "sample-farmer-crop-loss-relief",
                "rating": 5,
                "message": "Clear instructions and helpful checklist.",
            },
        )
        assert good.status_code == 201
        assert good.json()["status"] == "open"
    finally:
        get_settings.cache_clear()
