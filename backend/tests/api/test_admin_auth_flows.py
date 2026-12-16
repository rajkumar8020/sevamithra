from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select, update

from app.core.config import get_settings
from app.core.rate_limit import (
    forgot_email_rate_limiter,
    forgot_ip_rate_limiter,
    login_rate_limiter,
    reset_rate_limiter,
    setup_rate_limiter,
)
from app.db.session import get_session_factory
from app.main import app
from app.models.admin import PasswordResetToken


def _configure_env(tmp_path: Path, monkeypatch, **overrides: str) -> None:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'auth_flows.db'}")
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("ADMIN_JWT_SECRET", "unit-test-secret-key-32-bytes-minimum")
    monkeypatch.setenv("ADMIN_SETUP_KEY", "test-setup-secret")
    monkeypatch.setenv("SMTP_HOST", "")
    for key, value in overrides.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()
    for limiter in (
        login_rate_limiter,
        forgot_ip_rate_limiter,
        forgot_email_rate_limiter,
        reset_rate_limiter,
        setup_rate_limiter,
    ):
        limiter.reset()


def test_first_time_setup_flow_and_protection(tmp_path: Path, monkeypatch) -> None:
    """setup-status, wrong key, production disabled, single-use setup -> 409."""
    _configure_env(tmp_path, monkeypatch)
    client = TestClient(app)

    status_before = client.get("/api/admin/setup-status")
    assert status_before.status_code == 200
    assert status_before.json() == {"needs_setup": True}

    # Wrong setup key rejected
    bad_key = client.post(
        "/api/admin/setup",
        json={
            "username": "firstadmin",
            "email": "admin@example.gov.in",
            "password": "StrongPass123",
            "setup_key": "wrong-key",
        },
    )
    assert bad_key.status_code == 403

    # Production with empty ADMIN_SETUP_KEY is disabled
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("ADMIN_SETUP_KEY", "")
    get_settings.cache_clear()
    disabled_prod = client.post(
        "/api/admin/setup",
        json={
            "username": "firstadmin",
            "email": "admin@example.gov.in",
            "password": "StrongPass123",
            "setup_key": "",
        },
    )
    assert disabled_prod.status_code == 403

    # Restore setup key and create first admin
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("ADMIN_SETUP_KEY", "test-setup-secret")
    get_settings.cache_clear()
    created = client.post(
        "/api/admin/setup",
        json={
            "username": "firstadmin",
            "email": "admin@example.gov.in",
            "password": "StrongPass123",
            "setup_key": "test-setup-secret",
        },
    )
    assert created.status_code == 201
    assert created.headers.get("cache-control") == "no-store"
    assert created.json()["access_token"]
    assert created.json()["username"] == "firstadmin"

    # setup-status now false
    status_after = client.get("/api/admin/setup-status")
    assert status_after.status_code == 200
    assert status_after.json() == {"needs_setup": False}

    # Second setup permanently blocked -> 409
    second = client.post(
        "/api/admin/setup",
        json={
            "username": "secondadmin",
            "email": "other@example.gov.in",
            "password": "StrongPass123",
            "setup_key": "test-setup-secret",
        },
    )
    assert second.status_code == 409


