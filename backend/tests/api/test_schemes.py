from fastapi.testclient import TestClient

from app.main import app


def test_list_schemes_returns_all_sample_schemes() -> None:
    """GET /api/schemes returns all 8 SAMPLE schemes and supports category filter."""
    client = TestClient(app)

    all_resp = client.get("/api/schemes")
    assert all_resp.status_code == 200
    all_schemes = all_resp.json()
    assert len(all_schemes) == 8

    agri_resp = client.get("/api/schemes", params={"category": "agriculture"})
    assert agri_resp.status_code == 200
    agri_schemes = agri_resp.json()
    assert len(agri_schemes) == 3
    assert all(item["category"] == "agriculture" for item in agri_schemes)


def test_get_scheme_by_id_and_404() -> None:
    """GET /api/schemes/{id} returns scheme detail or 404 when missing."""
    client = TestClient(app)

    found = client.get("/api/schemes/sample-farmer-crop-loss-relief")
    assert found.status_code == 200
    assert found.json()["is_sample"] is True

    missing = client.get("/api/schemes/does-not-exist")
    assert missing.status_code == 404
