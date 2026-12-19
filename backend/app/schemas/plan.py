from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.agents.state import SupportedLanguage
from app.services.documents import ChecklistItem
from app.services.eligibility import EligibilityEvaluation
from app.services.permissions import ApplicablePermission


class ActionPlanCreateRequest(BaseModel):
    """Request payload to generate and persist a unified citizen action plan."""

    session_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    scheme_ids: list[str] = Field(..., min_length=1, max_length=10)
    language: SupportedLanguage = "en"
    need: str | None = Field(default=None, max_length=300)


class PlanSchemeEntry(BaseModel):
    """Scheme summary with deterministic eligibility and source attribution."""

    id: str
    name: str
    name_te: str | None = None
    name_hi: str | None = None
    is_sample: bool
    level: str
    category: str
    benefit: str
    steps: list[str] = Field(default_factory=list)
    source_url: str
    last_verified: str
    deadlines: str | None = None
    eligibility: EligibilityEvaluation


class ActionPlanResponse(BaseModel):
    """Unified advisory action plan combining schemes, eligibility, docs, rules, and steps."""

    id: str
    session_id: str
    language: SupportedLanguage
    advisory_only: bool = True
    need: str | None = None
    profile_snapshot: dict[str, Any] = Field(default_factory=dict)
    schemes: list[PlanSchemeEntry] = Field(default_factory=list)
    documents: list[ChecklistItem] = Field(default_factory=list)
    permissions: list[ApplicablePermission] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    created_at: datetime
