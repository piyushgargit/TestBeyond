/* TestBeyond Modules 9–11: Reports & Analytics, Notifications, Settings */
(function () {
  const { state, esc, icon, fmtDate, fmtDuration, statusBadge, navigate, api, confirmOperator, showToast, refreshAll, registerModule } = window.TB;

  // =========================================================================
  // MODULE 9: REPORTS & ANALYTICS
  // =========================================================================
  registerModule('analytics', {
    compareResult: null,

    render(root) {
      const s = state.stats || {};
      const regressions = (state.executions || []).filter((r) => r.execution_type === 'REGRESSION');
      const latestReg = regressions[0] || null;
      const stories = state.stories || [];
      const failures = state.failures || [];
      const reviews = state.scriptReviews || [];

      const byCat = {};
      failures.forEach((f) => {
        const cat = f.failure_analysis?.category || 'Unclassified';
        byCat[cat] = (byCat[cat] || 0) + 1;
      });

      const authBreakdown = {
        policy: reviews.filter((r) => r.authorization_status === 'APPROVED' && r.authorization_source === 'POLICY').length,
        human: reviews.filter((r) => r.authorization_status === 'APPROVED' && r.authorization_source === 'HUMAN').length,
        pending: reviews.filter((r) => r.authorization_status === 'MANUAL_REVIEW').length,
        blocked: reviews.filter((r) => r.authorization_status === 'BLOCKED').length,
      };

      const maxRegTot = Math.max(1, ...regressions.map((r) => (r.passed_tests || 0) + (r.failed_tests || 0) + (r.skipped_tests || 0) + (r.blocked_tests || 0)));

      root.innerHTML = `
        <div class="stack-lg">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Reports &amp; Analytics</h2>
                <p class="card-subtitle">Derived strictly from persisted executions, distinct executed test cases, and recorded approvals.</p>
              </div>
              <div class="row-gap">
                ${latestReg ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(latestReg.id)})">Latest Regression (#${Number(latestReg.id)})</button>` : ''}
                ${regressions.length >= 2 ? `<button type="button" class="btn btn-sm btn-primary" onclick="TB.modules.analytics.compareLatest()">Compare Latest Two Regressions</button>` : ''}
              </div>
            </div>
            <div class="card-body grid grid-4">
              <div><div class="xs muted">Cumulative Pass Rate</div><strong style="font-size:20px">${s.pass_percentage != null ? `${s.pass_percentage}%` : 'N/A'}</strong><div class="xs muted">${Number(s.passed_tests || 0)} passed / ${Number(s.failed_tests || 0)} failed</div></div>
              <div><div class="xs muted">Latest Regression Rate</div><strong style="font-size:20px;color:var(--accent)">${latestReg && (latestReg.passed_tests + latestReg.failed_tests) ? `${((latestReg.passed_tests / (latestReg.passed_tests + latestReg.failed_tests)) * 100).toFixed(2)}%` : 'N/A'}</strong><div class="xs muted">${latestReg ? `Run #${Number(latestReg.id)} (${fmtDuration(latestReg.duration_ms)})` : 'No regression'}</div></div>
              <div><div class="xs muted">Total Tracked Runs</div><strong style="font-size:20px">${Number(s.total_execution_runs || 0)}</strong><div class="xs muted">${Number(s.total_regression_runs || 0)} regressions</div></div>
              <div><div class="xs muted">ADO Bugs Created</div><strong style="font-size:20px">${Number(s.total_bugs_created || 0)}</strong><div class="xs muted">${(state.defects || []).filter((d) => ['PENDING_APPROVAL', 'DEFERRED'].includes(d.status)).length} pending proposals</div></div>
            </div>
          </div>

          ${this.compareResult ? `
            <div class="alert alert-info">
              <div class="xs">
                <strong>Compatible Pair Comparison (Run #${Number(this.compareResult.baseline_run_id)} vs Run #${Number(this.compareResult.comparison_run_id)}):</strong>
                Newly failed: ${this.compareResult.newly_failed.length} · Fixed: ${this.compareResult.fixed.length} · Persistent failures: ${this.compareResult.persistent_failures.length}
                <div class="muted" style="margin-top:2px">${esc(this.compareResult.note)}</div>
              </div>
            </div>` : ''}

          <div class="grid grid-2">
            <!-- Regression Pass & Duration History -->
            <section class="card">
              <div class="card-header"><h3 class="card-title">Regression History (Last 12 Runs)</h3></div>
              <div class="card-body stack-sm">
                ${regressions.slice(0, 12).map((r) => {
                  const p = r.passed_tests || 0, fl = r.failed_tests || 0, sk = r.skipped_tests || 0, bl = r.blocked_tests || 0;
                  return `
                    <div class="stack-sm" style="gap:3px">
                      <div class="row-between xs">
                        <button type="button" class="btn btn-sm" style="padding:2px 8px" onclick="TB.navigate('executions', ${Number(r.id)})">Run #${Number(r.id)}</button>
                        <span>${p}P · ${fl}F · ${sk}S · ${bl}B · ${fmtDuration(r.duration_ms)}</span>
                      </div>
                      <div class="bar-track">
                        <div class="bar-seg-pass" style="width:${(p / maxRegTot) * 100}%"></div>
                        <div class="bar-seg-fail" style="width:${(fl / maxRegTot) * 100}%"></div>
                        <div class="bar-seg-warn" style="width:${((sk + bl) / maxRegTot) * 100}%"></div>
                      </div>
                    </div>`;
                }).join('') || '<div class="empty-state">No regression runs recorded.</div>'}
              </div>
            </section>

            <!-- Failure Classifications & Script Authorizations -->
            <section class="card">
              <div class="card-header"><h3 class="card-title">Failure Classifications &amp; Authorizations</h3></div>
              <div class="card-body stack-md">
                <div>
                  <strong class="small">Failure Breakdown (${failures.length} recorded failures)</strong>
                  <div class="stack-sm xs" style="margin-top:6px">
                    ${Object.entries(byCat).length ? Object.entries(byCat).map(([cat, cnt]) => `<div class="row-between"><span>${esc(cat)}</span><strong>${cnt}</strong></div>`).join('') : '<div class="muted">No failure classifications recorded.</div>'}
                  </div>
                </div>
                <div style="border-top:1px solid var(--border-subtle);padding-top:12px">
                  <strong class="small">Script Authorization Distribution (${reviews.length} total)</strong>
                  <div class="grid grid-4" style="margin-top:8px">
                    <div><div class="xs muted">Policy</div><strong>${authBreakdown.policy}</strong></div>
                    <div><div class="xs muted">Human</div><strong>${authBreakdown.human}</strong></div>
                    <div><div class="xs muted">Pending</div><strong>${authBreakdown.pending}</strong></div>
                    <div><div class="xs muted">Blocked</div><strong>${authBreakdown.blocked}</strong></div>
                  </div>
                </div>
              </div>
            </section>
          </div>

          <!-- Story-Level Coverage -->
          <section class="card">
            <div class="card-header"><h3 class="card-title">Story &amp; Module Coverage (Latest Regression Distinct Cases)</h3></div>
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Story</th><th>Cases</th><th>Approved Scripts</th><th>Latest Regression Slice</th><th>Latest Story Run</th></tr></thead>
                <tbody>
                  ${stories.map((st) => {
                    const reg = st.latest_regression_run?.story_counts;
                    const sr = st.latest_story_run;
                    return `
                      <tr>
                        <td class="xs"><button type="button" class="btn btn-sm" style="border:none;background:transparent;padding:0" onclick="TB.navigate('workspace', ${Number(st.work_item_id)})"><strong>#${Number(st.work_item_id)}</strong> ${esc(st.title)}</button></td>
                        <td class="xs">${st.test_cases_count}</td>
                        <td class="xs">${st.approved_scripts_count ?? 0} / ${st.scripts_count}</td>
                        <td class="xs">${reg ? `${reg.passed}/${reg.total} passed (${reg.failed} failed)` : '<span class="muted">N/A</span>'}</td>
                        <td class="xs">${sr ? `${statusBadge(sr.status)} Run #${Number(sr.id)}` : '<span class="muted">N/A</span>'}</td>
                      </tr>`;
                  }).join('')}
                </tbody>
              </table>
            </div>
          </section>
        </div>`;
    },

    async compareLatest() {
      const regressions = (state.executions || []).filter((r) => r.execution_type === 'REGRESSION');
      if (regressions.length < 2) return;
      try {
        this.compareResult = await api(`/api/dashboard/executions/${regressions[1].id}/compare/${regressions[0].id}`);
        TB.renderActiveModule();
      } catch (err) {
        showToast(`Comparison unavailable: ${err.message}`, true);
      }
    },
  });

  // =========================================================================
  // MODULE 10: NOTIFICATIONS
  // =========================================================================
  registerModule('notifications', {
    render(root) {
      const f = state.filters;
      const types = [...new Set((state.notifications || []).map((n) => n.event_type).filter(Boolean))];
      const filtered = (state.notifications || []).filter((n) => {
        if (f.notifUnreadOnly && n.read) return false;
        if (f.notifType && n.event_type !== f.notifType) return false;
        return true;
      });
      const limit = f.notifShowAll ? filtered.length : 25;

      root.innerHTML = `
        <div class="card">
          <div class="card-header">
            <div>
              <h2 class="card-title">Notifications (${state.unreadCount} unread)</h2>
              <p class="card-subtitle">Persisted lifecycle events from SQLite with direct contextual navigation</p>
            </div>
            <div class="toolbar">
              <select id="notif-type" class="select" onchange="TB.modules.notifications.onFilter()">
                <option value="">All event types</option>
                ${types.map((t) => `<option value="${esc(t)}" ${f.notifType === t ? 'selected' : ''}>${esc(t)}</option>`).join('')}
              </select>
              <label class="row-gap small" style="cursor:pointer">
                <input id="notif-unread" type="checkbox" ${f.notifUnreadOnly ? 'checked' : ''} onchange="TB.modules.notifications.onFilter()">
                <span>Unread only</span>
              </label>
              <button type="button" class="btn btn-sm" onclick="TB.modules.notifications.markVisibleRead()">Mark visible read</button>
            </div>
          </div>
          <div class="list-stack">
            ${filtered.length ? filtered.slice(0, limit).map((n) => `
              <div class="list-item" style="cursor:default">
                <div class="row-between">
                  <div class="row-gap">
                    ${statusBadge(n.event_type)}
                    <strong class="small">${esc(n.title)}</strong>
                    ${!n.read ? '<span class="badge badge-indigo">Unread</span>' : ''}
                  </div>
                  <span class="xs muted">${fmtDate(n.created_at)}</span>
                </div>
                <div class="small muted" style="margin-top:4px">${esc(n.message)}</div>
                <div class="row-gap" style="margin-top:8px">
                  ${n.execution_run_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(n.execution_run_id)})">Execution #${Number(n.execution_run_id)}</button>` : ''}
                  ${n.story_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('workspace', ${Number(n.story_id)})">Story #${Number(n.story_id)} Workspace</button>` : ''}
                  ${n.defect_mapping_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('defects', ${Number(n.defect_mapping_id)})">Defect #${Number(n.defect_mapping_id)}</button>` : ''}
                  ${!n.read ? `<button type="button" class="btn btn-sm" onclick="TB.modules.notifications.markRead(${Number(n.id)})">Mark read</button>` : ''}
                </div>
              </div>`).join('') : '<div class="empty-state">No notifications match this filter.</div>'}
          </div>
          ${filtered.length > 25 ? `
            <div class="card-body" style="text-align:center">
              <button type="button" class="btn btn-sm" onclick="TB.modules.notifications.toggleShowAll()">${f.notifShowAll ? 'Show recent 25' : `Show all ${filtered.length} notifications`}</button>
            </div>` : ''}
        </div>`;
    },

    onFilter() {
      state.filters.notifType = document.getElementById('notif-type')?.value || '';
      state.filters.notifUnreadOnly = Boolean(document.getElementById('notif-unread')?.checked);
      TB.renderActiveModule();
    },

    toggleShowAll() {
      state.filters.notifShowAll = !state.filters.notifShowAll;
      TB.renderActiveModule();
    },

    async markRead(id) {
      try {
        await api(`/api/dashboard/notifications/${id}/read`, { method: 'POST' }, `notif-${id}`);
        await refreshAll(false);
      } catch (err) {
        showToast(`Unable to mark notification read: ${err.message}`, true);
      }
    },

    async markVisibleRead() {
      const unread = (state.notifications || []).filter((n) => !n.read).slice(0, 25);
      if (!unread.length) return;
      try {
        await Promise.all(unread.map((n) => api(`/api/dashboard/notifications/${n.id}/read`, { method: 'POST' })));
        await refreshAll(false);
        showToast(`Marked ${unread.length} notification(s) as read.`);
      } catch (err) {
        showToast(`Unable to mark notifications read: ${err.message}`, true);
      }
    },
  });

  // =========================================================================
  // MODULE 11: SETTINGS
  // =========================================================================
  registerModule('settings', {
    eligibilityText: null,

    render(root) {
      const s = state.status || {};
      const cols = s.ado_columns || {};
      const llms = state.llmConfigs || [];
      const tab = state.settingsTab || 'environment';
      const isLight = document.body.classList.contains('light-theme');
      const isCollapsed = document.getElementById('app-sidebar')?.classList.contains('collapsed');

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Settings &amp; Platform Governance</h2>
                <p class="card-subtitle">Secrets, PATs, API keys, webhook tokens, and encryption keys are never exposed in the browser.</p>
              </div>
            </div>
            <div class="tabs">
              ${[
                ['environment', 'Application & Environment'],
                ['ado', 'Azure DevOps Integration'],
                ['ai', 'AI / LLM Configuration'],
                ['policy', 'Approval Policies'],
                ['security', 'Security & Operators'],
                ['appearance', 'Appearance'],
              ].map(([k, lbl]) => `<button type="button" class="tab-btn ${tab === k ? 'active' : ''}" onclick="TB.modules.settings.setTab('${k}')">${lbl}</button>`).join('')}
            </div>
          </div>

          ${tab === 'environment' ? `
            <div class="card"><div class="card-body stack-sm small">
              <div class="row-between"><span class="muted">Configured Application</span><strong>${esc(s.application_name || 'N/A')}</strong></div>
              <div class="row-between"><span class="muted">Target Base URL</span><code class="mono">${esc(s.test_base_url || 'N/A')}</code></div>
              <div class="row-between"><span class="muted">Execution Environment</span><strong>${esc(s.test_environment || 'N/A')}</strong></div>
              <div class="row-between"><span class="muted">Playwright Browser / Mode</span><span>${esc(s.playwright_browser || 'chromium')} · ${s.playwright_headless ? 'Headless' : 'Headed'} · Workers: ${Number(s.playwright_workers || 1)} · Timeout: ${Number(s.playwright_timeout_ms || 30000)} ms</span></div>
              <div class="row-between"><span class="muted">Regression Scope Story IDs</span><span class="mono">${esc((s.regression_story_ids || []).join(', ') || 'None')}</span></div>
              <div class="row-between"><span class="muted">Auto Execution Flags</span><span>QA: ${s.auto_execute_qa ? 'Enabled' : 'Disabled'} · QA Done Regression: ${s.auto_execute_regression ? 'Enabled' : 'Disabled'}</span></div>
            </div></div>` : ''}

          ${tab === 'ado' ? `
            <div class="card"><div class="card-body stack-sm small">
              <div class="row-between"><span class="muted">Organization / Project</span><strong>${esc(s.azure_devops_org || 'N/A')} / ${esc(s.azure_devops_project || 'N/A')}</strong></div>
              <div class="row-between"><span class="muted">Azure DevOps PAT</span>${statusBadge(s.ado_pat_configured ? 'Configured' : 'Not Configured')}</div>
              <div class="row-between"><span class="muted">Webhook Secret</span>${statusBadge(s.webhook_secret_configured ? 'Configured' : 'Not Configured')}</div>
              <div class="row-between"><span class="muted">Board Column Triggers</span><span>Code Review: <code>${esc(cols.code_review || 'Code Review')}</code> · QA: <code>${esc(cols.qa || 'QA')}</code> · QA Done: <code>${esc(cols.qa_done || 'QA Done')}</code></span></div>
              <div class="row-between"><span class="muted">Publish ADO Results</span><span>${s.publish_ado_results ? 'Enabled' : 'Disabled'}</span></div>
            </div></div>` : ''}

          ${tab === 'ai' ? `
            <div class="stack-md">
              <div class="card">
                <div class="card-header"><h3 class="card-title">Saved LLM Configurations</h3></div>
                <div class="card-body stack-sm small">
                  ${llms.length ? llms.map((x) => `
                    <div class="row-between" style="border-bottom:1px solid var(--border-subtle);padding-bottom:6px">
                      <span><strong>${esc(x.provider)}</strong> · ${esc(x.model || 'N/A')} · temp ${esc(x.temperature ?? '0.2')} · max ${Number(x.max_tokens || 2000)} · timeout ${Number(x.timeout_seconds || 60)}s</span>
                      <span class="row-gap">${x.is_default ? '<span class="badge badge-indigo">Default</span>' : ''}${statusBadge(x.api_key_configured ? 'Key Stored (Encrypted)' : 'No Stored Key')}</span>
                    </div>`).join('') : '<div class="muted">No provider configurations saved in DB (using environment OpenAI fallback if configured).</div>'}
                </div>
              </div>
              <div class="card">
                <div class="card-header"><h3 class="card-title">Add / Test Bring-Your-Own-LLM Provider</h3></div>
                <form id="settings-llm-form" class="card-body grid grid-2" onsubmit="TB.modules.settings.saveLlm(event)">
                  <label class="field-label">Provider
                    <select name="provider" class="select">
                      <option value="openai">OpenAI</option>
                      <option value="custom_openai">OpenAI-compatible</option>
                      <option value="ollama">Ollama (local)</option>
                    </select>
                  </label>
                  <label class="field-label">Model<input name="model" class="input" required placeholder="e.g. gpt-4o"></label>
                  <label class="field-label">Base URL (optional)<input name="base_url" class="input" type="url" placeholder="https://..."></label>
                  <label class="field-label">API Key (encrypted at rest)<input name="api_key" class="input" type="password" autocomplete="off"></label>
                  <label class="field-label">Temperature (0–2)<input name="temperature" class="input" type="number" step="0.1" min="0" max="2" value="0.2"></label>
                  <label class="field-label">Max Tokens<input name="max_tokens" class="input" type="number" min="1" max="16000" value="2000"></label>
                  <label class="field-label">Timeout (seconds)<input name="timeout_seconds" class="input" type="number" min="1" max="300" value="60"></label>
                  <label class="row-gap small" style="align-self:end;padding-bottom:6px"><input name="is_default" type="checkbox"> Set as default provider</label>
                  <div class="row-gap" style="grid-column:1/-1">
                    <button type="submit" class="btn btn-primary">Save Provider</button>
                    <button type="button" class="btn" onclick="TB.modules.settings.testLlm()">Test Connection</button>
                    <span id="settings-llm-msg" class="small muted"></span>
                  </div>
                </form>
              </div>
            </div>` : ''}

          ${tab === 'policy' ? `
            <div class="card"><div class="card-body stack-md">
              <div class="row-between">
                <div>
                  <h3 class="card-title">Automation Approval Policy</h3>
                  <p class="card-subtitle">Active mode: <strong>${esc(state.policy?.mode || 'MANUAL')}</strong>${state.policy?.operator ? ` (authorized by ${esc(state.policy.operator)})` : ''}</p>
                </div>
                ${statusBadge(state.policy?.mode || 'MANUAL')}
              </div>
              <div class="grid grid-3 small">
                <div class="card" style="padding:12px"><strong>MANUAL</strong><p class="muted" style="margin:6px 0 0">Every immutable script version stays MANUAL_REVIEW until explicitly approved by an authorized operator.</p></div>
                <div class="card" style="padding:12px"><strong>INTELLIGENT</strong><p class="muted" style="margin:6px 0 0">Automatically authorizes exact script versions passing all 13 deterministic, execution, and semantic quality gates.</p></div>
                <div class="card" style="padding:12px"><strong>AUTONOMOUS</strong><p class="muted" style="margin:6px 0 0">Applies 13-gate authorization and automatically queues eligible runs in explicitly trusted non-production targets. Bug creation always requires human approval.</p></div>
              </div>
              <div class="toolbar">
                <label class="field-label">Requested Mode
                  <select id="settings-policy-mode" class="select">
                    <option value="MANUAL" ${state.policy?.mode === 'MANUAL' ? 'selected' : ''}>MANUAL</option>
                    <option value="INTELLIGENT" ${state.policy?.mode === 'INTELLIGENT' ? 'selected' : ''}>INTELLIGENT</option>
                    <option value="AUTONOMOUS" ${state.policy?.mode === 'AUTONOMOUS' ? 'selected' : ''}>AUTONOMOUS</option>
                  </select>
                </label>
                <button type="button" class="btn btn-primary" style="align-self:end" onclick="TB.modules.settings.changePolicy()">Review Policy Change</button>
                <button type="button" class="btn" style="align-self:end" onclick="TB.modules.settings.checkEligibility()">Evaluate Eligibility (Read-Only)</button>
              </div>
              ${this.eligibilityText ? `<div class="alert alert-info">${esc(this.eligibilityText)}</div>` : ''}
            </div></div>` : ''}

          ${tab === 'security' ? `
            <div class="card"><div class="card-body stack-sm small">
              <div class="row-between"><span class="muted">Script Approver Credentials</span>${statusBadge(s.script_approver_configured ? 'Configured' : 'Missing')}</div>
              <div class="row-between"><span class="muted">Defect Approver Credentials</span>${statusBadge(s.defect_approver_configured ? 'Configured' : 'Missing')}</div>
              <div class="row-between"><span class="muted">Defect Creation Governance</span><span class="badge badge-indigo">${esc(s.bug_creation_mode || 'manual_approval')}</span></div>
              <div class="row-between"><span class="muted">Fernet Encryption Key</span>${statusBadge(s.encryption_key_configured ? 'Configured' : 'Missing')}</div>
              <div class="row-between"><span class="muted">Remote Dashboard Token (ngrok guard)</span>${statusBadge(s.dashboard_token_configured ? 'Configured' : 'Local-Only (403 remote)')}</div>
            </div></div>` : ''}

          ${tab === 'appearance' ? `
            <div class="card"><div class="card-body stack-md small">
              <div class="row-between">
                <div><strong>Workspace Theme</strong><div class="muted">Enterprise Indigo light or dark theme (persisted locally without credentials).</div></div>
                <button type="button" class="btn btn-primary" onclick="TB.toggleTheme()">Current: ${isLight ? 'Light' : 'Dark'} · Switch Theme</button>
              </div>
              <div class="row-between">
                <div><strong>Navigation Sidebar</strong><div class="muted">Expanded or icon-only collapsed mode with tooltips.</div></div>
                <button type="button" class="btn" onclick="TB.toggleSidebar(); TB.renderActiveModule()">Current: ${isCollapsed ? 'Collapsed' : 'Expanded'} · Toggle</button>
              </div>
            </div></div>` : ''}
        </div>`;
    },

    setTab(t) { state.settingsTab = t; TB.renderActiveModule(); },

    llmPayload() {
      const form = document.getElementById('settings-llm-form');
      return {
        provider: form.elements.provider.value,
        model: form.elements.model.value.trim(),
        base_url: form.elements.base_url.value.trim(),
        api_key: form.elements.api_key.value,
        temperature: form.elements.temperature.value,
        max_tokens: form.elements.max_tokens.value,
        timeout_seconds: form.elements.timeout_seconds.value,
        is_default: form.elements.is_default.checked,
      };
    },

    async saveLlm(event) {
      event.preventDefault();
      const msg = document.getElementById('settings-llm-msg');
      msg.textContent = 'Saving…';
      try {
        await api('/api/dashboard/settings/llm', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.llmPayload()) }, 'save-llm');
        document.getElementById('settings-llm-form').elements.api_key.value = '';
        await refreshAll(false);
        showToast('LLM provider configuration saved.');
      } catch (err) {
        msg.textContent = err.message;
      }
    },

    async testLlm() {
      const msg = document.getElementById('settings-llm-msg');
      msg.textContent = 'Testing connection…';
      try {
        await api('/api/dashboard/settings/llm/test', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.llmPayload()) }, 'test-llm');
        msg.textContent = 'Connection succeeded.';
      } catch (err) {
        msg.textContent = `Connection failed: ${err.message}`;
      }
    },

    async checkEligibility() {
      try {
        const data = await api('/api/dashboard/settings/automation-policy/eligibility');
        const c = data.counts || {};
        const q = data.quality_summary || {};
        this.eligibilityText = `Scope: ${c.current_versions} current versions · ${c.validated} validated · ${c.approved} approved (Human: ${q.human_approved || 0}, Policy: ${q.policy_approved || 0}) · ${c.pending_review} pending · ${c.blocked} blocked · ${c.intelligent_eligible} eligible for policy approval. ${data.note || ''}`;
        TB.renderActiveModule();
      } catch (err) {
        showToast(`Eligibility check failed: ${err.message}`, true);
      }
    },

    async changePolicy() {
      const mode = document.getElementById('settings-policy-mode')?.value || 'MANUAL';
      const auth = await confirmOperator({
        title: `Change Automation Policy to ${mode}`,
        summary: 'Reconciles current script versions against the selected authorization mode. Defect approval remains human-only.',
        requireReason: true,
        operatorLabel: 'Authorized Script Operator ID',
        tokenLabel: 'Script Operator Token',
      });
      if (!auth) return;
      try {
        const res = await api('/api/dashboard/settings/automation-policy', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ mode, reason: auth.reason, operator_id: auth.operator_id, confirm: true }),
        }, 'policy-change');
        await refreshAll(false);
        showToast(`Automation policy set to ${res.mode}.`);
      } catch (err) {
        showToast(`Policy change failed: ${err.message}`, true);
      }
    },
  });
})();
