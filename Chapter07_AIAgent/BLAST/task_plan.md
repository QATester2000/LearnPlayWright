# Task Plan — Test Plan Creator from a Jira ID (with UI)

| Field | Value |
|---|---|
| **Protocol** | B.L.A.S.T. — Protocol 0: Initialization (`blast.md`) |
| **Folder** | `.commandcode/Chapter07_AIAgent/BLAST/` (everything stays inside this folder) |
| **Started** | 2026-12-31 14:28 |
| **Status** | ✅ Phases 0–5 built, tested (18/18), UI running locally at `http://localhost:8501` |
| **Rule** | ⛔ No scripts in `tools/` until the gate checklist in §3 is fully ticked (gates were cleared by owner before the build) |

---

## 1. Objective

Build a **Test Plan Creator from a Jira ID** with a **simple local web UI**.

### What the user gets
1. **Create Test Plan page** — user types a prompt such as *“Fetch ABC-123 and create a test plan”*.
   The app automatically detects the Jira ID, fetches the issue from Jira, asks **Groq (`openai/gpt-oss-120b`)** to generate the test plan, validates it, shows it in the UI, and saves Markdown + JSON files.
2. **Settings page** — user enters Jira URL, Jira email, Jira API token, Groq API key and model; can **Test Jira connection** and **Test Groq connection**; saves to the local `.env`.

End-to-end flow:

```
Prompt ("Fetch ABC-123 and create a test plan")
   → detect Jira ID (regex)
   → FETCH from Jira (read-only, GET only)
   → NORMALIZE to clean JSON (ADF → Markdown)
   → GENERATE test plan with Groq (agent layer)
   → VALIDATE against schema
   → RENDER Markdown + SAVE to output/<JIRA-KEY>/
   → show in UI (+ download button)
```

**Success =** a prompt with a Jira ID produces a complete, traceable test plan where every statement is backed by data in the issue (nothing invented).

---

## 2. Scope

### In scope (v1)
- Simple **Streamlit web UI**: Create Test Plan page + Settings page.
- Settings: Jira (URL, email, API token, optional project key) + Groq (API key, model), save to `.env`, live connection tests for both.
- Fetch a single Jira issue over REST API (read-only, GET only).
- Convert Jira's rich-text `description` (ADF) into readable Markdown.
- Produce a Test Plan with these sections:
  1. **Objective**
  2. **Scope** (in-scope / out-of-scope)
  3. **What we are going to test** (test areas + test cases)
  4. **Risks** (likelihood, impact, mitigation)
  5. **Schedule** (dates / milestones — only if data exists)
  6. **Template / traceability + assumptions + open questions**
- Save outputs locally under `output/<JIRA-KEY>/`.
- Validate every JSON artifact against a fixed schema.

### Out of scope (v1)
- Creating/updating/deleting anything in Jira (read-only forever — see `llm.md` invariants).
- Executing the tests — we only **create** the plan.
- Cloud hosting / multi-user accounts.

---

## 3. Protocol 0 Gate Checklist

### 3.1 Memory files created
- [x] `task_plan.md` — this file: phases, goals, checklists
- [x] `findings.md` — research, discoveries, constraints, exact Jira requests
- [x] `progress.md` — what was done / errors / results log
- [x] `llm.md` — Project Constitution: schemas, rules, architecture

