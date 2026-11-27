# MVP completion checklist

## Enterprise Indigo Dashboard Redesign — 2026-11-27

- [x] **Enterprise Indigo UI & 11 Modules Implemented & Verified**: `agent/templates/dashboard.html`, `agent/static/css/dashboard.css`, `agent/static/js/{core,modules_workspace,modules_operations,modules_insights}.js`, pre-redesign backup in `backups/frontend-pre-redesign-20261127/`, `agent/web/app.py` static routing, `agent/web/dashboard.py` Story Workspace execution & failure endpoints, SQLite lock/concurrency fix (`agent/database.py`, `agent/services/execution.py`), `17` Chromium screenshots in `demo_evidence/enterprise-indigo-redesign-20261127/`, Runs `#25` (`1/1`), `#26` (`6/6`), `#27` (`4/4` rerun), `#28` (`51/51` full regression in `35627 ms`), TypeScript `tsc --noEmit` (`0`), TestBeyond `pytest` (**215 passed in 60.11s**), and completion report `DASHBOARD_REDESIGN_REPORT.md`.

## Phase 1 — Independent ShopEase Extraction — 2026-11-27

- [x] **ShopEase extracted & decoupled** (`C:\Bangalore Summit Projects\ShopEase`): standalone `app.py`, `shopease.db`, `requirements.txt`, `.gitignore`, `.env.example`, `README.md`, and `tests/` (`34/34` passed); TestBeyond `config/application_context.json` relocated byte-identically, `demo_app/` removed, `tsc --noEmit` passed, TestBeyond `pytest` passed (`212/212`), and independent startup + HTTP cross-app Story `#43` (`Run #23`: `6/6 Passed`) and full 51-case regression (`Run #24`: `51/51 Passed`, `42846 ms`) verified.

## Post-rename verification — 2026-11-27 (TestBeyond)

- [x] **Renamed & verified as TestBeyond** (`C:\Bangalore Summit Projects\TestBeyond`): active script paths (`54/54`), relocated artifact resolution, dashboard/docs branding, `qa_agent.db` & `demo_app/shopease.db` integrity, Git repository integrity (`git fsck`), Python (`243/243`) & TypeScript (`tsc --noEmit`), ADO `Bug #97`, Story `#43` targeted smoke (`Run #21`: `6/6 Passed`), and full 51-case regression (`Run #22`: `51/51 Passed`) verified.

## Current handover — 2026-11-27 (MVP Baseline Complete & Verified)

The **MVP baseline is complete and verified** across all 10 ShopEase user stories (`36–45`), Azure DevOps live integration, Intelligent policy authorization, Playwright Chromium execution, defect lifecycle publishing, and dashboard reporting. Full requirements are in `MVP_MASTER_SPECIFICATION.md`; architecture and operational commands are in `ARCHITECTURE.md`; milestone evidence is in `PROGRESS_CHECKPOINT.md` and `MVP_FINAL_REPORT.md`.

- [x] **Phase 4 & Phase 5 Complete — Final Validation & MVP Acceptance (`2026-11-27`)**:
  - Service health verified across QA Agent (`port 8000`), ShopEase (`port 5001`, `$env:SHOPEASE_TEST_FIXTURES='true'`), and ngrok (`https://unsaddle-democracy-caddie.ngrok-free.dev`, public `/api/dashboard/stats` returning `HTTP 403`).
  - Live `INTELLIGENT` approval mode active (`operator: qa_reviewer`), **51/51** scoped scripts `APPROVED` (`44` policy + `7` human), `0` `BLOCKED`, `156` immutable versions preserved.
  - Restored `SAVE10` `10%` calculation (`min(total//10,50000)`) verified live on port `5001` (`Discount ₹100.00`, `Final total ₹900.00`).
  - Story `#43` authorized rerun (`Run #19`, `RERUN`) passed **6/6** (`10326 ms`, all version-linked); final full regression (`Run #20`, `REGRESSION`) passed **51/51** (`49096 ms`, `100%`, all version-linked, `READY_FOR_HUMAN_SIGN_OFF`), preserving Runs `#16`, `#17`, and `#18`.
  - ADO **Bug #97** (`rev: 2`, `state: New`) verified complete with concise title, `Microsoft.VSTS.TCM.ReproSteps`, `Microsoft.VSTS.TCM.SystemInfo`, `System.Description`, `Severity: 3 - Medium`, `Priority: 2`, `Story #43` & `Case #83` `Related` links, and `4` `AttachedFile` attachments; ADO WIQL confirms **exactly one bug** (`[97]`).
  - Complete Python suite passed **241/241** (`90.73s`, including coupon tests), TypeScript `tsc --noEmit` exited `0`, SQLite integrity `ok`, and headless Chromium verified the dashboard with `0` console/page/request errors (`final-mvp-overview.png`, `final-run20-regression-view-results.png`).
