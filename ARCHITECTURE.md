# Architecture and operations

This is TestBeyond (formerly the standalone AI-powered Autonomous QA Agent). Its deployment is a Python/Flask process with a SQLite database and an HTML/JavaScript dashboard; Playwright tests use TypeScript and the project-local Node installation. ShopEase has been extracted into an independent standalone Flask/SQLite application at `C:\Bangalore Summit Projects\ShopEase` and is accessed strictly over HTTP via `TEST_BASE_URL` (`http://127.0.0.1:5001/`). It is **not** Nexora.

## Runtime and flow

```mermaid
flowchart LR
  A[Azure DevOps board] -->|service hook| N[Existing ngrok tunnel]
  N --> W[Flask webhook]
  W --> O[Orchestrator and context-aware generation]
  O --> D[(QA Agent SQLite)]
  U[Local dashboard and human reviewer] --> D
  D --> E[Version-authorized execution worker]
  E --> P[Project-local Playwright Chromium]
  P --> S[Local ShopEase test application]
  E --> R[Results, traces, notifications and explanations]
  R --> D
  R --> H[Human defect approval]
  H -->|only after explicit approval| A
```

- `run.py` starts `agent/web/app.py`, which initializes the SQLite schema, marks interrupted runs, and registers the webhook and dashboard blueprints. `agent/config.py` reads the root `.env`; never print it. The dashboard must remain local or explicitly authenticated.
- `agent/web/webhook.py`, `agent/azure_devops/` and `agent/services/orchestrator.py` handle authenticated, deduplicated Azure DevOps board events. Board-specific Kanban field detection, Code Review dispatch and duplicate suppression were verified earlier; see the checkpoint. Code Review must not create new test cases without explicit human authorization. QA and QA Done dispatch remain subject to exact-version authorization and safe target checks. During normal operation and product demonstrations, the QA Agent only reacts to human-initiated Azure DevOps board transitions (`Code Review`, `QA`, `QA Done`) and never programmatically moves stories between board columns (programmatic transition helpers belong only in isolated/development tests).
- `agent/services/playwright_generator.py`, `context_workflow.py`, `code_validator.py` and `config/application_context.json` implement context-aware generation and static validation. Generated source is stored under `automation/tests/generated`; content-addressed files preserve old sources. Ordinary Playwright discovery excludes generated history; the agent stages only explicitly selected authorized versions.
- `agent/services/execution.py` queues and records executions, validates the configured non-production target, stages approved bytes, checks hashes, and persists actual Playwright results and artifacts. Runs serialize within one QA Agent process; this does not provide cross-process or network isolation. Start/completion/error notifications and restart recovery are persisted. A running Playwright process cannot currently be cancelled safely through the API.
- `agent/services/execution_reporting.py`, `execution_explanations.py` and `failure_analysis.py` derive coverage and failure information from recorded results. Historical rows without a version link are not proof of case coverage. The explanation provider currently orders verified factual sentences; do not describe this as unrestricted AI-generated prose.
- `agent/web/dashboard.py`, `agent/templates/dashboard.html`, `agent/static/css/dashboard.css`, and `agent/static/js/{core,modules_workspace,modules_operations,modules_insights}.js` implement the Enterprise Indigo local dashboard across 11 modules (Overview, User Stories, Test Cases, Automation Studio, Story Workspace, Execution Center, Defect Management, Approval Center, Reports & Analytics, Notifications, and Settings), including Story Workspace case/story/regression execution (`POST /api/dashboard/stories/<id>/execute`), failure listing (`GET /api/dashboard/failures`), failure-only reruns, review-report downloads with version/report hash verification, and LLM/policy settings. All operator tokens remain in volatile modal input rather than `localStorage`. Some latest source changes may not yet be loaded in the running process; check the checkpoint.

## Databases and migration

The default QA database is `qa_agent.db` at the repository root; the configured database URL can override it. SQLAlchemy models and additive SQLite migrations live in `agent/database.py`:

| Tables | Responsibility |
| --- | --- |
| `webhook_events`, `user_stories`, `test_cases` | Event idempotency, existing Azure DevOps identities, cases and source requirements. |
| `generated_scripts`, `script_versions`, `script_version_approvals`, `script_version_validations`, `script_quality_evaluations`, `recovered_script_sources` | Logical scripts, immutable content snapshots, version/hash-bound decisions and evidence, append-only 13-gate automated quality evaluations, and provenance-labelled recovered sources. |
| `execution_runs`, `test_execution_results`, `execution_explanations` | Runs, exact version links where known, actual outcomes and frozen explanatory facts. |
| `failure_analyses`, `bug_mappings`, `defect_approval_audit` | Analysis, deduplicated proposals, Azure DevOps bug mapping and human review audit. |
| `notifications`, `audit_logs`, `llm_configurations`, `execution_settings` | User-visible events, audit, encrypted provider settings, policy and version attestations. |

