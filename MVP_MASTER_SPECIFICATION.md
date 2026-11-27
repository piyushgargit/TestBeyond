# MVP master specification and handover

This repository contains the standalone Flask/SQLite AI-powered Autonomous QA Agent, not Nexora. This document preserves the agreed requirements without relying on conversation attachments. The sections below are original requirement snapshots, not current-state reports. Historical counts, URLs, deployment status and completed-phase statements in them can be stale; use `PROGRESS_CHECKPOINT.md` and actual state for the current truth.

The final MVP completion specification supersedes conflicting earlier operational instructions. Later user restrictions also apply: never approve scripts, change the live approval policy, create an Azure DevOps bug or create a story without explicit user authorization; never run against production, expose secrets, reset shared demo data, recreate existing work items, or commit/push automatically. No live defect creation is authorized by a historical instruction. Manual is the current policy unless independently verified otherwise. Continue independent work while awaiting any required user action.

## Additional future requirement: independent ShopEase project

After the current MVP baseline is fully implemented and verified, plan and perform a separate, deliberate extraction of ShopEase into a completely independent project, preserving its functionality and records and defining explicit integration and deployment boundaries. This is future work: do not extract, recreate, move or split ShopEase during the current MVP baseline. Seek any required authorization for consequential changes when that future work is actually undertaken.

## Reading order and conflict handling

1. `AGENTS.md` contains repository-wide operating rules.
2. `PROGRESS_CHECKPOINT.md` is the latest verified state, and `MVP_COMPLETION_CHECKLIST.md` tracks outstanding work.
3. `ARCHITECTURE.md` explains components, migrations and safety boundaries.
4. The requirements snapshots below retain detailed acceptance criteria and milestone requirements. The final specification takes precedence over older snapshots, and direct later user instructions take precedence over all snapshots.


---

## Requirement snapshot: Final MVP completion specification (authoritative requirements)

# FINAL MVP COMPLETION — AUTONOMOUS IMPLEMENTATION MASTER INSTRUCTION

You are the lead software architect, senior full-stack developer, AI engineer, automation engineer and quality engineering specialist responsible for completing the standalone AI-powered Autonomous QA Agent MVP.

Project directory:

C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent

This is the standalone Autonomous QA Agent project, not Nexora.

You already have the previous master specifications, implementation instructions, project context and milestone history.

This instruction supersedes the previous milestone-by-milestone continuation prompts. Retain all agreed functional, architectural, security and quality requirements.

## 1. Primary objective

Complete the entire remaining MVP autonomously.

Do not stop after completing an individual story, implementing a component, fixing a defect, running a test suite or updating the checkpoint.

Automatically proceed to the next unfinished milestone.

I do not want to repeatedly provide continuation prompts after every small development activity.

Take ownership of the remaining implementation backlog, technical decisions, integration, testing, debugging and stabilization.

Deliver a fully working and demonstrable MVP, not another implementation plan.

## 2. Current known project state

The existing architecture uses:

- Python.
- Flask.
- SQLite.
- Playwright with TypeScript.
- Azure DevOps REST APIs.
- Azure DevOps service hooks.
- Configurable LLM providers.
- Existing dashboard frontend.

Preserve the working architecture unless a specific change is technically necessary.

The QA Agent runs on port 8000.

ShopEase runs on port 5001.

The existing ngrok tunnel supports Azure DevOps webhook delivery.

Do not repeat working infrastructure setup.

The ten existing Azure DevOps stories are:

- 36 — Registration.
- 37 — Login.
- 38 — Password Reset.
- 39 — Product Search.
- 40 — Filtering and Sorting.
- 41 — Cart Management.
- 42 — Checkout.
- 43 — Discount Coupons.
- 44 — Order History.
- 45 — Order Cancellation.

There are 51 existing test cases.

Stories 36–41 have completed application-aware automation validation.

33 test cases have been validated through Chromium, including five Registration tests verified through actual autonomous execution.

28 additional validated scripts are awaiting authorization.

Stories 42–45 remain incomplete.

A material script version-preservation issue has been identified.

A consistent pre-versioning SQLite backup has already been created and its integrity verified.

The earlier database backup contains 48 script records that may support historical source recovery.

The latest PROGRESS_CHECKPOINT.md contains the current implementation state.

Treat these figures as starting information. Verify actual current repository and database state before making changes.

## 3. Autonomous execution strategy

At the beginning:

- Read PROGRESS_CHECKPOINT.md.
- Review the existing implementation and outstanding requirements.
- Identify completed, partially completed and pending functionality.
- Create or update a persistent MVP_COMPLETION_CHECKLIST.md.
- Define clear acceptance criteria for every remaining milestone.

Then implement the remaining milestones sequentially.

After completing each milestone:

- Run appropriate verification.
- Record actual results.
- Update PROGRESS_CHECKPOINT.md.
- Update MVP_COMPLETION_CHECKLIST.md.
- Automatically proceed to the next unfinished milestone.

Do not wait for another continuation prompt.

Do not repeatedly scan the entire repository or repeat completed work.

Make reasonable technical implementation decisions independently.

When a noncritical issue occurs, investigate and resolve it.

If an issue cannot be resolved immediately, document it, continue independent tasks and revisit it later.

Do not stop the entire implementation because one component is waiting for human approval.

## 4. Milestone A — Script version management

Resolve the existing regeneration workflow that overwrites historical source code.

Implement:

- Permanent logical script identities.
- Immutable script version records.
- Version numbers.
- Source preservation.
- Content hashes.
- Version creation timestamps.
- Generation reasons.
- Validation evidence.
- Version-specific approvals.
- Current-version references.
- Historical source inspection.
- Version comparison.
- Audited historical version restoration.
- Execution-to-version linkage.
- Transactional version creation.
- Concurrent regeneration safety.
- Unchanged-content deduplication.

Ensure materially modified scripts do not inherit previous authorization.

Route every script generation and regeneration entry point through the centralized version-preserving service.

Implement a safe and idempotent database migration.

Use the existing verified backup where appropriate.

Preserve existing stories, test cases, script identities, execution history, notifications and audit records.

Investigate historical source recovery using existing backups, Git history and execution artifacts.

Recover only reliably identifiable historical content.

Record provenance.

Do not fabricate missing historical versions or incorrectly associate recovered source with previous executions.

Mark historical execution versions as unknown when exact evidence is unavailable.

Add comprehensive automated tests for the new versioning behavior.

Complete and verify this milestone before regenerating additional scripts.

## 5. Milestone B — Complete ShopEase

Complete ShopEase strictly according to the ten existing Azure DevOps stories and their acceptance criteria.

Do not expand ShopEase into a commercial e-commerce platform.

Complete Stories 42, 43, 44 and 45.

### Story 42 — Checkout

Implement confirmed missing requirements, including:

- Accurate order summary.
- Required shipping address fields.
- Address validation.
- Cash on Delivery.
- Stock revalidation.
- Inventory reduction.
- Duplicate-submission protection.
- Transactionally consistent order placement.

### Story 43 — Discount Coupons

Review the actual acceptance criteria and implement only missing required functionality.

Verify applicable discount calculations, eligibility, invalid coupons, threshold behavior and other explicitly required scenarios.

### Story 44 — Order History

Implement and verify only the existing order history requirements.

### Story 45 — Order Cancellation

Implement and verify only the existing cancellation requirements.

For each story:

- Review existing acceptance criteria and test cases.
- Identify confirmed application gaps.
- Implement required missing functionality.
- Preserve existing working behavior.
- Add deterministic local-demo fixtures where required.
- Update the reusable application context.
- Regenerate affected scripts using version management.
- Preserve existing story, test case and logical script IDs.
- Run static validation.
- Run TypeScript typecheck.
- Run actual Chromium validation.
- Record execution evidence and coverage gaps.

Do not silently change requirements or weaken assertions.

ShopEase development is a deliberate development activity performed by Codex.

The QA Agent itself must never automatically modify an application under test to make tests pass.

## 6. Milestone C — Complete application-aware automation

Review all 51 existing test cases.

Ensure each applicable automation script has:

- Correct acceptance criteria mapping.
- Verified application routes.
- Verified locators.
- Valid test data.
- Meaningful business assertions.
- Appropriate setup and cleanup.
- Safe execution behavior.
- Technical validation.
- Version-specific evidence.

Identify genuinely unsupported or manual-only cases.

Do not claim complete coverage when gaps remain.

Improve reusable automation generation rather than hardcoding the agent to ShopEase.

Keep application-specific knowledge in the application-context layer.

Preserve existing successful automation.

## 7. Milestone D — Modern enterprise dashboard

Redesign the existing QA Agent dashboard into a polished, responsive enterprise AI product.

Reuse the existing frontend and backend wherever practical.

Avoid unnecessary framework migration.

Implement:

- Collapsible navigation sidebar.
- Responsive full-width layout.
- Readable typography.
- Consistent spacing.
- Professional cards and tables.
- Accessible controls.
- Light and dark themes.
- Persisted theme preferences.
- Clear status labels.
- Search and filtering.
- Loading, empty and error states.
- Actual unread notification counts.

Provide dedicated navigation for:

- Overview.
- User Stories.
- Test Cases.
- Automation Scripts.
- Automation Approval Center.
- Execution History.
- Regression Testing.
- Defect Approval Center.
- Defect Management.
- Notifications.
- Reports and Analytics.
- LLM Configuration.
- Settings.

Make all major workflows accessible without requiring users to discover hidden Inspect actions.

Use actual persisted data.

Do not hardcode dashboard metrics.

Clearly distinguish generated, validated, authorized, executed, passed, failed and blocked tests.

Display current scripts and historical versions separately.

## 8. Milestone E — Intelligent automation authorization

Implement three configurable automation approval modes.

### Manual Mode

Every new or materially modified script requires explicit human approval.

Retain Manual Mode as the default until I explicitly authorize another mode.

### Intelligent Mode

Automatically authorize scripts only when objective eligibility requirements are satisfied.

Use applicable technical validation, application-context verification, acceptance criteria mapping, meaningful assertions, approved test data, authorized environment, safe operations and execution evidence.

Uncertain or unsafe scripts must remain in MANUAL_REVIEW.

Do not rely solely on an LLM confidence score.

### Autonomous Mode

Automatically authorize and execute eligible scripts within explicitly configured trusted test environments.

Retain all mandatory technical, safety and security restrictions.

Never bypass production restrictions or unresolved validation failures.

### Backend enforcement

Apply authorization policies consistently across all execution entry points.

Bind authorization to the exact script version and content hash.

Persist policy decisions, reasons, evidence, operator identity and timestamps.

Require authorized operator permission for policy changes.

Do not activate Intelligent or Autonomous Mode on my behalf.

Test all three modes in isolated test fixtures without changing the live operator-selected policy.

## 9. Milestone F — Centralized Automation Approval Center

Implement a dedicated approval interface.

Display:

- Story and test case IDs.
- Script identity and version.
- Test objective.
- Plain-English test steps.
- Acceptance criteria coverage.
- Test data.
- Business assertions.
- Technical validation.
- Actual execution evidence.
- Risks.
- Coverage gaps.
- Approval recommendation.
- Current authorization status.

Provide:

- Individual review.
- Source inspection.
- Version history.
- Version comparison.
- Evidence inspection.
- Approval.
- Rejection with reason.
- Deferred review.
- Regeneration request.
- Search and filtering.
- Explicit bulk approval of reviewed eligible scripts.

Bulk approval requires authorized human confirmation.

Never include scripts that fail mandatory eligibility requirements.

Provide deterministic explanations when the configured LLM is unavailable.

The user should not need to understand TypeScript to review automation.

## 10. Milestone G — Autonomous story execution

Complete and verify the Azure DevOps-driven lifecycle.

When a story moves to Code Review:

- Retrieve requirements.
- Generate or update test cases idempotently.
- Generate application-aware automation.
- Validate generated scripts.
- Apply the configured authorization policy.

When a story moves to QA:

- Automatically select applicable authorized scripts.
- Create a persisted execution record.
- Execute actual Playwright tests.
- Collect reports, screenshots, traces and logs.
- Analyze results.
- Persist metrics.
- Notify the user.
- Explain execution outcomes.

