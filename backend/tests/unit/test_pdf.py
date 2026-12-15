from datetime import UTC, datetime

import pytest

from app.schemas.plan import ActionPlanResponse, PlanSchemeEntry
from app.services.documents import ChecklistItem
from app.services.eligibility import EligibilityEvaluation
from app.services.pdf_export import render_action_plan_pdf
from app.services.permissions import ApplicablePermission


@pytest.mark.parametrize("language", ["en", "te", "hi"])
def test_render_action_plan_pdf_multilingual(language: str) -> None:
    """Action plan PDF renders cleanly in English, Telugu, and Hindi with Noto fonts."""
    plan = ActionPlanResponse(
        id="plan-123",
        session_id="citizen-1",
        language=language,
        advisory_only=True,
        need="Crop loss assistance",
        schemes=[
            PlanSchemeEntry(
                id="sample-farmer-crop-loss-relief",
                name="SAMPLE Farmer Crop Loss Relief Scheme",
                is_sample=True,
                level="state",
                category="agriculture",
                benefit="Sample advisory relief per acre.",
                steps=["Visit Mandal office", "Submit crop loss form"],
                source_url="https://example.gov.in/sample-farmer-crop-loss-relief",
                last_verified="2026-12-01",
                eligibility=EligibilityEvaluation(
                    scheme_id="sample-farmer-crop-loss-relief",
                    overall_status="Likely eligible",
                ),
            )
        ],
        documents=[
            ChecklistItem(
                document="Identity proof",
                required_by=["SAMPLE Farmer Crop Loss Relief Scheme"],
                scheme_ids=["sample-farmer-crop-loss-relief"],
            )
        ],
        permissions=[
            ApplicablePermission(
                id="sample-crop-damage-panchanama",
                name="SAMPLE Mandal Crop Damage Inspection Note",
                is_sample=True,
                level="local",
                category="agriculture",
                issuing_authority="Mandal Agriculture Officer",
                status="Likely required",
                source_url="https://example.gov.in/sample-crop-damage-panchanama",
                last_verified="2026-12-01",
            )
        ],
        steps=["SAMPLE Farmer Crop Loss Relief Scheme: Visit Mandal office"],
        created_at=datetime.now(UTC),
    )

    pdf_bytes = render_action_plan_pdf(plan)
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 5000
