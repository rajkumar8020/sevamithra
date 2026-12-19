from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_create_get_and_download_action_plan_pdf(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """POST /api/plans persists a plan and GET /api/plans/{id}/pdf returns PDF bytes."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'plans_test.db'}")
    get_settings.cache_clear()

    try:
        client = TestClient(app)

        # Save citizen profile first
        client.put(
            "/api/profile/plan-user",
            json={
                "occupation": "farmer",
                "age": 42,
                "state": "Telangana",
                "crop_damaged": True,
                "consent_given": True,
            },
        )

        created = client.post(
            "/api/plans",
            json={
                "session_id": "plan-user",
                "scheme_ids": ["pradhan-mantri-fasal-bima-yojana"],
                "language": "te",
                "need": "Crop loss support",
            },
        )
        assert created.status_code == 201
        plan = created.json()
        plan_id = plan["id"]
        assert plan["advisory_only"] is True
        assert plan["language"] == "te"
        assert plan["schemes"][0]["eligibility"]["overall_status"] == "Likely eligible"
        assert len(plan["permissions"]) >= 1
        assert len(plan["documents"]) >= 1
        assert len(plan["steps"]) >= 1

        fetched = client.get(f"/api/plans/{plan_id}")
        assert fetched.status_code == 200
        assert fetched.json()["id"] == plan_id

        pdf_resp = client.get(f"/api/plans/{plan_id}/pdf")
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content.startswith(b"%PDF-")
    finally:
        get_settings.cache_clear()