### 3.2 Mandatory gates from `blast.md` (must ALL be true before writing `tools/`)
- [x] Discovery Questions are answered (D1/D2 answered; rest resolved with owner-approved defaults — see §4)
- [x] Data Schema is finalized in `llm.md` (+ `schemas/*.schema.json`)
- [x] `task_plan.md` Blueprint is approved (owner: “let's do Phase 1 Phase 2 Phase 3 … in one go”)

> Note: `blast.md` calls the schema file `gemini.md`; per project owner instruction we use **`llm.md`** as that file.

---

## 4. Discovery Questions (resolved)

Full detail and options in `findings.md` §7. Summary:

| # | Question | Resolution |
|---|---|---|
| D1 | Jira Cloud or Server/Data Center? Base URL? | ✅ Jira Cloud (`/rest/api/3`); site URL entered in Settings (`.env`) |
| D2 | Auth method and where credentials live | ✅ Email + API token (Basic auth); stored in local `.env` via Settings page |
| D3 | Where does the finished Test Plan go? | ✅ Shown in UI (download button) + saved to `output/<KEY>/test_plan.md` & `.json` |
| D4 | Context depth | ✅ Issue + subtasks + linked issues + comments (all normalized fields) |
| D5 | Tooling | ✅ Python 3.15 + Streamlit + requests + jsonschema (`.venv`) |
| D6 | Who writes the plan text? | ✅ Groq LLM (`openai/gpt-oss-120b`) with deterministic post-processing + schema validation |
| D7 | Where are acceptance criteria stored? | ✅ Extracted from description “Acceptance Criteria” heading (v1) |

---

## 5. Phases

### Phase 0 — Initialization (Protocol 0) ✅
- [x] Read `blast.md` and extract Protocol 0 requirements
- [x] Research Jira REST API and record exact requests in `findings.md`
- [x] Draft data schemas + rules in `llm.md`
- [x] Create `task_plan.md`, `findings.md`, `progress.md`, `llm.md`
- [x] Store owner config in `BLAST/.env` (gitignored) + `BLAST/.gitignore`
- [x] Verify Jira credentials live and record results in `findings.md` §5.2
- [x] Confirm Groq provider + model (`openai/gpt-oss-120b`) in `findings.md` §5.3
- [x] Owner removed sensitive values from docs + `.env` (AD-011); `.env.example` kept

### Phase 1 — Blueprint (design locked) ✅
- [x] Confirm Jira platform + auth (Cloud, API token Basic auth)
- [x] Finalize `jira_issue` schema → `schemas/jira_issue.schema.json`
- [x] Finalize `test_plan` schema → `schemas/test_plan.schema.json`
- [x] Finalize output Markdown template (6 sections + assumptions + open questions)
- [x] Lock file layout (§6), UI pages and command interface
- [x] Add schemas to `schemas/`

### Phase 2 — Link (connect to Jira safely) ✅
- [x] `.env.example` + `.gitignore` (`.env`, `.env.*`, `output/`, `.venv/`)
- [x] `tools/config.py` — settings load/save (`.env`), URL/key validation, prompt → Jira ID extraction
- [x] `tools/jira_client.py` — `GET /rest/api/3/issue/{key}` (read-only), `/myself` connection test
- [x] Errors: 400 / 401 / 403 / 404 / 429 (Retry-After) / 5xx (backoff), friendly messages, no secrets in errors
- [x] `tools/adf.py` — ADF → Markdown converter (headings, lists, code, tables, marks, mentions, cards)

### Phase 3 — Architect (normalize + generate) ✅
- [x] `tools/normalize_issue.py` — raw Jira → clean `jira_issue.json` (ADF→Markdown, AC extraction)
- [x] `prompts/test_plan_prompt.md` — agent prompt with security rule (issue = untrusted data), rules, JSON shape
- [x] `tools/groq_client.py` — Groq chat (JSON mode, temperature 0) + `/models` connection test
- [x] `tools/test_plan_generator.py` — Groq generation → deterministic post-processing → schema validation → 1 repair retry
- [x] `tools/validation.py` — JSON Schema (Draft 2020-12) validation for both artifacts
- [x] Enforce traceability (`source` on every area/case/risk); unknowns → `open_questions`

### Phase 4 — Stylize (readable output) ✅
- [x] `tools/render_markdown.py` — `test_plan.json` → `test_plan.md`
- [x] All 6 sections always present; empty sections say "Not specified in Jira issue"
- [x] Traceability sources + assumptions + open questions sections
- [x] Clean layout (headings, tables, stable ordering)

### Phase 5 — Trigger (UI + CLI pipeline) ✅
- [x] `tools/pipeline.py` — fetch → normalize → validate → generate → validate → render → save
- [x] `tools/create_test_plan.py` — CLI entry point (`<JIRA-ID>` or prompt)
- [x] `app.py` — **Streamlit UI**: “Create Test Plan” tab (prompt → auto-detect ID → result + download) and “Settings” tab (Jira + Groq config, Save, Test Jira connection, Test Groq connection)
- [x] `tests/test_pipeline.py` — 18 offline tests (mocked Jira + Groq): all pass
- [x] `requirements.txt` — streamlit, requests, jsonschema

### Phase 6 — Run locally & verify ✅ (2026-12-31 15:07)
- [x] `.venv` created, dependencies installed (streamlit 1.69, requests, jsonschema)
- [x] `python -m unittest discover -s tests` → **18 tests OK**
- [x] Streamlit app started: `http://localhost:8501` (health `/_stcore/health` → 200 ok)
- [x] AppTest render check: no exceptions; tabs `Create Test Plan` / `Settings`; buttons present
- [x] AppTest prompt check: “Fetch ABC-123 and create a test plan” → “Detected Jira ID: ABC-123”
- [x] Live end-to-end verified: owner saved settings via Settings page → both connection tests pass → real Jira fetch + Groq generation succeeded (3 areas, 6 cases, 1 risk) → `output/<KEY>/test_plan.md` written

---

## 6. Actual File Layout (all inside `.commandcode/Chapter07_AIAgent/BLAST/`)

```
BLAST/
├── blast.md                 # protocol (read-only)
├── task_plan.md             # this file
├── findings.md              # research + exact Jira requests + constraints
├── progress.md              # running log (what was done / errors / results)
├── llm.md                   # Project Constitution (schemas, rules, invariants)
├── .env.example             # config template (placeholders only)
├── .env                     # local secrets from Settings page — NEVER committed (gitignored)
├── .gitignore
├── requirements.txt
├── app.py                   # Streamlit UI (Create Test Plan + Settings)
├── schemas/
│   ├── jira_issue.schema.json
│   └── test_plan.schema.json
├── prompts/
│   └── test_plan_prompt.md
├── tools/
│   ├── config.py            # settings/.env, validation, Jira ID extraction
│   ├── adf.py               # ADF → Markdown
│   ├── jira_client.py       # read-only Jira REST client
│   ├── groq_client.py       # Groq chat + connection test
│   ├── normalize_issue.py   # raw → normalized jira_issue
│   ├── validation.py        # JSON Schema validation
│   ├── test_plan_generator.py # Groq generation + post-processing
│   ├── render_markdown.py   # test_plan → Markdown
│   ├── pipeline.py          # orchestrator
│   └── create_test_plan.py  # CLI entry point
├── tests/
│   └── test_pipeline.py     # 18 offline tests (mocked Jira + Groq)
└── output/<JIRA-KEY>/       # issue_raw.json, jira_issue.json, test_plan.json, test_plan.md
```

---

## 7. Definition of Done

1. `tools/create_test_plan.py <JIRA-KEY>` and the UI prompt page run end-to-end.
2. `output/<KEY>/test_plan.md` contains all 6 Test Plan sections (Objective, Scope, What to test, Risk, Schedule, Template/traceability).
3. `jira_issue.json` and `test_plan.json` both pass schema validation.
4. No fabricated facts — every test item traces to a Jira field; unknowns listed as open questions.
5. Errors are clean and human-readable (bad key, bad token, missing description, network down).
6. Secrets only in local `.env`; `.env` never committed; saved tokens never shown back in UI; tokens never printed in logs.
7. Re-running the same Jira ID produces deterministic output (only timestamps differ).
8. `progress.md` has a complete, timestamped record of the work.

**Current state:** items 1–8 implemented and verified — 18/18 offline tests, UI smoke checks, live Jira + Groq end-to-end run. App running locally at `http://localhost:8501`.

---

## 8. Risks & Mitigations (project level)

| Risk | Mitigation |
|---|---|
| Jira Cloud v3 `description` is ADF JSON, not plain text | `tools/adf.py` converter with tests (`findings.md` §4.6) |
| Legacy search endpoint `/rest/api/3/search` was removed | Core flow uses Get Issue; JQL documented as `/rest/api/3/search/jql` with `nextPageToken` |
| Token leakage | Settings saved to gitignored `.env`; saved tokens never echoed in UI; errors never include secrets |
| LLM invents requirements | Prompt rule “no invention” + `source` traceability + schema validation + retry |
| Prompt injection from Jira content | System prompt marks issue content as untrusted data; generator reads only normalized JSON |
| Wrong Jira platform assumed | API v3 Cloud assumed (D1); base URL configurable via Settings |
