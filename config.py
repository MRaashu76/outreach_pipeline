"""
config.py
Central configuration loaded from environment variables.
All services import from here — single source of truth.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent / ".env")


class Config:
    # ── Apollo.io ─────────────────────────────────────────────────────────
    APOLLO_API_KEY: str = os.getenv("APOLLO_API_KEY", "")
    APOLLO_BASE_URL: str = "https://api.apollo.io/v1"
    APOLLO_LIMIT: int = 25                 # max companies to fetch

    # ── Prospeo ───────────────────────────────────────────────────────────
    PROSPEO_API_KEY: str = os.getenv("PROSPEO_API_KEY", "")
    PROSPEO_BASE_URL: str = "https://api.prospeo.io"

    TARGET_ROLES: list[str] = [
        "CEO",
        "CTO",
        "Founder",
        "Co-Founder",
        "VP Engineering",
        "VP Product",
        "VP Technology",
        "Head of Engineering",
        "Head of Product",
    ]

    # ── Brevo ─────────────────────────────────────────────────────────────
    BREVO_API_KEY: str = os.getenv("BREVO_API_KEY", "")
    BREVO_SENDER_EMAIL: str = os.getenv("BREVO_SENDER_EMAIL", "")
    BREVO_SENDER_NAME: str = os.getenv("BREVO_SENDER_NAME", "")
    BREVO_BASE_URL: str = "https://api.brevo.com/v3"

    # ── Retry ─────────────────────────────────────────────────────────────
    MAX_RETRIES: int = 4
    RETRY_BACKOFF_BASE: int = 1            # seconds; doubles each attempt
    RETRY_STATUS_CODES: set[int] = {429, 500, 502, 503, 504}

    # ── Logging ───────────────────────────────────────────────────────────
    LOG_FILE: str = str(Path(__file__).parent / "logs" / "pipeline.log")

    # ── General ───────────────────────────────────────────────────────────
    REQUEST_TIMEOUT: int = 30             # seconds per HTTP call


config = Config()
