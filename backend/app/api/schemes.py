from typing import Annotated, Literal

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.profile import profile_model_to_dict
from app.db.session import get_db
from app.models.profile import CitizenProfile
from app.schemas.profile import CitizenProfileData
from app.schemas.scheme import Scheme, SchemeCategory
from app.services.documents import (
    DocumentChecklist,
    build_document_checklist,
    format_checklist_text,
)
from app.services.eligibility import EligibilityEvaluation, evaluate_scheme_eligibility
from app.services.pdf_export import render_checklist_pdf
from app.services.scheme_loader import load_scheme_map, load_schemes

router = APIRouter(prefix="/api", tags=["schemes"])


class EligibilityRequest(BaseModel):
    """Request body for deterministic scheme eligibility evaluation."""

    session_id: str | None = Field(default=None, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    profile: CitizenProfileData = Field(default_factory=CitizenProfileData)


def _load_merged_profile(
    db: Session,
    session_id: str | None,
    inline_profile: CitizenProfileData | None = None,
) -> dict:
    merged: dict = {}
    if session_id:
        stmt = select(CitizenProfile).where(CitizenProfile.session_id == session_id)
        saved = db.execute(stmt).scalars().first()
        merged.update(profile_model_to_dict(saved))
    if inline_profile is not None:
        merged.update(inline_profile.model_dump(exclude_none=True))
    return merged


@router.get("/schemes", response_model=list[Scheme])
def list_schemes(
    category: Annotated[SchemeCategory | None, Query()] = None,
) -> list[Scheme]:
    """Return all validated scheme records, optionally filtered by category."""
    schemes = load_schemes()
    if category is not None:
        return [scheme for scheme in schemes if scheme.category == category]
    return schemes


@router.get("/schemes/{scheme_id}", response_model=Scheme)
def get_scheme(scheme_id: str) -> Scheme:
    """Return a single validated scheme record by ID."""
    scheme = load_scheme_map().get(scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )
    return scheme


@router.post("/schemes/{scheme_id}/eligibility", response_model=EligibilityEvaluation)
def check_scheme_eligibility(
    scheme_id: str,
    db: Annotated[Session, Depends(get_db)],
    payload: Annotated[EligibilityRequest | None, Body()] = None,
) -> EligibilityEvaluation:
    """Evaluate deterministic eligibility rules for one scheme."""
    scheme = load_scheme_map().get(scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )

    req = payload or EligibilityRequest()
    profile_dict = _load_merged_profile(db, req.session_id, req.profile)
    return evaluate_scheme_eligibility(scheme, profile_dict)


@router.get("/schemes/{scheme_id}/checklist", response_model=DocumentChecklist)
def get_scheme_checklist(
    scheme_id: str,
    db: Annotated[Session, Depends(get_db)],
    session_id: Annotated[str | None, Query(max_length=64)] = None,
    format: Annotated[Literal["json", "txt", "pdf"], Query()] = "json",
    language: Annotated[Literal["en", "te", "hi"], Query()] = "en",
    inline: Annotated[bool, Query()] = False,
):
    """Return a personalised document checklist for a single scheme."""
    scheme = load_scheme_map().get(scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )

    profile_dict = _load_merged_profile(db, session_id)
    checklist = build_document_checklist([scheme], profile=profile_dict)
    if format == "pdf":
        pdf_bytes = render_checklist_pdf(checklist, language=language)
        disp = "inline" if inline else "attachment"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'{disp}; filename="{scheme_id}-checklist.pdf"'
            },
        )
    if format == "txt":
        return PlainTextResponse(
            content=format_checklist_text(checklist),
            headers={
                "Content-Disposition": f'attachment; filename="{scheme_id}-checklist.txt"'
            },
        )
    return checklist


@router.get("/checklist", response_model=DocumentChecklist)
def get_multi_scheme_checklist(
    db: Annotated[Session, Depends(get_db)],
    scheme_ids: Annotated[str | None, Query()] = None,
    session_id: Annotated[str | None, Query(max_length=64)] = None,
    format: Annotated[Literal["json", "txt", "pdf"], Query()] = "json",
    language: Annotated[Literal["en", "te", "hi"], Query()] = "en",
    checked: Annotated[str | None, Query()] = None,
    inline: Annotated[bool, Query()] = False,
):
    """Return a de-duplicated personalised checklist across multiple scheme IDs."""
    scheme_map = load_scheme_map()
    if scheme_ids:
        selected = [
            scheme_map[sid.strip()]
            for sid in scheme_ids.split(",")
            if sid.strip() in scheme_map
        ]
    else:
        selected = list(scheme_map.values())

    profile_dict = _load_merged_profile(db, session_id)
    checklist = build_document_checklist(selected, profile=profile_dict)
    if format == "pdf":
        checked_set = (
            {item.strip() for item in checked.split("||") if item.strip()}
            if checked
            else set()
        )
        pdf_bytes = render_checklist_pdf(
            checklist, language=language, checked_docs=checked_set
        )
        disp = "inline" if inline else "attachment"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'{disp}; filename="sevamitra-document-checklist.pdf"'
            },
        )
    if format == "txt":
        return PlainTextResponse(
            content=format_checklist_text(checklist),
            headers={
                "Content-Disposition": 'attachment; filename="sevamitra-checklist.txt"'
            },
        )
    return checklist
