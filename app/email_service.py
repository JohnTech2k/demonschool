import logging
import smtplib
from email.message import EmailMessage

from fastapi import HTTPException, status

from app.config import settings

logger = logging.getLogger(__name__)


def send_email(recipients: list[str], subject: str, body: str) -> str:
    """
    Send an email to a list of recipients.

    In "mock" mode (default), logs the email summary without sending.
    In "smtp" mode, sends via the configured SMTP server using Bcc to protect parent privacy.
    """
    if not recipients:
        return settings.EMAIL_MODE

    if settings.EMAIL_MODE == "mock":
        logger.info(
            "[MOCK EMAIL] recipients_count=%d subject=%r",
            len(recipients),
            subject,
        )
        return "mock"

    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM
    msg["To"] = settings.SMTP_FROM
    msg["Bcc"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except (smtplib.SMTPException, OSError) as exc:
        logger.error("SMTP delivery failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to send email via SMTP.",
        ) from exc

    logger.info("SMTP email sent: recipients_count=%d", len(recipients))
    return "smtp"