def test_forgot_and_reset_password_security_rules(tmp_path: Path, monkeypatch) -> None:
    """Test reveal=false generic forgot response, hashed token, expiry, and revocation."""
    _configure_env(tmp_path, monkeypatch, RESET_REVEAL_EMAIL_MATCH="false")
    sent_links: list[str] = []

    def fake_send(_to: str, url: str, _settings) -> str:
        sent_links.append(url)
        return "smtp"

    monkeypatch.setattr("app.api.admin.send_password_reset_email", fake_send)
    client = TestClient(app)

    setup_resp = client.post(
        "/api/admin/setup",
        json={
            "username": "leadadmin",
            "email": "lead@example.gov.in",
            "password": "InitialPass123",
            "setup_key": "test-setup-secret",
        },
    )
    assert setup_resp.status_code == 201
    old_token = setup_resp.json()["access_token"]

    # Unknown vs known email return identical 200 payload
    unknown_resp = client.post(
        "/api/admin/password/forgot",
        json={"email": "nobody@example.gov.in"},
    )
    known_resp = client.post(
        "/api/admin/password/forgot",
        json={"email": "lead@example.gov.in"},
    )
    assert unknown_resp.status_code == 200
    assert known_resp.status_code == 200
    assert unknown_resp.json() == known_resp.json()
    assert len(sent_links) == 1

    raw_token_1 = sent_links[0].split("token=")[-1]

    # Token stored hashed in DB (not raw)
    session_local = get_session_factory()
    db = session_local()
    try:
        rows = db.execute(select(PasswordResetToken)).scalars().all()
        assert len(rows) == 1
        assert rows[0].token_hash != raw_token_1
        assert len(rows[0].token_hash) == 64
    finally:
        db.close()

    # Requesting a second forgot link invalidates the first unused token
    known_resp_2 = client.post(
        "/api/admin/password/forgot",
        json={"email": "lead@example.gov.in"},
    )
    assert known_resp_2.status_code == 200
    raw_token_2 = sent_links[1].split("token=")[-1]

    stale_reset = client.post(
        "/api/admin/password/reset",
        json={"token": raw_token_1, "new_password": "UpdatedPass456"},
    )
    assert stale_reset.status_code == 400

    # Weak password rejected by server policy
    weak_reset = client.post(
        "/api/admin/password/reset",
        json={"token": raw_token_2, "new_password": "short1"},
    )
    assert weak_reset.status_code in (400, 422)

    # Valid reset succeeds
    ok_reset = client.post(
        "/api/admin/password/reset",
        json={"token": raw_token_2, "new_password": "UpdatedPass456"},
    )
    assert ok_reset.status_code == 200
    assert ok_reset.headers.get("cache-control") == "no-store"

    # Reusing the same token fails
    reused = client.post(
        "/api/admin/password/reset",
        json={"token": raw_token_2, "new_password": "AnotherPass789"},
    )
    assert reused.status_code == 400

    # Old password fails, new password succeeds
    assert (
        client.post(
            "/api/admin/login",
            json={"username": "leadadmin", "password": "InitialPass123"},
        ).status_code
        == 401
    )
    new_login = client.post(
        "/api/admin/login",
        json={"username": "leadadmin", "password": "UpdatedPass456"},
    )
    assert new_login.status_code == 200

    # JWT issued before password reset is revoked
    revoked_check = client.get(
        "/api/admin/schemes",
        headers={"Authorization": f"Bearer {old_token}"},
    )
    assert revoked_check.status_code == 401

    # Expired token rejected
    client.post(
        "/api/admin/password/forgot",
        json={"email": "lead@example.gov.in"},
    )
    raw_token_3 = sent_links[2].split("token=")[-1]
    db = session_local()
    try:
        db.execute(
            update(PasswordResetToken)
            .where(PasswordResetToken.used_at.is_(None))
            .values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
        )
        db.commit()
    finally:
        db.close()

    expired_reset = client.post(
        "/api/admin/password/reset",
        json={"token": raw_token_3, "new_password": "ExpiredTry999"},
    )
    assert expired_reset.status_code == 400


