"""Application configuration and secure credential management."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv, set_key

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"

DEFAULT_JIRA_URL = "https://subtleenglish1987.atlassian.net"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

ENV_KEYS = {
    "jira_url": "JIRA_URL",
    "jira_email": "JIRA_EMAIL",
    "jira_api_token": "JIRA_API_TOKEN",
    "groq_api_token": "GROQ_API_TOKEN",
    "jira_project_key": "JIRA_PROJECT_KEY",
    "groq_model": "GROQ_MODEL",
}


@dataclass
class Settings:
    jira_url: str = DEFAULT_JIRA_URL
    jira_email: str = ""
    jira_api_token: str = ""
    groq_api_token: str = ""
    jira_project_key: str = ""
    groq_model: str = DEFAULT_GROQ_MODEL

    def is_jira_configured(self) -> bool:
        return bool(self.jira_url and self.jira_email and self.jira_api_token)

    def is_groq_configured(self) -> bool:
        return bool(self.groq_api_token)


def load_settings() -> Settings:
    """Load settings from environment / .env file."""
    if ENV_FILE.exists():
        load_dotenv(ENV_FILE, override=False)

    return Settings(
        jira_url=os.getenv(ENV_KEYS["jira_url"], DEFAULT_JIRA_URL).strip().rstrip("/"),
        jira_email=os.getenv(ENV_KEYS["jira_email"], "").strip(),
        jira_api_token=os.getenv(ENV_KEYS["jira_api_token"], "").strip(),
        groq_api_token=os.getenv(ENV_KEYS["groq_api_token"], "").strip(),
        jira_project_key=os.getenv(ENV_KEYS["jira_project_key"], "").strip().upper(),
        groq_model=os.getenv(ENV_KEYS["groq_model"], DEFAULT_GROQ_MODEL).strip()
        or DEFAULT_GROQ_MODEL,
    )


def save_settings(settings: Settings) -> None:
    """Persist non-empty settings to .env and update the process environment."""
    values = {
        ENV_KEYS["jira_url"]: settings.jira_url.strip().rstrip("/"),
        ENV_KEYS["jira_email"]: settings.jira_email.strip(),
        ENV_KEYS["jira_api_token"]: settings.jira_api_token.strip(),
        ENV_KEYS["groq_api_token"]: settings.groq_api_token.strip(),
        ENV_KEYS["jira_project_key"]: settings.jira_project_key.strip().upper(),
        ENV_KEYS["groq_model"]: settings.groq_model.strip() or DEFAULT_GROQ_MODEL,
    }

    if not ENV_FILE.exists():
        ENV_FILE.touch()

    for key, value in values.items():
        set_key(str(ENV_FILE), key, value, quote_mode="always")
        os.environ[key] = value


def mask_secret(value: str) -> str:
    """Return a masked representation safe for UI display."""
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:3]}{'*' * (len(value) - 6)}{value[-3:]}"