`generated_scripts.current_version_id` points to the active snapshot; `test_execution_results.script_version_id` is nullable for historical results. `script_versions` uses unique `(script_id, version_number)` and SHA-256. ORM guards and eight `immutable_%` SQLite triggers reject update/delete of the four core version history/evidence tables, and `append_only_script_quality_evaluations_%` guards enforce append-only immutability on automated quality evaluations. They are integrity guards, not protection from a user who controls database files or DDL. Historical run 11 has five recorded passes but unverified case/version mapping; do not infer case coverage from it.

`scripts/migrate_script_versions.py` backs up a stopped, quiescent database to a new exclusive path, checks integrity, applies `init_db` twice, verifies triggers and baselines, and compares all pre-existing table rows with the backup. Do not rerun a migration merely because it exists. Before any future migration, identify the target service, stop only that service, confirm no runs are active, create and verify a new backup, rehearse on a copy, and retain every existing backup. Existing preserved backups include `qa_agent.pre-versioning-20261125-123027.db`, `qa_agent.before-version-migration-20261125-185055.db`, `qa_agent.before-defect-migration-20261126-002702.db`, `qa_agent.before-selected-cases-migration-20261126-1550.db`, and `qa_agent.before-quality-eval-migration-20261126-1705.db`; their verification is recorded in the checkpoint.

ShopEase (`C:\Bangalore Summit Projects\ShopEase`) uses its own standalone `shopease.db` and `users`, `products`, `cart`, `orders`, `order_items`, `checkout_submissions`, `demo_fixture_orders`, password-reset, and outbox tables. Never delete or reset the existing database. The destructive reset endpoint is disabled by default and refuses the regular `shopease.db` even when explicitly enabled for an isolated database.

## Versioning, policies and approvals

`agent/services/script_versions.py` centralizes snapshot/deduplication, replacement, restoration, validation, review and exact-version authorization. New or changed bytes require a new immutable snapshot and cannot inherit prior approval. `script_version_approvals` records actor, decision, version and content hash. The worker verifies current DB content, file content, hash, validation and latest approval before staging. A known shared-demo reset or shared reset-account pattern is blocked for approval and execution; that conservative pattern check is not a general sandbox.

`agent/services/quality_evaluation.py` and `agent/services/approval_policy.py` implement **Manual**, **Intelligent**, and **Autonomous** modes with distinct practical behavior:

- **Manual (default)**: Every immutable script version stays `MANUAL_REVIEW` until an operator with `SCRIPT_APPROVER_ID`/`TOKEN` explicitly approves that exact version and SHA-256 hash (`authorization_source = 'HUMAN'`). Optional per-version review statements remain an audit aid.
- **Intelligent**: Once explicitly enabled by an authorized operator, runs `evaluate_script_version_quality()` (`policy_version = 'v2-evidence-gates'`) across 13 gates—source/hash integrity, TypeScript/static checks, unresolved blockers, approved target restrictions, unsafe/destructive pattern checks, secret scanning, declared application context (`config/application_context.json`), AC-to-case traceability, case-to-script traceability, Playwright business assertions, isolated test data & cleanup, exact-version Chromium execution freshness (<=168h & loopback target applicability), and configured LLM semantic alignment (`semantic_llm_quality_review`). Versions evaluating as `ELIGIBLE_FOR_POLICY_APPROVAL` receive version-bound `POLICY` authorization (`actor = 'policy:INTELLIGENT'`, `authorization_source = 'POLICY'`) without requiring five repetitive human review checkboxes; versions missing evidence, failing semantic alignment, or having `PENDING` feasibility become `HUMAN_REVIEW_REQUIRED`, and unsafe/stale/failed/hash-mismatched versions become `BLOCKED`.
- **Autonomous**: Applies the same 13-gate automated quality evaluation as Intelligent mode (`actor = 'policy:AUTONOMOUS'`, `authorization_source = 'POLICY'`) **and** automatically queues execution for eligible versions when running against explicitly trusted non-production environments (without bypassing environment restrictions, exact-version hash integrity, or human bug approval).

