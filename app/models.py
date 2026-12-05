from pydantic import BaseModel, EmailStr, Field


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Alice Smith"])
    class_name: str = Field(..., min_length=1, max_length=50, examples=["Grade 5"])
    parent_email: EmailStr = Field(..., max_length=254, examples=["parent@example.com"])


class StudentResponse(BaseModel):
    id: int
    name: str
    class_name: str
    parent_email: EmailStr
    created_at: str


class HolidayAnnouncement(BaseModel):
    title: str = Field(..., min_length=1, max_length=150, examples=["Winter Break"])
    holiday_date: str = Field(..., min_length=1, max_length=30, examples=["2026-12-25"])
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        examples=["School will be closed for Winter Break. Classes resume Jan 5."],
    )
    class_name: str | None = Field(
        default=None,
        max_length=50,
        description="Optional class filter. Leave empty to notify all parents.",
        examples=["Grade 5"],
    )


class HomeworkNotification(BaseModel):
    subject: str = Field(..., min_length=1, max_length=100, examples=["Mathematics"])
    class_name: str = Field(..., min_length=1, max_length=50, examples=["Grade 5"])
    due_date: str = Field(..., min_length=1, max_length=30, examples=["2026-12-08"])
    details: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        examples=["Complete exercises 1 to 10 on page 42."],
    )


class GeneralAnnouncement(BaseModel):
    title: str = Field(..., min_length=1, max_length=150, examples=["Parent-Teacher Meeting"])
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        examples=["Parent-teacher meetings will be held this Friday at 3:00 PM."],
    )
    class_name: str | None = Field(
        default=None,
        max_length=50,
        description="Optional class filter. Leave empty to notify all parents.",
        examples=["Grade 5"],
    )


class NotificationResult(BaseModel):
    mode: str
    recipients_count: int
    subject: str
