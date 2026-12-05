import unittest
from contextlib import contextmanager
from datetime import datetime
from unittest.mock import patch

import pymysql
from fastapi import HTTPException

from app.auth import require_api_key
from app.config import Settings, settings
from app.models import (
    GeneralAnnouncement,
    HolidayAnnouncement,
    HomeworkNotification,
    StudentCreate,
)
from app.routes.notifications import (
    send_general_announcement,
    send_holiday_announcement,
    send_homework_notification,
)
from app.routes.students import list_students, register_student


class _FakeCursor:
    def __init__(self, rows=None, lastrowid=1):
        self._rows = rows or []
        self.lastrowid = lastrowid

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeMySQLConn:
    def __init__(self):
        self.students = []
        self._next_id = 1

    def execute(self, query: str, params=None):
        params = params or ()
        q = " ".join(query.strip().split())
        if q.startswith("INSERT INTO students"):
            row = {
                "id": self._next_id,
                "name": params[0],
                "class_name": params[1],
                "parent_email": params[2],
                "created_at": datetime(2026, 12, 5, 11, 0, 0),
            }
            self.students.append(row)
            self._next_id += 1
            return _FakeCursor(lastrowid=row["id"])
        if "WHERE id = ?" in q:
            sid = params[0]
            matches = [s for s in self.students if s["id"] == sid]
            return _FakeCursor(rows=matches)
        if "SELECT DISTINCT parent_email FROM students WHERE class_name = ?" in q:
            cls = params[0]
            emails = [
                {"parent_email": s["parent_email"]}
                for s in self.students
                if s["class_name"] == cls
            ]
            return _FakeCursor(rows=emails)
        if "SELECT DISTINCT parent_email FROM students" in q:
            emails = [{"parent_email": s["parent_email"]} for s in self.students]
            return _FakeCursor(rows=emails)
        if "WHERE class_name = ?" in q:
            cls = params[0]
            matches = [s for s in self.students if s["class_name"] == cls]
            return _FakeCursor(rows=matches)
        if q.startswith("SELECT id, name, class_name, parent_email, created_at FROM students"):
            return _FakeCursor(rows=list(reversed(self.students)))
        return _FakeCursor()

    def commit(self):
        pass


class DemonSchoolTests(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_mode = settings.EMAIL_MODE
        self._orig_key = settings.API_KEY
        settings.EMAIL_MODE = "mock"
        settings.API_KEY = "unit-test-secret-key"
        self._fake_conn = _FakeMySQLConn()

    def tearDown(self) -> None:
        settings.EMAIL_MODE = self._orig_mode
        settings.API_KEY = self._orig_key

    @contextmanager
    def _mock_get_db(self):
        yield self._fake_conn

    def test_auth_valid_and_invalid(self) -> None:
        self.assertEqual(require_api_key("unit-test-secret-key"), "unit-test-secret-key")
        with self.assertRaises(HTTPException) as ctx:
            require_api_key("wrong-key")
        self.assertEqual(ctx.exception.status_code, 401)

        with self.assertRaises(HTTPException) as ctx_none:
            require_api_key(None)
        self.assertEqual(ctx_none.exception.status_code, 401)

    def test_config_validation(self) -> None:
        s = Settings()
        s.APP_ENV = "production"
        s.API_KEY = "your-secret-api-key"
        with self.assertRaises(ValueError):
            s.validate()

        s2 = Settings()
        s2.EMAIL_MODE = "smtp"
        s2.SMTP_USER = "your-email@example.com"
        with self.assertRaises(ValueError):
            s2.validate()

    def test_students_and_notifications_mock(self) -> None:
        with (
            patch("app.routes.students.get_db", self._mock_get_db),
            patch("app.routes.notifications.get_db", self._mock_get_db),
        ):
            created = register_student(
                StudentCreate(
                    name="Test Student",
                    class_name="TestClass-101",
                    parent_email="testparent@example.com",
                )
            )
            self.assertEqual(created.name, "Test Student")
            self.assertEqual(created.class_name, "TestClass-101")

            students = list_students(class_name="TestClass-101")
            self.assertEqual(len(students), 1)
            self.assertEqual(students[0].parent_email, "testparent@example.com")

            holiday = send_holiday_announcement(
                HolidayAnnouncement(
                    title="Test Holiday",
                    holiday_date="2026-12-25",
                    message="Closed for testing.",
                    class_name="TestClass-101",
                )
            )
            self.assertEqual(holiday.mode, "mock")
            self.assertEqual(holiday.recipients_count, 1)

            homework = send_homework_notification(
                HomeworkNotification(
                    subject="Math",
                    class_name="TestClass-101",
                    due_date="2026-12-10",
                    details="Page 10",
                )
            )
            self.assertEqual(homework.mode, "mock")
            self.assertEqual(homework.recipients_count, 1)

            general = send_general_announcement(
                GeneralAnnouncement(
                    title="Notice",
                    message="Test announcement.",
                    class_name="TestClass-101",
                )
            )
            self.assertEqual(general.mode, "mock")
            self.assertEqual(general.recipients_count, 1)

    def test_mysql_error_handling(self) -> None:
        @contextmanager
        def _failing_db():
            raise pymysql.MySQLError("Simulated MySQL failure")
            yield

        with patch("app.routes.notifications.get_db", _failing_db):
            with self.assertRaises(HTTPException) as ctx:
                send_general_announcement(
                    GeneralAnnouncement(
                        title="Notice",
                        message="Test announcement.",
                    )
                )
            self.assertEqual(ctx.exception.status_code, 500)
            self.assertEqual(ctx.exception.detail, "Database error occurred.")


if __name__ == "__main__":
    unittest.main()
