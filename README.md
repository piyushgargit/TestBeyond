# TestBeyond (Autonomous QA Agent)

**Autonomous execution. Human governance.**

TestBeyond is a Flask, SQLite, and TypeScript/Playwright Autonomous AI Quality Engineering Platform that consumes Azure DevOps board-column webhooks (`Code Review`, `QA`, `QA Done`), generates structured test cases and Playwright specs, evaluates scripts across 13 quality gates, enforces immutable script versioning and operator approval workflows, and isolates live bug creation behind explicit human approval.

For comprehensive installation, architecture, dashboard screens, governance rules, and troubleshooting, see [TESTBEYOND_MASTER_GUIDE.md](TESTBEYOND_MASTER_GUIDE.md).

## Workflow

| Board column | Action |
|---|---|
| `Code Review` | Reuse unchanged existing coverage or propose requirement-grounded test cases. Creating or linking new Azure DevOps test cases is held for explicit human authorization. |
| `QA` | Queue only that story's approved, validated scripts. |
| `QA Done` | Queue the configured approved regression scripts. |

All transitions use `System.BoardColumn`; `System.State` is intentionally ignored. Webhook delivery IDs are persisted for idempotency. Execution results, run history, immutable script versions, output locations, and deterministic failure analyses are stored in `qa_agent.db` without recreating an existing database.

---

## Fresh Installation & Setup (New Environment)

### Prerequisites
- **Python 3.11+** (`pip` / `venv` or Conda)
- **Node.js 20+** and **npm** (tested with Node `v24.18.0`, npm `11.16.0`)
- **Git**
- **Standalone ShopEase** (the local demo Application Under Test, run in its own project folder on `http://127.0.0.1:5001`)
- **Azure DevOps project & PAT** (optional **ngrok** CLI if receiving live cloud-to-local ADO webhooks)
- **LLM provider**: OpenAI API key, OpenAI-compatible HTTPS endpoint, or local Ollama

### 1. Clone and install TestBeyond & ShopEase (PowerShell)

Clone both independent repositories side-by-side (for example under `C:\Projects\`):

```powershell
New-Item -ItemType Directory -Force 'C:\Projects' | Out-Null
Set-Location 'C:\Projects'

git clone https://github.com/piyushgargit/ShopEase.git ShopEase
git clone https://github.com/piyushgargit/TestBeyond.git TestBeyond

Set-Location 'C:\Projects\TestBeyond'

# Create and activate a Python 3.11+ virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright TypeScript dependencies from lockfile & project-local Chromium
Set-Location automation
npm ci
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location) '.playwright-browsers')
npx playwright install chromium
Set-Location ..
```

### 2. Configure `.env`

```powershell
Copy-Item .env.example .env
# Generate a Fernet encryption key for BYOLLM API key storage:
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Open `.env` privately and configure:
- `AZURE_DEVOPS_ORG`, `AZURE_DEVOPS_PROJECT`, `AZURE_DEVOPS_PAT`
- `WEBHOOK_SECRET` (required: generate a strong random secret matching your Azure DevOps Service Hook; fail-closed if empty)
- `OPENAI_API_KEY` (or leave empty and configure a provider in Dashboard **Settings**) and `QA_AGENT_ENCRYPTION_KEY`
- `TEST_BASE_URL=http://127.0.0.1:5001` and `TEST_ENVIRONMENT=local-demo` (non-loopback targets must also appear in `TRUSTED_TEST_BASE_URLS`)
- `SCRIPT_APPROVER_ID` / `SCRIPT_APPROVER_TOKEN` (for script approvals, policy switches, story runs, and reruns)
- `DEFECT_APPROVER_ID` / `DEFECT_APPROVER_TOKEN` (separate operator credentials for defect proposal approval / live ADO bug publishing)

Do **not** commit `.env`.

### 3. Initialize a fresh SQLite database

```powershell
python -c "from agent.database import init_db; init_db(); print('TestBeyond DB ready')"
```

> **Note on fresh vs. pre-seeded databases:** A fresh clone starts with an **empty** `qa_agent.db` (`0` stories, `0` test cases, `0` scripts, `0` execution runs, and default `MANUAL` approval policy). It does **not** ship live workspace history (`qa_agent.db`, historical bugs, or generated `.spec.ts` files). To seed the 10 `[QA Agent Demo]` User Stories into your **own separate Azure DevOps project** (recommended so independent demonstrations do not collide with existing active webhook consumers), configure `AZURE_DEVOPS_ORG`, `AZURE_DEVOPS_PROJECT`, and `AZURE_DEVOPS_PAT` in `.env`, run `python scripts/setup_demo_stories.py`, and point an independent Azure DevOps Service Hook (`ngrok http 8000` -> `https://<your-ngrok-host>/api/webhooks/azure-devops` with your new `X-Webhook-Secret` header) before moving stories manually across board columns (`Code Review` -> `QA` -> `QA Done`).

### 4. Start Standalone ShopEase and TestBeyond

First follow `ShopEase/README.md` to create `ShopEase/.venv`, install `ShopEase/requirements.txt`, copy `ShopEase/.env.example` to `ShopEase/.env`, and initialize its fresh seeded database (`python -c "import app; app.init()"`). Then start **ShopEase** on port `5001` in its own terminal:

