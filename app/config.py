# config.py — loads all settings from the .env file using pydantic-settings.
# Every value is read from environment variables; nothing is hardcoded here.

from pathlib import Path
from pydantic_settings import BaseSettings

# Resolve the .env file relative to this file's location so it works
# regardless of the working directory (local dev, Docker, Alembic, etc.)
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    # PostgreSQL connection string (asyncpg driver)
    DATABASE_URL: str

    # Secret key used to sign JWT tokens
    SECRET_KEY: str

    # JWT signing algorithm (e.g. HS256)
    ALGORITHM: str = "HS256"

    # How long (in minutes) an access token stays valid
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Groq API key for LLM health summaries
    GROQ_API_KEY: str

    model_config = {"env_file": str(_ENV_FILE), "env_file_encoding": "utf-8"}


# Create a single shared instance used throughout the app
settings = Settings()
