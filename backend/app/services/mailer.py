import logging
import smtplib
from email.message import EmailMessage

from app.core.config import Settings

logger = logging.getLogger(__name__)


def send_password_reset_email(
    to_email: str,
    reset_url: str,
    settings: Settings,
) -> None:
    """Send password reset email via SMTP, or log reset URL in development."""
    if not settings.smtp_host.strip():
        if settings.app_env.lower() == "development":
            logger.warning(
                "SMTP_HOST is not configured; printing password reset link to console."
            )
            print(f"[DEV MAIL] Password reset link for {to_email}: {reset_url}")
        else:
            logger.error("SMTP_HOST is not configured in %s environment.", settings.app_env)
        return

    msg = EmailMessage()
    msg["Subject"] = f"{settings.app_name} — Admin Password Reset"
    msg["From"] = settings.mail_from
    msg["To"] = to_email
    msg.set_content(
        "You requested a password reset for your SevaMitra AI admin account.\n\n"
        f"Open this link within 15 minutes to set a new password:\n{reset_url}\n\n"
        "If you did not request this, you can safely ignore this message.\n"
    )

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        server.starttls()
        if settings.smtp_user:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)
