import os
from dotenv import load_dotenv

load_dotenv()

_PLACEHOLDER_VALUES = {
    "smtp.example.com",
    "your-email@example.com",
    "your-app-password",
}


class Settings:
    """Application settings loaded from environment variables."""

    EMAIL_MODE = os.getenv("EMAIL_MODE", "mock").strip().lower()

    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "").strip()
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "").strip()
    SMTP_FROM = os.getenv("SMTP_FROM", "noreply@demonschool.local").strip()

    DB_HOST = os.getenv("DB_HOST", "localhost").strip()
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_NAME = os.getenv("DB_NAME", "demon_school").strip()
    DB_USER = os.getenv("DB_USER", "john").strip()
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    def validate(self) -> None:
        if self.EMAIL_MODE not in {"mock", "smtp"}:
            raise ValueError("EMAIL_MODE must be 'mock' or 'smtp'.")

        if self.DB_PORT <= 0 or not self.DB_NAME or not self.DB_USER:
            raise ValueError("Invalid MySQL configuration.")

        if self.EMAIL_MODE == "smtp":
            required = {
                "SMTP_HOST": self.SMTP_HOST,
                "SMTP_PORT": str(self.SMTP_PORT) if self.SMTP_PORT > 0 else "",
                "SMTP_USER": self.SMTP_USER,
                "SMTP_PASSWORD": self.SMTP_PASSWORD,
                "SMTP_FROM": self.SMTP_FROM,
            }
            missing = [
                key for key, val in required.items()
                if not val or val in _PLACEHOLDER_VALUES
            ]
            if missing:
                raise ValueError(
                    f"Missing or placeholder SMTP settings: {', '.join(missing)}"
                )


settings = Settings()
settings.validate()
