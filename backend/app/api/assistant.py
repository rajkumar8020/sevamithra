from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.agents.state import SupportedLanguage
from app.core.config import Settings, get_settings
from app.core.rate_limit import chat_rate_limiter
from app.services.assistant_kb import AssistantReply, answer_help_question

router = APIRouter(prefix="/api", tags=["assistant"])


class AssistantRequest(BaseModel):
    """Citizen help assistant question payload (untrusted text)."""

    message: str = Field(..., min_length=1, max_length=500)
    language: SupportedLanguage = "en"


@router.post("/assistant", response_model=AssistantReply)
def ask_help_assistant(
    payload: AssistantRequest,
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> AssistantReply:
    """Answer citizen questions about filling applications or finding schemes."""
    client_host = request.client.host if request.client else "unknown"
    chat_rate_limiter.check(f"assistant:{client_host}", settings.rate_limit_chat)
    return answer_help_question(payload.message, language=payload.language)
