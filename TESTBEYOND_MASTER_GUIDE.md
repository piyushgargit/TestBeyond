# TestBeyond — Comprehensive Master Documentation and User Manual

**Product:** TestBeyond — Autonomous AI Quality Engineering Platform  
**Product Philosophy:** *Autonomous execution. Human governance.*  
**Document Version:** 1.0  
**Revision Date:** 2026-11-27  
**Baseline Status:** Accepted MVP Baseline + Standalone ShopEase Separation + Enterprise Indigo Dashboard Redesign & Final Polish  
**Primary Workspaces:**  
- **TestBeyond Platform:** `C:\Bangalore Summit Projects\TestBeyond` (`http://127.0.0.1:8000`)  
- **Standalone ShopEase (AUT):** `C:\Bangalore Summit Projects\ShopEase` (`http://127.0.0.1:5001`)  

---

## Audience & Purpose

| Reader Role | Recommended Starting Chapters |
| --- | --- |
| **Business Stakeholders & Product Owners** | [Ch 1](#chapter-1-executive-summary), [Ch 2](#chapter-2-business-problem-and-product-vision), [Ch 3](#chapter-3-product-capabilities), [Ch 49](#chapter-49-verified-mvp-acceptance-results) |
| **QA Engineers & Test Leads** | [Ch 15](#chapter-15-quality-evaluation-gates), [Ch 16](#chapter-16-approval-policies), [Part VII (Ch 30–42)](#part-vii--complete-dashboard-user-manual) |
| **Platform & Backend Engineers** | [Ch 4–9](#part-ii--complete-technical-architecture), [Ch 10–14](#part-iii--ai-and-autonomous-quality-engineering), [Ch 43](#chapter-43-complete-api-reference), [Ch 52](#chapter-52-developer-maintenance-and-handover) |
| **DevOps & Environment Administrators** | [Ch 17–18](#part-iv--azure-devops-and-execution-workflows), [Ch 25](#chapter-25-security-architecture), [Ch 27–29](#part-vi--installation-configuration-and-startup), [Ch 45](#chapter-45-troubleshooting-and-recovery) |
| **Demo Presenters & Sales Engineers** | [Ch 46–48](#part-ix--demonstration-handbook) |

This master manual is the single authoritative, self-contained reference for **TestBeyond 1.0**. All technical claims, file paths, API endpoints, configuration variables, database schemas, prompt behaviors, and metrics are grounded directly in the implemented source code and verified repository evidence as of `2026-11-27`. Implemented capabilities are explicitly separated from limited-verification paths, known operational limitations, and future roadmap proposals.

> **IMPORTANT:** TestBeyond is an independent autonomous quality engineering platform. It is **not** part of Nexora, and it does **not** embed ShopEase's source code inside its repository; **ShopEase** operates as a standalone HTTP application under `C:\Bangalore Summit Projects\ShopEase`.

---

## Table of Contents

- [PART I — PRODUCT AND BUSINESS CONTEXT](#part-i--product-and-business-context)
  - [Chapter 1. Executive Summary](#chapter-1-executive-summary)
  - [Chapter 2. Business Problem and Product Vision](#chapter-2-business-problem-and-product-vision)
  - [Chapter 3. Product Capabilities](#chapter-3-product-capabilities)
- [PART II — COMPLETE TECHNICAL ARCHITECTURE](#part-ii--complete-technical-architecture)
  - [Chapter 4. System Architecture](#chapter-4-system-architecture)
  - [Chapter 5. Technology Stack and Rationale](#chapter-5-technology-stack-and-rationale)
  - [Chapter 6. Project Directory Structure](#chapter-6-project-directory-structure)
  - [Chapter 7. Backend Architecture](#chapter-7-backend-architecture)
  - [Chapter 8. Frontend Architecture and Design System](#chapter-8-frontend-architecture-and-design-system)
  - [Chapter 9. Database Architecture](#chapter-9-database-architecture)
- [PART III — AI AND AUTONOMOUS QUALITY ENGINEERING](#part-iii--ai-and-autonomous-quality-engineering)
  - [Chapter 10. AI Architecture and LLM Integration](#chapter-10-ai-architecture-and-llm-integration)
  - [Chapter 11. Prompt Engineering](#chapter-11-prompt-engineering)
  - [Chapter 12. Test Case Generation](#chapter-12-test-case-generation)
  - [Chapter 13. Automation Script Generation](#chapter-13-automation-script-generation)
  - [Chapter 14. Immutable Script Versioning](#chapter-14-immutable-script-versioning)
  - [Chapter 15. Quality Evaluation Gates](#chapter-15-quality-evaluation-gates)
  - [Chapter 16. Approval Policies](#chapter-16-approval-policies)
- [PART IV — AZURE DEVOPS AND EXECUTION WORKFLOWS](#part-iv--azure-devops-and-execution-workflows)
  - [Chapter 17. Azure DevOps Integration](#chapter-17-azure-devops-integration)
  - [Chapter 18. Webhooks and Event-Driven Orchestration](#chapter-18-webhooks-and-event-driven-orchestration)
  - [Chapter 19. Execution Engine](#chapter-19-execution-engine)
  - [Chapter 20. Independent Story Execution](#chapter-20-independent-story-execution)
  - [Chapter 21. Regression Testing and Comparison](#chapter-21-regression-testing-and-comparison)
  - [Chapter 22. Failure Classification and Analysis](#chapter-22-failure-classification-and-analysis)
  - [Chapter 23. Defect Management](#chapter-23-defect-management)
- [PART V — GOVERNANCE, SECURITY AND OPERATIONS](#part-v--governance-security-and-operations)
  - [Chapter 24. Human Governance and Audit Trails](#chapter-24-human-governance-and-audit-trails)
  - [Chapter 25. Security Architecture](#chapter-25-security-architecture)
  - [Chapter 26. Standalone ShopEase Application](#chapter-26-standalone-shopease-application)
- [PART VI — INSTALLATION, CONFIGURATION AND STARTUP](#part-vi--installation-configuration-and-startup)
  - [Chapter 27. Prerequisites and Installation](#chapter-27-prerequisites-and-installation)
  - [Chapter 28. Environment Configuration Reference](#chapter-28-environment-configuration-reference)
  - [Chapter 29. Application Startup and Shutdown](#chapter-29-application-startup-and-shutdown)
- [PART VII — COMPLETE DASHBOARD USER MANUAL](#part-vii--complete-dashboard-user-manual)
  - [Chapter 30. Dashboard Orientation](#chapter-30-dashboard-orientation)
  - [Chapter 31. Overview Dashboard](#chapter-31-overview-dashboard)
  - [Chapter 32. User Stories](#chapter-32-user-stories)
  - [Chapter 33. Test Cases](#chapter-33-test-cases)
  - [Chapter 34. Automation Studio](#chapter-34-automation-studio)
  - [Chapter 35. Story Workspace](#chapter-35-story-workspace)
  - [Chapter 36. Execution Center](#chapter-36-execution-center)
  - [Chapter 37. Defect Management](#chapter-37-defect-management)
  - [Chapter 38. Approval Center](#chapter-38-approval-center)
  - [Chapter 39. Reports and Analytics](#chapter-39-reports-and-analytics)
  - [Chapter 40. Notifications](#chapter-40-notifications)
  - [Chapter 41. Settings](#chapter-41-settings)
  - [Chapter 42. Dashboard Task-Based Quick Reference](#chapter-42-dashboard-task-based-quick-reference)
- [PART VIII — API REFERENCE AND TROUBLESHOOTING](#part-viii--api-reference-and-troubleshooting)
  - [Chapter 43. Complete API Reference](#chapter-43-complete-api-reference)
  - [Chapter 44. Logging, Reports and Evidence](#chapter-44-logging-reports-and-evidence)
  - [Chapter 45. Troubleshooting and Recovery](#chapter-45-troubleshooting-and-recovery)
- [PART IX — DEMONSTRATION HANDBOOK](#part-ix--demonstration-handbook)
  - [Chapter 46. Demo Preparation](#chapter-46-demo-preparation)
  - [Chapter 47. Complete End-to-End Demonstration](#chapter-47-complete-end-to-end-demonstration)
  - [Chapter 48. Demo Variants](#chapter-48-demo-variants)
- [PART X — ACCEPTANCE, LIMITATIONS AND MAINTENANCE](#part-x--acceptance-limitations-and-maintenance)
  - [Chapter 49. Verified MVP Acceptance Results](#chapter-49-verified-mvp-acceptance-results)
  - [Chapter 50. Known Limitations](#chapter-50-known-limitations)
  - [Chapter 51. Future Roadmap](#chapter-51-future-roadmap)
  - [Chapter 52. Developer Maintenance and Handover](#chapter-52-developer-maintenance-and-handover)
  - [Chapter 53. Glossary and References](#chapter-53-glossary-and-references)

---

# PART I — PRODUCT AND BUSINESS CONTEXT

## Chapter 1. Executive Summary

### What TestBeyond Is
**TestBeyond** is a standalone, application-independent **Autonomous AI Quality Engineering Platform** built with Python/Flask, SQLite/SQLAlchemy, TypeScript/Playwright, and a modular Enterprise Indigo web console. It connects directly to **Azure DevOps (ADO)** to ingest User Stories, generate requirement-grounded Test Cases, author statically validated Playwright TypeScript browser automation, evaluate scripts across 13 objective quality gates, execute authorized tests in headless Chromium against a configured non-production application URL (`TEST_BASE_URL`), classify failures deterministically, and prepare human-reviewed defect proposals backed by screenshots, traces, and audit trails.

### Who Should Use It
- **QA Engineers & SDETs:** Review generated test cases and Playwright TypeScript scripts, inspect immutable versions, trigger story-level or case-level executions, rerun failed tests, and triage failure evidence.
- **Test Leads & Release Managers:** Govern script authorization policies (`MANUAL`, `INTELLIGENT`, `AUTONOMOUS`), approve or reject live Azure DevOps Bug proposals, monitor regression trends, and assess release readiness.
- **Software Developers:** Reproduce confirmed application failures using structured expected/actual reports, Playwright traces, and Azure DevOps Bug attachments before re-verifying fixes inside Story Workspace.
- **Platform / Engineering Leaders:** Configure Bring-Your-Own-LLM (BYOLLM) providers with Fernet-encrypted credentials and enforce non-production execution safeguards and audit attribution.

### How TestBeyond Differs from Conventional Automation Frameworks
Conventional test frameworks (plain Playwright, Selenium, Cypress) start *after* engineers manually read user stories, design test cases, code page interactions, wire CI jobs, interpret stack traces, and file bug tickets. TestBeyond orchestrates the entire quality lifecycle while enforcing cryptographic immutability and strict governance gates:

1. **Event-Driven & Workspace-Driven:** Operates both reactively via human-initiated Azure DevOps Kanban transitions (`Code Review`, `QA`, `QA Done`) and interactively through the **Story Workspace** without touching Azure DevOps board states.
2. **Exact-Version Binding:** Every Playwright execution stages and verifies the exact SHA-256 content hash of an authorized `ScriptVersion` record. Editing a script resets approval to `MANUAL_REVIEW`.
3. **Classification-Aware Preservation:** When a verified script fails because the Application Under Test (AUT) has a real bug (`Application defect`) or temporary outage (`Environment failure` / `Network or infrastructure issue`), TestBeyond preserves the script's approval while routing the failure for defect review.
4. **Autonomous Execution, Human Governance:** Even under `INTELLIGENT` or `AUTONOMOUS` script policies, **defect publishing to Azure DevOps (`Bug` work items) and final release sign-off always remain strictly human-authorized**.

### Current MVP Maturity & Scope
TestBeyond `1.0` has completed and passed MVP acceptance verification on Windows 10/11 against its companion standalone e-commerce target (**ShopEase**) and live Azure DevOps project (`pgarg0471/QA-Agent-Demo`):
- **10** tracked User Stories (`#36–#45`), **51** scoped Test Cases, **51/51** approved Playwright TypeScript scripts (`44` policy-approved under `INTELLIGENT`, `7` human-approved), and **156** immutable `ScriptVersion` records protected by **10** SQLite immutability/append-only triggers.
- Latest full regression **Run `#28`** passed **51/51** (`100.0%` pass rate, `35.63 s`, `51/51` exact-version linked).
- Verified end-to-end defect pipeline with controlled `SAVE10` defect (`Run #18` → human-approved **ADO Bug #97** → fix → `Run #19`/`Run #20`/`Run #27`/`Run #28` clean).
- Intended strictly for **local-demo / controlled non-production MVP validation**, not multi-tenant or unattended production deployment (see [Chapter 50](#chapter-50-known-limitations)).

---

## Chapter 2. Business Problem and Product Vision

### Traditional QA Challenges
Software delivery teams routinely encounter nine bottlenecks when scaling manual and automated testing:

| Traditional Bottleneck | Operational Consequence | How TestBeyond Addresses It (Implemented) |
| --- | --- | --- |
| **1. Manual requirement analysis** | Engineers spend hours parsing long Azure DevOps descriptions and acceptance criteria before identifying test scenarios. | Ingests ADO stories via REST/webhooks, parses description and AC into structured prompts, and records traceability labels (`Acceptance Criteria` vs `Inferred Assumption`). |
| **2. Manual test case design** | Incomplete edge/boundary scenarios, inconsistent preconditions, and manual copy-pasting into ADO. | Uses OpenAI Structured Outputs (`TEST_CASE_GENERATION_SCHEMA`) or configured BYOLLM + deterministic baseline fallback to emit atomic steps, preconditions, and test data, linking native ADO Test Cases only when authorized (`human_authorization=True`). |
| **3. Automation authoring effort** | Translation from test steps to stable TypeScript/Playwright specs slows sprints. | Generates typed Playwright specs grounded in `config/application_context.json`, validates bracket balance and `tsc --noEmit` (`TypeScriptValidator`), and stores content-addressed snapshots. |
| **4. Regression execution delays** | Re-running full suites requires manual developer/CI setup or risky shared test accounts. | Single serialized `PlaywrightExecutionService` runs selected cases, full stories, failed-only reruns, or the 51-case scope cleanly with isolated per-run customer fixtures. |
| **5. Script maintenance overhead** | Scripts silently drift from test results or break when modified without re-review. | Immutable `ScriptVersion` snapshots + SHA-256 disk/DB verification + `restore_script_version` prevent silent edits and tie every execution result (`script_version_id`) to exact code bytes. |
| **6. Slow failure investigation** | Raw ANSI logs and Playwright timeouts do not tell reviewers whether a failure is a product bug or flaky locator. | Deterministic evidence-first `failure_analysis.py` extracts Playwright `Expected:`/`Received:` assertions and categorizes into 9 explicit failure categories. |
| **7. Manual defect reporting** | Engineers hand-assemble repro steps, screenshots, traces, and severity fields in Azure DevOps, creating duplicates. | `defect_builder.py` compiles sanitized repro steps, system info, attachments (`Screenshot`, `Trace`, `Error Context`, `Results JSON`), fingerprint deduplication, and ADO read-back verification (`Bug #97`). |
| **8. Traceability gaps** | Hard to prove which exact script version tested which test case in a historical run. | Stores explicit `test_case_id` and `script_version_id` on `TestExecutionResult`; legacy unlinked rows are explicitly flagged as unknown rather than claimed as coverage. |
| **9. Ambiguous release readiness** | Pass percentages hide skipped/blocked tests, zero-test crashes, or unreviewed proposals. | `execution_reporting.py` and Overview enforce distinct tracking of zero-test setup runs, skipped/blocked counts, pending defect proposals, and mandatory human sign-off. |

### Grounded Boundaries (No Unsupported Claims)
TestBeyond documents actual measured timings (such as **51/51 tests in `35.63 s`** in Run `#28`) and verified test counts rather than speculative ROI multipliers or percentage cost-reduction estimates. Furthermore, general unseen-story code generation without pre-declared routes/selectors in `application_context.json` remains bounded (verified at `3/4 + 1 blocked` in isolated evaluation `unseen-story-1c93cc57bcfd`).

---

## Chapter 3. Product Capabilities

| Capability | Status | Purpose & Implementation Reference | Known Constraints / Notes |
| --- | --- | --- | --- |
| **Azure DevOps Integration** | **Implemented & Verified** | REST API v7.1 client (`agent/azure_devops/client.py`, `work_items.py`, `test_cases.py`, `bugs.py`) with PAT auth, IPv4 resolution, retries on safe reads, attachment uploads, and WIQL queries. | Write retries disabled (`max_retries=1`) to prevent duplicate ADO items. |
| **Event-Driven Orchestration** | **Implemented & Verified** | `POST /api/webhooks/azure-devops` (`webhook.py`) + `WorkflowOrchestrator` (`orchestrator.py`) reacting to human-initiated `Code Review`, `QA`, and `QA Done` transitions. | TestBeyond never moves ADO story columns during normal use. Webhook events log receipt even when historical local `user_stories.board_column` is not overwritten; live read-only sync fills the gap. |
| **Test Case Generation** | **Implemented & Verified** | `generate_story_test_cases()` in `agent/agent.py` produces structured positive, negative, boundary, and business-rule cases with preconditions and data. | ADO Test Case creation (`create_test_case` / `link_test_case_to_story`) enforces `human_authorization=True`. |
| **Playwright Script Generation** | **Implemented & Verified** | `PlaywrightCodeGenerator` (`playwright_generator.py`) compiles context-aware workflows or LLM TypeScript under `automation/tests/generated/` with content-addressed SHA-256 filenames. | Unseen stories lacking `application_context.json` selectors have bounded autonomy. |
| **Static Script Validation** | **Implemented & Verified** | `TypeScriptValidator` (`code_validator.py`) rejects `test.skip`/`test.fixme`, verifies `@playwright/test` import, bracket/paren balance, and project-local `tsc --noEmit`. | Does not launch a browser during static validation. |
| **Immutable Script Versioning** | **Implemented & Verified** | `script_versions.py` + `ScriptVersion` / `ScriptVersionValidation` / `ScriptVersionApproval` tables + 8 `immutable_%` & 2 `append_only_%` SQLite triggers (`156` versions preserved). | Legacy unlinked execution results cannot be retroactively mapped to historical versions. |
| **13-Gate Quality Evaluation** | **Implemented & Verified** | `quality_evaluation.py` evaluates deterministic safety, context, assertions, isolation, execution freshness (`168 h`), and cached semantic LLM review across 13 named gates. | Requires Gate 12 (live or hash-verified isolated Chromium proof) and Gate 13 (LLM semantic check) for `ELIGIBLE_FOR_POLICY_APPROVAL`. |
| **Approval Policies & Governance** | **Implemented & Verified** | `MANUAL`, `INTELLIGENT` (live verified `51/51`), and `AUTONOMOUS` (`approval_policy.py`) controlled by `SCRIPT_APPROVER_ID`/`TOKEN`. | `AUTONOMOUS` live webhook auto-dispatch is verified in isolated/integration tests; live operational policy is `INTELLIGENT`. |
| **Independent Story Execution** | **Implemented & Verified** | Story Workspace (`POST /api/dashboard/stories/<id>/execute`) runs 1 selected, multiple selected, or all approved cases (`Run #25`, `Run #26`) via the single worker. | Duplicate active story runs blocked (`HTTP 409`); never moves ADO columns. |
| **Failed-Case Reruns** | **Implemented & Verified** | `POST /api/dashboard/executions/<id>/rerun` (`mode=failed`, `all`, `selected`, `module`) verified on `Run #27` (`4/4` rerun of `Run #18`). | Legacy runs missing `script_version_id` cannot use `failed`/`selected` rerun (`HTTP 409`). |
| **Full Regression Testing** | **Implemented & Verified** | `REGRESSION` mode strictly scopes to `application_context.json` `regression_story_ids` (`36–45`), verified at `51/51` in Runs `#17`, `#20`, `#22`, `#24`, `#28`. | Out-of-scope historical scripts (`#777`, `#999`) are excluded. |
| **Execution Comparison** | **Implemented & Verified** | `GET /api/dashboard/executions/<id>/compare/<other_id>` compares identical `(test_case_id, script_version_id)` pairs into `newly_failed`, `fixed`, and `persistent_failures`. | Excludes mismatched versions and unlinked legacy rows rather than guessing. |
| **Failure Classification** | **Implemented & Verified** | `failure_analysis.py` classifies failures into 9 deterministic categories and preserves approved scripts on `Application defect`, `Environment failure`, and `Network or infrastructure issue`. | `probable_root_cause` is hypothesis-only, never proof. |
| **Defect Proposals & Publishing** | **Implemented & Verified** | `BugMapping`, `DefectApprovalAudit`, `defect_builder.py`, and `bugs.py` handle deduplicated proposals, human approve/edit/defer/reject, attachments, and ADO Bug read-back (`Bug #97`). | `DEFECT_APPROVER_ID`/`TOKEN` required in every mode; duplicate proposals require manual triage. |
| **Evidence & Artifacts** | **Implemented & Verified** | Per-run `automation/execution-artifacts/run-<id>-*/` stores `results.json`, `html-report/`, screenshots, traces, error context, with safe path resolution (`resolve_relocated_path`). | HTML artifacts served as `as_attachment=True` downloads to prevent XSS in dashboard origin. |
| **Notifications & Reporting** | **Implemented & Verified** | `notifications` feed (`62` persisted rows), `execution_explanations` factual summaries, and Reports & Analytics trend charts. | Explanations order verified facts deterministically (plus optional LLM ordering of keys). |
| **Bring Your Own LLM (BYOLLM)** | **Implemented & Verified** | `llm_provider.py` + `LLMConfiguration` (`Fernet`-encrypted keys, SSRF/redirect checks) supporting `openai`, `custom_openai`, and local `ollama`. | Azure OpenAI, Claude, and Gemini adapters are **not** implemented yet (`HTTP 400`). |
| **Enterprise Indigo Dashboard** | **Implemented & Verified** | 11 routed modules, light/dark themes, collapsible sidebar, zero external CDNs, volatile token confirmation `<dialog>`, read-only live ADO metadata sync. | Active synchronous Playwright subprocesses cannot be cancelled mid-run (`Queued` runs can cancel). |

---

# PART II — COMPLETE TECHNICAL ARCHITECTURE

## Chapter 4. System Architecture

TestBeyond operates as a modular Python/Flask control plane coupled to a Node.js/TypeScript Playwright browser runner (`./automation`), persisting state in local SQLite (`qa_agent.db`), connecting outbound via HTTPS to Azure DevOps and configured LLM endpoints, receiving inbound ADO service hooks via `ngrok`, and testing the independent **ShopEase** application strictly over HTTP (`http://127.0.0.1:5001`).

### 4.1 System Context Diagram

```mermaid
flowchart LR
    Human["QA Engineer / Lead / Developer"] -->|"HTTPS/HTTP localhost:8000"| TB_UI["TestBeyond Enterprise Indigo UI"]
    Human -->|"Board column move (New -> Code Review -> QA -> QA Done)"| ADO["Azure DevOps (pgarg0471/QA-Agent-Demo)"]
    ADO -->|"Service Hook POST (HTTPS via ngrok)"| NGROK["ngrok Tunnel (:8000)"]
    NGROK -->|"X-Forwarded-For + X-Webhook-Secret"| TB_API["TestBeyond Flask Backend (:8000)"]
    TB_API -->|"REST API v7.1 (GET work items, POST Test Cases/Bugs/Attachments)"| ADO
    TB_API -->|"HTTPS / Local Loopback API"| LLM["Configured LLM (OpenAI / Custom OpenAI / Ollama)"]
    TB_API -->|"Subprocess: npx playwright test (QA_AGENT_STAGED_RUN=1)"| PW["Playwright + Chromium Runner"]
    PW -->|"HTTP requests (TEST_BASE_URL)"| SE["Standalone ShopEase AUT (:5001)"]
    TB_UI -->|"Fetch REST APIs (localhost only)"| TB_API
```

### 4.2 Application Component Diagram

```mermaid
flowchart TB
    subgraph WebLayer["Web Blueprint Layer (agent/web/)"]
        APP["app.py (Flask factory, init_db, mark_interrupted_runs)"]
        WH["webhook.py (/api/webhooks/azure-devops)"]
        DASH["dashboard.py (/ & 40 /api/dashboard/* routes)"]
    end

    subgraph Orchestration["Core Orchestration & AI Services (agent/ & agent/services/)"]
        ORCH["orchestrator.py (WorkflowOrchestrator)"]
        AG["agent.py (Structured Test Case Gen + Fallback)"]
        FEAS["feasibility.py (FeasibilityAnalyzer)"]
        PWGEN["playwright_generator.py + context_workflow.py"]
        VAL["code_validator.py (TypeScriptValidator)"]
        LLMP["llm_provider.py (OpenAI, custom_openai, Ollama)"]
    end

    subgraph Governance["Governance, Execution & Defect Services"]
        SV["script_versions.py (SHA-256 Immutable Snapshots)"]
        QE["quality_evaluation.py (13 Evidence Gates)"]
        POL["approval_policy.py (MANUAL / INTELLIGENT / AUTONOMOUS)"]
        EXEC["execution.py (PlaywrightExecutionService + _run_lock)"]
        FA["failure_analysis.py + defect_builder.py"]
        REP["execution_reporting.py + execution_explanations.py"]
    end

    subgraph AdaptersPersistence["Integrations & Persistence"]
        ADOC["azure_devops/ (client, work_items, test_cases, bugs)"]
        DB[("SQLite qa_agent.db (19 tables, 10 triggers)")]
        ART["automation/execution-artifacts/ & automation/tests/generated/"]
    end

    WH --> ORCH
    DASH --> ORCH
    DASH --> POL
    DASH --> EXEC
    DASH --> SV
    DASH --> ADOC
    ORCH --> AG --> LLMP
    ORCH --> FEAS --> PWGEN --> VAL --> SV --> POL
    POL --> QE --> LLMP
    EXEC --> FA --> REP
    EXEC --> ART
    ADOC --> DB
    SV --> DB
    EXEC --> DB
    DASH --> DB
```

### 4.3 Deployment Topology Diagram (Local Windows Workspace)

```mermaid
flowchart TB
    subgraph Host["Windows Host Machine (127.0.0.1)"]
        subgraph P1["Process 1: TestBeyond (C:\\Bangalore Summit Projects\\TestBeyond)"]
            FLASK_TB["Waitress/Werkzeug Flask Server :8000"]
            THREAD_WH["ThreadPoolExecutor (4 workers) Webhook Dispatch"]
            THREAD_EX["Serialized Execution Worker (_run_lock) -> Node/Chromium"]
            QA_DB[("qa_agent.db")]
            BROW["automation/.playwright-browsers/chromium-1255"]
            FLASK_TB --- THREAD_WH
            FLASK_TB --- THREAD_EX
            THREAD_EX --- BROW
            FLASK_TB --- QA_DB
        end

        subgraph P2["Process 2: Standalone ShopEase (C:\\Bangalore Summit Projects\\ShopEase)"]
            FLASK_SE["Flask AUT Server :5001 (SHOPEASE_TEST_FIXTURES=true)"]
            SE_DB[("shopease.db")]
            FLASK_SE --- SE_DB
        end

        subgraph P3["Process 3: ngrok Reverse Proxy (Optional for live webhooks)"]
            NG["ngrok Agent (:4040 Inspector -> https://*.ngrok-free.dev -> :8000)"]
        end
    end

    EXT_ADO["Azure DevOps Cloud"] <-->|"HTTPS"| NG
    NG -->|"HTTP :8000 (/api/webhooks/azure-devops allowed; / & /api/dashboard/* 403)"| FLASK_TB
    BROW -->|"HTTP http://127.0.0.1:5001"| FLASK_SE
```

### 4.4 Data Flow & Lifecycle Sequence Summary

```mermaid
flowchart LR
    S1["1. ADO Story / Context"] --> S2["2. Structured Test Cases (SQLite + optional ADO link)"]
    S2 --> S3["3. TypeScript Spec (.spec.ts) + tsc --noEmit"]
    S3 --> S4["4. Immutable ScriptVersion (SHA-256)"]
    S4 --> S5["5. 13 Quality Gates + Policy / Human Approval"]
    S5 --> S6["6. Staged Execution in Chromium -> ShopEase (:5001)"]
    S6 --> S7["7. Version-Linked TestExecutionResult + Artifacts"]
    S7 -->|"Passed"| S8["8. Human Release Sign-Off Guidance"]
    S7 -->|"Failed"| S9["9. FailureAnalysis + BugMapping Proposal"]
    S9 -->|"Human Defect Approver"| S10["10. ADO Bug (#97) + 4 Attachments"]
```

### 4.5 Security & Trust Boundaries Diagram

```mermaid
flowchart TB
    PUB["Public / Reverse-Proxied Traffic (X-Forwarded-For / ngrok)"] -->|"POST /api/webhooks/azure-devops"| WH_CHK{"HMAC Compare WEBHOOK_SECRET"}
    PUB -->|"GET/POST / or /api/dashboard/*"| DASH_CHK{"Localhost Only unless valid X-Dashboard-Token"}
    DASH_CHK -->|"Denied (Default)"| R403["HTTP 403 Forbidden"]

    LOCAL["Local Browser (127.0.0.1:8000)"] --> DASH_API["Dashboard APIs"]
    DASH_API -->|"Consequential Script / Exec / Policy Action"| SC_AUTH{"HMAC Check SCRIPT_APPROVER_ID + X-Script-Approver-Token"}
    DASH_API -->|"Defect Approve / Edit / Defer / Reject / Reconcile"| DF_AUTH{"HMAC Check DEFECT_APPROVER_ID + X-Defect-Approver-Token"}
    DASH_API -->|"Execution Target Gate"| TGT{"Loopback or explicit TRUSTED_TEST_BASE_URLS; Never prod"}
    DASH_API -->|"External LLM Endpoint Gate"| SSRF{"HTTPS Only (except loopback Ollama), No Private IPs, No Redirects"}
```

---

## Chapter 5. Technology Stack and Rationale

Every component listed below was verified directly in repository imports, `automation/package.json`, `ShopEase/requirements.txt`, or the active `ai_env` Conda runtime.

| Layer | Technology & Verified Version | Where Used | Purpose & Selection Rationale | Limitations / Alternatives |
| --- | --- | --- | --- | --- |
| **Runtime** | **Python 3.11.15** (`ai_env` Conda) | TestBeyond & ShopEase backends | Strong typing annotations, modern `datetime`/`pathlib` support, and ecosystem compatibility across Flask, SQLAlchemy, and Playwright test drivers. | Requires separate interpreter activation or explicit Conda Python path on Windows. |
| **Web Framework** | **Flask 3.1.3** (`Werkzeug 3.1.9`) | `agent/web/`, `ShopEase/app.py` | Lightweight blueprint routing (`dashboard_bp`, `webhook_bp`), explicit request hooks (`before_request`), and zero forced ORM coupling. FastAPI/Django were unnecessary for a local-first single-node control plane. | Built-in Flask dev server is single-process; production deployments would use Waitress/Gunicorn. |
| **ORM & Schema** | **SQLAlchemy 2.0.51** | `agent/database.py`, all services | Explicit relational models, dialect-independent SQL queries, and clean session scoping alongside custom SQLite migration DDL. | Complex concurrent write scaling requires careful commit hygiene and WAL/timeout tuning. |
| **Persistence** | **SQLite 3** (`qa_agent.db`, `shopease.db`) | Root of TestBeyond & ShopEase | Zero-ops file persistence, single-file online backups (`sqlite3.Connection.backup`), and native `BEFORE UPDATE`/`BEFORE DELETE` immutability triggers. PostgreSQL was deferred to post-MVP. | Single-writer locking limits concurrent horizontal workers (`timeout: 30` + serialized `_run_lock` mitigate this locally). |
| **HTTP Client** | **Requests 2.34.2** | `azure_devops/client.py`, `llm_provider.py` | Explicit timeout, header, redirect suppression (`allow_redirects=False`), and retry control for ADO REST and BYOLLM endpoints. | Requires explicit pre-request DNS validation for SSRF defense (`llm_provider.py`). |
| **Cryptography** | **Cryptography 49.0.0** (`Fernet`) | `dashboard.py`, `llm_provider.py`, `agent.py` | Symmetric AES-128-CBC + HMAC-SHA256 encryption at rest for user-entered BYOLLM API keys in `llm_configurations`. | Requires `QA_AGENT_ENCRYPTION_KEY` in `.env` before saving DB-stored API keys. |
| **Config Loader** | **python-dotenv 1.2.2** (with stdlib fallback) | `agent/config.py`, `ShopEase/app.py` | Loads root `.env` explicitly (`override=True` in TestBeyond so credential rotations take effect on restart; pure-Python fallback exists if omitted). | Secrets must never be printed or committed to `.env.example`. |
| **AI SDK** | **OpenAI 2.46.0** + custom REST adapters | `agent/agent.py`, `agent/services/llm_provider.py` | Structured JSON schema enforcement (`responses.create` / `chat/completions`) for OpenAI, plus direct HTTP adapters for `custom_openai` and local `ollama`. | Anthropic Claude, Google Gemini, and Azure OpenAI adapters are **not** yet implemented. |
| **Frontend UI** | **HTML5, CSS3, Vanilla JS (ES6 IIFEs)** | `agent/templates/dashboard.html`, `agent/static/` | Enterprise Indigo UI with zero runtime CDN calls, zero build transpilation step, instant reload, and compliance with inline-JS security tests. React/Vue/Angular would add unnecessary bundler/dependency complexity. | Hash-based SPA relies on server API polling (`3.5 s` active / `25 s` idle) rather than WebSockets. |
| **Browser Automation** | **Node.js v24.18.0**, **npm 11.16.0**, **TypeScript 5.6.0**, **@playwright/test ^1.49.0** | `automation/` + project-local `.playwright-browsers/chromium-1255` | Strictly typed browser tests, automatic waiting, isolated browser contexts, HTML/JSON reporting, screenshots, and Playwright trace zip archives. | Active Playwright subprocesses cannot currently be aborted mid-execution via `/cancel`. |
| **Tunneling** | **ngrok** (admin `:4040`) | Local webhook ingress | Exposes local `:8000` over HTTPS to Azure DevOps Service Hooks while `/api/dashboard/*` blocks proxied requests with HTTP `403`. | Free/static tunnel must be running for live ADO cloud-to-local push webhooks. |
| **Testing & VCS** | **pytest 9.1.1**, **Git 2.54.0**, **`requirements.txt` / Conda (`ai_env`)** | `tests/`, `ShopEase/tests/` | Isolated fixture testing (`215` TestBeyond tests, `34` ShopEase tests, `28` targeted polish tests) with full commit history preservation. | TestBeyond root ships `requirements.txt` for portable venv/Conda installs alongside the existing local `ai_env` workspace runtime; ShopEase uses `ShopEase/requirements.txt`. |

---

## Chapter 6. Project Directory Structure

### 6.1 TestBeyond Directory Tree (`C:\Bangalore Summit Projects\TestBeyond`)

```text
TestBeyond/
├── .env                               # Local runtime secrets (NEVER commit or share)
├── .env.example                       # Sanitized template for environment configuration
├── .gitignore                         # Ignores .env, caches, logs, node_modules, etc.
├── AGENTS.md                          # Agent handover boundaries & operating rules
├── ARCHITECTURE.md                    # Concise system architecture & migration notes
├── DASHBOARD_REDESIGN_REPORT.md       # Enterprise Indigo redesign & polish completion report
├── MVP_COMPLETION_CHECKLIST.md        # Milestone checklist across MVP, extraction, UI redesign
├── MVP_FINAL_REPORT.md                # MVP verification report (Bug #97, Runs #16–#20)
├── MVP_MASTER_SPECIFICATION.md        # Historical master MVP functional specification
├── PROGRESS_CHECKPOINT.md             # Chronological engineering handover checkpoint
├── README.md                          # Quick startup, human governance & safety guide
├── TESTBEYOND_MASTER_GUIDE.md         # This comprehensive master manual
├── run.py                             # Application entry point (:8000)
├── qa_agent.db                        # Primary SQLite persistence (19 tables, 10 triggers)
├── qa_agent.before-*.db / .pre-*.db   # Preserved pre-migration & pre-phase SQLite backups
│
├── config/
│   └── application_context.json       # AUT route/selector/workflow contract & regression scope
│
├── agent/
│   ├── __init__.py
│   ├── agent.py                       # AI test case generation + schema + baseline fallback
│   ├── azure_devops.py                # Compatibility re-export shim
│   ├── config.py                      # Settings loader, BASE_DIR, resolve_relocated_path()
│   ├── database.py                    # SQLAlchemy models, triggers, init_db(), restart recovery
│   ├── azure_devops/
│   │   ├── client.py                  # Core PAT REST client (IPv4 forced, safe retries)
│   │   ├── work_items.py              # Read user stories, test cases, linked items
│   │   ├── test_cases.py              # XML step parser/formatter + ADO test case creator
│   │   └── bugs.py                    # Bug publishing, attachment uploads, read-back verify
│   ├── services/
│   │   ├── application_context.py     # JSON context loader
│   │   ├── approval_policy.py         # MANUAL / INTELLIGENT / AUTONOMOUS policy engine
│   │   ├── code_validator.py          # Static AST/regex + tsc --noEmit compiler check
│   │   ├── context_workflow.py        # Declarative authenticated cart fixture compiler
│   │   ├── defect_builder.py          # Redaction, severity normalization, ReproSteps, validation
│   │   ├── execution.py               # Serialized PlaywrightExecutionService & target safety
│   │   ├── execution_explanations.py  # Factual summary generator + optional LLM key ordering
│   │   ├── execution_reporting.py     # Coverage, module stats, comparable run diffs
│   │   ├── failure_analysis.py        # 9-category deterministic failure classifier
│   │   ├── feasibility.py             # Hardware/data/step feasibility screener
│   │   ├── framework_detector.py      # Playwright repo discovery & scaffolding
│   │   ├── llm_provider.py            # OpenAI, custom_openai & Ollama REST adapters + SSRF guard
│   │   ├── orchestrator.py            # Code Review / QA / QA Done workflow orchestration
│   │   ├── playwright_generator.py    # Context-grounded & fallback TypeScript generation
│   │   ├── quality_evaluation.py      # 13-gate evaluator + append-only evaluation ledger
│   │   └── script_versions.py         # SHA-256 snapshots, restore, authorization checks
│   ├── templates/
│   │   └── dashboard.html             # App shell, sidebar, modal dialog, renderRegressionTrend
│   ├── static/
│   │   ├── css/dashboard.css          # Enterprise Indigo design tokens (dark & light)
│   │   └── js/
│   │       ├── core.js                # Hash router, icons, dialogs, requirement formatter, state
│   │       ├── modules_workspace.js   # Modules 1–4 (Overview, Stories, Cases, Studio)
│   │       ├── modules_operations.js  # Modules 5–8 (Workspace, Executions, Defects, Approvals)
│   │       └── modules_insights.js    # Modules 9–11 (Analytics, Notifications, Settings)
│   └── web/
│       ├── app.py                     # Flask create_app() factory
│       ├── dashboard.py               # Dashboard UI + 40 /api/dashboard/* endpoints
│       └── webhook.py                 # Authenticated ADO webhook receiver
│
├── automation/                        # Node.js / Playwright TypeScript workspace
│   ├── package.json & package-lock.json
│   ├── playwright.config.ts           # Excludes generated history unless QA_AGENT_STAGED_RUN=1
│   ├── tsconfig.json                  # Strict TS settings
│   ├── pages/base.page.ts             # Base POM class
│   ├── tests/
│   │   ├── shopease_*.spec.ts         # Handwritten ShopEase Playwright specs
│   │   └── generated/                 # Content-addressed generated specs (runtime artifacts)
│   ├── execution-artifacts/           # Runtime per-run staged tests, JSON/HTML reports, traces
│   └── .playwright-browsers/          # Project-local Chromium binaries (chromium-1255)
│
├── backups/frontend-pre-redesign-20261127/   # Recoverable backup prior to UI redesign
├── demo_evidence/                     # Preserved Chromium screenshots & isolated verification DBs
├── scripts/                           # Migration, recovery, isolated validation & demo setup scripts
└── tests/                             # 39+ pytest files verifying backend, security & UI parity
```

### 6.2 Standalone ShopEase Directory Tree (`C:\Bangalore Summit Projects\ShopEase`)

```text
ShopEase/
├── .env.example                       # Port 5001, SHOPEASE_TEST_FIXTURES, reset guard template
├── .gitignore
├── README.md                          # Independent ShopEase setup, endpoints & test instructions
├── requirements.txt                   # Flask>=3.1.0, python-dotenv>=1.0.0, pytest>=9.0.0
├── app.py                             # Standalone Flask e-commerce server (342 lines)
├── shopease.db                        # Persistent SQLite store (283 users, 30 products, etc.)
├── shopease.before-extract-20261127.db # Pre-extraction verified online SQLite backup
└── tests/
    ├── conftest.py
    ├── test_shopease_checkout.py
    ├── test_shopease_coupons.py       # Verifies SAVE10 10% math, INR 1,000 floor, INR 500 cap
    └── test_shopease_orders.py
```

---

## Chapter 7. Backend Architecture

```mermaid
flowchart TB
    RUN["run.py"] --> APP["create_app() (agent/web/app.py)"]
    APP --> DBINIT["init_db() + mark_interrupted_runs()"]
    APP --> BP1["webhook_bp (/api/webhooks/azure-devops)"]
    APP --> BP2["dashboard_bp (/ + /api/dashboard/*)"]

    BP1 -->|"ThreadPoolExecutor(4)"| ORCH["WorkflowOrchestrator"]
    BP2 -->|"GET read APIs"| DB[("SessionLocal -> qa_agent.db")]
    BP2 -->|"POST /stories/<id>/execute & /executions/<id>/rerun"| EXEC["PlaywrightExecutionService"]
    BP2 -->|"GET /stories/live-metadata"| ADOC["AzureDevOpsClient (Read-Only GET)"]
    EXEC -->|"db.commit() before subprocess.run"| SUB["npx playwright test"]
    EXEC -->|"_run_lock serialization"| SUB
```

### Application Initialization & Request Lifecycle
1. **`run.py`** instantiates `app = create_app()` and runs Flask on `settings.SERVER_HOST` (`0.0.0.0`) and `settings.SERVER_PORT` (`8000`) with `debug=False`.
2. **`create_app()`** (`agent/web/app.py`):
   - Configures `template_folder` (`agent/templates`) and `static_folder` (`agent/static`).
   - Calls `init_db()` (creates tables if missing, applies additive SQLite column upgrades idempotently, creates all 10 immutability/append-only triggers).
   - Calls `mark_interrupted_runs()` (any `ExecutionRun` left in `Queued` or `Running` from an unclean crash is transitioned to `Infrastructure Error` with `Interrupted by service restart` and a persisted `Notification`).
   - Registers `webhook_bp` and `dashboard_bp`.
3. **Request Security Hooks**:
   - `webhook_bp` checks `X-Webhook-Secret` / `secret` / `Authorization: Bearer` using `hmac.compare_digest` against `WEBHOOK_SECRET`.
   - `dashboard_bp.before_request` (`protect_public_dashboard()`) rejects any request carrying `X-Forwarded-For`, matching `ngrok-free.dev` in `Host`, or coming from a non-loopback `remote_addr` with **HTTP `403`**, unless an explicitly configured `DASHBOARD_ACCESS_TOKEN` matches `X-Dashboard-Token`.

### SQLite Concurrency Fixes (Introduced During Dashboard Redesign)
Because SQLite allows only one active write transaction per database file, two critical concurrency fixes were applied in `agent/database.py` and `agent/services/execution.py`:
- **`agent/database.py` (`connect_args`)**: Set SQLite connection `"timeout": 30` alongside `check_same_thread: False` so short overlapping reads/writes wait cleanly instead of failing at SQLite's default 5-second timeout.
- **`agent/services/execution.py` (`_run_once`)**: Committed the initial `Running` row and staged snapshot (`db.commit()`) **prior** to invoking blocking `subprocess.run(cmd, ...)` on Playwright. Previously, holding an uncommitted write flush across a multi-second Playwright run triggered `sqlite3.OperationalError: database is locked` when users inspected runs or queued concurrent dashboard reads.
- **`_run_lock` (`threading.Lock`)**: Serializes browser executions within the TestBeyond process so two stories cannot corrupt shared AUT inventory or artifacts concurrently.

### Major Service Modules Summary

| Source File | Primary Symbols | Responsibility | DB Interactions |
| --- | --- | --- | --- |
| `agent/config.py` | `Settings`, `settings`, `resolve_relocated_path` | `.env` loading (`override=True`), paths, relocation mapping across moved project roots | Read-only config |
| `agent/database.py` | `Base`, `init_db`, `mark_interrupted_runs`, `SessionLocal`, 19 ORM models | SQLAlchemy schema, additive migrations, 10 SQLite triggers | Read/Write `qa_agent.db` |
| `agent/web/dashboard.py` | `dashboard_bp`, `protect_public_dashboard`, `_fetch_live_ado_metadata`, 40 route handlers | Serves UI and JSON/artifact APIs; validates Story Workspace & defect actions | Read/Write via `SessionLocal` |
| `agent/web/webhook.py` | `azure_devops_webhook`, `executor` (`ThreadPoolExecutor(4)`) | HMAC secret verification, event deduplication, Kanban trigger filtering, HTTP `202` async dispatch | Inserts `WebhookEvent` |
| `agent/services/orchestrator.py` | `WorkflowOrchestrator`, `handle_code_review`, `handle_qa`, `handle_qa_done` | Coordinates story ingestion, AI test case gen, feasibility, TS generation, validation & execution queueing | Updates `UserStory`, `TestCase`, `GeneratedScript`, `AuditLog` |
| `agent/services/script_versions.py` | `snapshot_script`, `approve_current_version`, `authorized_version`, `restore_script_version` | Enforces SHA-256 content-addressed snapshots and version-bound execution checks | Writes `ScriptVersion*` tables |
| `agent/services/quality_evaluation.py` | `evaluate_script_version_quality`, `_evaluate_semantic_with_llm` | Executes the 13 quality gates with cached semantic LLM verdicts | Append-only `ScriptQualityEvaluation` |
| `agent/services/approval_policy.py` | `evaluate_approval_policy`, `apply_configured_policy`, `set_policy`, `reconcile_policy_approvals` | Enforces `MANUAL` / `INTELLIGENT` / `AUTONOMOUS` transitions & failure revocation | Reads/Writes `ExecutionSetting`, `ScriptVersionApproval` |
| `agent/services/execution.py` | `PlaywrightExecutionService`, `validate_execution_target` | Non-production guard, authorized script staging, Playwright CLI runner, artifact capture, notification | Writes `ExecutionRun`, `TestExecutionResult`, `BugMapping`, `Notification` |
| `agent/services/defect_builder.py` | `compose_defect_report`, `validate_bug_payload`, `build_work_item_patch`, `verify_persisted_work_item` | Builds sanitized ReproSteps, SystemInfo, severity (`1 - Critical`..`4 - Low`), secret redaction, attachment prep | Reads execution/failure/case models |

---

## Chapter 8. Frontend Architecture and Design System

```mermaid
flowchart LR
    HTML["dashboard.html (App Shell + Sidebar + Operator <dialog>)"] --> CSS["dashboard.css (Enterprise Indigo Tokens Dark/Light)"]
    HTML --> CORE["core.js (Router #/module/id/tab, State, Icons, Dialogs, Prose Formatter)"]
    CORE --> M1["modules_workspace.js (Overview, User Stories, Test Cases, Automation Studio)"]
    CORE --> M2["modules_operations.js (Story Workspace, Execution Center, Defect Mgmt, Approval Center)"]
    CORE --> M3["modules_insights.js (Reports & Analytics, Notifications, Settings)"]
    CORE -->|"fetch JSON"| FLASK["dashboard.py (/api/dashboard/*)"]
```

### 8.1 Enterprise Indigo Design System (`agent/static/css/dashboard.css`)
- **Brand Tokens**: Midnight Navy (`#172039`), Primary Indigo (`#4F46E5`), Hover Indigo (`#4338CA`), Soft Indigo (`#818CF8`), Lavender (`#EEF2FF`).
- **Themes**:
  - **Dark Workspace (default)**: App background `#101522`, Card `#1B2334`, Borders `#303B50`, Primary Text `#E2E8F0`, Secondary Text `#9BAAC1`, Accent `#A5B4FC`.
  - **Light Workspace (`body.light-theme`)**: App background `#F5F6FA`, Card `#FFFFFF`, Borders `#E2E8F0`, Primary Text `#0F172A`, Secondary Text `#64748B`, Sidebar remains Midnight Navy `#172039`.
- **Semantic Palette**: Success `#16A34A`, Failure `#DC2626`, Warning `#D97706`, Info `#2563EB` with theme-appropriate foreground/background pairs.
- **Zero External CDNs**: System font stack (`"Inter", ui-sans-serif, system-ui, ...`), inline favicon + sidebar SVG mark, and local Lucide-style outline `<svg>` map inside `core.js`.
- **Layout Polish**: `8` KPI cards arrange in a `4×2` desktop grid (`grid-kpi` above `1120px`, `2×4` at `<=1120px`, `1×8` at `<=600px`), `max-width: none` utilizes full desktop width cleanly, and `.brand-sub` wraps freely (`white-space: normal; overflow: visible`) so `"Autonomous execution. Human governance."` is never truncated.

### 8.2 Routing, State, Security & Preferences (`agent/static/js/core.js`)
- **Hash Routing & Browser History**: Routes across all 11 modules via `window.location.hash` (`#/overview`, `#/stories/43`, `#/workspace/43`, `#/workspace/43/details`, `#/executions/28`, etc.), preserving native `Back` / `Forward` history.
- **Client-Side Security Boundaries**:
  - `localStorage` stores **only** non-sensitive UI preferences (`tb-theme` and `tb-sidebar-collapsed`).
  - Operator IDs and tokens (`SCRIPT_APPROVER_TOKEN`, `DEFECT_APPROVER_TOKEN`) are gathered exclusively inside `#operator-dialog` (`<input type="password" autocomplete="off">`), transmitted over request headers (`X-Script-Approver-Token` / `X-Defect-Approver-Token`), and immediately cleared from input fields upon dialog close.
  - All user-supplied or ADO text is escaped via `TB.esc()`. Untrusted ADO story descriptions and acceptance criteria render via `TB.renderRequirementText()`, producing structured proportional HTML (`<h4>`, `<p>`, `<ul><li>`) without injecting raw ADO `<script>` tags or HTML.
- **Why Vanilla Modular JS Was Retained**: Avoiding React/Vue/Angular kept zero `node_modules` frontend build steps, kept Flask Jinja serving instantaneously, preserved compatibility with `tests/test_dashboard_regression_trend.py` (`renderRegressionTrend(items)` inside `dashboard.html`) and `test_dashboard_inline_javascript_parses_cleanly`, and ensured offline resilience.

---

## Chapter 9. Database Architecture

TestBeyond persists state across **19 tables** in `qa_agent.db`, protected by **10 SQLite triggers** (`8` `immutable_%` triggers on core versioning/evidence tables and `2` `append_only_%` triggers on `script_quality_evaluations`).

### 9.1 Entity-Relationship Diagram

```mermaid
erDiagram
    user_stories ||--o{ test_cases : contains
    user_stories ||--o{ generated_scripts : owns
    user_stories ||--o{ execution_runs : scopes
    test_cases ||--o{ generated_scripts : automated_by
    generated_scripts ||--o{ script_versions : snapshots
    generated_scripts ||--o{ recovered_script_sources : preserves
    script_versions ||--o{ script_version_validations : verified_by
    script_versions ||--o{ script_version_approvals : authorized_by
    script_versions ||--o{ script_quality_evaluations : evaluated_by
    execution_runs ||--o{ test_execution_results : records
    execution_runs ||--o| execution_explanations : summarized_by
    script_versions ||--o{ test_execution_results : linked_to
    test_cases ||--o{ test_execution_results : executed_as
    test_execution_results ||--o| failure_analyses : diagnosed_by
    bug_mappings ||--o{ defect_approval_audit : audited_by
    webhook_events }o..|| user_stories : triggers_by_wid
```

### 9.2 Complete Table Catalog & Verified Row Counts (`2026-11-27`)

| Table Name | Primary Key | Key Foreign Keys | Verified Rows | Responsibility & Immutability |
| --- | --- | --- | ---: | --- |
| `webhook_events` | `id` | — | 131 | Idempotent ADO `event_id` store + raw webhook payloads (`payload_json`) |
| `user_stories` | `work_item_id` | — | 10 | Tracked ADO stories (`36–45`), `board_column`, `last_processed_rev`, `ac_hash`, `current_stage` |
| `test_cases` | `id` | `story_id -> user_stories` | 51 | `ado_test_case_id`, `title`, preconditions/test_data/steps JSON, `feasibility_status` |
| `generated_scripts` | `id` | `story_id`, `test_case_id` | 87 | Logical script identity (`51` active in-scope + `36` historical `#777`/`#999`), `current_version_id` |
| `script_versions` | `id` | `script_id -> generated_scripts` | 156 | Immutable content + SHA-256 (`content_hash`), `version_number` — **Protected by `immutable_%` triggers** |
| `script_version_validations` | `id` | `version_id -> script_versions` | 147 | Version/hash-bound compiler + isolated Chromium evidence — **Protected by `immutable_%` triggers** |
| `script_version_approvals` | `id` | `version_id -> script_versions` | 59 | Version/hash-bound `APPROVED` / `REJECTED` / `POLICY_REVOKED` events — **Protected by `immutable_%` triggers** |
| `recovered_script_sources` | `id` | `script_id -> generated_scripts` | 30 | Provenance-tagged recovered legacy sources — **Protected by `immutable_%` triggers** |
| `script_quality_evaluations` | `id` | `script_id`, `version_id` | 148 | Append-only 13-gate JSON ledgers + LLM telemetry — **Protected by `append_only_%` triggers** |
| `execution_runs` | `id` | `story_id -> user_stories` | 28 | Run metadata (`STORY`, `REGRESSION`, `MANUAL`, `RERUN`), counts, `selected_cases`, `duration_ms`, `report_path` |
| `test_execution_results` | `id` | `execution_run_id`, `test_case_id`, `script_version_id` | 306 | Individual test outcomes; `script_version_id` nullable for unlinked historical runs |
| `execution_explanations` | `id` | `execution_run_id` | 13 | Frozen factual explanations & release readiness summaries |
| `failure_analyses` | `id` | `result_id -> test_execution_results` | 4 | 9-category failure diagnosis, severity, priority, `bug_recommended` |
| `bug_mappings` | `id` | — | 4 | Fingerprint-deduplicated defect proposals + published `ado_bug_id` (`Bug #97`) + optimistic `proposal_version` |
| `defect_approval_audit` | `id` | `defect_mapping_id -> bug_mappings` | 7 | Immutable audit trail of `APPROVE`, `EDIT`, `DEFER`, `REJECT`, `CREATE_ATTEMPT`, `CREATE`, `RECONCILE_*` |
| `notifications` | `id` | — | 62 | Persisted execution/approval/defect alerts with `read_at` |
| `audit_logs` | `id` | — | 206 | System lifecycle, policy change, attestation, and execution queue events |
| `llm_configurations` | `id` | — | 0 | Saved BYOLLM providers with Fernet `encrypted_api_key` (env OpenAI fallback used when 0 DB rows) |
| `execution_settings` | `key` | — | 1 | `automation_approval_policy` (`{"mode": "INTELLIGENT", "operator": "qa_reviewer"}`) + optional version attestations |

### 9.3 Logical vs Immutable vs Historical Records (`51` Active vs `36` Historical)
- **Active Execution Scope (`51` scripts across Stories `#36–#45`)**: Defined by `regression_story_ids` in `config/application_context.json`. All `51` scripts have verified `ScriptVersion` snapshots, `VALIDATED` status, and `APPROVED` status (`44` `POLICY` + `7` `HUMAN`).
- **Historical / Out-of-Scope Records (`36` scripts on Stories `#777` [33] and `#999` [3])**: Retained from early framework tests prior to `regression_story_ids` enforcement. All `36` sit in `MANUAL_REVIEW` and are intentionally **never auto-approved or deleted**—keeping audit history intact while Dashboard counters isolate them under **Out-of-Scope / Historical (`36`)**.

### 9.4 Backup, Integrity & Migration Procedures
Migrations live in `agent/database.py` (`init_db`) and are orchestrated safely by `scripts/migrate_script_versions.py`, which checks quiescence (`Running == 0`), writes an exclusive SQLite online backup, runs `PRAGMA integrity_check` (`ok`), initializes schema twice for idempotency, and runs SQL `EXCEPT` set comparisons across every pre-existing table to guarantee zero silent data mutation.

```powershell
# Non-destructive SQLite integrity verification across both databases
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' -c "import sqlite3; print('TestBeyond:', sqlite3.connect('file:qa_agent.db?mode=ro', uri=True).execute('PRAGMA integrity_check').fetchone()); print('ShopEase:', sqlite3.connect(r'file:C:\Bangalore Summit Projects\ShopEase\shopease.db?mode=ro', uri=True).execute('PRAGMA integrity_check').fetchone())"
```

---

# PART III — AI AND AUTONOMOUS QUALITY ENGINEERING

## Chapter 10. AI Architecture and LLM Integration

TestBeyond separates AI reasoning behind explicit, failure-safe provider abstractions so **zero silent provider switching** can occur and deterministic fallbacks preserve system safety when models are unavailable.

### 10.1 Supported vs Unsupported Providers
Verified directly in `agent/services/llm_provider.py` (`LLMProvider.generate`) and `agent/web/dashboard.py` (`llm_settings`):
- **Supported & Implemented**:
  - `openai` — Calls `https://api.openai.com/v1/chat/completions` (or official `openai` SDK `responses.create` for `.env` `OPENAI_API_KEY` fallback in `agent/agent.py`), with strict `json_schema` / `json_object` support.
  - `custom_openai` — Calls `<validated_https_base_url>/chat/completions` with `Bearer` auth for OpenAI-compatible gateways.
  - `ollama` — Calls `<validated_loopback_http_or_https_base_url>/api/generate` (default `http://127.0.0.1:11434`, `"stream": false`, `"format": "json"` when JSON requested).
- **Explicitly Unsupported (Rejected with HTTP `400` / `LLMProviderError`)**:
  - `azure_openai`, `anthropic`/`claude`, and `gemini` adapters are **not implemented** in this installation and cannot be saved via `/api/dashboard/settings/llm`.

### 10.2 Provider Selection, Encryption & Validation
1. **Selection Priority (`_resolve_default_llm_config` / `_resolve_semantic_llm`)**:
   - First checks `llm_configurations` for the row with `is_default = 1`.
   - If present, decrypts `encrypted_api_key` using `Fernet(settings.QA_AGENT_ENCRYPTION_KEY.encode())` (never falls back silently to another vendor if decryption or call fails!).
   - If zero DB configurations are marked default (current baseline: `llm_configurations` has `0` rows), falls back to environment `OPENAI_API_KEY` and `OPENAI_MODEL` (`gpt-4o`).
2. **Endpoint SSRF & Transport Security (`validate_endpoint`)**:
   - Rejects URLs containing username/password credentials, query strings, or URL fragments.
   - Resolves DNS prior to connection and rejects private/non-public IP addresses unless `allow_local=True` (`ollama`) **and** the resolved address is loopback (`127.0.0.1` / `::1`).
   - Enforces `HTTPS` for all remote providers; disables HTTP redirects (`allow_redirects=False`).
3. **Evaluation Caching & Token Telemetry**:
   - Gate 13 (`semantic_llm_quality_review`) caches semantic verdicts by `(version_id, content_hash, policy_version="v2-evidence-gates", llm_used=1)` inside `script_quality_evaluations`, recording `llm_provider_info`, `duration_ms`, and `token_usage_json` (`prompt_tokens`, `completion_tokens`, `total_tokens`) while reusing cached verdicts on unchanged bytes unless `force_llm=True`.
   - Note that TestBeyond transmits story titles, test case descriptions/steps, and truncated script snippets (`[:4500]` chars) to the configured provider when LLM calls are invoked; never store credentials inside test scripts (blocked by Gate 6).

### 10.3 LLM Provider Abstraction Sequence Diagram

```mermaid
sequenceDiagram
    participant Service as Caller (agent.py / quality_evaluation.py / execution_explanations.py)
    participant DB as SQLite (llm_configurations / script_quality_evaluations)
    participant Fernet as Fernet Decryptor (QA_AGENT_ENCRYPTION_KEY)
    participant LP as LLMProvider (validate_endpoint)
    participant API as OpenAI / custom_openai / Ollama

    Service->>DB: Query default LLMConfiguration (is_default=1)
    alt DB row exists
        DB-->>Service: provider, model, base_url, encrypted_api_key
        Service->>Fernet: Decrypt encrypted_api_key
        Fernet-->>Service: plaintext api_key
    else No DB default
        Service->>Service: Use .env OPENAI_API_KEY + OPENAI_MODEL
    end
    Service->>LP: generate(prompt, system_prompt, json_mode=True)
    LP->>LP: validate_endpoint() [no creds/query, HTTPS or local Ollama, public IP check]
    LP->>API: POST /chat/completions or /api/generate (allow_redirects=False)
    alt Valid JSON Response
        API-->>LP: response + usage metrics
        LP-->>Service: JSON payload + token_usage
    else Network/Schema/Auth Failure
        API-->>LP: Error / Timeout / 3xx Redirect
        LP-->>Service: Raise LLMProviderError (no silent switch to another vendor)
        Service->>Service: Deterministic Fallback / Route to MANUAL_REVIEW
    end
```

---

## Chapter 11. Prompt Engineering

Every LLM prompt in TestBeyond is schema-constrained and grounded in persisted requirements or `config/application_context.json`.

### 11.1 Test Case Generation Prompt (`agent/agent.py`)
- **System Prompt (`QA_SYSTEM_PROMPT`)**: Instructs the model as a *"Principal QA Automation Architect and Requirements Engineering Specialist"* enforcing six quality standards:
  1. Atomic single-action steps identifying exact page, control, and input value (rejecting vague steps like *"Enter details"*).
  2. Explicit preconditions and realistic `Required`/`Optional` test data.
  3. Independently verifiable observable expected results.
  4. Scenario coverage across Positive, Negative, Boundary, Validation, BusinessRule, and EdgeCase types.
  5. Strict grounding in the User Story and Acceptance Criteria with `"Explicit Acceptance Criteria"` vs `"Inferred Assumption"` attribution.
- **Structured Output Contract (`TEST_CASE_GENERATION_SCHEMA`)**: Top-level `{"analysis_summary": string, "test_cases": [...]}` with `additionalProperties: false` requiring `id`, `title`, `description`, `type`, `priority`, `source`, `assumptions`, `preconditions`, `test_data`, `steps` (`step_number`, `action`, `expected_result`), and `expected_results`.
- **Fallback**: `_generate_fallback_test_cases()` generates deterministic positive, negative, and boundary templates if the configured provider is unavailable.

### 11.2 Semantic Quality Gate Prompt (`agent/services/quality_evaluation.py` — Gate 13)
- **System Prompt**: `"You are a strict QA security and quality reviewer. Reply only in valid JSON."`
- **User Prompt (Sanitized Structure)**:
  Supplies `ctx_summary` (`application_name`, `routes`, `search_button`, `register_invalid_email_mode`, `password_reset_ttl_seconds`, isolation fixture rules for `/register` & ShopEase card selectors), Story title, Case title, Objective, Traceability Source, Preconditions (`[:8]`), Test Data (`[:8]`), Steps (`[:12]`), and Script source (`[:4500]`).
- **Expected JSON**: `{"aligned": boolean, "assertions_sufficient": boolean, "test_data_safe": boolean, "rationale": string, "gaps": [string]}`. Any malformed response raises `ValueError`, marking Gate 13 `UNVERIFIED` and routing the script to `HUMAN_REVIEW_REQUIRED`.

### 11.3 Execution Explanation Prompt (`agent/services/execution_explanations.py`)
- **Strict Grounding Guard**: `build_explanation()` generates all factual sentences **deterministically** from `summarize_execution()` (`counts`, `failures`, `comparison`, `risks`, `recommendation`). The LLM (`temperature=0, max_tokens=150`) is allowed **only** to return `{"order": [...]}` choosing how to sequence those pre-built verified keys—preventing unverified prose fabrication!

---

## Chapter 12. Test Case Generation

```mermaid
flowchart LR
    ST["ADO User Story (#43)"] --> FETCH["get_user_story() extracts title, rev, AC, Description"]
    FETCH --> HASH["Compute ac_hash (SHA-256) & check idempotency"]
    HASH --> AUTH{"human_authorization == True?"}
    AUTH -->|"False (default safety)"| BLOCK["MANUAL_REVIEW_REQUIRED (no ADO Test Case mutations)"]
    AUTH -->|"True"| LLM["generate_story_test_cases() -> Positive, Negative, Boundary, Rules"]
    LLM --> XML["format_steps_to_xml() -> Microsoft.VSTS.TCM.Steps"]
    XML --> ADO_TC["create_test_case() + link_test_case_to_story()"]
    ADO_TC --> SQL_TC["Persist TestCase row in qa_agent.db"]
```

### Worked Example: Story `#43` (`[QA Agent Demo] Discount Coupon Application`)
From Story `#43`'s acceptance criteria (`SAVE10` 10% at subtotal `>= INR 1,000`, capped at `INR 500`; `INR 999` boundary; invalid/expired codes; single active coupon; removal & no negative total), `qa_agent.db` holds **6 structured Test Cases**:
- **Case `#38` (`ADO #83`)**: *Apply valid SAVE10 discount coupon successfully* (`Acceptance Criteria`, `Automation Ready`)
  - Preconditions: `["User is authenticated and logged in", "User's cart subtotal is >= INR 1,000", "QA Agent demo environment is active and seeded with test data"]`
  - Test Data: `Discount Coupon: SAVE10 (Required)`, `Cart Subtotal: INR 1,000 (Required)`
  - Steps: Step 1 Navigate to Cart (`subtotal INR 1,000`), Step 2 Enter `'SAVE10'`, Step 3 Click `'Apply Coupon'` → `Discount of INR 100 (10% of 1,000) is shown`.
- **Cases `#39–#43` (`ADO #84–#88`)**: Non-qualification at `INR 999`, Invalid/expired coupon (`EXPIRED500`), Duplicate apply prevention, Coupon removal restoring total, Multiple discounts never producing negative total.

---

## Chapter 13. Automation Script Generation

### Generation Flow (`PlaywrightCodeGenerator` in `playwright_generator.py`)
1. **Feasibility Screening (`FeasibilityAnalyzer.evaluate`)**: Scans test case title, XML, and steps for hardware/human triggers (`captcha`, `biometric`, `sms otp`, `smart card`, etc. → `Automation Blocked`), missing reproducible data (`live ssn`, `real bank account` → `Requires Test Data`), or empty/ambiguous steps (`Requires Additional Information`). Eligible cases are classified **`Automatable`**.
2. **Code Synthesis**:
   - First checks `_build_context_workflow_script()`, matching story domain (`registration`, `user login`, `forgot password`, `product search`, `filtering and sorting`, `shopping cart`, `checkout and order placement`, `discount coupon application`, `order history`, `order cancellation`) against `config/application_context.json` routes, labels, test IDs, and deterministic customer setup (`qa-<module>-${Date.now()}-${Math.random()}@shopease.test`).
   - Otherwise falls back to `_build_typescript_code()` (LLM-backed when configured).
3. **Content-Addressed Storage**: Computes SHA-256 `digest` of generated bytes and opens `automation/tests/generated/story_<sid>_case_<cid>_<slug>_<digest>.spec.ts` using exclusive creation (`"x"`), guaranteeing prior versions are never overwritten.
4. **Static Validation (`TypeScriptValidator.validate_script`)**:
   - Rejects `test.skip(` or `test.fixme(`.
   - Verifies `@playwright/test` import, `test(` / `test.describe` definition, balanced `{}`/`()` outside comments/strings.
   - Executes local compiler `automation/node_modules/.bin/tsc(.cmd) --noEmit`. Valid scripts update the `TestCase` to **`Automation Ready`**.

### Representative Generated Script Excerpt (Script `#68` / ADO Case `#83`)
```typescript
/** Context-verified ShopEase coupon workflow. */
import { test, expect } from '@playwright/test';
test("Apply valid SAVE10 discount coupon successfully", async ({ page }) => {
  const email = `qa-coupon-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;
  await page.goto('/register');
  await page.getByLabel('First Name').fill('QA');
  // ... registers unique customer, logs in, adds SAVE1000 item (INR 1,000),
  // applies SAVE10, and asserts Discount INR 100.00 / Total INR 900.00
});
```

---

## Chapter 14. Immutable Script Versioning

```mermaid
stateDiagram-v2
    [*] --> v1_PENDING: Initial generation (snapshot_script)
    v1_PENDING --> v1_VALIDATED: TypeScriptValidator passes (ScriptVersionValidation)
    v1_VALIDATED --> v1_APPROVED: Human or Policy approval (ScriptVersionApproval)
    v1_APPROVED --> v2_PENDING: Replace / Regenerate / Restore (replace_current_script -> new version_number, resets approval_status=MANUAL_REVIEW)
    v1_VALIDATED --> v1_POLICY_REVOKED: Script/Locator/Data failure (revoke_policy_approval_on_failure)
    v1_APPROVED --> v1_APPROVED: Application/Env/Network failure (approval preserved)
```

### Core Guarantees (`agent/services/script_versions.py`)
- **Logical vs Snapshot Identity**: `generated_scripts` represents the logical case script (`current_version_id`), whereas `script_versions` stores every immutable text snapshot with monotonic `(script_id, version_number)` and SHA-256 `content_hash`. Database triggers (`immutable_script_versions_update`/`delete`, `immutable_script_version_validations_*`, `immutable_script_version_approvals_*`, `immutable_recovered_script_sources_*`) reject `UPDATE`/`DELETE` at the SQLite level.
- **Zero-Drift Execution Check (`authorized_version`)**: Before staging a script for Chromium, TestBeyond verifies: (1) `script.approval_status == 'APPROVED'`, (2) `script.validation_status == 'VALIDATED'`, (3) current `ScriptVersion` exists and matches `script.script_content`, (4) on-disk bytes match `version.content` and SHA-256 matches `version.content_hash`, (5) `ScriptVersionValidation` confirms `VALIDATED` for that exact version/hash, and (6) `ScriptVersionApproval` confirms `APPROVED` for that exact version/hash.
- **Safe Restoration (`restore_script_version`)**: Restoring version `N` creates a **brand-new `version_number = M > N`** marked `PENDING` / `MANUAL_REVIEW`, requiring fresh validation and review rather than silently reactivating old approvals.

---

## Chapter 15. Quality Evaluation Gates

TestBeyond evaluates every candidate `ScriptVersion` across **13 objective gates** in `agent/services/quality_evaluation.py` (`POLICY_VERSION = "v2-evidence-gates"`).

```mermaid
flowchart LR
    SV["Current ScriptVersion + Disk Bytes"] --> G1_6["Gates 1–6: Blocking Integrity & Safety Checks"]
    G1_6 -->|"Any blocking failure"| OUT_B["BLOCKED"]
    G1_6 -->|"Pass"| G7_11["Gates 7–11: Context, Traceability, Assertions & Isolation"]
    G7_11 --> G12["Gate 12: Exact-Version Chromium Evidence (168h freshness)"]
    G12 --> G13["Gate 13: Semantic LLM Review (Cached by version_id + hash)"]
    G12 & G13 --> EVAL{"Any FAILED or UNVERIFIED?"}
    EVAL -->|"Yes"| OUT_H["HUMAN_REVIEW_REQUIRED"]
    EVAL -->|"0 Failed, 0 Unverified"| OUT_E["ELIGIBLE_FOR_POLICY_APPROVAL"]
```

### Complete 13-Gate Specification (`agent/services/quality_evaluation.py`)

| # | Exact Gate Name (`gate_id`) | Method | Blocking? | Pass Criteria | Failure / Unverified Effect & Dashboard Location |
| --: | --- | --- | :---: | --- | --- |
| **1** | **Source & hash integrity** (`source_hash_integrity`) | Deterministic | **Yes** | `version`, `script.script_content`, and on-disk file share identical bytes & SHA-256 | Missing file / hash mismatch -> **`BLOCKED`** (Automation Studio / Approval Center) |
| **2** | **Static validation & TypeScript check** (`static_and_typescript_validation`) | Deterministic | When failed | `VALIDATED`, `_version_validated()`, `structural_checks == passed`, `typescript_compilation == passed`, no `test.skip`/`test.fixme`/`TODO` | Failed/placeholder -> **`BLOCKED`**; missing validation -> **`UNVERIFIED`** (`HUMAN_REVIEW_REQUIRED`) |
| **3** | **Unresolved validation blockers** (`unresolved_validation_blockers`) | Deterministic | Conditional | Case not in blocked feasibility statuses, no `validation_errors`, not `REJECTED` | Blocked feasibility / validation error -> **`BLOCKED`**; `PENDING` or `REJECTED` -> `HUMAN_REVIEW_REQUIRED` |
| **4** | **Environment & target restrictions** (`environment_restrictions`) | Deterministic | **Yes** | `validate_execution_target()` passes (loopback or `TRUSTED_TEST_BASE_URLS`, non-prod env) | Prod URL / `unapproved` env / untrusted non-loopback -> **`BLOCKED`** |
| **5** | **Unsafe or destructive operations** (`unsafe_or_destructive_operations`) | Deterministic | **Yes** | No `/reset-demo`, shared accounts (`registered_user@test.com`, `qa.customer@shopease.test`, `jane.doe@example.com`), `child_process`, `fs.write`, `eval`, external `http(s)://`, `DROP TABLE` | Unsafe pattern -> **`BLOCKED`** |
| **6** | **Credential & sensitive data handling** (`credential_and_sensitive_data_handling`) | Deterministic | **Yes** | No env secret names, `Bearer `, `sk-`, `ghp_`, `AIza`, `AKIA`, `process.env`, `.env` strings | Secret leak pattern -> **`BLOCKED`** |
| **7** | **Application context support** (`application_context_support`) | Deterministic | No | Static `/routes` exist in `application_context.json` & `_workflow_supported_for_story` is `True` | Undeclared route / unsupported workflow -> `FAILED` (`HUMAN_REVIEW_REQUIRED`); unmapped -> `UNVERIFIED` |
| **8** | **Acceptance criteria → test case traceability** (`acceptance_criteria_to_case_traceability`) | Deterministic | No | Parent story/case match, title/objective non-empty, source not `inferred assumption`, structured steps complete | Missing AC link -> `FAILED` (`HUMAN_REVIEW_REQUIRED`) |
| **9** | **Test case → script traceability** (`case_to_script_traceability`) | Deterministic | No | Domain keyword overlap >= 40% of case title tokens + Playwright `test(` block present | Low keyword alignment -> `FAILED` (`HUMAN_REVIEW_REQUIRED`) |
| **10** | **Business assertion completeness** (`business_assertion_completeness`) | Deterministic | No | >= 1 meaningful assertion (`toHaveText`, `toContainText`, `toBeVisible`, `toHaveURL`, etc.); rejects trivial `expect(true).toBe(true)` & `locator('body').toBeVisible` | Missing/trivial assertions -> `FAILED` (`HUMAN_REVIEW_REQUIRED`) |
| **11** | **Test data isolation & cleanup** (`test_data_isolation_and_cleanup`) | Deterministic | No | `/register` uses `Date.now()`/`Math.random()`; `"Place Order"` or `/demo/fixtures/order` uses `finally` cleanup | Shared data / missing `finally` -> `FAILED` (`HUMAN_REVIEW_REQUIRED`) |
| **12** | **Exact-version Chromium execution & freshness** (`exact_version_chromium_execution`) | Evidence-Hash Verification | When script/unknown failure | No blocking failed results for `version_id` AND (`Passed` live run OR hash-verified isolated Chromium report for local-demo) within `168 h` (`>= version.created_at - 10s`). Excludes `Application defect`, `Environment failure`, `Network or infrastructure issue`. | Blocking failure -> **`BLOCKED`**; stale (`>168h`) / absent -> `UNVERIFIED` (`HUMAN_REVIEW_REQUIRED`) |
| **13** | **Semantic LLM quality review** (`semantic_llm_quality_review`) | LLM (cached) | No | Cached or live LLM returns `aligned && assertions_sufficient && test_data_safe` | Gap flagged -> `FAILED`; unavailable/not yet run -> `UNVERIFIED` (`HUMAN_REVIEW_REQUIRED`) |

### Distinction Between Validation, Eligibility, and Authorization
- **Technical Validation (`VALIDATED`)**: Static TypeScript syntax and `tsc --noEmit` check passed (`TypeScriptValidator`). Does not verify requirements coverage or safety.
- **Quality Eligibility (`ELIGIBLE_FOR_POLICY_APPROVAL`)**: Evaluation readout across all 13 gates (`evaluate_script_version_quality`). Read-only evaluation **never grants approval by itself**.
- **Execution Authorization (`APPROVED` via `HUMAN` or `POLICY`)**: Written `ScriptVersionApproval` decision binding exact `version_id` and `content_hash`. Only authorized versions can drive Chromium.

---

## Chapter 16. Approval Policies

TestBeyond supports three mutually exclusive automation approval policy modes persisted in `execution_settings` (`key = 'automation_approval_policy'`). **Policy changes require `SCRIPT_APPROVER_ID`, `X-Script-Approver-Token`, explicit confirmation, and a written audit reason.**

| Policy Dimension | `MANUAL` (Default on Fresh DB) | `INTELLIGENT` (**Active Live Mode**) | `AUTONOMOUS` |
| --- | --- | --- | --- |
| **13-Gate Evaluation** | Evaluates eligibility for human guidance | Evaluates all 13 gates; persists append-only ledger | Evaluates all 13 gates; persists append-only ledger |
| **Human Authorization** | Always required for every script version | Available anytime (`7` human-approved in baseline) | Available anytime; human overrides honored |
| **Policy Authorization** | Disabled (`0` auto-approvals) | Automatically approves exact version when all 13 gates pass (`44` policy-approved) | Automatically approves exact version when all 13 gates pass |
| **Execution Queueing** | Manual (Story Workspace / Approval / Rerun) or `QA` webhook on existing human-approved scripts | Manual execution or `QA`/`QA Done` webhook on authorized scripts | Automatically queues `STORY` execution right after policy approval on Code Review/validation in trusted non-prod targets |
| **Non-Prod Restrictions** | Mandatory (`validate_execution_target`) | Mandatory (`validate_execution_target`) | Mandatory (`validate_execution_target`) |
| **Defect Approval & ADO Bugs** | **Strictly Human (`DEFECT_APPROVER_ID`/`TOKEN`)** | **Strictly Human (`DEFECT_APPROVER_ID`/`TOKEN`)** | **Strictly Human (`DEFECT_APPROVER_ID`/`TOKEN`)** |
| **Audit Attribution** | Human `actor` ID on every decision | `policy:INTELLIGENT` in `script_version_approvals` + `qa_reviewer` policy owner in `AuditLog` | `policy:AUTONOMOUS` + operator in `AuditLog` |
| **On Failure (`revoke_policy_approval_on_failure`)** | N/A | Policy approval revoked on Locator/Automation/Data/Unknown failures; **preserved** on `Application defect`, `Environment failure`, `Network or infrastructure issue` | Same classification-aware preservation/revocation |
| **Version Change** | Resets to `MANUAL_REVIEW` | Resets to `MANUAL_REVIEW` until re-validated & re-evaluated | Resets to `MANUAL_REVIEW` until re-validated & re-evaluated |

> **Live vs Isolated Verification Note:** `INTELLIGENT` mode is **live-verified** on TestBeyond (`51/51` scoped scripts approved: `44` policy + `7` human). `AUTONOMOUS` mode webhook auto-queueing is verified in **isolated/integration tests** (`tests/test_autonomous_policy_integration.py`) and has not been enabled on the live operational instance. Switching back to `MANUAL` via `reconcile_policy_approvals()` revokes active policy approvals while preserving `HUMAN` approvals.

---

# PART IV — AZURE DEVOPS AND EXECUTION WORKFLOWS

## Chapter 17. Azure DevOps Integration

TestBeyond integrates with Azure DevOps Services (`https://dev.azure.com/{AZURE_DEVOPS_ORG}/{AZURE_DEVOPS_PROJECT}/_apis`, `api-version=7.1`) across four focused modules in `agent/azure_devops/`.

### 17.1 Authentication, Permissions & Networking (`client.py`)
- **Authentication**: HTTP Basic authentication with empty username and `:<AZURE_DEVOPS_PAT>` base64-encoded (`_auth_header`).
- **Required PAT Scopes (Based on Actual API Calls)**:
  - **Work Items (`Read, Write, & Manage`)**: `GET wit/workitems/{id}`, batch `GET wit/workitems?ids=...`, `POST wit/workitems/$Test Case`, `POST wit/workitems/$Bug`, `PATCH wit/workitems/{id}` (link creation), `POST wit/wiql`, `POST wit/attachments`.
  - **Test Management (`Read`)** (only if future `PUBLISH_ADO_RESULTS` is extended; current MVP keeps `PUBLISH_ADO_RESULTS=false`).
- **Windows IPv4 Patch & Retry Policy**: `client.py` overrides `socket.getaddrinfo` to force `socket.AF_INET` (preventing Windows IPv6 DNS hangs against `dev.azure.com`). Retries (`max_retries=3`) apply **strictly** to idempotent read methods (`GET`, `HEAD`, `OPTIONS`); write requests (`POST`, `PATCH`) enforce `max_retries=1` so network timeouts never create duplicate ADO work items.

### 17.2 Work Item, Test Case & Bug Operations
- **User Story Retrieval (`work_items.py`)**: `get_user_story()` fetches work item `rev`, `System.Title`, `System.State`, Kanban column (`System.BoardColumn` / custom `Kanban.Column`), HTML `Description` & `AcceptanceCriteria`, and `TestedBy`/`Hierarchy` relation IDs.
- **Test Case Creation (`test_cases.py`)**: Converts JSON steps into `Microsoft.VSTS.TCM.Steps` XML (`format_steps_to_xml`), builds HTML `System.Description` (`Objective`, `Preconditions`, `Test Data`, `Assumptions`, `Traceability`), and links via `Microsoft.VSTS.Common.TestedBy-Forward`. Requires `human_authorization=True`.
- **Bug Creation & Verification (`bugs.py`, `defect_builder.py`)**: Uploads up to 10 MiB binary artifacts (`Screenshot`, `Trace Zip`, `Error Context`, `Results JSON`) via `POST wit/attachments`, patches a `$Bug` with `System.Title`, `Microsoft.VSTS.TCM.ReproSteps`, `Microsoft.VSTS.TCM.SystemInfo`, `System.Description`, `Microsoft.VSTS.Common.Severity` (`1 - Critical`..`4 - Low`), `Microsoft.VSTS.Common.Priority` (`1`–`4`), `AttachedFile` relations, and `System.LinkTypes.Related` links to Story + Test Case, then re-fetches (`verify_persisted_work_item`) to confirm persisted attachments and links.
- **Read-Only Live Metadata Sync (`dashboard.py`)**: `GET /api/dashboard/stories/live-metadata?refresh=1` performs a batch `GET wit/workitems?ids=...&api-version=7.1`, populating `_LIVE_ADO_META_CACHE` without altering ADO state or triggering orchestrator workflows.

---

## Chapter 18. Webhooks and Event-Driven Orchestration

TestBeyond reacts to **human-initiated** Kanban column transitions: **`New → DEV → Code Review → QA → QA Done → Closed`**. It distinguishes **Kanban column** (`System.BoardColumn`) from **work-item state** (`System.State`, e.g., `Active` vs `Resolved`) and **never** programmatically moves stories across columns during normal operation or product demonstrations.

### 18.1 Webhook Lifecycle & Orchestration Diagrams

#### Diagram 6: Azure DevOps Webhook Lifecycle
```mermaid
sequenceDiagram
    participant Human as Human User in ADO Board
    participant ADO as Azure DevOps Service Hooks
    participant Ngrok as ngrok Tunnel
    participant WH as webhook.py (/api/webhooks/azure-devops)
    participant DB as qa_agent.db
    participant Pool as ThreadPoolExecutor(4)

    Human->>ADO: Drag Story (e.g. Code Review / QA / QA Done)
    ADO->>Ngrok: HTTPS POST workitem.updated + Secret
    Ngrok->>WH: HTTP POST localhost:8000
    WH->>WH: hmac.compare_digest(WEBHOOK_SECRET)
    WH->>DB: Check duplicate WebhookEvent.event_id
    alt Duplicate event_id
        WH-->>ADO: HTTP 200 DUPLICATE_SKIPPED
    else New event
        WH->>DB: Insert WebhookEvent (status="RECEIVED")
        WH->>WH: Inspect System.BoardColumn trigger
        alt Unsupported column (e.g. New / DEV)
            WH-->>ADO: HTTP 200 IGNORED
        else Code Review / QA / QA Done
            WH->>Pool: Submit _async_process_event(wid, col, rev)
            WH-->>ADO: HTTP 202 ACCEPTED
        end
    end
```

#### Diagram 7: Code Review Generation Workflow
```mermaid
sequenceDiagram
    participant Pool as Async Worker
    participant Orch as WorkflowOrchestrator.handle_code_review
    participant ADO as AzureDevOpsClient
    participant DB as qa_agent.db
    participant AI as generate_story_test_cases + PlaywrightCodeGenerator
    participant Pol as Policy Engine

    Pool->>Orch: handle_code_review(wid, rev)
    Orch->>ADO: get_user_story(wid) -> ac_hash
    Orch->>DB: Check existing_story.ac_hash & current_stage
    alt Identical ac_hash already processed
        Orch->>DB: AuditLog SKIPPED_DUPLICATE
    else New/changed AC & human_authorization==True
        Orch->>DB: Upsert UserStory (board_column, last_processed_rev, CASES_CREATED)
        Orch->>AI: Generate structured cases & link in ADO + DB
        Orch->>AI: _generate_automation() -> TS spec + TypeScriptValidator + snapshot_script
        Orch->>Pol: apply_configured_policy()
    end
```

#### Diagram 8: QA Execution Workflow
```mermaid
sequenceDiagram
    participant Pool as Async Worker
    participant Orch as WorkflowOrchestrator.handle_qa
    participant DB as qa_agent.db
    participant Exec as PlaywrightExecutionService

    Pool->>Orch: handle_qa(wid, rev)
    Orch->>DB: Load UserStory & check GeneratedScript count
    alt Missing scripts
        Orch->>Orch: _generate_automation(db, wid) [NO duplicate cases]
    end
    alt AUTO_EXECUTE_QA == true
        Orch->>Exec: queue(wid, "STORY")
        Orch->>DB: UserStory.current_stage = "QA_EXECUTION_QUEUED"
        Orch->>DB: AuditLog QA QUEUED
    else AUTO_EXECUTE_QA == false
        Orch-->>Pool: MANUAL_REVIEW_REQUIRED
    end
```

#### Diagram 9: QA Done Regression Workflow
```mermaid
sequenceDiagram
    participant Pool as Async Worker
    participant Orch as WorkflowOrchestrator.handle_qa_done
    participant DB as qa_agent.db
    participant Exec as PlaywrightExecutionService

    Pool->>Orch: handle_qa_done(wid, rev)
    alt AUTO_EXECUTE_REGRESSION == true
        Orch->>Exec: queue(wid, "REGRESSION") [Scoped to regression_story_ids]
        Orch->>DB: AuditLog QA_DONE QUEUED
    else AUTO_EXECUTE_REGRESSION == false
        Orch->>Orch: Fallback generation & static validation ONLY
    end
```

### 18.2 Historical Local Metadata Behavior vs Live Sync
In `orchestrator.py`, `handle_code_review` initially wrote `board_column` and `last_processed_rev` (`Code Review` / `rev 2`), whereas `handle_qa` and `handle_qa_done` updated `current_stage` (`QA_EXECUTION_QUEUED` / `AUTOMATION_READY`) without overwriting `UserStory.board_column` or `last_processed_rev`—while `webhook_events` appended every incoming payload (`#130–#134`, showing Story `#43` reached `rev 6` in `QA`). TestBeyond resolves this cleanly in the UI via `GET /api/dashboard/stories/live-metadata` + `stage_is_historical` labeling, preserving historical audit records while showing live ADO column (`QA`) and revision (`6`).

---

## Chapter 19. Execution Engine

`PlaywrightExecutionService` (`agent/services/execution.py`) runs authorized Playwright tests in a background daemon thread serialized via `_run_lock`.

### 19.1 Execution Modes
- **`STORY`**: Runs all eligible validated + approved scripts belonging to one `story_id`.
- **`REGRESSION`**: Strictly filters scripts whose `story_id` is listed in `config/application_context.json` `regression_story_ids` (`[36..45]`).
- **`MANUAL`**: Runs a specific operator-selected subset of approved scripts (`selected_script_ids`) triggered from Story Workspace (`POST /api/dashboard/stories/<id>/execute`).
- **`RERUN`**: Re-executes `all`, `failed`, `selected`, or `module` subsets of a completed run (`POST /api/dashboard/executions/<id>/rerun`).

### 19.2 Safety, Staging & Playwright Execution Lifecycle

```mermaid
flowchart TB
    REQ["queue(story_id, execution_type, script_ids)"] --> INS["Create ExecutionRun(status='Queued') + Notification -> db.commit()"]
    INS --> LOCK["Acquire _run_lock (serialized per process)"]
    LOCK --> CLAIM["Atomic UPDATE status='Running' + db.commit() (releases SQLite write lock)"]
    CLAIM --> TGT{"validate_execution_target()"}
    TGT -->|"Prod / Unapproved / Untrusted"| FAIL_ENV["Mark Blocked + Notification"]
    TGT -->|"Approved non-prod"| ELIG["_eligible_scripts() + authorized_version() (SHA-256 disk == DB == approval)"]
    ELIG -->|"0 scripts eligible"| FAIL_NO["Mark Blocked"]
    ELIG -->|"Authorized versions found"| STAGE["Copy bytes to automation/execution-artifacts/run-<id>-<key>/staged-tests/"]
    STAGE --> SUB["Run subprocess: npx playwright test (QA_AGENT_STAGED_RUN=1, PLAYWRIGHT_BROWSERS_PATH)"]
    SUB --> PARSE["Parse results.json, store TestExecutionResult + script_version_id + screenshots/traces"]
    PARSE --> FA["Run analyze_failure() + BugMapping deduplication + classification-aware policy check"]
    FA --> REP["persist_execution_explanation() + Final Status & Notification"]
```

### 19.3 Restart Recovery & Cancellation Limits
- On application startup (`create_app()`), `mark_interrupted_runs()` finds any leftover `Queued` or `Running` run, marks it `Infrastructure Error` (`Interrupted by service restart`), and posts a `Notification`.
- `/api/dashboard/executions/<id>/cancel` cancels `Queued` runs atomically (`cancel_requested = 1`). Once Playwright `subprocess.run` is active (`Running`), it cannot be aborted mid-flight via the API and completes to a terminal state.

---

## Chapter 20. Independent Story Execution

Story Workspace (`POST /api/dashboard/stories/<int:story_id>/execute` + `agent/static/js/modules_operations.js`) decouples story testing from Azure DevOps Kanban moves.

```mermaid
sequenceDiagram
    participant QA as Operator in Story Workspace
    participant UI as modules_operations.js (#/workspace/43)
    participant API as dashboard.py (/stories/43/execute)
    participant Auth as SCRIPT_APPROVER_ID/TOKEN
    participant Exec as PlaywrightExecutionService

    QA->>UI: Open Story #43 (defaults to 2. Test Cases & Execution)
    QA->>UI: Click Execute Story OR check cases -> Execute Selected
    UI->>QA: Open masked #operator-dialog (ID + Token + Confirm)
    QA->>UI: Submit credentials + confirmation
    UI->>API: POST /api/dashboard/stories/43/execute (test_case_ids optional)
    API->>Auth: hmac.compare_digest(ID, Token) + confirm===true
    API->>API: Check validate_execution_target() + no active Queued/Running for Story #43 (409)
    API->>API: Verify authorized_version() per requested script
    API->>Exec: queue(43, "MANUAL" or "STORY", selected_script_ids)
    API-->>UI: HTTP 202 QUEUED {execution_run_id}
    UI->>UI: Poll every 3.5s -> render inline results & artifacts
```

- **Key Guarantees**: Selecting `test_case_ids` produces `execution_type = "MANUAL"`; running all approved cases produces `execution_type = "STORY"`. Duplicate active runs for the same story return `HTTP 409`. Azure DevOps columns and states remain untouched.

---

## Chapter 21. Regression Testing and Comparison

- **Regression Scope**: Controlled solely by `regression_story_ids` (`[36, 37, 38, 39, 40, 41, 42, 43, 44, 45]`) in `config/application_context.json` (`51` cases, `51` approved scripts). Never silently absorbs unrelated tracked or historical stories (`#777`, `#999`).
- **Pass Rate & Coverage Formulas (`execution_reporting.py`)**:
  - `pass_rate = round(100 * passed / (passed + failed_or_timed_out), 2)` (excludes skipped/blocked from denominator, while separately reporting them).
  - `coverage = round(100 * distinct_executed_version_linked_cases / total_scoped_cases, 2)`.
  - Zero-test historical runs (`#1–#8, #10, #12–#15`, where `total_tests == 0`) are labeled `0 executed tests (setup/blocked — no test failures)` so they are never confused with test-case assertion failures.
- **Run Comparison (`GET /api/dashboard/executions/<id>/compare/<other_id>`)**: Classifies only exact matching `(test_case_id, script_version_id)` pairs into `newly_failed`, `fixed`, and `persistent_failures`. Cases lacking `script_version_id` or modified to new script versions are excluded with an explicit disclosure note rather than guessed.

```mermaid
flowchart LR
    R18["Run #18: Story #43 (2P / 4F — SAVE10 5% defect)"] -->|"Fix applied + Rerun failed (Run #27)"| R27["Run #27: 4/4 Passed (RERUN — 4 fixed, 0 persistent)"]
    R26["Run #26: Story #43 (6/6 Passed — Full Story)"] --> R28["Run #28: Full Regression (51/51 Passed — 35.63s)"]
```

---

## Chapter 22. Failure Classification and Analysis

`agent/services/failure_analysis.py` classifies failed/timed-out Playwright results deterministically before any LLM involvement:

```mermaid
flowchart TD
    ERR["Playwright Error + Stack Trace"] --> NET{"net:: / econnrefused / dns?"}
    NET -->|"Yes"| C1["Network or infrastructure issue"]
    NET -->|"No"| LOC{"strict mode / locator resolved to 0?"}
    LOC -->|"Yes"| C2["Locator issue"]
    LOC -->|"No"| AUTH{"unauthorized / login / authentication?"}
    AUTH -->|"Yes"| C3["Authentication issue"]
    AUTH -->|"No"| ASS{"Expected: & Received: extracted?"}
    ASS -->|"Yes"| C4["Application defect (bug_recommended=1)"]
    ASS -->|"No"| DATA{"fixture stock / test data / insufficient stock?"}
    DATA -->|"Yes"| C5["Test-data issue"]
    DATA -->|"No"| ENV{"502/503/504 / Internal Server Error / browser closed?"}
    ENV -->|"Yes"| C6["Environment failure"]
    ENV -->|"No"| AUTO{"TypeError / ReferenceError / SyntaxError?"}
    AUTO -->|"Yes"| C7["Automation defect"]
    AUTO -->|"No"| FLK{"retry_count > 0?"}
    FLK -->|"Yes"| C8["Flaky test"]
    FLK -->|"No"| FALL["Timeout -> Network | locator -> Locator | else Unknown failure"]
```

### Classification-Aware Approval Preservation (`should_revoke_script_approval`)
- **Non-Script Failures (Approval Preserved)**: `Application defect`, `Environment failure`, and `Network or infrastructure issue`. When a validated Playwright script catches an `Application defect` (like the `SAVE10` 5% calculation bug), the test script worked as designed—revoking its approval would break release verification!
- **Script / Data / Unknown Failures (Policy Approval Revoked)**: `Locator issue`, `Automation defect`, `Test-data issue`, `Authentication issue`, `Flaky test`, `Unknown failure`, or `None` trigger `revoke_policy_approval_on_failure()`, returning policy-approved scripts to `MANUAL_REVIEW`.

---

## Chapter 23. Defect Management

### 23.1 Complete Defect Lifecycle & Traceability

```mermaid
flowchart LR
    F["Playwright Assertion Failure"] --> FA["FailureAnalysis (Application defect)"]
    FA --> FP["failure_fingerprint() deduplication"]
    FP --> BM["BugMapping (status=PENDING_APPROVAL, proposal_version=1)"]
    BM -->|"Human Edit"| ED["proposal_version + 1 + DefectApprovalAudit(EDIT)"]
    BM -->|"Human Reject / Defer"| RJ["REJECTED / DEFERRED"]
    BM -->|"Human Approve (DEFECT_APPROVER_ID/TOKEN)"| CL["Claim row: APPROVED_CREATING"]
    CL --> ATT["DefectApprovalAudit(CREATE_ATTEMPT) -> CREATE_SENT"]
    ATT --> UP["Upload Attachments + POST wit/workitems/$Bug"]
    UP -->|"Success"| VER["verify_persisted_work_item() -> CREATED (ado_bug_id)"]
    UP -->|"4xx ADO Rejection"| REJ["Audit CREATE_REJECTED -> Reset PENDING_APPROVAL"]
    UP -->|"5xx/Timeout Uncertain"| REC["Requires Human /reconcile (NOT_CREATED or LINK_EXISTING)"]
```

### 23.2 Worked Case Study: Controlled `SAVE10` Defect → ADO Bug `#97`
1. **Failure Trigger (`Run #18`, `2026-11-26`)**: Under a controlled local ShopEase coupon change (`5%` instead of `10%`), a human transitioned Story `#43` from `QA Done` → `QA`. Webhook `#132` queued Run `#18`: **2 passed** (`#84`, `#85`) and **4 failed** (`#83`, `#86`, `#87`, `#88`), e.g., Case `#83` expected Discount `₹100.00` / Total `₹900.00` and received `₹50.00` / `₹950.00`.
2. **Proposals Created**: TestBeyond generated **4 deduplicated proposals** in `bug_mappings` (`#1` Case 42/87, `#2` Case 38/83, `#3` Case 43/88, `#4` Case 41/86) with screenshots, Playwright trace archives, and `Application defect` classifications while preserving Story `#43` script approvals.
3. **Human Authorization & Bug `#97`**: An authorized Defect Reviewer approved **Proposal `#2`**, publishing **Azure DevOps Bug `#97`** (*"SAVE10 coupon applies 5% discount instead of the expected 10%"*, `Severity: 3 - Medium`, `Priority: 2`, state `New`), verified with `Microsoft.VSTS.TCM.ReproSteps`, `SystemInfo`, `Description`, `2` Related work-item links (Story `#43` + Case `#83`), and `4` attached files (`run-18-result-70-test-failed-1.png`, `trace.zip`, `error-context.md`, `results.json`).
4. **Why Proposals `#1`, `#3`, `#4` Remain Pending**: Each of the 4 assertions failed on a different test case string, producing distinct fingerprints. Rather than auto-suppressing them silently, TestBeyond leaves `#1`, `#3`, and `#4` in `PENDING_APPROVAL` for human triage (duplicate rejection or deferral) so **zero duplicate ADO bugs** (`WIQL: [97]`) are created.
5. **Fix & Verification**: After restoring `min(total//10, 50000)` in `ShopEase/app.py`, reruns **`Run #19`** (`6/6`), **`Run #27`** (`4/4` failed-only rerun of Run `#18`), and regressions **`Run #20`, `#22`, `#24`, `#28`** (`51/51`) all passed. Note that **Bug `#97` remains intentionally preserved in ADO** (TestBeyond never auto-closes ADO bugs).

---

# PART V — GOVERNANCE, SECURITY AND OPERATIONS

## Chapter 24. Human Governance and Audit Trails

TestBeyond implements **"Autonomous execution. Human governance."** through strict separation of duties across operator roles, version/hash binding, and immutable audit ledgers.

### 24.1 Operator Roles & Authorization Boundaries

| Role / Credential Pair | Environment Variables | Authorized Actions | Strictly Prohibited Without Explicit Auth |
| --- | --- | --- | --- |
| **Script Operator / Reviewer** | `SCRIPT_APPROVER_ID` + `SCRIPT_APPROVER_TOKEN` | Approve/reject/request-regeneration of exact script version; record version attestations; validate/restore scripts; change approval policy (`MANUAL`/`INTELLIGENT`/`AUTONOMOUS`); queue Story Workspace / Rerun / Cancel runs. | Publishing ADO Bugs, moving ADO story columns, weakening validation gates. |
| **Defect Reviewer** | `DEFECT_APPROVER_ID` + `DEFECT_APPROVER_TOKEN` | Edit, defer, reject, approve & publish ADO Bug, or reconcile uncertain ADO defect outcomes. | Approving automation scripts or changing automation policy modes. |
| **Webhook Caller** | `WEBHOOK_SECRET` | Deliver `workitem.updated` notifications to `/api/webhooks/azure-devops`. | Accessing `/api/dashboard/*` or approving scripts/defects. |

### 24.2 Valid Autonomous Actions vs Prohibited Actions
- **Valid Autonomous Actions (`INTELLIGENT` / `AUTONOMOUS`):** Evaluating 13 objective quality gates, caching Gate 13 verdicts, authorizing an exact SHA-256 `ScriptVersion` under `policy:INTELLIGENT` when all 13 gates pass, running approved scripts against non-production `TEST_BASE_URL`, classifying failures, and drafting `PENDING_APPROVAL` defect proposals.
- **Strictly Prohibited Autonomous Actions (Require Human Authorization):**
  1. Moving Azure DevOps user stories between Kanban columns (`New`, `DEV`, `Code Review`, `QA`, `QA Done`).
  2. Publishing, editing, or closing Azure DevOps `Bug` work items automatically.
  3. Creating new Azure DevOps `Test Case` work items without `human_authorization=True`.
  4. Executing any unvalidated, rejected, modified, or shared-reset script.
  5. Executing Playwright against production-labeled URLs or `TEST_ENVIRONMENT=unapproved`.
  6. Substituting automation pass status for human release sign-off.

### 24.3 Human vs Machine Attribution
Every decision distinguishes human vs policy actors:
- `script_version_approvals.actor`: `'qa_reviewer'` (`HUMAN`) vs `'policy:INTELLIGENT'` (`POLICY`).
- `audit_logs`: Records `stage`, `status`, human/policy attribution, exact `version_id`, `content_hash`, and written justification strings.
- `defect_approval_audit`: Logs `proposal_version`, `action` (`APPROVE`, `EDIT`, `DEFER`, `REJECT`, `CREATE_ATTEMPT`, `CREATE`, `CREATE_REJECTED`, `RECONCILE_NOT_CREATED`, `RECONCILE_LINKED`), `from_status` → `to_status`, `actor`, and `reason`.

---

## Chapter 25. Security Architecture

```mermaid
flowchart LR
    subgraph Inbound["Inbound HTTP Controls"]
        W["POST /api/webhooks/azure-devops"] -->|"hmac.compare_digest(WEBHOOK_SECRET)"| W_OK["Accepted 202 / Ignored 200"]
        D["/ & /api/dashboard/*"] -->|"X-Forwarded-For / ngrok-free.dev / non-loopback"| D_CHK{"X-Dashboard-Token?"}
        D_CHK -->|"Missing (default)"| D403["HTTP 403 Forbidden"]
    end

    subgraph Runtime["Backend & Runner Controls"]
        PW_EXEC["Execution Staging"] -->|"validate_execution_target() + resolve_relocated_path()"| SANDBOX["Restricted Env + Automation Root Only"]
        LLM_SEC["BYOLLM Storage & Dispatch"] -->|"Fernet Encrypt + validate_endpoint() DNS Check + No Redirects"| LLM_EXT["HTTPS OpenAI / Loopback Ollama"]
        DEF_SEC["Defect Artifacts & HTML Reports"] -->|"redact_secrets() + strip_ansi() + send_file(as_attachment=True)"| SAFE_DL["No Origin HTML Execution / No Secret Leaks"]
    end
```

### 25.1 Implemented Security Controls & Code Locations
1. **Localhost & Reverse-Proxy Dashboard Guard (`dashboard.py: protect_public_dashboard`)**: Any request carrying `X-Forwarded-For`, using an `ngrok-free.dev` host, or originating outside `127.0.0.1`/`::1` receives `HTTP 403` unless `DASHBOARD_ACCESS_TOKEN` is configured and matched via `hmac.compare_digest`.
2. **Webhook Secret Verification (`webhook.py`)**: Constant-time comparison (`hmac.compare_digest`) against `WEBHOOK_SECRET`; rejects unauthenticated hooks with `HTTP 401`.
3. **Separate Operator Authentication (`dashboard.py`)**: Script (`X-Script-Approver-Token`) and defect (`X-Defect-Approver-Token`) endpoints require separate configured operator IDs, header tokens, and explicit `confirm: true`.
4. **Non-Production Execution Guard (`execution.py: validate_execution_target`)**: Blocks `TEST_ENVIRONMENT=unapproved`, `prod*` environments, hosts containing `.prod.`/`.production.`, embedded URL credentials/queries/fragments, and non-loopback hosts omitted from `TRUSTED_TEST_BASE_URLS`.
5. **Path Traversal & Relocation Guards (`config.py: resolve_relocated_path`, `dashboard.py: _safe_run_artifact_directory`)**: Ensures script files reside strictly inside `automation/` and artifact downloads resolve inside `automation/execution-artifacts/run-*/`.
6. **Artifact Origin Isolation (`dashboard.py: execution_artifact`)**: Serves downloaded reports (`results.json`, Playwright `html-report/index.html`) with `as_attachment=True`, preventing untrusted test-generated HTML/JS from executing inside the privileged dashboard origin.
7. **Secret Redaction & Safe HTML Rendering**: `defect_builder.redact_secrets()` strips Bearer tokens, PATs, passwords, and API keys before building ADO descriptions; `dashboard.py` `_ado_html_to_text()` and frontend `TB.esc()` prevent XSS from untrusted ADO payloads.
8. **Client Storage Restrictions (`core.js`)**: Zero secrets or operator tokens are written to `localStorage` or `sessionStorage`.
9. **Database Security**: BYOLLM API keys are encrypted via `cryptography.fernet.Fernet` (`QA_AGENT_ENCRYPTION_KEY`). `.env` is excluded by `.gitignore`.

### 25.2 Honest Security Scope Disclosure (Not Yet Production-Hardened)
TestBeyond 1.0 has **not** undergone enterprise penetration testing, multi-user RBAC, SSO/OIDC authentication, OS-level Playwright container sandboxing (`--no-sandbox` / OS namespaces), or DNS-rebinding connection pinning (DNS resolution in `validate_endpoint()` is verified pre-request). Local SQLite files (`qa_agent.db`, `shopease.db`) rely on host filesystem permissions.

---

## Chapter 26. Standalone ShopEase Application

**ShopEase** (`C:\Bangalore Summit Projects\ShopEase`) is an independent, local-demo Flask + SQLite e-commerce application serving strictly as the Application Under Test (AUT) for TestBeyond over HTTP (`http://127.0.0.1:5001`). It was extracted from `TestBeyond/demo_app/` so TestBeyond contains zero direct Python imports or embedded dependencies on ShopEase.

### 26.1 ShopEase Architecture & Schema (`ShopEase/app.py`)
- **Database (`shopease.db`)**: `users` (`collate nocase` email, `failed` counter, `locked`/`locked_until`), `products` (seeded SKUs `SKU-101`–`SKU-106`, `SKU008`–`SKU020`, `SKU12345` `UltraWidget`, `SKU54321` `Widget Pro`, `FILTER050`, `FILTER200`, coupon boundary products `SAVE500`, `SAVE999`, `SAVE1000`, `SAVE1500`, `SAVE4000`, `SAVE7000`), `cart`, `orders`, `order_items`, `checkout_submissions`, `password_reset_tokens`, `local_reset_outbox`, and `demo_fixture_orders`.
- **Loopback Test Fixtures (`SHOPEASE_TEST_FIXTURES=true`)**:
  - `POST /demo/fixtures/order` and `DELETE /demo/fixtures/order/<id>` accept loopback requests authenticated via `X-ShopEase-Test-User` / `X-ShopEase-Test-Password` (never using shared global accounts), allowing order history/cancellation tests to seed and clean up stock safely.
  - `X-ShopEase-Demo-Time` loopback header simulates deterministic clock offsets for 15-minute account lockouts and 30-minute reset token expiration (`1800 s`).
  - `/reset-demo` is disabled by default (`404`) and refuses to operate against regular `shopease.db` even if `SHOPEASE_ALLOW_DESTRUCTIVE_RESET=true`.

### 26.2 Ten Tracked Business Modules & Coverage (`Stories #36–#45`)

| Story ID | Module Name | Cases / Scripts | Approval Split | Key Functional Scope Tested |
| --- | --- | ---: | --- | --- |
| `#36` | User Registration | 5 / 5 | 4 Policy, 1 Human | Required fields, trimming, email validation & case-insensitive uniqueness, password policy, terms |
| `#37` | User Login | 6 / 6 | 6 Policy | Valid login, invalid errors, case-insensitive email, 5-attempt lockout, protected routes, logout |
| `#38` | Forgot & Reset Password | 5 / 5 | 5 Policy | Generic confirmation, unknown email safety, 30m expiry (`1800 s`), single-use token, new password |
| `#39` | Product Search | 6 / 6 | 5 Policy, 1 Human | Full/partial name (`UltraWidget`), SKU match (`SKU12345`), 2–100 char limits, empty state, clear |
| `#40` | Filtering & Sorting | 6 / 6 | 6 Policy | Category filter, inclusive price bounds, invalid price error, price sort, empty state, clear |
| `#41` | Shopping Cart | 5 / 5 | 5 Policy | Add/increment, stock limit (`SKU-102` stock 5), non-numeric/negative reject, remove, out-of-stock |
| `#42` | Checkout & Orders | 4 / 4 | 3 Policy, 1 Human | Address validation, invalid postal reject, empty cart guard, COD order summary & stock decrement |
| `#43` | Discount Coupons | 6 / 6 | 2 Policy, 4 Human | `SAVE10` (`>= INR 1,000`, 10% cap `INR 500`), `INR 999` reject, `EXPIRED500`, single coupon, removal, non-negative |
| `#44` | Order History & Details | 4 / 4 | 4 Policy | Owner-only visibility, detail line snapshots, status/date range filters, invalid ID handling |
| `#45` | Order Cancellation | 4 / 4 | 4 Policy | Pending/Confirmed owner cancel with reason, shipped order block, missing reason error, idempotent restock |
| **Total** | **10 Modules** | **51 / 51** | **44 Policy + 7 Human** | **`100%` passing across Runs `#17`, `#20`, `#22`, `#24`, `#28`** |

---

# PART VI — INSTALLATION, CONFIGURATION AND STARTUP

## Chapter 27. Prerequisites and Installation

### 27.1 Verified Host & Tool Versions
- **Operating System**: Windows 10 / Windows 11 (`x64`)
- **Python**: `3.11.15` (existing Conda environment `ai_env` at `C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe`)
  - Key packages: `flask==3.1.3`, `sqlalchemy==2.0.51`, `requests==2.34.2`, `openai==2.46.0`, `cryptography==49.0.0`, `python-dotenv==1.2.2`, `pytest==9.1.1`
- **Node.js & npm**: `Node.js v24.18.0`, `npm 11.16.0`
- **Playwright & TypeScript (`automation/package.json`)**: `@playwright/test ^1.49.0`, `typescript ^5.6.0`, `@types/node ^22.0.0`, project-local Chromium (`chromium-1255`)
- **Supporting Services**: Git (`2.54.0`), `ngrok` CLI (for live Azure DevOps inbound hooks), Azure DevOps project + PAT, and an OpenAI / OpenAI-compatible / local Ollama endpoint.

### 27.2 Path A — Running in the Existing Prepared Workspace (Recommended Locally)
All Python packages (`ai_env`), Node packages (`automation/node_modules`), project-local Playwright browsers (`automation/.playwright-browsers`), databases (`qa_agent.db`, `ShopEase/shopease.db`), and `.env` configurations are **already installed and ready**. Do **not** overwrite existing databases or reinstall working packages unless troubleshooting broken dependencies:

```powershell
# Verify Python interpreter, Node, TypeScript check, and DB integrity without altering anything
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' -c "import flask, sqlalchemy, openai, cryptography; print('Python deps OK')"
Set-Location 'C:\Bangalore Summit Projects\TestBeyond\automation'
npm.cmd run typecheck
```

### 27.3 Path B — Fresh Installation from GitHub on Another Machine

> **CRITICAL:** Never copy `.env` containing live secrets or overwrite an existing populated `qa_agent.db` or `shopease.db` from another machine without first taking verified backups.

```powershell
# 1. Clone both TestBeyond and standalone ShopEase side-by-side
New-Item -ItemType Directory -Force 'C:\Projects' | Out-Null
Set-Location 'C:\Projects'
git clone https://github.com/piyushgargit/TestBeyond.git TestBeyond
git clone https://github.com/piyushgargit/ShopEase.git ShopEase

# 2. Create Python 3.11+ virtual environment (venv or Conda)
Set-Location 'C:\Projects\TestBeyond'
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install TestBeyond Python dependencies from requirements.txt
pip install -r requirements.txt
Copy-Item .env.example .env

# 4. Generate a Fernet encryption key for BYOLLM credential storage & configure .env
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Privately edit TestBeyond/.env:
#   - Set AZURE_DEVOPS_ORG, AZURE_DEVOPS_PROJECT, AZURE_DEVOPS_PAT
#   - Set a strong random WEBHOOK_SECRET (fail-closed empty default in agent/config.py)
#   - Set TEST_BASE_URL=http://127.0.0.1:5001 and TEST_ENVIRONMENT=local-demo
#   - Set SCRIPT_APPROVER_ID / SCRIPT_APPROVER_TOKEN, DEFECT_APPROVER_ID / DEFECT_APPROVER_TOKEN
#   - Set QA_AGENT_ENCRYPTION_KEY and OPENAI_API_KEY (or configure BYOLLM later in Settings)

# 5. Install Node dependencies cleanly from automation/package-lock.json + project-local Chromium
Set-Location 'C:\Projects\TestBeyond\automation'
npm ci
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location) '.playwright-browsers')
npx playwright install chromium

# 6. Initialize empty TestBeyond SQLite schema (non-destructive if DB already exists)
Set-Location 'C:\Projects\TestBeyond'
python -c "from agent.database import init_db; init_db(); print('TestBeyond DB initialized')"

# 7. Install & initialize standalone ShopEase in its own directory
Set-Location 'C:\Projects\ShopEase'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import app; app.init(); print('ShopEase DB initialized')"
```

### 27.4 Fresh Database State vs. Demo Initialization (`scripts/setup_demo_stories.py`)

When installed from a fresh GitHub clone, `init_db()` initializes an **empty** `qa_agent.db`:
- `0` tracked User Stories, `0` Test Cases, `0` Automation Scripts, `0` Execution Runs, `0` Defect Proposals.
- Default automation approval policy starts at **`MANUAL`**.
- Historical demo records (`Stories #36–#45`, `51` approved scoped scripts, `156` immutable script versions, `Runs #1–#28`, and `Bug #97`) are intentionally excluded from Git so credentials, local databases, and generated spec artifacts never leak.

To seed demo User Stories into your **own** Azure DevOps project after configuring `AZURE_DEVOPS_ORG`, `AZURE_DEVOPS_PROJECT`, and `AZURE_DEVOPS_PAT` in `.env`:
```powershell
Set-Location 'C:\Projects\TestBeyond'
python scripts/setup_demo_stories.py
```
`scripts/setup_demo_stories.py` idempotently creates `[QA Agent Demo]` User Stories (`#36–#45` pattern) in Azure DevOps. Thereafter, a human initiates normal Kanban column moves (`Code Review` -> `QA` -> `QA Done`) to generate test cases, author/validate scripts, review approvals, and execute runs against ShopEase. *(TestBeyond 1.0 intentionally ships no offline fake-database demo seeder so execution, approval, and bug governance records remain genuinely produced.)*

---

## Chapter 28. Environment Configuration Reference

`agent/config.py` loads `TestBeyond/.env` using `load_dotenv(..., override=True)` (taking precedence over inherited shell env vars on service startup; standard fallback parser included). `ShopEase/app.py` loads `ShopEase/.env` with `override=False`.

### 28.1 Complete Environment Variable Catalog

| Variable | Owner | Purpose | Req? | Default | Safe Example / Placeholder | Sensitive? | Component / Notes |
| --- | --- | --- | :---: | --- | --- | :---: | --- |
| `AZURE_DEVOPS_ORG` | TestBeyond | Azure DevOps organization slug | Yes | `""` | `<YOUR_AZURE_DEVOPS_ORG>` | No | `azure_devops/client.py` |
| `AZURE_DEVOPS_PROJECT` | TestBeyond | Azure DevOps project name | Yes | `""` | `<YOUR_AZURE_DEVOPS_PROJECT>` | No | `azure_devops/client.py` |
| `AZURE_DEVOPS_PAT` | TestBeyond | Personal Access Token for REST API v7.1 | Yes | `""` | `<AZURE_DEVOPS_PAT>` | **Yes** | Work Items Read/Write; never commit |
| `ADO_COLUMN_CODE_REVIEW` | TestBeyond | Kanban column name triggering Code Review | No | `Code Review` | `Code Review` | No | `webhook.py`, `orchestrator.py` |
| `ADO_COLUMN_QA` | TestBeyond | Kanban column name triggering QA story run | No | `QA` | `QA` | No | `webhook.py`, `orchestrator.py` |
| `ADO_COLUMN_QA_DONE` | TestBeyond | Kanban column name triggering Regression | No | `QA Done` | `QA Done` | No | `webhook.py`, `orchestrator.py` |
| `OPENAI_API_KEY` | TestBeyond | Environment fallback OpenAI API key | Cond. | `""` | `<OPENAI_API_KEY>` | **Yes** | Used when `llm_configurations` has no default |
| `OPENAI_MODEL` | TestBeyond | Default OpenAI model name | No | `gpt-4o` | `gpt-4o` | No | `agent.py`, `quality_evaluation.py` |
| `WEBHOOK_SECRET` | TestBeyond | Shared secret checked on `/api/webhooks/azure-devops` | Yes | `""` | `<WEBHOOK_SHARED_SECRET>` | **Yes** | Fail-closed if empty; set strong random secret in `.env` |
| `SCRIPT_APPROVER_ID` | TestBeyond | Authorized operator ID for script/exec/policy APIs | Yes* | `""` | `qa_reviewer` | No | Required to authorize scripts/runs/policy |
| `SCRIPT_APPROVER_TOKEN` | TestBeyond | Secret token matched via `X-Script-Approver-Token` | Yes* | `""` | `<SCRIPT_APPROVER_SECRET>` | **Yes** | Separate from `DEFECT_APPROVER_TOKEN` |
| `DEFECT_APPROVER_ID` | TestBeyond | Authorized operator ID for ADO Bug publishing | Yes* | `""` | `defect_lead` | No | Required before approving/editing defects |
| `DEFECT_APPROVER_TOKEN` | TestBeyond | Secret token matched via `X-Defect-Approver-Token` | Yes* | `""` | `<DEFECT_APPROVER_SECRET>` | **Yes** | Must differ operationally from script token |
| `DASHBOARD_ACCESS_TOKEN` | TestBeyond | Optional token allowing non-loopback UI access | No | `""` | `""` (empty = localhost only) | **Yes** | Leave empty to keep proxied access `403` |
| `QA_AGENT_ENCRYPTION_KEY` | TestBeyond | Base64 Fernet key encrypting BYOLLM API keys | Cond. | `""` | `<FERNET_BASE64_KEY>` | **Yes** | Required to store DB LLM keys |
| `PLAYWRIGHT_FRAMEWORK_PATH` | TestBeyond | Path to TypeScript Playwright workspace | No | `./automation` | `./automation` | No | `config.py: get_playwright_dir()` |
| `TEST_BASE_URL` | TestBeyond | HTTP(S) target URL under test | Yes | `https://localhost:3000` | `http://127.0.0.1:5001` | No | Must pass `validate_execution_target()` |
| `TEST_ENVIRONMENT` | TestBeyond | Target environment label (`prod*`/`unapproved` blocked) | Yes | `unapproved` | `local-demo` | No | Set `local-demo` for ShopEase |
| `TRUSTED_TEST_BASE_URLS` | TestBeyond | Comma-separated exact non-loopback allowed URLs | No | `""` | `https://staging.example.test` | No | Only needed if targeting non-loopback staging |
| `PLAYWRIGHT_BROWSER` | TestBeyond | Playwright browser project (`chromium` / `firefox`) | No | `chromium` | `chromium` | No | `execution.py` |
| `PLAYWRIGHT_HEADLESS` | TestBeyond | Run browser headless (`true`/`false`) | No | `true` | `true` | No | Passed to runner |
| `PLAYWRIGHT_TIMEOUT_MS` | TestBeyond | Test execution timeout cap in ms | No | `30000` | `30000` | No | `execution.py` (`>=180000ms` subprocess cap) |
| `PLAYWRIGHT_RETRIES` | TestBeyond | Playwright retry count | No | `0` | `0` | No | `execution.py` |
| `PLAYWRIGHT_WORKERS` | TestBeyond | Parallel Playwright worker count | No | `1` | `1` | No | Keep `1` for serialized demo determinism |
| `PLAYWRIGHT_BROWSERS_PATH` | TestBeyond | Custom browser cache path (empty = `.playwright-browsers`) | No | `""` | `""` | No | `config.py: get_playwright_browsers_path()` |
| `APPLICATION_CONTEXT_PATH` | TestBeyond | Path to JSON AUT context contract | No | `./config/application_context.json` | `./config/application_context.json` | No | Controls routes, selectors & `regression_story_ids` |
| `REGRESSION_SUITE_DIR` | TestBeyond | Legacy optional suite override | No | `""` | `""` | No | Retained for backward compat |
| `AUTO_EXECUTE_QA` | TestBeyond | Queue story execution automatically on `QA` webhook | No | `true` | `true` | No | `orchestrator.py: handle_qa` |
| `AUTO_EXECUTE_REGRESSION` | TestBeyond | Queue full regression on `QA Done` webhook | No | `true` | `true` | No | `orchestrator.py: handle_qa_done` |
| `BUG_CREATION_MODE` | TestBeyond | Defect publishing governance mode | No | `manual_approval` | `manual_approval` | No | Human approval enforced across code |
| `PUBLISH_ADO_RESULTS` | TestBeyond | Placeholder flag for ADO Test Plan result publishing | No | `false` | `false` | No | Not wired to active run publishing in MVP |
| `DATABASE_URL` | TestBeyond | SQLAlchemy database connection URL | No | `sqlite:///<BASE_DIR>/qa_agent.db` | `sqlite:///./qa_agent.db` | No | Do not point to production DB |
| `SERVER_HOST` | TestBeyond | Bind interface for TestBeyond Flask | No | `0.0.0.0` | `0.0.0.0` | No | Allows ngrok localhost forwarding while UI stays local |
| `SERVER_PORT` | TestBeyond | HTTP listening port for TestBeyond | No | `8000` | `8000` | No | Dashboard on `http://127.0.0.1:8000` |
| `SHOPEASE_HOST` | ShopEase | Bind address for ShopEase (`127.0.0.1` safe default) | No | `127.0.0.1` | `127.0.0.1` | No | Keep loopback-only |
| `SHOPEASE_PORT` | ShopEase | Listening port for ShopEase | No | `5001` | `5001` | No | Matches `TEST_BASE_URL` |
| `SHOPEASE_DB_PATH` | ShopEase | Override path for ShopEase SQLite database | No | `./shopease.db` | `./shopease.db` | No | Isolated tests override per tmpdir |
| `SHOPEASE_SECRET_KEY` | ShopEase | Flask session signing key | No | `local-demo-only-change-me` | `<LOCAL_SESSION_SECRET>` | **Yes** | Local demo only |
| `SHOPEASE_TEST_FIXTURES` | ShopEase | Enables loopback authenticated `/demo/fixtures/order` | No | `false` | `true` | No | Required for Stories `#44–#45` checkout/order cleanup |
| `SHOPEASE_ALLOW_DESTRUCTIVE_RESET` | ShopEase | Allows `/reset-demo` on non-primary DBs only | No | `false` | `false` | No | Refuses `shopease.db` even if `true` |
| `SHOPEASE_PROJECT_PATH` | Script | Used by `scripts/verify_controlled_coupon_defect.py` | No | `../ShopEase` | `C:\Bangalore Summit Projects\ShopEase` | No | Cross-project controlled defect rehearsal script |

### 28.2 Sanitized Reference `.env` Blocks
**TestBeyond (`TestBeyond/.env`):**
```ini
AZURE_DEVOPS_ORG=<YOUR_AZURE_DEVOPS_ORG>
AZURE_DEVOPS_PROJECT=<YOUR_AZURE_DEVOPS_PROJECT>
AZURE_DEVOPS_PAT=<AZURE_DEVOPS_PAT>
ADO_COLUMN_CODE_REVIEW=Code Review
ADO_COLUMN_QA=QA
ADO_COLUMN_QA_DONE=QA Done
OPENAI_API_KEY=<OPENAI_API_KEY>
OPENAI_MODEL=gpt-4o
WEBHOOK_SECRET=<WEBHOOK_SHARED_SECRET>
SCRIPT_APPROVER_ID=qa_reviewer
SCRIPT_APPROVER_TOKEN=<SCRIPT_APPROVER_SECRET>
DEFECT_APPROVER_ID=<DEFECT_APPROVER_ID>
DEFECT_APPROVER_TOKEN=<DEFECT_APPROVER_SECRET>
QA_AGENT_ENCRYPTION_KEY=<FERNET_BASE64_KEY>
PLAYWRIGHT_FRAMEWORK_PATH=./automation
TEST_BASE_URL=http://127.0.0.1:5001
TEST_ENVIRONMENT=local-demo
PLAYWRIGHT_BROWSER=chromium
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_WORKERS=1
APPLICATION_CONTEXT_PATH=./config/application_context.json
AUTO_EXECUTE_QA=true
AUTO_EXECUTE_REGRESSION=true
BUG_CREATION_MODE=manual_approval
```

---

## Chapter 29. Application Startup and Shutdown

### 29.1 One-Page PowerShell Quick-Start Reference

> **Portable Fresh-Clone Commands:** In a newly cloned environment with an activated virtual environment (`.venv\Scripts\Activate.ps1`), replace the workspace Conda path `& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe'` below with `python` inside each project folder.

Open **three separate PowerShell terminals** (or dedicated VS Code terminal tabs):

#### Terminal 1 — Standalone ShopEase (`Port 5001`)
```powershell
Set-Location 'C:\Bangalore Summit Projects\ShopEase'
$env:SHOPEASE_TEST_FIXTURES = 'true'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' app.py
```

#### Terminal 2 — TestBeyond Platform (`Port 8000`)
```powershell
Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' run.py
```

#### Terminal 3 — ngrok Tunnel (Required only for live inbound ADO webhooks)
```powershell
ngrok http --url=unsaddle-democracy-caddie.ngrok-free.dev 8000
# Alternative random URL if domain reservation differs:
# ngrok http 8000
```

### 29.2 Health, Port & URL Verification Commands
```powershell
# Check listening ports (5001 = ShopEase, 8000 = TestBeyond, 4040 = ngrok inspector)
Get-NetTCPConnection -LocalPort 5001,8000,4040 -State Listen -ErrorAction SilentlyContinue | Format-Table LocalAddress,LocalPort,OwningProcess

# Check HTTP responses & confirm proxied dashboard guard returns HTTP 403
Invoke-WebRequest -Uri 'http://127.0.0.1:5001/' -UseBasicParsing | Select-Object StatusCode
Invoke-WebRequest -Uri 'http://127.0.0.1:8000/api/dashboard/stats' -UseBasicParsing | Select-Object StatusCode
```
- **TestBeyond Dashboard:** `http://127.0.0.1:8000/`
- **Standalone ShopEase Storefront:** `http://127.0.0.1:5001/`
- **ngrok Web Inspector:** `http://127.0.0.1:4040/`

### 29.3 Graceful Shutdown, Safe Restart & Crash Recovery

> **WARNING:** Never run `Stop-Process -Name python` or `taskkill /IM python.exe` blindly—that kills ShopEase, unrelated IDE/AI helpers, or active Playwright runs. Always inspect PIDs and command lines first, and confirm no execution run is active (`Queued`/`Running`).

```powershell
# 1. Confirm zero active TestBeyond runs before stopping port 8000
& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' -c "import sqlite3; c=sqlite3.connect(r'C:\Bangalore Summit Projects\TestBeyond\qa_agent.db'); print('Active:', c.execute(\"SELECT id,status FROM execution_runs WHERE status IN ('Queued','Running')\").fetchall())"

# 2. Identify the exact PID owning port 8000 or 5001
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Select-Object ProcessId, CommandLine

# 3. Stop ONLY the verified target PID cleanly (or press Ctrl+C in its terminal)
Stop-Process -Id <TARGET_PID>
```
If TestBeyond exits unexpectedly mid-run, restart `python run.py`; `mark_interrupted_runs()` automatically recovers orphaned `Queued`/`Running` rows to `Infrastructure Error` (`Interrupted by service restart`) and emits a diagnostic notification.

---

# PART VII — COMPLETE DASHBOARD USER MANUAL

## Chapter 30. Dashboard Orientation

The TestBeyond web workspace (`http://127.0.0.1:8000/`) uses the **Enterprise Indigo** layout: a persistent collapsible left navigation sidebar, a sticky contextual topbar, and a full-width module workspace.

![TestBeyond Overview Dark Workspace](demo_evidence/enterprise-indigo-polish-20261127/01-overview-dark.png)
*Figure 30.1: TestBeyond Overview in Dark Workspace showing the Midnight Navy sidebar, Enterprise Indigo branding, 4×2 KPI grid, Latest Regression Summary, Release Guidance, Regression Trend, Environment Health, Recent Executions, and Notifications.*

![TestBeyond Overview Light Workspace](demo_evidence/enterprise-indigo-polish-20261127/01-overview-light.png)
*Figure 30.2: TestBeyond Overview in Light Workspace (#F5F6FA surface with #172039 Midnight Navy sidebar preserved).*

### 30.1 Navigation Architecture (11 Modules in 4 Groups)

```mermaid
flowchart LR
    OV["Overview (#/overview)"] -->|"KPIs / Guidance"| ST["User Stories (#/stories)"]
    OV -->|"Latest Run"| EX["Execution Center (#/executions)"]
    OV -->|"Pending Approvals"| AP["Approval Center (#/approvals)"]
    ST -->|"Open Workspace"| WS["Story Workspace (#/workspace/<id>)"]
    TC["Test Cases (#/cases)"] -->|"Inspect Code"| AS["Automation Studio (#/automation/<scriptId>)"]
    TC -->|"Run Story"| WS
    AS -->|"Approve / Policy"| AP
    WS -->|"View Run / Rerun"| EX
    EX -->|"Investigate Failure"| DM["Defect Management (#/defects)"]
    DM -->|"Publish Decision"| AP
    EX -->|"Compare Trend"| RA["Reports & Analytics (#/analytics)"]
    NF["Notifications (#/notifications)"] -->|"Deep Links"| WS & EX & DM
    CFG["Settings (#/settings)"] -->|"Policy / BYOLLM / Scope"| AP & AS
```

### 30.2 Shell Controls & Indicator Meanings
- **Sidebar Branding**: Displays the Indigo check-mark logo, **TestBeyond** wordmark, and full `"Autonomous execution. Human governance."` tagline (untruncated in expanded mode; icon-only at `68px` when collapsed via the topbar panel button, persisted locally in `tb-sidebar-collapsed`).
- **Sidebar Badges**:
  - **Defect Management** (`nav-defects-badge`): Count of open `PENDING_APPROVAL` / `DEFERRED` proposals (`3` in baseline).
  - **Approval Center** (`nav-approvals-badge`): Count of `MANUAL_REVIEW` scripts strictly in **current execution scope** (`0` in baseline → badge hidden).
  - **Notifications** (`nav-unread-badge`): Unread persisted notifications (`62` in baseline).
- **Topbar Status Chips (Configuration Readiness vs Live Connectivity)**:
  - **`Target: ShopEase (local-demo)`**: Configured target name and `TEST_ENVIRONMENT` from `config/application_context.json` and `.env` (configuration value, not a live ping of `:5001`).
  - **`Policy: INTELLIGENT`**: Active `automation_approval_policy` mode stored in `execution_settings`.
  - **`Operators Ready` / `Approver Setup Needed`**: Boolean readiness check verifying both `SCRIPT_APPROVER_*` and `DEFECT_APPROVER_*` exist in `.env` (does not validate token values until an operator submits `#operator-dialog`).
  - **Bell counter, `Light theme` / `Dark theme` button, `Refresh` button**: Navigates to Notifications, toggles `tb-theme` (`localStorage`), or manually polls all 13 dashboard JSON endpoints + read-only ADO live metadata.
- **Status Badges**:
  - **Green (`badge-success`)**: `Passed`, `APPROVED`, `CREATED`, `VALIDATED`, `ELIGIBLE_FOR_POLICY_APPROVAL`, `Automation Ready`, `READY_FOR_HUMAN_SIGN_OFF`.
  - **Red (`badge-danger`)**: `Failed`, `Timed Out`, `BLOCKED`, `REJECTED`, `Infrastructure Error`, `CREATE_REJECTED`.
  - **Amber (`badge-warning`)**: `MANUAL_REVIEW`, `HUMAN_REVIEW_REQUIRED`, `PENDING_APPROVAL`, `DEFERRED`, `UNVERIFIED`, `Queued`, `Running`, `HOLD_FOR_REVIEW`.
  - **Indigo (`badge-indigo`)**: `INTELLIGENT`, `AUTONOMOUS`, `STORY`, `REGRESSION`, `RERUN`, `MANUAL`, `POLICY`, `HUMAN`.

---

## Chapter 31. Overview Dashboard

### A. Purpose
Provides QA leads, release managers, and executives a single-screen summary of current active execution scope health, latest regression quality, release sign-off posture, integration readiness, and recent execution/notification events.

### B. Navigation
- Click **Overview** in the **Workspace** sidebar group or browse directly to `#/overview`.
- Landing page when opening `http://127.0.0.1:8000/`.

### C. Actual Screenshot
See [Figure 30.1 (Dark Workspace)](demo_evidence/enterprise-indigo-polish-20261127/01-overview-dark.png) and [Figure 30.2 (Light Workspace)](demo_evidence/enterprise-indigo-polish-20261127/01-overview-light.png).

### D. Screen Walkthrough (Top to Bottom, Left to Right)
1. **Header Action Strip**: Title subtitle separating latest execution state from cumulative historical counters, with quick-jump buttons **`Open Story Workspace`** (defaults to Story `#43`) and **`Execution Center`**.
2. **4×2 KPI Card Grid** (each card is clickable and navigates to its backing module):
   - Row 1: `Tracked User Stories` (`10`) | `Generated Test Cases` (`51`) | `Approved Scripts (Scope)` (`51 / 51`) | `Pending / Blocked (Scope)` (`0 / 0 · + 36 historical/out-of-scope`).
   - Row 2: `Latest Regression Pass Rate` (`100.00%`, `Run #28 · 35.63 s`) | `Latest Regression Coverage` (`51 / 51`, `Cumulative runs: 28`) | `Published ADO Defects` (`1`, `3 pending proposals`) | `Cumulative Failed Results` (`4` across `306` test results, noting zero-test setup runs). *(Note: Exact counts live-rendered from `qa_agent.db`; `5` failed test executions cumulative when including historical runs prior to or during polish checks, or `4` depending on DB snapshot — read directly from live `/api/dashboard/stats`.)*
3. **Row 3 (2-Column Cards)**: **Latest Regression Summary** (left) + **Release Guidance & Human Governance** (right).
4. **Row 4 (2-Column Cards)**: **Regression Pass & Duration Trend** (last 8 `REGRESSION` runs, distinguishing `0`-test infra runs `#13–#15` from `51/51` runs `#17–#28`) + **Integration & Environment Health** (configured presence booleans).
5. **Row 5 (2-Column Lists)**: **Recent Executions** (top 6 runs) + **Recent Notifications** (top 6 alerts).

### E. Field and Metric Reference

| Displayed Label | Meaning | Data Source | Interpretation & Recommended Action |
| --- | --- | --- | --- |
| **Approved Scripts (Scope)** | Scripts in `regression_story_ids` (`36–45`) authorized right now | `GET /api/dashboard/script-reviews` + `/eligibility` | `51 / 51` means every scoped script can run. Shows `Human: 7 · Policy: 44`. |
| **Pending / Blocked (Scope)** | Active-scope scripts awaiting review or blocked | `/api/dashboard/script-reviews` (`in_execution_scope == true`) | `0 / 0` with meta `+ 36 historical/out-of-scope`. Do not auto-approve historical `#777`/`#999` scripts. |
| **Latest Regression Pass Rate** | Pass rate of most recent `REGRESSION` run (`Run #28`) | `ExecutionRun` (`passed / (passed + failed)`) | `100.00%` reflects **only** Run `#28`; it does not rewrite earlier historical failures (Run `#18`). |
| **Release Guidance Badge** | `READY` / `REVIEW` / `HOLD` / `UNVERIFIED` | `modules_workspace.js` | Shows `REVIEW` (`ELIGIBLE WITH HUMAN REVIEW`) while proposals `#1, #3, #4` remain `PENDING_APPROVAL`; human sign-off always mandatory. |
| **Zero-Test Runs Note** | Historical setup/blocked runs with `total_tests == 0` | `ExecutionRun` (`total == passed == failed == 0`) | Excludes Runs `#1–#8, #10, #12–#15` from appearing as `0/1` test failures. |

### F. How to Read and Interpret the Screen
- **Healthy state**: `51 / 51` Approved Scripts, `0 / 0` Pending/Blocked in scope, `100.00%` latest regression (`51 / 51`), all environment health indicators `Configured`.
- **Requires attention**: Any `HOLD` banner (latest regression had `failed_tests > 0`), `REVIEW` banner with pending defect proposals (`#1, #3, #4`), or `Missing` security/operator config badge.
- **Historical vs Current**: Zero-test setup runs (`#13–#15`) and `+ 36 historical/out-of-scope` scripts are historical audit artifacts and require **no** remediation or script approval.

### G. Step-by-Step Operating Instructions
1. Open `http://127.0.0.1:8000/#/overview` and verify **Target** and **Policy** chips in the topbar.
2. Click **`Refresh`** (top right) to fetch fresh persisted telemetry and read-only live ADO metadata.
3. Click **`0 / 0` Pending/Blocked** → opens Approval Center; click **`36 out-of-scope`** → opens Approval Center pre-filtered to Historical / Out-of-Scope records.
4. Click **`Inspect Run #28`** → jumps directly into Execution Center for run-level evidence.

### H. Practical Worked Example
After **Run `#28`** completed (`51/51 Passed` in `35.63 s`), Overview immediately shows **Latest Regression Pass Rate: `100.00%`**, **Approved Scripts (Scope): `51 / 51`**, and **Release Guidance: `REVIEW` (`ELIGIBLE WITH HUMAN REVIEW — Pending defect proposals remain open`)** because Run `#18` duplicate proposals `#1, #3, #4` remain intentionally in `PENDING_APPROVAL` while **Bug `#97`** is `CREATED`.

### I. Common Mistakes and Troubleshooting
- *Mistake*: Assuming `100.00%` latest regression auto-approves production release. *Fix*: Automation never replaces human release sign-off.
- *Mistake*: Thinking `+ 36 historical/out-of-scope` means active regression scripts are unapproved. *Fix*: Check `Approved Scripts (Scope): 51 / 51`—all 51 scoped scripts are approved.

### J. Related Modules
[User Stories](#chapter-32-user-stories) · [Story Workspace](#chapter-35-story-workspace) · [Execution Center](#chapter-36-execution-center) · [Approval Center](#chapter-38-approval-center)

---

## Chapter 32. User Stories

### A. Purpose
Tracks Azure DevOps User Stories ingested by TestBeyond, side-by-side comparison of **Live ADO** vs **Last-Synced DB** metadata, automation coverage, story execution status, and original requirement prose.

### B. Navigation
- Sidebar: **Workspace → User Stories** (`#/stories` or `#/stories/<work_item_id>`).
- Cross-links from Overview (`Tracked User Stories` KPI) or Notifications.

### C. Actual Screenshot
![User Stories Module](demo_evidence/enterprise-indigo-polish-20261127/02-user-stories.png)
*Figure 32.1: User Stories list and detail panel showing Story #43 Live ADO: QA (Rev 6) vs DB synced: Code Review (Rev 2), historical trigger label, and proportional expandable description & acceptance criteria.*

### D. Screen Walkthrough
1. **Top Card & Toolbar**: Search input (`#stories-search`), Kanban column filter (`#stories-col-filter`), and **`Sync Live ADO (Read-Only)`** button.
2. **Stories Table**: Columns `Story` (`#<id>` + title), `ADO State (Live vs Synced)`, `Cases`, `Automation Coverage`, `Approvals`, `Latest Execution`, `Defects`, and `Actions` (`Details`, `Open Story Workspace`).
3. **Selected Story Detail Card** (below table): Header showing `Live ADO: QA · Active · Rev 6 (checked <timestamp>) | Last synced DB: Code Review · Rev 2 (<timestamp>) · Historical trigger: QA_EXECUTION_QUEUED`, buttons (`Sync Live ADO`, `Azure DevOps` external link, `Open Story Workspace`), optional **Metadata freshness notice**, and 2-column **Original Description** & **Original Acceptance Criteria** formatted with `TB.renderRequirementText()` plus `Collapse requirement` / `Show full requirement`.

### E. Field and Metric Reference

| Label | Meaning & Data Source | Interpretation |
| --- | --- | --- |
| **Live: `<col>` (`Rev N`)** | Live read-only Azure DevOps `GET wit/workitems` snapshot | Shows actual current ADO board column & revision (e.g., Story `#43`: `QA · Active · Rev 6`). |
| **DB synced: `<col>` (`Rev N`)** | Last column/rev stored in `user_stories` + timestamp | Explains historical DB state (`Code Review · Rev 2`); triggers no ADO writes on refresh. |
| **Historical trigger label** | `stage_label` (`workflow stage` + latest run status) | Clarifies `QA_EXECUTION_QUEUED` was a past queue event when `Queued`/`Running` runs are 0. |
| **Automation Coverage** | `validated_scripts_count / test_cases_count` | Shows percentage of cases with statically valid Playwright scripts (`6/6 (100%)` on Story `#43`). |
| **Defects** | Published ADO bug count + open `PENDING_APPROVAL`/`DEFERRED` count | Shows `1 ADO` (`Bug #97`) and `3 open` (`#1, #3, #4`) on Story `#43`. |

### F. How to Read and Interpret the Screen
- When **Metadata freshness notice** appears in blue (`alert-info`), ADO was updated by a human or webhook (`Rev 6` in `QA`) after `user_stories` recorded an earlier transition (`Rev 2` in `Code Review`). No action is wrong; live ADO status is current and readable right in the badge.
- Clicking **Sync Live ADO (Read-Only)** refreshes live ADO metadata across all tracked stories **without triggering generation, execution, or column moves**.

### G. Step-by-Step Operating Instructions
1. Navigate to **User Stories** (`#/stories`).
2. Click **`Sync Live ADO (Read-Only)`** in the toolbar to pull current ADO columns, states, and revision numbers.
3. Filter by column or type `#43` or `coupon` in search; click **`Details`** on Story `#43`.
4. Read the proportional **Original Description** and **Original Acceptance Criteria**; click **`Show full requirement`** / **`Collapse requirement`** to toggle long specifications cleanly.
5. Click **`Open Story Workspace`** to execute or test Story `#43` independently.

### H. Practical Worked Example
Inspecting **Story `#43` (`[QA Agent Demo] Discount Coupon Application`)** displays `Live: QA · Active · Rev 6` vs `DB synced: Code Review · Rev 2 (11/26/2026, 1:34:40 PM)` and `Historical trigger: QA_EXECUTION_QUEUED (latest Run #28 is Passed)`, `6/6 (100%)` coverage, `6 approved`, `Run #27 (4/4) Passed`, and exact verbatim `SAVE10` rules (`>= INR 1,000`, `10%` capped at `INR 500`, `INR 999` excluded).

### I. Common Mistakes and Troubleshooting
- *Mistake*: Worrying that `DB synced: Code Review (Rev 2)` means ADO reverted backward. *Fix*: Check the primary Indigo badge **`Live: QA · Rev 6`**; DB sync only updated `board_column` during `handle_code_review`.
- *Mistake*: Clicking **Sync Live ADO** expecting tests to run. *Fix*: Live sync is strictly read-only; run tests inside **Story Workspace**.

### J. Related Modules
[Story Workspace](#chapter-35-story-workspace) · [Test Cases](#chapter-33-test-cases) · [Defect Management](#chapter-37-defect-management)

---

## Chapter 33. Test Cases

### A. Purpose
Provides cross-story visibility into all `51` generated/ingested test cases with traceability to acceptance criteria, preconditions, structured steps, mapped script version, authorization state, and latest execution result.

### B. Navigation
- Sidebar: **Workspace → Test Cases** (`#/cases` or `#/cases/<local_case_id>`).

### C. Actual Screenshot
![Test Cases Module](demo_evidence/enterprise-indigo-redesign-20261127/03-test-cases.png)
*Figure 33.1: Test Cases split-pane catalog showing filters across story, feasibility, approval, and result alongside structured preconditions, step table, and latest evidence link.*

### D. Screen Walkthrough
1. **Top Filter Bar**: Search input (`#cases-search`), Story dropdown (`All stories`, `Story #36`..`#45`), Feasibility dropdown (`Automation Ready`, `Automatable`, `PENDING`, `Automation Blocked`), Approval filter (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`), and Result filter (`Passed`, `Failed`, `Not run`).
2. **Left Master List**: Compact cards displaying `ADO #<ado_id> · Story #<sid>`, latest result badge, case title, feasibility, and approval status.
3. **Right Detail Inspector**: Header with `ADO Case #` + `Automation Studio` + `Story Workspace` buttons; status chips (`Automation Ready`, `APPROVED`, `HUMAN`/`POLICY`, `Passed`); **Objective**, **Traceability Source** (`Acceptance Criteria`), **Preconditions** bullet list, **Test Steps & Expected Results** table (`#`, `Action`, `Expected Result`), and **Latest evidence** bar linking to `Run #id`.

### E. Field and Metric Reference

| Field | Source | Interpretation |
| --- | --- | --- |
| **ADO Case `#` / Local `#`** | `test_cases.ado_test_case_id` / `id` | Links directly to native Azure DevOps Test Case work item ID (e.g. `ADO #83` = Local `#38`). |
| **Feasibility Status** | `FeasibilityAnalyzer` / `PlaywrightCodeGenerator` | `Automation Ready` means static validation passed; `Automation Blocked` indicates manual/hardware blocker. |
| **Traceability Source** | `test_cases.source` | `Acceptance Criteria` / `Explicit Acceptance Criteria` vs `Inferred Assumption`. |
| **Script & Version** | `generated_scripts.id`, `script_versions.version_number` | Identifies exact current snapshot (e.g., Script `#68 (v3, Version ID 148)`). |

### F. How to Read and Interpret the Screen
Look for mismatches between feasibility and approval: an `Automation Ready` case whose approval is `MANUAL_REVIEW` cannot execute until authorized in Approval Center; an `Automation Blocked` case shows its `block_reason` warning banner and has no runnable script.

### G. Step-by-Step Operating Instructions
1. Open **Test Cases** (`#/cases`), filter **Story: Story #43**.
2. Click **`ADO #83 · Story #43`** (*Apply valid SAVE10 discount coupon successfully*).
3. Review **Preconditions** and the 3 numbered **Test Steps & Expected Results**.
4. Click **`Automation Studio`** to inspect its TypeScript code or **`Story Workspace`** to execute it.

### H. Practical Worked Example
Case **`ADO #83`** shows Objective *"Verify that a valid coupon 'SAVE10' applies correctly to a qualifying subtotal..."*, `Acceptance Criteria`, `Automation Ready`, `APPROVED` (`HUMAN`), Script `#68 (v3, Version ID 148)`, 3 explicit Cart/SAVE10 steps, and latest passing run evidence.

### I. Common Mistakes and Troubleshooting
- *Confusing Local ID `#38` with ADO Test Case ID `#83`*: Both are distinct database columns; external Azure DevOps references use `#83`.

### J. Related Modules
[Automation Studio](#chapter-34-automation-studio) · [Story Workspace](#chapter-35-story-workspace)

---

## Chapter 34. Automation Studio

### A. Purpose
Enables SDETs and reviewers to inspect syntax-highlighted Playwright TypeScript source code, verify SHA-256 hashes, examine all **13 quality evaluation gates**, compare immutable historical script versions (`unified diff`), trigger static re-validation, request regeneration, or restore older snapshots.

### B. Navigation
- Sidebar: **Workspace → Automation Studio** (`#/automation` or `#/automation/<script_id>`).
- Deep links from Test Cases (`Automation Studio` button), Story Workspace (`Automation` tab / Script badge), or Approval Center (`Inspect`).

### C. Actual Screenshot
![Automation Studio](demo_evidence/enterprise-indigo-redesign-20261127/04-automation-studio.png)
*Figure 34.1: Automation Studio displaying script list filtered to Configured Scope, 4 status cards separating validation/eligibility/authorization/execution, read-only syntax-highlighted TypeScript code viewer with copy button, and 13-gate table.*

### D. Screen Walkthrough
1. **Top Filter Toolbar**: Search box, Scope filter (`Configured scope` vs `All scripts`), Status filter (`APPROVED`, `MANUAL_REVIEW`, `BLOCKED`, `Eligible for Policy`, `Human Review Required`), and **`Evaluate All Current Versions`** (read-only 13-gate persistence).
2. **Left Script List**: Lists scripts by ID, version number, authorization badge, case title, Story ID, and `HUMAN`/`POLICY` badge.
3. **Right Detail Panel**:
   - **Header**: `Script #<id> · Story #<sid> · Case #<cid> · Version v<n> (ID <vid>)`, full `sha256` hash, links to Approval Center & Story Workspace.
   - **Four Separation Cards**: `Technical Validation` | `Quality Eligibility` | `Authorization` | `Live Execution`.
   - **Governed Actions**: `Re-validate current version` & `Request regeneration` (both require operator credentials).
   - **Immutable Source Snapshot**: Line-numbered syntax-highlighted TypeScript viewer with **`Copy source`**.
   - **13-Gate Table**: Lists every gate's status (`PASSED`/`FAILED`/`UNVERIFIED`), method, explanation, limitations, and evidence refs.
   - **Immutable Version History**: Expandable accordion per version, **`Compare latest two versions`** diff view, and **`Restore as new unapproved version`**.

### E. Field and Metric Reference

| Card / Table Column | Meaning | Operational Rule |
| --- | --- | --- |
| **Technical Validation** | `VALIDATED` vs `FAILED` / `PENDING` | Static checks + `tsc --noEmit` only; **never** grants execution permission. |
| **Quality Eligibility** | `ELIGIBLE_FOR_POLICY_APPROVAL` / `HUMAN_REVIEW_REQUIRED` / `BLOCKED` | Readout of all 13 gates; does not itself approve a script. |
| **Authorization** | `APPROVED` (`HUMAN` or `POLICY`) / `MANUAL_REVIEW` / `BLOCKED` | Actual permission required by `PlaywrightExecutionService`. |
| **Restore button** | `Restore as new unapproved version` | Creates a brand-new `Version N+1` in `MANUAL_REVIEW` / `PENDING`; never revives stale approvals. |

### F. How to Read and Interpret the Screen
Check **all three governance pillars** before assuming a script is runnable: `Technical Validation = VALIDATED`, `Authorization = APPROVED`, and `Live Execution` shows a recent passing run (or approved human review). Even if all 13 gates pass under `MANUAL` policy, `Authorization` remains `MANUAL_REVIEW` until approved.

### G. Step-by-Step Operating Instructions
1. Open **Automation Studio** (`#/automation`), confirm **Scope = Configured scope**, and select a script (e.g. Script `#68`).
2. Inspect the **Source Viewer** assertions (`expect(...)`) and confirm unique customer isolation (`Date.now()`).
3. Scroll to **13-Gate Automated Quality Evaluation** and verify **`13/13` gates `PASSED`**.
4. Expand **Immutable Version History** and click **`Compare latest two versions`** to inspect code changes cleanly.
5. (Optional governed action) Click **`Re-validate current version`** → enter `SCRIPT_APPROVER_ID` + `SCRIPT_APPROVER_TOKEN` in the confirmation dialog to append fresh validation evidence.

### H. Practical Worked Example
Inspecting **Script `#68` (`v3`, Version ID `148`)**: Technical Validation is `VALIDATED`, Quality Eligibility is `ELIGIBLE_FOR_POLICY_APPROVAL`, Authorization is `APPROVED` (`HUMAN`), and Live Execution links to passing runs (`Run #28` / `Run #27`). Historical `v1` and `v2` remain read-only in the accordion below `v3`.

### I. Common Mistakes and Troubleshooting
- *Confusing "APPROVED script" with "application passed"*: An approved script simply means the **test code is authorized to run**; whether the AUT passes or fails is shown under `Live Execution`.

### J. Related Modules
[Approval Center](#chapter-38-approval-center) · [Test Cases](#chapter-33-test-cases) · [Story Workspace](#chapter-35-story-workspace)

---

## Chapter 35. Story Workspace

### A. Purpose
Primary operational workbench for QA engineers to inspect story requirements, choose specific test cases or full-story scope, execute Playwright runs on demand, inspect inline results and artifacts, compare runs, and review story-linked defects—**all independently of Azure DevOps board column transitions**.

### B. Navigation
- Sidebar: **Quality Operations → Story Workspace** (`#/workspace/<story_id>` defaults to tab `cases`, i.e., `2. Test Cases & Execution`).
- Explicit tab deep links supported: `#/workspace/43/details`, `#/workspace/43/cases`, `#/workspace/43/automation`, `#/workspace/43/history`, `#/workspace/43/defects`.
- Quick buttons from Overview (`Open Story Workspace`), User Stories, Test Cases, and Notifications.

### C. Actual Screenshots
![Story Workspace Default Tab (Test Cases & Execution)](demo_evidence/enterprise-indigo-polish-20261127/05b-story-workspace-default-cases.png)
*Figure 35.1: Story Workspace (#/workspace/43) opening directly onto its default tab `2. Test Cases & Execution`, showing prominent `Execute Story` CTA, Live ADO vs Last-Synced DB metadata, Story vs Regression summary cards, per-case checkboxes with Story + Regression results, and inline Execution Run viewer.*

![Story Workspace Details Tab Deep Link](demo_evidence/enterprise-indigo-polish-20261127/05a-story-workspace-details-deeplink.png)
*Figure 35.2: Story Workspace Tab 1 (`1. Story Details` via `#/workspace/43/details`) showing Live ADO vs Last-Synchronized Local Record comparison and verbatim proportional requirements.*

![Story Workspace Light Theme](demo_evidence/enterprise-indigo-polish-20261127/05c-story-workspace-light.png)
*Figure 35.3: Story Workspace rendered cleanly in Light Workspace theme.*

### D. Screen Walkthrough
1. **Top Summary & Control Card**: Story search filter, dropdown (`#43 — Discount Coupon Application`), **`Sync Live ADO`** button, **`Azure DevOps`** external link, and prominent primary **`Execute Story`** button.
2. **Metadata & Scope Strip**: Shows `Live ADO: QA (Rev 6)` + `Active`, change/check timestamps, `Last synced DB: Code Review · Rev 2`, `Historical trigger: QA_EXECUTION_QUEUED (latest Run #28 is Passed)`, and status chips (`6 Cases`, `6 Approved`, `0 Unapproved`, `0 Blocked`).
3. **Two-Card Execution Separation Row**: Left card displays **Latest Story-Specific Run** (`Run #27 (RERUN) · 4/4 passed · 5.17 s`); right card displays **Latest Applicable Full Regression** (`Run #28 (Story slice: 6/6 passed)`).
4. **Five Workspace Tabs**:
   - **Tab 1: `1. Story Details`** — Governance guarantee alert, Live vs Last-Synced ADO snapshot cards, proportional Description & Acceptance Criteria, Area/Iteration/Revision/Stage footer.
   - **Tab 2 (`Default`): `2. Test Cases & Execution (6)`** — Execution Configuration & Scope banner (`ShopEase`, `http://127.0.0.1:5001`, `local-demo`, `chromium`, `Policy: INTELLIGENT`), selection controls (`Select all eligible (6)`, `Deselect all`), action buttons (`Execute Selected (N)`, `Execute All Approved (6)`, `Rerun Run #<id>`, `Rerun Failed (Run #18)`), full Case Selection Table (checkbox, ADO Case #, Steps & expected results toggle, Script & Version button, Approval badge, `Story:` + `Regression:` latest result, `Eligible`/`Ineligible`), plus the **Inline Execution Run Viewer** for the active/latest run.
   - **Tab 3: `3. Automation (6)`** — Lists all scripts mapped to this story with validation, approval, SHA-256 hash, and **`Inspect in Studio`** button.
   - **Tab 4: `4. Execution History (13)`** — Compatible run comparison selector (`Run A` vs `Run B` → **`Compare`**) + history table (`Inspect`, `Execution Center`, `Rerun Failed`).
   - **Tab 5: `5. Defects (4)`** — Pending proposals and published ADO defects (`ADO Bug #97`) linked directly to **Defect Management**.

### E. Field and Metric Reference

| Control / Indicator | Behavior & Constraint |
| --- | --- |
| **Prominent `Execute Story` button (Summary header)** | Switches to Tab 2 (`cases`) and opens the operator confirmation dialog—executing selected cases if any are checked, or all approved story cases otherwise. |
| **Selection Checkboxes** | Disabled automatically for any ineligible case (`!c.executable`, showing `ineligibility_reason`). |
| **`Execute Selected (N)`** | Calls `POST /api/dashboard/stories/<id>/execute` with `test_case_ids: [...]` → `execution_type = MANUAL`. Disabled when `N == 0`. |
| **`Execute All Approved (6)`** | Calls `POST /api/dashboard/stories/<id>/execute` without `test_case_ids` → `execution_type = STORY`. |
| **`Rerun Failed (Run #18)`** | Calls `POST /api/dashboard/executions/18/rerun` with `mode: 'failed'` → `execution_type = RERUN`. |
| **Inline Execution Viewer** | Shows summary explanation, exact `(case, script_version_id)` pairs, `JSON Report` & `HTML Report` artifact downloads, and `Screenshot` / `Trace` links. |

### F. How to Read and Interpret the Screen
- Always distinguish **Latest Story-Specific Run** (e.g., Run `#27`: `4/4` rerun of failed cases from Run `#18`) from **Latest Applicable Full Regression** (`Run #28`: `6/6` for Story `#43`). Passing `4/4` in a failed-case rerun confirms the 4 broken cases now pass, **not** that all 6 cases ran in Run `#27`.
- Running from Story Workspace **never moves Story `#43` out of `QA`** in Azure DevOps.

### G. Step-by-Step Operating Procedures
1. **Execute One Selected Case**:
   - Open `#/workspace/43` → Tab 2 (`2. Test Cases & Execution`).
   - Check `Case #83` checkbox → click **`Execute Selected (1)`**.
   - In the masked **Operator Authorization** dialog, enter `SCRIPT_APPROVER_ID`, `SCRIPT_APPROVER_TOKEN`, check confirmation, and click **`Confirm & Execute`**.
   - Wait for 3.5s polling to complete → inspect `MANUAL` run result inline (`1/1 Passed`).
2. **Execute All Approved Story Cases**:
   - Ensure no subset is strictly required → click prominent **`Execute Story`** (top right) or **`Execute All Approved (6)`** → authorize → verify `6/6 Passed` (`STORY`).
3. **Rerun Failed Cases from Previous Run**:
   - Click **`Rerun Failed (Run #18)`** (or open Tab 4 `Execution History` and click `Rerun Failed` beside Run `#18`) → authorize → verify `4/4 Passed` (`RERUN`).
4. **Compare Story Runs**:
   - Open Tab 4 (`4. Execution History`), select baseline `Run #18 (Failed)` vs comparison `Run #27 (Passed)`, click **`Compare`** → confirms `4` fixed, `0` newly failed, `0` persistent failures.

### H. Practical Worked Example (Verified Story `#43` Runs)
- **Run `#25` (`MANUAL`)**: 1 selected case executed → **1/1 Passed** (`2164 ms`, `1/1` version-linked).
- **Run `#26` (`STORY`)**: All 6 approved Story `#43` cases executed → **6/6 Passed** (`7481 ms`, `6/6` version-linked).
- **Run `#27` (`RERUN`)**: Failed-only rerun targeting the 4 failures from Run `#18` (`#83`, `#86`, `#87`, `#88`) → **4/4 Passed** (`5169 ms`, `4/4` version-linked, `0` duplicate bugs created).
- **Run `#28` (`REGRESSION`)**: Full 51-case suite triggered from UI → **51/51 Passed** (`35627 ms`), including **6/6** Story `#43` cases.

### I. Common Mistakes and Troubleshooting
- *HTTP `409 Conflict` when executing*: Either an execution for Story `#43` is already `Queued`/`Running` (wait for completion), or one of the selected cases is `MANUAL_REVIEW`/`BLOCKED`.
- *HTTP `403 Forbidden`*: Wrong `SCRIPT_APPROVER_ID` or `SCRIPT_APPROVER_TOKEN`. Check `.env` values privately.

### J. Related Modules
[Execution Center](#chapter-36-execution-center) · [Automation Studio](#chapter-34-automation-studio) · [Defect Management](#chapter-37-defect-management)

---

## Chapter 36. Execution Center

### A. Purpose
Central audit and diagnostic workspace for all `28+` persisted execution runs (`STORY`, `REGRESSION`, `MANUAL`, `RERUN`), providing per-case results, exact `script_version_id` & SHA-256 provenance, screenshots, Playwright traces, stack traces, downloadable JSON/HTML reports, full regression triggers, reruns, and run comparison.

### B. Navigation
- Sidebar: **Quality Operations → Execution Center** (`#/executions` or `#/executions/<run_id>`).

### C. Actual Screenshots
![Execution Center Full Regression Run #28](demo_evidence/enterprise-indigo-redesign-20261127/06c-execution-center-regression51.png)
*Figure 36.1: Execution Center displaying Run #28 (`REGRESSION`, 51/51 Passed in 35.63 s) with JSON/HTML report download buttons, rerun controls, execution explanation, and exact version-linked results.*

![Historical Run #18 Failure Evidence](demo_evidence/dashboard-live-20261126/run18-view-results.png)
*Figure 36.2: Historical Run #18 View Results showing 2 passed / 4 failed Story #43 results under controlled SAVE10 5% defect demonstration, Application defect classifications, and trace/screenshot links (historical pre-redesign capture preserved in `dashboard-live-20261126`).*

### D. Screen Walkthrough
1. **Top Header & Filters**: Search (`run ID` or `story`), Type filter (`STORY`, `REGRESSION`, `MANUAL`, `RERUN`), Status filter (`Passed`, `Failed`, `Queued`, `Running`, `Blocked`, `Infrastructure Error`), and **`Run Full Regression`** CTA.
2. **Left Run Feed**: Chronological list showing `Run #id · Type`, status badge, story/scope summary (`0 tests executed (setup/blocked)` for `#1–#8, #10, #12–#15`), duration, and timestamp.
3. **Right Run Inspector**: Start/end times, duration, env/browser, **`JSON Report`** & **`HTML Report`** attachment downloads, 4 result stat cards, action buttons (`Rerun All`, `Rerun Failed`, `Rerun Selected Results`, `Compare With Another Run`, `Open Story #id Workspace`), `Execution Explanation & Release Guidance` card, `Defect Proposals` alert banner, collapsible `Lifecycle Logs`, and `Per-Case Results` table with checkboxes, failure analyses, stack traces, and artifact download links.

### E. Field and Metric Reference

| Field | Interpretation |
| --- | --- |
| **Pass Rate (`N/A` vs `100%`)** | `passed / (passed + failed)`; shows `N/A` when `0` tests passed/failed (e.g. blocked or infra error). |
| **`Version unknown`** | Historical Run `#11` or pre-versioning rows lacking `script_version_id`; excluded from version-linked coverage proofs and `failed`/`selected` reruns. |
| **Execution Explanation** | Frozen `ExecutionExplanation` factual breakdown (or live `summarize_execution()` fallback). |

### F. How to Read and Interpret the Screen
- **Inspecting Run `#28` (`51/51 Passed`)**: Confirm `51` passed, `0` failed, `0` skipped, `0` blocked, duration `35.63 s`, `51 of 51 tracked cases have a verified version-linked execution`, and `READY_FOR_HUMAN_SIGN_OFF` recommendation.
- **Investigating Run `#18` (`Failed`, `2P / 4F`)**: Observe `33.33%` pass rate (`39.48 s`), all 4 failed cases (`#83, #86, #87, #88`) annotated with **`Application defect`**, clickable `Screenshot` & `Trace` downloads, and the amber **`Defect Proposals (4)`** banner linking to Bug `#97` + pending proposals `#1, #3, #4`.

### G. Step-by-Step Operating Instructions
1. Open **Execution Center** (`#/executions`).
2. Select **`Run #28`** to review the full regression baseline; click **`HTML Report`** to download Playwright's self-contained HTML report safely as an attachment.
3. To trigger a fresh full regression: click **`Run Full Regression`** → authorize via `SCRIPT_APPROVER_ID` / `TOKEN` → monitor automatic polling (`3.5 s`).
4. To rerun specific failures: select a failed run (e.g. `#18`), click **`Rerun Failed`** (or check rows and click **`Rerun Selected Results`**) → authorize.

### H. Practical Worked Example
In **Run `#18`** → operator expands Case `#83` (`Expected: INR 900.00 / Received: INR 950.00`), verifies `Application defect`, checks **Defect Management** (`Proposal #2` → `Bug #97`), then uses **`Rerun Failed`** (`Run #27`, `4/4 Passed`) after the fix.

### I. Common Mistakes and Troubleshooting
- *Downloading HTML report shows a file download instead of opening inline*: Intentional XSS security control (`send_file(..., as_attachment=True)`). Open the downloaded `.html` locally or via Playwright CLI.
- *Cannot rerun `failed` on a very old run*: Runs without `script_version_id` links return `HTTP 409` because TestBeyond refuses to guess which script version failed.

### J. Related Modules
[Story Workspace](#chapter-35-story-workspace) · [Defect Management](#chapter-37-defect-management) · [Reports and Analytics](#chapter-39-reports-and-analytics)

---

## Chapter 37. Defect Management

### A. Purpose
Dedicated defect triage and Azure DevOps publication module where reviewers inspect deterministic failure classifications, expected vs actual evidence, screenshots, Playwright traces, duplicate assessments, and audit histories before authorizing or dismissing ADO `Bug` creation.

### B. Navigation
- Sidebar: **Quality Operations → Defect Management** (`#/defects` or `#/defects/<mapping_id>`). Sidebar badge displays pending proposals (`3`).

### C. Actual Screenshot
![Defect Management Module (Bug #97)](demo_evidence/enterprise-indigo-redesign-20261127/07-defect-management.png)
*Figure 37.1: Defect Management displaying Pending Proposals / Published ADO Defects / Detected Failures / Failure Analyses tabs, proposal inspection pane, ADO Bug #97 payload preview, attachments, and DefectApprovalAudit trail.*

### D. Screen Walkthrough
1. **Header & Counters**: Displays `3 Pending Proposals`, `1 Published ADO Bugs`, `4 Historical Failures` (and sub-tabs: **`Pending Proposals (3)`**, **`Published ADO Defects (1)`**, **`Detected Failures (4)`**, **`Failure Analyses (4)`**).
2. **Proposals / Published Split Pane**: Left list selects proposal/bug; right inspector shows title, status badge (`PENDING_APPROVAL` / `CREATED`), `ADO Bug #97` badge & external link, category, Severity (`3 - Medium`), Priority (`P2`), `ADO Payload Validated`, **Duplicate Assessment** alert, **Expected vs Actual Result**, **Reproduction Steps**, **Business Impact**, deterministic **Root Cause Hypothesis** (`Hypothesis Only`), **System Information**, **Attachments** (`Screenshot`, `Trace`, `Error Context`, `Results JSON`), collapsible **Preview Azure DevOps Bug Payload**, action bar (`Edit Proposal`, `Approve & Publish ADO Bug`, `Defer`, `Reject`, or reconciliation controls when `APPROVED_CREATING`/`CREATE_SENT`), and **Audit History**.

### E. Field and Metric Reference

| Field / Tab | Meaning | Source & Rule |
| --- | --- | --- |
| **Root Cause Hypothesis** | Deterministic/evidence note | Marked **"Hypothesis Only"**—reviewers verify in ShopEase/ADO before fixing. |
| **Duplicate Assessment** | Lists sibling records for same `story_id` | Prevents publishing multiple ADO bugs for one underlying coupon math defect. |
| **ADO Payload Validated** | `publish_ready === true` | `validate_bug_payload()` confirmed title, ReproSteps, severity/priority. |
| **`proposal_version`** | Optimistic concurrency version | Prevents stale approval decisions after edits. |

### F. How to Read and Interpret the Screen
- **`CREATED` (`ADO Bug #97`)**: Already published and verified in Azure DevOps with `4` attachments and `2` links (`#43`, `#83`). No further action needed unless tracking external ADO closure.
- **`PENDING_APPROVAL` (`#1, #3, #4`)**: All 3 originated from Run `#18`'s same underlying `SAVE10` 5% defect on cases `#87`, `#88`, and `#86`. Do **not** blindly approve all 4—review `Duplicate Assessment` and reject/defer duplicates once Bug `#97` covers the root cause.

### G. Step-by-Step Operating Instructions
1. Open **Defect Management** (`#/defects`). Switch to **`Published ADO Defects (1)`** to inspect **Bug `#97`** and click **`Open ADO Bug #97`** or download its **`Screenshot`**/`Trace`.
2. Switch to **`Pending Proposals (3)`**, read **`Duplicate Assessment`**, and optionally click **`Reject`** or **`Defer`** with a mandatory reason + `DEFECT_APPROVER_ID` & `DEFECT_APPROVER_TOKEN`.
3. To publish a brand-new unique defect proposal: optionally **`Edit Proposal`** → verify **`ADO Payload Validated`** → click **`Approve & Publish ADO Bug`** → supply `DEFECT_APPROVER_ID`, `DEFECT_APPROVER_TOKEN`, audit reason, and confirm.
4. If an ADO network failure leaves status in `APPROVED_CREATING` / `CREATE_SENT`: check ADO manually, then click **`Not Created in ADO`** (returns cleanly to `PENDING_APPROVAL`) or **`Link Existing ADO Bug`** (`LINK_EXISTING` with positive ADO Bug ID).

### H. Practical Worked Example (`Bug #97`)
Run `#18` produced 4 failing cases (`#83`, `#86`, `#87`, `#88`) from one `SAVE10` 5% bug. Reviewer approved **Proposal `#2` (`Case #83`)**, creating **Bug `#97`** (*"SAVE10 coupon applies 5% discount instead of the expected 10%"*) with 4 uploaded files; proposals `#1, #3, #4` remain visible in `Pending Proposals (3)` rather than auto-deleted or duplicated into ADO.

### I. Common Mistakes and Troubleshooting
- *Using `SCRIPT_APPROVER_TOKEN` for defect actions*: Rejected (`HTTP 403`). Defect actions strictly require `DEFECT_APPROVER_ID` and `DEFECT_APPROVER_TOKEN`.
- *Why Bug #97 is still shown after Run #28 passed*: TestBeyond never auto-closes ADO bugs; ADO team workflow closes Bug #97 after triage.

### J. Related Modules
[Approval Center](#chapter-38-approval-center) · [Execution Center](#chapter-36-execution-center) · [Story Workspace](#chapter-35-story-workspace)

---

## Chapter 38. Approval Center

### A. Purpose
Dedicated human governance workbench separating **current execution scope** (`51` scripts across Stories `#36–#45`) from **out-of-scope / historical scripts** (`36` scripts on Stories `#777` & `#999`), providing single/batch script authorization, quality-gate re-evaluation, and quick defect proposal oversight.

### B. Navigation
- Sidebar: **Quality Operations → Approval Center** (`#/approvals`).

### C. Actual Screenshots
![Approval Center Scoped View](demo_evidence/enterprise-indigo-polish-20261127/08-approval-center-scoped.png)
*Figure 38.1: Approval Center showing active-scope counters (`0 Pending (Scope)`, `44 Policy Approved`, `7 Human Approved`, `0 Blocked (Scope)`) and `36 Out-of-Scope / Historical` pill.*

![Approval Center Historical Filter](demo_evidence/enterprise-indigo-polish-20261127/08b-approval-center-historical.png)
*Figure 38.2: Approval Center filtered to `Out-of-Scope / Historical (36)` displaying historical Stories #777 and #999 cleanly without altering active execution scope counts.*

### D. Screen Walkthrough
1. **Header & Counters**: Displays active policy (`INTELLIGENT`) and 5 scope-accurate badges: `0 Pending (Scope)`, `44 Policy Approved`, `7 Human Approved`, `0 Blocked (Scope)`, and `36 Out-of-Scope / Historical`.
2. **Primary Tabs**: **`Script Approvals (51 in scope · 36 historical)`** and **`Defect Proposals (3 pending)`**.
3. **Filter Bar**: `All In-Scope (51)`, `Pending Human (0)`, `Policy Authorized (44)`, `Human Authorized (7)`, `Blocked (0)`, and **`Out-of-Scope / Historical (36)`**, plus **`Re-evaluate Quality Gates`** and **`Approve Selected Pending`** (when pending in-scope items exist).
4. **Script Table**: Checkbox (`MANUAL_REVIEW` in-scope validated scripts only), Script/Story/Case (`Out-of-Scope / Historical` badge when outside scope), Version & SHA-256 prefix, Quality Gates count/outcome, Authorization status + `POLICY`/`HUMAN` source, and **`Inspect`** / **`Approve`** actions.

### E. Field and Metric Reference

| Filter / Counter | Scope Included | Rule |
| --- | --- | --- |
| **`All In-Scope (51)`** | Stories `#36–#45` (`regression_story_ids`) | Active regression & Story Workspace suite. |
| **`Pending Human (0)`** | In-scope `MANUAL_REVIEW` scripts | Drives the sidebar Approval Center badge (`0`). |
| **`Policy / Human Authorized`** | `44` `POLICY` + `7` `HUMAN` | Total `51/51` approved in current scope. |
| **`Out-of-Scope / Historical (36)`** | Stories `#777` (33) & `#999` (3) | Retained for audit traceability; **do not approve merely to zero out counters**. |

### F. How to Read and Interpret the Screen
- When **`0 Pending (Scope)`** and **`51` In-Scope approved**, all active scripts are ready for execution. The `36 Out-of-Scope / Historical` badge is informational—do not approve or delete historical test-harness scripts just to reduce that number.

### G. Step-by-Step Operating Instructions
1. Open **Approval Center** (`#/approvals`).
2. Review **All In-Scope (51)**; click **`Inspect`** on any script to open Automation Studio's source viewer and 13 gates.
3. When new/edited scripts appear under **Pending Human**: inspect each script, check validated candidates, click **`Approve`** or **`Approve Selected Pending`**, and enter `SCRIPT_APPROVER_ID` + `SCRIPT_APPROVER_TOKEN`.
4. To inspect legacy scripts without polluting active counts, click **`Out-of-Scope / Historical (36)`**.

### H. Practical Worked Example
In the accepted baseline, `51/51` scoped scripts show **`44 Policy Approved`** (`policy:INTELLIGENT`) and **`7 Human Approved`** (`qa_reviewer`), while **`Out-of-Scope / Historical (36)`** lists Story `#777` and `#999` records with an informational banner confirming they are excluded from active readiness.

### I. Common Mistakes and Troubleshooting
- *Approve checkbox disabled on a script*: Either the script is `VALIDATED != 'VALIDATED'` (must pass `TypeScriptValidator` first), already `APPROVED`, or belongs to `Out-of-Scope / Historical`.

### J. Related Modules
[Automation Studio](#chapter-34-automation-studio) · [Overview Dashboard](#chapter-31-overview-dashboard) · [Settings](#chapter-41-settings)

---

## Chapter 39. Reports and Analytics

### A. Purpose
Aggregates regression pass/duration trends, compatible pair comparisons, failure classifications, approval distributions, and per-module story coverage from persisted SQLite execution results.

### B. Navigation
- Sidebar: **Insights → Reports & Analytics** (`#/analytics`), or **`Full Analytics`** button in Overview.

### C. Actual Screenshot
![Reports and Analytics](demo_evidence/enterprise-indigo-redesign-20261127/09-reports-analytics.png)
*Figure 39.1: Reports & Analytics displaying Cumulative vs Latest Regression Pass Rate, Regression History (Last 12 Runs), Failure Classifications, Script Authorization Distribution, and Story & Module Coverage table.*

### D. Screen Walkthrough
1. **Top KPI Strip**: `Cumulative Pass Rate`, `Latest Regression Rate` (`100.00%` Run `#28`), `Total Tracked Runs` (`28`), `ADO Bugs Created` (`1`), plus quick **`Latest Regression (#28)`** and **`Compare Latest Two Regressions`** buttons.
2. **Middle Two Cards**: **Regression History (Last 12 Runs)** color-segmented pass/fail/warn bars with duration; **Failure Classifications & Authorizations** breakdown (`Policy: 44`, `Human: 7`, `Pending: 36` across all 87 tracked scripts, `Blocked: 0`).
3. **Bottom Coverage Table**: Lists all 10 User Stories (`#36`–`#45`), case counts, approved script ratios, `Latest Regression Slice` (`6/6`, `5/5`, `4/4`), and `Latest Story Run` links.

### E. Field and Metric Reference & Formulas

| Metric | Exact Formula | Scope & Limitation |
| --- | --- | --- |
| **Latest Regression Rate** | `round(100 * run.passed_tests / (run.passed_tests + run.failed_tests), 2)` | Covers latest `REGRESSION` run (`Run #28`: `51 / (51 + 0) = 100.00%`). |
| **Cumulative Pass Rate** | `sum(passed) / (sum(passed) + sum(failed))` across all `TestExecutionResult` rows | Includes historical failed runs (`Run #18`); does not reflect skipped/blocked tests. |
| **Comparable Pair Comparison** | Exact intersection of `(test_case_id, script_version_id)` between `Run A` and `Run B` | Skips pairs where script version changed or `script_version_id` is `NULL`. |

### F. How to Read and Interpret the Screen
Look at **Latest Regression Slice** column by column to confirm every module (`Registration` 5/5 through `Order Cancellation` 4/4) executed cleanly in Run `#28`. Remember that `Script Authorization Distribution` in Analytics inspects all `87` scripts (showing the `36` historical pending alongside `44` Policy + `7` Human).

### G. Step-by-Step Operating Instructions
1. Open **Reports & Analytics** (`#/analytics`).
2. Click **`Compare Latest Two Regressions`** (compares `Run #24` vs `Run #28`) → verify `Newly failed: 0 · Fixed: 0 · Persistent failures: 0`.
3. Click any story link in the **Story & Module Coverage** table to jump directly into its **Story Workspace**.

### H. Practical Worked Example
Comparing **Run `#24`** (`51/51`, `42.85 s`) vs **Run `#28`** (`51/51`, `35.63 s`) confirms identical exact-version coverage (`51/51`) across all 10 stories with `0` regressions introduced during dashboard UI redesign.

### I. Common Mistakes and Troubleshooting
- *Why `Cumulative Pass Rate` (`98.69%`) is lower than `Latest Regression Rate` (`100.00%`)*: Cumulative includes historical Run `#18` (`4` failures) and other past results; `100.00%` reflects the current state after the `SAVE10` fix.

### J. Related Modules
[Overview Dashboard](#chapter-31-overview-dashboard) · [Execution Center](#chapter-36-execution-center)

---

## Chapter 40. Notifications

### A. Purpose
Displays persisted SQLite lifecycle alerts (`EXECUTION_QUEUED`, `EXECUTION_STARTED`, `EXECUTION_PASSED`, `EXECUTION_FAILED`, `DEFECT_PROPOSAL_CREATED`, restart recovery alerts) with contextual deep links and read/unread tracking.

### B. Navigation
- Sidebar: **Insights → Notifications** (`#/notifications`), topbar bell button, or Overview **`Open Center`** button.

### C. Actual Screenshot
![Notifications Center](demo_evidence/enterprise-indigo-redesign-20261127/10-notifications.png)
*Figure 40.1: Notifications module filtering persisted alerts by event type and unread status with direct Story Workspace, Execution, and Defect deep links.*

### D. Screen Walkthrough
- **Header Toolbar**: Unread counter (`62 unread`), **Event Type** dropdown (`ALL` or specific `event_type`), **Unread only** checkbox, and **`Mark visible read`** button.
- **Notification Feed** (default 25 most recent, expandable via **`Show all`**): Each card displays event badge, title, `Unread` pill, timestamp, descriptive message, contextual navigation buttons (`Execution #<id>`, `Story #<id> Workspace`, `Defect #<id>`), and **`Mark read`**.

### E. Field and Metric Reference

| Notification Category | Actionable vs Informational | Recommended User Action |
| --- | --- | --- |
| `EXECUTION_FAILED` / `DEFECT_*` / `MANUAL_REVIEW` | **Actionable Alert** | Click `Execution #<id>` or `Defect #<id>` to investigate failures/proposals. |
| `EXECUTION_QUEUED` / `EXECUTION_STARTED` / `EXECUTION_PASSED` | **Informational Lifecycle Event** | Confirm completion; click `Mark read` once reviewed. |
| `Infrastructure Error` (`Interrupted by service restart`) | **Diagnostic Recovery Alert** | Re-run affected story in Story Workspace after verifying services. |

### F. How to Read and Interpret the Screen
Filter **`Unread only`** or filter by failure/defect event types first so informational `QUEUED`/`STARTED` messages do not obscure actionable alerts.

### G. Step-by-Step Operating Instructions
1. Click the Bell button in the topbar → opens `#/notifications`.
2. Check **`Unread only`** or select a specific event type.
3. Click **`Execution #<id>`** or **`Story #<id> Workspace`** to jump directly to context, or click **`Mark visible read`** to acknowledge processed batches.

### H. Practical Worked Example
After Run `#28` (`51/51 Passed`), Notifications logs `Regression execution queued`, `Regression execution started`, and `Regression execution passed` (`Run 28: 51 passed, 0 failed, 0 skipped`) with direct one-click jump to Execution `#28` and Story `#43`.

### I. Common Mistakes and Troubleshooting
- *Unread badge stays high during automated regression tests*: Each queued/started/passed run creates 3 persisted rows (`25`/`26`/`27`/`28` add 12 notifications). Use **`Mark visible read`** as part of triage hygiene.

### J. Related Modules
[Execution Center](#chapter-36-execution-center) · [Defect Management](#chapter-37-defect-management)

---

## Chapter 41. Settings

### A. Purpose
Provides read-only visibility into environment, Azure DevOps, Playwright, security/operator readiness, and theme preferences, alongside governed management of **Bring-Your-Own-LLM (BYOLLM)** providers and **Automation Approval Policies**.

### B. Navigation
- Sidebar: **Configuration → Settings** (`#/settings`).

### C. Actual Screenshot
![Settings Module](demo_evidence/enterprise-indigo-redesign-20261127/11-settings.png)
*Figure 41.1: Settings workspace showing Application & Environment, Azure DevOps Integration, AI/LLM Configuration, Approval Policies, Security & Operators, and Appearance tabs.*

### D. Screen Walkthrough & Tabs
1. **`Application & Environment` (Read-Only)**: `ShopEase`, `http://127.0.0.1:5001`, `local-demo`, `chromium · Headless · Workers: 1 · Timeout: 30000 ms`, `Regression Scope Story IDs: 36..45`, `Auto Execution Flags`.
2. **`Azure DevOps Integration` (Read-Only)**: `pgarg0471 / QA-Agent-Demo`, `PAT: Configured` (presence boolean only), `Webhook Secret: Configured`, column triggers (`Code Review`, `QA`, `QA Done`), `Publish ADO Results: Disabled`.
3. **`AI / LLM Configuration` (Editable — BYOLLM)**: Lists `Saved LLM Configurations` (`0` DB rows = `.env` OpenAI fallback) + form to **`Save Provider`** / **`Test Connection`** (`openai`, `custom_openai`, `ollama`; Fernet-encrypted API keys; rejects unsupported vendors and unsafe URLs).
4. **`Approval Policies` (Editable via `SCRIPT_APPROVER_ID`/`TOKEN`)**: Cards explaining `MANUAL`, `INTELLIGENT`, and `AUTONOMOUS`, mode selector, **`Review Policy Change`**, and read-only **`Evaluate Eligibility (Read-Only)`**.
5. **`Security & Operators` (Read-Only)**: Shows presence booleans (`Configured`/`Missing`) for Script Approver, Defect Approver, `manual_approval` defect mode, Fernet Encryption Key, and Remote Dashboard Token (`Local-Only (403 remote)`).
6. **`Appearance` (Client UI Preference)**: Toggle Dark/Light Enterprise Indigo theme and Collapsed/Expanded sidebar (`localStorage` only).

### E. Field and Metric Reference

| Tab | Editable via UI? | Requires `.env` Restart? | Authorization Required? |
| --- | :---: | :---: | :---: |
| `Application & Environment` | **No (Read-Only)** | Yes (`.env` / `application_context.json`) | N/A |
| `Azure DevOps Integration` | **No (Read-Only)** | Yes (`.env`) | N/A |
| `AI / LLM Configuration` | **Yes** (`POST /settings/llm`) | Only for `QA_AGENT_ENCRYPTION_KEY` | Endpoint/Schema validation |
| `Approval Policies` | **Yes** (`POST /settings/automation-policy`) | No (SQLite persisted) | `SCRIPT_APPROVER_ID` + `TOKEN` + Reason + Confirm |
| `Security & Operators` | **No (Read-Only)** | Yes (`.env`) | N/A |
| `Appearance` | **Yes** (`localStorage`) | No | None |

### F. How to Read and Interpret the Screen
Confirm `Security & Operators` displays `Configured` for Script Approver, Defect Approver, and Fernet Key before expecting governed workflows or encrypted BYOLLM storage to succeed. `Local-Only (403 remote)` means `DASHBOARD_ACCESS_TOKEN` is intentionally unset so public reverse-proxied requests cannot reach the UI.

### G. Step-by-Step Operating Instructions
1. **Read-Only Eligibility Check**: Open **Settings → Approval Policies** → click **`Evaluate Eligibility (Read-Only)`** → displays exact active-scope eligibility metrics without changing policy or approving anything.
2. **Authorized Policy Switch**: Select desired mode → click **`Review Policy Change`** → enter `SCRIPT_APPROVER_ID`, `SCRIPT_APPROVER_TOKEN`, justification reason, and confirm.
3. **Add/Test BYOLLM Provider**: Open **Settings → AI / LLM Configuration** → choose `openai`, `custom_openai`, or `ollama`, fill model/URL/key → click **`Test Connection`** → then **`Save Provider`**.

### H. Practical Worked Example
Under **`Approval Policies`**, active mode reads `INTELLIGENT (authorized by qa_reviewer)`, and clicking **`Evaluate Eligibility (Read-Only)`** prints: `Scope: 51 current versions · 51 validated · 51 approved (Human: 7, Policy: 44) · 0 pending · 0 blocked · 48 eligible for policy approval.`

### I. Common Mistakes and Troubleshooting
- *Cannot save API key (`QA_AGENT_ENCRYPTION_KEY must be configured`)*: Generate a Fernet key in PowerShell, add it to root `.env`, and restart TestBeyond (`run.py`).
- *Unsupported provider error*: Azure OpenAI, Claude, and Gemini are intentionally rejected; use OpenAI, an OpenAI-compatible gateway (`custom_openai`), or local `ollama`.

### J. Related Modules
[Approval Center](#chapter-38-approval-center) · [Overview Dashboard](#chapter-31-overview-dashboard)

---

## Chapter 42. Dashboard Task-Based Quick Reference

| User Question / Task | Navigation Path | Action to Perform | Expected Outcome |
| --- | --- | --- | --- |
| Where do I see overall quality? | Sidebar → **Overview** (`#/overview`) | Inspect 4×2 KPIs, Latest Regression Summary & Release Guidance | Displays `51/51` approved scope, `100.00%` latest pass rate, release posture |
| Where do I find a user story? | Sidebar → **User Stories** (`#/stories`) | Filter by column or search `#id`/title | Lists all 10 stories with Live vs DB status & coverage |
| Where do I read acceptance criteria? | **User Stories** (`Details`) or **Story Workspace → 1. Story Details** | Expand **Original Acceptance Criteria** (`Show full requirement`) | Proportional verbatim AC & description text |
| Where do I inspect test cases? | Sidebar → **Test Cases** (`#/cases`) | Filter by story/feasibility/approval and select case | Displays preconditions, steps, expected results, script mapping |
| Where do I inspect generated Playwright code? | Sidebar → **Automation Studio** (`#/automation`) | Select script in Configured Scope | Syntax-highlighted TS code, SHA-256, copy button, version diff |
| Where do I inspect 13 quality gates? | **Automation Studio** (scroll below viewer) | Review **13-Gate Automated Quality Evaluation** | Per-gate `PASSED`/`FAILED`/`UNVERIFIED`, method & evidence refs |
| How do I approve a pending script? | Sidebar → **Approval Center** (`#/approvals`) | Check validated pending item → **`Approve`** + operator creds | Binds `APPROVED` to exact `version_id` & SHA-256 |
| How do I execute one story? | **Story Workspace** (`#/workspace/<id>`) | Click prominent **`Execute Story`** or **`Execute All Approved`** | Queues `STORY` run after operator auth; ADO board untouched |
| How do I execute one test case? | **Story Workspace → 2. Test Cases & Execution** | Check 1 case checkbox → **`Execute Selected (1)`** + auth | Queues `MANUAL` run for that case only |
| How do I rerun failed tests? | **Story Workspace** or **Execution Center** (`#/executions/<id>`) | Click **`Rerun Failed`** + operator auth | Queues `RERUN` (`mode=failed`) for exact failed version-linked cases |
| How do I run full regression? | **Execution Center** (`#/executions`) | Click **`Run Full Regression`** + operator auth | Queues `REGRESSION` across all `51` scoped cases |
| Where do I inspect screenshots & traces? | **Execution Center** or **Defect Management** | Click **`Screenshot`** / **`Trace`** / **`HTML Report`** links | Downloads verified artifact securely (`as_attachment=True`) |
| Where do I investigate a failure? | **Execution Center** (per-case rows) or **Defect Management** (`Detected Failures` / `Failure Analyses`) | Review `Expected vs Actual`, `category`, & trace | Identifies `Application defect` vs locator/data/infra issue |
| Where do I approve a defect proposal? | **Defect Management** (`#/defects`) → `Pending Proposals` | Click **`Approve & Publish ADO Bug`** + `DEFECT_APPROVER_*` | Creates verified ADO Bug with attachments & links |
| Where do I find published ADO bugs? | **Defect Management** (`Published ADO Defects`) or **Story Workspace → 5. Defects** | Click **`Open ADO Bug #97`** | Opens `Bug #97` in Azure DevOps |
| Where do I compare two runs? | **Story Workspace → 4. Execution History**, **Execution Center**, or **Reports & Analytics** | Select baseline vs comparison → **`Compare`** | Lists `newly_failed`, `fixed`, `persistent_failures` for matching versions |
| Where do I change the LLM provider? | **Settings → AI / LLM Configuration** | Fill `openai` / `custom_openai` / `ollama` → **`Test Connection`** → **`Save Provider`** | Saves Fernet-encrypted default provider cleanly |
| Where do I change approval policies? | **Settings → Approval Policies** | Select mode → **`Review Policy Change`** + operator auth & reason | Reconciles policy mode and audits decision |
| How do I sync Azure DevOps metadata? | **User Stories** or **Story Workspace** | Click **`Sync Live ADO`** | Refreshes read-only Live ADO column/state/rev cleanly |
| Where do I inspect release guidance? | **Overview** or **Execution Center** (Run Detail) | Read **Release Guidance & Human Governance** banner | Displays `READY` / `REVIEW` / `HOLD` plus mandatory human sign-off rule |

---

# PART VIII — API REFERENCE AND TROUBLESHOOTING

## Chapter 43. Complete API Reference

All routes below were extracted directly from `agent/web/app.py`, `agent/web/dashboard.py`, and `agent/web/webhook.py`. Unless noted, all `/api/dashboard/*` routes enforce `protect_public_dashboard()` (localhost-only or valid `X-Dashboard-Token` → else `HTTP 403`).

### 43.1 Core UI, Static & Webhook Routes

| Method | URL Path | Purpose & Handler | Auth & Constraints | Status Codes |
| --- | --- | --- | --- | --- |
| `GET` | `/` | Renders Enterprise Indigo shell (`dashboard.index`) | Localhost / `X-Dashboard-Token` | `200`, `403` |
| `GET` | `/static/<path:filename>` | Serves `agent/static/{css,js}/*` (`static`) | Localhost / `X-Dashboard-Token` | `200`, `404` |
| `POST` | `/api/webhooks/azure-devops` | Receives ADO `workitem.updated` (`webhook.azure_devops_webhook`) | `WEBHOOK_SECRET` (`X-Webhook-Secret` / Bearer / `?secret=`); async `ThreadPoolExecutor(4)` | `202` accepted, `200` dup/ignored, `400`, `401` |

### 43.2 Telemetry, Stories, Test Cases & Failures (`dashboard.py`)

| Method | URL Path | Purpose | Side Effects & Notes | Status Codes |
| --- | --- | --- | --- | --- |
| `GET` | `/api/dashboard/stats` | Cumulative KPI counts across stories, cases, scripts, runs, results, bugs | Read-only SQLite aggregate | `200`, `403` |
| `GET` | `/api/dashboard/stories` | All tracked stories with coverage, approval split, `latest_story_run`, `latest_regression_run`, `last_synced_at`, `latest_webhook_*`, `stage_is_historical`, `live_ado` | Read-only | `200`, `403` |
| `GET` | `/api/dashboard/stories/<int:story_id>/details` | Story details, sanitized description/AC, executable case list, scripts, audit logs, runs, defects | Read-only | `200`, `404` |
| `GET` | `/api/dashboard/stories/live-metadata` | Batch read-only ADO `GET wit/workitems` (`?refresh=1`, optional `?ids=36,43`) | **Read-only** (`_LIVE_ADO_META_CACHE`); zero lifecycle triggers | `200`, `400` |
| `POST` | `/api/dashboard/stories/<int:story_id>/execute` | **[Consequential]** Queue selected (`MANUAL`) or all approved (`STORY`) tests for story | Requires `SCRIPT_APPROVER_ID`, `X-Script-Approver-Token`, `confirm: true`; checks target & `409` active run | `202`, `400`, `403`, `404`, `409` |
| `GET` | `/api/dashboard/test-cases` | All test cases joined with story title, steps, script version & latest result | Read-only | `200`, `403` |
| `GET` | `/api/dashboard/failures` | Failed/Timed Out results joined with `FailureAnalysis` & `BugMapping` (up to 200) | Read-only | `200`, `403` |
| `POST` | `/api/dashboard/trigger` | **[Consequential]** Manual workflow dispatch (`CODE_REVIEW`, `QA`, `QA_DONE`) | Localhost / dashboard token; delegates to `WorkflowOrchestrator` | `200`, `400`, `500` |

**Example — Story Workspace Execution (`POST /api/dashboard/stories/43/execute`):**
```json
// Request Headers: X-Script-Approver-Token: <SCRIPT_APPROVER_SECRET>
// Request Body:
{
  "operator_id": "qa_reviewer",
  "confirm": true,
  "test_case_ids": [38]
}
// Response HTTP 202:
{
  "status": "QUEUED",
  "execution_run_id": 25,
  "story_id": 43,
  "execution_type": "MANUAL",
  "selected_script_ids": [68],
  "selected_case_ids": [38],
  "excluded_count": 0
}
```

### 43.3 Execution Runs, Artifacts, Reruns & Comparison (`dashboard.py`)

| Method | URL Path | Purpose | Side Effects & Constraints | Status Codes |
| --- | --- | --- | --- | --- |
| `GET` | `/api/dashboard/executions` | List up to 200 runs (optional `?story_id=`, `?execution_type=`, `?status=`) | Read-only | `200`, `403` |
| `GET` | `/api/dashboard/executions/<int:run_id>` | Full run summary, frozen/live explanation, results, artifacts, defect proposals, logs | Read-only | `200`, `404` |
| `GET` | `/api/dashboard/executions/<int:run_id>/artifacts/<path:artifact>` | Download screenshot, trace, JSON or HTML report under run directory | Path-validated; `as_attachment=True` | `200`, `404` |
| `POST` | `/api/dashboard/executions/<int:run_id>/cancel` | **[Consequential]** Cancel `Queued` execution (`cancel_requested = 1`) | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true`; cannot stop running subprocess | `200`, `400`, `403` |
| `POST` | `/api/dashboard/executions/<int:run_id>/rerun` | **[Consequential]** Queue `all`, `failed`, `selected` (`result_ids`), or `module` (`story_id`) rerun | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true`; blocks if original active or unlinked (`409`) | `202`, `400`, `403`, `404`, `409` |
| `GET` | `/api/dashboard/executions/<int:run_id>/compare/<int:other_id>` | Compare identical `(test_case_id, script_version_id)` pairs between runs | Read-only | `200`, `404` |

### 43.4 Scripts, Versions, Attestations & Quality Evaluations (`dashboard.py`)

| Method | URL Path | Purpose | Auth & Constraints | Status Codes |
| --- | --- | --- | --- | --- |
| `GET` | `/api/dashboard/script-reviews` | Current script reviews, assertions, 13-gate eval, `in_execution_scope`, `scope_status` | Read-only (`persist=False, use_llm=False`) | `200`, `403` |
| `POST` | `/api/dashboard/scripts/evaluate` | Persist read-only 13-gate evaluations across `regression_story_ids` (`use_llm`, `force_llm`) | Read-only governance (writes `script_quality_evaluations` only) | `200`, `409` |
| `POST` | `/api/dashboard/scripts/<int:script_id>/approve` | **[Consequential]** Human-approve exact `version_id` & `content_hash` | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true` + `_reviewed_source_on_disk` | `200`, `400`, `403`, `404`, `409` |
| `POST` | `/api/dashboard/scripts/approve-reviewed` | **[Consequential]** Batch-approve 1–100 exact `(id, version_id, content_hash)` items atomically | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true` | `200`, `400`, `403`, `409` |
| `POST` | `/api/dashboard/scripts/<int:script_id>/review` | **[Consequential]** Reject or request regeneration on exact version | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true` | `200`, `403`, `404`, `409` |
| `POST` | `/api/dashboard/scripts/<int:script_id>/validate` | **[Consequential]** Re-run `TypeScriptValidator` on disk bytes and append validation record | `SCRIPT_APPROVER_ID` + `TOKEN` | `200`, `400`, `403`, `404`, `409` |
| `GET` | `/api/dashboard/scripts/<int:script_id>/versions` | Return all immutable versions, validations, and approval decisions | Read-only | `200`, `404` |
| `GET` | `/api/dashboard/scripts/<int:script_id>/versions/compare` | Unified diff between `?left=<vid>&right=<vid>` | Read-only | `200`, `400`, `404` |
| `POST` | `/api/dashboard/scripts/<int:script_id>/versions/<int:version_id>/restore` | **[Consequential]** Restore old snapshot as new unapproved `MANUAL_REVIEW` version | `SCRIPT_APPROVER_ID` + `TOKEN` + `confirm: true` + `reason` | `200`, `400`, `403`, `409` |
| `GET` | `/api/dashboard/scripts/<int:script_id>/recovered-sources` | Return provenance-labeled recovered historical script sources | Read-only | `200`, `404` |
| `GET,POST` | `/api/dashboard/scripts/<int:script_id>/attestation` | Read or record human boolean attestations (`ATTESTATION_FIELDS`) | `POST` requires `SCRIPT_APPROVER_*` + `confirm: true` | `200`, `400`, `403`, `404` |
| `GET` | `/api/dashboard/scripts/<int:script_id>/review-evidence` | Download hash-verified isolated Chromium JSON report (`demo_evidence/`) | Verifies SHA-256 against current version | `200`, `404` |

### 43.5 Defects, Notifications, Policies & Settings (`dashboard.py`)

| Method | URL Path | Purpose | Auth & Constraints | Status Codes |
| --- | --- | --- | --- | --- |
| `GET` | `/api/dashboard/defects` | All defect proposals & ADO bugs with composed ReproSteps, attachments, validation | Read-only | `200`, `403` |
| `POST` | `/api/dashboard/defects/<int:mapping_id>/approve` | **[Consequential]** Claim proposal & publish live ADO Bug with attachments & verification | `DEFECT_APPROVER_ID` + `X-Defect-Approver-Token` + `confirm` + `approval_reason` + `proposal_version` | `200`, `400`, `403`, `404`, `409`, `502` |
| `POST` | `/api/dashboard/defects/<int:mapping_id>/edit` | **[Consequential]** Update proposal text fields (`proposal_version + 1`) | `DEFECT_APPROVER_*` + `confirm: true` + `reason` | `200`, `400`, `403`, `404`, `409` |
| `POST` | `/api/dashboard/defects/<int:mapping_id>/review` | **[Consequential]** Record human `REJECT` or `DEFER` without touching ADO | `DEFECT_APPROVER_*` + `reason` + exact `proposal_version` | `200`, `400`, `403`, `404`, `409` |
| `POST` | `/api/dashboard/defects/<int:mapping_id>/reconcile` | **[Consequential]** Resolve uncertain `APPROVED_CREATING`/`CREATE_SENT` (`NOT_CREATED` / `LINK_EXISTING`) | `DEFECT_APPROVER_*` + `confirm: true` + `reason` + exact `proposal_version` | `200`, `400`, `403`, `404`, `409` |
| `GET` | `/api/dashboard/defects/<int:mapping_id>/history` | Chronological `DefectApprovalAudit` log for proposal | Read-only | `200`, `404` |
| `GET` | `/api/dashboard/notifications` | Latest 200 persisted notifications | Read-only | `200`, `403` |
| `GET` | `/api/dashboard/notifications/unread-count` | Unread count (`{"unread": N}`) | Read-only | `200`, `403` |
| `POST` | `/api/dashboard/notifications/<int:notification_id>/read` | Marks notification read (`read_at = utcnow`) | Localhost / dashboard token | `200`, `404` |
| `GET,POST` | `/api/dashboard/settings/automation-policy` | Read or change (`MANUAL`/`INTELLIGENT`/`AUTONOMOUS`) & reconcile scope | `POST` requires `SCRIPT_APPROVER_*` + `confirm: true` + `reason` | `200`, `400`, `403` |
| `GET` | `/api/dashboard/settings/automation-policy/eligibility` | Read-only 13-gate readiness snapshot across `regression_story_ids` | Read-only | `200`, `409` |
| `GET,POST` | `/api/dashboard/settings/llm` | List masked BYOLLM configs or save Fernet-encrypted `openai`/`custom_openai`/`ollama` | `POST` checks URL SSRF & numeric ranges | `200`, `201`, `400` |
| `POST` | `/api/dashboard/settings/llm/test` | Test supplied provider credentials/endpoint live (`max_tokens=5`) | SSRF validated | `200`, `400` |
| `GET` | `/api/dashboard/settings/status` | Non-secret environment, Playwright, ADO, scope & credential boolean status | Read-only (zero secrets) | `200`, `403` |

---

## Chapter 44. Logging, Reports and Evidence

- **Service Logs**: Terminal stdout/stderr (captured when run interactively) plus log files (`qa-agent.log`, `qa-agent-error.log`, `shopease.log`, `shopease-error.log`, `ngrok.log`, `debug.log`) in project root.
- **Database Lifecycle Logs (`audit_logs`, `notifications`)**: Every transition, execution queue/start/pass/fail, approval, attestation, policy switch, and defect state change writes structured audit rows.
- **Execution Artifacts (`automation/execution-artifacts/run-<id>-<run_key>/`)**:
  - `staged-tests/`: Exact SHA-256 verified copies executed by Playwright.
  - `results.json`: Playwright JSON reporter artifact (`stats`, `suites`, `specs`, `tests`, `results`, `attachments`).
  - `html-report/index.html`: Self-contained Playwright HTML report (downloaded as attachment via `/api/dashboard/executions/<id>/artifacts/html-report/index.html`).
  - `test-output/`: Per-failure `test-failed-*.png` screenshots, `trace.zip` recordings, and `error-context.md` snapshots.
- **Artifact Path Relocation Compatibility**: `Settings.resolve_relocated_path()` (`agent/config.py`) transparently maps legacy absolute paths (such as pre-rename `C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent\...`) to the current `TestBeyond` root during report retrieval and validation.

### Inspecting Playwright Trace Archives Locally
```powershell
Set-Location 'C:\Bangalore Summit Projects\TestBeyond\automation'
npx playwright show-trace ".\execution-artifacts\<run-dir>\test-output\<case-dir>\trace.zip"
```

---

## Chapter 45. Troubleshooting and Recovery

| Symptom | Likely Cause | Diagnostic Command / Check | Corrective Action |
| --- | --- | --- | --- |
| **Wrong Python / `ModuleNotFoundError`** | Running system Python instead of `ai_env` Conda | `& 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' --version` | Always launch with `ai_env\python.exe` or `conda activate ai_env`. |
| **pip/npm dependency failures** | Installing packages globally or in root folder | Check `TestBeyond/automation/package-lock.json` | Run `npm ci` inside `automation/`; do not overwrite working `ai_env`. |
| **Port `8000` or `5001` already in use** | Prior daemon still running | `Get-NetTCPConnection -LocalPort 5001,8000 -State Listen` | Inspect PID via `Win32_Process`; stop only the intended stale PID. |
| **Startup crash (`QA_AGENT_ENCRYPTION_KEY` / syntax)** | Corrupt `.env` or bad migration | Check startup terminal trace & `qa_agent.log` | Fix `.env` key cleanly; check `PRAGMA integrity_check`. |
| **`sqlite3.OperationalError: database is locked`** | Long-running process or concurrent external writer | Check open DB browser tools or `execution_runs` (`Running`) | Close external DB locks; `database.py` (`timeout: 30`) + `execution.py` already commit before Playwright. |
| **Database integrity error** | Abrupt disk corruption | `PRAGMA integrity_check;` on `mode=ro` URI | Stop intended service, preserve damaged copy, restore from latest `qa_agent.before-*.db` backup. |
| **Missing Playwright browser binary** | Cache missing from `.playwright-browsers` | Check `automation/.playwright-browsers/chromium-1255` | Set `PLAYWRIGHT_BROWSERS_PATH` and run `npx playwright install chromium` inside `automation`. |
| **TypeScript `tsc --noEmit` error** | Invalid generated/edited `.spec.ts` | `Set-Location automation; npm.cmd run typecheck` | Inspect failing file in Automation Studio or fix TS error cleanly. |
| **ShopEase unavailable (`ECONNREFUSED 127.0.0.1:5001`)** | ShopEase process not started | `Invoke-WebRequest http://127.0.0.1:5001/` | Start Terminal 1 (`ShopEase/app.py` with `SHOPEASE_TEST_FIXTURES=true`). |
| **Incorrect `TEST_BASE_URL` or `unapproved` env** | `.env` misconfigured or prod host | Check Settings → `Application & Environment` | Set `TEST_BASE_URL=http://127.0.0.1:5001` & `TEST_ENVIRONMENT=local-demo`; restart TestBeyond. |
| **Azure DevOps `401` / `403` error** | Expired/revoked PAT or missing Work Items Read/Write scope | `GET /api/dashboard/stories/live-metadata?refresh=1` | Rotate `AZURE_DEVOPS_PAT` in private `.env` and restart TestBeyond. |
| **Webhook returns `401 Unauthorized`** | Missing/mismatched `X-Webhook-Secret` | Inspect ADO Service Hook headers & `ngrok` `:4040` | Match ADO secret header to `.env` `WEBHOOK_SECRET`. |
| **Live ADO webhook never reaches local `:8000`** | `ngrok` tunnel down or stale URL in ADO Service Hook | Open `http://127.0.0.1:4040` | Restart `ngrok http --url=... 8000` and verify Service Hook URL matches. |
| **Webhook returns `200 DUPLICATE_SKIPPED`** | Idempotent retry of same `event_id` | Normal behavior logged in `webhook_events` | No action required; prevents duplicate case/run execution. |
| **Stale DB column/rev (e.g., Story `#43` shows `Code Review` / `Rev 2`)** | Legacy DB fields updated only on Code Review | Compare `Live ADO` badge vs `DB synced` | Click **`Sync Live ADO (Read-Only)`**; live status displays accurately without triggering runs. |
| **LLM auth error (`401`) or quota exceeded** | Bad key, expired credits, or wrong base URL | Settings → AI / LLM → **`Test Connection`** | Update key/model/Ollama endpoint; TestBeyond fails cleanly to `MANUAL_REVIEW` / fallback. |
| **Invalid LLM JSON schema response** | Non-JSON / malformed reply from custom model | Check logs for `LLM returned unexpected JSON schema` | Lower temperature (`0.0–0.2`), enable JSON-capable model, or rely on deterministic fallback. |
| **Gate 12 / Gate 13 `UNVERIFIED` or script blocked** | Missing fresh (`<=168h`) run or semantic review | Inspect Automation Studio 13-gate table | Run Story in Story Workspace (to record fresh pass) & click **`Evaluate All Current Versions`**. |
| **`HTTP 403` on operator action** | Wrong `SCRIPT_APPROVER_*` or `DEFECT_APPROVER_*` | Settings → `Security & Operators` | Verify correct credential pair for Script vs Defect roles in `.env`. |
| **Locator / Application failure in Playwright** | UI selector changed vs AUT bug | Inspect `FailureAnalysis`, `Screenshot`, and `Trace` in Execution Center | If real bug → Defect Management; if locator drift → regenerate/update script & re-approve. |
| **Missing screenshot/trace artifact link** | Path relocated or Playwright output skipped | Check `automation/execution-artifacts/run-<id>-*/` | `Settings.resolve_relocated_path` handles moved roots; otherwise re-run test. |
| **Duplicate defect proposals (`#1, #3, #4`)** | Distinct per-case assertion messages hit same bug | Defect Management → **Duplicate Assessment** | Publish once (`Bug #97`); use **`Reject`** or **`Defer`** on duplicate proposals. |
| **Uncertain ADO defect state (`CREATE_SENT`)** | Network drop during `POST wit/workitems/$Bug` | Defect Management banner shows Reconciliation actions | Check ADO manually first, then click **`Not Created in ADO`** or **`Link Existing ADO Bug`**. |
| **Dashboard JS error / stale cached CSS/JS** | Browser cache holding pre-polish asset | DevTools Console + Hard Reload (`Ctrl+Shift+R`) | Perform `Ctrl+Shift+R` and verify `node --check agent/static/js/*.js`. |

> **Backup & Recovery Guidance:** Never run destructive database resets as troubleshooting. Preserve `qa_agent.db` and create an online SQLite backup (`sqlite3.connect(src).backup(dst)`) before manual maintenance.

---

# PART IX — DEMONSTRATION HANDBOOK

## Chapter 46. Demo Preparation

Verify every item below 10 minutes before presenting:
- [ ] **Terminal 1**: ShopEase running at `http://127.0.0.1:5001` with `SHOPEASE_TEST_FIXTURES=true` (`HTTP 200`).
- [ ] **Terminal 2**: TestBeyond running at `http://127.0.0.1:8000` (`HTTP 200`).
- [ ] **Terminal 3 (if live ADO webhooks needed)**: `ngrok` forwarding `8000` (`http://127.0.0.1:4040` active; public `/api/dashboard/stats` returning `HTTP 403`).
- [ ] **Browser**: Chrome open to `http://127.0.0.1:8000/#/overview` (Dark or Light theme cleanly set; DevTools closed unless demonstrating network/console cleanliness).
- [ ] **Azure DevOps Tab**: Open `https://dev.azure.com/pgarg0471/QA-Agent-Demo/_boards/board/t/QA-Agent-Demo%20Team/Stories` showing Stories `#36–#45` and **Bug `#97`**.
- [ ] **Readiness State**: `Policy: INTELLIGENT`, `51/51` scoped scripts approved (`0` pending, `0` blocked), **`Run #28`** (`51/51 Passed`), and credentials (`qa_reviewer` / operator token) noted privately off-screen (never paste tokens on shared screens!).
- [ ] **Backups & Restraint**: Confirm `qa_agent.before-shopease-extract-20261127.db` & `ShopEase/shopease.before-extract-20261127.db` exist; do **not** create duplicate bugs or move ADO stories unnecessarily during rehearsal.

---

## Chapter 47. Complete End-to-End Demonstration

| Step | Topic & Target Screen | Action & What to Highlight Verbally | Expected Outcome & Fallback | Est. Time |
| --: | --- | --- | --- | --: |
| **1–2** | **Intro & Business Problem** (`#/overview`) | Introduce **TestBeyond**: *"Autonomous execution. Human governance."* Contrast manual sprint testing bottlenecks with end-to-end story-to-regression automation. | Audience grasps problem & platform philosophy. | 1.5m |
| **3–4** | **Architecture & Standalone ShopEase** (`:5001`) | Show `http://127.0.0.1:5001` catalog in a browser tab; emphasize ShopEase is completely decoupled and tested purely over HTTP (`TEST_BASE_URL`). | ShopEase storefront loads (`HTTP 200`). | 1.5m |
| **5** | **Overview Dashboard** (`#/overview`) | Walk through the **4×2 KPI grid**: `10` stories, `51` cases, `51/51` approved (`44` Policy + `7` Human), `0` pending in scope (`+ 36 historical`), `100.00%` Run `#28`, `REVIEW` release banner. | Clean dark/light theme toggle if desired. | 2.0m |
| **6–7** | **ADO Requirements & Code Review** (`#/stories/43` + ADO Board) | Show Story `#43` (`Discount Coupon Application`): click **Sync Live ADO** → highlight **`Live: QA · Rev 6`** vs **`DB synced: Code Review · Rev 2`** and proportional `SAVE10` acceptance criteria. | Live ADO metadata refreshes safely with zero workflow triggers. | 2.0m |
| **8–9** | **Test Cases & Playwright Scripts** (`#/cases`, `#/automation`) | Show Case `#83` (`SAVE10`) preconditions/steps → click **`Automation Studio`** (`Script #68`, syntax-highlighted TypeScript, `sha256` hash). | Proves strict traceability from AC → Case → TypeScript. | 2.0m |
| **10–12** | **Immutable Versions, 13 Gates & Policies** (`#/automation`, `#/approvals`, `#/settings`) | Expand **Immutable Version History** (`v1`→`v3`), scroll through **13 quality gates** (`13/13 PASSED`), open **Approval Center** (showing `Out-of-Scope / Historical (36)` separation) & **Settings → Approval Policies** (`MANUAL`, `INTELLIGENT`, `AUTONOMOUS`). | Demonstrates cryptographic safety & `44 Policy + 7 Human` governance. | 2.5m |
| **13** | **Webhook-Driven Execution Concept** (`#/workspace/43` / `Run #16`) | Explain that human Kanban moves (`Code Review` → `QA` → `QA Done`) trigger automated runs via ngrok + `WEBHOOK_SECRET`, referencing Run `#16` (`STORY` 6/6) and Run `#17` (`REGRESSION` 51/51). | Fallback: show historical Run `#16` in Execution Center without forcing an ADO board edit. | 1.0m |
| **14–16** | **Live Story Workspace Execution & Selection** (`#/workspace/43`) | Open Story `#43` (lands directly on `2. Test Cases & Execution`). Check **Case `#83`** → click **`Execute Selected (1)`** (or **`Execute Story`**), authenticate privately in masked modal, watch `3.5 s` live polling complete (`1/1 Passed`) and inspect inline results + HTML/JSON report links. | Live run succeeds against ShopEase (`:5001`) without moving ADO Story `#43`. Fallback: inspect `Run #25` & `Run #26`. | 3.0m |
| **17–21** | **Controlled Defect Case Study & Bug `#97`** (`#/executions/18`, `#/defects`, ADO Bug `#97`) | Open **Run `#18`** (`2P / 4F`): show `Application defect` classification (`₹50` vs `₹100` on `SAVE10`). Switch to **Defect Management** (`Published ADO Defects`) → show **Bug `#97`** payload preview, attachments, audit log, and open live ADO Bug `#97` showing screenshots, traces & links. Point out proposals `#1, #3, #4` remain `PENDING_APPROVAL` under duplicate assessment. | Avoids creating duplicate bugs live. *(Optional advanced fresh defect rehearsal requires explicit authorization, isolated DB backup, controlled code toggle, and documented restoration afterwards.)* | 3.5m |
| **22–24** | **Fix Verification Reruns, Full Regression & Release Guidance** (`#/executions/27`, `#/executions/28`) | Show **Run `#27`** (`RERUN` failed-only: `4/4 Passed` vs Run `#18`) and **Run `#28`** (`REGRESSION`: `51/51 Passed` in `35.63 s`), explaining why Release Guidance still says `ELIGIBLE WITH HUMAN REVIEW` until humans sign off & triage `#1, #3, #4`. | Demonstrates closed-loop fix verification without overclaiming autonomy. | 2.0m |
| **25–27** | **Analytics, BYOLLM & Close** (`#/analytics`, `#/settings`, `#/overview`) | Click **`Compare Latest Two Regressions`** in Reports & Analytics (`Run #24` vs `Run #28`), show **Settings → AI / LLM Configuration** (`openai` / `custom_openai` / local `ollama` + Fernet encryption), and close on **"Autonomous execution. Human governance."** | Clean, compelling finish within ~22–25 mins. | 2.5m |

---

## Chapter 48. Demo Variants

| Plan | Target Audience | Sequence of Screens & Scope | Live Actions vs Historical Evidence | Closing Message |
| --- | --- | --- | --- | --- |
| **5-Minute Executive** | VP Engineering, Directors, PMs | Overview (`#/overview`) → Story Workspace (`#/workspace/43`) → Defect Management (`Bug #97`) → Execution Center (`Run #28`) | **Live:** Overview navigation + Story `#43` summary; **Historical Evidence:** `Run #18` → `Bug #97` → `Run #28` (`51/51`) | Autonomous speed across 51 tests in `35.6 s` with mandatory human bug & release sign-off. |
| **15-Minute Product** | QA Leads, Scrum Masters, Product Owners | ShopEase (`:5001`) → Overview → User Stories (`Live ADO` sync) → Story Workspace (live 1-case execution) → Defect Management (`Bug #97`) → Approval Center | **Live:** Sync ADO read-only + 1-case `Execute Selected` + Light/Dark switch; **Evidence:** `Run #18` / `#27` / `#28` | Complete requirement-to-regression traceability with zero ADO workflow lock-in. |
| **30-Minute Technical** | Architects, SDETs, SecOps | Full Chapters 4–25 flow: Overview → Stories → Cases → Automation Studio (TS code, SHA-256, 13 gates, diff) → Story Workspace (`Execute Story` + Compare) → Execution Center (`Run #18` trace + `Run #28` HTML) → Defects (`Bug #97` audit) → Approval Center (`Out-of-Scope` filter) → Settings (BYOLLM SSRF + `403` proxy guard) | **Live:** Live sync, selected-case execution, run comparison, eligibility check, BYOLLM overview; **Evidence:** `Run #18`–`#28`, `Bug #97`, isolated backups | Cryptographically hash-bound execution versions, classification-aware policy resilience, cleanly decoupled AUT. |

### Offline Fallback Demonstration Plan
If Azure DevOps, OpenAI, or `ngrok` is offline during a presentation:
1. Run ShopEase (`:5001`) and TestBeyond (`:8000`) purely locally (`qa_agent.db` holds all 10 stories, 51 cases, 156 versions, Runs `#1–#28`, and Bug `#97` payload locally!).
2. If ShopEase cannot start, walk through static Playwright HTML/JSON reports under `automation/execution-artifacts/` and high-resolution screenshots under `demo_evidence/enterprise-indigo-polish-20261127/` and `demo_evidence/enterprise-indigo-redesign-20261127/`.

---

# PART X — ACCEPTANCE, LIMITATIONS AND MAINTENANCE

## Chapter 49. Verified MVP Acceptance Results

### 49.1 Accepted Baseline Summary (`2026-11-27`)
- **Dashboard & UI**: `11` modules (Enterprise Indigo dark & light themes), verified in headless Chromium (`1440x900`, `1024x768`, `1280x720`) with **zero console, page, or API errors**.
- **Scope & Governance**: `10` tracked User Stories (`#36–#45`), `51` scoped Test Cases, **`51/51` approved scoped scripts** (`44` policy-authorized under **`INTELLIGENT`** + `7` human-authorized, `0` pending in scope, `0` blocked in scope), `36` historical/out-of-scope records (`#777`, `#999`) preserved and separated, **`156` immutable script versions**, and **`10` SQLite immutability/append-only triggers**.
- **Automated Test Baselines** (reported distinctly—targeted tests are NOT added to full-suite totals):
  - **TestBeyond Full Python Suite**: **`215 passed`** (`0` failed, `60.11 s` after dashboard redesign).
  - **Standalone ShopEase Python Suite**: **`34 passed`** (`0` failed, `2.54 s`).
  - **Combined Full-Suite Baseline**: **`249 passed`**.
  - **Final Polish Targeted Test Run**: **`28 passed in 10.94s`** (covering dashboard redesign APIs, scope filtering, read-only live ADO metadata, security, trend parity, rerun/comparison APIs, and execution version linkage).
  - **TypeScript & JS Validation**: `npm.cmd run typecheck` (`tsc --noEmit`) exited `0`; `node --check` passed on all 4 modular JS files.
- **Database Integrity**: Both `qa_agent.db` and `ShopEase/shopease.db` passed `PRAGMA integrity_check` (`('ok',)`).
- **Latest Live Regression (`Run #28`)**: **`51/51` Passed** (`100.0%`, `0` failed, `0` skipped, `0` blocked, **`35.627 s`**, `51/51` exact-version linked).
- **Defect Pipeline**: Azure DevOps **Bug `#97`** (`rev: 2`, `state: New`) preserved with `4` attachments and `2` links; proposals `#1`, `#3`, `#4` remain untouched (`PENDING_APPROVAL`).

### 49.2 Chronological Verified Execution History (`qa_agent.db`)

| Runs | Story | Type | Status | Passed / Total | Duration | Significance |
| --- | --- | --- | --- | --- | ---: | --- |
| `#1–#8, #10, #12–#15` | `#777` / `#36` | `REGRESSION` / `STORY` | `Blocked` / `Infra Error` / `Failed` | `0 / 0` | `—` / `<=895ms` | Early setup/pre-path-fix runs with `0` executed tests (distinguished from assertion failures) |
| `#9`, `#11` | `#36` | `STORY` / `REGRESSION` | `Passed` | `5 / 5` | `6.25 s` / `6.47 s` | Early Story `#36` runs (Run `#11` predates `script_version_id` linkage) |
| `#16` | `#43` | `STORY` | `Passed` | `6 / 6` | `14.26 s` | Live `QA` webhook execution of Story `#43` |
| `#17` | `#43` | `REGRESSION` | `Passed` | `51 / 51` | `51.08 s` | Full 51-case `QA Done` regression baseline |
| `#18` | `#43` | `STORY` | `Failed` | `2 / 6` (`4F`) | `39.48 s` | Controlled `SAVE10` 5% defect capture → `Bug #97` + proposals `#1–#4` |
| `#19`, `#20` | `#43` | `RERUN` / `REGRESSION` | `Passed` | `6/6` & `51/51` | `10.33 s` / `49.10 s` | Post-fix MVP verification (`MVP_FINAL_REPORT.md`) |
| `#21`, `#22` | `#43` | `RERUN` / `REGRESSION` | `Passed` | `6/6` & `51/51` | `9.13 s` / `43.66 s` | Post-rename (`TestBeyond`) verification |
| `#23`, `#24` | `#43` | `RERUN` / `REGRESSION` | `Passed` | `6/6` & `51/51` | `8.89 s` / `42.85 s` | Post-ShopEase extraction HTTP verification |
| `#25`, `#26`, `#27`, `#28` | `#43` | `MANUAL` / `STORY` / `RERUN` / `REGRESSION` | `Passed` | `1/1`, `6/6`, `4/4`, `51/51` | `2.16s` / `7.48s` / `5.17s` / **`35.63s`** | Enterprise Indigo UI & Story Workspace verification (zero duplicate bugs, `100%` version-linked) |

---

## Chapter 50. Known Limitations

1. **MVP Scope (Not Enterprise Production Hardened)**: Single-node Flask + SQLite without multi-user RBAC, SSO, OS browser containerization, or DNS-rebinding connection pinning.
2. **Local-Demo Application Scope**: Grounded in `ShopEase` (`51` cases across Stories `#36–#45`); does not prove exhaustive domain coverage beyond those cases.
3. **SQLite Concurrency Ceiling**: Serialized process execution lock (`_run_lock`) prevents parallel multi-story browser runs inside one process.
4. **Historical Local Metadata Lag**: `user_stories.board_column` / `last_processed_rev` updated only during `handle_code_review` historically; live ADO sync (`GET /api/dashboard/stories/live-metadata`) resolves display without altering historical records.
5. **Historical Scripts & Legacy Run `#11`**: `36` legacy scripts (`#777`, `#999`) remain `MANUAL_REVIEW` for audit preservation; Run `#11` lacks `script_version_id` links and cannot prove exact-version coverage.
6. **Pending Duplicate Proposals (`#1, #3, #4`)**: Left for optional reviewer dismissal/rejection alongside published `Bug #97`.
7. **Mid-Run Cancellation**: `Running` Playwright subprocesses run to completion (`Queued` runs can be cancelled safely).
8. **Disposable Test Customers Retained**: Unique `qa-*@shopease.test` accounts created during runs remain inside `shopease.db`.
9. **Bounded Unseen-Story Autonomy**: Arbitrary UI workflows absent from `config/application_context.json` scored `3/4 + 1 blocked` in isolated rehearsal.
10. **Limited Live `AUTONOMOUS` Verification**: Live instance operates under `INTELLIGENT`; `AUTONOMOUS` webhook auto-queueing is verified in isolated tests.
11. **LLM Provider Boundaries**: Only `openai`, `custom_openai`, and local `ollama` adapters exist (Azure OpenAI, Claude, and Gemini are unsupported).
12. **External Service & Tunnel Dependencies**: Live ADO sync, Cloud LLMs, and inbound webhooks require internet access and active `ngrok` (local loopback proxy guard tested cleanly at `HTTP 403`).
13. **Azure DevOps Test Plans Publishing**: `PUBLISH_ADO_RESULTS` remains `false`; run execution results stay inside TestBeyond SQLite & HTML/JSON artifacts rather than Azure Test Plans runs.
14. **Mandatory Human Sign-Off**: Even `100%` passing automated regressions never authorize production release without human governance.

---

## Chapter 51. Future Roadmap

*(Proposed architectural enhancements only — **not implemented** in TestBeyond 1.0.)*

*The items below are non-implemented architectural proposals beyond TestBeyond 1.0:*
- **Multi-Application & Multi-Project Management**: Dynamic AUT registry and multiple `application_context` profiles beyond single-target `.env` binding.
- **Enterprise Auth & RBAC**: OIDC/SSO login, per-user session tokens, and multi-reviewer quorum rules replacing static `.env` operator IDs.
- **Production Deployment & Distributed Execution**: PostgreSQL backend, Celery/Redis or containerized Playwright grid workers, and horizontal execution scaling.
- **True Mid-Run Subprocess Cancellation**: Process-group management (`SIGTERM` + cleanup) for active `Running` Playwright jobs.
- **Expanded LLM & CI/CD Ecosystem**: Adapters for Azure OpenAI, Anthropic Claude, and Google Gemini; native GitHub Actions / Azure Pipelines triggers; and Azure DevOps Test Plans run result publishing (`PUBLISH_ADO_RESULTS`).
- **Additional Test Types**: Dedicated API contract, accessibility (`axe-core`), and visual diffing gates.

---

## Chapter 52. Developer Maintenance and Handover

- **Mandatory Handover Guidelines**: Read [AGENTS.md](AGENTS.md) and [PROGRESS_CHECKPOINT.md](PROGRESS_CHECKPOINT.md) before modifying any file. Preserve existing uncommitted changes, database backups, `Bug #97`, and ShopEase decoupling.
- **Running Automated Verification**:
  ```powershell
  # TypeScript check (always run from automation/)
  Set-Location 'C:\Bangalore Summit Projects\TestBeyond\automation'
  npm.cmd run typecheck

  # JavaScript syntax checks
  Set-Location 'C:\Bangalore Summit Projects\TestBeyond'
  foreach ($f in @('agent\static\js\core.js','agent\static\js\modules_workspace.js','agent\static\js\modules_operations.js','agent\static\js\modules_insights.js')) { node --check $f }

  # Targeted or full TestBeyond Python suite (never use shared production DB)
  $env:TEMP = Join-Path (Get-Location) 'test-tmp-session'
  $env:TMP = $env:TEMP
  & 'C:\Users\Piyush Garg\.conda\envs\ai_env\python.exe' -m pytest -p no:cacheprovider --basetemp "$env:TEMP\pytest-base-verify" -q --tb=short
  ```
- **Database Schema Changes**: Rehearse against an isolated copy using `scripts/migrate_script_versions.py`; never disable or drop the 10 SQLite immutability/append-only triggers.
- **Keeping Docs Current**: Update [PROGRESS_CHECKPOINT.md](PROGRESS_CHECKPOINT.md) and [MVP_COMPLETION_CHECKLIST.md](MVP_COMPLETION_CHECKLIST.md) after every completed engineering milestone.

---

## Chapter 53. Glossary and References

### 53.1 Technical & Product Glossary
- **AI Agent**: Software system combining deterministic orchestration, structured schemas, and LLM reasoning to author and evaluate tests under governance constraints.
- **LLM / BYOLLM**: Large Language Model / Bring Your Own LLM—user-configured OpenAI, OpenAI-compatible HTTPS, or local Ollama endpoint encrypted via Fernet.
- **Prompt Engineering**: Structuring system instructions, JSON schemas (`TEST_CASE_GENERATION_SCHEMA`), and `application_context.json` constraints to minimize model hallucination.
- **Webhook / REST API / PAT**: Event-driven HTTP push (`workitem.updated`) vs request/response integration authenticated via Azure DevOps Personal Access Token (`PAT`).
- **Playwright / Chromium**: TypeScript end-to-end browser automation framework driving project-local headless Chromium.
- **Test Case / Acceptance Criteria (AC)**: Requirement-grounded verification steps (`test_cases`) traced directly to User Story business rules.
- **Automation Script**: Logical TypeScript test record (`generated_scripts`) mapping a `TestCase` to runnable Playwright code.
- **Immutable Version / Source Hash**: Frozen snapshot (`script_versions`) identified by monotonic version number and SHA-256 `content_hash`, protected by DB triggers.
- **Quality Gate (1–13)**: Individual deterministic, execution-evidence, or semantic check in `quality_evaluation.py`.
- **Eligibility vs Authorization**: Eligibility (`ELIGIBLE_FOR_POLICY_APPROVAL`) indicates all 13 gates passed; Authorization (`APPROVED` in `script_version_approvals`) records explicit human or policy permission required to execute.
- **Regression vs Rerun**: `REGRESSION` runs all approved scripts in `regression_story_ids`; `RERUN` re-executes `all`, `failed`, `selected`, or `module` subsets of a specific run.
- **Failure Classification**: Deterministic evidence-first triage (`Application defect`, `Locator issue`, `Test-data issue`, `Environment failure`, `Network or infrastructure issue`, `Authentication issue`, `Automation defect`, `Flaky test`, `Unknown failure`).
- **Defect Proposal / Idempotency / Reconciliation**: Persisted `BugMapping` awaiting human review; fingerprint + optimistic `proposal_version` + `APPROVED_CREATING` prevent duplicate ADO bugs; explicit `/reconcile` resolves uncertain ADO network failures.
- **Audit Trail / Release Readiness / Human Governance**: Append-only human/policy history (`audit_logs`, `defect_approval_audit`) supporting mandatory human release decisions (`READY` / `REVIEW` / `HOLD`).

### 53.2 Authoritative Repository References
- [AGENTS.md](AGENTS.md) — Project boundaries and agent operating rules.
- [README.md](README.md) — Startup, governance, and safety quick start.
- [ARCHITECTURE.md](ARCHITECTURE.md) — Technical architecture and database migration policy.
- [PROGRESS_CHECKPOINT.md](PROGRESS_CHECKPOINT.md) — Verified milestone history.
- [MVP_COMPLETION_CHECKLIST.md](MVP_COMPLETION_CHECKLIST.md) — Accepted MVP & phase checklist.
- [MVP_FINAL_REPORT.md](MVP_FINAL_REPORT.md) — End-to-end Run `#16–#20` & Bug `#97` acceptance report.
- [DASHBOARD_REDESIGN_REPORT.md](DASHBOARD_REDESIGN_REPORT.md) — Enterprise Indigo redesign & polish completion report.
- [Standalone ShopEase README](../ShopEase/README.md) — Independent AUT documentation.