Verify genuine Azure DevOps webhook delivery and story-specific execution for all eligible stories.

Do not approve scripts on my behalf.

If live execution requires my authorization, prepare the approval interface and continue other independent implementation work.

Do not automatically move stories to QA Done.

## 11. Milestone H — Intelligent execution explanations

Automatically explain completed story executions in business-friendly language.

Include actual:

- Applicable test cases.
- Selected tests.
- Executed tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Unexecuted cases.
- Pass rate.
- Execution coverage.
- Duration.
- Application defects.
- Automation failures.
- Environment issues.
- Remaining risks.
- Advisory QA sign-off recommendation.

Use actual persisted evidence.

Use the configured LLM where available.

Provide deterministic fallback explanations.

Never fabricate metrics or unsupported conclusions.

## 12. Milestone I — Complete regression execution

When a story moves to QA Done:

Automatically execute the complete applicable authorized regression suite across ShopEase, not only the triggering story.

Exclude unsafe, unauthorized, obsolete, unrelated or incompatible scripts.

Persist the selected scope and exact script versions.

Provide:

- Total applicable cases.
- Selected and executed tests.
- Pass, fail, skip and blocked counts.
- Unexecuted cases.
- Execution coverage.
- Module-wise results.
- Execution duration.
- Actual report links.
- Comparable historical regression results.
- Newly failed tests.
- Fixed failures.
- Persistent failures.
- AI regression explanation.
- Advisory release readiness recommendation.

Clearly distinguish complete authorized regression from complete application coverage.

Verify a genuine QA Done transition.

Do not automatically close stories.

## 13. Milestone J — Human-in-the-Loop defect management

Complete the intelligent failure-analysis and defect proposal workflow.

Distinguish:

- Application defects.
- Automation defects.
- Locator failures.
- Test-data issues.
- Environment failures.
- Authentication failures.
- Network failures.
- Flaky tests.
- Unknown failures.

Generate evidence-based defect proposals containing:

- Expected behavior.
- Actual behavior.
- Reproduction steps.
- Acceptance criteria.
- Business impact.
- Suggested severity and priority.
- Probable cause, clearly distinguished from confirmed cause.
- Supporting screenshots and traces.
- Related story and test case.
- Exact execution and script version.

Implement the interactive Defect Approval Center.

Support:

- Approve and create.
- Edit and approve.
- Reject.
- Defer.
- Rerun.
- Evidence inspection.

MANDATORY:

Never create an Azure DevOps bug without explicit human approval.

This requirement applies regardless of the selected automation approval mode.

Enforce approval in the backend for every bug creation path.

Bind approval to the exact reviewed proposal version.

Persist operator identity, approval reason and audit history.

Prevent unauthorized approval, duplicate creation and unsafe retries.

No LLM, worker or automated process may approve its own defect proposal.

## 14. Milestone K — Controlled defect demonstration

Use the existing Story 43 SAVE10 scenario.

First establish a passing baseline.

Introduce an isolated and reversible local-demo defect that applies 5% instead of the expected 10%.

Execute the relevant authorized test.

Verify:

- Genuine assertion failure.
- Actual expected and observed values.
- Evidence collection.
- Application defect classification.
- Intelligent defect explanation.
- Persisted defect proposal.
- Pending Approval status.
- User notification.

Stop only the live bug creation action while waiting for my explicit approval.

Continue unrelated verification tasks.

Do not create a live Azure DevOps bug before my approval.

After I approve, verify actual bug creation, returned bug ID, URL, relationships, audit records and duplicate prevention.

Restore correct ShopEase behavior, including if verification fails or the demonstration is interrupted.

Rerun the affected tests and explain the results.

Do not automatically close the Azure DevOps bug.

## 15. Milestone L — Notifications, reruns and reporting

Complete and verify:

- Persistent Notification Center.
- Execution start and completion notifications.
- Failure notifications.
- Regression notifications.
- Defect approval notifications.
- Read and unread state.
- Report and evidence links.
- Manual rerun of all tests.
- Manual rerun of failed tests.
- Selected-test reruns.
- Applicable module reruns.
- Historical execution comparisons.
- Regression trends.
- Coverage metrics.
- Restart recovery.
- Audit trails.

All execution modes must enforce version-specific authorization.

Reruns must create new execution records without overwriting historical results.

## 16. Milestone M — Bring Your Own LLM

Complete and verify the existing configurable LLM architecture.

Support the already implemented providers:

- OpenAI.
- Custom OpenAI-compatible endpoints.
- Explicitly configured Ollama.

Preserve provider abstraction.

Verify:

- Provider configuration.
- Secure credential storage.
- Masked credentials.
- Connection testing.
- Model selection.
- Provider-specific error handling.
- Deterministic fallback reporting.
- Protection against unsafe endpoint configuration.
- No silent provider switching.

Do not claim support for unimplemented providers.

Do not expose API keys or secrets.

Use mocked provider tests where live credentials are unavailable.

Clearly distinguish mocked verification from live provider verification.

## 17. Milestone N — Genuine autonomous intelligence

Verify that the QA Agent is not merely executing scripts manually perfected by Codex.

Prepare a previously unseen user-story scenario to evaluate independent generation.

Use an isolated fixture for initial evaluation.

Request my permission before creating any new Azure DevOps story.

Measure the agent's initial ability to:

- Understand requirements.
- Generate test cases.
- Generate meaningful application-aware scripts.
- Validate automation.
- Apply authorization policy.
- Execute authorized tests.
- Analyze failures.
- Explain results.

Do not manually repair the initial generated scripts before recording their quality.

Report initial results, limitations and subsequent improvements separately.

## 18. Milestone O — Final MVP verification

Run comprehensive verification covering:

- Python automated tests.
- TypeScript typecheck.
- Actual Playwright execution.
- Database integrity.
- Database migration.
- Script version preservation.
- Authorization policies.
- Webhook authentication.
- Webhook idempotency.
- Story execution.
- Regression execution.
- Defect approval enforcement.
- Notifications.
- Manual reruns.
- Restart recovery.
- LLM configuration.
- Dashboard usability.
- Security restrictions.

Verify that administrative endpoints are not publicly accessible through ngrok.

Verify that no execution path bypasses mandatory authorization or environment restrictions.

Open the actual dashboard in the default Windows browser.

Capture real screenshots of all major pages and workflows.

Save screenshots and execution evidence in demo_evidence.

Do not fabricate screenshots or test results.

## 19. Final deliverables

Create or update:

- PROGRESS_CHECKPOINT.md.
- MVP_COMPLETION_CHECKLIST.md.
- MVP_FINAL_REPORT.md.
- Known limitations documentation.
- Setup and startup instructions.
- End-to-end demonstration instructions.
- Actual execution evidence and report references.

The final report must distinguish:

- Implemented functionality.
- Unit-tested functionality.
- Integration-tested functionality.
- Actual Chromium verification.
- Actual Azure DevOps verification.
- Pending human approvals.
- Known limitations.
- Unverified functionality.

Include actual test counts, execution outcomes, coverage, artifact paths and screenshots.

Do not declare the MVP complete if mandatory acceptance criteria remain unverified.

## 20. Mandatory constraints

- Preserve the standalone project identity.
- Preserve Flask, SQLite and Playwright.
- Preserve existing Azure DevOps stories and test cases.
- Preserve historical execution records.
- Preserve reliable script history.
- Limit ShopEase to the ten existing stories.
- Do not create new Azure DevOps stories or test cases without permission.
- Do not silently modify acceptance criteria.
- Do not weaken assertions.
- Do not automatically modify the application under test during QA Agent runtime.
- Do not expose credentials.
- Do not execute against production.
- Do not expose administrative endpoints publicly.
- Never create Azure DevOps bugs without explicit human approval.
- Do not approve scripts or defects on my behalf.
- Do not automatically change the live approval policy.
- Do not automatically close stories or bugs.
- Do not fabricate metrics, evidence or historical records.
- Do not automatically commit or push.
- Do not reinstall working dependencies unnecessarily.
- Do not introduce unrelated features.

## 21. When you may stop

Do not stop merely because a milestone is complete.

You may pause only when:

1. A mandatory human authorization is required for the specific next action.
2. Required credentials or permissions are unavailable.
3. A material requirement ambiguity cannot be safely resolved.
4. A genuine technical blocker prevents further independent progress.
5. The Codex usage limit interrupts execution.
6. All remaining MVP requirements have been implemented and verified.

When waiting for a human decision, continue all independent tasks that can safely proceed.

Consolidate nonurgent questions and approval requests instead of repeatedly interrupting me.

Do not ask me to make routine implementation decisions that you can reasonably resolve using existing requirements and architecture.

If usage limits interrupt execution, leave the repository in a consistent state and maintain a detailed checkpoint whenever possible.

On resumption, continue from the first incomplete checklist item without repeating completed work.

## 22. Start now

Read the current checkpoint.

Verify the actual project state.

Create or update MVP_COMPLETION_CHECKLIST.md.

Complete script version management first.

Then automatically continue through every remaining milestone until the entire MVP is implemented and verified, subject only to the mandatory human authorization boundaries.

Do not stop after presenting a plan.

Do not stop after completing script version management.

Do not stop after completing Checkout.

Do not stop after completing ShopEase.

Do not stop after redesigning the dashboard.

Continue until the complete MVP is delivered or a genuine unavoidable blocker is reached.

---

## Requirement snapshot: Prior comprehensive V2 functional specification (retained requirements)

# MASTER PROMPT — AI-Powered Autonomous QA Agent V2

## 1. Project objective

Continue development, enhancement and end-to-end verification of my existing standalone AI-powered Autonomous QA Agent.

The objective is to build an intelligent autonomous QA engineer that can:

- Understand Azure DevOps user stories and acceptance criteria.
- Generate comprehensive test cases.
- Publish test cases in Azure DevOps.
- Generate executable Playwright automation scripts.
- Automatically execute story-specific tests when a story moves to QA.
- Explain execution results to the user.
- Automatically execute the complete regression suite when a story moves to QA Done.
- Explain regression execution results to the user.
- Detect and analyze application defects.
- Explain proposed defects to the user.
- Obtain explicit user permission before creating any Azure DevOps bug.
- Provide comprehensive execution dashboards and reports.
- Allow users to configure their own LLM.
- Support manual test reruns and historical result comparisons.

This is a standalone project and is NOT part of Nexora.

## 2. Existing project environment

Project directory:

`C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent`

Existing technology stack:

- Python
- Flask
- SQLite
- Playwright TypeScript
- Azure DevOps REST APIs
- Existing LLM provider abstraction
- Existing dashboard frontend
- ngrok
- Windows PowerShell
- Conda environment: ai_env

Azure DevOps configuration:

- Organization: pgarg0471
- Project: QA-Agent-Demo
- Existing board columns: New → DEV → Code Review → QA → QA Done → Closed

Application URLs:

- QA Agent dashboard: http://127.0.0.1:8000/
- ShopEase application: http://127.0.0.1:5001/
- ngrok: [CURRENT_NGROK_URL]
- Webhook: [CURRENT_NGROK_URL]

Preserve the existing architecture. Do not rebuild the application or introduce unnecessary frameworks.

## 3. Current implementation status

The following work has already been reported as completed:

- Azure DevOps authentication and project connectivity.
- Azure DevOps board metadata discovery.
- Ten user stories created.
- 51 test cases generated.
- 48 story-associated Playwright automation scripts generated.
- Execution service and background execution mechanism.
- SQLite execution records and migrations.
- Failure analysis service.
- Azure DevOps bug creation service.
- Basic manual bug approval endpoint.
- Duplicate bug fingerprinting.
- Dashboard execution APIs.
- LLM configuration and encrypted credential storage.
- ShopEase demo application.
- ngrok tunnel.
- Webhook authentication.
- Dashboard protection against public ngrok access.
- Playwright 1.65.1 installation.
- Project-local Chromium and headless-shell browser cache.
- Successful Chromium headless launch.
- Successful ShopEase end-to-end smoke test.
- ShopEase minor-unit price calculation defect fixed.
- Previous Python test suite: 20 passed.
- Previous TypeScript typecheck: passed.

