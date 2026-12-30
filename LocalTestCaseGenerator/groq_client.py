"""Groq LLM API integration."""

from __future__ import annotations

import json
import re
from typing import Any

import requests

from config import Settings

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
REQUEST_TIMEOUT = 120


class GroqError(Exception):
    """User-facing Groq integration error."""


class GroqClient:
    def __init__(self, settings: Settings):
        self.token = settings.groq_api_token.strip()
        self.model = settings.groq_model.strip() or "openai/gpt-oss-120b"

    def chat_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        if not self.token:
            raise GroqError("Groq API token is not configured. Please add it in Settings.")

        payload = {
            "model": self.model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            response = requests.post(
                GROQ_CHAT_URL,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.exceptions.Timeout as exc:
            raise GroqError("The Groq request timed out. Please try again.") from exc
        except requests.exceptions.ConnectionError as exc:
            raise GroqError(
                "Could not connect to Groq. Please check your network connectivity and try again."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise GroqError("An unexpected error occurred while contacting Groq.") from exc

        if response.status_code == 401:
            raise GroqError("Groq authentication failed. Please verify your Groq API token in Settings.")
        if response.status_code == 404:
            detail = _extract_error_message(response)
            raise GroqError(
                f"The configured Groq model '{self.model}' is unavailable or not found"
                + (f": {detail}" if detail else ".")
                + " Please set a valid model in Settings (e.g. openai/gpt-oss-120b)."
            )
        if response.status_code == 429:
            raise GroqError("Groq rate limit reached. Please wait a moment and try again.")
        if response.status_code >= 500:
            raise GroqError("Groq is currently unavailable. Please try again later.")
        if not response.ok:
            detail = _extract_error_message(response)
            raise GroqError(
                f"Groq returned an unexpected response (HTTP {response.status_code})"
                + (f": {detail}" if detail else ".")
            )

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise GroqError("Groq returned an unexpected response format.") from exc

        return _parse_json_content(content)


def _extract_error_message(response: requests.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        return ""
    if not isinstance(data, dict):
        return ""
    error = data.get("error")
    if isinstance(error, dict):
        message = error.get("message") or error.get("status") or ""
    elif isinstance(error, str):
        message = error
    else:
        message = data.get("message") or data.get("detail") or ""
    return str(message).strip()[:300]


def _parse_json_content(content: str) -> dict[str, Any]:
    if isinstance(content, dict):
        return content
    text = str(content).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass
    raise GroqError("Groq returned a response that could not be parsed into test cases.")
