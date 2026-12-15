from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.feedback import FeedbackRecord
from app.schemas.feedback import FeedbackCreateRequest, FeedbackResponse

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: FeedbackCreateRequest,
    db: Annotated[Session, Depends(get_db)],
) -> FeedbackRecord:
    """Submit citizen feedback or an escalation request."""
    record = FeedbackRecord(
        session_id=payload.session_id,
        category=payload.category,
        scheme_id=payload.scheme_id,
        rating=payload.rating,
        message=payload.message,
        status="open",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