The latest successful smoke test covered registration, login, product search, cart, eligible SAVE10 checkout and order history.

Verify the current state before making changes. Treat these as previously reported results, not substitutes for current verification.

Do not repeat completed installation or troubleshooting tasks unless a genuine issue is detected.

## 4. Existing Azure DevOps stories

Reuse the following existing stories:

| Story ID | Functionality | Test Cases | Previously Generated Scripts |
|---|---|---:|---:|
| 36 | User Registration | 5 | 2 |
| 37 | User Login | 6 | 6 |
| 38 | Password Reset | 5 | 5 |
| 39 | Product Search | 6 | 6 |
| 40 | Filtering and Sorting | 6 | 6 |
| 41 | Cart Management | 5 | 5 |
| 42 | Checkout | 4 | 4 |
| 43 | Discount Coupons | 6 | 6 |
| 44 | Order History | 4 | 4 |
| 45 | Order Cancellation | 4 | 4 |
| Total | | 51 | 48 |

Do not recreate these stories or duplicate their test cases.

Investigate the three Registration test cases without corresponding automation scripts.

Generate additional automation only where technically feasible and supported by actual application functionality.

Clearly identify test cases requiring manual testing.

## 5. Mandatory end-to-end workflow

Implement and verify the following complete workflow.

### Stage 1: New and DEV

No automatic test execution is required.

Preserve existing story information and monitor relevant board transitions.

### Stage 2: Code Review

When a user story moves to Code Review:

1. Receive the authenticated Azure DevOps webhook.
2. Retrieve the user story and acceptance criteria.
3. Analyze the functional requirements.
4. Generate comprehensive structured test cases.
5. Include positive, negative, boundary and business-rule scenarios.
6. Publish and link test cases in Azure DevOps.
7. Generate Playwright TypeScript automation scripts.
8. Use actual application context.
9. Perform static validation.
10. Associate automation scripts with their corresponding test cases.
11. Present scripts for review and approval.
12. Notify the user that test generation is complete.

Prevent duplicate test case and automation generation.

### Stage 3: QA

When a user story moves to QA:

1. Receive the authenticated Azure DevOps webhook.
2. Identify the triggering story.
3. Select only approved automation scripts associated with that story.
4. Queue story-specific execution.
5. Notify the user that execution has started.
6. Execute tests using Playwright.
7. Capture actual results and supporting evidence.
8. Persist individual test results.
9. Analyze failures.
10. Generate a comprehensive execution summary.
11. Explain the execution results to the user in understandable language.
12. Recommend next actions and QA sign-off readiness.
13. Generate proposed bugs where evidence supports application defects.
14. Request explicit user approval before creating bugs.
15. Allow the user to rerun tests while the story remains in QA.

Do not execute unrelated stories during story-specific execution.

Do not automatically move the story to QA Done.

### Stage 4: QA Done

When a user story moves to QA Done:

1. Receive the authenticated Azure DevOps webhook.
2. Automatically select the complete applicable approved regression suite.
3. Include tests from all applicable stories and application modules.
4. Queue full regression execution.
5. Notify the user that regression has started.
6. Execute all selected tests.
7. Capture actual results and evidence.
8. Persist regression execution results.
9. Generate module-wise results.
10. Compare results with previous comparable regression executions.
11. Analyze newly failing and persistent failures.
12. Explain regression execution results to the user.
13. Identify potential application defects.
14. Generate proposed bugs.
15. Obtain explicit user approval before creating bugs.
16. Recommend regression and release readiness.
17. Allow full or partial regression reruns.

For the ShopEase demonstration, the regression suite must include all applicable approved automation associated with stories 36–45.

Do not restrict regression execution to the story that triggered QA Done.

Do not blindly execute unrelated historical scripts from the database.

### Stage 5: Closed

The user remains responsible for moving stories to Closed.

The QA Agent must not automatically close stories, approve releases or close Azure DevOps bugs.

## 6. Phase 1 — Verify infrastructure and automatic webhook delivery

Verify the current availability of:

- QA Agent.
- ShopEase.
- ngrok.
- Azure DevOps.
- Configured LLM.
- SQLite database.
- Playwright execution environment.

Inspect and repair the existing Azure DevOps Service Hook.

Verify:

- Correct organization and project.
- Correct team and board.
- Correct webhook URL.
- Correct webhook authentication.
- Correct work-item update event.
- Correct board-column transition detection.
- Correct handling of the board-specific Kanban field.
- Duplicate webhook prevention.
- Invalid webhook authentication rejection.
- Ignoring unrelated work-item updates.
- Preventing recursive processing of test case and bug creation events.

Do not use System.State as a substitute for the actual board-column field.

Verify a genuine Azure DevOps Service Hook delivery caused by an actual board transition.

Manual endpoint invocation must not be reported as automatic webhook verification.

If Service Hook configuration requires permissions or interactive authentication unavailable to you, provide exact instructions and continue independent tasks.

## 7. Phase 2 — Application-aware automation generation

Improve the existing automation generator so that it understands the actual application under test.

For ShopEase, use:

- Actual application routes.
- Existing HTML templates.
- Stable data-testid attributes.
- Actual input fields.
- Actual button names.
- Existing application functionality.
- Business rules.
- Test data requirements.
- Authentication flows.
- Existing successful smoke-test patterns.

Do not invent locators, URLs, credentials, APIs or application behavior.

Generate meaningful business assertions rather than simply checking page navigation.

Review and repair the existing scripts for stories 36–45.

Preserve existing Azure DevOps test case IDs.

Verify functionality against the actual story acceptance criteria.

Use deterministic, isolated test data.

Handle test setup and cleanup safely.

Prevent one test from corrupting another test's data.

Do not weaken assertions merely to make tests pass.

If application functionality does not exist, report the gap instead of fabricating successful execution.

Keep newly generated or materially modified scripts in an appropriate review state.

Approve only scripts that have been reviewed and authorized under the existing approval policy.

Do not bypass the script approval mechanism.

## 8. Phase 3 — Playwright execution engine

Reuse and enhance the existing execution service.

The execution service must use:

- automation/package.json.
- automation/package-lock.json.
- Existing lockfile-pinned Playwright version.
- Existing Playwright configuration.
- automation/.playwright-browsers.
- Existing Chromium and headless-shell binaries.

Do not reinstall or upgrade working dependencies unnecessarily.

Support:

- Story-specific execution.
- Full regression execution.
- Manual execution.
- Failed-test reruns.
- Selected-test reruns.
- Module-specific regression reruns.
- Configurable browser.
- Configurable timeout.
- Configurable retries.
- Safe parallel execution.
- Cancellation.
- Background processing.
- Restart recovery.

Capture:

- Individual test status.
- Execution duration.
- Assertion results.
- Expected and actual behavior.
- Failure messages.
- Screenshots.
- Playwright traces.
- Logs.
- JSON reports.
- HTML reports.

Use unique execution artifact directories.

Persist execution statuses including:

- Queued.
- Running.
- Passed.
- Failed.
- Skipped.
- Blocked.
- Timed out.
- Cancelled.
- Infrastructure failure.
- Manual review required.

Protect execution against unsafe generated code.

Restrict execution to explicitly approved non-production applications and environments.

Do not expose credentials through logs, screenshots or reports.

Use safe subprocess handling, controlled environment variables and validated script paths.

Do not execute arbitrary commands generated by the LLM.

## 9. Phase 4 — Story-specific execution results and user communication

Whenever a story moves to QA, automatically execute its approved story-specific tests.

After every execution or rerun, proactively notify the user.

The user should not need to manually inspect Playwright logs to understand the outcome.

Generate an execution summary containing:

- Story ID and title.
- Execution run ID.
- Execution trigger.
- Execution type.
- Environment.
- Browser.
- Start and completion timestamps.
- Execution duration.
- Total applicable test cases.
- Total automation scripts.
- Approved automation scripts.
- Selected tests.
- Executed tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Unexecuted test cases.
- Manual testing requirements.
- Pass rate.
- Test execution coverage.
- Acceptance criteria coverage where traceability exists.
- Potential application defects.
- Automation failures.
- Environment failures.
- Existing linked bugs.
- Pending defect approvals.
- Execution report link.

Calculate all metrics deterministically from actual persisted records.

Pass rate = Passed / (Passed + Failed) × 100.

Test execution coverage = Distinct executed applicable test case IDs / Total applicable test case IDs × 100.

If no tests were executed, display pass rate as not applicable.

Do not confuse automation script counts with test case counts.

Do not claim acceptance criteria coverage when traceability is unavailable.

### AI execution explanation

Use the configured LLM to explain:

- What was tested.
- Which functionality passed.
- Which functionality failed.
- Why failures occurred, where supported by evidence.
- Whether potential application defects exist.
- Whether automation or environment issues exist.
- Remaining testing gaps.
- Business impact.
- Recommended next actions.
- QA sign-off readiness.

Clearly distinguish confirmed observations from AI-inferred causes.

If the LLM is unavailable, provide a deterministic execution summary.

Example communication when tests pass:

"I have completed the story-specific execution for Story #37 — User Login. All six executed tests passed. No application defects were detected during this execution. The story is a candidate for QA sign-off, subject to completion of all required coverage and manual testing."

Example communication when tests fail:

"I have completed execution for Story #43 — Discount Coupons. Four tests passed and two failed. One failure indicates a potential application defect and another appears automation-related. I have prepared a proposed bug for your review. No Azure DevOps bug has been created without your approval."

These examples are illustrative. Always use actual execution data.

## 10. QA sign-off recommendation

Provide advisory recommendations such as:

- Ready for QA Sign-off.
- Additional Testing Required.
- Application Defects Detected.
- Automation Fix Required.
- Environment Issue.
- Investigation Required.
- Execution Incomplete.

Recommend QA sign-off only when:

- All required tests have passed.
- Required acceptance criteria coverage is established.
- Mandatory manual testing is completed.
- No required tests remain blocked or unexecuted.
- No unresolved blocking defects exist.

A 100% automated test pass rate does not automatically mean complete testing coverage.

The final QA sign-off decision belongs to the user.

## 11. Phase 5 — Full regression execution on QA Done

When any applicable story moves to QA Done, automatically execute the complete approved regression suite for the configured application.

Include:

- Current story tests.
- Previously tested story tests.
- Existing functional modules.
- Approved regression tests.
- Previously fixed defect regression tests where available.

Exclude:

- Unapproved scripts.
- Unsafe scripts.
- Obsolete scripts.
- Explicitly excluded tests.
- Tests belonging to unrelated applications.
- Tests incompatible with the selected environment.

Clearly report exclusions and coverage gaps.

For ShopEase, include applicable approved tests across:

1. User Registration.
2. User Login.
3. Password Reset.
4. Product Search.
5. Filtering and Sorting.
6. Cart Management.
7. Checkout.
8. Discount Coupons.
9. Order History.
10. Order Cancellation.

Persist the exact regression suite selected for each run, including test case IDs and script versions.

Prevent duplicate regression runs caused by duplicate webhook deliveries.

Every genuine new QA Done transition should trigger a new regression run.

Queue concurrent execution requests safely.

## 12. Regression execution reporting and communication

After every regression execution, automatically notify the user.

Provide a comprehensive regression summary containing:

- Triggering story.
- Regression run ID.
- Application and environment.
- Total applicable test cases.
- Total selected tests.
- Executed tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Unexecuted tests.
- Manual testing requirements.
- Pass rate.
- Execution coverage.
- Execution duration.
- Module-wise results.
- Potential application defects.
- Automation issues.
- Environment issues.
- Pending defect approvals.
- Linked Azure DevOps bugs.
- Regression report URL.

Use the configured LLM to explain:

- Why regression was triggered.
- Which modules were tested.
- Which modules passed.
- Which modules failed.
- Newly failing tests.
- Persistent failures.
- Previously failing tests that now pass.
- Business impact.
- Remaining testing gaps.
- Regression risks.
- Recommended next actions.
- Release readiness.

Do not claim that the triggering story caused a regression unless supported by evidence.

Example communication:

"I have completed the full regression execution triggered by Story #43 moving to QA Done. I executed the applicable approved tests across the ShopEase application. Some tests failed, and the evidence indicates potential application defects. I have prepared proposed bugs for your review. No Azure DevOps bugs have been created without your permission."

