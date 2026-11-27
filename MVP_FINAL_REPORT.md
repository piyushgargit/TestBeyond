# MVP Acceptance & Verification Report — Autonomous QA Agent

**Status:** **MVP Baseline Accepted & Verified (2026-11-27)**  
**Target Environment:** `http://127.0.0.1:5001/` (`local-demo`) | **Dashboard:** `http://127.0.0.1:8000/` | **ADO Project:** `pgarg0471/QA-Agent-Demo`  
**Live Automation Policy:** `INTELLIGENT` (`operator: qa_reviewer`) | **Bug Creation Mode:** `manual_approval` (Human approval mandatory in all modes)

---

## 1. Authorized Story & Script Coverage (`Stories 36–45`)

All **10** existing Azure DevOps user stories (`51` test cases, `51` logical Playwright TypeScript scripts, `156` immutable `ScriptVersion` snapshots) have verified exact-version authorizations and 100% live regression pass coverage:

| Story | Azure DevOps Work Item | Cases | Scripts | Approved | Approval Basis (`44` Policy + `7` Human) |
|---|---|---:|---:|---:|---|
| 36 Registration | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/36 | 5 | 5 | 5 | 4 `POLICY`, 1 `HUMAN` |
| 37 Login | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/37 | 6 | 6 | 6 | 6 `POLICY` |
| 38 Password Reset | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/38 | 5 | 5 | 5 | 5 `POLICY` |
| 39 Product Search | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/39 | 6 | 6 | 6 | 5 `POLICY`, 1 `HUMAN` |
| 40 Filtering and Sorting | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/40 | 6 | 6 | 6 | 6 `POLICY` |
| 41 Cart | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/41 | 5 | 5 | 5 | 5 `POLICY` |
| 42 Checkout | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/42 | 4 | 4 | 4 | 3 `POLICY`, 1 `HUMAN` |
| 43 Coupons | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/43 | 6 | 6 | 6 | 2 `POLICY`, 4 `HUMAN` / Re-authorized |
| 44 Order History | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/44 | 4 | 4 | 4 | 4 `POLICY` |
| 45 Order Cancellation | https://dev.azure.com/pgarg0471/QA-Agent-Demo/_workitems/edit/45 | 4 | 4 | 4 | 4 `POLICY` |
| **Total** | | **51** | **51** | **51** | **44 `POLICY` + 7 `HUMAN`** (`0` blocked, `0` pending) |

---

## 2. Live End-to-End Execution Timeline & Preserved Evidence (`Runs #16–#20`)

1. **Run #16 (`STORY`, Story #43 `QA` transition, `Passed`)**: **6/6 passed** (`0` failed, `0` skipped, `14259 ms`, `100%` pass rate, all 6 version-linked). Verified **View results** UI panel (`run16-view-results.png`).
2. **Run #17 (`REGRESSION`, Story #43 `QA Done` transition, `Passed` — Preserved Baseline)**: **51/51 passed** (`0` failed, `0` skipped, `51078 ms`, `100%` pass rate, all 51 results version-linked).
3. **Run #18 (`STORY`, Controlled 5% `SAVE10` Defect Demo via human Story #43 `QA Done` → `QA` transition, `Failed` — Preserved Evidence)**:
   - Webhook `#132` (`POST /api/webhooks/azure-devops`, `202 ACCEPTED`) triggered autonomous execution: **2 passed** (`Case #85`, `Case #84`), **4 failed** (`Case #87` `₹1425.00` vs `₹1350.00`, `Case #83` `₹50.00` vs `₹100.00`, `Case #88` `₹250.00` vs `₹500.00`, `Case #86` `₹75.00` vs `₹150.00`; `33.33%` pass rate, `39476 ms`).
   - All 4 failures classified `Application defect`, generating screenshots, traces, Notifications `#26–#32`, deterministic `HOLD_FOR_REVIEW` explanation, and 4 `PENDING_APPROVAL` defect proposals (`#1–#4`).
   - Identified & fixed root causes in both: (a) ADO Bug severity mapping, `Microsoft.VSTS.TCM.ReproSteps`, `Microsoft.VSTS.TCM.SystemInfo`, safe attachment upload/linking, pre-publish validation, and post-publish verification (`agent/services/defect_builder.py`, `agent/azure_devops/bugs.py`, `agent/web/dashboard.py`, `agent/templates/dashboard.html`); and (b) classification-aware script approval preservation (`agent/services/failure_analysis.py`, `execution.py`, `approval_policy.py`, `quality_evaluation.py`) so `Application defect` / `Environment failure` / `Network or infrastructure issue` failures never invalidate approved scripts.
