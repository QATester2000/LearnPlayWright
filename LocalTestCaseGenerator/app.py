"""Streamlit frontend for the AI-Powered JIRA Test Case Generator."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config import DEFAULT_JIRA_URL, DEFAULT_GROQ_MODEL, Settings, load_settings, save_settings
from exporter import COLUMNS, to_copy_text, to_csv_bytes, to_excel_bytes
from groq_client import GroqClient, GroqError
from jira_client import JiraClient, JiraError, extract_jira_key
from testcase_generator import generate_test_cases

st.set_page_config(page_title="AI-Powered JIRA Test Case Generator", page_icon="🧪", layout="wide")

if "settings" not in st.session_state:
    st.session_state["settings"] = load_settings()
if "test_cases" not in st.session_state:
    st.session_state["test_cases"] = []
if "story_meta" not in st.session_state:
    st.session_state["story_meta"] = None


def render_settings(settings: Settings) -> Settings:
    with st.sidebar:
        st.header("⚙️ Settings")
        with st.form("settings_form"):
            jira_url = st.text_input("JIRA URL", value=settings.jira_url or DEFAULT_JIRA_URL)
            jira_email = st.text_input("JIRA Email ID", value=settings.jira_email)
            jira_api_token = st.text_input(
                "JIRA API Token", value=settings.jira_api_token, type="password"
            )
            groq_api_token = st.text_input(
                "Groq API Token", value=settings.groq_api_token, type="password"
            )
            jira_project_key = st.text_input(
                "Default Project Key (optional)",
                value=settings.jira_project_key,
                help="Used when a request contains only a numeric ID such as 'JIRA ID-1234'.",
            )
            groq_model = st.text_input("Groq Model", value=settings.groq_model or DEFAULT_GROQ_MODEL)
            submitted = st.form_submit_button("Save Settings", use_container_width=True)

        if submitted:
            updated = Settings(
                jira_url=jira_url.strip().rstrip("/"),
                jira_email=jira_email.strip(),
                jira_api_token=jira_api_token.strip(),
                groq_api_token=groq_api_token.strip(),
                jira_project_key=jira_project_key.strip().upper(),
                groq_model=groq_model.strip() or DEFAULT_GROQ_MODEL,
            )
            if not updated.jira_url:
                st.error("JIRA URL is required.")
            else:
                save_settings(updated)
                st.session_state["settings"] = updated
                st.success("Settings saved securely to .env.")

        st.divider()
        st.caption(
            "Credentials are stored as environment variables in a local .env file and are never "
            "logged or displayed. API tokens are shown as password fields."
        )
    return st.session_state["settings"]


def render_results(test_cases: list[dict[str, str]], story_meta: dict | None) -> None:
    if not test_cases:
        return

    if story_meta:
        st.info(
            f"Story: **{story_meta.get('issue_key', '')} — {story_meta.get('title', '')}**  \n"
            f"Generated **{len(test_cases)}** test cases."
        )

    st.subheader("Generated Test Cases")
    df = pd.DataFrame(test_cases, columns=COLUMNS)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Downloads")
    col_csv, col_xlsx = st.columns(2)
    with col_csv:
        st.download_button(
            "⬇️ Download CSV",
            data=to_csv_bytes(test_cases),
            file_name="test_cases.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_xlsx:
        st.download_button(
            "⬇️ Download Excel",
            data=to_excel_bytes(test_cases),
            file_name="test_cases.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.subheader("Copy Test Cases")
    st.caption("Use the copy icon in the top-right corner of the box to copy all test cases.")
    st.code(to_copy_text(test_cases), language="text")

    st.subheader("Test Case Details")
    for case in test_cases:
        title = f"{case.get('Test Case ID', '')} — {case.get('Test Scenario', '')} [{case.get('Test Type', '')}]"
        with st.expander(title):
            for key in COLUMNS:
                st.markdown(f"**{key}:** {case.get(key, '')}")


def main() -> None:
    settings = render_settings(st.session_state["settings"])

    st.title("AI-Powered JIRA Test Case Generator")
    st.caption(
        "Enter a request such as 'Create test cases for JIRA ID-1234' and click Send. "
        "Configure JIRA and Groq credentials in the Settings sidebar first."
    )

    user_input = st.text_area(
        "Your request",
        placeholder="Create test cases for JIRA ID-1234",
        height=100,
        key="user_input",
    )

    if st.button("Send", type="primary"):
        query = (user_input or "").strip()
        if not query:
            st.warning("Please enter a request before clicking Send.")
        elif not settings.is_jira_configured():
            st.error("JIRA is not configured. Please provide the JIRA URL, email, and API token in Settings.")
        elif not settings.is_groq_configured():
            st.error("Groq is not configured. Please provide the Groq API token in Settings.")
        else:
            try:
                with st.spinner("Processing your request..."):
                    issue_key = extract_jira_key(query, settings.jira_project_key)
                    jira_client = JiraClient(settings)
                    story = jira_client.get_story(issue_key)

                with st.spinner(f"Generating test cases for {story.issue_key} with Groq..."):
                    groq_client = GroqClient(settings)
                    cases = generate_test_cases(groq_client, story)

                st.session_state["test_cases"] = cases
                st.session_state["story_meta"] = {"issue_key": story.issue_key, "title": story.title}
                st.success(f"Generated {len(cases)} test cases for {story.issue_key}.")
            except JiraError as exc:
                st.session_state["test_cases"] = []
                st.session_state["story_meta"] = None
                st.error(str(exc))
            except GroqError as exc:
                st.session_state["test_cases"] = []
                st.session_state["story_meta"] = None
                st.error(str(exc))
            except Exception:
                st.session_state["test_cases"] = []
                st.session_state["story_meta"] = None
                st.error("An unexpected error occurred while generating test cases. Please try again.")

    render_results(st.session_state["test_cases"], st.session_state["story_meta"])


if __name__ == "__main__":
    main()
