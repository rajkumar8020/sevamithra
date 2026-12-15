import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

FeedbackCategory = Literal["general", "scheme_data", "eligibility", "escalation"]
FeedbackStatus = Literal["open", "in_review", "resolved"]

_AADHAAR_LIKE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_PAN_LIKE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)


class FeedbackCreateRequest(BaseModel):
    """Citizen feedback or escalation payload."""

    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    category: FeedbackCategory = "general"
    scheme_id: str | None = Field(default=None, max_length=64)
    rating: int | None = Field(default=None, ge=1, le=5)
    message: str = Field(..., min_length=3, max_length=1500)

    @field_validator("message")
    @classmethod
    def reject_sensitive_ids(cls, value: str) -> str:
        """Reject Aadhaar or PAN patterns in citizen feedback."""
        cleaned = value.strip()
        if _AADHAAR_LIKE.search(cleaned) or _PAN_LIKE.search(cleaned):
            raise ValueError("Do not include Aadhaar, PAN, or government ID numbers.")
        return cleaned


class FeedbackUpdateRequest(BaseModel):
    """Admin status/note update payload for feedback triage."""

    status: FeedbackStatus
    admin_note: str | None = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    """Feedback item returned by feedback and admin APIs."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: str
    category: str
    scheme_id: str | None = None
    rating: int | None = None
    message: str
    status: str
    admin_note: str | None = None
    created_at: datetime
