/* TestBeyond Modules 5–8: Story Workspace, Execution Center, Defect Management, Approval Center */
(function () {
  const { state, esc, icon, fmtDate, fmtDuration, statusBadge, renderCodeViewer, navigate, api, confirmOperator, showToast, refreshAll, refreshLiveAdoMetadata, isScriptInScope, formatRunOutcomeMeta, storySyncSummary, renderRequirementText, registerModule } = window.TB;

  // =========================================================================
  // MODULE 5: STORY WORKSPACE (Primary Operational Workbench)
  // =========================================================================
  registerModule('workspace', {
    storySearch: '',
    compareLeftId: null,
    compareRightId: null,
    compareResult: null,

    async ensureStoryLoaded(storyId, force = false) {
      if (!storyId) return;
      if (!force && state.storyDetailsCache[storyId]) return;
      try {
        const data = await api(`/api/dashboard/stories/${Number(storyId)}/details`);
        state.storyDetailsCache[storyId] = data;
        if (state.workspaceActiveRunId) {
          await this.loadActiveRunDetails(state.workspaceActiveRunId);
        } else if (data.latest_story_run?.id) {
          await this.loadActiveRunDetails(data.latest_story_run.id);
        }
        if (state.route === 'workspace') TB.renderActiveModule();
      } catch (err) {
        showToast(`Unable to load Story #${storyId} workspace: ${err.message}`, true);
      }
    },

    async loadActiveRunDetails(runId) {
      if (!runId) return;
      try {
        const det = await api(`/api/dashboard/executions/${Number(runId)}`);
        state.executionDetailsCache[runId] = det;
        state.workspaceActiveRunId = Number(runId);
      } catch (_) {}
    },

    render(root) {
      const stories = state.stories || [];
      const matchingStories = stories.filter((s) => {
        const q = (this.storySearch || '').trim().toLowerCase();
        if (!q) return true;
        return [s.work_item_id, s.title, s.board_column].some((v) => String(v ?? '').toLowerCase().includes(q));
      });
      const selectedSummary = stories.find((s) => Number(s.work_item_id) === Number(state.selectedStoryId)) || matchingStories[0] || stories[0] || null;
      const storyId = selectedSummary ? Number(selectedSummary.work_item_id) : null;
      if (storyId && !state.storyDetailsCache[storyId]) {
        this.ensureStoryLoaded(storyId);
      }
      const detail = storyId ? state.storyDetailsCache[storyId] : null;
      const cases = detail?.test_cases || [];
      const eligibleCases = cases.filter((c) => c.executable);
      const ineligibleCases = cases.filter((c) => !c.executable);
      const selectedSet = state.workspaceSelectedCaseIds;
      const selectedEligibleIds = eligibleCases.filter((c) => selectedSet.has(c.id)).map((c) => c.id);

      const storyRuns = detail?.executions || [];
      const failedStoryRuns = storyRuns.filter((r) => (r.failed_tests || 0) > 0);
      const activeRunId = state.workspaceActiveRunId && storyRuns.some((r) => Number(r.id) === Number(state.workspaceActiveRunId))
        ? Number(state.workspaceActiveRunId)
        : (detail?.latest_story_run?.id || storyRuns[0]?.id || null);
      if (activeRunId && !state.executionDetailsCache[activeRunId]) {
        this.loadActiveRunDetails(activeRunId).then(() => { if (state.route === 'workspace') TB.renderActiveModule(); });
      }
      const activeRunDet = activeRunId ? state.executionDetailsCache[activeRunId] : null;

      const env = state.status || {};
      const approvedCount = cases.filter((c) => c.approval_status === 'APPROVED').length;
      const unapprovedCount = cases.filter((c) => c.approval_status && c.approval_status !== 'APPROVED' && !c.is_blocked).length;
      const blockedCount = cases.filter((c) => c.is_blocked).length;
      const sync = selectedSummary ? storySyncSummary(selectedSummary, detail?.story) : null;

      root.innerHTML = `
        <div class="stack-md">
          <!-- Story Selector Bar -->
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Story Workspace — Independent Story Execution &amp; Verification</h2>
                <p class="card-subtitle">Inspect story context, select approved test cases, execute through the single Playwright worker, and compare runs without triggering ADO board moves.</p>
              </div>
              <div class="toolbar">
                <input id="ws-story-search" class="input" type="search" placeholder="Filter stories…" value="${esc(this.storySearch)}" oninput="TB.modules.workspace.onStorySearch(this.value)">
                <select id="ws-story-select" class="select" aria-label="Select user story" onchange="TB.modules.workspace.selectStory(this.value)">
                  ${matchingStories.map((s) => `<option value="${Number(s.work_item_id)}" ${Number(s.work_item_id) === storyId ? 'selected' : ''}>#${Number(s.work_item_id)} — ${esc(s.title)}</option>`).join('')}
                </select>
                <button type="button" class="btn btn-sm" onclick="TB.refreshLiveAdoMetadata(true)">${icon('refresh-cw', 13)} Sync Live ADO</button>
                ${selectedSummary ? `<a class="btn btn-sm" href="${esc(selectedSummary.ado_url)}" target="_blank" rel="noopener noreferrer">${icon('external-link', 13)} Azure DevOps</a>` : ''}
                ${selectedSummary ? `<button type="button" class="btn btn-primary" ${eligibleCases.length ? '' : 'disabled'} onclick="TB.modules.workspace.executeStoryFromSummary(${storyId})">${icon('play', 14)} Execute Story</button>` : ''}
              </div>
            </div>
            ${selectedSummary ? `
              <div class="card-body stack-md">
                <div class="row-between">
                  <div class="stack-sm" style="gap:4px">
                    <div class="row-gap">
                      <span class="mono" style="font-size:15.5px;font-weight:700;color:var(--accent)">Story #${storyId}</span>
                      <strong style="font-size:15.5px">${esc(selectedSummary.title)}</strong>
                      ${sync.live
                        ? `<span class="badge badge-indigo">Live ADO: ${esc(sync.liveCol)} (Rev ${Number(sync.liveRev)})</span> <span class="badge">${esc(sync.liveState)}</span>`
                        : `<span class="badge">${esc(sync.syncedCol)}</span> <span class="badge">${esc(sync.syncedState)}</span>`}
                    </div>
                    <div class="xs muted">
                      ${sync.live ? `Live ADO changed ${fmtDate(sync.liveChanged)} (checked ${fmtDate(sync.liveFetched)}) · ` : ''}
                      Last synced DB: ${esc(sync.syncedCol)} · Rev ${Number(sync.syncedRev)} (${fmtDate(sync.syncedAt)}) · ${esc(sync.stageLabel)}
                    </div>
                  </div>
                  <div class="row-gap xs">
                    <span class="chip"><strong>${cases.length || selectedSummary.test_cases_count}</strong> Cases</span>
                    <span class="chip chip-success"><strong>${approvedCount}</strong> Approved</span>
                    <span class="chip chip-warning"><strong>${unapprovedCount}</strong> Unapproved</span>
                    <span class="chip ${blockedCount ? 'chip-danger' : ''}"><strong>${blockedCount}</strong> Blocked</span>
                  </div>
                </div>

                <!-- Story Run vs Applicable Regression Separation -->
                <div class="grid grid-2">
                  <div class="card" style="padding:10px 14px;background:var(--bg-surface-alt)">
                    <div class="xs muted">Latest Story-Specific Run</div>
                    ${detail?.latest_story_run ? `
                      <div class="row-between" style="margin-top:4px">
                        <span><strong>Run #${Number(detail.latest_story_run.id)}</strong> (${esc(detail.latest_story_run.execution_type)}) · ${detail.latest_story_run.passed_tests}/${detail.latest_story_run.total_tests} passed · ${fmtDuration(detail.latest_story_run.duration_ms)}</span>
                        ${statusBadge(detail.latest_story_run.status)}
                      </div>` : '<div class="small muted" style="margin-top:4px">No story-specific run recorded.</div>'}
                  </div>
                  <div class="card" style="padding:10px 14px;background:var(--bg-surface-alt)">
                    <div class="xs muted">Latest Applicable Full Regression</div>
                    ${selectedSummary.latest_regression_run ? `
                      <div class="row-between" style="margin-top:4px">
                        <span><strong>Run #${Number(selectedSummary.latest_regression_run.id)}</strong> (Story slice: ${selectedSummary.latest_regression_run.story_counts?.passed || 0}/${selectedSummary.latest_regression_run.story_counts?.total || 0} passed)</span>
                        ${statusBadge(selectedSummary.latest_regression_run.status)}
                      </div>` : '<div class="small muted" style="margin-top:4px">Story is outside latest regression or no regression recorded.</div>'}
                  </div>
                </div>
              </div>` : '<div class="card-body empty-state">No tracked stories available.</div>'}
          </div>

          ${detail ? `
            <!-- Story Detail Tabs -->
            <div class="card">
              <div class="tabs" role="tablist">
                ${[
                  ['details', '1. Story Details'],
                  ['cases', `2. Test Cases & Execution (${cases.length})`],
                  ['automation', `3. Automation (${(detail.generated_scripts || []).length})`],
                  ['history', `4. Execution History (${storyRuns.length})`],
                  ['defects', `5. Defects (${(detail.defects || []).length})`],
                ].map(([key, label]) => `<button type="button" role="tab" aria-selected="${state.workspaceTab === key}" class="tab-btn ${state.workspaceTab === key ? 'active' : ''}" onclick="TB.modules.workspace.setTab('${key}')">${label}</button>`).join('')}
              </div>

              <div class="card-body">
                ${this.renderTabBody(detail, selectedSummary, cases, eligibleCases, ineligibleCases, selectedEligibleIds, storyRuns, failedStoryRuns, activeRunDet, env)}
              </div>
            </div>
          ` : (storyId ? '<div class="card"><div class="card-body empty-state">Loading story workspace details…</div></div>' : '')}
        </div>`;
    },

    renderTabBody(detail, selectedSummary, cases, eligibleCases, ineligibleCases, selectedEligibleIds, storyRuns, failedStoryRuns, activeRunDet, env) {
      const tab = state.workspaceTab;

      if (tab === 'details') {
        const sync = storySyncSummary(selectedSummary, detail.story);
        return `
          <div class="stack-md">
            <div class="alert alert-info">
              <span><strong>Governance guarantee:</strong> Manual Story Workspace execution never moves Azure DevOps board columns, changes work-item state, approves unapproved scripts, or publishes defects without explicit human authorization.</span>
            </div>
            <div class="grid grid-2">
              <div class="card" style="padding:12px 14px;background:var(--bg-surface-alt)">
                <div class="xs muted">Live Azure DevOps Snapshot (Read-Only)</div>
                ${sync.live ? `
                  <div class="small" style="margin-top:4px">
                    Column: <strong>${esc(sync.liveCol)}</strong> · State: <strong>${esc(sync.liveState)}</strong> · Revision: <strong>${Number(sync.liveRev)}</strong>
                  </div>
                  <div class="xs muted" style="margin-top:2px">ADO Changed: ${fmtDate(sync.liveChanged)} · Fetched: ${fmtDate(sync.liveFetched)}</div>
                ` : '<div class="small muted" style="margin-top:4px">Live Azure DevOps metadata not loaded yet (click Sync Live ADO above).</div>'}
              </div>
              <div class="card" style="padding:12px 14px;background:var(--bg-surface-alt)">
                <div class="xs muted">Last-Synchronized Local Record &amp; Workflow Stage</div>
                <div class="small" style="margin-top:4px">
                  DB Column: <strong>${esc(sync.syncedCol)}</strong> · State: <strong>${esc(sync.syncedState)}</strong> · Rev: <strong>${Number(sync.syncedRev)}</strong>
                </div>
                <div class="xs muted" style="margin-top:2px">
                  Synced: ${fmtDate(sync.syncedAt)} · ${esc(sync.stageLabel)}
                  ${sync.latestWebhookRev ? ` · Latest webhook: Rev ${Number(sync.latestWebhookRev)} (${esc(sync.latestWebhookCol || 'N/A')})` : ''}
                </div>
              </div>
            </div>
            <div class="grid grid-2">
              <div class="stack-sm">
                <strong class="small">Original Story Description</strong>
                ${renderRequirementText(detail.story?.description, `ws-desc-${detail.story.work_item_id}`, 'No description persisted.')}
              </div>
              <div class="stack-sm">
                <strong class="small">Original Acceptance Criteria</strong>
                ${renderRequirementText(detail.story?.acceptance_criteria, `ws-ac-${detail.story.work_item_id}`, 'No acceptance criteria persisted.')}
              </div>
            </div>
            <div class="row-gap small muted">
              <span>Area Path: <strong>${esc(detail.story?.area_path || 'N/A')}</strong></span>
              <span>Iteration Path: <strong>${esc(detail.story?.iteration_path || 'N/A')}</strong></span>
              <span>Synced DB Revision: <strong>${Number(detail.story?.last_processed_rev || 0)}</strong></span>
              <span>Recorded Stage: <strong>${esc(sync.stageLabel)}</strong></span>
            </div>
          </div>`;
      }

      if (tab === 'cases') {
        const selectedCount = selectedEligibleIds.length;
        const scopeLabel = selectedCount ? `${selectedCount} selected case(s)` : `All ${eligibleCases.length} eligible case(s)`;
        const latestFailedRun = failedStoryRuns[0] || null;
        const latestPriorRun = storyRuns[0] || null;

        return `
          <div class="stack-md">
            <!-- Execution Config + Actions -->
            <div class="card" style="background:var(--bg-surface-alt)">
              <div class="card-body stack-md">
                <div class="row-between">
                  <div>
                    <strong class="small">Execution Configuration &amp; Scope</strong>
                    <div class="xs muted" style="margin-top:2px">
                      Application: <strong>${esc(env.application_name || 'Configured AUT')}</strong> ·
                      Target: <code class="mono">${esc(env.test_base_url || 'N/A')}</code> ·
                      Environment: <strong>${esc(env.test_environment || 'unapproved')}</strong> ·
                      Browser: <strong>${esc(env.playwright_browser || 'chromium')}</strong> ·
                      Policy: <strong>${esc(state.policy?.mode || 'MANUAL')}</strong>
                    </div>
                  </div>
                  <div class="row-gap xs">
                    <span class="badge badge-indigo">Scope: ${esc(scopeLabel)}</span>
                    <span class="badge badge-success">${eligibleCases.length} eligible</span>
                    <span class="badge ${ineligibleCases.length ? 'badge-warning' : ''}">${ineligibleCases.length} excluded</span>
                  </div>
                </div>

                <div class="row-between">
                  <div class="row-gap">
                    <button type="button" class="btn btn-sm" onclick="TB.modules.workspace.selectAllEligible(${Number(detail.story.work_item_id)})">Select all eligible (${eligibleCases.length})</button>
                    <button type="button" class="btn btn-sm" onclick="TB.modules.workspace.deselectAll()">Deselect all</button>
                  </div>
                  <div class="row-gap">
                    <button type="button" class="btn btn-sm btn-primary" ${selectedCount ? '' : 'disabled'} onclick="TB.modules.workspace.executeStory(${Number(detail.story.work_item_id)}, true)">
                      ${icon('play', 12)} Execute Selected (${selectedCount})
                    </button>
                    <button type="button" class="btn btn-sm btn-primary" ${eligibleCases.length ? '' : 'disabled'} onclick="TB.modules.workspace.executeStory(${Number(detail.story.work_item_id)}, false)">
                      ${icon('play', 12)} Execute All Approved (${eligibleCases.length})
                    </button>
                    ${latestPriorRun ? `<button type="button" class="btn btn-sm" onclick="TB.modules.workspace.rerunStoryRun(${Number(latestPriorRun.id)}, 'all')">Rerun Run #${Number(latestPriorRun.id)}</button>` : ''}
                    ${latestFailedRun ? `<button type="button" class="btn btn-sm" onclick="TB.modules.workspace.rerunStoryRun(${Number(latestFailedRun.id)}, 'failed')">Rerun Failed (Run #${Number(latestFailedRun.id)})</button>` : ''}
                  </div>
                </div>
              </div>
            </div>

            <!-- Case Selection Table -->
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Select</th>
                    <th>Case</th>
                    <th>Script &amp; Version</th>
                    <th>Approval</th>
                    <th>Latest Story Result</th>
                    <th>Eligibility</th>
                  </tr>
                </thead>
                <tbody>
                  ${cases.map((c) => {
                    const checked = state.workspaceSelectedCaseIds.has(c.id);
                    return `
                      <tr class="${checked ? 'row-selected' : ''}">
                        <td>
                          <input type="checkbox" aria-label="Select case ${Number(c.ado_test_case_id || c.id)}"
                            ${c.executable ? '' : 'disabled'}
                            ${checked && c.executable ? 'checked' : ''}
                            onchange="TB.modules.workspace.toggleCase(${Number(c.id)}, this.checked)">
                        </td>
                        <td>
                          <div><strong class="mono" style="color:var(--accent)">${c.ado_test_case_id ? `#${Number(c.ado_test_case_id)}` : `TC-${Number(c.id)}`}</strong> · <strong>${esc(c.title)}</strong></div>
                          <div class="xs muted" style="margin-top:2px">Source: ${esc(c.source || 'Explicit Requirement')} · Steps: ${(c.steps || []).length}</div>
                          ${(c.preconditions || []).length ? `<div class="xs muted">Preconditions: ${esc(c.preconditions.join('; '))}</div>` : ''}
                          <details style="margin-top:4px">
                            <summary class="xs" style="cursor:pointer;color:var(--accent)">Steps &amp; expected results</summary>
                            <ol class="xs" style="margin:4px 0 0;padding-left:16px">
                              ${(c.steps || []).map((st) => `<li><strong>${esc(st.action)}</strong> → <span class="muted">${esc(st.expected_result)}</span></li>`).join('')}
                            </ol>
                          </details>
                        </td>
                        <td class="xs">
                          ${c.script_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('automation', ${Number(c.script_id)})">Script #${Number(c.script_id)} · v${Number(c.version_number || 0)}</button>` : '<span class="muted">None</span>'}
                          <div class="xs muted">${c.validation_status || ''}</div>
                        </td>
                        <td>
                          ${c.approval_status ? statusBadge(c.approval_status) : '<span class="badge">Unmapped</span>'}
                          ${c.authorization_source ? `<div class="xs muted" style="margin-top:2px">${esc(c.authorization_source)}</div>` : ''}
                        </td>
                        <td class="xs">
                          ${c.latest_story_result ? `<div><strong>Story:</strong> ${statusBadge(c.latest_story_result.status)} <span class="muted">Run #${Number(c.latest_story_result.run_id)} · ${fmtDuration(c.latest_story_result.duration_ms)}</span></div>` : '<div class="muted">Story: Not run</div>'}
                          ${c.latest_regression_result ? `<div style="margin-top:3px"><strong>Regression:</strong> ${statusBadge(c.latest_regression_result.status)} <span class="muted">Run #${Number(c.latest_regression_result.run_id)}</span></div>` : ''}
                        </td>
                        <td class="xs">
                          ${c.executable ? '<span class="badge badge-success">Eligible</span>' : `<span class="badge badge-warning">Ineligible</span><div class="muted" style="margin-top:2px">${esc(c.ineligibility_reason || 'Not approved')}</div>`}
                        </td>
                      </tr>`;
                  }).join('')}
                </tbody>
              </table>
            </div>

            <!-- Inline Execution Results Viewer -->
            ${activeRunDet ? this.renderInlineExecution(activeRunDet) : ''}
          </div>`;
      }

      if (tab === 'automation') {
        const scripts = detail.generated_scripts || [];
        return scripts.length ? `
          <div class="stack-sm">
            ${scripts.map((sc) => `
              <div class="card" style="padding:12px 14px">
                <div class="row-between">
                  <div>
                    <strong class="mono">Script #${Number(sc.id)}</strong> · Version v${Number(sc.version_number || 0)} (ID ${Number(sc.version_id || 0)})
                    <div class="xs mono muted">sha256: ${esc(sc.content_hash || 'N/A')}</div>
                  </div>
                  <div class="row-gap">
                    ${statusBadge(sc.validation_status)}
                    ${statusBadge(sc.approval_status)}
                    ${sc.authorization_source ? statusBadge(sc.authorization_source) : ''}
                    <button type="button" class="btn btn-sm" onclick="TB.navigate('automation', ${Number(sc.id)})">Inspect in Studio</button>
                  </div>
                </div>
              </div>`).join('')}
          </div>` : '<div class="empty-state">No automation scripts linked to this story.</div>';
      }

      if (tab === 'history') {
        return `
          <div class="stack-md">
            <div class="row-between">
              <strong class="small">Story Execution Runs (${storyRuns.length})</strong>
              ${storyRuns.length >= 2 ? `
                <div class="row-gap xs">
                  <select id="ws-cmp-left" class="select">${storyRuns.map((r, i) => `<option value="${Number(r.id)}" ${i === 1 ? 'selected' : ''}>Run #${Number(r.id)} (${esc(r.status)})</option>`).join('')}</select>
                  <span>vs</span>
                  <select id="ws-cmp-right" class="select">${storyRuns.map((r, i) => `<option value="${Number(r.id)}" ${i === 0 ? 'selected' : ''}>Run #${Number(r.id)} (${esc(r.status)})</option>`).join('')}</select>
                  <button type="button" class="btn btn-sm" onclick="TB.modules.workspace.compareRuns()">Compare</button>
                </div>` : ''}
            </div>
            ${this.compareResult ? `
              <div class="alert alert-info">
                <div class="xs">
                  <strong>Run #${Number(this.compareResult.baseline_run_id)} vs Run #${Number(this.compareResult.comparison_run_id)}:</strong>
                  Newly failed: ${this.compareResult.newly_failed.length} · Fixed: ${this.compareResult.fixed.length} · Persistent failures: ${this.compareResult.persistent_failures.length}
                  <div class="muted" style="margin-top:2px">${esc(this.compareResult.note)}</div>
                </div>
              </div>` : ''}
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Run</th><th>Type</th><th>Status</th><th>Results</th><th>Duration</th><th>Actions</th></tr></thead>
                <tbody>
                  ${storyRuns.length ? storyRuns.map((r) => `
                    <tr>
                      <td class="mono"><strong>#${Number(r.id)}</strong></td>
                      <td><span class="badge">${esc(r.execution_type)}</span></td>
                      <td>${statusBadge(r.status)}</td>
                      <td class="xs">${r.passed_tests} passed · ${r.failed_tests} failed · ${r.skipped_tests} skipped</td>
                      <td class="xs">${fmtDuration(r.duration_ms)}</td>
                      <td class="row-gap">
                        <button type="button" class="btn btn-sm" onclick="TB.modules.workspace.viewInlineRun(${Number(r.id)})">Inspect</button>
                        <button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(r.id)})">Execution Center</button>
                        ${r.failed_tests ? `<button type="button" class="btn btn-sm" onclick="TB.modules.workspace.rerunStoryRun(${Number(r.id)}, 'failed')">Rerun Failed</button>` : ''}
                      </td>
                    </tr>`).join('') : '<tr><td colspan="6" class="empty-state">No execution runs recorded for this story.</td></tr>'}
                </tbody>
              </table>
            </div>
            ${activeRunDet ? this.renderInlineExecution(activeRunDet) : ''}
          </div>`;
      }

      if (tab === 'defects') {
        const defs = detail.defects || [];
        return defs.length ? `
          <div class="stack-sm">
            ${defs.map((d) => `
              <div class="card" style="padding:12px 14px">
                <div class="row-between">
                  <div>
                    <strong>${esc(d.title || `Proposal #${d.id}`)}</strong>
                    <div class="xs muted">Proposal #${Number(d.id)} · Run #${Number(d.execution_run_id || 0)} · Severity ${esc(d.severity || 'N/A')} · Priority ${esc(d.priority || 'N/A')}</div>
                  </div>
                  <div class="row-gap">
                    ${statusBadge(d.status)}
                    ${d.bug_id ? `<span class="badge badge-indigo">ADO Bug #${Number(d.bug_id)}</span>` : ''}
                    <button type="button" class="btn btn-sm" onclick="TB.navigate('defects', ${Number(d.id)})">Open in Defect Management</button>
                  </div>
                </div>
              </div>`).join('')}
          </div>` : '<div class="empty-state">No defect proposals or Azure DevOps bugs recorded for this story.</div>';
      }
      return '';
    },

    renderInlineExecution(det) {
      const run = det.run || {};
      const results = det.results || [];
      return `
        <div class="card" style="border-color:var(--accent-border)">
          <div class="card-header">
            <div>
              <h4 class="card-title">Execution Run #${Number(run.id)} · ${esc(run.execution_type)} ${statusBadge(run.status)}</h4>
              <p class="card-subtitle">${run.passed_tests || 0} passed · ${run.failed_tests || 0} failed · ${run.skipped_tests || 0} skipped · ${run.blocked_tests || 0} blocked · Pass rate: ${run.pass_rate != null ? `${run.pass_rate}%` : 'N/A'} · Duration: ${fmtDuration(run.duration_ms)}</p>
            </div>
            <div class="row-gap">
              ${run.report_url ? `<a class="btn btn-sm" href="${esc(run.report_url)}">JSON Report</a>` : ''}
              ${run.html_report_url ? `<a class="btn btn-sm" href="${esc(run.html_report_url)}">HTML Report</a>` : ''}
              <button type="button" class="btn btn-sm btn-primary" onclick="TB.navigate('executions', ${Number(run.id)})">Open in Execution Center</button>
            </div>
          </div>
          <div class="card-body stack-sm">
            ${det.summary?.explanation ? `<div class="small"><strong>Summary:</strong> ${esc(det.summary.explanation)}</div>` : ''}
            ${results.length ? `
              <div class="table-wrap">
                <table class="data-table">
                  <thead><tr><th>Case / Test</th><th>Version</th><th>Status</th><th>Expected vs Actual</th><th>Artifacts</th></tr></thead>
                  <tbody>
                    ${results.map((r) => `
                      <tr>
                        <td class="xs"><strong>${r.ado_test_case_id ? `Case #${Number(r.ado_test_case_id)} · ` : ''}${esc(r.title || '')}</strong></td>
                        <td class="xs mono">${r.script_version_id ? `v${Number(r.script_version_number || 0)} (ID ${Number(r.script_version_id)})` : 'Unknown'}</td>
                        <td>${statusBadge(r.status)}<div class="xs muted">${fmtDuration(r.duration_ms)}</div></td>
                        <td class="xs">
                          ${r.expected_summary ? `<div><strong>Expected:</strong> ${esc(r.expected_summary)}</div>` : ''}
                          <div><strong>Actual:</strong> ${esc(r.actual_summary || r.status)}</div>
                          ${r.failure_analysis ? `<div style="color:var(--warning-fg);margin-top:2px">${esc(r.failure_analysis.category)}: ${esc(r.failure_analysis.summary || '')}</div>` : ''}
                        </td>
                        <td class="xs row-gap">
                          ${r.screenshot_url ? `<a href="${esc(r.screenshot_url)}">Screenshot</a>` : ''}
                          ${r.trace_url ? `<a href="${esc(r.trace_url)}">Trace</a>` : ''}
                          ${!r.screenshot_url && !r.trace_url ? '<span class="muted">—</span>' : ''}
                        </td>
                      </tr>`).join('')}
                  </tbody>
                </table>
              </div>` : '<div class="xs muted">Execution is in progress or no individual results persisted yet.</div>'}
          </div>
        </div>`;
    },

    onStorySearch(val) {
      this.storySearch = val;
      TB.renderActiveModule();
    },

    selectStory(id) {
      state.selectedStoryId = Number(id);
      state.workspaceSelectedCaseIds.clear();
      state.workspaceActiveRunId = null;
      this.compareResult = null;
      navigate('workspace', Number(id));
    },

    setTab(tab) {
      state.workspaceTab = tab;
      if (state.selectedStoryId) {
        navigate('workspace', Number(state.selectedStoryId), tab);
      } else {
        TB.renderActiveModule();
      }
    },

    executeStoryFromSummary(storyId) {
      state.workspaceTab = 'cases';
      TB.renderActiveModule();
      const detail = state.storyDetailsCache[storyId];
      const eligibleIds = (detail?.test_cases || []).filter((c) => c.executable).map((c) => c.id);
      const selectedOnly = eligibleIds.some((id) => state.workspaceSelectedCaseIds.has(id));
      return this.executeStory(storyId, selectedOnly);
    },

    toggleCase(caseId, checked) {
      if (checked) state.workspaceSelectedCaseIds.add(Number(caseId));
      else state.workspaceSelectedCaseIds.delete(Number(caseId));
      TB.renderActiveModule();
    },

    selectAllEligible(storyId) {
      const detail = state.storyDetailsCache[storyId];
      if (!detail) return;
      (detail.test_cases || []).filter((c) => c.executable).forEach((c) => state.workspaceSelectedCaseIds.add(Number(c.id)));
      TB.renderActiveModule();
    },

    deselectAll() {
      state.workspaceSelectedCaseIds.clear();
      TB.renderActiveModule();
    },

    async viewInlineRun(runId) {
      await this.loadActiveRunDetails(runId);
      state.workspaceTab = 'cases';
      TB.renderActiveModule();
    },

    async executeStory(storyId, selectedOnly) {
      const detail = state.storyDetailsCache[storyId];
      const eligibleIds = (detail?.test_cases || []).filter((c) => c.executable).map((c) => c.id);
      const chosenIds = selectedOnly ? eligibleIds.filter((id) => state.workspaceSelectedCaseIds.has(id)) : null;
      if (selectedOnly && (!chosenIds || !chosenIds.length)) {
        showToast('Select at least one eligible approved test case first.', true);
        return;
      }
      const countText = selectedOnly ? `${chosenIds.length} selected approved test case(s)` : `all ${eligibleIds.length} approved test case(s)`;
      const auth = await confirmOperator({
        title: `Execute Story #${storyId}`,
        summary: `Queue execution for ${countText} against ${state.status?.test_base_url || 'configured target'} (${state.status?.test_environment || 'local-demo'}). This does not alter Azure DevOps board state or approvals.`,
        confirmLabel: 'Confirm execution of authorized scripts against configured non-production target.',
        operatorLabel: 'Authorized Script Operator ID',
        tokenLabel: 'Script Operator Token',
      });
      if (!auth) return;
      try {
        const body = { operator_id: auth.operator_id, confirm: true };
        if (selectedOnly) body.test_case_ids = chosenIds;
        const res = await api(`/api/dashboard/stories/${storyId}/execute`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify(body),
        }, `exec-story-${storyId}`);
        state.workspaceActiveRunId = res.execution_run_id;
        showToast(`Execution Run #${res.execution_run_id} queued (${res.selected_script_ids.length} scripts).`);
        await refreshAll(false);
        await this.ensureStoryLoaded(storyId, true);
      } catch (err) {
        showToast(`Execution could not be queued: ${err.message}`, true);
      }
    },

    async rerunStoryRun(runId, mode) {
      const auth = await confirmOperator({
        title: `Rerun Execution #${runId} (${mode})`,
        summary: `Queue a ${mode} rerun from Run #${runId} using currently authorized script versions.`,
        operatorLabel: 'Authorized Script Operator ID',
        tokenLabel: 'Script Operator Token',
      });
      if (!auth) return;
      try {
        const res = await api(`/api/dashboard/executions/${runId}/rerun`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, confirm: true, mode }),
        }, `rerun-${runId}-${mode}`);
        state.workspaceActiveRunId = res.execution_run_id;
        showToast(`Rerun queued as Run #${res.execution_run_id}.`);
        await refreshAll(false);
        if (state.selectedStoryId) await this.ensureStoryLoaded(state.selectedStoryId, true);
      } catch (err) {
        showToast(`Rerun failed: ${err.message}`, true);
      }
    },

    async compareRuns() {
      const left = Number(document.getElementById('ws-cmp-left')?.value);
      const right = Number(document.getElementById('ws-cmp-right')?.value);
      if (!left || !right) return;
      try {
        this.compareResult = await api(`/api/dashboard/executions/${left}/compare/${right}`);
        TB.renderActiveModule();
      } catch (err) {
        showToast(`Comparison failed: ${err.message}`, true);
      }
    },
  });

  // =========================================================================
  // MODULE 6: EXECUTION CENTER
  // =========================================================================
  registerModule('executions', {
    compareData: null,

    async loadExecution(runId, force = false) {
      if (!runId) return;
      if (!force && state.executionDetailsCache[runId]) return;
      try {
        const det = await api(`/api/dashboard/executions/${Number(runId)}`);
        state.executionDetailsCache[runId] = det;
        if (state.route === 'executions') TB.renderActiveModule();
      } catch (err) {
        showToast(`Failed to load Execution #${runId}: ${err.message}`, true);
      }
    },

    render(root) {
      const f = state.filters;
      const filtered = (state.executions || []).filter((r) => {
        if (f.execType && r.execution_type !== f.execType) return false;
        if (f.execStatus && r.status !== f.execStatus) return false;
        const q = (f.execSearch || '').trim().toLowerCase();
        if (!q) return true;
        return [r.id, r.story_id, r.execution_type, r.status, r.run_key].some((v) => String(v ?? '').toLowerCase().includes(q));
      });
      const activeId = state.selectedExecutionId || filtered[0]?.id || null;
      if (activeId && !state.executionDetailsCache[activeId]) {
        this.loadExecution(activeId);
      }
      const det = activeId ? state.executionDetailsCache[activeId] : null;
      const latestReg = (state.executions || []).find((r) => r.execution_type === 'REGRESSION');

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Execution Center (${filtered.length} runs)</h2>
                <p class="card-subtitle">All persisted STORY, REGRESSION, MANUAL, and RERUN executions with exact version linkage and preserved artifacts</p>
              </div>
              <div class="toolbar">
                <input id="exec-search" class="input" type="search" placeholder="Search run ID or story…" value="${esc(f.execSearch)}" oninput="TB.modules.executions.onFilter()">
                <select id="exec-type" class="select" onchange="TB.modules.executions.onFilter()">
                  <option value="">All types</option>
                  <option value="STORY" ${f.execType === 'STORY' ? 'selected' : ''}>STORY</option>
                  <option value="REGRESSION" ${f.execType === 'REGRESSION' ? 'selected' : ''}>REGRESSION</option>
                  <option value="MANUAL" ${f.execType === 'MANUAL' ? 'selected' : ''}>MANUAL</option>
                  <option value="RERUN" ${f.execType === 'RERUN' ? 'selected' : ''}>RERUN</option>
                </select>
                <select id="exec-status" class="select" onchange="TB.modules.executions.onFilter()">
                  <option value="">All statuses</option>
                  <option value="Passed" ${f.execStatus === 'Passed' ? 'selected' : ''}>Passed</option>
                  <option value="Failed" ${f.execStatus === 'Failed' ? 'selected' : ''}>Failed</option>
                  <option value="Queued" ${f.execStatus === 'Queued' ? 'selected' : ''}>Queued</option>
                  <option value="Running" ${f.execStatus === 'Running' ? 'selected' : ''}>Running</option>
                  <option value="Blocked" ${f.execStatus === 'Blocked' ? 'selected' : ''}>Blocked</option>
                  <option value="Infrastructure Error" ${f.execStatus === 'Infrastructure Error' ? 'selected' : ''}>Infrastructure Error</option>
                </select>
                ${latestReg ? `<button type="button" class="btn btn-primary" onclick="TB.modules.executions.rerun(${Number(latestReg.id)}, 'all')">${icon('play', 13)} Run Full Regression</button>` : ''}
              </div>
            </div>
          </div>

          <div class="split-layout">
            <div class="card" style="max-height:75vh;overflow:auto">
              <div class="list-stack">
                ${filtered.length ? filtered.map((r) => {
                  const sel = Number(activeId) === Number(r.id);
                  const rate = (r.passed_tests + r.failed_tests) ? `${Math.round((r.passed_tests / (r.passed_tests + r.failed_tests)) * 100)}%` : 'N/A';
                  return `
                    <button type="button" class="list-item ${sel ? 'active' : ''}" onclick="TB.modules.executions.select(${Number(r.id)})">
                      <div class="row-between">
                        <span class="mono xs" style="color:var(--accent);font-weight:700">Run #${Number(r.id)} · ${esc(r.execution_type)}</span>
                        ${statusBadge(r.status)}
                      </div>
                      <div class="small" style="font-weight:600;margin-top:3px">Story ${r.story_id ? `#${Number(r.story_id)}` : 'Scope'} · ${Number(r.total_tests || 0) === 0 ? '0 tests executed (setup/blocked)' : `${r.passed_tests || 0}P / ${r.failed_tests || 0}F (${rate})`}</div>
                      <div class="xs muted" style="margin-top:3px">${fmtDuration(r.duration_ms)} · ${fmtDate(r.created_at)}</div>
                    </button>`;
                }).join('') : '<div class="empty-state">No executions match filters.</div>'}
              </div>
            </div>

            <div class="card">
              ${det ? this.renderDetail(det) : '<div class="card-body empty-state">Select an execution run to inspect details.</div>'}
            </div>
          </div>
        </div>`;
    },

    renderDetail(det) {
      const run = det.run || {};
      const sum = det.summary || {};
      const results = det.results || [];
      const proposals = det.defect_proposals || [];
      const logs = run.logs || [];

      return `
        <div class="card-header">
          <div>
            <div class="row-gap">
              <h3 class="card-title">Run #${Number(run.id)} · ${esc(run.execution_type)} · ${run.story_id ? `Story #${Number(run.story_id)}` : 'All'}</h3>
              ${statusBadge(run.status)}
            </div>
            <p class="card-subtitle">
              Started: ${fmtDate(run.started_at)} · Ended: ${fmtDate(run.ended_at)} · Duration: ${fmtDuration(run.duration_ms)} ·
              Env: ${esc(run.environment || 'N/A')} (${esc(run.browser || 'chromium')})
            </p>
          </div>
          <div class="row-gap">
            ${run.report_url ? `<a class="btn btn-sm" href="${esc(run.report_url)}">JSON Report</a>` : ''}
            ${run.html_report_url ? `<a class="btn btn-sm" href="${esc(run.html_report_url)}">HTML Report</a>` : ''}
          </div>
        </div>
        <div class="card-body stack-md">
          <div class="grid grid-4">
            <div class="card" style="padding:10px 12px"><div class="xs muted">Passed</div><strong style="font-size:18px;color:var(--success-fg)">${run.passed_tests || 0}</strong></div>
            <div class="card" style="padding:10px 12px"><div class="xs muted">Failed</div><strong style="font-size:18px;color:var(--failure-fg)">${run.failed_tests || 0}</strong></div>
            <div class="card" style="padding:10px 12px"><div class="xs muted">Skipped / Blocked</div><strong style="font-size:18px">${run.skipped_tests || 0} / ${run.blocked_tests || 0}</strong></div>
            <div class="card" style="padding:10px 12px"><div class="xs muted">Pass Rate</div><strong style="font-size:18px;color:var(--accent)">${run.pass_rate != null ? `${run.pass_rate}%` : 'N/A'}</strong></div>
          </div>

          <div class="row-gap">
            <button type="button" class="btn btn-sm" onclick="TB.modules.executions.rerun(${Number(run.id)}, 'all')">Rerun All</button>
            <button type="button" class="btn btn-sm" onclick="TB.modules.executions.rerun(${Number(run.id)}, 'failed')">Rerun Failed</button>
            <button type="button" class="btn btn-sm" onclick="TB.modules.executions.rerun(${Number(run.id)}, 'selected')">Rerun Selected Results</button>
            <button type="button" class="btn btn-sm" onclick="TB.modules.executions.comparePrompt(${Number(run.id)})">Compare With Another Run</button>
            ${run.story_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('workspace', ${Number(run.story_id)})">Open Story #${Number(run.story_id)} Workspace</button>` : ''}
          </div>

          ${this.compareData ? `
            <div class="alert alert-info">
              <div class="xs">
                <strong>Run #${Number(this.compareData.baseline_run_id)} vs Run #${Number(this.compareData.comparison_run_id)}:</strong>
                Newly failed: ${this.compareData.newly_failed.length} · Fixed: ${this.compareData.fixed.length} · Persistent failures: ${this.compareData.persistent_failures.length}
                <div class="muted">${esc(this.compareData.note)}</div>
              </div>
            </div>` : ''}

          ${run.error_message ? `<div class="alert alert-danger">${esc(run.error_message)}</div>` : ''}

          <div class="card" style="padding:12px 14px;background:var(--bg-surface-alt)">
            <strong class="small">Execution Explanation &amp; Release Guidance</strong>
            ${sum.available ? `
              <div class="small" style="margin-top:6px">${esc(sum.explanation)}</div>
              ${sum.failure_summary ? `<div class="xs muted" style="margin-top:4px">${esc(sum.failure_summary)}</div>` : ''}
              ${sum.comparison_summary ? `<div class="xs muted" style="margin-top:4px">${esc(sum.comparison_summary)}</div>` : ''}
              <div class="xs" style="margin-top:6px"><strong>Release guidance:</strong> ${esc(sum.release_readiness || 'N/A')} — ${esc(sum.recommendation || '')}</div>
            ` : `<div class="xs muted" style="margin-top:4px">${esc(sum.reason || 'Summary unavailable.')}</div>`}
          </div>

          ${proposals.length ? `
            <div class="alert alert-warning">
              <div class="xs">
                <strong>Defect Proposals (${proposals.length}):</strong>
                ${proposals.map((p) => `#${Number(p.id)} ${esc(p.title)} (${esc(p.status)}${p.bug_id ? `, Bug #${Number(p.bug_id)}` : ''})`).join(' · ')}
              </div>
              <button type="button" class="btn btn-sm" onclick="TB.navigate('defects')">Open Defect Management</button>
            </div>` : ''}

          ${logs.length ? `
            <details class="card" style="padding:10px 12px">
              <summary class="small" style="cursor:pointer;font-weight:600">Lifecycle Logs (${logs.length} events)</summary>
              <ul class="xs" style="margin:8px 0 0;padding-left:18px">
                ${logs.map((l) => `<li><span class="mono muted">${fmtDate(l.timestamp)}</span> · <strong>${esc(l.title || l.event)}</strong>: ${esc(l.message)}</li>`).join('')}
              </ul>
            </details>` : ''}

          <div>
            <h4 class="small" style="margin:0 0 8px">Per-Case Results (${results.length})</h4>
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Sel</th><th>Case / Test</th><th>Version &amp; Hash</th><th>Status</th><th>Expected / Actual</th><th>Artifacts</th></tr></thead>
                <tbody>
                  ${results.length ? results.map((r) => `
                    <tr>
                      <td><input type="checkbox" data-exec-res-select value="${Number(r.id)}"></td>
                      <td class="xs">
                        <strong>${r.ado_test_case_id ? `Case #${Number(r.ado_test_case_id)} · ` : ''}${esc(r.title || 'Untitled')}</strong>
                        ${r.failure_analysis ? `<div style="color:var(--warning-fg);margin-top:3px"><strong>${esc(r.failure_analysis.category)}:</strong> ${esc(r.failure_analysis.summary)}</div>` : ''}
                      </td>
                      <td class="xs mono">
                        ${r.script_version_id ? `Script #${Number(r.script_id || 0)} · v${Number(r.script_version_number || 0)} (ID ${Number(r.script_version_id)})` : 'Version unknown'}
                        ${r.script_version_hash ? `<div class="muted">${esc(r.script_version_hash.slice(0, 12))}</div>` : ''}
                      </td>
                      <td>${statusBadge(r.status)}<div class="xs muted">${fmtDuration(r.duration_ms)}</div></td>
                      <td class="xs">
                        ${r.expected_summary ? `<div><strong>Exp:</strong> ${esc(r.expected_summary)}</div>` : ''}
                        <div><strong>Act:</strong> ${esc(r.actual_summary || r.status)}</div>
                        ${r.stack_trace ? `<details style="margin-top:4px"><summary style="cursor:pointer;color:var(--failure-fg)">Stack trace</summary><pre class="pre-box">${esc(r.stack_trace)}</pre></details>` : ''}
                      </td>
                      <td class="xs row-gap">
                        ${r.screenshot_url ? `<a href="${esc(r.screenshot_url)}">Screenshot</a>` : ''}
                        ${r.trace_url ? `<a href="${esc(r.trace_url)}">Trace</a>` : ''}
                        ${!r.screenshot_url && !r.trace_url ? '<span class="muted">—</span>' : ''}
                      </td>
                    </tr>`).join('') : '<tr><td colspan="6" class="empty-state">No individual test results recorded.</td></tr>'}
                </tbody>
              </table>
            </div>
          </div>
        </div>`;
    },

    onFilter() {
      state.filters.execSearch = document.getElementById('exec-search')?.value || '';
      state.filters.execType = document.getElementById('exec-type')?.value || '';
      state.filters.execStatus = document.getElementById('exec-status')?.value || '';
      TB.renderActiveModule();
    },

    select(id) {
      this.compareData = null;
      state.selectedExecutionId = Number(id);
      navigate('executions', Number(id));
    },

    async rerun(runId, mode) {
      let resultIds = null;
      if (mode === 'selected') {
        resultIds = [...document.querySelectorAll('[data-exec-res-select]:checked')].map((x) => Number(x.value));
        if (!resultIds.length) { showToast('Select at least one recorded test result row first.', true); return; }
      }
      const auth = await confirmOperator({
        title: `Queue ${mode.toUpperCase()} Rerun from Run #${runId}`,
        summary: `Executes currently authorized script versions via TestBeyond's Playwright worker against ${state.status?.test_base_url || 'configured target'}.`,
        operatorLabel: 'Authorized Script Operator ID',
        tokenLabel: 'Script Operator Token',
      });
      if (!auth) return;
      try {
        const body = { operator_id: auth.operator_id, confirm: true, mode };
        if (resultIds) body.result_ids = resultIds;
        const res = await api(`/api/dashboard/executions/${runId}/rerun`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify(body),
        }, `exec-rerun-${runId}-${mode}`);
        state.selectedExecutionId = res.execution_run_id;
        showToast(`Queued as Run #${res.execution_run_id}.`);
        await refreshAll(false);
        navigate('executions', res.execution_run_id);
      } catch (err) {
        showToast(`Unable to queue rerun: ${err.message}`, true);
      }
    },

    async comparePrompt(runId) {
      const other = prompt('Enter baseline/other Execution Run ID to compare against:');
      if (!other || !/^\d+$/.test(other.trim())) return;
      try {
        this.compareData = await api(`/api/dashboard/executions/${runId}/compare/${Number(other.trim())}`);
        TB.renderActiveModule();
      } catch (err) {
        showToast(`Comparison unavailable: ${err.message}`, true);
      }
    },
  });

  // =========================================================================
  // MODULE 7: DEFECT MANAGEMENT
  // =========================================================================
  registerModule('defects', {
    historyCache: {},

    async loadHistory(mappingId) {
      try {
        this.historyCache[mappingId] = await api(`/api/dashboard/defects/${Number(mappingId)}/history`);
        if (state.route === 'defects') TB.renderActiveModule();
      } catch (_) {}
    },

    render(root) {
      const defects = state.defects || [];
      const failures = state.failures || [];
      const pending = defects.filter((d) => ['PENDING_APPROVAL', 'DEFERRED', 'APPROVED_CREATING', 'CREATE_SENT'].includes(d.status));
      const published = defects.filter((d) => d.bug_id);
      const analyses = failures.filter((f) => f.failure_analysis);

      const activeDefect = defects.find((d) => Number(d.id) === Number(state.selectedDefectId)) || defects[0] || null;
      if (activeDefect) {
        state.selectedDefectId = activeDefect.id;
        if (!this.historyCache[activeDefect.id]) this.loadHistory(activeDefect.id);
      }

      const tab = state.defectTab || 'proposals';

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Defect Management &amp; Failure Investigation</h2>
                <p class="card-subtitle">Human approval is mandatory before creating any Azure DevOps Bug work item in all automation policy modes.</p>
              </div>
              <div class="row-gap">
                <span class="badge badge-warning">${pending.length} Pending Proposals</span>
                <span class="badge badge-indigo">${published.length} Published ADO Bugs</span>
                <span class="badge">${failures.length} Historical Failures</span>
              </div>
            </div>
            <div class="tabs">
              <button type="button" class="tab-btn ${tab === 'proposals' ? 'active' : ''}" onclick="TB.modules.defects.setTab('proposals')">Pending Proposals (${pending.length})</button>
              <button type="button" class="tab-btn ${tab === 'published' ? 'active' : ''}" onclick="TB.modules.defects.setTab('published')">Published ADO Defects (${published.length})</button>
              <button type="button" class="tab-btn ${tab === 'failures' ? 'active' : ''}" onclick="TB.modules.defects.setTab('failures')">Detected Failures (${failures.length})</button>
              <button type="button" class="tab-btn ${tab === 'analyses' ? 'active' : ''}" onclick="TB.modules.defects.setTab('analyses')">Failure Analyses (${analyses.length})</button>
            </div>
          </div>

          ${(tab === 'proposals' || tab === 'published') ? this.renderDefectSplit(tab === 'proposals' ? pending : published, activeDefect) : ''}
          ${tab === 'failures' ? this.renderFailuresTable(failures) : ''}
          ${tab === 'analyses' ? this.renderAnalysesList(analyses) : ''}
        </div>`;
    },

    renderDefectSplit(list, activeDefect) {
      const selected = list.find((d) => activeDefect && d.id === activeDefect.id) || list[0] || null;
      if (selected && !this.historyCache[selected.id]) this.loadHistory(selected.id);
      const history = selected ? (this.historyCache[selected.id] || []) : [];

      return `
        <div class="split-layout">
          <div class="card" style="max-height:74vh;overflow:auto">
            <div class="list-stack">
              ${list.length ? list.map((d) => {
                const isSel = selected && selected.id === d.id;
                return `
                  <button type="button" class="list-item ${isSel ? 'active' : ''}" onclick="TB.modules.defects.select(${Number(d.id)})">
                    <div class="row-between">
                      <span class="mono xs" style="color:var(--accent);font-weight:700">${d.bug_id ? `ADO Bug #${Number(d.bug_id)}` : `Proposal #${Number(d.id)}`}</span>
                      ${statusBadge(d.status)}
                    </div>
                    <div class="small" style="font-weight:600;margin-top:3px">${esc(d.defect_title || d.title || 'Untitled')}</div>
                    <div class="xs muted" style="margin-top:3px">Story #${Number(d.story_id || 0)} · Run #${Number(d.execution_run_id || 0)} · Sev ${esc(d.severity_ado || d.severity || 'N/A')}</div>
                  </button>`;
              }).join('') : '<div class="empty-state">No records in this view.</div>'}
            </div>
          </div>

          <div class="card">
            ${selected ? this.renderDefectDetail(selected, history) : '<div class="card-body empty-state">Select a defect item to inspect full evidence.</div>'}
          </div>
        </div>`;
    },

    renderDefectDetail(d, history) {
      const sys = d.system_info || {};
      const sameRunDupes = (state.defects || []).filter((x) => x.id !== d.id && x.story_id === d.story_id);
      return `
        <div class="card-header">
          <div>
            <div class="row-gap">
              <h3 class="card-title">${esc(d.defect_title || d.title || 'Defect Proposal')}</h3>
              ${statusBadge(d.status)}
              ${d.bug_id ? `<span class="badge badge-indigo">ADO Bug #${Number(d.bug_id)}</span>` : ''}
            </div>
            <p class="card-subtitle">Proposal #${Number(d.id)} (v${Number(d.proposal_version)}) · Story #${Number(d.story_id || 0)} · ${d.ado_test_case_id ? `ADO Case #${Number(d.ado_test_case_id)}` : `Case #${Number(d.test_case_id || 0)}`} · Run #${Number(d.execution_run_id || 0)} · Script Version ${Number(d.script_version_id || 0)}</p>
          </div>
          <div class="row-gap">
            ${d.url ? `<a class="btn btn-sm" href="${esc(d.url)}" target="_blank" rel="noopener noreferrer">${icon('external-link', 13)} Open ADO Bug #${Number(d.bug_id)}</a>` : ''}
            ${d.execution_run_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(d.execution_run_id)})">Run #${Number(d.execution_run_id)}</button>` : ''}
          </div>
        </div>
        <div class="card-body stack-md">
          <div class="row-gap xs">
            <span class="badge">${esc(d.category || 'Unclassified')}</span>
            <span class="badge">Severity: ${esc(d.severity_ado || d.severity || 'N/A')}</span>
            <span class="badge">Priority: P${esc(d.priority || '2')}</span>
            <span class="badge ${d.publish_ready ? 'badge-success' : 'badge-danger'}">${d.publish_ready ? 'ADO Payload Validated' : 'Validation Gaps'}</span>
          </div>

          ${sameRunDupes.length ? `
            <div class="alert alert-info">
              <div class="xs"><strong>Duplicate Assessment:</strong> ${sameRunDupes.length} other defect record(s) exist for Story #${Number(d.story_id)}: ${sameRunDupes.map((x) => `${x.bug_id ? `ADO Bug #${Number(x.bug_id)}` : `Proposal #${Number(x.id)}`} (${esc(x.status)})`).join(', ')}.</div>
            </div>` : ''}

          <div class="grid grid-2">
            <div><strong class="small">Expected Result</strong><pre class="pre-box">${esc(d.expected || 'Not captured')}</pre></div>
            <div><strong class="small">Actual Result</strong><pre class="pre-box">${esc(d.actual || 'Not captured')}</pre></div>
          </div>

          <div><strong class="small">Reproduction Steps</strong><pre class="pre-box">${esc(d.reproduction_steps || 'Not recorded')}</pre></div>
          <div><strong class="small">Business Impact</strong><div class="small muted">${esc(d.business_impact || 'Not assessed')}</div></div>

          <div class="card" style="padding:10px 12px;background:var(--bg-surface-alt)">
            <strong class="small">Root Cause Hypothesis (Deterministic Failure Analysis — Hypothesis Only)</strong>
            <div class="small" style="margin-top:4px">${esc(d.probable_cause || d.analysis || 'No automated root-cause hypothesis recorded.')}</div>
          </div>

          <div>
            <strong class="small">System Information</strong>
            <div class="xs muted" style="margin-top:4px">Application: ${esc(sys.application || 'N/A')} · Env: ${esc(sys.environment || 'N/A')} · Browser: ${esc(sys.browser || 'N/A')} · Script: ${esc(sys.script_version || 'N/A')} · Executed: ${esc(sys.executed_at || 'N/A')}</div>
          </div>

          <div class="row-gap xs">
            <strong>Attachments:</strong>
            ${(d.attachments_preview || []).map((a) => `<span class="badge">${esc(a.kind)}: ${esc(a.file_name)}</span>`).join(' ') || '<span class="muted">None</span>'}
            ${d.screenshot_url ? `<a href="${esc(d.screenshot_url)}">Download Screenshot</a>` : ''}
            ${d.trace_url ? `<a href="${esc(d.trace_url)}">Download Trace</a>` : ''}
          </div>

          ${d.ado_preview ? `
            <details class="card" style="padding:10px 12px">
              <summary class="small" style="cursor:pointer;font-weight:600">Preview Azure DevOps Bug Payload</summary>
              <div class="stack-sm xs" style="margin-top:8px">
                <div><strong>Title:</strong> ${esc(d.ado_preview.title)}</div>
                <div><strong>Linked Work Items:</strong> ${(d.ado_preview.linked_work_items || []).map((w) => `#${Number(w)}`).join(', ') || 'None'}</div>
                <div><strong>ReproSteps (sanitized text preview):</strong><pre class="pre-box">${esc(d.ado_preview.repro_steps_html || '')}</pre></div>
              </div>
            </details>` : ''}

          ${['PENDING_APPROVAL', 'DEFERRED'].includes(d.status) ? `
            <div class="row-gap">
              <button type="button" class="btn btn-sm" onclick="TB.modules.defects.editProposal(${Number(d.id)}, ${Number(d.proposal_version)})">Edit Proposal</button>
              <button type="button" class="btn btn-sm btn-primary" onclick="TB.modules.defects.review(${Number(d.id)}, ${Number(d.proposal_version)}, 'approve')">Approve &amp; Publish ADO Bug</button>
              <button type="button" class="btn btn-sm" onclick="TB.modules.defects.review(${Number(d.id)}, ${Number(d.proposal_version)}, 'defer')">Defer</button>
              <button type="button" class="btn btn-sm btn-danger" onclick="TB.modules.defects.review(${Number(d.id)}, ${Number(d.proposal_version)}, 'reject')">Reject</button>
            </div>` : ''}

          ${['APPROVED_CREATING', 'CREATE_SENT'].includes(d.status) ? `
            <div class="alert alert-warning">
              <span class="xs">Azure DevOps bug creation outcome is uncertain and requires explicit reconciliation before any retry.</span>
              <div class="row-gap">
                <button type="button" class="btn btn-sm" onclick="TB.modules.defects.reconcile(${Number(d.id)}, ${Number(d.proposal_version)}, 'NOT_CREATED')">Not Created in ADO</button>
                <button type="button" class="btn btn-sm btn-primary" onclick="TB.modules.defects.reconcile(${Number(d.id)}, ${Number(d.proposal_version)}, 'LINK_EXISTING')">Link Existing ADO Bug</button>
              </div>
            </div>` : ''}

          <div>
            <strong class="small">Audit History (${history.length})</strong>
            <div class="stack-sm" style="margin-top:6px">
              ${history.length ? history.map((h) => `<div class="xs muted" style="border-bottom:1px solid var(--border-subtle);padding-bottom:4px"><strong>${esc(h.action)}</strong> (v${Number(h.proposal_version)}) by <strong>${esc(h.actor)}</strong> · ${fmtDate(h.created_at)} — ${esc(h.reason || '')}</div>`).join('') : '<div class="xs muted">No audit actions recorded.</div>'}
            </div>
          </div>
        </div>`;
    },

    renderFailuresTable(failures) {
      return `
        <div class="card">
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Run / Case</th><th>Story</th><th>Status</th><th>Category</th><th>Expected vs Actual</th><th>Linked Proposal</th></tr></thead>
              <tbody>
                ${failures.length ? failures.map((f) => `
                  <tr>
                    <td class="xs">
                      <button type="button" class="btn btn-sm" style="padding:2px 6px" onclick="TB.navigate('executions', ${Number(f.execution_run_id)})">Run #${Number(f.execution_run_id)}</button>
                      <div style="margin-top:3px"><strong>${f.ado_test_case_id ? `Case #${Number(f.ado_test_case_id)} · ` : ''}${esc(f.test_title || '')}</strong></div>
                    </td>
                    <td class="xs">Story #${Number(f.story_id || 0)}</td>
                    <td>${statusBadge(f.status)}</td>
                    <td class="xs">${f.failure_analysis ? `<span class="badge">${esc(f.failure_analysis.category)}</span>` : '<span class="muted">Unclassified</span>'}</td>
                    <td class="xs">
                      ${f.expected_result ? `<div><strong>Exp:</strong> ${esc(f.expected_result)}</div>` : ''}
                      <div><strong>Act:</strong> ${esc(f.actual_result || f.status)}</div>
                    </td>
                    <td class="xs">
                      ${f.proposal ? `<button type="button" class="btn btn-sm" onclick="TB.modules.defects.openProposal(${Number(f.proposal.id)})">${f.proposal.ado_bug_id ? `ADO Bug #${Number(f.proposal.ado_bug_id)}` : `Proposal #${Number(f.proposal.id)}`} (${esc(f.proposal.status)})</button>` : '<span class="muted">None</span>'}
                    </td>
                  </tr>`).join('') : '<tr><td colspan="6" class="empty-state">No historical failed results recorded.</td></tr>'}
              </tbody>
            </table>
          </div>
        </div>`;
    },

    renderAnalysesList(analyses) {
      return `
        <div class="stack-sm">
          ${analyses.length ? analyses.map((f) => `
            <div class="card" style="padding:14px 16px">
              <div class="row-between">
                <strong>Run #${Number(f.execution_run_id)} · ${f.ado_test_case_id ? `Case #${Number(f.ado_test_case_id)} · ` : ''}${esc(f.test_title || '')}</strong>
                <div class="row-gap">
                  <span class="badge badge-warning">${esc(f.failure_analysis.category)}</span>
                  ${f.failure_analysis.bug_recommended ? '<span class="badge badge-danger">Bug Recommended</span>' : '<span class="badge">No Bug Recommended</span>'}
                </div>
              </div>
              <div class="small" style="margin-top:6px">${esc(f.failure_analysis.summary)}</div>
              <div class="xs muted" style="margin-top:4px"><strong>Root Cause Hypothesis:</strong> ${esc(f.failure_analysis.probable_root_cause || 'N/A')} · <strong>Recommended Action:</strong> ${esc(f.failure_analysis.recommended_action || 'Review')}</div>
            </div>`).join('') : '<div class="card"><div class="card-body empty-state">No failure analyses recorded.</div></div>'}
        </div>`;
    },

    setTab(t) { state.defectTab = t; TB.renderActiveModule(); },
    select(id) { state.selectedDefectId = Number(id); this.loadHistory(id); TB.renderActiveModule(); },
    openProposal(id) { state.defectTab = 'proposals'; state.selectedDefectId = Number(id); this.loadHistory(id); TB.renderActiveModule(); },

    async review(id, version, action) {
      const auth = await confirmOperator({
        title: action === 'approve' ? `Approve & Publish Proposal #${id} to Azure DevOps` : `${action.toUpperCase()} Defect Proposal #${id}`,
        summary: action === 'approve' ? 'This requires explicit human defect authorization and creates a live Azure DevOps Bug work item.' : `Record human ${action} decision on Proposal #${id}.`,
        requireReason: true,
        operatorLabel: 'Authorized Defect Reviewer ID',
        tokenLabel: 'Defect Reviewer Token',
      });
      if (!auth) return;
      try {
        const body = action === 'approve'
          ? { operator_id: auth.operator_id, confirm: true, approval_reason: auth.reason, proposal_version: version }
          : { operator_id: auth.operator_id, action: action.toUpperCase(), reason: auth.reason, proposal_version: version };
        const res = await api(`/api/dashboard/defects/${id}/${action === 'approve' ? 'approve' : 'review'}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Defect-Approver-Token': auth.token },
          body: JSON.stringify(body),
        }, `def-${id}-${action}`);
        delete this.historyCache[id];
        await refreshAll(false);
        showToast(`Defect Proposal #${id} updated: ${res.status}${res.bug_id ? ` (ADO Bug #${res.bug_id})` : ''}`);
      } catch (err) {
        showToast(`Defect action failed: ${err.message}`, true);
      }
    },

    async editProposal(id, version) {
      const d = (state.defects || []).find((x) => x.id === id);
      if (!d) return;
      const title = prompt('Proposal title:', d.title || ''); if (title === null) return;
      const repro = prompt('Reproduction steps:', d.reproduction_steps || ''); if (repro === null) return;
      const impact = prompt('Business impact:', d.business_impact || ''); if (impact === null) return;
      const expected = prompt('Expected behavior:', d.expected || ''); if (expected === null) return;
      const actual = prompt('Actual behavior:', d.actual || ''); if (actual === null) return;
      const auth = await confirmOperator({
        title: `Save Proposal #${id} Edit`,
        summary: 'Creates a new proposal version; explicit human approval remains required before publishing.',
        requireReason: true,
        operatorLabel: 'Authorized Defect Reviewer ID',
        tokenLabel: 'Defect Reviewer Token',
      });
      if (!auth) return;
      try {
        const res = await api(`/api/dashboard/defects/${id}/edit`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Defect-Approver-Token': auth.token },
          body: JSON.stringify({
            operator_id: auth.operator_id, confirm: true, reason: auth.reason, proposal_version: version,
            fields: { title, reproduction_steps: repro, business_impact: impact, expected_text: expected, actual_text: actual },
          }),
        }, `def-edit-${id}`);
        delete this.historyCache[id];
        await refreshAll(false);
        showToast(`Proposal #${id} saved as version ${res.proposal_version}.`);
      } catch (err) {
        showToast(`Unable to edit proposal: ${err.message}`, true);
      }
    },

    async reconcile(id, version, outcome) {
      let bugId = null, bugUrl = '';
      if (outcome === 'LINK_EXISTING') {
        const raw = prompt('Existing Azure DevOps Bug ID:');
        if (!raw || !/^\d+$/.test(raw.trim())) return;
        bugId = Number(raw.trim());
        bugUrl = prompt('Existing Azure DevOps Bug URL (optional https://...):', '') || '';
      }
      const auth = await confirmOperator({
        title: `Reconcile Proposal #${id} (${outcome})`,
        summary: 'Reconciles uncertain Azure DevOps creation outcome against verified ADO state.',
        requireReason: true,
        operatorLabel: 'Authorized Defect Reviewer ID',
        tokenLabel: 'Defect Reviewer Token',
      });
      if (!auth) return;
      try {
        const body = outcome === 'LINK_EXISTING'
          ? { operator_id: auth.operator_id, confirm: true, proposal_version: version, outcome, reason: auth.reason, ado_bug_id: bugId, ado_bug_url: bugUrl }
          : { operator_id: auth.operator_id, confirm: true, proposal_version: version, outcome, reason: auth.reason };
        const res = await api(`/api/dashboard/defects/${id}/reconcile`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Defect-Approver-Token': auth.token },
          body: JSON.stringify(body),
        }, `def-rec-${id}`);
        delete this.historyCache[id];
        await refreshAll(false);
        showToast(`Proposal reconciled: ${res.status}`);
      } catch (err) {
        showToast(`Reconciliation failed: ${err.message}`, true);
      }
    },
  });

  // =========================================================================
  // MODULE 8: APPROVAL CENTER
  // =========================================================================
  registerModule('approvals', {
    scriptFilter: 'all',

    render(root) {
      const reviews = state.scriptReviews || [];
      const scoped = reviews.filter(isScriptInScope);
      const outOfScope = reviews.filter((s) => !isScriptInScope(s));
      const pendingHuman = scoped.filter((s) => s.authorization_status === 'MANUAL_REVIEW');
      const policyAuth = scoped.filter((s) => s.authorization_status === 'APPROVED' && s.authorization_source === 'POLICY');
      const humanAuth = scoped.filter((s) => s.authorization_status === 'APPROVED' && s.authorization_source === 'HUMAN');
      const blocked = scoped.filter((s) => s.authorization_status === 'BLOCKED');

      const pendingDefects = (state.defects || []).filter((d) => ['PENDING_APPROVAL', 'DEFERRED'].includes(d.status));
      const tab = state.approvalTab || 'scripts';

      let shownScripts = scoped;
      if (this.scriptFilter === 'pending') shownScripts = pendingHuman;
      else if (this.scriptFilter === 'policy') shownScripts = policyAuth;
      else if (this.scriptFilter === 'human') shownScripts = humanAuth;
      else if (this.scriptFilter === 'blocked') shownScripts = blocked;
      else if (this.scriptFilter === 'out_of_scope') shownScripts = outOfScope;

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Approval Center — Governance &amp; Authorization</h2>
                <p class="card-subtitle">Active Policy: <strong>${esc(state.policy?.mode || 'MANUAL')}</strong> · Current execution scope counters exclude historical/out-of-scope records.</p>
              </div>
              <div class="row-gap">
                <span class="badge badge-warning">${pendingHuman.length} Pending (Scope)</span>
                <span class="badge badge-indigo">${policyAuth.length} Policy Approved</span>
                <span class="badge badge-success">${humanAuth.length} Human Approved</span>
                <span class="badge ${blocked.length ? 'badge-danger' : ''}">${blocked.length} Blocked (Scope)</span>
                ${outOfScope.length ? `<span class="badge">${outOfScope.length} Out-of-Scope / Historical</span>` : ''}
              </div>
            </div>
            <div class="tabs">
              <button type="button" class="tab-btn ${tab === 'scripts' ? 'active' : ''}" onclick="TB.modules.approvals.setTab('scripts')">Script Approvals (${scoped.length} in scope · ${outOfScope.length} historical)</button>
              <button type="button" class="tab-btn ${tab === 'defects' ? 'active' : ''}" onclick="TB.modules.approvals.setTab('defects')">Defect Proposals (${pendingDefects.length} pending)</button>
            </div>
          </div>

          ${tab === 'scripts' ? `
            <div class="card">
              <div class="card-header">
                <div class="row-gap">
                  ${[
                    ['all', `All In-Scope (${scoped.length})`],
                    ['pending', `Pending Human (${pendingHuman.length})`],
                    ['policy', `Policy Authorized (${policyAuth.length})`],
                    ['human', `Human Authorized (${humanAuth.length})`],
                    ['blocked', `Blocked (${blocked.length})`],
                    ['out_of_scope', `Out-of-Scope / Historical (${outOfScope.length})`],
                  ].map(([k, lbl]) => `<button type="button" class="btn btn-sm ${this.scriptFilter === k ? 'btn-primary' : ''}" onclick="TB.modules.approvals.setScriptFilter('${k}')">${lbl}</button>`).join('')}
                </div>
                <div class="row-gap">
                  <button type="button" class="btn btn-sm" onclick="TB.modules.automation.evaluateAll()">Re-evaluate Quality Gates</button>
                  ${pendingHuman.length ? `<button type="button" class="btn btn-sm btn-primary" onclick="TB.modules.approvals.approveBatch()">Approve Selected Pending</button>` : ''}
                </div>
              </div>
              ${this.scriptFilter === 'out_of_scope' ? `
                <div class="card-body" style="padding-bottom:0">
                  <div class="alert alert-info">
                    <span>Showing <strong>${outOfScope.length}</strong> historical/test-harness scripts outside the active execution scope. They are intentionally preserved for audit visibility and excluded from active-scope approval readiness.</span>
                  </div>
                </div>` : ''}
              <div class="table-wrap">
                <table class="data-table">
                  <thead><tr><th>Sel</th><th>Script / Story</th><th>Version &amp; Hash</th><th>Quality Gates</th><th>Authorization</th><th>Actions</th></tr></thead>
                  <tbody>
                    ${shownScripts.length ? shownScripts.map((s) => {
                      const qe = s.quality_evaluation || {};
                      const c = qe.counts || {};
                      const inScope = isScriptInScope(s);
                      const canApprove = inScope && s.authorization_status === 'MANUAL_REVIEW' && s.version_id && s.validation_status === 'VALIDATED';
                      return `
                        <tr>
                          <td>${canApprove ? `<input type="checkbox" data-app-script data-id="${Number(s.id)}" data-version="${Number(s.version_id)}" data-hash="${esc(s.content_hash)}">` : ''}</td>
                          <td class="xs">
                            <strong>Script #${Number(s.id)}</strong> · Story #${Number(s.story_id)} · Case #${Number(s.test_case_id || 0)}
                            ${!inScope ? '<span class="badge" style="margin-left:4px">Out-of-Scope / Historical</span>' : ''}
                            <div class="muted">${esc(s.case_title || '')}</div>
                          </td>
                          <td class="xs mono">v${Number(s.version_number || 0)} (ID ${Number(s.version_id || 0)})<div class="muted">${esc(String(s.content_hash || '').slice(0, 12))}</div></td>
                          <td class="xs">
                            ${statusBadge(qe.outcome || 'UNVERIFIED')}
                            <div class="muted" style="margin-top:2px">${Number(c.passed || 0)}/${Number(c.total || 0)} gates passed</div>
                          </td>
                          <td>
                            ${statusBadge(s.authorization_status)}
                            ${s.authorization_source ? `<span class="badge badge-indigo">${esc(s.authorization_source)}</span>` : ''}
                          </td>
                          <td class="row-gap">
                            <button type="button" class="btn btn-sm" onclick="TB.navigate('automation', ${Number(s.id)})">Inspect</button>
                            ${canApprove ? `<button type="button" class="btn btn-sm btn-primary" onclick="TB.modules.approvals.approveOne(${Number(s.id)}, ${Number(s.version_id)}, '${esc(s.content_hash)}')">Approve</button>` : ''}
                          </td>
                        </tr>`;
                    }).join('') : '<tr><td colspan="6" class="empty-state">No scripts in this approval category.</td></tr>'}
                  </tbody>
                </table>
              </div>
            </div>
          ` : `
            <div class="card">
              <div class="card-body stack-md">
                ${(state.defects || []).length ? (state.defects || []).map((d) => `
                  <div class="card" style="padding:14px 16px">
                    <div class="row-between">
                      <div>
                        <strong>${esc(d.defect_title || d.title || `Proposal #${d.id}`)}</strong>
                        <div class="xs muted">Proposal #${Number(d.id)} (v${Number(d.proposal_version)}) · Story #${Number(d.story_id || 0)} · Run #${Number(d.execution_run_id || 0)}</div>
                      </div>
                      <div class="row-gap">
                        ${statusBadge(d.status)}
                        ${d.bug_id ? `<span class="badge badge-indigo">ADO Bug #${Number(d.bug_id)}</span>` : ''}
                        <button type="button" class="btn btn-sm" onclick="TB.navigate('defects', ${Number(d.id)})">Full Investigation</button>
                      </div>
                    </div>
                  </div>`).join('') : '<div class="empty-state">No defect proposals recorded.</div>'}
              </div>
            </div>
          `}
        </div>`;
    },

    setTab(t) { state.approvalTab = t; TB.renderActiveModule(); },
    setScriptFilter(f) { this.scriptFilter = f; TB.renderActiveModule(); },

    async approveOne(id, versionId, hash) {
      const auth = await confirmOperator({
        title: `Approve Script #${id} (Version ID ${versionId})`,
        summary: 'Authorize this exact validated script snapshot for Playwright execution.',
        operatorLabel: 'Authorized Script Approver ID',
        tokenLabel: 'Script Approver Token',
      });
      if (!auth) return;
      try {
        await api(`/api/dashboard/scripts/${id}/approve`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, confirm: true, version_id: versionId, content_hash: hash }),
        }, `app-one-${id}`);
        await refreshAll(false);
        showToast(`Script #${id} approved.`);
      } catch (err) {
        showToast(`Approval failed: ${err.message}`, true);
      }
    },

    async approveBatch() {
      const items = [...document.querySelectorAll('[data-app-script]:checked')].map((x) => ({
        id: Number(x.dataset.id), version_id: Number(x.dataset.version), content_hash: x.dataset.hash,
      }));
      if (!items.length) { showToast('Select at least one pending validated script first.', true); return; }
      const auth = await confirmOperator({
        title: `Approve ${items.length} Selected Script Version(s)`,
        summary: 'Atomically authorizes the exact selected validated script snapshots.',
        operatorLabel: 'Authorized Script Approver ID',
        tokenLabel: 'Script Approver Token',
      });
      if (!auth) return;
      try {
        const res = await api('/api/dashboard/scripts/approve-reviewed', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, confirm: true, scripts: items }),
        }, 'app-batch');
        await refreshAll(false);
        showToast(`Approved ${res.count} script version(s).`);
      } catch (err) {
        showToast(`Batch approval failed: ${err.message}`, true);
      }
    },
  });
})();
