import logging
from typing import Annotated, Literal
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.state import SupportedLanguage
from app.core.config import Settings, get_settings
from app.core.rate_limit import sms_rate_limiter
from app.db.session import get_db
from app.models.plan import ActionPlanRecord
from app.services.scheme_loader import load_scheme_map
from app.services.sms_sender import (
    build_sms_body,
    mask_mobile,
    normalize_indian_mobile,
    send_sms_download_link,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sms", tags=["sms"])


class ChecklistSmsRequest(BaseModel):
    """Transient request to send a checklist PDF download link via SMS."""

    mobile: str = Field(..., min_length=10, max_length=20)
    scheme_ids: list[str] = Field(..., min_length=1, max_length=20)
    language: SupportedLanguage = "en"
    checked: list[str] = Field(default_factory=list)


class PlanSmsRequest(BaseModel):
    """Transient request to send an action plan PDF download link via SMS."""

    mobile: str = Field(..., min_length=10, max_length=20)
    plan_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9-]+$")
    language: SupportedLanguage = "en"


class SmsDispatchResponse(BaseModel):
    """Response after attempting SMS delivery with masked phone number."""

    message: str
    masked_mobile: str
    delivery: Literal["console", "twilio", "webhook", "textbelt", "whatsapp_cloud", "callmebot"]
    download_url: str


def _validate_mobile_or_422(raw_mobile: str) -> str:
    try:
        return normalize_indian_mobile(raw_mobile)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc


def _resolve_base_url(request: Request, settings: Settings) -> str:
    configured = (settings.public_api_base_url or "").strip().rstrip("/")
    if configured:
        return configured
    return str(request.base_url).rstrip("/")


def _dispatch_or_502(digits10: str, sms_text: str, settings: Settings) -> str:
    try:
        return send_sms_download_link(digits10, sms_text, settings)
    except httpx.HTTPStatusError as exc:
        logger.error("SMS HTTP error for %s: %s", mask_mobile(digits10), exc.response.status_code)
        detail = "Could not send SMS right now. Please download the PDF directly."
        try:
            body = exc.response.json()
            if isinstance(body, dict) and body.get("message"):
                detail = str(body["message"])
        except Exception:
            pass
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        ) from exc
    except (httpx.HTTPError, OSError, RuntimeError, ValueError) as exc:
        logger.error("SMS dispatch failed for %s: %s", mask_mobile(digits10), type(exc).__name__)
        detail = (
            str(exc)
            if isinstance(exc, RuntimeError) and str(exc)
            else "Could not send SMS right now. Please download the PDF directly."
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        ) from exc


@router.post("/checklist", response_model=SmsDispatchResponse)
def send_checklist_sms(
    payload: ChecklistSmsRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
) -> SmsDispatchResponse:
    """Send a personalised document checklist PDF link to the citizen's mobile via SMS."""
    response.headers["Cache-Control"] = "no-store"
    digits10 = _validate_mobile_or_422(payload.mobile)
    client_host = request.client.host if request.client else "unknown"
    sms_rate_limiter.check(f"sms:{client_host}", settings.rate_limit_sms)

    scheme_map = load_scheme_map()
    valid_ids = [sid for sid in payload.scheme_ids if sid in scheme_map]
    if not valid_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No matching schemes found for checklist SMS.",
        )

    query_params: dict[str, str] = {
        "scheme_ids": ",".join(valid_ids),
        "format": "pdf",
        "language": payload.language,
    }
    if payload.checked:
        query_params["checked"] = "||".join(payload.checked)

    base_url = _resolve_base_url(request, settings)
    download_url = f"{base_url}/api/checklist?{urlencode(query_params)}"
    sms_text = build_sms_body("checklist", download_url, language=payload.language)
    delivery = _dispatch_or_502(digits10, sms_text, settings)
    masked = mask_mobile(digits10)

    return SmsDispatchResponse(
        message=f"Download link sent to {masked} via SMS.",
        masked_mobile=masked,
        delivery=delivery,
        download_url=download_url,
    )


@router.post("/plan", response_model=SmsDispatchResponse)
def send_plan_sms(
    payload: PlanSmsRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> SmsDispatchResponse:
    """Send a generated action plan PDF download link to the citizen's mobile via SMS."""
    response.headers["Cache-Control"] = "no-store"
    digits10 = _validate_mobile_or_422(payload.mobile)
    client_host = request.client.host if request.client else "unknown"
    sms_rate_limiter.check(f"sms:{client_host}", settings.rate_limit_sms)

    stmt = select(ActionPlanRecord).where(ActionPlanRecord.id == payload.plan_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan not found.",
        )

    base_url = _resolve_base_url(request, settings)
    download_url = f"{base_url}/api/plans/{payload.plan_id}/pdf"
    sms_text = build_sms_body("plan", download_url, language=payload.language)
    delivery = _dispatch_or_502(digits10, sms_text, settings)
    masked = mask_mobile(digits10)

    return SmsDispatchResponse(
        message=f"Download link sent to {masked} via SMS.",
        masked_mobile=masked,
        delivery=delivery,
        download_url=download_url,
    )
