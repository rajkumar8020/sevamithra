import pytest

from app.core.config import Settings
from app.services.sms_sender import (
    build_sms_body,
    normalize_indian_mobile,
    send_sms_download_link,
)


def test_normalize_indian_mobile_variants() -> None:
    assert normalize_indian_mobile("9876543210") == "9876543210"
    assert normalize_indian_mobile("+91 98765-43210") == "9876543210"
    assert normalize_indian_mobile("09876543210") == "9876543210"
    with pytest.raises(ValueError):
        normalize_indian_mobile("1234567890")
    with pytest.raises(ValueError):
        normalize_indian_mobile("98765")


def test_send_sms_textbelt_success_and_rejection(monkeypatch) -> None:
    class FakeResponse:
        def __init__(self, payload: dict) -> None:
            self._payload = payload

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return self._payload

    calls: list[dict] = []

    def fake_post(url: str, data: dict, timeout: float):
        calls.append({"url": url, "data": data, "timeout": timeout})
        return FakeResponse({"success": True, "textId": "123"})

    monkeypatch.setattr("app.services.sms_sender.httpx.post", fake_post)
    settings = Settings(sms_provider="textbelt", textbelt_api_key="textbelt")
    msg = build_sms_body("checklist", "http://127.0.0.1:8000/api/checklist?format=pdf", "en")
    delivery = send_sms_download_link("9876543210", msg, settings)
    assert delivery == "textbelt"
    assert calls[0]["data"]["phone"] == "+919876543210"
    assert calls[0]["data"]["key"] == "textbelt"

    def fake_post_fail(url: str, data: dict, timeout: float):
        return FakeResponse({"success": False, "error": "Only one test text message per day"})

    monkeypatch.setattr("app.services.sms_sender.httpx.post", fake_post_fail)
    with pytest.raises(RuntimeError, match="Only one test text message per day"):
        send_sms_download_link("9876543210", msg, settings)


def test_send_whatsapp_cloud_and_callmebot_auto_dispatch(monkeypatch) -> None:
    class FakeResp:
        def __init__(self, text: str = "queued") -> None:
            self.text = text

        def raise_for_status(self) -> None:
            return None

    post_calls: list[dict] = []
    get_calls: list[dict] = []

    def fake_post(url: str, headers: dict, json: dict, timeout: float):
        post_calls.append({"url": url, "headers": headers, "json": json})
        return FakeResp()

    def fake_get(url: str, params: dict, timeout: float):
        get_calls.append({"url": url, "params": params})
        return FakeResp("Message queued")

    monkeypatch.setattr("app.services.sms_sender.httpx.post", fake_post)
    monkeypatch.setattr("app.services.sms_sender.httpx.get", fake_get)

    cloud_settings = Settings(
        sms_provider="whatsapp_cloud",
        whatsapp_phone_number_id="123456",
        whatsapp_access_token="token-abc",
    )
    assert send_sms_download_link("9876543210", "Download PDF", cloud_settings) == "whatsapp_cloud"
    assert post_calls[0]["json"]["messaging_product"] == "whatsapp"
    assert post_calls[0]["json"]["to"] == "919876543210"

    cb_settings = Settings(sms_provider="callmebot", callmebot_api_key="999111")
    assert send_sms_download_link("9876543210", "Download PDF", cb_settings) == "callmebot"
    assert get_calls[0]["params"]["phone"] == "+919876543210"
    assert get_calls[0]["params"]["apikey"] == "999111"

