import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.profile import CitizenProfile
from app.schemas.profile import CitizenProfileResponse, CitizenProfileUpsert

router = APIRouter(prefix="/api/profile", tags=["profile"])

_SESSION_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _validate_session_id(session_id: str) -> str:
    if not _SESSION_ID_RE.match(session_id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Invalid session_id format.",
        )
    return session_id


def profile_model_to_dict(record: CitizenProfile | None) -> dict:
    """Convert an optional ORM CitizenProfile row into a clean profile dictionary."""
    if record is None:
        return {}
    raw = {
        "name": record.name,
        "occupation": record.occupation,
        "age": record.age,
        "mobile_number": record.mobile_number,
        "gender": record.gender,
        "social_category": record.social_category,
        "income_band": record.income_band,
        "state": record.state,
        "district": record.district,
        "mandal": record.mandal,
        "crop_damaged": record.crop_damaged,
    }
    return {k: v for k, v in raw.items() if v is not None}


@router.get("/{session_id}", response_model=CitizenProfileResponse)
def get_profile(
    session_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
) -> CitizenProfile:
    """Retrieve a saved citizen profile by session_id."""
    _validate_session_id(session_id)
    stmt = select(CitizenProfile).where(CitizenProfile.session_id == session_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )
    return record


@router.put("/{session_id}", response_model=CitizenProfileResponse)
def upsert_profile(
    session_id: Annotated[str, Path()],
    payload: CitizenProfileUpsert,
    db: Annotated[Session, Depends(get_db)],
) -> CitizenProfile:
    """Save or update a citizen profile only after explicit user consent."""
    _validate_session_id(session_id)
    if not payload.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Explicit consent (consent_given=true) is required before saving a profile.",
        )

    stmt = select(CitizenProfile).where(CitizenProfile.session_id == session_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        record = CitizenProfile(session_id=session_id)
        db.add(record)

    data = payload.model_dump()
    for field, value in data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete("/{session_id}")
def delete_profile(
    session_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str | bool]:
    """Delete any saved citizen profile for the given session_id."""
    _validate_session_id(session_id)
    stmt = select(CitizenProfile).where(CitizenProfile.session_id == session_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        return {"session_id": session_id, "deleted": False}

    db.delete(record)
    db.commit()
    return {"session_id": session_id, "deleted": True}