def test_auth_rate_limits_return_retry_after(tmp_path: Path, monkeypatch) -> None:
    """Rate limiters trigger 429 with Retry-After on login, forgot, and setup."""
    _configure_env(
        tmp_path,
        monkeypatch,
        RATE_LIMIT_LOGIN="2/minute",
        RATE_LIMIT_FORGOT_EMAIL="2/hour",
        RATE_LIMIT_FORGOT_IP="5/hour",
        RATE_LIMIT_SETUP="2/hour",
    )
    client = TestClient(app)

    # Setup rate limit
    for _ in range(2):
        client.post(
            "/api/admin/setup",
            json={
                "username": "admin1",
                "email": "a1@example.gov.in",
                "password": "StrongPass123",
                "setup_key": "wrong",
            },
        )
    setup_limited = client.post(
        "/api/admin/setup",
        json={
            "username": "admin1",
            "email": "a1@example.gov.in",
            "password": "StrongPass123",
            "setup_key": "wrong",
        },
    )
    assert setup_limited.status_code == 429
    assert setup_limited.headers.get("retry-after")

    # Forgot email rate limit
    for _ in range(2):
        assert (
            client.post(
                "/api/admin/password/forgot",
                json={"email": "someone@example.gov.in"},
            ).status_code
            in (200, 404)
        )
    forgot_limited = client.post(
        "/api/admin/password/forgot",
        json={"email": "someone@example.gov.in"},
    )
    assert forgot_limited.status_code == 429
    assert forgot_limited.headers.get("retry-after")

    # Login rate limit
    for _ in range(2):
        client.post(
            "/api/admin/login",
            json={"username": "admin", "password": "wrong"},
        )
    login_limited = client.post(
        "/api/admin/login",
        json={"username": "admin", "password": "wrong"},
    )
    assert login_limited.status_code == 429
    assert login_limited.headers.get("retry-after")


def test_setup_rejects_common_personal_passwords_and_bad_usernames(
    tmp_path: Path, monkeypatch
) -> None:
    """Reject short/invalid usernames, common passwords, and username/email in password."""
    _configure_env(tmp_path, monkeypatch)
    client = TestClient(app)

    # Invalid username (<4 chars or hyphen)
    for bad_user in ("abc", "bad-user"):
        resp = client.post(
            "/api/admin/setup",
            json={
                "username": bad_user,
                "email": "ok@example.gov.in",
                "password": "StrongPass123",
                "setup_key": "test-setup-secret",
            },
        )
        assert resp.status_code == 422

    # Common password
    common_resp = client.post(
        "/api/admin/setup",
        json={
            "username": "good_admin",
            "email": "chief@example.gov.in",
            "password": "Password123",
            "setup_key": "test-setup-secret",
        },
    )
    assert common_resp.status_code == 400

    # Password containing username
    user_in_pass = client.post(
        "/api/admin/setup",
        json={
            "username": "good_admin",
            "email": "chief@example.gov.in",
            "password": "Mygood_admin99",
            "setup_key": "test-setup-secret",
        },
    )
    assert user_in_pass.status_code == 400

    # Password containing email local part
    email_in_pass = client.post(
        "/api/admin/setup",
        json={
            "username": "good_admin",
            "email": "chief@example.gov.in",
            "password": "Strongchief99",
            "setup_key": "test-setup-secret",
        },
    )
    assert email_in_pass.status_code == 400


