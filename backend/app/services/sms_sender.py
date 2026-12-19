import logging
import re

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)


def normalize_indian_mobile(raw: str) -> str:
    """Validate and normalize an Indian 10-digit mobile number (without storing it)."""
    digits = re.sub(r"[\s\-()]+", "", (raw or "").strip())
    if digits.startswith("+"):
        digits = digits[1:]
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]

    if not re.fullmatch(r"[6-9]\d{9}", digits):
        raise ValueError("Enter a valid 10-digit mobile number starting with 6-9.")
    return digits


def mask_mobile(digits10: str) -> str:
    """Return masked mobile number for logs and UI messages (e.g. ******3210)."""
    return f"******{digits10[-4:]}"


def build_sms_body(kind: str, download_url: str, language: str = "en") -> str:
    """Format an advisory SMS containing the PDF download link."""
    if language == "te":
        doc_label = "పత్రాల జాబితా PDF" if kind == "checklist" else "కార్యాచరణ ప్రణాళిక PDF"
        return (
            f"సేవామిత్ర AI (సలహా మాత్రమే): మీ {doc_label} ఇక్కడ డౌన్‌లోడ్ చేయండి: "
            f"{download_url}"
        )
    if language == "hi":
        doc_label = "दस्तावेज़ सूची PDF" if kind == "checklist" else "कार्य योजना PDF"
        return (
            f"सेवामित्र AI (केवल सलाह): अपना {doc_label} यहाँ डाउनलोड करें: "
            f"{download_url}"
        )
    doc_label = "Document Checklist PDF" if kind == "checklist" else "Action Plan PDF"
    return f"SevaMitra AI (Advisory Only): Download your {doc_label}: {download_url}"


def send_sms_download_link(
    mobile_digits: str,
    sms_text: str,
    settings: Settings,
) -> str:
    """Dispatch an SMS via configured provider (twilio, webhook) or mock/dev console.

    Never stores the mobile number or logs the full phone number.
    """
    masked = mask_mobile(mobile_digits)
    provider = (settings.sms_provider or "mock").strip().lower()
    e164 = f"+91{mobile_digits}"

    if (
        provider == "twilio"
        and settings.twilio_account_sid
        and settings.twilio_auth_token
        and settings.twilio_from_number
    ):
        url = (
            "https://api.twilio.com/2010-04-01/Accounts/"
            f"{settings.twilio_account_sid}/Messages.json"
        )
        body_to_send = (settings.twilio_template_body or "").strip() or sms_text
        resp = httpx.post(
            url,
            data={
                "To": e164,
                "From": settings.twilio_from_number,
                "Body": body_to_send,
            },
            auth=(settings.twilio_account_sid, settings.twilio_auth_token),
            timeout=15.0,
        )
        resp.raise_for_status()
        logger.info("SMS link dispatched via Twilio to %s", masked)
        return "twilio"

    if (
        provider == "whatsapp_cloud"
        and settings.whatsapp_phone_number_id
        and settings.whatsapp_access_token
    ):
        graph_ver = (settings.whatsapp_api_version or "v23.0").strip()
        url = f"https://graph.facebook.com/{graph_ver}/{settings.whatsapp_phone_number_id}/messages"
        resp = httpx.post(
            url,
            headers={
                "Authorization": f"Bearer {settings.whatsapp_access_token}",
                "Content-Type": "application/json",
            },
            json={
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": f"91{mobile_digits}",
                "type": "text",
                "text": {"preview_url": False, "body": sms_text},
            },
            timeout=15.0,
        )
        resp.raise_for_status()
        logger.info("PDF link dispatched automatically via WhatsApp Cloud API to %s", masked)
        return "whatsapp_cloud"

    if provider == "callmebot" and settings.callmebot_api_key:
        resp = httpx.get(
            "https://api.callmebot.com/whatsapp.php",
            params={
                "phone": e164,
                "text": sms_text,
                "apikey": settings.callmebot_api_key.strip(),
            },
            timeout=15.0,
        )
        resp.raise_for_status()
        if "error" in resp.text.lower() and "queued" not in resp.text.lower():
            raise RuntimeError(resp.text.strip()[:200] or "CallMeBot rejected message.")
        logger.info("PDF link dispatched automatically via CallMeBot WhatsApp to %s", masked)
        return "callmebot"

    if provider == "textbelt":
        api_key = (settings.textbelt_api_key or "").strip() or "textbelt"
        resp = httpx.post(
            "https://textbelt.com/text",
            data={
                "phone": e164,
                "message": sms_text,
                "key": api_key,
            },
            timeout=15.0,
        )
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("success"):
            raise RuntimeError(str(payload.get("error") or "Textbelt rejected SMS delivery."))
        logger.info("SMS link dispatched via Textbelt to %s", masked)
        return "textbelt"

    if provider == "webhook" and settings.sms_webhook_url:
        headers = {"Content-Type": "application/json"}
        if settings.sms_webhook_token:
            headers["Authorization"] = f"Bearer {settings.sms_webhook_token}"
        resp = httpx.post(
            settings.sms_webhook_url,
            json={"to": e164, "message": sms_text},
            headers=headers,
            timeout=15.0,
        )
        resp.raise_for_status()
        logger.info("SMS link dispatched via webhook to %s", masked)
        return "webhook"

    if provider == "mock" or settings.app_env.lower() == "development":
        logger.info("SMS provider in %s mode; download link printed for %s", provider, masked)
        print(f"[DEV SMS] To {masked}: {sms_text}")
        return "console"

    raise RuntimeError("SMS gateway is not configured in production.")
