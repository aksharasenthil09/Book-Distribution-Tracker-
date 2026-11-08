"""Local settings; environment variables take precedence over .env."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

def database_settings():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise ValueError("Set DB_PASSWORD in your local .env file before opening database modules.")
    return dict(host=os.getenv("DB_HOST", "127.0.0.1"),
                port=int(os.getenv("DB_PORT", "3306")),
                user=os.getenv("DB_USER", "book_tracker"),
                password=password,
                database=os.getenv("DB_NAME", "book_distribution_db"))
