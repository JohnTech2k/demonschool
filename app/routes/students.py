from fastapi import APIRouter, Depends, Query, status

from app.auth import require_api_key
from app.database import get_db
from app.models import StudentCreate, StudentResponse

router = APIRouter(
    prefix="/students",
    tags=["Students"],
    dependencies=[Depends(require_api_key)],
)


def format_student(row) -> StudentResponse:
    data = dict(row)
    data["created_at"] = str(data["created_at"])
    return StudentResponse(**data)


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student",
)
def register_student(student: StudentCreate) -> StudentResponse:
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO students (name, class_name, parent_email)
            VALUES (?, ?, ?)
            """,
            (
                student.name.strip(),
                student.class_name.strip(),
                str(student.parent_email),
            ),
        )
        conn.commit()

        row = conn.execute(
            """
            SELECT id, name, class_name, parent_email, created_at
            FROM students WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    return format_student(row)


@router.get(
    "",
    response_model=list[StudentResponse],
    summary="View registered students",
)
def list_students(
    class_name: str | None = Query(
        default=None,
        max_length=50,
        description="Optional class name to filter students.",
    ),
) -> list[StudentResponse]:
    with get_db() as conn:
        if class_name:
            rows = conn.execute(
                """
                SELECT id, name, class_name, parent_email, created_at
                FROM students
                WHERE class_name = ?
                ORDER BY id DESC
                """,
                (class_name.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, name, class_name, parent_email, created_at
                FROM students
                ORDER BY id DESC
                """
            ).fetchall()

    return [format_student(row) for row in rows]
