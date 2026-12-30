# AI-Powered JIRA Test Case Generator

A Python + Streamlit application that retrieves JIRA story details and uses the Groq LLM API to generate functional test cases (positive, negative, boundary, end-to-end), with export to CSV and Excel.

## Features

- Clean Streamlit UI with a natural-language request box (e.g. `Create test cases for JIRA ID-1234`).
- Settings sidebar for JIRA URL, JIRA email, JIRA API token, Groq API token, optional default project key, and Groq model.
- API tokens are entered as password fields and persisted to a local `.env` file (never hardcoded or logged).
- JIRA REST API v3 integration: fetches story summary, description, acceptance criteria (including custom fields), business rules/requirements, and comments.
- Graceful error handling for invalid IDs, authentication failures, connection/network issues, rate limits, and empty story details.
- Groq LLM integration producing structured JSON test cases, with duplicate removal and assumption/missing-info handling.
- Output shown as a table and expandable per-case detail sections.
- Copy all test cases, download as CSV, or download as Excel (`.xlsx`).

## Project Structure

```
LocalTestCaseGenerator/
├── app.py                  # Streamlit frontend
├── config.py               # Settings + secure .env management
├── jira_client.py          # JIRA REST API integration
├── groq_client.py          # Groq API integration
├── testcase_generator.py   # Prompt building + test case normalization
├── exporter.py             # CSV / Excel / text export
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   source .venv/bin/activate   # macOS / Linux
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. (Optional) Copy `.env.example` to `.env` and fill in values, or configure credentials in the app's Settings sidebar and click **Save Settings** (this writes them to `.env`).

## Run

```bash
streamlit run app.py
```

## Usage

1. Open the application in your browser.
2. In the **Settings** sidebar, enter your JIRA URL, JIRA email, JIRA API token, and Groq API token, then click **Save Settings**.
3. In the request box, enter something like `Create test cases for JIRA ID-1234` or `Create test cases for PROJ-1234`.
   - If you use `JIRA ID-1234` or a bare number, set a **Default Project Key** in Settings (e.g. `PROJ`) so the app can resolve `PROJ-1234`.
4. Click **Send**.
5. Review the generated test cases, copy them, or download them as CSV/Excel.

## Notes

- The default Groq model is `openai/gpt-oss-120b`; you can change it in Settings.
- Credentials are stored only in `.env` (excluded via `.gitignore`) and are not printed in logs or error messages.
