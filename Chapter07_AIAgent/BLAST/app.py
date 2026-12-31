"""Test Plan Creator — simple Streamlit UI (Create Test Plan + Settings)."""
from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from tools import groq_client, jira_client  # noqa: E402
from tools.config import (  # noqa: E402
    DEFAULT_GROQ_MODEL,
    Settings,
    extract_jira_keys,
    load_settings,
    save_settings,
    validate_jira_url,
)
from tools.pipeline import PipelineError, create_test_plan  # noqa: E402

st.set_page_config(page_title="Test Plan Creator", page_icon="📝", layout="wide")


def _build_settings(jira_url, jira_email, jira_token, project_key, groq_token, groq_model) -> Settings:
    return Settings(
        jira_url=(jira_url or "").strip().rstrip("/"),
        jira_email=(jira_email or "").strip(),
        jira_api_token=(jira_token or "").strip(),
        jira_project_key=(project_key or "").strip().upper(),
        groq_api_token=(groq_token or "").strip(),
        groq_model=(groq_model or "").strip() or DEFAULT_GROQ_MODEL,
    )


def render_create_tab() -> None:
    settings = load_settings()
    st.subheader("Create a Test Plan from a Jira ID")
    st.caption("Type a prompt like: “Fetch ABC-123 and create a test plan”. The Jira ID is detected automatically.")

    missing = []
    if not settings.jira_configured:
        missing.append("Jira (URL, email, API token)")
    if not settings.groq_configured:
        missing.append("Groq API key")
    if missing:
        st.warning("Missing configuration: " + ", ".join(missing) + ". Open the **Settings** tab and save them first.")

    prompt = st.text_area(
        "Your prompt",
        placeholder="e.g. Fetch ABC-123 and create a test plan",
        height=100,
        key="prompt_input",
    )

    keys = extract_jira_keys(prompt)
    selected_key = None
    if len(keys) == 1:
        selected_key = keys[0]
        st.info(f"Detected Jira ID: **{selected_key}**")
    elif len(keys) > 1:
        selected_key = st.selectbox("Detected multiple Jira IDs — pick one", keys)
    elif prompt.strip():
        st.warning("No Jira ID found in the prompt. Example: ABC-123")

    if st.button("Generate Test Plan", type="primary", disabled=not selected_key):
        if not (settings.jira_configured and settings.groq_configured):
            st.error("Please complete the Jira and Groq settings first (Settings tab).")
        else:
            with st.spinner(f"Fetching {selected_key} from Jira and generating the test plan with Groq…"):
                try:
                    st.session_state["last_result"] = create_test_plan(selected_key, settings)
                    st.session_state["last_error"] = None
                except PipelineError as exc:
                    st.session_state["last_error"] = str(exc)
                    st.session_state["last_result"] = None

    if st.session_state.get("last_error"):
        st.error(st.session_state["last_error"])

    result = st.session_state.get("last_result")
    if result:
        st.success(f"Test plan created for {result['key']} — saved in `{result['output_dir']}`")
        st.markdown("---")
        st.markdown(result["markdown"])
        st.download_button(
            "Download test_plan.md",
            data=result["markdown"].encode("utf-8"),
            file_name=f"{result['key']}_test_plan.md",
            mime="text/markdown",
        )
        with st.expander("Saved files"):
            for path in result["files"].values():
                st.code(path, language=None)
        with st.expander("Test plan JSON"):
            st.json(result["plan"])


def render_settings_tab() -> None:
    st.subheader("Settings")
    st.caption(
        "Saved locally to the `.env` file in this folder (gitignored). "
        "Saved tokens are never shown back — leave a token field empty to keep the existing value."
    )
    settings = load_settings()

    st.markdown("**Jira**")
    jira_url = st.text_input(
        "Jira URL",
        value=settings.jira_url,
        placeholder="https://your-site.atlassian.net",
        key="f_jira_url",
    )
    jira_email = st.text_input(
        "Jira email",
        value=settings.jira_email,
        placeholder="you@example.com",
        key="f_jira_email",
    )
    jira_token = st.text_input(
        "Jira API token",
        value="",
        type="password",
        placeholder="Saved token kept if left empty",
        key="f_jira_token",
    )
    jira_project_key = st.text_input(
        "Jira project key (optional)",
        value=settings.jira_project_key,
        placeholder="e.g. ABC",
        key="f_jira_project_key",
    )

    st.divider()
    st.markdown("**Groq**")
    groq_token = st.text_input(
        "Groq API key",
        value="",
        type="password",
        placeholder="Saved key kept if left empty",
        key="f_groq_token",
    )
    groq_model = st.text_input(
        "Groq model",
        value=settings.groq_model or DEFAULT_GROQ_MODEL,
        key="f_groq_model",
    )

    candidate = _build_settings(
        jira_url,
        jira_email,
        jira_token or settings.jira_api_token,
        jira_project_key,
        groq_token or settings.groq_api_token,
        groq_model,
    )

    st.divider()
    col_save, col_jira, col_groq = st.columns(3)

    with col_save:
        if st.button("Save settings", type="primary"):
            save_candidate = candidate
            if save_candidate.jira_url:
                try:
                    save_candidate = replace(save_candidate, jira_url=validate_jira_url(save_candidate.jira_url))
                except ValueError as exc:
                    st.error(str(exc))
                    save_candidate = None
            if save_candidate is not None:
                save_settings(save_candidate)
                st.success("Settings saved to the local .env file.")

    with col_jira:
        if st.button("Test Jira connection"):
            if not candidate.jira_configured:
                st.error("Enter the Jira URL, email and API token first.")
            else:
                try:
                    check_settings = replace(candidate, jira_url=validate_jira_url(candidate.jira_url))
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    with st.spinner("Testing Jira connection…"):
                        outcome = jira_client.test_connection(check_settings)
                    if outcome["ok"]:
                        st.success(outcome["message"])
                    else:
                        st.error(outcome["message"])

    with col_groq:
        if st.button("Test Groq connection"):
            if not candidate.groq_configured:
                st.error("Enter the Groq API key first.")
            else:
                with st.spinner("Testing Groq connection…"):
                    outcome = groq_client.test_connection(candidate)
                if outcome["ok"]:
                    st.success(outcome["message"])
                else:
                    st.error(outcome["message"])


def main() -> None:
    st.title("Test Plan Creator")
    st.caption("Jira ID → Jira issue → Groq test plan → Markdown")
    tab_create, tab_settings = st.tabs(["Create Test Plan", "Settings"])
    with tab_create:
        render_create_tab()
    with tab_settings:
        render_settings_tab()


main()
