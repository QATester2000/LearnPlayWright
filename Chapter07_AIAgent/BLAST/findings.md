# Findings — Test Plan Creator from a Jira ID

> Research, discoveries, exact requests, and constraints gathered during Protocol 0.
> Date: 2026-12-31 · Scope: only `.commandcode/Chapter07_AIAgent/BLAST/` + `blast.md`

---

## 1. Source Material Reviewed

### `blast.md` — B.L.A.S.T. Master System Prompt
- **Identity:** System Pilot — build deterministic, self-healing automation.
- **Method:** B.L.A.S.T. (Blueprint, Link, Architect, Stylize, Trigger) + A.N.T. 3-layer architecture.
- **Priority:** reliability over speed; **never guess business logic**.
- **Protocol 0 (mandatory, before any code/tools):**
  1. Initialize memory files: `task_plan.md`, `findings.md`, `progress.md`, and the constitution file (`llm.md` — `blast.md` calls it `gemini.md`, we use `llm.md` per owner instruction).
  2. **Halt execution** — no scripts in `tools/` until:
     - Discovery Questions are answered
     - Data Schema is defined
     - `task_plan.md` Blueprint is approved

### Owner instructions (this session)
- Use **only** `.commandcode/Chapter07_AIAgent/` folder.
- Follow `blast.md` **Protocol 0** first.
- Objective: **test plan creator from a Jira ID**.
- Ignore `Fullform.md`, `TestPlan.md`, `Ways.md` (not inputs for this work).

---

## 2. Key Discoveries (thinking so far)

1. **The project is a pipeline, not a single script.** Input (Jira key) → fetch → normalize → generate → validate → render → save. Each step should be a small, testable tool (`tools/` layer) so one failure point is easy to diagnose and fix.
2. **Jira data is messy; normalization is essential.** A raw Jira response nests everything under `fields`, mixes plain strings with rich objects (ADF), and uses custom field IDs (`customfield_12345`) for things like acceptance criteria. The generator must never read raw Jira JSON directly — it reads our clean `jira_issue.json`.
3. **Jira Cloud REST API v3 uses ADF (Atlassian Document Format)** for `description` and comment bodies — a JSON tree, not text. We need a small ADF → Markdown converter. (Jira Server/DC v2 returns plain strings, so the converter should be no-op on strings.)
4. **The old search endpoint is gone.** Atlassian removed `/rest/api/3/search` (fully removed May 1, 2025). Any JQL search must use `/rest/api/3/search/jql` with `nextPageToken` pagination. For our core flow we only need **Get Issue** by key, but document search anyway for future use (subtasks/linked filtering, listing issues by project).
5. **Read-only is the safest contract.** We only ever GET from Jira. No POST/PUT/DELETE against Jira means no risk of corrupting real tickets.
6. **A test plan needs a fixed schema.** Chosen sections: Objective, Scope, What we are going to test, Risk, Schedule, Template/traceability — always present, even if empty ("Not specified in Jira issue").
7. **Traceability is the differentiator.** If the planner is LLM-assisted, the biggest failure mode is invented requirements. Rule: every test area / test case must reference the Jira field it came from; unknowns go to `open_questions`.
8. **Secrets discipline.** Credentials live in `.env` (gitignored), never in code, never in logs. Tokens must be redacted in any error output.
9. **Determinism.** Same issue data → same test plan (only `generated_at` differs). Stable IDs (`TA-01`, `TC-01`, `R-01`), stable ordering.

---

## 3. What "Test Plan Creator from a Jira ID" Means (interpretation)

| Aspect | Decision (draft) |
|---|---|
| Input | Single Jira issue key, e.g. `PROJ-123` (validated with regex `^[A-Z][A-Z0-9_]+-\d+$`) |
| Fetch | Jira REST `GET /rest/api/3/issue/{key}` with selected `fields` |
| Enrich (optional) | Subtasks + linked issue summaries (already inside issue response or via search/jql) |
| Output | `output/<KEY>/test_plan.md` (human) + `test_plan.json` (machine) + intermediate `issue_raw.json`, `jira_issue.json` |
| Generation | Deterministic mapping from issue fields → plan sections; LLM step (if enabled) must follow `llm.md` rules and output the schema |
| CLI | `python tools/create_test_plan.py PROJ-123` |

