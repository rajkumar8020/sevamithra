from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.graph import run_chat_graph
from app.agents.state import RankedSchemeItem, SupportedLanguage
from app.api.profile import profile_model_to_dict
from app.core.config import Settings, get_settings
from app.core.rate_limit import chat_rate_limiter
from app.db.session import get_db
from app.models.profile import CitizenProfile
from app.schemas.profile import CitizenProfileData

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    """Validated citizen chat query payload."""

    session_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    message: str = Field(..., min_length=1, max_length=1000)
    language: SupportedLanguage | None = None
    interactive_interrupt: bool = False
    resume_profile: CitizenProfileData | None = None


class ChatResponse(BaseModel):
    """Advisory chat response with ranked matching schemes and eligibility/docs."""

    session_id: str
    language: SupportedLanguage
    category: str
    need: str
    advisory_only: bool = True
    interrupted: bool = False
    missing_fields: list[str] = Field(default_factory=list)
    reply: str
    schemes: list[RankedSchemeItem] = Field(default_factory=list)
    applicable_permissions: list[dict[str, Any]] = Field(default_factory=list)
    document_checklist: list[dict[str, Any]] = Field(default_factory=list)
    process_steps: list[str] = Field(default_factory=list)


@router.post("/chat", response_model=ChatResponse)
def post_chat(
    payload: ChatRequest,
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:
    """Run the LangGraph navigator on a citizen query and return ranked schemes."""
    client_host = request.client.host if request.client else "unknown"
    chat_rate_limiter.check(f"chat:{client_host}", settings.rate_limit_chat)

    stmt = select(CitizenProfile).where(CitizenProfile.session_id == payload.session_id)
    saved_profile = profile_model_to_dict(db.execute(stmt).scalars().first())

    resume_dict = (
        payload.resume_profile.model_dump(exclude_none=True)
        if payload.resume_profile is not None
        else None
    )

    result = run_chat_graph(
        session_id=payload.session_id,
        user_message=payload.message.strip(),
        preferred_language=payload.language,
        profile=saved_profile,
        interactive_interrupt=payload.interactive_interrupt,
        resume_profile=resume_dict,
    )

    ranked = [
        RankedSchemeItem.model_validate(item)
        for item in result.get("ranked_schemes", [])
    ]
    chosen_lang = result.get("language", "en")
    if chosen_lang not in ("en", "te", "hi"):
        chosen_lang = "en"

    interrupted = bool(result.get("interrupted", False))
    interrupt_payload = result.get("interrupt_payload") or {}
    missing_fields = (
        interrupt_payload.get("missing_fields", [])
        if interrupted
        else result.get("missing_fields", [])
    )
    reply = (
        interrupt_payload.get("question", "")
        if interrupted
        else result.get("reply", "")
    )

    return ChatResponse(
        session_id=payload.session_id,
        language=chosen_lang,
        category=result.get("category", "general"),
        need=result.get("need", payload.message.strip()),
        advisory_only=True,
        interrupted=interrupted,
        missing_fields=missing_fields,
        reply=reply,
        schemes=ranked,
        applicable_permissions=result.get("applicable_permissions", []),
        document_checklist=result.get("document_checklist", []),
        process_steps=result.get("process_steps", []),
    )