- [x] **Defect Publishing Pipeline & Classification-Aware Approval Preservation**: Fixed Bug #97 publishing gaps (`agent/services/defect_builder.py`, `agent/azure_devops/bugs.py`, `agent/azure_devops/client.py`, `agent/services/execution.py`, `agent/web/dashboard.py`, `agent/templates/dashboard.html`) and updated `agent/services/failure_analysis.py` / `approval_policy.py` / `quality_evaluation.py` so `Application defect`, `Environment failure`, and `Network or infrastructure issue` failures do not revoke approved scripts or block Gate 12 while automation/locator/data failures still require review.
- [ ] **Future post-MVP enhancement**: Extract ShopEase (`demo_app/`) into a completely independent project/repository after this baseline. Do not perform during MVP acceptance.

Current safe startup and test commands are in `ARCHITECTURE.md`. The latest complete Python suite passed **241/241**; TypeScript typecheck passed (`tsc --noEmit`).

Status: **MVP baseline verified and accepted** (`Phase 4 & 5` complete; post-MVP ShopEase extraction remains future work).

- [x] A. Script versions: backed-up, idempotent migration; immutable versions; content-bound approval and execution; recovery provenance; concurrency, rollback and restoration tests.
- [x] B. ShopEase stories 42–45: implement existing criteria, preserve IDs and verify each in Chromium (all 10 Checkout/Coupons and 8 Order History/Cancellation scripts live-verified on port 5001, regenerated version-preservingly, and verified `51/51` in Runs `#17` & `#20`).
- [x] C. Review all 51 cases against actual application behavior and record coverage gaps (51/51 current versions validated, 0 blocked, 51/51 passed sequentially against live port `5001` and full regression `Run #20`).
- [x] D. Enterprise dashboard: accessible responsive navigation and real persisted metrics.
- [x] E–F. Manual-default authorization policies and approval center, bound to exact versions (`INTELLIGENT` mode explicitly activated; `51/51` approved [`44` policy + `7` human], classification-aware revocation verified).
- [x] G–I. Authorized webhook-driven story execution and full approved regression with evidence and explanations (`Run #16` `6/6 Passed`, `Run #17` `51/51 Passed`, `Run #18` `2/4` defect detection, `Run #19` `6/6 Passed`, `Run #20` `51/51 Passed`).
- [x] J–K. Human-approved defect proposals and controlled, reversible SAVE10 demonstration (Bug `#97` human-approved, updated to `rev: 2` with `ReproSteps`, `SystemInfo`, `Description`, `4` attachments, Story `#43` & Case `#83` links, zero duplicate bugs; ShopEase restored and verified `6/6` & `51/51`).
- [x] L–M. Notifications, reruns, comparisons, BYOLLM and restart recovery (Notifications `#26–#38`, deterministic explanations, View results panel, authorized reruns `#19` & `#20`, system-restart continuity, and BYOLLM `openai:gpt-4o` verified).
- [x] N. Isolated unseen-story autonomous evaluation; obtain permission before any new Azure DevOps story (initial 0/4 and follow-up 3/4 + 1 blocked recorded in `demo_evidence/`).
- [x] O. Full Python, TypeScript, Chromium, migration, integration and security verification; real dashboard screenshots and final report (`241/241` Python tests, `tsc --noEmit`, live Chromium screenshots, ngrok `403`, and `MVP_FINAL_REPORT.md` finalized).

Existing evidence: SQLite backup `qa_agent.pre-versioning-20261125-123027.db` passed integrity check; Story 40 standalone Chromium validation passed 6/6; script version preservation remains incomplete. Historical execution versions are unknown unless independently proved.

Additional versioning evidence: isolated migration rehearsals, immutable history guards, content-bound fixture approvals and real staged Chromium execution have passed. Ordinary Playwright discovery excludes generated history. Live migration, deployment and end-to-end verification are still pending.

Latest verification: Python 63 passed; TypeScript typecheck passed. Migrated legacy baselines require fresh version-specific validation before approval.