Replace example content with actual results.

## 13. Regression comparison and trends

Compare the current regression execution with the previous comparable regression execution.

Display:

- Previous and current pass rates.
- Previous and current execution coverage.
- Change in pass rate.
- Newly failing tests.
- Persistent failures.
- Previously failing tests that now pass.
- Newly added tests.
- Removed or excluded tests.
- Execution duration changes.
- Changes in potential application defect counts.

Use stable test case IDs.

Clearly identify differences in suite scope, environment, browser or script versions.

Do not treat tests absent from a previous execution as previously passing.

Provide historical regression pass rate and execution duration trends.

## 14. Regression and release readiness

Provide advisory recommendations such as:

- Regression Passed.
- Additional Testing Required.
- Regression Failed.
- Application Defects Detected.
- Automation Issues Detected.
- Environment Issue.
- Investigation Required.
- Execution Incomplete.

Recommend release readiness only when all required testing and coverage conditions are satisfied and no unresolved release-blocking defects remain.

Do not automatically close stories or approve deployments.

## 15. Phase 6 — AI failure analysis

For every failed test, capture actual failure evidence and classify the failure.

Support classifications including:

- Application defect.
- Automation script issue.
- Locator issue.
- Test data issue.
- Environment issue.
- Network issue.
- Authentication issue.
- Flaky test.
- Infrastructure issue.
- Unknown failure.

Use deterministic evidence and the configured LLM.

The LLM should provide advisory analysis, not invent facts.

A failed Playwright test must not automatically be classified as an application defect.

If evidence is insufficient, mark the failure as Investigation Required.

For potential application defects, generate a structured proposed bug.

## 16. Mandatory Human-in-the-Loop defect approval

This is a mandatory requirement and supersedes all previous instructions permitting automatic bug creation.

Under no circumstances should the QA Agent create an Azure DevOps bug without explicit user approval.

Remove or disable any automatic bug creation path that bypasses approval.

Enforce this requirement in the backend, not only in the dashboard.

The workflow must be:

1. Test failure detected.
2. Evidence captured.
3. Failure analyzed.
4. Potential application defect identified.
5. Proposed bug generated.
6. Defect explained to the user.
7. User notified.
8. Explicit approval requested.
9. User approves, edits, rejects or defers.
10. Azure DevOps bug created only after approval.
11. Actual bug ID and URL returned.

The LLM must never approve its own proposed bug.

Acknowledging execution results must not constitute bug approval.

Other tests must continue executing while approval is pending.

## 17. AI-powered defect explanation

Before requesting permission, explain the proposed defect to the user.

Include:

- What functionality was tested.
- What went wrong.
- Why the test failed.
- Relevant acceptance criteria.
- Expected behavior.
- Actual behavior.
- Reproduction steps.
- Preconditions.
- Probable root cause, where supported.
- Business impact.
- Affected functionality.
- Recommended severity.
- Recommended priority.
- Failure classification.
- Related story.
- Related test case.
- Execution run ID.
- Supporting screenshots.
- Playwright traces.
- Logs.
- Duplicate bug check.
- Recommendation on whether the defect should be logged.

Example:

"I detected a potential application defect while executing the SAVE10 coupon test for Story #43. The acceptance criteria require a 10% discount on eligible orders, but the application applied only 5%. This may result in customers receiving less discount than advertised. The failure is supported by the actual assertion and screenshot. I recommend creating an Azure DevOps bug. Would you like me to create it?"

Always use actual evidence.

Clearly distinguish observed facts from probable root causes.

## 18. Defect approval interface

Add a comprehensive defect review dialog to the existing dashboard.

Provide the following actions:

### Approve and Create Bug

Create the reviewed bug in Azure DevOps.

Display the actual bug ID and URL after successful creation.

### Edit and Approve

Allow the user to edit:

- Bug title.
- Description.
- Preconditions.
- Reproduction steps.
- Expected result.
- Actual result.
- Business impact.
- Severity.
- Priority.
- Other supported Azure DevOps fields.

Preserve the original AI-generated proposal for auditing.

Approval must apply to the exact reviewed version of the proposal.

Material edits after approval require renewed approval.

### Reject Bug

Require a rejection reason.

Do not create an Azure DevOps bug.

Preserve the execution evidence and rejection decision.

### Defer Review

Keep the proposed bug available for later review.

### Rerun Failed Test

Allow the user to rerun the relevant approved test.

Preserve historical results.

Do not automatically approve a proposed bug based on a rerun.

## 19. Defect Approval Center

Add a dedicated Defect Approval Center to the dashboard.

Display:

- Pending approvals.
- Approved defects.
- Rejected defects.
- Deferred defects.
- Bugs successfully created.
- Duplicate defects.
- Bug creation failures.
- Defects requiring investigation.

Support filtering by:

- Story.
- Test case.
- Execution run.
- Severity.
- Priority.
- Classification.
- Approval status.
- Date range.

Display a pending approval count in the dashboard navigation.

Persist all proposals and decisions in SQLite.

Pending approvals must survive application restarts and browser refreshes.

## 20. Defect lifecycle and Azure DevOps integration

Reuse the existing bug creation service.

Support appropriate lifecycle states:

- Detected.
- Analyzing.
- Investigation Required.
- Pending Approval.
- Deferred.
- Approved.
- Creating Bug.
- Bug Created.
- Rejected.
- Duplicate.
- Creation Failed.

Validate transitions on the backend.

Before creating a bug:

- Verify explicit approval.
- Verify the approved proposal version.
- Verify operator authorization.
- Verify Azure DevOps project configuration.
- Verify required process fields.
- Recheck duplicate fingerprints.

Create the bug using the actual supported Azure DevOps process fields.

Link the bug to the relevant story and test case using supported relationships.

Attach or reference supporting evidence where permitted.

Do not mark the bug as created until Azure DevOps confirms successful creation.

If creation fails, retain the approved proposal and actual error.

Provide safe retry functionality.

## 21. Duplicate bug prevention

Reuse and improve existing defect fingerprinting.

Check duplicates across:

- Story-specific execution.
- Regression execution.
- Manual reruns.
- Existing pending proposals.
- Previously created Azure DevOps bugs.

Associate repeated failure evidence with the existing defect where appropriate.

Prevent duplicate creation caused by:

- Repeated approval clicks.
- Concurrent requests.
- Duplicate webhooks.
- Execution retries.
- API timeouts.
- Application restarts.

If Azure DevOps may have created a bug before a response was lost, reconcile the result before retrying creation.

Do not automatically reopen or close existing bugs.

## 22. Audit trail and security

Persist:

- Original AI-generated proposal.
- User-edited proposal.
- Proposal version.
- Approval decision.
- Approver identity where available.
- Approval timestamp.
- Rejection reason.
- Execution run ID.
- Story ID.
- Test case ID.
- Evidence references.
- Azure DevOps bug ID.
- Azure DevOps bug URL.
- Creation attempts.
- Creation errors.

Use the authenticated operator identity where available.

If user authentication is not implemented, clearly document this limitation and restrict approval operations to a trusted local operator with appropriate request protections.

Do not fabricate user identities.

Protect against:

- Unauthorized approvals.
- CSRF.
- Duplicate requests.
- Invalid state transitions.
- Unsafe generated HTML.
- Credential exposure.
- Prompt injection through logs or evidence.
- Unauthorized artifact access.

Do not expose dashboard administration, LLM settings, execution controls or approval endpoints through the public ngrok tunnel.

Only the required authenticated webhook endpoint should be publicly accessible.

## 23. Phase 7 — Notification Center

Add a persistent Notification Center to the existing dashboard.

Add a notification bell with an unread notification count.

Notify the user when:

- Test case generation completes.
- Automation generation completes.
- Story-specific execution starts.
- Story-specific execution completes.
- Story-specific execution fails or is blocked.
- Manual rerun completes.
- Regression execution starts.
- Regression execution completes.
- Regression execution fails or is blocked.
- Defect approval is required.
- Azure DevOps bug creation succeeds.
- Azure DevOps bug creation fails.
- Infrastructure issues occur.

Each notification should include:

- Notification ID.
- Notification type.
- Title.
- Human-readable message.
- Timestamp.
- Related story ID.
- Related execution run ID.
- Related defect proposal ID.
- Read or unread status.
- Link to the relevant dashboard section.

Support:

- Mark as read.
- Mark all as read.
- Review later.
- Open execution report.
- Open defect proposal.

Persist notifications in SQLite.

Notifications must survive:

- Browser refresh.
- Dashboard closure.
- Application restart.
- Worker restart.

Prevent duplicate notifications for the same execution event.

Use lightweight polling or an existing real-time mechanism.

Do not introduce Redis, message brokers or other infrastructure solely for notifications.

## 24. Execution result dialogs

Create separate result dialogs for:

- Story-specific execution.
- Full regression execution.
- Manual reruns.

Display:

- Execution status.
- Passed and failed counts.
- Skipped and blocked counts.
- Pass rate.
- Execution coverage.
- Execution duration.
- AI-generated explanation.
- Individual test results.
- Failure classifications.
- Proposed defects.
- Evidence.
- Recommended next actions.

Provide appropriate actions:

- View Full Report.
- View Passed Tests.
- View Failed Tests.
- View Module Results.
- Compare Previous Execution.
- Review Proposed Bugs.
- Rerun Failed Tests.
- Rerun Selected Tests.
- Rerun All Story Tests.
- Rerun Full Regression.
- Acknowledge Results.
- Review Later.

Acknowledging results must not perform QA sign-off, release approval or defect approval.

## 25. Manual reruns

Allow users to rerun tests without another Azure DevOps board transition.

Support:

- All approved story-specific tests.
- Failed story-specific tests.
- Selected approved story tests.
- Full regression.
- Failed regression tests.
- Selected regression modules.
- Selected approved regression tests.

Every rerun must create a new execution record.

Preserve previous execution results and evidence.

Link reruns to their original execution runs.

After completion, notify the user and explain:

- Previously failed tests that now pass.
- Tests that continue to fail.
- Newly failing tests.
- Changes in pass rate.
- Changes in coverage.
- Remaining unresolved defects.

Do not automatically close Azure DevOps bugs when reruns pass.

## 26. Phase 8 — Comprehensive dashboard

Enhance the existing dashboard into a professional enterprise-quality QA command center.

Reuse the existing frontend architecture.

Provide the following sections.

### Overview

Display actual persisted metrics:

- Total user stories.
- Total generated test cases.
- Total automation scripts.
- Approved scripts.
- Automation coverage.
- Total execution runs.
- Story-specific execution runs.
- Regression execution runs.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Execution pass rate.
- Execution coverage.
- Pending defect approvals.
- Azure DevOps bugs created.
- Recent activity.

Clearly define metric denominators and reporting scope.

### Stories

Display:

- Story ID.
- Story title.
- Azure DevOps board column.
- Test case count.
- Automation script count.
- Automation approval status.
- Latest execution status.
- Latest pass rate.
- Execution coverage.
- QA sign-off recommendation.
- Linked defects.
- Story details and execution history.

### Test Cases

Display:

- Azure DevOps test case ID.
- Related story.
- Test case title.
- Preconditions.
- Test data.
- Test steps.
- Expected results.
- Automation availability.
- Latest execution result.
- Azure DevOps link.

### Automation Scripts

Display:

- Script name.
- Related story and test case.
- Script version.
- Validation status.
- Approval status.
- Review action.
- Script contents.
- Execution eligibility.
- Latest execution result.

### Execution History

Display:

- Execution run ID.
- Execution type.
- Triggering story.
- Trigger source.
- Start and completion times.
- Duration.
- Passed and failed counts.
- Execution status.
- Report links.
- Rerun actions.

### Regression Dashboard

Display:

- Latest regression result.
- Regression history.
- Regression pass rate.
- Regression coverage.
- Module-wise results.
- Historical pass rate trend.
- Execution duration trend.
- Newly failing tests.
- Persistent failures.
- Resolved test failures.
- AI regression explanation.
- Release readiness recommendation.

### Defect Approval Center

Display all proposed defects, approval states, supporting evidence and review actions.

### Defect Management

Display:

