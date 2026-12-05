import pymysql

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import require_api_key
from app.database import get_db
from app.email_service import send_email
from app.models import (
    GeneralAnnouncement,
    HolidayAnnouncement,
    HomeworkNotification,
    NotificationResult,
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    dependencies=[Depends(require_api_key)],
)


def _get_parent_emails(class_name: str | None = None) -> list[str]:
    """Fetch unique parent email addresses, optionally filtered by class."""
    try:
        with get_db() as conn:
            if class_name:
                rows = conn.execute(
                    "SELECT DISTINCT parent_email FROM students WHERE class_name = ?",
                    (class_name.strip(),),
                ).fetchall()
            else:
                rows = conn.execute("SELECT DISTINCT parent_email FROM students").fetchall()
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred.",
        ) from exc

    emails = [row["parent_email"] for row in rows]
    if not emails:
        detail = (
            f"No students registered in class '{class_name}'."
            if class_name
            else "No students registered yet."
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    return emails


@router.post(
    "/holiday",
    response_model=NotificationResult,
    summary="Send school holiday announcement to parents",
)
def send_holiday_announcement(payload: HolidayAnnouncement) -> NotificationResult:
    recipients = _get_parent_emails(payload.class_name)
    subject = f"[Demon School] Holiday Notice: {payload.title} ({payload.holiday_date})"
    body = (
        f"Dear Parents,\n\n"
        f"Holiday: {payload.title}\n"
        f"Date: {payload.holiday_date}\n\n"
        f"{payload.message}\n\n"
        f"Best regards,\nDemon School"
    )
    mode = send_email(recipients, subject, body)
    return NotificationResult(
        mode=mode,
        recipients_count=len(recipients),
        subject=subject,
    )


@router.post(
    "/homework",
    response_model=NotificationResult,
    summary="Send homework notification to parents",
)
def send_homework_notification(payload: HomeworkNotification) -> NotificationResult:
    recipients = _get_parent_emails(payload.class_name)
    subject = f"[Demon School] Homework ({payload.class_name} - {payload.subject})"
    body = (
        f"Dear Parents,\n\n"
        f"Class: {payload.class_name}\n"
        f"Subject: {payload.subject}\n"
        f"Due Date: {payload.due_date}\n\n"
        f"Details:\n{payload.details}\n\n"
        f"Best regards,\nDemon School"
    )
    mode = send_email(recipients, subject, body)
    return NotificationResult(
        mode=mode,
        recipients_count=len(recipients),
        subject=subject,
    )


@router.post(
    "/general",
    response_model=NotificationResult,
    summary="Send general announcement to parents",
)
def send_general_announcement(payload: GeneralAnnouncement) -> NotificationResult:
    recipients = _get_parent_emails(payload.class_name)
    subject = f"[Demon School] Announcement: {payload.title}"
    body = (
        f"Dear Parents,\n\n"
        f"{payload.message}\n\n"
        f"Best regards,\nDemon School"
    )
    mode = send_email(recipients, subject, body)
    return NotificationResult(
        mode=mode,
        recipients_count=len(recipients),
        subject=subject,
    )