Each quality gate records structured `status` (`PASSED`/`FAILED`/`UNVERIFIED`), `evidence_references`, `evaluation_method`, `explanation`, `limitations`, and `evaluated_at` into append-only `script_quality_evaluations`. Never fabricate human review attestations from automated evaluations. Failure classification distinguishes script-quality defects (`Automation defect`, `Locator issue`, `Test-data issue`, `Flaky test`, `Unknown failure`) from application and environment/infrastructure failures (`Application defect`, `Environment failure`, `Network or infrastructure issue`, via `agent/services/failure_analysis.py:should_revoke_script_approval`): only automation/script/unclassified failures revoke prior policy-derived approvals or block Gate 12, while genuine application/environment failures preserve existing approvals and modified script versions still snapshot as unapproved `MANUAL_REVIEW` versions. Policy changes require an authenticated operator and explicit confirmation. Live **Intelligent** mode authorization, genuine ADO board transitions (`Run #16–#18`), and post-fix authorized reruns/regressions (`Run #19–#20`) are verified; live **Autonomous** auto-queueing on newly arrived board transitions remains isolated/mock-verified.

The dashboard's **Approval Center → Evaluate All Current Versions** (`POST /api/dashboard/scripts/evaluate`) and **Settings → Evaluate eligibility** endpoints are read-only with respect to policy and approvals, and were verified in real Chromium across all 51 current ShopEase versions. Setup instructions for private operator credentials are in `README.md`; secrets must never be placed in documentation, screenshots, logs or chat.

`agent/services/defect_builder.py` and `agent/azure_devops/bugs.py` compose, validate, publish, and verify defect payloads generically using defect-oriented titles, structured `Microsoft.VSTS.TCM.ReproSteps` and `Microsoft.VSTS.TCM.SystemInfo` HTML, `System.Description`, safe run-scoped `AttachedFile` evidence attachments, and post-publish readback (`verify_persisted_work_item`). `agent/azure_devops/bugs.py` requires a persisted human approval audit before a live bug create call, reconciles definitive `4xx` rejections without creating duplicates, and never creates or closes live bugs without explicit human approval even when automation policy is Intelligent or Autonomous.

## Existing identities and local services

The existing Azure DevOps organization/project are `pgarg0471` / `QA-Agent-Demo`. Existing stories 36–45 correspond to Registration, Login, Password Reset, Product Search, Filtering and Sorting, Cart, Checkout, Coupons, Order History and Order Cancellation. The 51 existing cases and work-item relationships must be preserved; do not create replacements. The existing service hook and ngrok tunnel were previously verified. Their public endpoint and credentials can change; inspect configuration without printing secrets and do not recreate working infrastructure.

Expected local endpoints are QA dashboard `http://127.0.0.1:8000/`, ShopEase `http://127.0.0.1:5001/`, and the existing ngrok local inspection interface on port 4040. An additional isolated demo on port 5002 may be running with a separate database for controlled validation; verify its process and database before use. Never run tests against production. Keep the requested three main services in separate persistent terminals and do not kill unrelated processes.

TestBeyond, from a dedicated PowerShell terminal:

```powershell
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' run.py
```

ShopEase, from its dedicated persistent VS Code terminal (`C:\Bangalore Summit Projects\ShopEase`):

```powershell
Set-Location 'C:\Bangalore Summit Projects\ShopEase'
$env:SHOPEASE_TEST_FIXTURES='true'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' app.py
```

The fixture flag enables an authenticated, loopback-only demo order fixture. Latest source includes owner-scoped cleanup and stock restoration; the running process needs a restart to load source changes. Tests create unique fixture customers; accounts currently remain after tests. Forced interruption can leave marked fixture orders requiring careful reconciliation. Do not use the destructive reset on the regular demo database. The ordinary startup commands without the optional fixture flag are also documented in `README.md`.

## Verification and evidence

Use the existing `ai_env` and project-local dependencies. On this Windows workspace, run Python tests with a workspace-local temporary directory to avoid unrelated system temporary-directory permissions:

```powershell
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
$env:TEMP = Join-Path (Get-Location) 'test-tmp-session'
$env:TMP = $env:TEMP
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' -m pytest -p no:cacheprovider --basetemp "$env:TEMP\pytest-base-UNIQUE" -q --tb=short
```

Use a fresh basetemp name for each full run. Run `npm.cmd run typecheck` from `automation`. The package and lockfile are in `automation`; Playwright 1.65.1 and matching project-local browser binaries were previously verified. Avoid reinstalling working dependencies. Use explicit test paths, the intended local target and a separate database for destructive/controlled fixtures. Generated scripts are not ordinarily discovered. Reports, screenshots and traces are under `demo_evidence/` and `automation/execution-artifacts/`; inspect actual report JSON before quoting counts.

The latest complete test counts, evidence paths, blocked scripts and exact next steps are in `PROGRESS_CHECKPOINT.md` and `MVP_COMPLETION_CHECKLIST.md`. A report is not proof of a different script version, a live transition, approval or complete regression. Preserve prior reports and database backups.