- Azure DevOps bug ID.
- Bug title.
- Related story.
- Related test case.
- Severity.
- Priority.
- Creation status.
- Approval information.
- Duplicate information.
- Azure DevOps URL.

### Notification Center

Display execution updates, defect approval requests and historical notifications.

### LLM Settings

Provide secure Bring Your Own LLM configuration.

### Environment Settings

Provide configurable approved application URLs, browser settings, execution timeout, retries, parallel execution and regression scope.

### Dashboard design

Use a clean, modern, professional interface with:

- Consistent navigation.
- Clear status indicators.
- KPI cards.
- Execution trend charts.
- Module-wise result charts.
- Search and filters.
- Drill-down reports.
- Responsive layout.
- Loading states.
- Empty states.
- Error states.

Do not display fabricated metrics or placeholder results as real execution data.

## 27. Phase 9 — Bring Your Own LLM

Reuse the existing LLM provider abstraction.

Currently reported implemented adapters are:

- OpenAI.
- Custom OpenAI-compatible endpoints.
- Explicitly configured Ollama.

Verify the existing implementations.

Provide settings for:

- Provider.
- Model name.
- API key where required.
- Base URL where required.
- Temperature where supported.
- Maximum output tokens where supported.
- Request timeout.
- Default provider configuration.
- Connection testing.

Securely encrypt stored API keys.

Mask credentials in the UI.

Never return plaintext API keys through dashboard APIs.

Never expose keys in logs.

Protect custom endpoint configuration against unauthorized network access and SSRF while supporting explicitly authorized local providers.

Use the configured LLM consistently for:

- Story analysis.
- Test case generation.
- Automation generation.
- Failure analysis.
- Defect explanation.
- Story execution explanation.
- Regression execution explanation.
- QA sign-off recommendations.
- Release readiness recommendations.

Do not silently fall back to another provider.

If the configured LLM is unavailable, preserve execution results and provide deterministic reporting.

Do not advertise Azure OpenAI, Anthropic Claude or Google Gemini as supported unless their actual adapters are implemented and tested.

Avoid unnecessary provider expansion until the core workflow is verified.

## 28. Phase 10 — Database and reliability

Preserve the existing SQLite database and all historical records.

Create a timestamped backup before migrations.

Use safe, backward-compatible and idempotent migrations.

Persist:

- Stories.
- Test cases.
- Automation scripts and versions.
- Script approval records.
- Execution runs.
- Individual test results.
- Execution artifacts.
- Failure analyses.
- Defect proposals.
- Approval decisions.
- Bug mappings.
- Notifications.
- LLM configurations.
- Environment settings.
- Processed webhook events.
- Regression suite snapshots.
- Rerun relationships.

Reuse existing models and tables wherever possible.

Ensure:

- Transaction safety.
- Restart recovery.
- Durable background processing.
- Webhook idempotency.
- Notification idempotency.
- Defect approval idempotency.
- Safe concurrent execution.
- Safe database migrations.

Do not delete or reset the existing QA Agent database.

## 29. Phase 11 — Live end-to-end verification

Use the existing ShopEase application and Azure DevOps stories 36–45.

### Step A: Infrastructure

Verify QA Agent, ShopEase, ngrok, Azure DevOps connectivity, LLM connectivity and Playwright browser launch.

### Step B: Code Review

Verify real automatic Service Hook delivery for an authorized test transition.

Verify test generation idempotency without recreating existing test cases.

Verify application-aware automation generation.

Review and approve eligible scripts through the authorized approval mechanism.

### Step C: QA pilot

Move Story 36 to QA when eligible.

Verify:

- Real Azure DevOps webhook delivery.
- Automatic story-specific execution.
- Actual Playwright execution.
- Persisted results.
- Evidence generation.
- Dashboard update.
- Execution completion notification.
- AI execution explanation.
- Coverage calculation.
- QA sign-off recommendation.

Resolve actual issues before proceeding.

### Step D: Remaining stories

Process stories 37–45 sequentially.

Verify each story's execution and notification.

Record actual results for every story.

Do not fabricate passed tests.

### Step E: QA Done regression

Move one eligible story to QA Done.

Verify:

- Real automatic webhook delivery.
- Full regression execution.
- Applicable approved tests across all ten stories.
- Module-wise execution results.
- Regression completion notification.
- AI regression explanation.
- Regression dashboard.
- Regression report.
- Coverage gaps and exclusions.

### Step F: Controlled application defect

Use an isolated controlled defect in ShopEase.

Example:

- SAVE10 should apply 10%.
- Temporarily configure the application to apply 5%.

Execute the relevant approved test.

Verify:

- Genuine assertion failure.
- Actual expected and actual values.
- Screenshot and trace evidence.
- Correct failure classification.
- AI defect explanation.
- Proposed bug generation.
- Pending Approval status.
- Notification to the user.
- No Azure DevOps bug created before approval.

Stop at Pending Approval for the live demonstration.

Open the actual defect approval dialog and ask me to review and approve the proposed bug myself.

Do not approve it on my behalf.

After I approve it, verify:

- Actual Azure DevOps bug creation.
- Actual bug ID.
- Story and test case linkage.
- Evidence linkage where supported.
- Dashboard update.
- Duplicate bug prevention.

### Step G: Rejection and duplicate verification

Verify that:

- Rejecting a proposed bug does not create an Azure DevOps bug.
- Repeated failures do not create duplicate proposals unnecessarily.
- Repeated approval requests do not create duplicate bugs.
- Automation failures are not incorrectly logged as application defects.

Use mocked Azure DevOps tests for destructive, concurrency and failure scenarios where appropriate.

Clearly distinguish mocked tests from live verification.

### Step H: Defect correction and rerun

Disable the controlled defect.

Rerun the affected tests.

Verify:

- Correct application behavior.
- New execution record.
- Previous execution evidence preserved.
- Rerun completion notification.
- AI explanation of changed results.
- Regression comparison.
- No automatic bug closure.

Ensure controlled defects are disabled after verification, including when a verification step fails.

### Step I: Persistence and recovery

Verify that notifications, pending approvals and execution history survive application restarts.

Verify safe restart recovery.

### Step J: LLM settings

Verify configured OpenAI connectivity, provider configuration, key masking, encrypted storage, connection testing and failure fallback.

Verify other implemented providers using actual authorized configurations where available.

Do not claim live verification of unavailable providers.

## 30. Phase 12 — Automated testing

Add or extend automated tests covering:

- Azure DevOps webhook authentication.
- Board-column transition detection.
- Duplicate webhook prevention.
- Test case generation idempotency.
- Application-aware automation generation.
- Script approval enforcement.
- Story-specific test selection.
- Full regression test selection.
- Application and environment isolation.
- Playwright execution.
- Execution result parsing.
- Execution persistence.
- Pass rate calculations.
- Coverage calculations.
- Module-wise aggregation.
- Execution summary generation.
- Notification generation.
- Notification persistence.
- Duplicate notification prevention.
- Read and unread status.
- QA sign-off recommendations.
- Regression readiness recommendations.
- Failure classification.
- Proposed defect generation.
- Mandatory user approval.
- Proposal editing.
- Rejection.
- Deferred review.
- Unauthorized approval rejection.
- Concurrent approval requests.
- Duplicate bug prevention.
- Azure DevOps creation failure handling.
- Safe retry and reconciliation.
- Non-blocking execution.
- Regression comparisons.
- Manual reruns.
- LLM provider abstraction.
- Credential encryption and masking.
- LLM failure fallback.
- Restart recovery.
- Dashboard API authorization.

Run the complete Python test suite using the ai_env Conda environment.

Run TypeScript typecheck using the existing automation dependencies.

Run actual Playwright tests against ShopEase.

Report exact results.

Do not claim tests passed unless they actually ran successfully.

## 31. Phase 13 — Show me the actual dashboard

Open the running QA Agent dashboard in my default Windows browser.

Show me the actual implemented interface, not a mockup.

Capture real screenshots of:

1. Overview dashboard.
2. Stories dashboard.
3. Story details.
4. Test cases.
5. Automation scripts.
6. Script approval interface.
7. Story-specific execution results.
8. Passed execution report.
9. Failed execution report.
10. AI execution explanation.
11. QA sign-off recommendation.
12. Full regression dashboard.
13. Regression module-wise results.
14. Regression trend comparison.
15. Regression completion notification.
16. Defect Approval Center.
17. AI defect explanation.
18. Pending bug approval dialog.
19. Azure DevOps bug creation confirmation after my approval.
20. Notification Center.
21. Rerun comparison.
22. LLM settings.
23. Environment settings.

Save screenshots in the existing demo_evidence directory.

Provide actual screenshot paths.

Provide actual Playwright HTML report paths.

If browser screenshot capture is unavailable, explain the limitation and provide exact instructions to open the relevant pages.

Do not fabricate screenshots.

## 32. Process management

Keep these services running independently:

- QA Agent on port 8000.
- ShopEase on port 5001.
- ngrok tunnel.

Never terminate all Python processes when restarting a service.

Identify the exact process associated with the relevant service before restarting it.

Use dedicated persistent terminals where possible.

Preserve the working Playwright browser installation.

Update README with verified startup commands for:

- QA Agent.
- ShopEase.
- ngrok.
- Python tests.
- TypeScript typecheck.
- Playwright execution.

Include troubleshooting instructions.

## 33. Final implementation report

After completing the work, provide a comprehensive report containing:

### Implementation summary

- Features implemented.
- Existing features reused.
- Features modified.
- Files changed.
- Database migrations.
- Architectural decisions.

### Verification summary

- Python tests passed and failed.
- TypeScript typecheck result.
- Actual Playwright execution results.
- Actual webhook verification.
- Actual story-specific execution results.
- Actual regression execution results.
- Notification verification.
- Defect approval verification.
- LLM configuration verification.

### Story-wise results

For stories 36–45, report:

- Test case count.
- Automation script count.
- Approved script count.
- Executed tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Unexecuted tests.
- Coverage.
- QA recommendation.

### Regression results

Report:

- Total applicable tests.
- Selected tests.
- Executed tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Pass rate.
- Coverage.
- Duration.
- Module-wise results.
- Regression recommendation.

### Defect results

Report:

- Potential application defects detected.
- Pending approvals.
- Approved defects.
- Rejected defects.
- Actual Azure DevOps bugs created.
- Actual bug IDs and URLs.
- Duplicate defects prevented.
- Automation issues identified.

### Deliverables

Provide:

- Dashboard URL.
- ShopEase URL.
- Screenshot paths.
- Playwright report paths.
- Database backup path.
- Updated README path.
- Known limitations.
- Remaining blockers.
- Exact next steps if anything remains incomplete.

Clearly distinguish:

- Implemented and live-verified.
- Implemented and unit-tested.
- Implemented but not live-verified.
- Partially implemented.
- Not implemented.
- Blocked by external dependencies.

Azure DevOps Test Plans result publishing is not currently reported as implemented. Do not claim that local execution results have been published to Azure Test Plans unless that functionality is actually implemented and verified.

## 34. Mandatory constraints

- This is the standalone AI-powered Autonomous QA Agent, not Nexora.
- Preserve Flask, SQLite and Playwright.
- Reuse existing implementation wherever possible.
- Preserve existing user changes.
- Preserve existing database records.
- Preserve Azure DevOps stories 36–45.
- Do not recreate existing test cases.
- Do not reinstall working dependencies unnecessarily.
- Do not introduce unrelated architectural changes.
- Do not expose secrets or credentials.
- Do not bypass webhook authentication.
- Do not expose administrative endpoints through ngrok.
- Do not bypass script approval.
- Never create an Azure DevOps bug without explicit user approval.
- Do not approve demonstration bugs on my behalf.
- Do not automatically move stories to QA Done or Closed as a product feature.
- Controlled board transitions for verification must be deliberate and limited to the existing demo stories.
- Do not automatically close bugs.
- Do not execute tests against production.
- Do not fabricate test results.
- Do not fabricate dashboard metrics.
- Do not fabricate screenshots.
- Do not weaken assertions merely to achieve passing tests.
- Do not commit or push changes automatically.
- Do not unnecessarily redesign ShopEase.
- Do not pursue unrelated improvements or perfection beyond the defined scope.

