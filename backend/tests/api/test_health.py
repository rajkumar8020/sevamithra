from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok() -> None:
    """GET /health should return 200 OK with expected service metadata."""
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "SevaMitra AI"
    assert payload["llm_provider"] == "mock"
    assert "version" in payload
    assert "environment" in payload
