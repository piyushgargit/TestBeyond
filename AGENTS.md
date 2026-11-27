# Agent handover instructions

This is TestBeyond (formerly the standalone AI-powered Autonomous QA Agent). Preserve its Flask, SQLite and TypeScript/Playwright architecture. It is not Nexora. Start with `PROGRESS_CHECKPOINT.md`, `MVP_COMPLETION_CHECKLIST.md`, `MVP_MASTER_SPECIFICATION.md` and `ARCHITECTURE.md`, then verify the actual worktree, database and running services before acting. Historical entries and specification snapshots can be stale; the latest verified checkpoint and current state govern implementation status.

Continue the active MVP through independent milestones instead of stopping after a plan, backup, documentation update, test run or individual component. Update the checkpoint and checklist after each milestone. Do not mark the MVP complete until each applicable requirement is verified with actual evidence. Distinguish fixture/mock tests, isolated Chromium, local demo runs, genuine Azure DevOps events and live authorized execution.

## Mandatory boundaries

- Never approve a live script or defect, change the live approval policy, create an Azure DevOps bug or create a story without the user's explicit authorization. Prior authorization to develop or test is not approval of these actions. Human approval for each live bug remains mandatory in every mode.
- **Human-initiated story lifecycle transitions**: Programmatic story column moves are restricted strictly to controlled development/integration test harnesses separate from normal application behavior. During product demonstrations and normal application usage, all Azure DevOps story lifecycle transitions (e.g., `Code Review`, `QA`, `QA Done`) must be initiated by a human; the QA Agent only reacts to incoming board-transition webhooks and never independently moves stories between columns.
- Do not create replacement Azure DevOps stories or test cases, silently weaken acceptance criteria, execute against production, expose secrets, or automatically commit or push. Preserve existing work-item and test-case IDs, script history, database records and verified backups.
- Do not use a destructive shared demo reset or shared customer credentials in automation. Use isolated databases, unique test customers and owner-scoped fixture cleanup; document retained test accounts and interruption limitations. Do not delete an existing database. Preserve actual results rather than inventing evidence.
- Never print `.env`, authorization headers, secret values or raw credential-bearing configuration. Do not put actual credentials, API keys, tokens or passwords into project documentation. Read only the configuration fields needed for the task, and report presence as booleans.
- Do not terminate unrelated processes. Keep the user's QA Agent, ShopEase and ngrok services running; restart only a positively identified intended service after checking active runs. ShopEase belongs in its persistent VS Code terminal; if that cannot be operated safely, ask the user to run the exact command and continue independent work.
- Intelligent approval mode (`operator: qa_reviewer`) has been explicitly authorized and verified on the local demo (`51/51` scoped scripts approved: `44` policy-approved + `7` human-approved). Any policy mode switch still requires explicit operator authorization (`SCRIPT_APPROVER_ID`/`TOKEN`), and defect approval remains separately human controlled in every mode.

## Workflow

Use `rg` for targeted searches. Read and preserve existing uncommitted changes. Use the existing Conda `ai_env`, automation lockfile and project-local Playwright browsers; do not reinstall or upgrade working dependencies. Test new behavior with meaningful isolated tests, run the full Python suite and TypeScript typecheck after fixes, and retain real Chromium reports. See `ARCHITECTURE.md` for commands, database migration details and the evidence directory.

ShopEase has been extracted into an independent standalone application at `C:\Bangalore Summit Projects\ShopEase` and communicates with TestBeyond strictly via HTTP (`TEST_BASE_URL`). Keep both projects cleanly decoupled.

The TestBeyond web UI uses the Enterprise Indigo architecture (`agent/templates/dashboard.html`, `agent/static/css/dashboard.css`, and `agent/static/js/{core,modules_workspace,modules_operations,modules_insights}.js`) over existing Flask endpoints in `agent/web/dashboard.py`. Keep zero external runtime CDN dependencies and do not store operator credentials or tokens in `localStorage`.
