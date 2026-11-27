/* TestBeyond Core Router, State, Icons, Dialogs, and Utilities */
(function () {
  const ICONS = {
    'layout-dashboard': '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
    'book-open': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    'list-checks': '<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8"/><path d="M13 12h8"/><path d="M13 18h8"/>',
    'code-2': '<path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/>',
    'play-square': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="m10 8 6 4-6 4V8z"/>',
    'activity': '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    'bug': '<path d="m8 2 1.88 1.88"/><path d="M14.12 3.88 16 2"/><path d="M9 7.13v-1a3.003 3.003 0 1 1 6 0v1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/><path d="M6.53 9C4.6 8.8 3 7.1 3 5"/><path d="M6 13H2"/><path d="M3 21c0-2.1 1.7-3.9 3.8-4"/><path d="M20.97 5c0 2.1-1.6 3.8-3.5 4"/><path d="M22 13h-4"/><path d="M17.2 17c2.1.1 3.8 1.9 3.8 4"/>',
    'shield-check': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><path d="m9 12 2 2 4-4"/>',
    'bar-chart-3': '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    'bell': '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    'settings': '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    'panel-left': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/>',
    'refresh-cw': '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    'external-link': '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    'copy': '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'play': '<polygon points="6 3 20 12 6 21 6 3"/>',
  };

  const ROUTE_META = {
    overview: { title: 'Overview', group: 'Workspace' },
    stories: { title: 'User Stories', group: 'Workspace' },
    cases: { title: 'Test Cases', group: 'Workspace' },
    automation: { title: 'Automation Studio', group: 'Workspace' },
    workspace: { title: 'Story Workspace', group: 'Quality Operations' },
    executions: { title: 'Execution Center', group: 'Quality Operations' },
    defects: { title: 'Defect Management', group: 'Quality Operations' },
    approvals: { title: 'Approval Center', group: 'Quality Operations' },
    analytics: { title: 'Reports & Analytics', group: 'Insights' },
    notifications: { title: 'Notifications', group: 'Insights' },
    settings: { title: 'Settings', group: 'Configuration' },
  };

  const state = {
    route: 'overview',
    param: null,
    loading: true,
    busyKeys: new Set(),
    stats: {},
    stories: [],
    testCases: [],
    scriptReviews: [],
    executions: [],
    defects: [],
    failures: [],
    notifications: [],
    unreadCount: 0,
    policy: { mode: 'MANUAL', operator: null },
    eligibility: null,
    status: {},
    llmConfigs: [],
    // Module-local UI state
    selectedStoryId: null,
    storyDetailsCache: {},
    selectedCaseId: null,
    selectedScriptId: null,
    selectedExecutionId: null,
    executionDetailsCache: {},
    selectedDefectId: null,
    workspaceTab: 'cases',
    workspaceSelectedCaseIds: new Set(),
    workspaceActiveRunId: null,
    liveAdoMetadata: {},
    liveAdoFetchedAt: null,
    liveAdoError: null,
    reqExpanded: {},
    defectTab: 'proposals',
    approvalTab: 'scripts',
    settingsTab: 'environment',
    filters: {
      storySearch: '',
      storyCol: '',
      caseSearch: '',
      caseStory: '',
      caseFeasibility: '',
      caseApproval: '',
      caseResult: '',
      scriptSearch: '',
      scriptScope: 'scoped',
      scriptStatus: '',
      execSearch: '',
      execType: '',
      execStatus: '',
      notifType: '',
      notifUnreadOnly: false,
      notifShowAll: false,
    },
  };

  const modules = {};

  function esc(val) {
    if (val === null || val === undefined) return '';
    return String(val)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function icon(name, size = 16) {
    const body = ICONS[name] || ICONS['activity'];
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  }

  function hydrateIcons() {
    document.querySelectorAll('[data-icon]').forEach((el) => {
      el.innerHTML = icon(el.getAttribute('data-icon'), 16);
    });
  }

  function fmtDate(iso) {
    if (!iso) return 'N/A';
    try { return new Date(iso).toLocaleString(); } catch (_) { return String(iso); }
  }

  function fmtDuration(ms) {
    if (ms === null || ms === undefined) return 'N/A';
    const n = Number(ms);
    if (!Number.isFinite(n)) return 'N/A';
    return n >= 1000 ? `${(n / 1000).toFixed(2)} s` : `${n} ms`;
  }

  function statusBadge(status) {
    const s = String(status || 'Unknown');
    const upper = s.toUpperCase();
    let cls = 'badge';
    if (['PASSED', 'APPROVED', 'CREATED', 'VALIDATED', 'ELIGIBLE_FOR_POLICY_APPROVAL', 'AUTOMATION READY', 'AUTOMATION_READY', 'READY_FOR_HUMAN_SIGN_OFF'].includes(upper)) {
      cls = 'badge badge-success';
    } else if (['FAILED', 'TIMED OUT', 'BLOCKED', 'REJECTED', 'INFRASTRUCTURE ERROR', 'CREATE_REJECTED'].includes(upper)) {
      cls = 'badge badge-danger';
    } else if (['MANUAL_REVIEW', 'HUMAN_REVIEW_REQUIRED', 'PENDING_APPROVAL', 'DEFERRED', 'UNVERIFIED', 'PENDING', 'QUEUED', 'RUNNING', 'HOLD_FOR_REVIEW', 'APPROVED_CREATING', 'CREATE_SENT'].includes(upper)) {
      cls = 'badge badge-warning';
    } else if (['INTELLIGENT', 'AUTONOMOUS', 'STORY', 'REGRESSION', 'RERUN', 'MANUAL', 'POLICY', 'HUMAN', 'CASES_CREATED'].includes(upper)) {
      cls = 'badge badge-indigo';
    }
    return `<span class="${cls}">${esc(s)}</span>`;
  }

  function renderCodeViewer(source, idPrefix = 'code') {
    const text = source || '// No source recorded.';
    const lines = text.split('\n');
    const kwRe = /\b(import|from|export|const|let|var|async|await|function|return|try|finally|catch|if|else|for|of|new|throw|true|false|null)\b/g;
    const highlightLine = (raw) => {
      const escaped = esc(raw);
      if (/^\s*\/\//.test(raw) || /^\s*\*/.test(raw) || /^\s*\/\*/.test(raw)) {
        return `<span class="tok-cm">${escaped}</span>`;
      }
      return escaped
        .replace(/(&#039;[^&#]*&#039;|&quot;[^&]*&quot;|`[^`]*`)/g, '<span class="tok-str">$1</span>')
        .replace(kwRe, '<span class="tok-kw">$1</span>')
        .replace(/\b(\d+)\b/g, '<span class="tok-num">$1</span>');
    };
    const rows = lines.map((ln, idx) => `<li><span class="code-ln">${idx + 1}</span><span class="code-txt">${highlightLine(ln)}</span></li>`).join('');
    const copyId = `${idPrefix}-${Math.random().toString(36).slice(2, 8)}`;
    window.__tbCodeCache = window.__tbCodeCache || {};
    window.__tbCodeCache[copyId] = text;
    return `
      <div class="stack-sm">
        <div class="row-between">
          <span class="xs muted">${lines.length} lines · TypeScript Playwright</span>
          <button type="button" class="btn btn-sm" onclick="TB.copyCode('${copyId}', this)">${icon('copy', 13)} Copy source</button>
        </div>
        <div class="code-viewer"><ol class="code-lines">${rows}</ol></div>
      </div>`;
  }

  async function copyCode(key, btn) {
    const text = (window.__tbCodeCache || {})[key] || '';
    try {
      await navigator.clipboard.writeText(text);
      if (btn) {
        const orig = btn.innerHTML;
        btn.innerHTML = `${icon('check', 13)} Copied`;
        setTimeout(() => { btn.innerHTML = orig; }, 1500);
      }
    } catch (_) {
      showToast('Clipboard copy is unavailable in this browser context.', true);
    }
  }

  function showToast(msg, isError = false) {
    if (isError) {
      document.getElementById('global-error-text').textContent = msg;
      document.getElementById('global-error-banner').classList.remove('hidden');
      return;
    }
    const toast = document.getElementById('global-toast');
    document.getElementById('global-toast-text').textContent = msg;
    toast.classList.remove('hidden');
    clearTimeout(window.__tbToastTimer);
    window.__tbToastTimer = setTimeout(() => toast.classList.add('hidden'), 5000);
  }

  async function api(url, options = {}, lockKey = null) {
    if (lockKey && state.busyKeys.has(lockKey)) {
      throw new Error('Request already in progress.');
    }
    if (lockKey) state.busyKeys.add(lockKey);
    try {
      const res = await fetch(url, options);
      const isJson = (res.headers.get('content-type') || '').includes('application/json');
      const data = isJson ? await res.json() : await res.text();
      if (!res.ok) {
        const errText = (data && typeof data === 'object' && data.error) ? data.error : `HTTP ${res.status}`;
        throw new Error(errText);
      }
      return data;
    } finally {
      if (lockKey) state.busyKeys.delete(lockKey);
    }
  }

  function confirmOperator({ title, summary, requireReason = false, reasonPlaceholder = 'Enter audit reason', confirmLabel = 'I confirm this governed action.', operatorLabel = 'Authorized Operator ID', tokenLabel = 'Operator Token' }) {
    const dialog = document.getElementById('operator-dialog');
    if (dialog.open) return Promise.resolve(null);

    document.getElementById('op-dialog-title').textContent = title || 'Operator Authorization';
    document.getElementById('op-dialog-summary').textContent = summary || '';
    const reasonWrap = document.getElementById('op-reason-wrap');
    const reasonInput = document.getElementById('op-reason-input');
    const idInput = document.getElementById('op-id-input');
    const tokenInput = document.getElementById('op-token-input');
    const confirmCheck = document.getElementById('op-confirm-check');
    const errEl = document.getElementById('op-dialog-error');

    document.querySelector('label[for="op-id-input"]').textContent = operatorLabel;
    document.querySelector('label[for="op-token-input"]').textContent = tokenLabel;
    document.getElementById('op-confirm-label').textContent = confirmLabel;
    reasonWrap.classList.toggle('hidden', !requireReason);
    reasonInput.placeholder = reasonPlaceholder;
    reasonInput.value = '';
    idInput.value = '';
    tokenInput.value = '';
    confirmCheck.checked = false;
    errEl.classList.add('hidden');
    errEl.textContent = '';

    return new Promise((resolve) => {
      const form = document.getElementById('operator-dialog-form');
      const cancelBtn = document.getElementById('op-dialog-cancel');
      const closeBtn = document.getElementById('op-dialog-close');

      const cleanup = (val) => {
        form.removeEventListener('submit', onSubmit);
        cancelBtn.removeEventListener('click', onCancel);
        closeBtn.removeEventListener('click', onCancel);
        dialog.removeEventListener('cancel', onEsc);
        if (dialog.open) dialog.close();
        reasonInput.value = '';
        idInput.value = '';
        tokenInput.value = '';
        resolve(val);
      };

      const onSubmit = (e) => {
        e.preventDefault();
        const opId = idInput.value.trim();
        const token = tokenInput.value;
        const reason = reasonInput.value.trim();
        if (!opId) { errEl.textContent = 'Operator ID is required.'; errEl.classList.remove('hidden'); return; }
        if (!token) { errEl.textContent = 'Operator token is required.'; errEl.classList.remove('hidden'); return; }
        if (requireReason && !reason) { errEl.textContent = 'A justification reason is required.'; errEl.classList.remove('hidden'); return; }
        if (!confirmCheck.checked) { errEl.textContent = 'Explicit confirmation checkbox is required.'; errEl.classList.remove('hidden'); return; }
        cleanup({ operator_id: opId, token, reason, confirm: true });
      };
      const onCancel = () => cleanup(null);
      const onEsc = (e) => { e.preventDefault(); cleanup(null); };

      form.addEventListener('submit', onSubmit);
      cancelBtn.addEventListener('click', onCancel);
      closeBtn.addEventListener('click', onCancel);
      dialog.addEventListener('cancel', onEsc);
      dialog.showModal();
      (requireReason ? reasonInput : idInput).focus();
    });
  }

  function isScriptInScope(scriptRow) {
    if (typeof scriptRow?.in_execution_scope === 'boolean') return scriptRow.in_execution_scope;
    const scopeIds = state.status?.regression_story_ids || [];
    if (!scopeIds.length) return true;
    return scopeIds.includes(Number(scriptRow?.story_id));
  }

  function formatRunOutcomeMeta(run) {
    if (!run) return '';
    const tot = Number(run.total_tests || 0);
    const p = Number(run.passed_tests || 0);
    const f = Number(run.failed_tests || 0);
    if (tot === 0 && p === 0 && f === 0) {
      return `0 executed tests (${run.status || 'No tests ran'} — setup/blocked, no test failures)`;
    }
    return `${p} passed · ${f} failed · ${fmtDuration(run.duration_ms)}`;
  }

  function storySyncSummary(storySummary, detailStory = null) {
    const base = detailStory || storySummary || {};
    const id = Number(base.work_item_id);
    const live = state.liveAdoMetadata?.[id] || base.live_ado || storySummary?.live_ado || null;
    const syncedCol = base.board_column || storySummary?.board_column || 'N/A';
    const syncedState = base.state || storySummary?.state || 'N/A';
    const syncedRev = base.last_processed_rev ?? storySummary?.last_processed_rev ?? 0;
    const syncedAt = base.last_synced_at || storySummary?.last_synced_at || base.updated_at || storySummary?.updated_at || null;

    const liveCol = live?.board_column || null;
    const liveState = live?.state || null;
    const liveRev = live?.rev ?? null;
    const liveChanged = live?.changed_date || null;
    const liveFetched = live?.fetched_at || state.liveAdoFetchedAt || null;

    const hasDiff = Boolean(
      live && (
        (liveCol && liveCol !== syncedCol) ||
        (liveState && liveState !== syncedState) ||
        (liveRev != null && Number(liveRev) !== Number(syncedRev))
      )
    );

    const stage = base.current_stage || storySummary?.current_stage || 'TRACKED';
    const stageLabel = base.stage_label || storySummary?.stage_label || stage;
    const stageHistorical = Boolean(base.stage_is_historical ?? storySummary?.stage_is_historical ?? true);

    return {
      syncedCol,
      syncedState,
      syncedRev,
      syncedAt,
      latestWebhookRev: base.latest_webhook_rev ?? storySummary?.latest_webhook_rev ?? null,
      latestWebhookCol: base.latest_webhook_column ?? storySummary?.latest_webhook_column ?? null,
      latestWebhookAt: base.latest_webhook_at ?? storySummary?.latest_webhook_at ?? null,
      live,
      liveCol,
      liveState,
      liveRev,
      liveChanged,
      liveFetched,
      hasDiff,
      stage,
      stageLabel,
      stageHistorical,
    };
  }

  function renderRequirementText(rawText, key, emptyFallback = 'No requirement content persisted.') {
    const clean = String(rawText || '').trim();
    if (!clean) return `<div class="req-prose muted">${esc(emptyFallback)}</div>`;

    const KNOWN_HEADINGS = new Set([
      'business objective',
      'preconditions',
      'functional requirements and business rules',
      'acceptance criteria (given / when / then)',
      'acceptance criteria',
      'test data examples',
      'test data',
      'expected business outcome',
      'scope',
      'notes',
    ]);

    const rawLines = clean.split(/\r?\n/);
    const blocks = [];
    let currentList = [];
    const flushList = () => {
      if (currentList.length) {
        blocks.push(`<ul class="req-ul">${currentList.map((item) => `<li>${esc(item)}</li>`).join('')}</ul>`);
        currentList = [];
      }
    };

    rawLines.forEach((line) => {
      const ln = line.trim();
      if (!ln) {
        flushList();
        return;
      }
      const bulletMatch = ln.match(/^(?:•|-|\*)\s+(.*)$/);
      if (bulletMatch) {
        currentList.push(bulletMatch[1]);
        return;
      }
      flushList();
      const lower = ln.toLowerCase();
      const isHeading = KNOWN_HEADINGS.has(lower) || (ln.length <= 68 && ln.endsWith(':') && !/\s{2,}/.test(ln));
      if (isHeading) {
        blocks.push(`<h4 class="req-heading">${esc(ln)}</h4>`);
      } else {
        blocks.push(`<p class="req-p">${esc(ln)}</p>`);
      }
    });
    flushList();

    const nonEmptyCount = rawLines.filter((l) => l.trim()).length;
    const isLong = clean.length > 620 || nonEmptyCount > 10;
    const expanded = Boolean(state.reqExpanded[key]);
    const visibleBlocks = isLong && !expanded ? blocks.slice(0, 6) : blocks;

    return `
      <div class="req-prose">
        ${visibleBlocks.join('')}
        ${isLong ? `
          <div class="req-toggle-bar">
            <span class="xs muted">${expanded ? `Showing all ${nonEmptyCount} lines` : `Showing summary preview (${blocks.length - visibleBlocks.length} more section(s) preserved verbatim)`}</span>
            <button type="button" class="btn btn-sm" onclick="TB.toggleReqExpand('${esc(key)}')">${expanded ? 'Collapse requirement' : 'Show full requirement'}</button>
          </div>` : ''}
      </div>`;
  }

  function toggleReqExpand(key) {
    state.reqExpanded[key] = !state.reqExpanded[key];
    renderActiveModule();
  }

  function parseHash() {
    const raw = (window.location.hash || '#/overview').replace(/^#\/?/, '');
    const parts = raw.split('/').filter(Boolean);
    const route = ROUTE_META[parts[0]] ? parts[0] : 'overview';
    const param = parts[1] ? Number(parts[1]) || parts[1] : null;
    const subParam = parts[2] || null;
    return { route, param, subParam };
  }

  function navigate(route, param = null, subParam = null) {
    let targetHash = `#/${route}`;
    if (param != null) targetHash += `/${param}`;
    if (subParam != null) targetHash += `/${subParam}`;
    if (window.location.hash !== targetHash) {
      window.location.hash = targetHash;
    } else {
      handleRouteChange();
    }
  }

  function handleRouteChange() {
    const { route, param, subParam } = parseHash();
    state.route = route;
    state.param = param;
    if (route === 'workspace') {
      if (param) state.selectedStoryId = Number(param);
      const validTabs = ['details', 'cases', 'automation', 'history', 'defects'];
      state.workspaceTab = (subParam && validTabs.includes(subParam)) ? subParam : 'cases';
    }
    if (route === 'stories' && param) state.selectedStoryId = Number(param);
    if (route === 'cases' && param) state.selectedCaseId = Number(param);
    if (route === 'automation' && param) state.selectedScriptId = Number(param);
    if (route === 'executions' && param) state.selectedExecutionId = Number(param);
    if (route === 'defects' && param) state.selectedDefectId = Number(param);
    renderShellMeta();
    renderActiveModule();
    if (route === 'workspace' && state.selectedStoryId) {
      modules.workspace?.ensureStoryLoaded(state.selectedStoryId);
    } else if (route === 'stories' && state.selectedStoryId) {
      modules.stories?.ensureStoryLoaded(state.selectedStoryId);
    } else if (route === 'executions' && state.selectedExecutionId) {
      modules.executions?.loadExecution(state.selectedExecutionId);
    }
  }

  function renderShellMeta() {
    document.querySelectorAll('.nav-item[data-route]').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-route') === state.route);
    });
    const meta = ROUTE_META[state.route] || ROUTE_META.overview;
    const titleEl = document.getElementById('topbar-page-title');
    const subEl = document.getElementById('topbar-breadcrumb-sub');
    let title = meta.title;
    if (state.route === 'workspace' && state.selectedStoryId) title = `Story Workspace · #${state.selectedStoryId}`;
    if (state.route === 'executions' && state.selectedExecutionId) title = `Execution Center · Run #${state.selectedExecutionId}`;
    titleEl.textContent = title;
    subEl.textContent = `TestBeyond · ${meta.group} · ${meta.title}`;

    const s = state.status || {};
    const envLabel = document.getElementById('top-env-label');
    if (envLabel) {
      envLabel.textContent = s.application_name ? `${s.application_name} (${s.test_environment || 'local'})` : (s.test_environment || 'unconfigured');
    }
    const polLabel = document.getElementById('top-policy-label');
    if (polLabel) polLabel.textContent = state.policy?.mode || 'MANUAL';

    const opChip = document.getElementById('top-operator-chip');
    const opLabel = document.getElementById('top-operator-label');
    if (opChip && opLabel) {
      const ready = Boolean(s.script_approver_configured && s.defect_approver_configured);
      opChip.className = `chip ${ready ? 'chip-success' : 'chip-warning'}`;
      opLabel.textContent = ready ? 'Operators Ready' : 'Approver Setup Needed';
    }

    const unreadBadge = document.getElementById('nav-unread-badge');
    const topUnread = document.getElementById('top-unread-count');
    if (unreadBadge) {
      unreadBadge.textContent = String(state.unreadCount || 0);
      unreadBadge.classList.toggle('hidden', !(state.unreadCount > 0));
    }
    if (topUnread) topUnread.textContent = String(state.unreadCount || 0);

    const pendingDefects = (state.defects || []).filter((d) => ['PENDING_APPROVAL', 'DEFERRED'].includes(d.status)).length;
    const defBadge = document.getElementById('nav-defects-badge');
    if (defBadge) {
      defBadge.textContent = String(pendingDefects);
      defBadge.classList.toggle('hidden', pendingDefects <= 0);
    }

    const pendingScripts = (state.scriptReviews || []).filter((r) => isScriptInScope(r) && r.authorization_status === 'MANUAL_REVIEW').length;
    const appBadge = document.getElementById('nav-approvals-badge');
    if (appBadge) {
      appBadge.textContent = String(pendingScripts);
      appBadge.classList.toggle('hidden', pendingScripts <= 0);
    }
  }

  function renderActiveModule() {
    const root = document.getElementById('module-root');
    if (!root) return;
    const mod = modules[state.route];
    if (mod && typeof mod.render === 'function') {
      mod.render(root);
    } else {
      root.innerHTML = '<div class="card"><div class="card-body empty-state">Module unavailable.</div></div>';
    }
  }

  async function refreshAll(manual = false) {
    try {
      const [
        stats,
        stories,
        testCases,
        scriptReviews,
        executions,
        defects,
        failures,
        notifications,
        unread,
        policy,
        eligibility,
        status,
        llmConfigs,
      ] = await Promise.all([
        api('/api/dashboard/stats'),
        api('/api/dashboard/stories'),
        api('/api/dashboard/test-cases'),
        api('/api/dashboard/script-reviews'),
        api('/api/dashboard/executions'),
        api('/api/dashboard/defects'),
        api('/api/dashboard/failures'),
        api('/api/dashboard/notifications'),
        api('/api/dashboard/notifications/unread-count'),
        api('/api/dashboard/settings/automation-policy'),
        api('/api/dashboard/settings/automation-policy/eligibility').catch(() => null),
        api('/api/dashboard/settings/status'),
        api('/api/dashboard/settings/llm'),
      ]);

      state.stats = stats || {};
      state.stories = Array.isArray(stories) ? stories : [];
      state.testCases = Array.isArray(testCases) ? testCases : [];
      state.scriptReviews = Array.isArray(scriptReviews) ? scriptReviews : [];
      state.executions = Array.isArray(executions) ? executions : [];
      state.defects = Array.isArray(defects) ? defects : [];
      state.failures = Array.isArray(failures) ? failures : [];
      state.notifications = Array.isArray(notifications) ? notifications : [];
      state.unreadCount = Number(unread?.unread || 0);
      state.policy = policy || { mode: 'MANUAL', operator: null };
      state.eligibility = eligibility;
      state.status = status || {};
      state.llmConfigs = Array.isArray(llmConfigs) ? llmConfigs : [];
      state.loading = false;

      if (!state.selectedStoryId && state.stories.length) {
        const story43 = state.stories.find((s) => Number(s.work_item_id) === 43);
        state.selectedStoryId = story43 ? 43 : state.stories[0].work_item_id;
      }
      if (!state.selectedScriptId && state.scriptReviews.length) {
        state.selectedScriptId = state.scriptReviews[0].id;
      }
      if (!state.selectedExecutionId && state.executions.length) {
        state.selectedExecutionId = state.executions[0].id;
      }
      if (!state.selectedDefectId && state.defects.length) {
        state.selectedDefectId = state.defects[0].id;
      }

      document.getElementById('global-error-banner').classList.add('hidden');
      renderShellMeta();
      renderActiveModule();
      refreshLiveAdoMetadata(false);
      schedulePolling();
      if (manual) showToast('Dashboard synchronized with live persisted records.');
    } catch (err) {
      state.loading = false;
      showToast(`Unable to refresh dashboard data: ${err.message || err}`, true);
    }
  }

  async function refreshLiveAdoMetadata(notify = true) {
    try {
      const res = await api('/api/dashboard/stories/live-metadata?refresh=1');
      state.liveAdoMetadata = res?.items || {};
      state.liveAdoFetchedAt = res?.fetched_at || null;
      state.liveAdoError = res?.error || null;
      if (['stories', 'workspace', 'overview'].includes(state.route)) {
        renderActiveModule();
      }
      if (notify) {
        showToast(res?.error ? res.error : 'Live Azure DevOps metadata refreshed (read-only).', Boolean(res?.error));
      }
    } catch (err) {
      if (notify) showToast(`Unable to fetch live Azure DevOps metadata: ${err.message}`, true);
    }
  }

  function schedulePolling() {
    clearTimeout(window.__tbPollTimer);
    const hasActive = (state.executions || []).some((r) => ['Queued', 'Running'].includes(r.status));
    const interval = hasActive ? 3500 : 25000;
    window.__tbPollTimer = setTimeout(async () => {
      await refreshAll(false);
      if (state.route === 'workspace' && state.selectedStoryId) {
        await modules.workspace?.ensureStoryLoaded(state.selectedStoryId, true);
      }
      if (state.route === 'executions' && state.selectedExecutionId) {
        await modules.executions?.loadExecution(state.selectedExecutionId, true);
      }
    }, interval);
  }

  function setTheme(theme) {
    const isLight = theme === 'light';
    document.body.classList.toggle('light-theme', isLight);
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.textContent = isLight ? 'Dark theme' : 'Light theme';
  }

  function toggleTheme() {
    const next = document.body.classList.contains('light-theme') ? 'dark' : 'light';
    localStorage.setItem('tb-theme', next);
    setTheme(next);
    if (state.route === 'settings') renderActiveModule();
  }

  function setSidebarCollapsed(collapsed) {
    const sidebar = document.getElementById('app-sidebar');
    const toggle = document.getElementById('sidebar-toggle');
    sidebar.classList.toggle('collapsed', collapsed);
    if (toggle) toggle.setAttribute('aria-expanded', String(!collapsed));
  }

  function toggleSidebar() {
    const sidebar = document.getElementById('app-sidebar');
    const next = !sidebar.classList.contains('collapsed');
    localStorage.setItem('tb-sidebar-collapsed', String(next));
    setSidebarCollapsed(next);
  }

  function registerModule(name, mod) {
    modules[name] = mod;
  }

  document.addEventListener('DOMContentLoaded', () => {
    hydrateIcons();
    setTheme(localStorage.getItem('tb-theme') || 'dark');
    setSidebarCollapsed(localStorage.getItem('tb-sidebar-collapsed') === 'true');
    document.querySelectorAll('.nav-item[data-route]').forEach((btn) => {
      btn.addEventListener('click', () => navigate(btn.getAttribute('data-route')));
    });
    window.addEventListener('hashchange', handleRouteChange);
    handleRouteChange();
    refreshAll(false);
  });

  window.TB = {
    state,
    modules,
    registerModule,
    esc,
    icon,
    fmtDate,
    fmtDuration,
    statusBadge,
    renderCodeViewer,
    copyCode,
    showToast,
    api,
    confirmOperator,
    navigate,
    refreshAll,
    refreshLiveAdoMetadata,
    isScriptInScope,
    formatRunOutcomeMeta,
    storySyncSummary,
    renderRequirementText,
    toggleReqExpand,
    setTheme,
    toggleTheme,
    setSidebarCollapsed,
    toggleSidebar,
    renderShellMeta,
    renderActiveModule,
  };
})();
