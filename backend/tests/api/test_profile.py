from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_profile_consent_save_read_delete_and_pii_rejection(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Profile save requires consent, forbids PII IDs, and supports get/delete."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'profile_test.db'}")
    get_settings.cache_clear()

    try:
        client = TestClient(app)

        # Missing consent -> 400
        no_consent = client.put(
            "/api/profile/user-1",
            json={"occupation": "farmer", "age": 35, "consent_given": False},
        )
        assert no_consent.status_code == 400

        # Extra PII field (e.g. aadhaar) -> 422
        pii_extra = client.put(
            "/api/profile/user-1",
            json={
                "occupation": "farmer",
                "aadhaar": "1234-5678-9012",
                "consent_given": True,
            },
        )
        assert pii_extra.status_code == 422

        # Aadhaar pattern inside mandal field -> 422
        pii_pattern = client.put(
            "/api/profile/user-1",
            json={
                "mandal": "1234 5678 9012",
                "consent_given": True,
            },
        )
        assert pii_pattern.status_code == 422

        # Valid save with consent -> 200
        saved = client.put(
            "/api/profile/user-1",
            json={
                "occupation": "farmer",
                "age": 35,
                "state": "Telangana",
                "district": "Warangal",
                "mandal": "Hanamkonda",
                "crop_damaged": True,
                "consent_given": True,
            },
        )
        assert saved.status_code == 200
        assert saved.json()["occupation"] == "farmer"
        assert saved.json()["consent_given"] is True

        # Retrieve -> 200
        fetched = client.get("/api/profile/user-1")
        assert fetched.status_code == 200
        assert fetched.json()["district"] == "Warangal"

        # Delete -> 200 and then GET -> 404
        deleted = client.delete("/api/profile/user-1")
        assert deleted.status_code == 200
        assert deleted.json()["deleted"] is True

        after_delete = client.get("/api/profile/user-1")
        assert after_delete.status_code == 404
    finally:
        get_settings.cache_clear()
