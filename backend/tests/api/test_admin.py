from pathlib import Path

from fastapi.testclient import TestClient

from app.api import admin as admin_api
from app.core.auth import create_admin_token, hash_password
from app.core.config import Settings, get_settings
from app.core.rate_limit import login_rate_limiter
from app.main import app


def test_admin_auth_crud_and_feedback_triage(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Admin routes require valid JWT, rate-limit login, and support CRUD + triage."""
    schemes_dir = tmp_path / "schemes"
    perms_dir = tmp_path / "permissions"
    schemes_dir.mkdir()
    perms_dir.mkdir()

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'admin_test.db'}")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("ADMIN_USERNAME", "admin")
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", hash_password("strong-pass-123"))
    monkeypatch.setenv("ADMIN_JWT_SECRET", "unit-test-secret-key-32-bytes-minimum")
    monkeypatch.setenv("RATE_LIMIT_LOGIN", "5/minute")
    monkeypatch.setattr(admin_api, "_get_schemes_dir", lambda _s: schemes_dir)
    monkeypatch.setattr(admin_api, "_get_permissions_dir", lambda _s: perms_dir)
    get_settings.cache_clear()
    login_rate_limiter.reset()

    try:
        client = TestClient(app)

        # Unauthenticated request -> 401
        assert client.get("/api/admin/schemes").status_code == 401

        # Expired token -> 401
        expired_settings = Settings(
            admin_jwt_secret="unit-test-secret-key-32-bytes-minimum",
            admin_token_expire_minutes=-5,
        )
        expired_token = create_admin_token("admin", expired_settings)
        assert (
            client.get(
                "/api/admin/schemes",
                headers={"Authorization": f"Bearer {expired_token}"},
            ).status_code
            == 401
        )

        # Wrong password -> 401
        bad_login = client.post(
            "/api/admin/login",
            json={"username": "admin", "password": "wrong"},
        )
        assert bad_login.status_code == 401

        # Valid login -> 200
        login_resp = client.post(
            "/api/admin/login",
            json={"username": "admin", "password": "strong-pass-123"},
        )
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Create, update, list, delete scheme
        sample_scheme = {
            "id": "sample-admin-test-scheme",
            "name": "SAMPLE Admin Created Scheme",
            "is_sample": True,
            "level": "state",
            "category": "agriculture",
            "benefit": "Sample test benefit",
            "eligibility": [],
            "documents": ["Identity proof"],
            "steps": ["Apply online"],
            "source_url": "https://example.gov.in/sample-admin-test-scheme",
            "last_verified": "2026-12-10",
        }
        created_scheme = client.post(
            "/api/admin/schemes",
            json=sample_scheme,
            headers=headers,
        )
        assert created_scheme.status_code == 201

        sample_scheme["benefit"] = "Updated sample benefit"
        updated_scheme = client.put(
            "/api/admin/schemes/sample-admin-test-scheme",
            json=sample_scheme,
            headers=headers,
        )
        assert updated_scheme.status_code == 200
        assert updated_scheme.json()["benefit"] == "Updated sample benefit"

        listed = client.get("/api/admin/schemes", headers=headers)
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        deleted_scheme = client.delete(
            "/api/admin/schemes/sample-admin-test-scheme",
            headers=headers,
        )
        assert deleted_scheme.status_code == 200

        # Create and delete permission
        sample_perm = {
            "id": "sample-admin-perm",
            "name": "SAMPLE Admin Permission",
            "is_sample": True,
            "level": "local",
            "category": "agriculture",
            "issuing_authority": "Mandal Office",
            "applies_when": [],
            "documents": ["Identity proof"],
            "steps": ["Submit request"],
            "source_url": "https://example.gov.in/sample-admin-perm",
            "last_verified": "2026-12-10",
        }
        assert (
            client.post(
                "/api/admin/permissions",
                json=sample_perm,
                headers=headers,
            ).status_code
            == 201
        )
        assert (
            client.delete(
                "/api/admin/permissions/sample-admin-perm",
                headers=headers,
            ).status_code
            == 200
        )

        # Submit feedback & triage in admin
        fb = client.post(
            "/api/feedback",
            json={
                "session_id": "citizen-99",
                "category": "escalation",
                "message": "Need help verifying mandal office address.",
            },
        )
        fb_id = fb.json()["id"]

        queue = client.get("/api/admin/feedback", headers=headers)
        assert queue.status_code == 200
        assert len(queue.json()) == 1

        patched = client.patch(
            f"/api/admin/feedback/{fb_id}",
            json={"status": "resolved", "admin_note": "Verified Mandal counter hours."},
            headers=headers,
        )
        assert patched.status_code == 200
        assert patched.json()["status"] == "resolved"
        assert patched.json()["admin_note"] == "Verified Mandal counter hours."
    finally:
        login_rate_limiter.reset()
        get_settings.cache_clear()


def test_admin_login_rate_limit(tmp_path: Path, monkeypatch) -> None:
    """POST /api/admin/login returns HTTP 429 after exceeding RATE_LIMIT_LOGIN."""
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", hash_password("pass123"))
    monkeypatch.setenv("RATE_LIMIT_LOGIN", "1/minute")
    get_settings.cache_clear()
    login_rate_limiter.reset()

    try:
        client = TestClient(app)
        first = client.post(
            "/api/admin/login",
            json={"username": "admin", "password": "wrong"},
        )
        second = client.post(
            "/api/admin/login",
            json={"username": "admin", "password": "wrong"},
        )
        assert first.status_code == 401
        assert second.status_code == 429
    finally:
        login_rate_limiter.reset()
        get_settings.cache_clear()
