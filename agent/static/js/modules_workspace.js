/* TestBeyond Modules 1–4: Overview, User Stories, Test Cases, Automation Studio */
(function () {
  const { state, esc, icon, fmtDate, fmtDuration, statusBadge, renderCodeViewer, navigate, api, confirmOperator, showToast, refreshAll, refreshLiveAdoMetadata, isScriptInScope, formatRunOutcomeMeta, storySyncSummary, renderRequirementText, registerModule } = window.TB;

  // =========================================================================
  // MODULE 1: OVERVIEW
  // =========================================================================
  registerModule('overview', {
    render(root) {
      const s = state.stats || {};
      const elig = state.eligibility?.counts || {};
      const qsum = state.eligibility?.quality_summary || {};
      const regressions = (state.executions || []).filter((r) => r.execution_type === 'REGRESSION');
      const latestReg = regressions[0] || null;
      const latestRegRate = latestReg && (latestReg.passed_tests + latestReg.failed_tests)
        ? `${((latestReg.passed_tests / (latestReg.passed_tests + latestReg.failed_tests)) * 100).toFixed(2)}%`
        : 'N/A';
      const pendingProposals = (state.defects || []).filter((d) => ['PENDING_APPROVAL', 'DEFERRED'].includes(d.status));
      const publishedBugs = (state.defects || []).filter((d) => d.bug_id);
      const allReviews = state.scriptReviews || [];
      const scopedScripts = allReviews.filter(isScriptInScope);
      const outOfScopeScripts = allReviews.filter((r) => !isScriptInScope(r));
      const pendingScripts = scopedScripts.filter((r) => r.authorization_status === 'MANUAL_REVIEW');
      const blockedScripts = scopedScripts.filter((r) => r.authorization_status === 'BLOCKED');
      const outOfScopePending = outOfScopeScripts.filter((r) => r.authorization_status === 'MANUAL_REVIEW');

      const approvedScoped = scopedScripts.filter((r) => r.authorization_status === 'APPROVED').length;
      const regCoverageText = latestReg ? `${latestReg.total_tests || 0} / ${elig.current_versions || scopedScripts.length || 0}` : 'N/A';
      const zeroTestRuns = (state.executions || []).filter(
        (r) => Number(r.total_tests || 0) === 0 && Number(r.passed_tests || 0) === 0 && Number(r.failed_tests || 0) === 0
      );

      const regDist = latestReg ? {
        p: latestReg.passed_tests || 0,
        f: latestReg.failed_tests || 0,
        sk: latestReg.skipped_tests || 0,
        bl: latestReg.blocked_tests || 0,
        tot: Math.max(1, (latestReg.passed_tests || 0) + (latestReg.failed_tests || 0) + (latestReg.skipped_tests || 0) + (latestReg.blocked_tests || 0)),
      } : null;

      const trendRuns = regressions.slice(0, 8).reverse();
      const maxDur = Math.max(1, ...trendRuns.map((r) => Number(r.duration_ms || 0)));

      const readinessOk = latestReg && latestReg.status === 'Passed' && (latestReg.failed_tests || 0) === 0 && pendingProposals.length === 0;
      const readinessLabel = !latestReg
        ? 'No regression evidence recorded'
        : ((latestReg.failed_tests || 0) > 0
          ? 'HOLD FOR REVIEW — Failed tests require investigation'
          : (pendingProposals.length > 0
            ? 'ELIGIBLE WITH HUMAN REVIEW — Pending defect proposals remain open'
            : 'READY FOR HUMAN SIGN-OFF — Latest regression clean; human sign-off mandatory'));

      const envReady = state.status || {};
      const recentExecs = (state.executions || []).slice(0, 6);
      const recentNotifs = (state.notifications || []).slice(0, 6);

      root.innerHTML = `
        <div class="stack-lg">
          <div class="row-between">
            <div>
              <div class="xs muted" style="text-transform:uppercase;letter-spacing:0.06em;font-weight:700">Executive &amp; Engineering Quality Overview</div>
              <div class="small muted">Latest execution state is separated from cumulative historical counters. Automation never substitutes for human release sign-off.</div>
            </div>
            <div class="row-gap">
              <button type="button" class="btn" onclick="TB.navigate('workspace', ${Number(state.selectedStoryId || 43)})">${icon('play-square', 14)} Open Story Workspace</button>
              <button type="button" class="btn btn-primary" onclick="TB.navigate('executions')">${icon('activity', 14)} Execution Center</button>
            </div>
          </div>

          <!-- KPI Grid -->
          <div class="grid grid-kpi">
            <button type="button" class="kpi-card" onclick="TB.navigate('stories')">
              <div class="kpi-label">Tracked User Stories</div>
              <div class="kpi-value">${Number(s.total_stories ?? state.stories.length)}</div>
              <div class="kpi-meta">Azure DevOps lifecycle items</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('cases')">
              <div class="kpi-label">Generated Test Cases</div>
              <div class="kpi-value">${Number(s.total_test_cases ?? state.testCases.length)}</div>
              <div class="kpi-meta">${Number(s.total_automatable || 0)} automatable / ready</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('approvals')">
              <div class="kpi-label">Approved Scripts (Scope)</div>
              <div class="kpi-value" style="color:var(--success-fg)">${approvedScoped} / ${scopedScripts.length}</div>
              <div class="kpi-meta">Human: ${Number(qsum.human_approved || 0)} · Policy: ${Number(qsum.policy_approved || 0)}</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('approvals')">
              <div class="kpi-label">Pending / Blocked (Scope)</div>
              <div class="kpi-value">${pendingScripts.length} / <span style="color:${blockedScripts.length ? 'var(--failure-fg)' : 'var(--text-secondary)'}">${blockedScripts.length}</span></div>
              <div class="kpi-meta">${scopedScripts.length} scoped · + ${outOfScopePending.length} historical/out-of-scope</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('executions', ${latestReg ? Number(latestReg.id) : 'null'})">
              <div class="kpi-label">Latest Regression Pass Rate</div>
              <div class="kpi-value" style="color:var(--accent)">${esc(latestRegRate)}</div>
              <div class="kpi-meta">${latestReg ? `Run #${Number(latestReg.id)} · ${fmtDuration(latestReg.duration_ms)}` : 'No regression recorded'}</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('analytics')">
              <div class="kpi-label">Latest Regression Coverage</div>
              <div class="kpi-value">${esc(regCoverageText)}</div>
              <div class="kpi-meta">Cumulative runs: ${Number(s.total_execution_runs || 0)}</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('defects')">
              <div class="kpi-label">Published ADO Defects</div>
              <div class="kpi-value">${publishedBugs.length}</div>
              <div class="kpi-meta">${pendingProposals.length} pending proposals</div>
            </button>
            <button type="button" class="kpi-card" onclick="TB.navigate('defects')">
              <div class="kpi-label">Cumulative Failed Results</div>
              <div class="kpi-value" style="color:${Number(s.failed_tests) ? 'var(--warning-fg)' : 'var(--text-primary)'}">${Number(s.failed_tests || 0)}</div>
              <div class="kpi-meta">Across ${Number(s.total_executed_tests || 0)} test results (${zeroTestRuns.length} 0-test setup runs)</div>
            </button>
          </div>

          <!-- Latest Regression + Release Guidance & Health -->
          <div class="grid grid-2">
            <section class="card">
              <div class="card-header">
                <div>
                  <h2 class="card-title">Latest Regression Summary</h2>
                  <p class="card-subtitle">${latestReg ? `Run #${Number(latestReg.id)} · ${fmtDate(latestReg.created_at)}` : 'No regression runs recorded yet'}</p>
                </div>
                ${latestReg ? statusBadge(latestReg.status) : ''}
              </div>
              <div class="card-body stack-md">
                ${regDist ? `
                  <div class="grid grid-4">
                    <div><div class="xs muted">Passed</div><strong style="font-size:18px;color:var(--success-fg)">${regDist.p}</strong></div>
                    <div><div class="xs muted">Failed</div><strong style="font-size:18px;color:var(--failure-fg)">${regDist.f}</strong></div>
                    <div><div class="xs muted">Skipped</div><strong style="font-size:18px;color:var(--warning-fg)">${regDist.sk}</strong></div>
                    <div><div class="xs muted">Blocked</div><strong style="font-size:18px;color:var(--text-secondary)">${regDist.bl}</strong></div>
                  </div>
                  <div>
                    <div class="xs muted" style="margin-bottom:4px">Outcome distribution (${regDist.tot} tests)</div>
                    <div class="bar-track" aria-hidden="true">
                      <div class="bar-seg-pass" style="width:${(regDist.p / regDist.tot) * 100}%"></div>
                      <div class="bar-seg-fail" style="width:${(regDist.f / regDist.tot) * 100}%"></div>
                      <div class="bar-seg-warn" style="width:${((regDist.sk + regDist.bl) / regDist.tot) * 100}%"></div>
                    </div>
                  </div>
                  <div class="row-between small">
                    <span class="muted">Duration: <strong>${fmtDuration(latestReg.duration_ms)}</strong> · Cumulative pass rate: <strong>${s.pass_percentage != null ? `${s.pass_percentage}%` : 'N/A'}</strong></span>
                    <button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(latestReg.id)})">Inspect Run #${Number(latestReg.id)}</button>
                  </div>
                ` : '<div class="empty-state">No regression run available.</div>'}
              </div>
            </section>

            <section class="card">
              <div class="card-header">
                <div>
                  <h2 class="card-title">Release Guidance &amp; Human Governance</h2>
                  <p class="card-subtitle">Human sign-off remains mandatory in every policy mode</p>
                </div>
                <span class="badge ${readinessOk ? 'badge-success' : 'badge-warning'}">${escapeReadinessBadge(latestReg, pendingProposals.length)}</span>
              </div>
              <div class="card-body stack-md">
                <div class="alert ${latestReg && (latestReg.failed_tests || 0) > 0 ? 'alert-danger' : 'alert-info'}">
                  <div>
                    <strong>${esc(readinessLabel)}</strong>
                    <div class="xs" style="margin-top:3px">Active policy: <strong>${esc(state.policy?.mode || 'MANUAL')}</strong> · Defect creation: <strong>Human Approval Required</strong></div>
                  </div>
                </div>
                <div class="stack-sm small">
                  <div class="row-between"><span>Pending script approvals (Current Scope)</span><button type="button" class="btn btn-sm" onclick="TB.navigate('approvals')">${pendingScripts.length} pending</button></div>
                  <div class="row-between"><span>Blocked automation scripts (Current Scope)</span><button type="button" class="btn btn-sm" onclick="TB.navigate('automation')">${blockedScripts.length} blocked</button></div>
                  <div class="row-between"><span>Pending defect proposals</span><button type="button" class="btn btn-sm" onclick="TB.navigate('defects')">${pendingProposals.length} awaiting decision</button></div>
                  ${outOfScopePending.length ? `<div class="row-between"><span class="muted">Historical / out-of-scope pending records</span><button type="button" class="btn btn-sm" onclick="TB.modules.overview.openOutOfScopeApprovals()">${outOfScopePending.length} out-of-scope</button></div>` : ''}
                </div>
              </div>
            </section>
          </div>

          <!-- Trends & Integration Health -->
          <div class="grid grid-2">
            <section class="card">
              <div class="card-header">
                <div>
                  <h2 class="card-title">Regression Pass &amp; Duration Trend</h2>
                  <p class="card-subtitle">Last ${trendRuns.length} persisted REGRESSION runs (exact recorded counts)</p>
                </div>
                <button type="button" class="btn btn-sm" onclick="TB.navigate('analytics')">Full Analytics</button>
              </div>
              <div class="card-body stack-sm">
                ${trendRuns.length ? trendRuns.map((r) => {
                  const rawTot = (r.passed_tests || 0) + (r.failed_tests || 0) + (r.skipped_tests || 0) + (r.blocked_tests || 0);
                  const tot = Math.max(1, rawTot);
                  const pct = (r.passed_tests + r.failed_tests) ? Math.round((r.passed_tests / (r.passed_tests + r.failed_tests)) * 100) : 0;
                  const durPct = r.duration_ms ? Math.max(6, Math.round((r.duration_ms / maxDur) * 100)) : 0;
                  const countText = rawTot === 0
                    ? `0 executed (${r.status || 'setup/infra'} — no test failures)`
                    : `${r.passed_tests || 0}/${rawTot} passed (${pct}%) · ${fmtDuration(r.duration_ms)}`;
                  return `
                    <div class="stack-sm" style="gap:3px">
                      <div class="row-between xs">
                        <button type="button" class="btn btn-sm" style="padding:2px 8px" onclick="TB.navigate('executions', ${Number(r.id)})">Run #${Number(r.id)}</button>
                        <span>${esc(countText)}</span>
                      </div>
                      <div class="bar-track" style="height:6px">
                        <div class="bar-seg-pass" style="width:${(r.passed_tests / tot) * 100}%"></div>
                        <div class="bar-seg-fail" style="width:${(r.failed_tests / tot) * 100}%"></div>
                      </div>
                      <div class="bar-track" style="height:4px;opacity:0.75">
                        <div class="bar-seg-info" style="width:${durPct}%"></div>
                      </div>
                    </div>`;
                }).join('') : '<div class="empty-state">No regression trend data recorded.</div>'}
              </div>
            </section>

            <section class="card">
              <div class="card-header">
                <div>
                  <h2 class="card-title">Integration &amp; Environment Health</h2>
                  <p class="card-subtitle">Live configuration readiness (no secret values displayed)</p>
                </div>
                <button type="button" class="btn btn-sm" onclick="TB.navigate('settings')">Settings</button>
              </div>
              <div class="card-body stack-sm small">
                <div class="row-between"><span class="muted">Target Application</span><strong>${esc(envReady.application_name || 'N/A')}</strong></div>
                <div class="row-between"><span class="muted">Target URL</span><code class="mono">${esc(envReady.test_base_url || 'N/A')}</code></div>
                <div class="row-between"><span class="muted">Environment &amp; Browser</span><span>${esc(envReady.test_environment || 'N/A')} · ${esc(envReady.playwright_browser || 'chromium')}</span></div>
                <div class="row-between"><span class="muted">Azure DevOps PAT</span>${statusBadge(envReady.ado_pat_configured ? 'Configured' : 'Missing')}</div>
                <div class="row-between"><span class="muted">Webhook Secret</span>${statusBadge(envReady.webhook_secret_configured ? 'Configured' : 'Missing')}</div>
                <div class="row-between"><span class="muted">Script &amp; Defect Approvers</span>${statusBadge(envReady.script_approver_configured && envReady.defect_approver_configured ? 'Configured' : 'Incomplete')}</div>
                <div class="row-between"><span class="muted">Encryption Key (BYOLLM)</span>${statusBadge(envReady.encryption_key_configured ? 'Configured' : 'Missing')}</div>
              </div>
            </section>
          </div>

          <!-- Recent Executions & Notifications -->
          <div class="grid grid-2">
            <section class="card">
              <div class="card-header">
                <h2 class="card-title">Recent Executions</h2>
                <button type="button" class="btn btn-sm" onclick="TB.navigate('executions')">View All</button>
              </div>
              <div class="list-stack">
                ${recentExecs.length ? recentExecs.map((r) => `
                  <button type="button" class="list-item row-between" onclick="TB.navigate('executions', ${Number(r.id)})">
                    <div>
                      <strong>Run #${Number(r.id)}</strong> · <span class="badge">${esc(r.execution_type)}</span> · Story ${r.story_id ? `#${Number(r.story_id)}` : 'All'}
                      <div class="xs muted" style="margin-top:2px">${esc(formatRunOutcomeMeta(r))}</div>
                    </div>
                    ${statusBadge(r.status)}
                  </button>`).join('') : '<div class="empty-state">No executions recorded.</div>'}
              </div>
            </section>

            <section class="card">
              <div class="card-header">
                <h2 class="card-title">Recent Notifications</h2>
                <button type="button" class="btn btn-sm" onclick="TB.navigate('notifications')">Open Center (${state.unreadCount} unread)</button>
              </div>
              <div class="list-stack">
                ${recentNotifs.length ? recentNotifs.map((n) => `
                  <div class="list-item" style="cursor:default">
                    <div class="row-between">
                      <strong class="small">${esc(n.title)}</strong>
                      <span class="xs muted">${n.read ? 'Read' : '<span class="badge badge-indigo">Unread</span>'}</span>
                    </div>
                    <div class="xs muted" style="margin-top:2px">${esc(n.message)}</div>
                  </div>`).join('') : '<div class="empty-state">No notifications persisted.</div>'}
              </div>
            </section>
          </div>
        </div>`;
    },

    openOutOfScopeApprovals() {
      state.approvalTab = 'scripts';
      if (TB.modules.approvals) TB.modules.approvals.scriptFilter = 'out_of_scope';
      navigate('approvals');
    },
  });

  function escapeReadinessBadge(latestReg, pendingDefects) {
    if (!latestReg) return 'UNVERIFIED';
    if ((latestReg.failed_tests || 0) > 0) return 'HOLD';
    if (pendingDefects > 0) return 'REVIEW';
    return 'READY';
  }

  // =========================================================================
  // MODULE 2: USER STORIES
  // =========================================================================
  registerModule('stories', {
    async ensureStoryLoaded(storyId, force = false) {
      if (!storyId) return;
      if (!force && state.storyDetailsCache[storyId]) return;
      try {
        const data = await api(`/api/dashboard/stories/${Number(storyId)}/details`);
        state.storyDetailsCache[storyId] = data;
        if (state.route === 'stories') TB.renderActiveModule();
      } catch (err) {
        showToast(`Failed to load Story #${storyId}: ${err.message}`, true);
      }
    },

    render(root) {
      const f = state.filters;
      const stories = (state.stories || []).filter((s) => {
        if (f.storyCol && (s.board_column || s.state || '') !== f.storyCol) return false;
        const q = (f.storySearch || '').trim().toLowerCase();
        if (!q) return true;
        return [s.work_item_id, s.title, s.board_column, s.state, s.current_stage].some((v) => String(v ?? '').toLowerCase().includes(q));
      });
      const columns = [...new Set((state.stories || []).map((s) => s.board_column || s.state).filter(Boolean))];
      const selected = state.stories.find((s) => Number(s.work_item_id) === Number(state.selectedStoryId)) || stories[0] || null;
      if (selected && !state.storyDetailsCache[selected.work_item_id]) {
        this.ensureStoryLoaded(selected.work_item_id);
      }
      const detail = selected ? state.storyDetailsCache[selected.work_item_id] : null;

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Tracked User Stories (${stories.length})</h2>
                <p class="card-subtitle">Azure DevOps board state, coverage, approvals, latest runs, and direct Story Workspace launch</p>
              </div>
              <div class="toolbar">
                <input id="stories-search" class="input" type="search" placeholder="Search story ID or title…" value="${esc(f.storySearch)}" oninput="TB.modules.stories.onFilter()">
                <select id="stories-col-filter" class="select" onchange="TB.modules.stories.onFilter()">
                  <option value="">All columns</option>
                  ${columns.map((c) => `<option value="${esc(c)}" ${f.storyCol === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}
                </select>
                <button type="button" class="btn btn-sm" onclick="TB.refreshLiveAdoMetadata(true)">${icon('refresh-cw', 13)} Sync Live ADO (Read-Only)</button>
              </div>
            </div>
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Story</th>
                    <th>ADO State (Live vs Synced)</th>
                    <th>Cases</th>
                    <th>Automation Coverage</th>
                    <th>Approvals</th>
                    <th>Latest Execution</th>
                    <th>Defects</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  ${stories.length ? stories.map((s) => {
                    const isSel = selected && Number(selected.work_item_id) === Number(s.work_item_id);
                    const covPct = s.test_cases_count ? Math.round((s.validated_scripts_count / s.test_cases_count) * 100) : 0;
                    const lr = s.latest_story_run;
                    const sync = storySyncSummary(s);
                    return `
                      <tr class="${isSel ? 'row-selected' : ''}">
                        <td>
                          <button type="button" class="btn btn-sm" style="border:none;padding:0;background:transparent;text-align:left;white-space:normal" onclick="TB.modules.stories.select(${Number(s.work_item_id)})">
                            <span class="mono" style="color:var(--accent);font-weight:700">#${Number(s.work_item_id)}</span>
                            <strong style="margin-left:6px">${esc(s.title)}</strong>
                          </button>
                        </td>
                        <td>
                          ${sync.live ? `
                            <div><span class="badge badge-indigo">Live: ${esc(sync.liveCol)}</span> <span class="xs muted">${esc(sync.liveState)} · Rev ${Number(sync.liveRev)}</span></div>
                            ${sync.hasDiff ? `<div class="xs muted" style="margin-top:3px">DB synced: ${esc(sync.syncedCol)} (Rev ${Number(sync.syncedRev)})</div>` : ''}
                          ` : `
                            <div><span class="badge">${esc(sync.syncedCol)}</span> <span class="xs muted">${esc(sync.syncedState)} · DB Rev ${Number(sync.syncedRev)}</span></div>
                          `}
                        </td>
                        <td><strong>${Number(s.test_cases_count)}</strong></td>
                        <td>${Number(s.validated_scripts_count)}/${Number(s.test_cases_count)} (${covPct}%)</td>
                        <td>
                          <span class="badge badge-success">${Number(s.approved_scripts_count ?? 0)} approved</span>
                          ${Number(s.blocked_scripts_count) ? `<span class="badge badge-danger">${Number(s.blocked_scripts_count)} blocked</span>` : ''}
                        </td>
                        <td>${lr ? `${statusBadge(lr.status)} <span class="xs muted">Run #${Number(lr.id)} (${lr.passed_tests}/${lr.total_tests})</span>` : '<span class="muted xs">No story run</span>'}</td>
                        <td>${Number(s.published_defects_count) ? `<span class="badge badge-danger">${Number(s.published_defects_count)} ADO</span>` : ''}${Number(s.open_defects_count) ? `<span class="badge badge-warning">${Number(s.open_defects_count)} open</span>` : (!s.published_defects_count ? '<span class="muted xs">0</span>' : '')}</td>
                        <td>
                          <div class="row-gap">
                            <button type="button" class="btn btn-sm" onclick="TB.modules.stories.select(${Number(s.work_item_id)})">Details</button>
                            <button type="button" class="btn btn-sm btn-primary" onclick="TB.navigate('workspace', ${Number(s.work_item_id)})">${icon('play', 12)} Open Story Workspace</button>
                          </div>
                        </td>
                      </tr>`;
                  }).join('') : '<tr><td colspan="8" class="empty-state">No tracked stories match your filter.</td></tr>'}
                </tbody>
              </table>
            </div>
          </div>

          ${selected ? (() => {
            const sync = storySyncSummary(selected, detail?.story);
            return `
            <div class="card">
              <div class="card-header">
                <div>
                  <h3 class="card-title">Story #${Number(selected.work_item_id)} — ${esc(selected.title)}</h3>
                  <p class="card-subtitle">
                    ${sync.live
                      ? `Live ADO: <strong>${esc(sync.liveCol)}</strong> · ${esc(sync.liveState)} · Rev ${Number(sync.liveRev)} (checked ${fmtDate(sync.liveFetched)}) | `
                      : ''}
                    Last synced DB: ${esc(sync.syncedCol)} · Rev ${Number(sync.syncedRev)} (${fmtDate(sync.syncedAt)})
                    ${sync.stageLabel ? ` · ${esc(sync.stageLabel)}` : ''}
                  </p>
                </div>
                <div class="row-gap">
                  <button type="button" class="btn btn-sm" onclick="TB.refreshLiveAdoMetadata(true)">Sync Live ADO</button>
                  <a class="btn btn-sm" href="${esc(selected.ado_url)}" target="_blank" rel="noopener noreferrer">${icon('external-link', 13)} Azure DevOps</a>
                  <button type="button" class="btn btn-sm btn-primary" onclick="TB.navigate('workspace', ${Number(selected.work_item_id)})">${icon('play-square', 13)} Open Story Workspace</button>
                </div>
              </div>
              <div class="card-body stack-md">
                ${sync.hasDiff ? `
                  <div class="alert alert-info">
                    <span><strong>Metadata freshness notice:</strong> Live Azure DevOps is at <strong>${esc(sync.liveCol)}</strong> (State: ${esc(sync.liveState)}, Revision ${Number(sync.liveRev)}), whereas local persisted sync metadata holds <strong>${esc(sync.syncedCol)}</strong> (Revision ${Number(sync.syncedRev)}, ${fmtDate(sync.syncedAt)})${sync.latestWebhookRev ? `; latest webhook payload recorded Revision ${Number(sync.latestWebhookRev)} (${esc(sync.latestWebhookCol || 'N/A')}) at ${fmtDate(sync.latestWebhookAt)}` : ''}.</span>
                  </div>` : ''}
                ${detail ? `
                  <div class="grid grid-2">
                    <div class="stack-sm">
                      <strong class="small">Original Description</strong>
                      ${renderRequirementText(detail.story?.description, `stories-desc-${selected.work_item_id}`, 'No description persisted in local webhook history.')}
                    </div>
                    <div class="stack-sm">
                      <strong class="small">Original Acceptance Criteria</strong>
                      ${renderRequirementText(detail.story?.acceptance_criteria, `stories-ac-${selected.work_item_id}`, 'No acceptance criteria persisted in local webhook history.')}
                    </div>
                  </div>
                  <div class="row-gap xs muted">
                    <span>Area: <strong>${esc(detail.story?.area_path || 'N/A')}</strong></span>
                    <span>Iteration: <strong>${esc(detail.story?.iteration_path || 'N/A')}</strong></span>
                    <span>Test cases: <strong>${(detail.test_cases || []).length}</strong></span>
                    <span>Scripts: <strong>${(detail.generated_scripts || []).length}</strong></span>
                    <span>Audit entries: <strong>${(detail.audit_logs || []).length}</strong></span>
                  </div>
                ` : '<div class="empty-state">Loading story details…</div>'}
              </div>
            </div>`;
          })() : ''}
        </div>`;
    },

    onFilter() {
      state.filters.storySearch = document.getElementById('stories-search')?.value || '';
      state.filters.storyCol = document.getElementById('stories-col-filter')?.value || '';
      TB.renderActiveModule();
    },

    select(id) {
      state.selectedStoryId = Number(id);
      this.ensureStoryLoaded(id);
      TB.renderActiveModule();
    },
  });

  // =========================================================================
  // MODULE 3: TEST CASES
  // =========================================================================
  registerModule('cases', {
    render(root) {
      const f = state.filters;
      const stories = [...new Set((state.testCases || []).map((c) => Number(c.story_id)).filter(Number.isFinite))].sort((a, b) => a - b);
      const filtered = (state.testCases || []).filter((c) => {
        if (f.caseStory && String(c.story_id) !== f.caseStory) return false;
        if (f.caseFeasibility && c.feasibility_status !== f.caseFeasibility) return false;
        if (f.caseApproval && (c.approval_status || 'NONE') !== f.caseApproval) return false;
        if (f.caseResult) {
          const st = c.latest_result?.status || 'NOT_RUN';
          if (st !== f.caseResult) return false;
        }
        const q = (f.caseSearch || '').trim().toLowerCase();
        if (!q) return true;
        return [c.id, c.ado_test_case_id, c.story_id, c.story_title, c.title, c.source].some((v) => String(v ?? '').toLowerCase().includes(q));
      });

      const activeCase = filtered.find((c) => Number(c.id) === Number(state.selectedCaseId)) || filtered[0] || null;
      if (activeCase) state.selectedCaseId = activeCase.id;

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Test Cases (${filtered.length} / ${state.testCases.length})</h2>
                <p class="card-subtitle">Traceability from acceptance criteria to preconditions, steps, scripts, versions, and execution evidence</p>
              </div>
              <div class="toolbar">
                <input id="cases-search" class="input" type="search" placeholder="Search ID, title, or story…" value="${esc(f.caseSearch)}" oninput="TB.modules.cases.onFilter()">
                <select id="cases-story" class="select" onchange="TB.modules.cases.onFilter()">
                  <option value="">All stories</option>
                  ${stories.map((id) => `<option value="${id}" ${f.caseStory === String(id) ? 'selected' : ''}>Story #${id}</option>`).join('')}
                </select>
                <select id="cases-feas" class="select" onchange="TB.modules.cases.onFilter()">
                  <option value="">All feasibility</option>
                  <option value="Automation Ready" ${f.caseFeasibility === 'Automation Ready' ? 'selected' : ''}>Automation Ready</option>
                  <option value="Automatable" ${f.caseFeasibility === 'Automatable' ? 'selected' : ''}>Automatable</option>
                  <option value="PENDING" ${f.caseFeasibility === 'PENDING' ? 'selected' : ''}>PENDING</option>
                  <option value="Automation Blocked" ${f.caseFeasibility === 'Automation Blocked' ? 'selected' : ''}>Automation Blocked</option>
                </select>
                <select id="cases-approval" class="select" onchange="TB.modules.cases.onFilter()">
                  <option value="">All approvals</option>
                  <option value="APPROVED" ${f.caseApproval === 'APPROVED' ? 'selected' : ''}>APPROVED</option>
                  <option value="MANUAL_REVIEW" ${f.caseApproval === 'MANUAL_REVIEW' ? 'selected' : ''}>MANUAL_REVIEW</option>
                  <option value="BLOCKED" ${f.caseApproval === 'BLOCKED' ? 'selected' : ''}>BLOCKED</option>
                </select>
                <select id="cases-result" class="select" onchange="TB.modules.cases.onFilter()">
                  <option value="">All results</option>
                  <option value="Passed" ${f.caseResult === 'Passed' ? 'selected' : ''}>Passed</option>
                  <option value="Failed" ${f.caseResult === 'Failed' ? 'selected' : ''}>Failed</option>
                  <option value="NOT_RUN" ${f.caseResult === 'NOT_RUN' ? 'selected' : ''}>Not run</option>
                </select>
              </div>
            </div>
          </div>

          <div class="split-layout">
            <div class="card" style="max-height:72vh;overflow:auto">
              <div class="list-stack">
                ${filtered.length ? filtered.map((c) => {
                  const sel = activeCase && activeCase.id === c.id;
                  return `
                    <button type="button" class="list-item ${sel ? 'active' : ''}" onclick="TB.modules.cases.select(${Number(c.id)})">
                      <div class="row-between">
                        <span class="mono xs" style="color:var(--accent);font-weight:700">${c.ado_test_case_id ? `ADO #${Number(c.ado_test_case_id)}` : `Local #${Number(c.id)}`} · Story #${Number(c.story_id)}</span>
                        ${c.latest_result ? statusBadge(c.latest_result.status) : '<span class="badge">Not run</span>'}
                      </div>
                      <div class="small" style="font-weight:600;margin-top:3px">${esc(c.title)}</div>
                      <div class="row-gap xs muted" style="margin-top:4px">
                        <span>${esc(c.feasibility_status || 'Unknown')}</span>
                        ${c.approval_status ? `· <span>${esc(c.approval_status)}</span>` : ''}
                      </div>
                    </button>`;
                }).join('') : '<div class="empty-state">No test cases match these filters.</div>'}
              </div>
            </div>

            <div class="card">
              ${activeCase ? `
                <div class="card-header">
                  <div>
                    <div class="xs mono" style="color:var(--accent)">${activeCase.ado_test_case_id ? `ADO Case #${Number(activeCase.ado_test_case_id)}` : `Local Case #${Number(activeCase.id)}`} · Story #${Number(activeCase.story_id)} (${esc(activeCase.story_title || '')})</div>
                    <h3 class="card-title" style="margin-top:2px">${esc(activeCase.title)}</h3>
                  </div>
                  <div class="row-gap">
                    ${activeCase.script_id ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('automation', ${Number(activeCase.script_id)})">${icon('code-2', 13)} Automation Studio</button>` : ''}
                    <button type="button" class="btn btn-sm btn-primary" onclick="TB.navigate('workspace', ${Number(activeCase.story_id)})">${icon('play-square', 13)} Story Workspace</button>
                  </div>
                </div>
                <div class="card-body stack-md">
                  <div class="row-gap">
                    ${statusBadge(activeCase.feasibility_status)}
                    ${activeCase.approval_status ? statusBadge(activeCase.approval_status) : ''}
                    ${activeCase.authorization_source ? `<span class="badge badge-indigo">${esc(activeCase.authorization_source)}</span>` : ''}
                    ${activeCase.latest_result ? statusBadge(activeCase.latest_result.status) : ''}
                  </div>
                  <div class="small"><strong>Objective:</strong> ${esc(activeCase.description || 'Not recorded')}</div>
                  <div class="xs muted"><strong>Traceability Source:</strong> ${esc(activeCase.source || 'Explicit Requirement')} · <strong>Priority:</strong> P${esc(activeCase.priority || '2')} · <strong>Script:</strong> ${activeCase.script_id ? `#${Number(activeCase.script_id)} (v${Number(activeCase.version_number || 0)}, Version ID ${Number(activeCase.version_id || 0)})` : 'None'}</div>
                  ${activeCase.block_reason ? `<div class="alert alert-warning">${esc(activeCase.block_reason)}</div>` : ''}
                  <div>
                    <strong class="small">Preconditions</strong>
                    ${(activeCase.preconditions || []).length ? `<ul class="small" style="margin:6px 0 0;padding-left:18px">${activeCase.preconditions.map((p) => `<li>${esc(p)}</li>`).join('')}</ul>` : '<div class="xs muted">None recorded.</div>'}
                  </div>
                  <div>
                    <strong class="small">Test Steps &amp; Expected Results</strong>
                    <div class="table-wrap" style="margin-top:6px">
                      <table class="data-table">
                        <thead><tr><th>#</th><th>Action</th><th>Expected Result</th></tr></thead>
                        <tbody>
                          ${(activeCase.steps || []).length ? activeCase.steps.map((st, idx) => `
                            <tr>
                              <td class="mono">${Number(st.step_number || idx + 1)}</td>
                              <td>${esc(st.action || '')}</td>
                              <td>${esc(st.expected_result || '')}</td>
                            </tr>`).join('') : '<tr><td colspan="3" class="empty-state">No steps recorded.</td></tr>'}
                        </tbody>
                      </table>
                    </div>
                  </div>
                  ${activeCase.latest_result ? `
                    <div class="row-between small" style="padding:10px 12px;border:1px solid var(--border);border-radius:var(--radius-sm)">
                      <span>Latest evidence: <strong>Run #${Number(activeCase.latest_result.run_id)}</strong> · ${esc(activeCase.latest_result.status)} · ${fmtDuration(activeCase.latest_result.duration_ms)}</span>
                      <button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(activeCase.latest_result.run_id)})">View Run</button>
                    </div>` : ''}
                </div>
              ` : '<div class="card-body empty-state">Select a test case to inspect details.</div>'}
            </div>
          </div>
        </div>`;
    },

    onFilter() {
      state.filters.caseSearch = document.getElementById('cases-search')?.value || '';
      state.filters.caseStory = document.getElementById('cases-story')?.value || '';
      state.filters.caseFeasibility = document.getElementById('cases-feas')?.value || '';
      state.filters.caseApproval = document.getElementById('cases-approval')?.value || '';
      state.filters.caseResult = document.getElementById('cases-result')?.value || '';
      TB.renderActiveModule();
    },

    select(id) {
      state.selectedCaseId = Number(id);
      TB.renderActiveModule();
    },
  });

  // =========================================================================
  // MODULE 4: AUTOMATION STUDIO
  // =========================================================================
  registerModule('automation', {
    versionsCache: {},

    async loadVersions(scriptId) {
      try {
        const [versions, recovered] = await Promise.all([
          api(`/api/dashboard/scripts/${Number(scriptId)}/versions`),
          api(`/api/dashboard/scripts/${Number(scriptId)}/recovered-sources`),
        ]);
        this.versionsCache[scriptId] = { versions, recovered };
        if (state.route === 'automation') TB.renderActiveModule();
      } catch (err) {
        showToast(`Failed to load version history: ${err.message}`, true);
      }
    },

    render(root) {
      const f = state.filters;
      const scopeIds = state.status?.regression_story_ids || [];
      const filtered = (state.scriptReviews || []).filter((s) => {
        if (f.scriptScope === 'scoped' && scopeIds.length && !scopeIds.includes(Number(s.story_id))) return false;
        if (f.scriptStatus === 'ELIGIBLE_FOR_POLICY_APPROVAL' || f.scriptStatus === 'HUMAN_REVIEW_REQUIRED') {
          if (s.quality_evaluation?.outcome !== f.scriptStatus) return false;
        } else if (f.scriptStatus && s.authorization_status !== f.scriptStatus) {
          return false;
        }
        const q = (f.scriptSearch || '').trim().toLowerCase();
        if (!q) return true;
        return [s.id, s.story_id, s.test_case_id, s.story_title, s.case_title].some((v) => String(v ?? '').toLowerCase().includes(q));
      });

      const active = filtered.find((s) => Number(s.id) === Number(state.selectedScriptId)) || filtered[0] || null;
      if (active) {
        state.selectedScriptId = active.id;
        if (!this.versionsCache[active.id]) this.loadVersions(active.id);
      }

      const qe = active?.quality_evaluation || {};
      const qCounts = qe.counts || {};
      const vData = active ? this.versionsCache[active.id] : null;

      root.innerHTML = `
        <div class="stack-md">
          <div class="card">
            <div class="card-header">
              <div>
                <h2 class="card-title">Automation Studio (${filtered.length} scripts)</h2>
                <p class="card-subtitle">Immutable script snapshots, syntax-highlighted TypeScript viewer, 13-gate quality evaluation, and version diffing</p>
              </div>
              <div class="toolbar">
                <input id="auto-search" class="input" type="search" placeholder="Search script, case, or story…" value="${esc(f.scriptSearch)}" oninput="TB.modules.automation.onFilter()">
                <select id="auto-scope" class="select" onchange="TB.modules.automation.onFilter()">
                  <option value="scoped" ${f.scriptScope === 'scoped' ? 'selected' : ''}>Configured scope</option>
                  <option value="all" ${f.scriptScope === 'all' ? 'selected' : ''}>All scripts</option>
                </select>
                <select id="auto-status" class="select" onchange="TB.modules.automation.onFilter()">
                  <option value="">All statuses</option>
                  <option value="APPROVED" ${f.scriptStatus === 'APPROVED' ? 'selected' : ''}>APPROVED</option>
                  <option value="MANUAL_REVIEW" ${f.scriptStatus === 'MANUAL_REVIEW' ? 'selected' : ''}>MANUAL_REVIEW</option>
                  <option value="BLOCKED" ${f.scriptStatus === 'BLOCKED' ? 'selected' : ''}>BLOCKED</option>
                  <option value="ELIGIBLE_FOR_POLICY_APPROVAL" ${f.scriptStatus === 'ELIGIBLE_FOR_POLICY_APPROVAL' ? 'selected' : ''}>Eligible for Policy</option>
                  <option value="HUMAN_REVIEW_REQUIRED" ${f.scriptStatus === 'HUMAN_REVIEW_REQUIRED' ? 'selected' : ''}>Human Review Required</option>
                </select>
                <button type="button" class="btn" onclick="TB.modules.automation.evaluateAll()">Evaluate All Current Versions</button>
              </div>
            </div>
          </div>

          <div class="split-layout">
            <div class="card" style="max-height:74vh;overflow:auto">
              <div class="list-stack">
                ${filtered.length ? filtered.map((s) => {
                  const sel = active && active.id === s.id;
                  return `
                    <button type="button" class="list-item ${sel ? 'active' : ''}" onclick="TB.modules.automation.select(${Number(s.id)})">
                      <div class="row-between">
                        <span class="mono xs" style="color:var(--accent);font-weight:700">Script #${Number(s.id)} · v${Number(s.version_number || 0)}</span>
                        ${statusBadge(s.authorization_status)}
                      </div>
                      <div class="small" style="font-weight:600;margin-top:3px">${esc(s.case_title || 'Case unavailable')}</div>
                      <div class="xs muted" style="margin-top:3px">Story #${Number(s.story_id)} · Case #${Number(s.test_case_id || 0)} ${s.authorization_source ? `· ${esc(s.authorization_source)}` : ''}</div>
                    </button>`;
                }).join('') : '<div class="empty-state">No scripts match filters.</div>'}
              </div>
            </div>

            <div class="card">
              ${active ? `
                <div class="card-header">
                  <div>
                    <div class="xs mono" style="color:var(--accent)">Script #${Number(active.id)} · Story #${Number(active.story_id)} · Case #${Number(active.test_case_id || 0)} · Version v${Number(active.version_number || 0)} (ID ${Number(active.version_id || 0)})</div>
                    <h3 class="card-title" style="margin-top:2px">${esc(active.case_title || 'Automation Script')}</h3>
                    <div class="xs mono muted">sha256: ${esc(active.content_hash || 'N/A')}</div>
                  </div>
                  <div class="row-gap">
                    <button type="button" class="btn btn-sm" onclick="TB.navigate('approvals')">Approval Center</button>
                    <button type="button" class="btn btn-sm btn-primary" onclick="TB.navigate('workspace', ${Number(active.story_id)})">Story Workspace</button>
                  </div>
                </div>
                <div class="card-body stack-md">
                  <!-- Clear governance distinction -->
                  <div class="grid grid-4">
                    <div class="card" style="padding:10px 12px"><div class="xs muted">Technical Validation</div><div style="margin-top:4px">${statusBadge(active.validation_status)}</div></div>
                    <div class="card" style="padding:10px 12px"><div class="xs muted">Quality Eligibility</div><div style="margin-top:4px">${statusBadge(qe.outcome || 'UNVERIFIED')}</div></div>
                    <div class="card" style="padding:10px 12px"><div class="xs muted">Authorization</div><div style="margin-top:4px">${statusBadge(active.authorization_status)} ${active.authorization_source ? statusBadge(active.authorization_source) : ''}</div></div>
                    <div class="card" style="padding:10px 12px"><div class="xs muted">Live Execution</div><div style="margin-top:4px">${active.live_execution ? `<button type="button" class="btn btn-sm" onclick="TB.navigate('executions', ${Number(active.live_execution.run_id)})">Run #${Number(active.live_execution.run_id)} (${esc(active.live_execution.status)})</button>` : '<span class="xs muted">None</span>'}</div></div>
                  </div>

                  <!-- Governed Actions -->
                  <div class="row-gap">
                    ${active.version_id ? `<button type="button" class="btn btn-sm" onclick="TB.modules.automation.validateCurrent(${Number(active.id)}, ${Number(active.version_id)}, '${esc(active.content_hash)}')">Re-validate current version</button>` : ''}
                    ${active.version_id ? `<button type="button" class="btn btn-sm" onclick="TB.modules.automation.requestRegeneration(${Number(active.id)}, ${Number(active.version_id)}, '${esc(active.content_hash)}')">Request regeneration</button>` : ''}
                  </div>

                  <!-- Syntax-highlighted Source Viewer (read-only) -->
                  <div>
                    <h4 class="small" style="margin:0 0 8px">Immutable Source Snapshot (v${Number(active.version_number || 0)})</h4>
                    ${renderCodeViewer(active.source, `script-${active.id}`)}
                  </div>

                  <!-- 13 Quality Gates -->
                  <div>
                    <div class="row-between" style="margin-bottom:8px">
                      <h4 class="small" style="margin:0">13-Gate Automated Quality Evaluation</h4>
                      <span class="xs muted">${Number(qCounts.passed || 0)} passed · ${Number(qCounts.failed || 0)} failed · ${Number(qCounts.unverified || 0)} unverified (of ${Number(qCounts.total || 0)})${qe.llm_provider_info ? ` · LLM: ${esc(qe.llm_provider_info)}` : ''}</span>
                    </div>
                    <p class="small muted" style="margin:0 0 8px">${esc(qe.summary_explanation || '')}</p>
                    <div class="table-wrap">
                      <table class="data-table">
                        <thead><tr><th>Gate</th><th>Status</th><th>Method</th><th>Explanation &amp; Evidence</th></tr></thead>
                        <tbody>
                          ${(qe.gates || []).map((g) => `
                            <tr>
                              <td><strong>${esc(g.name)}</strong></td>
                              <td>${statusBadge(g.status)}</td>
                              <td class="xs mono">${esc(g.evaluation_method)}</td>
                              <td class="xs">
                                <div>${esc(g.explanation)}</div>
                                ${g.limitations ? `<div style="color:var(--warning-fg);margin-top:2px">Limitation: ${esc(g.limitations)}</div>` : ''}
                                <div class="muted" style="margin-top:2px">Evidence: ${esc((g.evidence_references || []).join(', '))}</div>
                              </td>
                            </tr>`).join('')}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <!-- Immutable Version History & Diff -->
                  <div>
                    <div class="row-between" style="margin-bottom:8px">
                      <h4 class="small" style="margin:0">Immutable Version History</h4>
                      ${vData && vData.versions.length > 1 ? `<button type="button" class="btn btn-sm" onclick="TB.modules.automation.compareLatest(${Number(active.id)}, ${Number(vData.versions[1].id)}, ${Number(vData.versions[0].id)})">Compare latest two versions</button>` : ''}
                    </div>
                    <div id="studio-version-diff"></div>
                    ${vData ? `
                      <div class="stack-sm">
                        ${vData.versions.map((v) => `
                          <details class="card" style="padding:10px 12px">
                            <summary class="small" style="cursor:pointer;font-weight:600">Version ${Number(v.version_number)} ${v.current ? '(Current)' : ''} · ${esc(v.generation_reason)} · <span class="mono xs">${esc(String(v.content_hash).slice(0, 12))}</span></summary>
                            <div class="stack-sm" style="margin-top:8px">
                              <div class="xs muted">Created: ${fmtDate(v.created_at)} · Validation: ${esc(v.validation_status_at_creation || 'N/A')}</div>
                              ${(v.reviews || []).length ? `<div class="xs">Approvals: ${v.reviews.map((rv) => `${esc(rv.decision)} by ${esc(rv.actor)}`).join(' | ')}</div>` : ''}
                              ${!v.current ? `<div><button type="button" class="btn btn-sm" onclick="TB.modules.automation.restoreVersion(${Number(active.id)}, ${Number(v.id)})">Restore as new unapproved version</button></div>` : ''}
                              <pre class="pre-box">${esc(v.content)}</pre>
                            </div>
                          </details>`).join('')}
                      </div>` : '<div class="empty-state">Loading immutable versions…</div>'}
                  </div>
                </div>
              ` : '<div class="card-body empty-state">Select a script to inspect in Automation Studio.</div>'}
            </div>
          </div>
        </div>`;
    },

    onFilter() {
      state.filters.scriptSearch = document.getElementById('auto-search')?.value || '';
      state.filters.scriptScope = document.getElementById('auto-scope')?.value || 'scoped';
      state.filters.scriptStatus = document.getElementById('auto-status')?.value || '';
      TB.renderActiveModule();
    },

    select(id) {
      state.selectedScriptId = Number(id);
      if (!this.versionsCache[id]) this.loadVersions(id);
      TB.renderActiveModule();
    },

    async evaluateAll() {
      try {
        showToast('Running read-only 13-gate evaluation across scoped versions…');
        await api('/api/dashboard/scripts/evaluate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ use_llm: true }) }, 'eval-all');
        await refreshAll(false);
        showToast('Read-only quality evaluation completed.');
      } catch (err) {
        showToast(`Evaluation failed: ${err.message}`, true);
      }
    },

    async validateCurrent(scriptId, versionId, hash) {
      const auth = await confirmOperator({ title: 'Validate Current Script Version', summary: `Run static TypeScript validation for Script #${scriptId} (Version ID ${versionId}).`, operatorLabel: 'Authorized Script Operator ID', tokenLabel: 'Script Operator Token' });
      if (!auth) return;
      try {
        const res = await api(`/api/dashboard/scripts/${scriptId}/validate`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, version_id: versionId, content_hash: hash }),
        }, `val-${scriptId}`);
        delete this.versionsCache[scriptId];
        await refreshAll(false);
        showToast(`Validation status: ${res.status} (Approval: ${res.approval_status})`);
      } catch (err) {
        showToast(`Validation failed: ${err.message}`, true);
      }
    },

    async requestRegeneration(scriptId, versionId, hash) {
      const auth = await confirmOperator({ title: 'Request Script Regeneration', summary: `Record a regeneration request for Script #${scriptId} without altering existing immutable history.`, requireReason: true, operatorLabel: 'Authorized Script Reviewer ID', tokenLabel: 'Script Reviewer Token' });
      if (!auth) return;
      try {
        const res = await api(`/api/dashboard/scripts/${scriptId}/review`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, confirm: true, version_id: versionId, content_hash: hash, action: 'REQUEST_REGENERATION', reason: auth.reason }),
        }, `regen-${scriptId}`);
        await refreshAll(false);
        showToast(`Script status updated: ${res.status}`);
      } catch (err) {
        showToast(`Request failed: ${err.message}`, true);
      }
    },

    async restoreVersion(scriptId, versionId) {
      const auth = await confirmOperator({ title: 'Restore Historical Version', summary: `Restore Version ID ${versionId} of Script #${scriptId} as a new unapproved MANUAL_REVIEW snapshot requiring fresh validation and approval.`, requireReason: true, operatorLabel: 'Authorized Script Operator ID', tokenLabel: 'Script Operator Token' });
      if (!auth) return;
      try {
        const res = await api(`/api/dashboard/scripts/${scriptId}/versions/${versionId}/restore`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Script-Approver-Token': auth.token },
          body: JSON.stringify({ operator_id: auth.operator_id, confirm: true, reason: auth.reason }),
        }, `restore-${scriptId}`);
        delete this.versionsCache[scriptId];
        await refreshAll(false);
        showToast(`Restored as new Version ID ${res.version_id} (${res.approval_status}).`);
      } catch (err) {
        showToast(`Restoration failed: ${err.message}`, true);
      }
    },

    async compareLatest(scriptId, leftId, rightId) {
      const target = document.getElementById('studio-version-diff');
      if (!target) return;
      target.innerHTML = '<div class="xs muted">Computing unified diff…</div>';
      try {
        const res = await api(`/api/dashboard/scripts/${scriptId}/versions/compare?left=${leftId}&right=${rightId}`);
        target.innerHTML = `<pre class="pre-box" style="margin-bottom:10px">${esc(res.identical ? 'No source differences.' : res.diff)}</pre>`;
      } catch (err) {
        target.innerHTML = `<div class="alert alert-danger">${esc(err.message)}</div>`;
      }
    },
  });
})();