Update: live migration has now been applied with a fresh verified backup and pre-existing-row comparison; 87 baselines, eight triggers and 30 provenance-labelled recovered sources were recorded. The restarted dashboard and version-history API respond. Version-management deployment review remains open.

Story 42: initial Checkout implementation has passed isolated SQLite and Chromium checks; it is not yet deployed or regenerated as case-specific reviewed scripts, and coverage remains incomplete.

Latest full Python run after Checkout additions: 76 passed; TypeScript typecheck passed.

Story 43: initial SAVE10 behavior passes isolated boundary tests and a real Chromium flow. It is not yet deployed, mapped to regenerated case-specific scripts or approved.

Stories 44–45: initial owner-scoped history and guarded cancellation pass isolated SQLite tests and a Chromium flow. Deployment, case-by-case mapping and script review remain open.

Story 39 selector regression was confirmed and five preserved script IDs were regenerated as manual-review version 2; isolated Chromium passed 5/5 with hash-linked report evidence. Approval credentials are not configured.

Story 42 case-specific candidates 79–82 passed isolated Chromium 4/4; existing scripts are unchanged and generation remains disabled until the updated app is deployed.

Story 43 case-specific candidates 83–88 passed isolated Chromium 6/6 with original boundary data; existing scripts remain unchanged pending deployment.

Stories 44–45 case-specific candidates 89–96 passed isolated Chromium 8/8 with an opt-in, loopback-only fixture. Existing scripts remain unchanged pending deployment and fixture configuration.

Defect approval now requires an operator secret and an atomic proposal claim; mocked concurrency and uncertain-outcome tests passed. A basic evidence/review panel is deployed. Controlled defect demonstration and human authorization remain pending.

Centralized individual script review is deployed and browser-rendered with 87 actual records. Additional dashboard navigation/theme/history/LLM changes are in progress; the complete redesign and approval-policy modes remain incomplete.

Execution target and cancellation safety changes passed 24 isolated tests; deployment is pending and cancellation of an already-running process remains unsupported.

Regression scoping, deterministic coverage summaries and safe report downloads have isolated tests; deployment and real transitions remain open. The three-mode eligibility evaluator is isolated only and does not yet implement policy administration or automatic authorization.

Controlled SAVE10 demonstration: isolated baseline/restored runs passed, two actual defect runs failed at ₹100 expected versus ₹50 observed, and one pending fixture proposal and its notifications were persisted. Live proposal/bug creation remains dependent on explicit user approval and approved live scripts.

Rerun scopes, result comparison, restart recovery and complete unread counts now have isolated API/database coverage; deployment and real authorized rerun verification remain outstanding.

Manual-default policy administration and version-bound objective eligibility are integrated in source and tested in isolated fixtures, including mocked Autonomous queuing. The live policy has not been changed; deployment, attestation administration and authorized demonstrations remain open.

ADO creation safeguards require explicit human authorization for new test cases and persisted approval for bug creation; non-idempotent HTTP writes do not retry automatically.

Update: the latest QA Agent safeguards are deployed; live policy is Manual, local dashboard and ShopEase respond, and the public dashboard endpoint returned 403. Latest full Python suite: 162 passed; TypeScript typecheck passed.

Unseen-story initial evaluation used the configured OpenAI provider and produced four statically valid scripts; all four failed isolated Chromium due to guessed application controls. Initial evidence is preserved; the generation gap remains open.

An independent context-compiler improvement was evaluated against the same saved cases: 3 passed in Chromium and 1 was explicitly blocked for an unsupported cart-modal assumption. Initial and follow-up evidence are separate; broader unseen-story performance remains unproven.

Latest full Python suite: 164 passed; TypeScript typecheck passed. Startup instructions and masked token-entry UI were added; latest source changes await reload.

Atomic reviewed-selection approval and version-bound rejection/deferral/regeneration requests now have isolated tests; expanded case/regression/defect/analytics views need deployment and browser verification.

Update: the expanded views and review workflows are deployed and browser-verified; the live case feed contains 51 cases and policy remains Manual. Latest full suite: 165 passed; screenshots are under `demo_evidence/dashboard-live-20261126/`.

Versioned defect editing and frozen evidence-based execution explanations passed isolated tests and a real isolated SAVE10 run. The explanation provider can order verified sentences but does not generate unrestricted prose; migration/deployment and live user review remain open.

