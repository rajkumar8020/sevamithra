from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.scheme import EligibilityRule, SchemeCategory

PermissionLevel = Literal["state", "central", "local"]


class PermissionRecord(BaseModel):
    """Validated NOC, registration, or local permission record."""

    id: str = Field(..., min_length=1, pattern=r"^[a-z0-9-]+$")
    name: str = Field(..., min_length=1)
    is_sample: bool = True
    level: PermissionLevel
    category: SchemeCategory
    issuing_authority: str = Field(..., min_length=1)
    applies_when: list[EligibilityRule] = Field(default_factory=list)
    documents: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    source_url: HttpUrl
    last_verified: date