---

## 4. Jira REST API Research (verified 2025/2026)

### 4.1 Platform + API version

| Platform | Base URL | Version | Notes |
|---|---|---|---|
| Jira Cloud | `https://<site>.atlassian.net` | `/rest/api/3/...` | Auth = email + API token (Basic). `description`/`comment.body` are **ADF JSON** in v3. |
| Jira Server / Data Center | `https://jira.<company>.com` | `/rest/api/2/...` | Auth = PAT (Bearer) on 8.14+, or username:password (Basic). `description` is a plain string. |

> Assumption (D1): **Jira Cloud v3** by default; base URL, auth type and API version stay configurable via `.env`.

### 4.2 Authentication

**Cloud — API token (recommended):**
1. Create token at `https://id.atlassian.com/manage-profile/security/api-tokens`.
2. Use **Basic auth**: `Authorization: Basic base64(email:api_token)`.
   - `curl --user "email@example.com:<token>"` does the base64 automatically.
3. Token acts as the user — it sees exactly what that user can see.

**Server/DC — Personal Access Token (8.14+):**
- Header: `Authorization: Bearer <PAT>`.

**Never commit tokens.** Store in `.env`, add `.env` to `.gitignore`.

### 4.3 Request 1 — Get one issue by key (THE core request)

**Jira Cloud (v3):**
```bash
curl --request GET \
  --url "https://<site>.atlassian.net/rest/api/3/issue/PROJ-123?fields=summary,description,issuetype,priority,status,labels,components,fixVersions,versions,assignee,reporter,created,updated,duedate,parent,subtasks,issuelinks,attachment,comment,environment" \
  --user "email@example.com:<API_TOKEN>" \
  --header "Accept: application/json"
```

- Endpoint: `GET /rest/api/3/issue/{issueIdOrKey}`
- Useful query params:
  - `fields=...` — only return what we need (smaller, faster, cleaner). If omitted, returns all fields including custom fields.
  - `expand=renderedFields` — adds HTML-rendered versions of rich fields (alternative to parsing ADF).
  - `expand=changelog` — full change history (needed only if we want timeline data).
- Equivalent explicit auth header (what our code will send):
  ```bash
  # base64 of "email:token"
  AUTH=$(printf '%s' 'email@example.com:<API_TOKEN>' | base64 -w0)
  curl --request GET \
    --url "https://<site>.atlassian.net/rest/api/3/issue/PROJ-123" \
    --header "Authorization: Basic $AUTH" \
    --header "Accept: application/json"
  ```

**Windows PowerShell equivalent** (our environment is Windows):
```powershell
$pair = "email@example.com:<API_TOKEN>"
$b64  = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($pair))
Invoke-RestMethod `
  -Uri "https://<site>.atlassian.net/rest/api/3/issue/PROJ-123" `
  -Headers @{ Authorization = "Basic $b64"; Accept = "application/json" } |
  ConvertTo-Json -Depth 20
```

**Jira Server / DC (v2):**
```bash
curl --request GET \
  --url "https://jira.company.com/rest/api/2/issue/PROJ-123" \
  --header "Authorization: Bearer <PAT>" \
  --header "Accept: application/json"
```

**Python (what `tools/jira_fetch.py` will use):**
```python
import os, requests

base = os.environ["JIRA_BASE_URL"].rstrip("/")
r = requests.get(
    f"{base}/rest/api/3/issue/{key}",
    params={"fields": ",".join(FIELDS)},
    auth=(os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"]),
    headers={"Accept": "application/json"},
    timeout=30,
)
r.raise_for_status()
issue = r.json()
```

### 4.4 Request 2 — JQL search (optional, for lists/related issues)

> Legacy `/rest/api/3/search` is **removed** (May 1, 2025). Use `/rest/api/3/search/jql`.

