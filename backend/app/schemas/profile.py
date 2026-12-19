import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.services.sms_sender import normalize_indian_mobile

IncomeBand = Literal["below_1l", "1l_to_2_5l", "2_5l_to_8l", "above_8l"]
SocialCategory = Literal["general", "obc", "bc", "sc", "st", "ews", "other"]
GenderOption = Literal["female", "male", "other"]

_AADHAAR_LIKE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_PAN_LIKE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)


class CitizenProfileData(BaseModel):
    """Non-sensitive citizen attributes used for deterministic eligibility."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, max_length=80)
    occupation: str | None = Field(default=None, max_length=64)
    age: int | None = Field(default=None, ge=0, le=120)
    mobile_number: str | None = Field(default=None, max_length=20)
    gender: GenderOption | None = None
    social_category: SocialCategory | None = None
    income_band: IncomeBand | None = None
    state: str | None = Field(default=None, max_length=64)
    district: str | None = Field(default=None, max_length=64)
    mandal: str | None = Field(default=None, max_length=64)
    crop_damaged: bool | None = None

    @field_validator("name", "occupation", "state", "district", "mandal")
    @classmethod
    def reject_government_id_numbers(cls, value: str | None) -> str | None:
        """Reject accidental Aadhaar or PAN-shaped strings in text fields."""
        if value is None:
            return None
        cleaned = value.strip()
        if _AADHAAR_LIKE.search(cleaned) or _PAN_LIKE.search(cleaned):
            raise ValueError("Do not enter Aadhaar, PAN, or government ID numbers.")
        return cleaned or None

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile_number(cls, value: str | None) -> str | None:
        """Normalize optional 10-digit Indian contact mobile number."""
        if value is None or not value.strip():
            return None
        return normalize_indian_mobile(value)


class CitizenProfileUpsert(CitizenProfileData):
    """PUT /api/profile/{session_id} payload requiring explicit consent."""

    consent_given: bool = False


class CitizenProfileResponse(CitizenProfileData):
    """Profile response returned by profile APIs."""

    model_config = ConfigDict(from_attributes=True)

    session_id: str
    consent_given: bool
    updated_at: datetime | None = None
