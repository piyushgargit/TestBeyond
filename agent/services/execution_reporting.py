"""Evidence-based summaries; never infer selected or historical script versions."""
from collections import Counter

from agent.database import BugMapping, ExecutionRun, FailureAnalysis, TestCase, TestExecutionResult, UserStory
from agent.services.application_context import load_application_context


def _previous_comparable_comparison(db, run, mapped_rows):
    """Compare exact (test_case_id, script_version_id) pairs against the prior completed run."""
    query = db.query(ExecutionRun).filter(
        ExecutionRun.id < run.id,
        ExecutionRun.execution_type == run.execution_type,
        ExecutionRun.status.in_(("Passed", "Failed")),
    )
    if run.execution_type != "REGRESSION" and run.story_id is not None:
        query = query.filter(ExecutionRun.story_id == run.story_id)
    previous = query.order_by(ExecutionRun.id.desc()).first()
    if not previous:
        return None
    prev_rows = db.query(TestExecutionResult).filter_by(execution_run_id=previous.id).all()

    def status_map(items):
        mapping = {}
        for item in items:
            if item.test_case_id is None or item.script_version_id is None:
                continue
            key = (item.test_case_id, item.script_version_id)
            prior = mapping.get(key)
            if prior is None or item.status in ("Failed", "Timed Out"):
                mapping[key] = item.status
        return mapping

    before = status_map(prev_rows)
    after = status_map(mapped_rows)
    newly_failed, fixed, persistent = [], [], []
    for case_id, version_id in sorted(set(before) & set(after)):
        old, new = before[(case_id, version_id)], after[(case_id, version_id)]
        old_failed = old in ("Failed", "Timed Out")
        new_failed = new in ("Failed", "Timed Out")
        case = db.get(TestCase, case_id)
        entry = {
            "test_case_id": case_id,
            "script_version_id": version_id,
            "ado_test_case_id": case.ado_test_case_id if case else None,
            "title": case.title if case else None,
        }
        if old == "Passed" and new_failed:
            newly_failed.append(entry)
        elif old_failed and new == "Passed":
            fixed.append(entry)
        elif old_failed and new_failed:
            persistent.append(entry)
    return {
        "previous_run_id": previous.id,
        "compared_exact_pairs": len(set(before) & set(after)),
        "newly_failed": newly_failed,
        "fixed": fixed,
        "persistent_failures": persistent,
    }