The defect/explanation schema migration was applied with a fresh verified backup and pre-existing-row comparison. Historical regression #11 records five passes but has unreliable case/version mapping; a fail-closed reporting correction is pending deployment.

Update: historical mapping correction is deployed; run 11 reports five recorded passes with unknown case coverage. Additional isolated coupon boundaries, cancellation concurrency and proposal-history checks passed; the latest source changes still need deployment and full verification.

- Isolated cross-story recheck: 33 existing Story 36–41 scripts passed actual Chromium with zero skips or retries after source/hash verification. Report: `demo_evidence/stories36-41-review-20261126/results.json`. This is not approval or a live QA transition.


- Full Python suite passed 183/183; TypeScript typecheck passed. Restarted only verified port-8000 QA Agent PID 40372 after confirming no active runs. After restart dashboard and policy endpoint return HTTP 200 with MANUAL policy; ShopEase ports 5001 and isolated 5002 and ngrok local API return HTTP 200. No policy or approval was changed. The port-5001 ShopEase process still needs its updated source loaded in its requested VS Code terminal.


- Hardened context fixture navigation against backslashes and control characters that browser URL parsing can normalize to an external origin. Browser-compatible URL parsing confirmed both examples; focused tests passed 2/2, the complete Python suite passed 183/183, and TypeScript typecheck passed. Reloaded only the QA Agent after checking no active runs; approvals and policy remain unchanged.


- Read-only SQLite integrity checks returned ok for the live database and preserved pre-defect-migration backup; the backup SHA-256 remains 0fa6326a75a623d760bf15ab93305649297f09317843c2a738e83b32f9d1d417. User action requested for the VS Code ShopEase restart and individual approvals; neither has been performed on the user's behalf.


- Added explicit policy review statements bound to script ID, current version and source hash; authenticated users can record or revoke each statement with a reason and an audit entry. Recording statements does not approve scripts or change policy. Isolated tests cover missing authorization/confirmation, stale versions, incomplete statements, audit and revocation overriding earlier context. Full Python suite passed 184/184, TypeScript typecheck and dashboard JavaScript syntax passed. Reloaded only the idle QA Agent. Actual Chromium rendered five initially unchecked statements for script 47 with no submission; screenshot `demo_evidence/dashboard-live-20261126/policy-attestation-review.png`. No live attestation, approval or policy change was made.


- Withdrawing any policy-review statement now revokes an existing policy-derived authorization for that exact version, with an audit record; a separate human approval is preserved. Isolated tests verified both cases. Python suite passed 184/184, the updated focused test passed, and TypeScript typecheck passed. Reloaded only the idle QA Agent. No live attestation, approval or policy change was made.


- Dashboard now reads and displays previously recorded per-version policy review statements without preselecting new ones. Isolated API tests verified reading and withdrawal; Python suite passed 184/184 and TypeScript typecheck passed. The reloaded live UI was checked in Chromium against script 47, showing no recorded statements and five unchecked controls; screenshot refreshed. No live review statement or approval was submitted.


- BYOLLM now refuses cleartext HTTP to remote providers before sending credentials; explicitly local loopback Ollama remains supported. Isolated provider tests verify no request is sent. Full Python suite passed 185/185 and TypeScript typecheck passed. Reloaded only the idle QA Agent. Existing DNS-rebinding limitation remains documented.


- User restarted the dedicated ShopEase process with the updated application; port 5001, QA Agent and ngrok respond. Actual Chromium against port 5001 passed the four Checkout and six Coupon candidates (10/10); the checkout fixture created one demo order and reduced two demo stock counts. After confirming generated source exactly matched the verified candidates, scripts 64–73 were regenerated as new versions using a tested manual-review-only path; no policy evaluation, approval or automated queueing occurred. Original IDs, source history and cases were retained. Order-history/cancellation context remains disabled until the optional fixture is available on the target; isolated candidate runs previously passed 8/8.
- A fresh isolated Story 36–41 run passed 33/33 and saved source-hash/version-linked evidence for the unchanged current versions in `demo_evidence/stories36-41-version-review-8cbea3f9d7ee/`. The initial mapping attempt reported no tests because of Windows path formatting and changed no version records. Existing version validation statuses and approvals were preserved.