**GET (small JQL, must be URL-encoded):**
```bash
curl --request GET \
  --url 'https://<site>.atlassian.net/rest/api/3/search/jql?jql=project%3DPROJ%20AND%20key%3DPROJ-123&fields=key,summary,status,priority,issuetype&maxResults=50' \
  --user "email@example.com:<API_TOKEN>" \
  --header "Accept: application/json"
```

**POST (long JQL, no URL-encoding needed):**
```bash
curl --request POST \
  --url 'https://<site>.atlassian.net/rest/api/3/search/jql' \
  --user "email@example.com:<API_TOKEN>" \
  --header "Accept: application/json" \
  --header "Content-Type: application/json" \
  --data '{
    "jql": "project = PROJ AND issuetype = Story ORDER BY created DESC",
    "fields": ["summary", "status", "priority", "issuetype"],
    "maxResults": 50
  }'
```

- Pagination is **token-based**: response returns `nextPageToken`; send it back as `nextPageToken` param to get the next page (there is no `startAt` anymore).
- Response shape: `{ "issues": [ ... ], "nextPageToken": "..." }`.

### 4.5 Request 3 — Field metadata (to find custom field IDs like Acceptance Criteria)

```bash
curl --request GET \
  --url "https://<site>.atlassian.net/rest/api/3/field" \
  --user "email@example.com:<API_TOKEN>" \
  --header "Accept: application/json"
```

- Returns a list of `{ "id": "customfield_10011", "name": "Acceptance Criteria", ... }`.
- Use it once to discover the ID, then hard-code/configure it via env `JIRA_AC_FIELD`.
- Also useful: `GET /rest/api/3/project/{projectKey}` and `GET /rest/api/3/issue/{key}/editmeta` (what fields are editable on the issue).

### 4.6 Response shape (what we get back — v3)

```jsonc
{
  "id": "10001",
  "key": "PROJ-123",
  "self": "https://<site>.atlassian.net/rest/api/3/issue/10001",
  "fields": {
    "summary": "Add coupon codes to checkout",
    "description": {              // ADF in v3 (JSON tree), plain string in v2
      "type": "doc",
      "version": 1,
      "content": [ /* paragraphs, headings, lists, tables... */ ]
    },
    "issuetype": { "name": "Story" },
    "status": { "name": "In Progress" },
    "priority": { "name": "High" },
    "labels": ["checkout", "payments"],
    "components": [{ "name": "Payments" }],
    "fixVersions": [{ "name": "2.4.0" }],
    "versions": [{ "name": "2.3.0" }],
    "assignee": { "displayName": "Jane Doe", "emailAddress": "jane@example.com" },
    "reporter": { "displayName": "John Smith", "emailAddress": "john@example.com" },
    "created": "2026-01-02T10:00:00.000+0000",
    "updated": "2026-01-05T08:30:00.000+0000",
    "duedate": "2026-02-01",
    "parent": { "key": "PROJ-100" },
    "subtasks": [{ "key": "PROJ-124" }],
    "issuelinks": [
      {
        "type": { "name": "Blocks", "inward": "is blocked by", "outward": "blocks" },
        "outwardIssue": { "key": "PROJ-130", "fields": { "summary": "...", "status": { "name": "To Do" } } }
      }
    ],
    "attachment": [
      { "filename": "mockup.png", "mimeType": "image/png", "size": 48213, "content": "https://<site>.atlassian.net/rest/api/3/attachment/content/10001" }
    ],
    "comment": {
      "comments": [
        { "author": { "displayName": "..." }, "body": { /* ADF */ }, "created": "..." }
      ]
    },
    "customfield_10011": "..."   // e.g. Acceptance Criteria (ID varies per site)
  }
}
```

### 4.7 ADF → Markdown conversion rules (needed for `description` + `comment.body`)

Minimal converter covering what Jira actually produces:

| ADF node | Markdown output |
|---|---|
| `doc` | join children with `\n\n` |
| `paragraph` | inline text + `\n\n` |
| `heading` (attrs.level) | `#` × level + text |
| `bulletList` / `orderedList` → `listItem` | `- ` / `1. ` prefix, indent nested lists |
| `codeBlock` (attrs.language) | fenced ```` ```lang ... ``` ```` |
| `blockquote` | `> ` prefix |
| `table` → `tableRow` → `tableCell` | Markdown table rows |
| `hardBreak` | `\n` |
| `mention` (attrs.text) | `@name` |
| `inlineCard` / `link` mark (attrs.href) | `[text](href)` or raw URL |
| `text` with marks | `strong`→`**`, `em`→`*`, `code`→`` ` ``, `link`→`[..](..)` |
| `panel`, `expand`, `mediaSingle`, `rule` | best-effort text / `---` / `[attached media]` |

If `description` is a string (v2/server) → use as-is.

### 4.8 Error handling

| HTTP | Meaning | What our tool does |
|---|---|---|
| 200 | OK | continue |
| 400 | Bad request (malformed key, bad JQL) | exit with plain message: "Invalid issue key or query" |
| 401 | Bad email/token | "Jira authentication failed — check JIRA_EMAIL / JIRA_API_TOKEN" |
| 403 | Logged in but no permission to this issue | "No permission to view PROJ-123" |
| 404 | Issue doesn't exist (or invisible to you) | "Issue PROJ-123 not found (or you don't have access)" |
| 429 | Rate limited | wait `Retry-After` header (default 5s), retry up to 3 times |
| 5xx | Jira hiccup | retry up to 3 times with backoff (1s, 2s, 4s) |

### 4.9 Rate limits & performance
- Jira Cloud enforces request throttling; a single issue fetch is 1 request — no practical issue.
- Always set a timeout (30s) and `Accept: application/json`.
- Prefer `fields=` so payloads stay small (avoid downloading all custom fields).

---

## 5. Config / Environment Findings

### 5.1 Environment variables

| Variable | Value | Notes |
|---|---|---|
| `JIRA_URL` | `https://<your-site>.atlassian.net` | Jira Cloud site URL (loaded from `.env` at runtime) |
| `JIRA_EMAIL` | `<your-account-email>` | Jira account email (from `.env`) |
| `JIRA_API_TOKEN` | *(stored in `BLAST/.env` only — never in docs or VCS)* | Atlassian API token, Basic auth |
| `JIRA_PROJECT_KEY` | *(optional, may be empty)* | Issue key prefix already identifies the project |
| `GROQ_API_TOKEN` | *(stored in `BLAST/.env` only)* | Groq API key for the LLM step |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Groq chat model |

- Real secrets live only in `BLAST/.env`, which is ignored by `BLAST/.gitignore`. Docs show placeholders only.
- Env var names: `JIRA_URL` (not `JIRA_BASE_URL`), `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_PROJECT_KEY`, `GROQ_API_TOKEN`, `GROQ_MODEL`.
- ⚠️ Owner-provided credentials and account details were removed from these docs on owner request (2026-12-31). Rotate the Jira API token and Groq key before using them again.

### 5.2 Live verification (2026-12-31)

- ✅ `GET /rest/api/3/myself` → 200 — credentials authenticated successfully.
- ✅ `GET /rest/api/3/project/search?maxResults=50` → 200 — project listing works.
- ✅ `GET /rest/api/3/search/jql` (JQL project filter, `fields=key,summary,issuetype,status,priority,description`, `maxResults=5`) → 200 — issues returned + `nextPageToken`; token pagination confirmed working.
- ✅ Confirmed `fields.description.type == "doc"` on this site → **description is ADF** (converter needed, as planned).
- Account details, project keys and sample issue keys were removed from these docs per owner request.

### 5.3 Groq — LLM provider (answers D6 provider part)

- API base: `https://api.groq.com/openai/v1` (OpenAI-compatible; chat endpoint `POST /chat/completions`).
- Auth header: `Authorization: Bearer <GROQ_API_TOKEN>`.
- Model: `openai/gpt-oss-120b`.
- Used only by the agent layer (planning step): `jira_issue.json` → `test_plan.json` following `llm.md` rules. Never used to fetch Jira data.

