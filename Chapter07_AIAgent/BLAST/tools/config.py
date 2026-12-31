"""Settings handling: load/save local .env, validate inputs, extract Jira IDs."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

JIRA_KEY_RE = re.compile(r"^[A-Z][A-Z0-9_]+-\d+$")
JIRA_KEY_IN_TEXT_RE = re.compile(r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]+-\d+(?![A-Za-z0-9_])")


@dataclass(frozen=True)
class Settings:
    jira_url: str = ""
    jira_email: str = ""
    jira_api_token: str = ""
    jira_project_key: str = ""
    groq_api_token: str = ""
    groq_model: str = DEFAULT_GROQ_MODEL

    @property
    def jira_configured(self) -> bool:
        return bool(self.jira_url and self.jira_email and self.jira_api_token)

    @property
    def groq_configured(self) -> bool:
        return bool(self.groq_api_token and self.groq_model)


def _parse_env_text(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            quote = value[0]
            value = value[1:-1]
            if quote == '"':
                value = value.replace('\\"', '"').replace("\\\\", "\\")
        if key:
            values[key] = value
    return values


def load_settings() -> Settings:
    file_values: dict[str, str] = {}
    if ENV_PATH.exists():
        try:
            file_values = _parse_env_text(ENV_PATH.read_text(encoding="utf-8"))
        except OSError:
            file_values = {}

    def pick(key: str, default: str = "") -> str:
        env_value = os.environ.get(key)
        if env_value is not None and env_value != "":
            return env_value.strip()
        value = file_values.get(key, default)
        return (value or "").strip()

    return Settings(
        jira_url=pick("JIRA_URL").rstrip("/"),
        jira_email=pick("JIRA_EMAIL"),
        jira_api_token=pick("JIRA_API_TOKEN"),
        jira_project_key=pick("JIRA_PROJECT_KEY").upper(),
        groq_api_token=pick("GROQ_API_TOKEN"),
        groq_model=pick("GROQ_MODEL") or DEFAULT_GROQ_MODEL,
    )


def _quote_env_value(value: str) -> str:
    value = value.replace("\r", "").replace("\n", "")
    if value == "":
        return "''"
    if any(ch in value for ch in ' \t#\'"$\\'):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return value


def save_settings(settings: Settings) -> None:
    lines = [
        "# Local settings for the Test Plan Creator (gitignored - do not commit).",
        f"JIRA_URL={_quote_env_value(settings.jira_url.strip().rstrip('/'))}",
        f"JIRA_EMAIL={_quote_env_value(settings.jira_email.strip())}",
        f"JIRA_API_TOKEN={_quote_env_value(settings.jira_api_token.strip())}",
        f"JIRA_PROJECT_KEY={_quote_env_value(settings.jira_project_key.strip().upper())}",
        f"GROQ_API_TOKEN={_quote_env_value(settings.groq_api_token.strip())}",
        f"GROQ_MODEL={_quote_env_value(settings.groq_model.strip() or DEFAULT_GROQ_MODEL)}",
    ]
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(ENV_PATH, 0o600)
    except OSError:
        pass


def validate_jira_url(url: str) -> str:
    raw = (url or "").strip().rstrip("/")
    if not raw:
        raise ValueError("Jira URL is required, e.g. https://your-site.atlassian.net")
    parsed = urlparse(raw)
    if parsed.scheme not in ("https", "http") or not parsed.netloc:
        raise ValueError(
            "Jira URL must start with https:// (or http://) and include a host, e.g. https://your-site.atlassian.net"
        )
    if parsed.query or parsed.fragment:
        raise ValueError("Jira URL must not contain a query string or fragment.")
    path = parsed.path.rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def validate_jira_key(key: str) -> str:
    value = (key or "").strip().upper()
    if not JIRA_KEY_RE.match(value):
        raise ValueError("Invalid Jira ID. Expected something like PROJ-123.")
    return value


def extract_jira_keys(text: str) -> list[str]:
    text = text or ""
    matches = JIRA_KEY_IN_TEXT_RE.findall(text)
    if not matches:
        matches = JIRA_KEY_IN_TEXT_RE.findall(text.upper())
    found: list[str] = []
    for match in matches:
        key = match.upper()
        if key not in found:
            found.append(key)
    return found
