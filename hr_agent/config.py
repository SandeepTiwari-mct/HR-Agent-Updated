
"""Central configuration for the HR Agent."""

import os
from .env_config import get_settings

# Load the active environment configuration.
settings = get_settings()

# OpenAI configuration.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = settings["openai_model"]

# Preserve the existing DB_PATH interface.
# Used by app.py and hr_agent/db.py.
DB_PATH = settings["database_path"]