def summarize_execution(db, run):
    query=db.query(TestCase)
    if run.execution_type=='REGRESSION':
        scope=load_application_context().get('regression_story_ids', [])
        if not isinstance(scope,list) or not scope or any(type(item) is not int for item in scope):
            return {'available':False,'reason':'Regression application scope is not configured.'}
        query=query.filter(TestCase.story_id.in_(scope))
    elif run.story_id is not None:
        query=query.filter(TestCase.story_id==run.story_id)
    else:
        return {'available':False,'reason':'Execution scope is not recorded.'}
    cases=query.all(); rows=db.query(TestExecutionResult).filter_by(execution_run_id=run.id).all()
    by_id={case.id:case for case in cases}
    # Legacy parsers sometimes assigned several different results to one case.
    # Without an exact version link, the stored case association is not proof.
    mapped_rows=[row for row in rows if row.script_version_id is not None]
    unknown_mappings=len(rows)-len(mapped_rows)
    executed={row.test_case_id for row in mapped_rows if row.test_case_id in by_id and row.status in ('Passed','Failed','Timed Out')}
    counts=Counter(row.status for row in rows)
    failed_total = counts['Failed'] + counts['Timed Out']
    pass_rate = round(100 * counts['Passed'] / (counts['Passed'] + failed_total), 2) if (counts['Passed'] + failed_total) else None

    result_ids = [row.id for row in rows if row.id is not None]
    analyses = db.query(FailureAnalysis).filter(FailureAnalysis.result_id.in_(result_ids)).all() if result_ids else []
    category_counts = Counter(a.category for a in analyses)
    failure_breakdown = {
        'application_defects': category_counts.get('Application defect', 0),
        'automation_failures': (
            category_counts.get('Locator issue', 0)
            + category_counts.get('Automation defect', 0)
            + category_counts.get('Test-data issue', 0)
            + category_counts.get('Flaky test', 0)
        ),
        'environment_issues': (
            category_counts.get('Network or infrastructure issue', 0)
            + category_counts.get('Environment failure', 0)
            + category_counts.get('Authentication issue', 0)
        ),
        'unknown_failures': category_counts.get('Unknown failure', 0),
        'categories': dict(category_counts),
    }
    pending_defects = db.query(BugMapping).filter_by(execution_run_id=run.id, status='PENDING_APPROVAL').count() if run.id is not None else 0
    comparison = _previous_comparable_comparison(db, run, mapped_rows) if run.id is not None else None

    modules=[]
    for story_id in sorted({case.story_id for case in cases}):
        case_ids={case.id for case in cases if case.story_id==story_id}
        story=db.get(UserStory,story_id)
        module_rows=[row for row in mapped_rows if row.test_case_id in case_ids]
        module_executed=len(case_ids & executed)
        modules.append({'story_id':story_id,'title':story.title if story else None,'applicable_cases':len(case_ids),
                        'executed_cases':module_executed,'unverified_cases':len(case_ids)-module_executed,
                        'unexecuted_cases':None if unknown_mappings else len(case_ids)-module_executed,
                        'passed_tests':sum(row.status=='Passed' for row in module_rows),
                        'failed_tests':sum(row.status in ('Failed','Timed Out') for row in module_rows)})
    total=len(cases); covered=len(executed); coverage=round(100*covered/total,2) if total else None
    complete=bool(total and covered==total and not unknown_mappings and run.status=='Passed' and not counts['Skipped'] and not counts['Blocked'])
    selected_cases = getattr(run, 'selected_cases', None)

    remaining_risks = []
    if failed_total:
        remaining_risks.append(f"{failed_total} test(s) failed or timed out.")
    if pending_defects:
        remaining_risks.append(f"{pending_defects} defect proposal(s) await human approval.")
    if unknown_mappings:
        remaining_risks.append(f"{unknown_mappings} historical result(s) lack exact script-version links.")
    if not unknown_mappings and total - covered > 0:
        remaining_risks.append(f"{total - covered} of {total} tracked case(s) were not executed in this run.")
    if counts['Skipped'] or counts['Blocked']:
        remaining_risks.append(f"{counts['Skipped']} skipped and {counts['Blocked']} blocked test(s) provide no pass evidence.")

    selection_note = (
        f"{selected_cases} case(s) were selected from authorized scripts."
        if selected_cases is not None
        else "The original selection is unavailable unless separately recorded."
    )
    pass_rate_note = f" Pass rate: {pass_rate}%." if pass_rate is not None else ""
    duration_note = f" Duration: {run.duration_ms} ms." if run.duration_ms is not None else ""
    message=(f"Recorded {len(rows)} test results: {counts['Passed']} passed, "
             f"{failed_total} failed or timed out, {counts['Skipped']} skipped and {counts['Blocked']} blocked.{pass_rate_note}{duration_note} "
             f"{covered} of {total} tracked cases have a verified version-linked execution; {total-covered} lack one. "
             f"{unknown_mappings} results have no version linkage and are excluded from case coverage. "
             + selection_note)
    failure_summary = (
        f"Failure classification: {failure_breakdown['application_defects']} application defect(s), "
        f"{failure_breakdown['automation_failures']} automation/locator/data issue(s), "
        f"{failure_breakdown['environment_issues']} network/environment/auth issue(s), "
        f"{failure_breakdown['unknown_failures']} unknown failure(s)."
        if analyses else None
    )
    comparison_summary = (
        f"Compared with Run #{comparison['previous_run_id']} ({comparison['compared_exact_pairs']} matching case/version pairs): "
        f"{len(comparison['newly_failed'])} newly failed, {len(comparison['fixed'])} fixed, {len(comparison['persistent_failures'])} persistent failure(s)."
        if comparison else None
    )
    risks_summary = ("Remaining risks: " + " ".join(remaining_risks)) if remaining_risks else None

    return {'available':True,'applicable_cases':total,'selected_cases':selected_cases,'executed_cases':covered,
            'unexecuted_cases':None if unknown_mappings else total-covered,'unverified_cases':total-covered,
            'coverage_percent':None if unknown_mappings else coverage,'verified_coverage_percent':coverage,'result_count':len(rows),
            'unverified_mapping_results':unknown_mappings,
            'passed_tests':counts['Passed'],'failed_tests':failed_total,
            'skipped_tests':counts['Skipped'],'blocked_tests':counts['Blocked'],
            'pass_rate':pass_rate,'duration_ms':run.duration_ms,
            'failure_breakdown':failure_breakdown,'pending_defect_proposals':pending_defects,
            'comparison':comparison,'remaining_risks':remaining_risks,
            'release_readiness':'READY_FOR_HUMAN_SIGN_OFF' if complete else 'HOLD_FOR_REVIEW',
            'failure_summary':failure_summary,'comparison_summary':comparison_summary,'risks_summary':risks_summary,
            'modules':modules,
            'explanation':message,'explanation_source':'deterministic',
            'recommendation':'Evidence is complete for the tracked scope; human sign-off is still required.' if complete else
                             'Do not recommend sign-off until failures and unexecuted coverage are reviewed.'}