## 35. Execution strategy and Codex usage optimization

My Codex usage allowance is limited.

Therefore:

- Resume from the latest successful ShopEase smoke test.
- Inspect only relevant files.
- Avoid repeatedly scanning the entire repository.
- Reuse existing services.
- Avoid unnecessary dependency installation.
- Avoid repeating completed work.
- Make targeted changes.
- Implement shared functionality once rather than duplicating story and regression implementations.
- Use existing execution, notification, defect and LLM services wherever possible.
- Execute one phase at a time.
- Run targeted tests during implementation.
- Run the complete test suite at appropriate milestones.

Maintain a concise progress checkpoint in the repository containing:

- Completed phases.
- Pending phases.
- Current task.
- Files modified.
- Verified results.
- Known blockers.
- Exact next action.

Update the checkpoint after each completed phase so work can resume if the Codex usage limit is reached again.

If a task is blocked, continue independent tasks.

Do not stop after providing an implementation plan.

Implement the functionality, run the tests, verify the actual behavior and show me the dashboard.

Pause only when explicit user approval, unavailable credentials, required permissions or another genuine blocker prevents further progress.

Start now by inspecting the current implementation and verifying the latest reported state. Then proceed through the remaining phases in dependency order.

---

## Requirement snapshot: Nine-phase implementation and dashboard requirements (retained requirements)

Resume development of the standalone AI-powered Autonomous QA Agent from the exact point where the previous Codex usage limit interrupted execution.

Continue using the existing master specification and PROGRESS_CHECKPOINT.md.

The usage limit has reset. Do not restart the project or repeat completed work.

# Phase 1 — Complete ShopEase and remaining automation

## Resume Story 40

ShopEase Filtering and Sorting functionality has already passed actual Chromium validation, including:

- Inclusive minimum and maximum price boundaries.
- Category filtering.
- Availability filtering.
- Combined filters.
- Invalid and reversed price validation.
- Sorting.
- No-match results.
- Clearing filters.

The previous execution was interrupted during regeneration of the six Azure DevOps-linked scripts.

Inspect the current files, database records and checkpoint to determine exactly what was completed.

Complete the interrupted regeneration, static validation, TypeScript typecheck and actual Chromium execution.

Preserve all existing IDs, relationships and history.

## Complete remaining stories

Continue in this order:

- Story 42 — Checkout.
- Story 43 — Discount Coupons.
- Story 44 — Order History.
- Story 45 — Order Cancellation.

For each story:

1. Review the original acceptance criteria and existing test cases.
2. Compare requirements with actual ShopEase behavior.
3. Identify confirmed application gaps.
4. Implement only functionality required by the existing stories.
5. Add deterministic test fixtures where necessary.
6. Update the reusable application context.
7. Regenerate or repair affected automation scripts.
8. Perform static validation and TypeScript typecheck.
9. Perform actual Chromium validation.
10. Record execution evidence and remaining coverage gaps.
11. Update PROGRESS_CHECKPOINT.md.

Strictly limit ShopEase development to the ten existing Azure DevOps stories.

Do not build unrelated e-commerce functionality.

Keep all newly generated or modified scripts in MANUAL_REVIEW until an authorized approval policy is configured or I explicitly approve them.

# Phase 2 — Redesign the QA Agent dashboard

I reviewed the actual QA Agent dashboard and found that the current interface is not sufficiently intuitive or polished.

The current interface has small fonts, excessive unused horizontal space, limited navigation, technical statuses and important actions hidden behind Inspect buttons.

Redesign it into a modern, professional enterprise AI SaaS dashboard.

Preserve the existing Flask backend, SQLite database, APIs, execution services and Azure DevOps integrations.

Reuse existing frontend components wherever practical. Do not introduce an unnecessary framework migration.

## Design requirements

Implement:

- Professional enterprise visual design.
- Responsive full-width layout.
- Collapsible navigation sidebar.
- Clear page titles and descriptions.
- Readable typography.
- Consistent spacing and components.
- Modern tables and cards.
- Accessible controls.
- Clear loading, empty and error states.
- Light and dark themes with persisted preferences.
- Notification bell with actual unread count.
- Meaningful business-friendly status labels.
- Search, filtering and sorting where appropriate.

Avoid excessive gradients, animations and decorative elements.

## Navigation structure

Provide dedicated navigation for:

1. Overview.
2. User Stories.
3. Test Cases.
4. Automation Scripts.
5. Automation Approval Center.
6. Execution History.
7. Regression Testing.
8. Defect Approval Center.
9. Defect Management.
10. Notifications.
11. Reports and Analytics.
12. LLM Configuration.
13. Settings.

Reuse existing APIs and implement missing APIs only where required.

All displayed metrics must come from actual persisted data.

Do not use hardcoded demonstration statistics.

## Overview dashboard

Display:

- Total tracked stories.
- Total test cases.
- Current automation scripts.
- Historical script versions separately.
- Validated scripts.
- Approved scripts.
- Pending automation reviews.
- Automation coverage.
- Execution coverage.
- Latest execution results.
- Pass rate.
- Pending defect approvals.
- Regression status.
- Recent activity.
- AI-generated quality summary.

Clearly distinguish static validation, authorization and actual successful execution.

Do not represent historical script counts as current test coverage.

# Phase 3 — Intelligent automation approval

The existing mandatory individual script approval mechanism creates unnecessary manual effort for large enterprise automation suites.

Implement configurable automation authorization policies.

## Manual Approval Mode

- Every new or materially modified script requires explicit human approval.
- Preserve the existing individual review mechanism.
- This must remain the default until I explicitly select another policy.

## Intelligent Approval Mode

Automatically authorize only scripts that satisfy the configured objective eligibility criteria.

Eligibility must include applicable checks for:

- Successful static validation.
- TypeScript compilation.
- Verified application context.
- Valid routes and locators.
- Meaningful business assertions.
- Acceptance criteria mapping.
- Approved test data.
- Authorized test environment.
- Safe operations.
- Absence of unresolved coverage gaps.
- Successful isolated validation where required.

Scripts with uncertain behavior, missing requirements, unsafe operations or incomplete validation must remain in MANUAL_REVIEW.

Do not rely solely on an LLM-generated confidence score.

Record the reasons and evidence behind every policy decision.

## Autonomous Mode

Automatically authorize and execute eligible scripts within an explicitly configured trusted test environment.

Mandatory safety, security and technical validation checks must still apply.

Do not allow this mode to bypass production restrictions, unsafe-operation detection or unresolved validation failures.

## Policy enforcement

Implement approval policies in the backend, not only in the UI.

Apply the authorization policy consistently across:

- Azure DevOps QA execution.
- QA Done regression execution.
- Manual reruns.
- Scheduled execution, if already supported.
- Other existing execution entry points.

Bind authorization to the exact script version or content hash.

Materially modified scripts must be reevaluated.

Persist policy decisions, operator identity, script version, timestamps, validation evidence and audit history.

Changing the approval mode requires an authorized operator.

Do not automatically switch the current environment to Intelligent or Autonomous Mode.

# Phase 4 — Centralized Automation Approval Center

Create a dedicated approval interface instead of requiring users to inspect every story separately.

For each script, display:

- Story ID and title.
- Azure DevOps test case ID.
- Script ID and version.
- Test objective.
- Acceptance criteria coverage.
- Test steps in plain English.
- Test data.
- Business assertions.
- Static validation status.
- Actual execution evidence, if available.
- Identified risks.
- Coverage gaps.
- Current approval status.
- AI-generated approval recommendation with supporting evidence.

Provide actions for:

- Review script.
- View source code.
- View execution evidence.
- Approve.
- Reject with reason.
- Request regeneration.
- Defer review.
- Filter by story and status.
- Select multiple eligible scripts for explicit bulk approval.

Bulk approval must require an authorized human confirmation and must not include scripts that fail mandatory eligibility checks.

Provide deterministic explanations when the configured LLM is unavailable.

The user should not need to read TypeScript source code to understand what a script tests.

# Phase 5 — Complete autonomous execution verification

After the remaining automation is validated and an authorized approval policy is selected, continue the original master specification.

Verify genuine Azure DevOps QA transitions for all eligible stories.

Verify:

- Authenticated webhook delivery.
- Automatic story-specific execution.
- Correct script authorization and selection.
- Actual Playwright execution.
- Persisted execution records.
- Screenshots, traces and reports.
- Persistent notifications.
- AI-generated execution explanations.
- Coverage calculations.
- QA sign-off recommendations.

Do not automatically move stories to QA Done.

# Phase 6 — Complete regression verification

Perform a genuine Azure DevOps QA Done transition after the applicable automation is authorized.

Verify that the agent executes the complete applicable approved regression suite across ShopEase, not only the triggering story.

Provide actual:

- Selected test counts.
- Executed, passed, failed, skipped and blocked counts.
- Unexecuted test cases.
- Coverage metrics.
- Execution duration.
- Module-wise results.
- Regression comparisons.
- AI-generated regression explanation.
- Release readiness recommendation.
- Report and evidence links.

Clearly disclose any unapproved or unsupported tests.

Do not automatically close stories.

# Phase 7 — Human-in-the-Loop defect management

Complete the previously agreed controlled SAVE10 defect demonstration.

Verify actual failure detection, evidence collection, defect classification, AI explanation and persisted defect proposal.

Present the proposed defect in the redesigned Defect Approval Center.

Allow the user to:

- Review the defect.
- Inspect supporting evidence.
- Edit the proposed bug.
- Approve and create.
- Reject.
- Defer.
- Rerun the test.

IMPORTANT:

Automation authorization and defect creation authorization are completely separate.

Regardless of whether Manual, Intelligent or Autonomous automation mode is selected, every Azure DevOps bug creation must require explicit human approval.

No LLM, background worker or automation policy may approve its own defect proposal.

Stop at Pending Approval during the live defect demonstration and request my personal approval.

Verify that no Azure DevOps bug exists before my approval.

After approval, verify actual bug creation, linkage, audit history and duplicate prevention.

Restore correct ShopEase behavior and rerun the affected tests.

Do not automatically close bugs.

# Phase 8 — Verify genuine autonomous intelligence

After the existing ten stories are complete, prepare a demonstration of the agent handling a previously unseen user story.

Request my permission before creating any new Azure DevOps story.

The purpose is to verify that the agent can independently:

- Understand acceptance criteria.
- Generate meaningful test cases.
- Generate application-aware automation.
- Validate generated scripts.
- Apply the configured authorization policy.
- Execute tests.
- Analyze results.
- Explain findings.

Do not manually prepare or repair the generated scripts before measuring the initial autonomous result.

Report initial success, failures, limitations and any subsequent improvements separately.

# Phase 9 — Final verification

Complete remaining master specification requirements, including:

- Manual reruns.
- Execution comparisons.
- BYOLLM verification.
- Secure credential storage.
- Restart recovery.
- Persistent notifications.
- Audit trails.
- Dashboard reports and analytics.

Run the complete Python test suite, TypeScript typecheck and actual Playwright verification.

Open the actual redesigned QA Agent dashboard in my default Windows browser.

Capture real screenshots of all major pages and save them in demo_evidence.

Provide actual execution artifact paths, report paths and screenshots.

# Mandatory constraints

- This is the standalone AI-powered Autonomous QA Agent, not Nexora.
- Preserve Flask, SQLite and Playwright.
- ShopEase scope is limited to the ten existing stories.
- Preserve all existing Azure DevOps story and test case IDs.
- Preserve historical scripts and execution records.
- Do not create new stories or test cases without permission.
- Do not silently change acceptance criteria.
- Do not weaken assertions to achieve passing tests.
- Do not automatically modify the application under test as part of QA Agent runtime behavior.
- Do not expose credentials.
- Do not expose administrative endpoints through ngrok.
- Do not execute against production.
- Never create an Azure DevOps bug without explicit human approval.
- Do not automatically close stories or bugs.
- Do not fabricate metrics, execution results or screenshots.
- Do not automatically commit or push.
- Do not reinstall working dependencies.
- Do not repeat completed infrastructure work.

# Execution strategy

Work sequentially through the phases.

Update PROGRESS_CHECKPOINT.md after every milestone.