```bash
curl --request POST \
  --url "https://api.groq.com/openai/v1/chat/completions" \
  --header "Authorization: Bearer <GROQ_API_TOKEN>" \
  --header "Content-Type: application/json" \
  --data '{
    "model": "openai/gpt-oss-120b",
    "temperature": 0,
    "response_format": { "type": "json_object" },
    "messages": [{ "role": "user", "content": "<prompt>" }]
  }'
```

### 5.4 Security rules for config
- Secrets come only from environment variables (loaded from `BLAST/.env`); never hard-coded, never logged, never written into artifacts or docs.
- `.env` is in `BLAST/.gitignore` (with `.env.*` and `!.env.example`); never force-add it.
- Error/log output must redact `Authorization` headers and token values.
- `JIRA_PROJECT_KEY` is optional: the issue key prefix (e.g. `ABC` in `ABC-123`) already identifies the project.

---

## 6. Constraints (from `blast.md` + owner)

1. Files only under `.commandcode/Chapter07_AIAgent/` (current work dir: `.../BLAST/`).
2. Protocol 0 first — **halt execution**: no `tools/` scripts until Discovery Questions answered, schema defined in `llm.md`, and `task_plan.md` approved.
3. Reliability over speed; **never guess business logic** — ask (Discovery Questions) or mark as open question.
4. Architecture follows A.N.T. 3 layers (tools / agent / presentation) — see `llm.md` §2.
5. Jira access is **read-only** (GET only).
6. Secrets in `.env` only; never in VCS, never in logs.
7. Jira Cloud v3 rich text is ADF → must convert for readability.
8. Legacy `/rest/api/3/search` removed → `/rest/api/3/search/jql` + `nextPageToken`.
9. Output must be deterministic (same issue → same plan except timestamps) and schema-validated.
10. Every claim/test case traces back to a source Jira field; unknowns → `open_questions`.

---

## 7. Discovery Questions (need owner answers before Phase 1)

| # | Question | Options | Status / default |
|---|---|---|---|
| **D1** | Which Jira? Cloud or Server/Data Center? What is the base URL (for docs/testing)? | Cloud / Server-DC | ✅ **Answered** — Jira Cloud (`/rest/api/3`); site URL configured in `BLAST/.env` |
| **D2** | How will we authenticate? Where do credentials live? | API token (Cloud) / PAT (Server) / OAuth | ✅ **Answered** — email + API token, Basic auth, stored in `BLAST/.env` (verified via `/myself`) |
| **D3** | Where should the Test Plan be delivered? | Local Markdown file / Confluence page / Jira comment or attachment / all | ⏳ Pending — default: `output/<KEY>/test_plan.md` + `test_plan.json` |
| **D4** | How much context to pull? | Issue only / + subtasks / + linked issues / + comments / + epic children | ⏳ Pending — default: issue + subtasks + linked issue summaries |
| **D5** | Preferred language/stack for tools? | Python / Node/TS | ⏳ Pending — default: Python 3.11+ |
| **D6** | Who writes the plan text? | Deterministic template / LLM call / hybrid | 🟡 **Partial** — LLM = Groq `openai/gpt-oss-120b` (provider decided); still confirm: hybrid (template + LLM) vs LLM-only |
| **D7** | Where are Acceptance Criteria stored in your Jira? | Inside description / a custom field | ⏳ Pending — default: search description headings; custom field via optional env var |

---

## 8. Sources

- Atlassian KB — Run JQL search query using Jira Cloud REST API: https://confluence.atlassian.com/jirakb/run-jql-search-query-using-jira-cloud-rest-api-1289424308.html
- Jira Cloud REST API v3 — Issue search group: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/
- Jira Cloud REST API v3 — root/docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
- Atlassian Community — `/rest/api/3/search/jql` behavior: https://community.developer.atlassian.com/t/rest-api-3-search-jql-isnt-returning-results-i-know-my-jql-should-do/94630
- `atlassian-python-api` issue #1500 — deprecation/removal timeline of legacy search endpoints: https://github.com/atlassian-api/atlassian-python-api/issues/1500

