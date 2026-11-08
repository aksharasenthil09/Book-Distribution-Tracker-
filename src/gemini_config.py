"""Optional Gemini configuration; no credentials are stored in source."""
import os
import config  # Loads the repository-local .env without overriding the environment.

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