Continue independent tasks while awaiting human decisions.

Conserve Codex usage by making targeted changes, reusing existing implementation, avoiding repeated repository scans and avoiding unnecessary refactoring.

Distinguish implemented functionality, verified functionality and pending functionality.

Do not stop after producing another implementation plan.

Start by completing the interrupted Story 40 automation milestone now.

---

## Requirement snapshot: Original ten story definitions and demo requirements (retained requirements)

# End-to-End Testing and Azure DevOps Demo Setup – AI-powered Autonomous QA Agent

You have recently implemented the core autonomous QA upgrade in my existing standalone AI-powered Autonomous QA Agent project.

The implementation includes Flask, SQLite, Azure DevOps integration, Playwright execution, regression execution, failure analysis, bug creation, LLM configuration and dashboard enhancements.

However, runtime verification was not completed because the Windows Store Python interpreter was inaccessible.

I now want you to resolve the runtime issues, create 10 detailed user stories in my existing Azure DevOps board, validate the complete application workflow and launch the upgraded dashboard so I can see and interact with it.

This is the standalone AI-powered Autonomous QA Agent project, not Nexora.

Do not create another project or redesign the existing application.

## Task 1: Resolve the Python environment issue

The project is located at:

`C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent`

Previously, this application used a Conda environment named `ai_env`.

First, inspect the available Python and Conda installations.

Check:

- where.exe python
- where.exe conda
- Get-Command python -All
- conda env list
- Existing virtual environments.
- Existing VS Code Python interpreter configuration.
- Project dependency files.

Do not use the blocked Windows Store Python executable.

If the ai_env Conda environment exists, use its Python interpreter directly or execute commands through:

`conda run -n ai_env python`

Verify that the selected Python interpreter works.

Check and install missing project dependencies into the correct environment only.

Verify:

- Flask.
- SQLAlchemy.
- OpenAI SDK.
- Cryptography and Fernet.
- Requests.
- Pytest.
- Other dependencies required by the existing implementation.

Check the Node.js and npm installations.

Verify Playwright and its required browser binaries.

Install missing dependencies using the existing dependency management approach.

Do not unnecessarily upgrade working dependencies.

If execution is blocked by Codex sandbox permissions, request the necessary approval instead of abandoning runtime verification.

Do not modify Windows security policies or reinstall Python without my approval.

## Task 2: Review the recently implemented upgrade

Inspect the current implementation and verify the following components:

- Azure DevOps webhook handler.
- Board-column transition detection.
- Test case generation.
- Automation script generation.
- Playwright execution service.
- Regression execution service.
- Database migrations.
- Background execution jobs.
- Failure classification.
- Bug creation service.
- Duplicate bug prevention.
- Dashboard APIs.
- Dashboard frontend.
- LLM provider settings.
- QA execution settings.
- Script approval mechanism.

Verify that the existing implementation uses System.BoardColumn rather than System.State.

Preserve all existing user data and uncommitted changes.

Fix actual defects that prevent the requested workflows from functioning.

Do not introduce unrelated features or perform unnecessary architectural refactoring.

## Task 3: Create 10 detailed Azure DevOps user stories

Use the existing Azure DevOps organization, project, team and authentication configuration from the application.

Do not ask me to paste my PAT or API keys into the conversation.

Do not print credentials.

Verify the configured Azure DevOps connection before creating work items.

Inspect the existing project process template, work-item types, board columns, area paths and iteration paths.

Create the following 10 user stories in the existing Azure DevOps project.

Use an e-commerce application as the sample business domain unless the repository already contains a suitable application under test. If an existing application is available, adapt these scenarios to its actual supported features and document the changes.

Prefix each story title with `[QA Agent Demo]` so the demo stories can be identified easily.

### Story 1: User Registration

**User story:**

As a new customer, I want to register using my name, email address and password so that I can create an account and access the application.

**Business rules and acceptance criteria:**

- First name, last name, email address, password and confirm password are mandatory.
- Leading and trailing whitespace in names should be trimmed.
- Email must follow a valid email format.
- Email addresses must be unique, irrespective of letter case.
- Password must contain between 8 and 64 characters.
- Password must contain at least one uppercase letter, lowercase letter, number and special character.
- Password and confirm password must match.
- The user must accept the terms and conditions.
- Successful registration creates an account and displays a success message.
- Invalid registration must display field-specific validation messages.
- Failed registration must not create a partial or duplicate account.

Include test data examples for valid registration, duplicate email, invalid email, empty fields, mismatched passwords and password-length boundaries.

### Story 2: User Login

**User story:**

As a registered customer, I want to log in securely so that I can access my account.

**Business rules and acceptance criteria:**

- Email and password are mandatory.
- Registered users with valid credentials can log in successfully.
- Successful login redirects the user to the account dashboard.
- Invalid credentials display a generic authentication error.
- Email matching is case-insensitive.
- Password matching is case-sensitive.
- Five consecutive failed login attempts temporarily lock the account for 15 minutes.
- A locked account cannot log in during the lockout period.
- Successful login resets the failed-attempt counter.
- Passwords must be masked.
- Unauthenticated users cannot access protected pages.
- Logout invalidates the active session.

Include valid, invalid, empty, locked-account and session-related test data.

### Story 3: Forgot Password and Password Reset

**User story:**

As a registered customer, I want to reset my forgotten password so that I can regain access to my account.

**Business rules and acceptance criteria:**

- The user must provide a valid email address.
- Registered users receive a password reset link.
- Registered and unregistered email addresses receive the same generic confirmation message to prevent account enumeration.
- Reset tokens expire after 30 minutes.
- Reset tokens can be used only once.
- The new password must satisfy the registration password policy.
- Password and confirm password must match.
- Expired or invalid tokens display an appropriate error.
- After a successful reset, the old password must no longer work.
- The new password must allow successful login.
- Existing sessions must be invalidated after password reset.

Include test data for valid, invalid, expired and reused tokens.

### Story 4: Product Search

**User story:**

As a customer, I want to search for products using keywords so that I can find relevant products quickly.

**Business rules and acceptance criteria:**

- Search supports complete and partial product names.
- Search is case-insensitive.
- Leading and trailing whitespace is ignored.
- Search supports product SKU where available.
- Search input must contain between 2 and 100 characters.
- Matching products display their name, price and availability.
- An unmatched search displays a meaningful no-results message.
- Special characters must be handled safely.
- Search must not crash when invalid input is entered.
- Search results must not contain unrelated products.
- Clearing the search restores the default product listing.

Include representative product names, SKUs, partial matches, empty input, special characters and input-length boundaries.

### Story 5: Product Filtering and Sorting

**User story:**

As a customer, I want to filter and sort products so that I can find products matching my preferences.

**Business rules and acceptance criteria:**

- Products can be filtered by category.
- Products can be filtered by minimum and maximum price.
- Products can be filtered by availability.
- Multiple filters can be applied simultaneously.
- Price range boundaries are inclusive.
- Minimum price cannot exceed maximum price.
- Negative price values are invalid.
- Products can be sorted by price ascending.
- Products can be sorted by price descending.
- Products can be sorted alphabetically.
- Sorting must preserve active filters.
- Clearing filters restores the original product listing.
- No matching products display a meaningful message.

Include products across multiple categories, price ranges and stock statuses.

### Story 6: Shopping Cart Management

**User story:**

As a customer, I want to manage products in my shopping cart so that I can review my purchases before checkout.

**Business rules and acceptance criteria:**

- Available products can be added to the cart.
- Adding the same product again increases its quantity.
- Product quantity must be between 1 and 10, subject to available stock.
- Quantity cannot exceed available stock.
- Zero, negative and non-numeric quantities are invalid.
- Customers can remove products from the cart.
- Line-item totals equal unit price multiplied by quantity.
- Cart subtotal equals the sum of line-item totals.
- Updating quantity recalculates totals immediately.
- Removing an item recalculates totals.
- Out-of-stock products cannot be added.
- Empty carts display an appropriate message.
- Cart contents persist across page refreshes for the active session.

Include products with different prices, stock quantities and quantity boundary values.

### Story 7: Checkout and Order Placement

**User story:**

As a customer, I want to complete checkout so that I can place an order successfully.

**Business rules and acceptance criteria:**

- Checkout requires a non-empty cart.
- The customer must be authenticated.
- Full name, address, city, state, postal code and phone number are mandatory.
- Postal code must contain six numeric digits for the configured Indian shipping address.
- Phone number must contain ten numeric digits.
- The order summary displays products, quantities, subtotal, shipping charges, discounts and final total.
- Shipping charges follow the configured shipping rules.
- Product stock must be validated before order placement.
- Successful order placement creates a unique order ID.
- Successful order placement reduces available inventory.
- The cart is cleared only after successful order placement.
- Repeated submission must not create duplicate orders.
- Failed order placement must not incorrectly reduce inventory or clear the cart.

Use simulated payment or cash on delivery in the demo application. Do not use real payment transactions.

### Story 8: Discount Coupon Application

**User story:**

As a customer, I want to apply discount coupons so that I can receive eligible discounts on my order.

**Business rules and acceptance criteria:**

- A valid coupon applies its configured discount.
- Coupon SAVE10 provides a 10 percent discount on an eligible subtotal of at least INR 1,000.
- The maximum discount for SAVE10 is INR 500.
- A subtotal of exactly INR 1,000 qualifies.
- A subtotal below INR 1,000 does not qualify.
- Invalid coupons display an appropriate error.
- Expired coupons cannot be applied.
- Only one coupon can be active at a time.
- Applying the same coupon repeatedly must not multiply the discount.
- Removing a coupon restores the original total.
- Updating cart contents recalculates coupon eligibility.
- Discounts must not make the order total negative.

Include boundary test data for subtotals of INR 999, 1,000, 1,001, 4,999, 5,000 and 5,001.

### Story 9: Order History and Order Details

**User story:**

As a registered customer, I want to view my previous orders so that I can track my purchases.

**Business rules and acceptance criteria:**

- Authenticated users can view their own order history.
- Orders are displayed in reverse chronological order.
- Each order displays order ID, date, total amount and current status.
- Selecting an order displays its products, quantities, prices and shipping details.
- Users can filter orders by status.
- Users can filter orders by date range.
- Users with no orders receive an appropriate empty-state message.
- Unauthenticated users cannot access order history.
- Users cannot access another customer's order by changing an order ID or URL.
- Invalid order IDs display an appropriate error.
- Order totals must match the original placed order.

Include multiple users, order statuses and order dates.

### Story 10: Order Cancellation

**User story:**

As a customer, I want to cancel an eligible order so that I can stop an unwanted purchase.

**Business rules and acceptance criteria:**

- Only the owner of an order can cancel it.
- Orders in Pending or Confirmed status can be cancelled.
- Shipped, Delivered and already Cancelled orders cannot be cancelled.
- Cancellation requires a confirmation action.
- Cancellation reason is mandatory.
- Successful cancellation updates the order status to Cancelled.
- Cancelled quantities are restored to available inventory exactly once.
- Repeated cancellation requests must not restore inventory multiple times.
- Cancelled orders remain visible in order history.
- Cancelling an order must not affect unrelated orders.
- Unauthorized cancellation attempts must be rejected.

Include orders in each supported status and multiple customer accounts.

## Task 4: Populate Azure DevOps stories correctly

For every user story, populate the supported Azure DevOps fields with:

- Title.
- User story description.
- Business objective.
- Detailed functional requirements.
- Preconditions.
- Business rules.
- Acceptance criteria.
- Test data examples.
- Expected business outcomes.
- Relevant tags.
- Priority.
- Area path.
- Iteration path.

Use structured HTML formatting where supported.

Write acceptance criteria into the actual Azure DevOps acceptance criteria field rather than placing everything only in the description.

Use Given/When/Then formatting where appropriate.

Assign suitable tags such as:

- QA-Agent-Demo
- Functional
- Regression
- Authentication
- E-Commerce

Use relevant tags for each story.

Create the stories in the initial backlog board column.

Do not create test cases manually. The QA Agent must generate them through its actual workflow.

Prevent duplicate story creation if this setup is executed again.

Check existing stories using the demo prefix and a stable identifier before creating new work items.

