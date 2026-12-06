import smtplib
import ssl
from email.message import EmailMessage

from src.core.exceptions import ConfigurationError, ExternalServiceError
from src.core.logging import get_logger
from src.core.settings import get_settings

logger = get_logger(__name__)


def send_email(to_email: str, subject: str, body: str) -> None:
    """Send a plain-text email via configured SMTP with STARTTLS."""
    settings = get_settings()

    if not settings.SMTP_HOST or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        raise ConfigurationError(
            "SMTP is not configured. Set SMTP_HOST, SMTP_USERNAME, and SMTP_PASSWORD in .env."
        )

    from_email = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email
    msg.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            if settings.SMTP_USE_TLS:
                server.starttls(context=ssl.create_default_context())
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD.get_secret_value())
            server.send_message(msg)
        logger.info("Sent outreach email to=%s subject=%s", to_email, subject)
    except Exception as exc:
        logger.exception("Failed to send email to=%s", to_email)
        raise ExternalServiceError(f"Failed to send email to '{to_email}'.", detail=str(exc)) from exc
