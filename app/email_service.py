import smtplib
from email.message import EmailMessage

from fastapi import HTTPException, status

from app.config import settings


def send_email(recipients: list[str], subject: str, body: str) -> str:
    """
    Send an email to a list of recipients.

    In "mock" mode (default), prints the email details to the console.
    In "smtp" mode, sends via the configured SMTP server.
    """
    if not recipients:
        return settings.EMAIL_MODE

    if settings.EMAIL_MODE == "mock":
        print("\n" + "=" * 50)
        print("[MOCK EMAIL]")
        print(f"From:    {settings.SMTP_FROM}")
        print(f"To:      {', '.join(recipients)}")
        print(f"Subject: {subject}")
        print("-" * 50)
        print(body)
        print("=" * 50 + "\n")
        return "mock"

    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except (smtplib.SMTPException, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to send email via SMTP.",
        ) from exc

    return "smtp"
