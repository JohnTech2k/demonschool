import os
from dotenv import load_dotenv

load_dotenv()

_PLACEHOLDER_VALUES = {
    "smtp.example.com",
    "your-email@example.com",
    "your-app-password",
    "your-secret-api-key",
}


class Settings:
    """Application settings loaded from environment variables."""

    APP_ENV: str = os.getenv("APP_ENV", "development").strip().lower()
    API_KEY: str = os.getenv("API_KEY", "").strip()

    EMAIL_MODE: str = os.getenv("EMAIL_MODE", "mock").strip().lower()
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "").strip()
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "").strip()
    SMTP_FROM: str = os.getenv("SMTP_FROM", "noreply@demonschool.local").strip()

    DB_HOST: str = os.getenv("DB_HOST", "localhost").strip()
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_NAME: str = os.getenv("DB_NAME", "demon_school").strip()
    DB_USER: str = os.getenv("DB_USER", "john").strip()
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")

    def validate(self) -> None:
        """Validate environment, API key, email mode, MySQL, and SMTP settings."""
        if self.APP_ENV not in {"development", "production"}:
            raise ValueError(
                f"Invalid APP_ENV '{self.APP_ENV}'. Must be 'development' or 'production'."
            )

        if self.APP_ENV == "production" and (
            not self.API_KEY or self.API_KEY in _PLACEHOLDER_VALUES
        ):
            raise ValueError(
                "A strong non-placeholder API_KEY is required when APP_ENV=production."
            )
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
