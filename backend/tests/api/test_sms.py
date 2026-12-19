from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.rate_limit import sms_rate_limiter
from app.db.session import init_db
from app.main import app


def test_sms_checklist_and_plan_endpoints(monkeypatch, tmp_path) -> None:
    """SMS endpoints validate Indian mobile numbers and return masked links."""
    db_file = tmp_path / "sms_test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("SMS_PROVIDER", "mock")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "mock")
    get_settings.cache_clear()
    sms_rate_limiter.reset()
    init_db()

    try:
        client = TestClient(app)
        # Invalid mobile -> 422
        bad = client.post(
            "/api/sms/checklist",
            json={
                "mobile": "12345",
                "scheme_ids": ["pradhan-mantri-fasal-bima-yojana"],
                "language": "en",
            },
        )
        assert bad.status_code == 422

        # Valid mobile -> 200 masked number and PDF URL
        ok = client.post(
            "/api/sms/checklist",
            json={
                "mobile": "+91 98765-43210",
                "scheme_ids": ["pradhan-mantri-fasal-bima-yojana"],
                "language": "te",
                "checked": ["Identity proof"],
            },
        )
        assert ok.status_code == 200
        assert ok.headers["cache-control"] == "no-store"
        body = ok.json()
        assert body["masked_mobile"] == "******3210"
        assert body["delivery"] == "console"
        assert "/api/checklist?" in body["download_url"]
        assert "format=pdf" in body["download_url"]
        assert "language=te" in body["download_url"]

        # Unknown plan -> 404
        missing_plan = client.post(
            "/api/sms/plan",
            json={
                "mobile": "9876543210",
                "plan_id": "nonexistent123",
                "language": "en",
            },
        )
        assert missing_plan.status_code == 404

        # Create a real plan then send SMS link
        created = client.post(
            "/api/plans",
            json={
                "session_id": "sms-user-1",
                "scheme_ids": ["pradhan-mantri-fasal-bima-yojana"],
                "language": "hi",
            },
        )
        assert created.status_code == 201
        plan_id = created.json()["id"]

        plan_sms = client.post(
            "/api/sms/plan",
            json={
                "mobile": "9876543210",
                "plan_id": plan_id,
                "language": "hi",
            },
        )
        assert plan_sms.status_code == 200
        assert plan_sms.headers["cache-control"] == "no-store"
        assert plan_sms.json()["masked_mobile"] == "******3210"
        assert f"/api/plans/{plan_id}/pdf" in plan_sms.json()["download_url"]
    finally:
        sms_rate_limiter.reset()
        get_settings.cache_clear()