---

## 9. Implementation Findings (Phases 1–5, 2026-12-31)

### 9.1 Stack / environment
- Python **3.15.3**; created `.venv` inside BLAST; installed `streamlit 1.69.0`, `requests 2.34.2`, `jsonschema 4.26.0` (all work on 3.15).
- No `python-dotenv` dependency — small `.env` parser/writer lives in `tools/config.py` (handles single/double quotes, escapes, comments).

### 9.2 Requirement clarified during build (UI scope)
- Owner asked for a **simple UI**:
  - Main page: user types prompt *“Fetch ABC-123 and create a test plan”* → app extracts the Jira ID automatically → fetch + generate test plan automatically (Groq `openai/gpt-120b` as specified by owner = `openai/gpt-oss-120b`).
  - Settings page: Jira URL + email + API token, Groq API key, **Test connection** for Jira and Groq, Save settings.
- UI implemented in `app.py` (Streamlit) with tabs `Create Test Plan` / `Settings`.

### 9.3 Technical findings while implementing
- **Jira link relation**: relation verb is stored in `issuelinks[].type.outward` / `.inward` (e.g. `"blocks"`, `"is blocked by"`), not only `type.name`. Normalizer checks `outward`/`inward` first, then `*Description`, then `name` (test caught this).
- **Jira key detection from prompt**: regex `(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]+-\d+(?![A-Za-z0-9_])`; if no match, retry on uppercased text (handles “fetch abc-123”). Verified no false positive on model name `gpt-oss-120b`.
- **LLM output hygiene**: post-processing (`tools/test_plan_generator.py`) forces trusted fields (`source_issue`, `generated_at`, `template`), repairs invalid IDs (`TA-01…`, `TC-01…`, `R-01…`), clamps enums (`P0/P1/P2`, case types, likelihood/impact), normalizes milestones and string lists. Unknown extra top-level keys are NOT stripped — schema validation fails and the generator retries once with the validation error.
- **ADF → Markdown**: converter handles headings, paragraphs, marks (strong/em/code/strike/link), bullet/ordered/task lists, code blocks, blockquotes, tables, panels/expands, media, mentions, emoji, inline cards, hard breaks. Plain strings pass through.
- **Acceptance criteria extraction**: matches description heading `Acceptance Criteria` (markdown heading or bold line) and collects following non-heading lines as items.
- **Security measures implemented** (see `llm.md` §5.1 SEC-1..SEC-8): tokens never echoed back to UI (blank field keeps saved token), Jira URL scheme check, key regex before network, key URL-encoded in path, prompt declares issue content untrusted data, GET-only Jira, timeouts/retries bounded, no `unsafe_allow_html`, errors don't echo headers/tokens.

### 9.4 Verification results
- `unittest`: **18 tests OK** (extract keys, config roundtrip, ADF, normalize, render, generator post-processing + retry + errors, pipeline end-to-end mocked, validation).
- `streamlit.testing.v1.AppTest`: renders with **0 exceptions**; tabs = `Create Test Plan`, `Settings`; buttons = `Generate Test Plan`, `Save settings`, `Test Jira connection`, `Test Groq connection`.
- AppTest prompt check: *“Fetch ABC-123 and create a test plan”* → info message `Detected Jira ID: ABC-123`.
- Live server: `streamlit run app.py --server.port 8501` → `GET /_stcore/health` → **200 ok**.
- **Live end-to-end verified (2026-12-31 15:16):** owner saved settings through the Settings page (`.env` written at 15:11, gitignored); `jira_client.test_connection` → ok; `groq_client.test_connection` → ok; live pipeline on a real Jira issue succeeded — 3 test areas, 6 test cases, 1 risk, 4,021-char Markdown written to `output/<KEY>/` (issue key not recorded in docs per owner request).
- Live output sanity check: all six sections rendered, every area/case/risk carries a `source` field, tables escaped properly.
