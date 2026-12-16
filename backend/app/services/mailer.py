import html
import logging
import smtplib
from email.message import EmailMessage

from app.core.config import Settings

logger = logging.getLogger(__name__)


def mask_email(email: str) -> str:
    """Mask an email address for UI and log output (e.g. ch***@gmail.com)."""
    cleaned = email.strip()
    if "@" not in cleaned:
        return "***"
    local, domain = cleaned.split("@", maxsplit=1)
    prefix = local[:2] if len(local) > 2 else local[:1]
    return f"{prefix}***@{domain}"


def send_password_reset_email(
    to_email: str,
    reset_url: str,
    settings: Settings,
) -> str:
    """Send password reset email via SMTP (587 STARTTLS or 465 SSL).

    Returns 'smtp' when delivered, 'console' when printed in development,
    or 'unconfigured' in non-development environments without SMTP.
    Raises smtplib.SMTPException / OSError if SMTP sending fails.
    """
    host = settings.smtp_host.strip()
    masked = mask_email(to_email)

    if not host:
        if settings.app_env.lower() == "development":
            logger.warning("SMTP not configured, link printed instead.")
            print(f"[DEV MAIL] Password reset link for {masked}: {reset_url}")
            return "console"
        logger.error("SMTP_HOST is not configured in %s environment.", settings.app_env)
        return "unconfigured"

    msg = EmailMessage()
    msg["Subject"] = "Reset your SevaMitra AI admin password"
    msg["From"] = settings.mail_from
    msg["To"] = to_email
    msg.set_content(
        "You requested to reset your SevaMitra AI admin password.\n\n"
        f"Open this link within 15 minutes to choose a new password:\n{reset_url}\n\n"
        "This link expires in 15 minutes.\n"
        "If you did not request this, ignore this email.\n"
    )

    escaped_url = html.escape(reset_url, quote=True)
    html_body = (
        "<!doctype html><html lang='en'><body style=\"font-family: Inter, Arial, sans-serif; "
        "color: #2C3531; background: #FBF7F1; padding: 24px;\">"
        "<div style=\"max-width: 560px; margin: 0 auto; background: #FFFFFF; "
        "border: 1px solid #D9B08C; border-radius: 16px; padding: 28px;\">"
        "<h1 style=\"margin: 0 0 12px; font-size: 22px; color: #2C3531;\">"
        "Reset your SevaMitra AI admin password</h1>"
        "<p style=\"margin: 0 0 20px; font-size: 16px; line-height: 1.6;\">"
        "Click the button below within <strong>15 minutes</strong> to set a new password "
        "for your administrator account.</p>"
        f"<p style=\"margin: 0 0 20px;\"><a href=\"{escaped_url}\" "
        "style=\"display: inline-block; background: #116466; color: #FFFFFF; "
        "padding: 14px 24px; border-radius: 12px; text-decoration: none; font-weight: 600;\">"
        "Reset password</a></p>"
        "<p style=\"margin: 0 0 12px; font-size: 14px; color: #2C3531; word-break: break-all;\">"
        f"Direct link: <a href=\"{escaped_url}\" style=\"color: #116466;\">{escaped_url}</a></p>"
        "<p style=\"margin: 0; font-size: 14px; color: #2C3531;\">"
        "This link expires in 15 minutes. If you did not request this, ignore this email.</p>"
        "</div></body></html>"
    )
    msg.add_alternative(html_body, subtype="html")

    try:
        if int(settings.smtp_port) == 465:
            with smtplib.SMTP_SSL(host, 465, timeout=15) as server:
                if settings.smtp_user:
                    server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(host, int(settings.smtp_port), timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                if settings.smtp_user:
                    server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)
    except Exception as exc:
        logger.error(
            "Failed to send reset email to %s: %s: %s",
            masked,
            type(exc).__name__,
            exc,
        )
        raise

    logger.info("reset email sent to %s", masked)
    return "smtp"


def send_test_message(to_email: str, settings: Settings) -> None:
    """Send a short SMTP configuration test message."""
    host = settings.smtp_host.strip()
    if not host:
        raise RuntimeError(
            "SMTP_HOST is not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USER, and "
            "SMTP_PASSWORD in backend/.env or .env."
        )

    msg = EmailMessage()
    msg["Subject"] = "SevaMitra AI — SMTP Test Email"
    msg["From"] = settings.mail_from
    msg["To"] = to_email
    msg.set_content(
        "This is a test email from SevaMitra AI confirming your SMTP settings work."
    )

    if int(settings.smtp_port) == 465:
        with smtplib.SMTP_SSL(host, 465, timeout=15) as server:
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, int(settings.smtp_port), timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