4. **Azure DevOps Bug #97 (`rev: 2`, `state: New`) — Human-Approved & Verified**:
   - Title: `"SAVE10 coupon applies 5% discount instead of the expected 10%"` (`Severity: 3 - Medium`, `Priority: 2`).
   - Verified `Microsoft.VSTS.TCM.ReproSteps` (`2,843` chars), `Microsoft.VSTS.TCM.SystemInfo` (`509` chars), `System.Description` (`746` chars), `Related` links to Story `#43` and Case `#83` (`related_count: 2`), and `4` scanned/uploaded `AttachedFile` attachments (`run-18-result-70-test-failed-1.png`, `run-18-result-70-trace.zip`, `run-18-result-70-error-context.md`, `run-18-results.json`).
   - Audit trail `#4–#7` persisted in `defect_approval_audit` (`APPROVE`, `CREATE_ATTEMPT`, `CREATE`, `UPDATE`). ADO WIQL confirms `ado_bug_ids: [97]` (**zero duplicate bugs**). Duplicate Run `#18` proposals `#1, #3, #4` remain untouched in `PENDING_APPROVAL` for optional reviewer dismissal.
5. **Run #19 (`RERUN`, Story #43 Post-Fix Rerun, `Passed`)**: After restoring `min(total//10,50000)` in `demo_app/app.py` and re-authorizing Story #43 scripts, authorized rerun passed **6/6 passed** (`0` failed, `0` skipped, `10326 ms`, all 6 version-linked, `READY_FOR_HUMAN_SIGN_OFF`, Notification `#35`).
6. **Run #20 (`REGRESSION`, Final Authorized Full Regression, `Passed`)**: Passed **51/51 passed** (`0` failed, `0` skipped, `0` blocked, `49096 ms`, `100%` pass rate, all 51 results version-linked across Stories `36–45`, `READY_FOR_HUMAN_SIGN_OFF`, Notifications `#36–#38`). All 51 script approvals remained `APPROVED`.

---

## 3. Technical, Security & UI Verification Summary

- **Python Test Suite**: **241 passed in 90.73s** (`0` failed, `0` skipped, `0` excluded — including all coupon math/boundary tests against restored `demo_app/app.py`, defect builder/security tests, and classification-aware policy revocation tests).
- **TypeScript & JS Validation**: `npm.cmd run typecheck` (`tsc --noEmit`) passed (`exit 0`); dashboard inline JS passed `node --check`.
- **Database Integrity**: Both `qa_agent.db` (`156` `script_versions`, `8` `immutable_%` triggers + `append_only_script_quality_evaluations_*` triggers, `0` active/queued runs) and `demo_app/shopease.db` passed `PRAGMA integrity_check` (`ok`). Preserved backups include `qa_agent.pre-versioning-20261125-123027.db`, `qa_agent.before-version-migration-20261125-185055.db`, `qa_agent.before-defect-migration-20261126-002702.db`, `qa_agent.before-selected-cases-migration-20261126-1550.db`, `qa_agent.before-quality-eval-migration-20261126-1705.db`, and `qa_agent.before-qe-telemetry-migration-20261126-1735.db`.
- **Live Services & Security Boundary**: QA Agent (`http://127.0.0.1:8000/`), ShopEase (`http://127.0.0.1:5001/` with `SHOPEASE_TEST_FIXTURES=true` returning `401` unauthenticated and `404` on `/reset-demo`), and ngrok (`https://unsaddle-democracy-caddie.ngrok-free.dev`) verified healthy; public ngrok `/api/dashboard/stats` returned **HTTP `403`** (`protect_public_dashboard()`).
- **Live Dashboard Chromium Verification**: Headless Chromium verified **Overview**, **Run #20 View results**, **Defect Approval Center** rich payload preview, **Defect Management** (`Bug #97`), and **Notifications** (`#38`) with `0` console errors, `0` page errors, and `0` failed requests (`demo_evidence/dashboard-live-20261126/final-mvp-overview.png`, `final-run20-regression-view-results.png`, `defect-approval-center-rich-preview.png`).

---

## 4. Documented Limitations & Future Work (Out of MVP Scope)

- **ShopEase Extraction (Future Requirement)**: Decouple and extract `demo_app/` into an independent standalone repository/service with explicit deployment contracts.
- **Duplicate Defect Proposals (`#1, #3, #4`)**: Left untouched in `PENDING_APPROVAL` after Bug `#97` publication for optional human rejection/deferral in **Defect Approval Center**.
- **Unseen-Story Autonomy & Explanation Engine**: Initial unseen-story autonomous generation scored `0/4` (`demo_evidence/unseen-story-782b285420d3/`) and `3/4 + 1 blocked` after context-compiler improvement (`demo_evidence/unseen-story-1c93cc57bcfd/`); general unseen-story autonomy beyond declared application context remains bounded, and deterministic explanations order recorded factual metrics/classifications rather than generating unrestricted free-form prose.
- **Operational Constraints**: An already-running synchronous Playwright subprocess cannot be terminated mid-run via `/cancel` (queued runs cancel atomically); test-created customer accounts in `demo_app/shopease.db` remain retained; DNS SSRF checks are pre-request validated rather than connection-pinned; live **Autonomous** auto-queueing on incoming board webhooks remains isolated/mock-verified (current live mode is **Intelligent**).
