"""Groq (OpenAI-compatible) chat client used by the planning step."""
from __future__ import annotations

import json

import requests

from .config import Settings

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
TIMEOUT_SECONDS = 120


class GroqError(Exception):
    """User-facing Groq error (never contains secrets)."""


def _headers(settings: Settings) -> dict:
    return {
        "Authorization": f"Bearer {settings.groq_api_token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def _explain(status: int) -> str:
    if status == 401:
        return "Groq authentication failed (401). Check the Groq API key in Settings."
    if status == 403:
        return "Groq denied access (403). Check that the API key is active."
    if status == 404:
        return "Groq model not found (404). Check the Groq model name, e.g. openai/gpt-oss-120b."
    if status == 429:
        return "Groq rate limit reached (429). Wait a moment and try again."
    if 500 <= status < 600:
        return f"Groq server error ({status}). Try again shortly."
    return f"Groq returned an unexpected response ({status})."


def chat_json(settings: Settings, system_prompt: str, user_prompt: str) -> dict:
    body = {
        "model": settings.groq_model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    try:
        resp = requests.post(
            f"{GROQ_BASE_URL}/chat/completions",
            headers=_headers(settings),
            json=body,
            timeout=TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise GroqError("Could not reach Groq. Check your internet connection and try again.") from exc

    if resp.status_code != 200:
        raise GroqError(_explain(resp.status_code))

    try:
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        parsed = json.loads(content)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise GroqError("Groq returned a response that was not valid JSON.") from exc

    if not isinstance(parsed, dict):
        raise GroqError("Groq returned JSON that was not an object.")
    return parsed


def test_connection(settings: Settings) -> dict:
    try:
        resp = requests.get(f"{GROQ_BASE_URL}/models", headers=_headers(settings), timeout=30)
    except requests.RequestException:
        return {"ok": False, "message": "Could not reach Groq. Check your internet connection."}

    if resp.status_code != 200:
        return {"ok": False, "message": _explain(resp.status_code)}

    try:
        models = [m.get("id") for m in resp.json().get("data", []) if isinstance(m, dict)]
    except (ValueError, AttributeError):
        models = []

    if models and settings.groq_model not in models:
        return {
            "ok": False,
            "message": (
                f"Connected to Groq, but the model '{settings.groq_model}' is not in the available models list. "
                "Check the Groq model name in Settings."
            ),
        }
    return {"ok": True, "message": f"Connected to Groq. Model '{settings.groq_model}' is available."}