- Exact regenerated scripts 64–73 passed isolated Chromium 10/10 with hash-linked report evidence: `demo_evidence/stories42-43-version-review-7cbef84b7f1d/`. The 33 Story 36–41 versions were then structurally and TypeScript validated while retaining their isolated execution evidence; existing actual version-bound approvals are never overwritten. In the 51-story scope, read-only eligibility evaluation now reports 43 validated, 8 pending validation, 51 awaiting explicit version approval, 0 approved, 0 rejected, and 0 eligible for Intelligent authorization. All 51 lack explicit context/criteria/assertion/data/safety attestations; the eight current order versions also lack version-linked execution evidence. Three cases have pending feasibility; none is explicitly marked blocked. Policy remains MANUAL; no policy change or live approval occurred. Order candidate validation 8/8 remains separate from current versions.


- Full Python suite passed 188/188 and TypeScript typecheck passed after the version-evidence and manual-review regeneration changes. The live review API returned VALIDATED, MANUAL_REVIEW and linked isolated Chromium evidence for sampled scripts 42, 47, 64 and 68. A further ShopEase terminal restart with the opt-in authenticated loopback order fixture was requested from the user; no fixture or policy was enabled on their behalf.


- Added isolated integration checks for both Intelligent and Autonomous policies using actual TypeScript validation, an actual first Chromium pass linked to a fixture version, explicit fixture-only human attestations, policy authorization of that exact hash, and a second actual Chromium pass. All three policy integration tests passed; a test-only SQLAlchemy collection warning was fixed by aliasing the model import. The live policy remains MANUAL; these tests use disposable databases and do not approve live scripts. Autonomous queue integration remains separately mock-tested rather than verified through a live authorized transition.


- Added a version-bound Chromium review-report download to the Approval Center. The endpoint verifies the report hash and exact current script/version mapping; an isolated test rejects a modified report. Full Python suite passed 191/191 and TypeScript typecheck passed. After restarting only the idle QA Agent, actual Chromium opened script 47, found five unchecked review statements and fetched its verified report (HTTP 200); no action was submitted. An initial browser-check helper used a relative URL and failed locally; it was corrected and the rerun passed.


- Added a regression-results trend to Reports and Analytics using only persisted run counters, with an explicit warning that scopes and version mappings can differ. The dashboard UI test verified ordering and empty state. Full Python suite passed 192/192 and TypeScript typecheck passed. After reloading only the idle QA Agent, real Chromium displayed existing runs including historical run 11 with five recorded passes; screenshot `demo_evidence/dashboard-live-20261126/regression-trend.png`. This does not establish comparable historical case coverage.


- Execution workers now persist a start notification in the same transaction as the queued-to-running claim; a real isolated Chromium worker test checks the start and completion events and verifies repeated claims do not duplicate the start. Execution comparisons now classify changes only for the same case and exact script version; changed versions are excluded and the API explains this. Focused tests and the full Python suite passed 193/193; TypeScript typecheck passed. Reloaded only the idle QA Agent. Live transitions and notifications remain pending authorized scripts.


- Actual Chromium opened Checkout script 64 in the deployed Approval Center and verified its Case 79 mapping, version 2, VALIDATED and MANUAL_REVIEW states, visible isolated Chromium pass and working verified report download. Screenshot: `demo_evidence/dashboard-live-20261126/checkout-script-64-review.png`. No approval was submitted.


- After version-evidence updates, read-only integrity checks again returned ok for both live SQLite and the preserved pre-defect-migration backup; its SHA-256 remains 0fa6326a75a623d760bf15ab93305649297f09317843c2a738e83b32f9d1d417.


- Mobile Chromium inspection found the dashboard header caused document overflow (390-pixel viewport, 460-pixel document). The header now wraps its controls. After the full Python suite passed 193/193 and TypeScript typecheck passed, the reloaded dashboard rendered with document widths exactly matching both 390- and 320-pixel viewports and no page errors. Screenshots: `demo_evidence/dashboard-live-20261126/mobile-overview.png` and `mobile-320.png`; wide story tables retain their own horizontal scrolling.


