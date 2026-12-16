from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_list_schemes_returns_all_sample_schemes() -> None:
    """GET /api/schemes returns all 8 SAMPLE schemes and supports category filter."""
    client = TestClient(app)

    all_resp = client.get("/api/schemes")
    assert all_resp.status_code == 200
    all_schemes = all_resp.json()
    assert len(all_schemes) == 108

    agri_resp = client.get("/api/schemes", params={"category": "agriculture"})
    assert agri_resp.status_code == 200
    agri_schemes = agri_resp.json()
    assert len(agri_schemes) == 28
    assert all(item["category"] == "agriculture" for item in agri_schemes)


def test_get_scheme_by_id_and_404() -> None:
    """GET /api/schemes/{id} returns scheme detail or 404 when missing."""
    client = TestClient(app)

    found = client.get("/api/schemes/sample-farmer-crop-loss-relief")
    assert found.status_code == 200
    assert found.json()["is_sample"] is True

    missing = client.get("/api/schemes/does-not-exist")
    assert missing.status_code == 404


def test_scheme_eligibility_and_checklist_endpoints(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """POST /eligibility and GET /checklist return deterministic results and downloads."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'schemes_test.db'}")
    get_settings.cache_clear()

    try:
        client = TestClient(app)

        # Partial profile -> More information needed
        partial = client.post(
            "/api/schemes/sample-farmer-crop-loss-relief/eligibility",
            json={"profile": {"occupation": "farmer", "age": 30}},
        )
        assert partial.status_code == 200
        assert partial.json()["overall_status"] == "More information needed"
        assert "state" in partial.json()["missing_fields"]

        # Full matching profile -> Likely eligible
        eligible = client.post(
            "/api/schemes/sample-farmer-crop-loss-relief/eligibility",
            json={
                "profile": {
                    "occupation": "farmer",
                    "age": 30,
                    "state": "Telangana",
                    "crop_damaged": True,
                }
            },
        )
        assert eligible.status_code == 200
        assert eligible.json()["overall_status"] == "Likely eligible"

        # Single scheme checklist JSON & TXT download
        checklist_json = client.get("/api/schemes/sample-farmer-crop-loss-relief/checklist")
        assert checklist_json.status_code == 200
        assert checklist_json.json()["total_documents"] == 4

        checklist_txt = client.get(
            "/api/schemes/sample-farmer-crop-loss-relief/checklist",
            params={"format": "txt"},
        )
        assert checklist_txt.status_code == 200
        assert "SevaMitra AI" in checklist_txt.text

        # Multi-scheme de-duplicated checklist
        multi = client.get(
            "/api/checklist",
            params={"scheme_ids": "sample-farmer-crop-loss-relief,sample-farmer-input-support"},
        )
        assert multi.status_code == 200
        assert multi.json()["total_documents"] == 4
    finally:
        get_settings.cache_clear()