After creation, report all 10 story IDs, titles and Azure DevOps URLs.

## Task 5: Prepare an application under test

Inspect whether the repository already contains a suitable application under test.

If a working application exists, use it and configure the QA Agent accordingly.

If no application under test exists, create a small, isolated, deterministic local e-commerce demo application implementing the relevant features described in the 10 stories.

Keep this demo application separate from the QA Agent's core functionality.

The demo application must provide:

- Registration.
- Login and logout.
- Password reset using a simulated local email mechanism.
- Product listing.
- Product search.
- Filtering and sorting.
- Shopping cart.
- Checkout with simulated payment.
- Discount coupons.
- Order history.
- Order cancellation.

Use simple local storage or a separate SQLite database.

Include deterministic seeded test data and test accounts.

Provide stable accessibility roles, labels and data-testid attributes for Playwright automation.

Provide a reset mechanism for the demo test data.

Do not use external payment services or send real emails.

Document the actual application URL, available routes, supported functionality and test data.

Provide the automation generation service with sufficient application context, including supported routes, locators, fixtures and business rules.

Do not hardcode meaningless locators or assertions.

If any business requirement is not implemented in the demo application, explicitly document it and do not pretend that its automation is executable.

## Task 6: Run existing and newly added tests

Before triggering live Azure DevOps workflows, execute the project's automated test suite using the correct Python environment.

Verify:

- Existing unit tests.
- Database migrations.
- Board-column transition detection.
- Duplicate webhook prevention.
- Story-specific execution.
- Regression selection.
- Playwright JSON result parsing.
- Background execution.
- Failure analysis.
- Duplicate bug prevention.
- Dashboard API responses.
- LLM configuration.
- Credential masking.
- Script approval.
- Execution cancellation where implemented.

Run applicable JavaScript and TypeScript checks.

Run Playwright against the local demo application or approved test environment.

Verify at least one genuinely passing test and one genuinely failing test.

Fix implementation defects discovered during testing.

Do not weaken assertions merely to make tests pass.

Do not fabricate results.

Report the actual number of tests passed, failed and skipped.

## Task 7: Start the QA Agent and ngrok

Start the existing Flask application using the correct Python environment.

Preserve the existing startup command where possible:

`python run.py`

Verify the actual Flask port.

Start ngrok using the existing configured public domain and local port.

Reuse the existing ngrok configuration.

Do not create a new ngrok account or expose additional local services.

Verify:

- Flask is running.
- Dashboard is accessible.
- Dashboard APIs return valid responses.
- SQLite database migrations completed.
- ngrok tunnel is active.
- Azure DevOps webhook endpoint is accessible.
- Azure DevOps Service Hook is correctly configured.
- Webhook authentication remains enabled.

Do not expose dashboard administration or LLM credential-management endpoints publicly without authentication.

Keep the necessary application processes running for the demonstration.

## Task 8: Validate Code Review workflow

Select the User Registration story as the first pilot.

Move the story to Code Review using the actual Azure DevOps board transition mechanism.

Ensure that the operation changes the board column rather than merely changing System.State.

Verify that Azure DevOps sends the webhook event.

Verify that the QA Agent receives and processes the event.

Verify that the agent:

1. Retrieves the story description and acceptance criteria.
2. Generates structured test cases using the configured LLM.
3. Creates test cases in Azure DevOps.
4. Links the test cases to the story.
5. Generates Playwright TypeScript scripts.
6. Performs static validation.
7. Saves the generated scripts.
8. Displays the story and generated test cases on the dashboard.

Review the generated test cases for:

- Positive scenarios.
- Negative scenarios.
- Boundary-value scenarios.
- Preconditions.
- Realistic test data.
- Detailed steps.
- Meaningful expected results.
- Acceptance criteria coverage.

Fix any implementation issue that prevents successful generation.

Do not manually create test cases to simulate successful AI generation.

Once the pilot story works, move the remaining nine stories to Code Review sequentially.

Wait for each story's generation job to finish before triggering the next story.

Avoid excessive LLM requests and duplicate work items.

Report the actual number of test cases and scripts generated for each story.

## Task 9: Validate QA execution workflow

The current implementation places newly generated automation scripts into manual-review state.

Inspect each script before approving it.

Check:

- Valid TypeScript syntax.
- Correct application URL.
- Actual supported application routes.
- Reliable locators.
- Valid test data.
- Meaningful business assertions.
- Correct story and test case mapping.
- No destructive or unrelated operations.
- No unauthorized filesystem or network access.

Approve only scripts that are genuinely automation-ready.

Do not bypass the approval mechanism.

Move the pilot User Registration story from Code Review to QA.

Verify that the webhook automatically queues story-specific execution.

Verify that Playwright executes only approved scripts associated with that story.

Verify that:

- Execution status changes from Queued to Running.
- Actual test results are captured.
- Passed and failed results are correctly classified.
- Screenshots are captured for failures.
- Playwright traces are available where configured.
- Execution duration is recorded.
- Results are persisted in SQLite.
- The dashboard updates correctly.

Repeat for the remaining stories where approved automation is available.

Mark unsupported or unapproved scripts as Manual Review Required or Blocked.

Never mark unexecuted test cases as passed.

## Task 10: Validate QA Done regression workflow

Configure an approved regression suite containing previously validated automation scripts.

Ensure that regression selection is based on approved scripts and the configured regression scope.

Move one successfully tested pilot story to QA Done.

Verify that:

- The board-column transition triggers regression execution.
- Approved regression scripts are selected.
- The regression suite actually executes.
- Individual test results are recorded.
- Regression execution history is persisted.
- The dashboard distinguishes story execution from regression execution.
- Repeated delivery of the same webhook does not create duplicate regression runs.

Do not move all ten stories to QA Done simultaneously because that could trigger unnecessary repeated regression executions.

Keep the remaining stories in suitable board columns for demonstrating the workflow.

## Task 11: Validate failure analysis and bug creation

Introduce one controlled, intentional business defect into the isolated demo application.

For example, configure the SAVE10 discount coupon to calculate a 5 percent discount instead of the required 10 percent.

The defect must exist only in the demo application.

Do not introduce defects into the QA Agent itself or any customer application.

Execute the corresponding approved Playwright test.

Verify that:

- The test genuinely fails because of the incorrect business result.
- The expected result and actual result are recorded.
- A failure screenshot or other meaningful evidence is captured.
- Failure analysis identifies the business-rule mismatch.
- The failure is classified as an application defect when supported by evidence.
- The dashboard displays the failed test.
- A bug recommendation is created.

Verify the existing manual bug approval workflow.

Check Azure DevOps Bug work-item fields and permissions.

After confirming that the configured project is the designated demo project, approve and create one clearly labelled demo bug for the controlled defect.

The bug title must begin with `[QA Agent Demo Bug]`.

Verify that the created bug contains:

- Clear title.
- Reproduction steps.
- Expected result.
- Actual result.
- Severity.
- Priority.
- Environment.
- Related user story.
- Related test case.
- Execution evidence.
- Failure analysis.

Verify that the bug ID and URL appear on the dashboard.

Rerun the same failed test and verify that duplicate bug creation is prevented.

Also simulate an automation locator failure and verify that it is not incorrectly reported as an application defect.

Keep automatic bug creation disabled outside the designated demo configuration.

Restore the demo application to its correct behavior after verification.

Rerun the affected test and verify that it passes after the fix.

Preserve the historical failed execution and bug record.

Do not automatically close the Azure DevOps bug.

## Task 12: Validate Bring Your Own LLM functionality

Open and test the LLM settings functionality.

Verify the implemented providers:

- OpenAI.
- Custom OpenAI-compatible endpoint.
- Ollama, when explicitly configured and available.

Do not advertise Azure OpenAI, Claude or Gemini as supported because their adapters have not yet been implemented.

Verify:

- Provider selection.
- Model name configuration.
- API key masking.
- Secure encrypted credential storage.
- Test Connection functionality.
- Save Configuration functionality.
- Invalid credential handling.
- Provider error handling.
- Existing OpenAI backward compatibility.

Use the existing configured OpenAI provider for live generation unless another provider has already been explicitly configured.

Do not expose, print or replace my existing credentials.

Do not claim that an unavailable provider has been successfully tested.

## Task 13: Verify the complete dashboard

Open the existing upgraded dashboard.

Verify that it displays real persisted data from the completed workflows.

Check the following sections:

### Overview

- Total user stories.
- Total generated test cases.
- Total automation scripts.
- Approved automation scripts.
- Scripts requiring manual review.
- Total execution runs.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Pass percentage.
- Regression runs.
- Bugs created.

### Story details

- Azure DevOps story ID.
- Story title.
- Acceptance criteria.
- Generated test cases.
- Preconditions.
- Test data.
- Test steps.
- Expected results.
- Automation scripts.
- Script approval status.

### Execution history

- Story execution runs.
- Regression execution runs.
- Execution status.
- Passed and failed counts.
- Execution duration.
- Execution timestamps.

### Execution details

- Individual test results.
- Expected and actual results.
- Error details.
- Screenshots.
- Playwright traces.
- HTML reports.
- Failure analysis.
- Linked bugs.

### Defect management

- Created Azure DevOps bugs.
- Bug ID and URL.
- Related stories and test cases.
- Pending approvals.
- Failure classification.

### Settings

- LLM configuration.
- Application under test URL.
- Browser settings.
- Regression configuration.
- Automatic execution settings.
- Bug creation mode.

Fix any broken dashboard functionality, missing data, incorrect counts or UI errors.

Do not insert hardcoded dashboard metrics or fake execution records.

## Task 14: Show me the running dashboard

After completing verification:

1. Keep the Flask QA Agent running.
2. Keep the local demo application running, if created.
3. Keep ngrok running.
4. Open the QA Agent dashboard in my default browser.
5. Open the execution history page.
6. Open the latest story execution report.
7. Open the regression execution report.
8. Open the defect management page.
9. Open the LLM settings page.
10. Capture actual screenshots of the working dashboard and execution reports using Playwright where possible.

Save the screenshots in a dedicated demo evidence directory.

Provide the actual dashboard URL and demo application URL.

If opening a browser is blocked by the environment, provide the exact URL and explain the blocker.

Do not stop the application after completing the verification.

## Task 15: Final verification report

Provide a concise final report containing:

### Environment

- Python interpreter used.
- Conda environment used.
- Flask status.
- Node.js status.
- Playwright status.
- ngrok status.
- Azure DevOps connectivity.

### Azure DevOps stories

Provide a table containing:

- Story ID.
- Story title.
- Current board column.
- Generated test case count.
- Generated automation script count.
- Approved automation script count.
- Passed tests.
- Failed tests.
- Tests requiring manual review.
- Linked bug IDs.

### Automated verification

- Unit tests passed.
- Unit tests failed.
- Integration tests passed.
- Integration tests failed.
- Playwright tests passed.
- Playwright tests failed.
- Regression execution results.
- Duplicate webhook verification.
- Duplicate bug prevention verification.

### Application status

- Dashboard URL.
- Demo application URL.
- Azure DevOps board URL.
- Execution report locations.
- Dashboard screenshot locations.
- Files modified.
- Defects fixed.
- Remaining limitations.

Clearly distinguish:

- Implemented and verified.
- Implemented but not verified.
- Partially implemented.
- Not implemented.

Azure DevOps Test Plans result publishing is currently not implemented. Do not claim that execution results were published to Azure Test Plans unless that functionality actually exists and has been verified.

Local persisted execution results remain authoritative.

## Important constraints

- Do not rebuild the application.
- Do not integrate it with Nexora.
- Preserve Flask and SQLite.
- Preserve existing data and user changes.
- Do not delete existing Azure DevOps work items.
- Do not create duplicate demo stories.
- Do not expose secrets.
- Do not bypass script approval.
- Do not execute tests against production.
- Do not create fake test results.
- Do not create fake dashboard metrics.
- Do not weaken test assertions.
- Do not commit or push changes automatically.
- Avoid unnecessary scope expansion.
- Request approval when a required external operation is blocked.

Do not stop after providing an implementation plan.

Execute the tasks sequentially, resolve actual blockers, validate the workflows and show me the running dashboard.

Start by resolving the Python interpreter issue.