```powershell
Set-Location 'C:\Projects\ShopEase'
.\.venv\Scripts\Activate.ps1
$env:SHOPEASE_TEST_FIXTURES = 'true'
python app.py
```

Start **TestBeyond** on port `8000` in a second terminal:

```powershell
Set-Location 'C:\Projects\TestBeyond'
.\.venv\Scripts\Activate.ps1
python run.py
```

If receiving live cloud-to-local Azure DevOps webhooks, start your independent `ngrok` tunnel in a third terminal (`ngrok http 8000`) and configure your ADO Service Hook to send `workitem.updated` events to `https://<your-ngrok-domain>/api/webhooks/azure-devops` with your new `X-Webhook-Secret` header. Open `http://127.0.0.1:8000/` for the TestBeyond Dashboard and `http://127.0.0.1:5001/` for ShopEase.

### Running in an existing prepared local workspace (PowerShell)

If running inside the pre-configured local workspace with Conda `ai_env`, `C:\Bangalore Summit Projects\ShopEase`, and existing `.env` / `qa_agent.db`:

```powershell
# Terminal 1 — ShopEase (standalone project)
Set-Location 'C:\Bangalore Summit Projects\ShopEase'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' app.py

# Terminal 2 — TestBeyond
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' run.py
```

Use your configured `ngrok` tunnel in a separate terminal when receiving live Azure DevOps service hooks. Wait until active runs complete before restarting TestBeyond.

---

## Configure human review and policy

1. Open your root `.env` privately in your editor. Set `SCRIPT_APPROVER_ID` to your chosen operator ID and `SCRIPT_APPROVER_TOKEN` to a long, randomly generated secret. Set separate values for `DEFECT_APPROVER_ID` and `DEFECT_APPROVER_TOKEN` before reviewing defect proposals. Never paste tokens into chat, logs, screenshots, or version control.
2. Save `.env` and restart TestBeyond so startup settings reload (`ShopEase` and `ngrok` do not require a restart for `.env` changes).
3. Open the local dashboard (`http://127.0.0.1:8000/`) and select **Approval Center** (`#/approvals`). Inspect each script's test case, source, immutable version, validation checks, and execution evidence before approving with your operator ID and token in the masked dialog. Versions lacking required validation cannot be approved.
4. Select **Automation Policy** -> **Evaluate eligibility** to preview gate results without changing mode. To switch policy (`MANUAL` / `INTELLIGENT` / `AUTONOMOUS`), select the requested mode, enter a reason, explicitly confirm, and authenticate with the script operator ID and token. Both `INTELLIGENT` and `AUTONOMOUS` still enforce all required quality gates; ineligible scripts remain in `MANUAL_REVIEW`.
5. Review defect proposals separately in **Defect Management** (`#/defects`) using distinct defect approver credentials. No automation policy authorizes Azure DevOps bug creation; explicit human defect approval remains mandatory.

If dependencies need repair from a clean lockfile, always run `npm ci` inside `automation/` (`automation/package-lock.json`); do not run `npm install` at the repository root.

## Safety and limitations

- Scripts start as `MANUAL_REVIEW` under `MANUAL` policy by default; an authorized human must explicitly change policy before policy-based authorization occurs.
- Approval and execution are bound to an immutable `script_versions` row and SHA-256 content hash. The runner only accepts verified paths inside `automation`, runs in a restricted environment, blocks production and `unapproved` targets, and never marks unautomated test cases as passed. Target allowlists are a configuration guard, not an OS container sandbox around approved scripts.
- ShopEase's destructive `/reset-demo` endpoint is disabled by default and refuses primary `shopease.db` even when enabled; it runs only on explicitly isolated test DBs with `SHOPEASE_ALLOW_DESTRUCTIVE_RESET=true` over loopback.
- Supported LLM adapters are `openai`, `custom_openai` (HTTPS), and explicitly local `ollama`. Azure OpenAI, Anthropic Claude, and Google Gemini adapters are not implemented.
- Live Azure DevOps bug creation occurs only after explicit authenticated approval of a persisted defect proposal; ambiguous ADO responses require explicit `/reconcile` before retry.
- Remote provider URL checks block credentials in URLs, private/non-public IPs, and HTTP redirects (remote HTTPS required; HTTP allowed only for local Ollama). DNS is validated pre-request without socket pinning.

## Dashboard & API Overview

Use `GET /api/dashboard/executions` and `GET /api/dashboard/executions/<id>` for execution history and details. The Enterprise Indigo dashboard (`/` and `agent/static/`) provides 11 client-routed modules: Overview (`#/overview`), User Stories (`#/stories`), Test Cases (`#/cases`), Automation Studio (`#/automation`), Story Workspace (`#/workspace/<story_id>`), Execution Center (`#/executions`), Defect Management (`#/defects`), Approval Center (`#/approvals`), Reports & Analytics (`#/analytics`), Notifications (`#/notifications`), and Settings (`#/settings`), with light/dark theme toggle, zero runtime external CDN calls, and masked operator credential confirmation for governed actions.
