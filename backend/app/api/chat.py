from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.agents.graph import run_chat_graph
from app.agents.state import RankedSchemeItem, SupportedLanguage
from app.core.config import Settings, get_settings
from app.core.rate_limit import chat_rate_limiter

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    """Validated citizen chat query payload."""

    session_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    message: str = Field(..., min_length=1, max_length=1000)
    language: SupportedLanguage | None = None


class ChatResponse(BaseModel):
    """Advisory chat response with ranked matching schemes and sources."""

    session_id: str
    language: SupportedLanguage
    category: str
    need: str
    advisory_only: bool = True
    reply: str
    schemes: list[RankedSchemeItem]


@router.post("/chat", response_model=ChatResponse)
def post_chat(
    payload: ChatRequest,
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> ChatResponse:
    """Run the LangGraph navigator on a citizen query and return ranked schemes."""
    client_host = request.client.host if request.client else "unknown"
    chat_rate_limiter.check(f"chat:{client_host}", settings.rate_limit_chat)

    result = run_chat_graph(
        session_id=payload.session_id,
        user_message=payload.message.strip(),
        preferred_language=payload.language,
    )

    ranked = [
        RankedSchemeItem.model_validate(item)
        for item in result.get("ranked_schemes", [])
    ]
    chosen_lang = result.get("language", "en")
    if chosen_lang not in ("en", "te", "hi"):
        chosen_lang = "en"

    return ChatResponse(
        session_id=payload.session_id,
        language=chosen_lang,
        category=result.get("category", "general"),
        need=result.get("need", payload.message.strip()),
        advisory_only=True,
        reply=result.get("reply", ""),
        schemes=ranked,
    )
