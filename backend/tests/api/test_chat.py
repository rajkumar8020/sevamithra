from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.rate_limit import chat_rate_limiter
from app.main import app


def test_post_chat_farmer_query_returns_ranked_sample_scheme(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """POST /api/chat returns ranked SAMPLE farmer scheme with source_url & last_verified."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'chat_test.db'}")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("CHECKPOINT_DB_PATH", str(tmp_path / "checkpoints.sqlite"))
    get_settings.cache_clear()
    chat_rate_limiter.reset()

    try:
        client = TestClient(app)
        response = client.post(
            "/api/chat",
            json={
                "session_id": "citizen-001",
                "message": "I am a farmer and my crop failed",
                "language": "en",
            },
        )
    finally:
        get_settings.cache_clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload["advisory_only"] is True
    assert payload["category"] == "agriculture"
    assert payload["language"] == "en"
    assert len(payload["schemes"]) >= 1
    assert len(payload["document_checklist"]) >= 1

    top = payload["schemes"][0]
    assert top["id"] == "sample-farmer-crop-loss-relief"
    assert top["is_sample"] is True
    assert top["source_url"].startswith("https://example.gov.in/")
    assert top["last_verified"] == "2026-12-01"
    assert top["score"] > 0


def test_post_chat_interactive_interrupt_and_resume(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """POST /api/chat pauses when fields are missing and resumes with resume_profile."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'chat_hitl.db'}")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("CHECKPOINT_DB_PATH", str(tmp_path / "checkpoints.sqlite"))
    get_settings.cache_clear()
    chat_rate_limiter.reset()

    try:
        client = TestClient(app)
        paused = client.post(
            "/api/chat",
            json={
                "session_id": "hitl-api-1",
                "message": "I am a farmer and my crop failed",
                "interactive_interrupt": True,
            },
        )
        assert paused.status_code == 200
        assert paused.json()["interrupted"] is True
        assert "age" in paused.json()["missing_fields"]

        resumed = client.post(
            "/api/chat",
            json={
                "session_id": "hitl-api-1",
                "message": "resume",
                "resume_profile": {"age": 45, "state": "Telangana"},
            },
        )
        assert resumed.status_code == 200
        assert resumed.json()["interrupted"] is False
        assert (
            resumed.json()["schemes"][0]["eligibility_status"] == "Likely eligible"
        )
    finally:
        get_settings.cache_clear()


def test_post_chat_rate_limit(tmp_path: Path, monkeypatch) -> None:
    """POST /api/chat returns HTTP 429 when rate limit is exceeded."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'rate_test.db'}")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("CHECKPOINT_DB_PATH", str(tmp_path / "checkpoints.sqlite"))
    monkeypatch.setenv("RATE_LIMIT_CHAT", "1/minute")
    get_settings.cache_clear()
    chat_rate_limiter.reset()

    try:
        client = TestClient(app)
        first = client.post(
            "/api/chat",
            json={"session_id": "rate-1", "message": "farmer support"},
        )
        second = client.post(
            "/api/chat",
            json={"session_id": "rate-1", "message": "farmer support"},
        )
    finally:
        chat_rate_limiter.reset()
        get_settings.cache_clear()

    assert first.status_code == 200
    assert second.status_code == 429
