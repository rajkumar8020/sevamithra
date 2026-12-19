from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

SupportedLanguage = Literal["en", "te", "hi"]
IntentCategory = Literal[
    "agriculture",
    "education",
    "employment",
    "women",
    "health",
    "housing",
    "finance",
    "senior_citizens",
    "general",
]


class IntentOutput(BaseModel):
    """Typed output of the intent extraction node."""

    need: str = Field(..., min_length=1)
    category: IntentCategory = "general"
    language: SupportedLanguage = "en"


class ProfileExtractionOutput(BaseModel):
    """Typed profile attributes extracted from plain-language citizen text."""

    occupation: str | None = None
    age: int | None = None
    gender: str | None = None
    income_band: str | None = None
    state: str | None = None
    district: str | None = None
    mandal: str | None = None
    crop_damaged: bool | None = None


class RankedSchemeItem(BaseModel):
    """Ranked scheme summary returned by discovery and API responses."""

    id: str
    name: str
    name_te: str | None = None
    name_hi: str | None = None
    is_sample: bool
    level: str
    category: str
    benefit: str
    score: float
    reason: str
    source_url: str
    last_verified: str
    deadlines: str | None = None
    eligibility_status: str | None = None
    missing_fields: list[str] = Field(default_factory=list)


class DiscoveryOutput(BaseModel):
    """Typed output of the discovery node."""

    ranked_schemes: list[RankedSchemeItem] = Field(default_factory=list)


class ExplanationOutput(BaseModel):
    """Typed output of the explanation node."""

    reply: str


class AgentState(TypedDict, total=False):
    """Shared LangGraph conversation state."""

    session_id: str
    user_message: str
    preferred_language: str | None
    interactive_interrupt: bool
    need: str
    category: str
    language: str
    profile: dict[str, Any]
    missing_fields: list[str]
    location: dict[str, str | None]
    ranked_schemes: list[dict[str, Any]]
    eligibility_results: dict[str, dict[str, Any]]
    applicable_permissions: list[dict[str, Any]]
    document_checklist: list[dict[str, Any]]
    process_steps: list[str]
    reply: str
