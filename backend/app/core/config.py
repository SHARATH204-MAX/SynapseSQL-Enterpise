import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load root or local .env
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "MAJOR_PROJECT" / ".env")

_BUNDLED_SQLITE_PATH = str(
    (Path(__file__).resolve().parent.parent.parent / "data" / "student.db").resolve()
)
_CONFIGURED_SQLITE_PATH = os.getenv("SQLITE_DB_PATH") or _BUNDLED_SQLITE_PATH
_CONFIGURED_SQLITE_DIR = os.getenv("SQLITE_DATA_DIR") or str(
    Path(_CONFIGURED_SQLITE_PATH).expanduser().resolve().parent
)


class Settings(BaseSettings):
    PROJECT_NAME: str = "SynapseSQL Enterprise API"
    VERSION: str = "2.0.0"
    API_V1_STR: str = "/api"

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GOOGLE_CLIENT_ID: str = os.getenv(
        "GOOGLE_CLIENT_ID",
        "243618861510-vlht74a0dj2a2tgoit8n4e0v12pse2oq.apps.googleusercontent.com"
    )

    # Session signing key. Deliberately has NO fallback default.
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "")

    LEAKED_SECRETS: set[str] = {
        "synapsesql-enterprise-secret-jwt-key-2026-production",
    }
    MIN_JWT_SECRET_LENGTH: int = 32

    # Set SQLITE_DB_PATH=/var/data/student.db and SQLITE_DATA_DIR=/var/data
    # in Render after attaching a Persistent Disk mounted at /var/data.
    DEFAULT_SQLITE_PATH: str = _CONFIGURED_SQLITE_PATH
    SQLITE_DATA_DIR: str = _CONFIGURED_SQLITE_DIR
    AUTH_DB_PATH: str = str(
        (Path(__file__).resolve().parent.parent.parent / "data" / "auth.db").resolve()
    )

    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_ANON_KEY: str = os.getenv("SUPABASE_ANON_KEY", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*"
    ]

    READ_ONLY_DEFAULT: bool = True


def _validate_jwt_secret(secret: str) -> str:
    candidate = (secret or "").strip()

    if not candidate:
        raise RuntimeError(
            "JWT_SECRET_KEY is not set. Refusing to start with an unsigned/known "
            "session secret. Generate one with: "
            'python -c "import secrets; print(secrets.token_urlsafe(48))"'
        )

    if candidate in settings.LEAKED_SECRETS:
        raise RuntimeError(
            "JWT_SECRET_KEY matches a secret that has been committed to source "
            "control and must be considered public. Generate a new value."
        )

    if len(candidate) < settings.MIN_JWT_SECRET_LENGTH:
        raise RuntimeError(
            f"JWT_SECRET_KEY is too short ({len(candidate)} chars); "
            f"minimum is {settings.MIN_JWT_SECRET_LENGTH}. Refusing to start."
        )

    return candidate


settings = Settings()
settings.JWT_SECRET_KEY = _validate_jwt_secret(settings.JWT_SECRET_KEY)