def test_forgot_reveal_match_smtp_delivery_errors_and_account_email(
    tmp_path: Path, monkeypatch
) -> None:
    """Test 404 Email not matched, 422 format, case-insensitive lookup, SMTP, and account email."""
    _configure_env(tmp_path, monkeypatch, RESET_REVEAL_EMAIL_MATCH="true")
    client = TestClient(app)

    setup_resp = client.post(
        "/api/admin/setup",
        json={
            "username": "mailadmin",
            "email": "CharanUser@Gmail.com",
            "password": "StrongPass123",
            "setup_key": "test-setup-secret",
        },
    )
    assert setup_resp.status_code == 201
    token = setup_resp.json()["access_token"]

    # Invalid email format -> 422 before lookup
    bad_fmt = client.post("/api/admin/password/forgot", json={"email": "not-an-email"})
    assert bad_fmt.status_code == 422
    assert "valid email" in bad_fmt.json()["detail"].lower()

    # Unknown email -> 404 Email not matched
    unmatched = client.post(
        "/api/admin/password/forgot",
        json={"email": "nobody@gmail.com"},
    )
    assert unmatched.status_code == 404
    assert unmatched.json()["detail"] == "Email not matched"

    # Known email with different case & whitespace -> 200 + delivery="console"
    console_resp = client.post(
        "/api/admin/password/forgot",
        json={"email": "  charanuser@gmail.com  "},
    )
    assert console_resp.status_code == 200
    body = console_resp.json()
    assert body["masked_email"] == "ch***@gmail.com"
    assert body["delivery"] == "console"

    # Fake SMTP delivery -> calls starttls, login, send_message once and stores hashed token
    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=15):
            self.host = host
            self.port = port
            self.timeout = timeout
            self.started_tls = False
            self.logged_in = None

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def ehlo(self):
            pass

        def starttls(self):
            self.started_tls = True

        def login(self, user, pwd):
            self.logged_in = (user, pwd)

        def send_message(self, msg):
            sent_messages.append((self, msg))

    monkeypatch.setenv("SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USER", "sender@gmail.com")
    monkeypatch.setenv("SMTP_PASSWORD", "app-pass-16chars")
    monkeypatch.setenv("MAIL_FROM", "SevaMitra AI <sender@gmail.com>")
    get_settings.cache_clear()
    monkeypatch.setattr("app.services.mailer.smtplib.SMTP", FakeSMTP)

    smtp_resp = client.post(
        "/api/admin/password/forgot",
        json={"email": "CHARANUSER@gmail.com"},
    )
    assert smtp_resp.status_code == 200
    assert smtp_resp.json()["masked_email"] == "ch***@gmail.com"
    assert "delivery" not in smtp_resp.json()
    assert len(sent_messages) == 1
    fake_inst, sent_msg = sent_messages[0]
    assert fake_inst.started_tls is True
    assert fake_inst.logged_in == ("sender@gmail.com", "app-pass-16chars")
    assert sent_msg["To"] == "charanuser@gmail.com"
    assert sent_msg["Subject"] == "Reset your SevaMitra AI admin password"
    plain_part = sent_msg.get_body(preferencelist=("plain",)).get_content()
    html_part = sent_msg.get_body(preferencelist=("html",)).get_content()
    assert "token=" in plain_part
    assert "token=" in html_part
    raw_tok = plain_part.split("token=")[-1].splitlines()[0].strip()
    session_local = get_session_factory()
    db = session_local()
    try:
        tokens = db.execute(select(PasswordResetToken)).scalars().all()
        assert all(t.token_hash != raw_tok for t in tokens)
    finally:
        db.close()

    # SMTP failure returns 502 and never false 200
    class FailingSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            raise OSError("SMTP connection refused")

        def __exit__(self, *args):
            return False

    monkeypatch.setattr("app.services.mailer.smtplib.SMTP", FailingSMTP)
    failed_resp = client.post(
        "/api/admin/password/forgot",
        json={"email": "charanuser@gmail.com"},
    )
    assert failed_resp.status_code == 502
    assert failed_resp.json()["detail"] == "Could not send the email. Please try again later."

    # Account email update requires current password
    headers = {"Authorization": f"Bearer {token}"}
    acct = client.get("/api/admin/account", headers=headers).json()
    assert acct["email"] == "charanuser@gmail.com"
    wrong_pw = client.post(
        "/api/admin/account/email",
        headers=headers,
        json={"current_password": "wrong", "new_email": "NewMail@Gmail.com"},
    )
    assert wrong_pw.status_code == 401
    ok_email = client.post(
        "/api/admin/account/email",
        headers=headers,
        json={"current_password": "StrongPass123", "new_email": "  NewMail@Gmail.com "},
    )
    assert ok_email.status_code == 200
    assert ok_email.json()["email"] == "newmail@gmail.com"
