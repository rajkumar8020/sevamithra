from typing import Literal, TypedDict

from pydantic import BaseModel, Field

SupportedLanguage = Literal["en", "te", "hi"]
IntentCategory = Literal[
    "agriculture",
    "education",
    "women",
    "senior_citizens",
    "general",
]


class IntentOutput(BaseModel):
    """Typed output of the intent extraction node."""

    need: str = Field(..., min_length=1)
    category: IntentCategory = "general"
    language: SupportedLanguage = "en"


class RankedSchemeItem(BaseModel):
    """Ranked scheme summary returned by discovery and API responses."""

    id: str
    name: str
    is_sample: bool
    level: str
    category: str
    benefit: str
    score: float
    reason: str
    source_url: str
    last_verified: str


class DiscoveryOutput(BaseModel):
    """Typed output of the discovery node."""

    ranked_schemes: list[RankedSchemeItem] = Field(default_factory=list)


class ExplanationOutput(BaseModel):
    """Typed output of the explanation node."""

    reply: str


class AgentState(TypedDict, total=False):
    """Shared LangGraph conversation state for the Phase 1 minimal graph."""

    session_id: str
    user_message: str
    preferred_language: str | None
    need: str
    category: str
    language: str
    ranked_schemes: list[dict]
    reply: str
