
"""Environment configuration for the HR Agent.

Development and testing use local .env files.
Production reads environment variables supplied by its host.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# Project root is the parent of the hr_agent directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Read the environment selected by the user or hosting platform.
APP_ENV = os.getenv("APP_ENV", "development").lower()

ALLOWED_ENVIRONMENTS = {"development", "testing", "production"}

if APP_ENV not in ALLOWED_ENVIRONMENTS:
    raise ValueError(
        f"Invalid APP_ENV: {APP_ENV}. "
        f"Choose from {sorted(ALLOWED_ENVIRONMENTS)}"
    )

# Load a local configuration file only for development/testing.
if APP_ENV in {"development", "testing"}:
    env_file = PROJECT_ROOT / f".env.{APP_ENV}"

    if not env_file.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {env_file}"
        )

    # Existing shell variables take precedence over file values.
        # Load environment-specific configuration first.
    load_dotenv(env_file, override=False)

    # Load local secrets without overriding existing settings.
    local_secrets_file = PROJECT_ROOT / ".env"

    if local_secrets_file.exists():
        load_dotenv(local_secrets_file, override=False)


def get_settings():
    """Return the active HR Agent configuration."""

    database_path = os.getenv(
        "DATABASE_PATH",
        "data/hr_agent_prod.db"
    )

    return {
        "app_name": os.getenv(
            "APP_NAME",
            "HR Multi-Agent Request Resolution Agent"
        ),
        "environment": APP_ENV,
        "debug": os.getenv("DEBUG", "false").lower() == "true",
        "log_level": os.getenv("LOG_LEVEL", "INFO").upper(),
        "database_path": database_path,
        "openai_model": os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini"
        ),
        "openai_key_configured": bool(
            os.getenv("OPENAI_API_KEY")
        ),
    }


if __name__ == "__main__":
    settings = get_settings()

    print("========== HR AGENT CONFIGURATION ==========")
    for key, value in settings.items():
        print(f"{key}: {value}")
