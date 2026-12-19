import json
import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.nodes.process import fallback_process_steps
from app.api.profile import profile_model_to_dict
from app.db.session import get_db
from app.models.plan import ActionPlanRecord
from app.models.profile import CitizenProfile
from app.schemas.plan import (
    ActionPlanCreateRequest,
    ActionPlanResponse,
    PlanSchemeEntry,
)
from app.services.documents import build_document_checklist
from app.services.eligibility import evaluate_scheme_eligibility
from app.services.pdf_export import render_action_plan_pdf
from app.services.permissions import find_applicable_permissions
from app.services.scheme_loader import load_scheme_map

router = APIRouter(prefix="/api/plans", tags=["plans"])


@router.post("", response_model=ActionPlanResponse, status_code=status.HTTP_201_CREATED)
def create_action_plan(
    payload: ActionPlanCreateRequest,
    db: Annotated[Session, Depends(get_db)],
) -> ActionPlanResponse:
    """Build and persist a unified action plan (schemes, eligibility, docs, rules, steps)."""
    scheme_map = load_scheme_map()
    selected_schemes = [
        scheme_map[sid] for sid in payload.scheme_ids if sid in scheme_map
    ]
    if not selected_schemes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No valid schemes found for the provided scheme_ids.",
        )

    stmt = select(CitizenProfile).where(CitizenProfile.session_id == payload.session_id)
    profile_row = db.execute(stmt).scalars().first()
    profile_dict = profile_model_to_dict(profile_row)

    scheme_entries: list[PlanSchemeEntry] = []
    for scheme in selected_schemes:
        evaluation = evaluate_scheme_eligibility(scheme, profile_dict)
        scheme_entries.append(
            PlanSchemeEntry(
                id=scheme.id,
                name=scheme.name,
                name_te=scheme.name_te,
                name_hi=scheme.name_hi,
                is_sample=scheme.is_sample,
                level=scheme.level,
                category=scheme.category,
                benefit=scheme.benefit,
                steps=scheme.steps,
                source_url=str(scheme.source_url),
                last_verified=scheme.last_verified.isoformat(),
                deadlines=scheme.deadlines,
                eligibility=evaluation,
            )
        )

    checklist = build_document_checklist(selected_schemes, profile=profile_dict)
    permissions = find_applicable_permissions(selected_schemes, profile=profile_dict)
    ordered_steps = fallback_process_steps(selected_schemes, language=payload.language)

    plan_id = uuid.uuid4().hex[:12]
    created_at = datetime.now(UTC)
    plan = ActionPlanResponse(
        id=plan_id,
        session_id=payload.session_id,
        language=payload.language,
        advisory_only=True,
        need=payload.need,
        profile_snapshot=profile_dict,
        schemes=scheme_entries,
        documents=checklist.items,
        permissions=permissions,
        steps=ordered_steps,
        created_at=created_at,
    )

    record = ActionPlanRecord(
        id=plan.id,
        session_id=plan.session_id,
        language=plan.language,
        payload_json=plan.model_dump_json(),
        created_at=created_at,
    )
    db.add(record)
    db.commit()
    return plan


@router.get("/{plan_id}", response_model=ActionPlanResponse)
def get_action_plan(
    plan_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> ActionPlanResponse:
    """Fetch a stored Action Plan by ID."""
    stmt = select(ActionPlanRecord).where(ActionPlanRecord.id == plan_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan not found.",
        )
    return ActionPlanResponse.model_validate(json.loads(record.payload_json))


@router.get("/{plan_id}/pdf")
def download_action_plan_pdf(
    plan_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Render and download a stored Action Plan as a shaped multilingual PDF."""
    plan = get_action_plan(plan_id, db)
    pdf_bytes = render_action_plan_pdf(plan)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="sevamitra-plan-{plan_id}.pdf"'
        },
    )