- Implemented opt-in, loopback-only, authenticated cleanup for explicitly marked fixture orders. It restores reserved inventory exactly once and refuses non-fixture or other-user orders. Isolated tests passed; eight cleanup-capable order candidates passed twice (8/8 each), a final candidate set passed 8/8, and an intentional assertion failure left inventory and fixture-order counts unchanged. Isolated SKU-101 stayed at 9, fixture-order count at 0, and pre-existing order count at 1. Port 5001 still needs the user-requested restart to load this endpoint. Fixture test accounts are currently retained; interrupted browser/process cleanup cannot be guaranteed and needs reconciliation if it occurs.
- Successful Checkout candidate now cancels its own demo order in a finally block and verifies inventory is restored. Two isolated and two port-5001 Chromium repetitions passed; SKU-101/SKU-102 remained 9/4. Script 64 was regenerated as a new MANUAL_REVIEW version, preserving prior versions, and its exact source passed isolated Chromium with report `demo_evidence/storiescheckout-79-version-review-7762cac034ae/`. Demo checkout history retains those cancelled test orders.


- Safety review found 11 current Login/Cart versions call the shared `/reset-demo` endpoint, which deletes demo orders and resets inventory; five Password Reset versions refer to a shared account. These older versions had only been executed against the isolated demo. Added and deployed a conservative guard that blocks these known patterns from human/policy authorization and version execution; the live review feed now labels 16 BLOCKED and 35 MANUAL_REVIEW. Focused safeguard tests passed 58/58. This pattern guard is not a general sandbox. Unique-customer replacements are in progress; earlier statement that all 51 were ready for review is superseded.


- Replaced shared-state setup in candidate Login, Password Reset and Cart generation with unique customers. Corrected the invalid-login branch (the former substring match had generated a successful login), added actual loading-indicator and browser-back checks, preserved the specified five-item stock precondition, and added cart quantity/subtotal assertions. The original Cart case also requires a navigation cart count; added that missing demo UI behavior. All 16 replacements passed actual isolated Chromium without calling shared reset or altering the shared reset account; report `demo_evidence/stories37-38-41-isolated-customers-20261126/results.json`. They are candidates only: existing 16 versions remain blocked until target deployment and version-preserving regeneration. Unique fixture accounts are retained; they do not reserve inventory. A previous test-created pending checkout order was cancelled through its owner account, restoring its stock without deleting it.


- Repeated all 16 unique-customer replacement candidates in isolated Chromium: 16/16 passed again. A before/after hash of isolated product inventory, existing orders and the three shared demo accounts matched, confirming those records were unchanged. Generator output matches the tested candidate bytes. The target app still needs the requested restart to load fixture cleanup and the cart badge; the 16 old versions remain blocked in the live Approval Center.


- After the isolation safeguards and unique-customer generation changes, the complete Python suite passed 210/210 and TypeScript typecheck passed. The live agent already enforces the shared-reset/shared-account block; the updated generator and ShopEase cart badge/fixture cleanup remain source changes until the user's requested ShopEase restart and subsequent targeted QA Agent reload.


- The 11 unique-customer Login and Password Reset candidates passed actual Chromium against port 5001; a before/after hash confirmed existing product stock, orders and shared demo accounts were unchanged. Scripts 36–46 were then regenerated as new validated MANUAL_REVIEW versions with IDs/history retained; their exact versions passed isolated Chromium 11/11 and have hash-linked evidence in `demo_evidence/stories37-38-version-review-326ca9db3651/`. Live review status is now 46 MANUAL_REVIEW and 5 BLOCKED (the remaining shared-reset Cart versions); no approval or policy change occurred. Generated fixture accounts remain in the demo database.


- Development handover: created `AGENTS.md`, `ARCHITECTURE.md` and self-contained `MVP_MASTER_SPECIFICATION.md` containing the final and earlier detailed requirement snapshots, with current restrictions and historical-state caveats. Updated the top of the checklist and checkpoint with authoritative status, next steps and the future-only ShopEase extraction requirement. Removed a literal demo test-account credential from an old checkpoint entry. Scanned the five handover documents for common credential-like patterns; no matches. Documentation does not authorize any approval, policy change, bug creation or extraction.


- Post-handover verification: full Python suite passed 214/214 and TypeScript typecheck passed. Deployed the read-only policy eligibility view and corrected version-specific statistics after confirming no active QA run. Its live scoped counts were 51 current, 43 validated, 46 pending review, five blocked, zero approved and zero Intelligent eligible; policy remains Manual. Actual Chromium verified the eligibility view and separately opened corrected Login script 37 / case 52, showing unique-customer disclosure, MANUAL_REVIEW, validation and downloadable exact-version evidence; no approval was submitted. Screenshots: `demo_evidence/dashboard-live-20261126/policy-eligibility.png` and `login-script-37-review.png`.

