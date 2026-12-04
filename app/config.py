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

    EMAIL_MODE: str = os.getenv("EMAIL_MODE", "mock").strip().lower()
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "").strip()
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "").strip()
    SMTP_FROM: str = os.getenv("SMTP_FROM", "noreply@demonschool.local").strip()
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "demonschool.db").strip()

    def validate(self) -> None:
        """Validate email mode and required SMTP settings."""
        if self.EMAIL_MODE not in {"mock", "smtp"}:
            raise ValueError(
                f"Invalid EMAIL_MODE '{self.EMAIL_MODE}'. Must be 'mock' or 'smtp'."
            )

        if self.EMAIL_MODE == "smtp":
            required = {
                "SMTP_HOST": self.SMTP_HOST,
                "SMTP_PORT": str(self.SMTP_PORT) if self.SMTP_PORT > 0 else "",
                "SMTP_USER": self.SMTP_USER,
                "SMTP_PASSWORD": self.SMTP_PASSWORD,
                "SMTP_FROM": self.SMTP_FROM,
            }
            missing = [
                key
                for key, val in required.items()
                if not val or val in _PLACEHOLDER_VALUES
            ]
            if missing:
                raise ValueError(
                    f"Missing or placeholder SMTP settings for smtp mode: {', '.join(missing)}"
                )


settings = Settings()
settings.validate()
