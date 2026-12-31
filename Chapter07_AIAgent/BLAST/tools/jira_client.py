"""Read-only Jira Cloud REST API client (GET only)."""
from __future__ import annotations

import base64
import time
from urllib.parse import quote

import requests

from .config import Settings

ISSUE_FIELDS = (
    "summary,description,issuetype,priority,status,labels,components,"
    "fixVersions,versions,assignee,reporter,created,updated,duedate,"
    "parent,subtasks,issuelinks,attachment,comment,environment"
)

TIMEOUT_SECONDS = 30
MAX_RETRIES = 3


class JiraError(Exception):
    """User-facing Jira error (never contains secrets)."""


def _auth_header(settings: Settings) -> dict:
    pair = f"{settings.jira_email}:{settings.jira_api_token}".encode("utf-8")
    return {
        "Authorization": "Basic " + base64.b64encode(pair).decode("ascii"),
        "Accept": "application/json",
    }


def _request(
    settings: Settings,
    path: str,
    params: dict | None = None,
    not_found_message: str | None = None,
) -> dict:
    base = settings.jira_url.rstrip("/")
    url = f"{base}{path}"
    headers = _auth_header(settings)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=TIMEOUT_SECONDS)
        except requests.RequestException as exc:
            if attempt < MAX_RETRIES:
                time.sleep(2 ** (attempt - 1))
                continue
            raise JiraError(
                f"Could not reach Jira at {base}. Check the URL in Settings and your internet connection."
            ) from exc

        if resp.status_code == 200:
            try:
                data = resp.json()
            except ValueError as exc:
                raise JiraError("Jira returned a response that was not valid JSON.") from exc
            if not isinstance(data, dict):
                raise JiraError("Jira returned an unexpected response.")
            return data
        if resp.status_code == 400:
            raise JiraError("Jira rejected the request (400). Check the Jira ID and the Jira URL.")
        if resp.status_code == 401:
            raise JiraError("Jira authentication failed (401). Check the email and API token in Settings.")
        if resp.status_code == 403:
            raise JiraError("Jira denied access (403). This account has no permission for that request.")
        if resp.status_code == 404:
            raise JiraError(
                not_found_message
                or "Jira issue not found (404). Check the ID, or the account may not have access to it."
            )
        if resp.status_code == 429:
            wait = 5.0
            retry_after = resp.headers.get("Retry-After")
            if retry_after:
                try:
                    wait = min(float(retry_after), 30.0)
                except ValueError:
                    pass
            if attempt < MAX_RETRIES:
                time.sleep(wait)
                continue
            raise JiraError("Jira rate limit reached (429). Wait a moment and try again.")
        if 500 <= resp.status_code < 600:
            if attempt < MAX_RETRIES:
                time.sleep(2 ** (attempt - 1))
                continue
            raise JiraError(f"Jira server error ({resp.status_code}). Try again shortly.")
        raise JiraError(f"Unexpected Jira response ({resp.status_code}).")

    raise JiraError("Jira request failed.")


def fetch_issue(key: str, settings: Settings) -> dict:
    return _request(settings, f"/rest/api/3/issue/{quote(key)}", params={"fields": ISSUE_FIELDS})


def test_connection(settings: Settings) -> dict:
    try:
        me = _request(
            settings,
            "/rest/api/3/myself",
            not_found_message="Could not find the Jira REST API at this URL. Check the Jira URL in Settings.",
        )
    except JiraError as exc:
        return {"ok": False, "message": str(exc)}
    display_name = me.get("displayName") or "unknown user"
    return {"ok": True, "message": f"Connected to Jira as {display_name}."}
