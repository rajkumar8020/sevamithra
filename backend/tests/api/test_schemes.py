from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_list_schemes_returns_all_schemes() -> None:
    """GET /api/schemes returns all 100 schemes and supports category filter."""
    client = TestClient(app)

    all_resp = client.get("/api/schemes")
    assert all_resp.status_code == 200
    all_schemes = all_resp.json()
    assert len(all_schemes) == 100

    agri_resp = client.get("/api/schemes", params={"category": "agriculture"})
    assert agri_resp.status_code == 200
    agri_schemes = agri_resp.json()
    assert len(agri_schemes) == 15
    assert all(item["category"] == "agriculture" for item in agri_schemes)

    health_resp = client.get("/api/schemes", params={"category": "health"})
    assert health_resp.status_code == 200
    assert len(health_resp.json()) == 12


def test_get_scheme_by_id_and_404() -> None:
    """GET /api/schemes/{id} returns scheme detail or 404 when missing."""
    client = TestClient(app)

    found = client.get("/api/schemes/pradhan-mantri-fasal-bima-yojana")
    assert found.status_code == 200
    assert found.json()["is_sample"] is False
    assert found.json()["source_url"] == "https://pmfby.gov.in/"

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
            "/api/schemes/pradhan-mantri-fasal-bima-yojana/eligibility",
            json={"profile": {"occupation": "farmer"}},
        )
        assert partial.status_code == 200
        assert partial.json()["overall_status"] == "More information needed"
        assert "age" in partial.json()["missing_fields"]

        # Full matching profile -> Likely eligible
        eligible = client.post(
            "/api/schemes/pradhan-mantri-fasal-bima-yojana/eligibility",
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

        # Single scheme checklist JSON, TXT & PDF download
        checklist_json = client.get(
            "/api/schemes/pradhan-mantri-fasal-bima-yojana/checklist"
        )
        assert checklist_json.status_code == 200
        assert checklist_json.json()["total_documents"] == 4

        checklist_txt = client.get(
            "/api/schemes/pradhan-mantri-fasal-bima-yojana/checklist",
            params={"format": "txt"},
        )
        assert checklist_txt.status_code == 200
        assert "SevaMitra AI" in checklist_txt.text

        checklist_pdf = client.get(
            "/api/schemes/pradhan-mantri-fasal-bima-yojana/checklist",
            params={"format": "pdf", "language": "en"},
        )
        assert checklist_pdf.status_code == 200
        assert checklist_pdf.headers["content-type"] == "application/pdf"
        assert checklist_pdf.content.startswith(b"%PDF-")

        # Multi-scheme de-duplicated checklist & PDF download
        multi = client.get(
            "/api/checklist",
            params={
                "scheme_ids": "pradhan-mantri-fasal-bima-yojana,pm-kisan-samman-nidhi"
            },
        )
        assert multi.status_code == 200
        assert multi.json()["total_documents"] == 4

        multi_pdf = client.get(
            "/api/checklist",
            params={
                "scheme_ids": "pradhan-mantri-fasal-bima-yojana,pm-kisan-samman-nidhi",
                "format": "pdf",
                "language": "te",
                "checked": "Identity proof",
            },
        )
        assert multi_pdf.status_code == 200
        assert multi_pdf.headers["content-type"] == "application/pdf"
        assert multi_pdf.content.startswith(b"%PDF-")
    finally:
        get_settings.cache_clear()
