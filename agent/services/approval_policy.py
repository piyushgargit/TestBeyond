"""Deterministic policy evaluation; evaluation alone never authorizes a script."""
from dataclasses import dataclass
import hashlib
import re
from pathlib import Path

from agent.services.execution import validate_execution_target
from agent.services.failure_analysis import should_revoke_script_approval
from agent.database import AuditLog, ExecutionSetting, FailureAnalysis, GeneratedScript, ScriptQualityEvaluation, ScriptVersion, ScriptVersionApproval, ScriptVersionValidation, TestExecutionResult
from agent.services.script_versions import approve_current_version, shared_demo_safety_issue
from agent.config import BASE_DIR, settings
from agent.services.application_context import load_application_context
import json
from sqlalchemy import update

ATTESTATION_FIELDS = ('application_context_verified', 'acceptance_criteria_mapped',
                      'meaningful_assertions', 'approved_test_data', 'safe_operations')


def set_version_attestation(db, script, version_id, content_hash, actor, values, reason):
    """Record an explicit human review for one current version; never approve it."""
    if not actor or not isinstance(reason, str) or not reason.strip():
        raise ValueError('An operator and reason are required.')
    if type(version_id) is not int or version_id <= 0 or not isinstance(content_hash, str) or not re.fullmatch(r'[0-9a-f]{64}', content_hash):
        raise ValueError('A valid version ID and content hash are required.')
    if not isinstance(values, dict) or set(values) != set(ATTESTATION_FIELDS) or any(type(values[k]) is not bool for k in ATTESTATION_FIELDS):
        raise ValueError('Every attestation must be explicitly true or false.')
    db.flush()
    if db.bind.dialect.name == 'sqlite':
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script.id)
                   .values(id=GeneratedScript.id).execution_options(synchronize_session=False))
        db.refresh(script)
    version = db.get(ScriptVersion, version_id)
    if (not version or version.script_id != script.id or script.current_version_id != version_id
            or version.content_hash != content_hash or version.content != script.script_content
            or hashlib.sha256(version.content.encode('utf-8')).hexdigest() != content_hash):
        raise ValueError('The reviewed version is stale or modified.')
    key = f'approval_attestation:{version.id}:{content_hash}'
    row = db.get(ExecutionSetting, key)
    if row is None:
        row = ExecutionSetting(key=key)
        db.add(row)
    row.value = json.dumps({'values': values, 'operator': actor})
    db.add(AuditLog(work_item_id=script.story_id, stage='AUTOMATION_ATTESTATION', status='RECORDED',
                    message=json.dumps({'script_id': script.id, 'version_id': version.id, 'content_hash': content_hash,
                                        'operator': actor, 'reason': reason.strip(), 'values': values})))
    db.flush()
    if not all(values.values()):
        revoke_policy_approval_on_failure(db, version.id, reason='A required human attestation was withdrawn.')


@dataclass(frozen=True)
class ApprovalEvidence:
    source: str
    content_hash: str
    technical_validation: bool = False
    application_context_verified: bool = False
    acceptance_criteria_mapped: bool = False
    meaningful_assertions: bool = False
    approved_test_data: bool = False
    safe_operations: bool = False
    execution_evidence: bool = False
    unresolved_failures: bool = True
    test_base_url: str = ''
    test_environment: str = ''
    trusted_test_urls: str = ''


def evaluate_approval_policy(mode: str, evidence: ApprovalEvidence):
    """Return eligibility and reasons; a separate authorized policy must record any decision."""
    mode=(mode or '').strip().upper()
    if mode not in ('MANUAL','INTELLIGENT','AUTONOMOUS'):
        raise ValueError('Unknown approval policy mode')
    reasons=[]
    if hashlib.sha256(evidence.source.encode('utf-8')).hexdigest()!=evidence.content_hash:
        reasons.append('Source does not match the reviewed content hash.')
    issue=shared_demo_safety_issue(evidence.source)
    if issue:reasons.append(issue)
    required=(('technical_validation','Technical validation'),('application_context_verified','Application context'),
              ('acceptance_criteria_mapped','Acceptance criteria mapping'),('meaningful_assertions','Business assertions'),
              ('approved_test_data','Approved test data'),('safe_operations','Safe operations'),
              ('execution_evidence','Execution evidence'))
    for attribute,label in required:
        if getattr(evidence,attribute) is not True:reasons.append(f'{label} is missing or unverified.')
    if evidence.unresolved_failures is not False:reasons.append('Unresolved failures require review.')
    target_error=validate_execution_target(evidence.test_base_url,evidence.test_environment,evidence.trusted_test_urls)
    if target_error:reasons.append(target_error)
    if mode=='MANUAL':
        return {'decision':'MANUAL_REVIEW','eligible':not reasons,'reasons':['Manual policy requires explicit human approval.',*reasons]}
    if reasons:return {'decision':'MANUAL_REVIEW','eligible':False,'reasons':reasons}
    return {'decision':'ELIGIBLE_FOR_POLICY_AUTHORIZATION','eligible':True,
            'reasons':['All objective eligibility checks passed; authorization must be recorded separately.']}


def current_policy(db):
    """Missing, corrupt or unknown settings always mean manual review."""
    row=db.get(ExecutionSetting,'automation_approval_policy')
    try:data=json.loads(row.value) if row and row.value else {}
    except (TypeError,ValueError):data={}
    if not isinstance(data,dict) or data.get('mode') not in ('MANUAL','INTELLIGENT','AUTONOMOUS'):
        return {'mode':'MANUAL','operator':None}
    return {'mode':data['mode'],'operator':data.get('operator')}


def set_policy(db,mode,operator,reason):
    """Caller must authenticate an explicitly confirming human before calling."""
    mode=(mode or '').upper()
    if mode not in ('MANUAL','INTELLIGENT','AUTONOMOUS') or not operator or not reason.strip():
        raise ValueError('A valid mode, operator and reason are required.')
    previous=current_policy(db)['mode']
    row=db.get(ExecutionSetting,'automation_approval_policy')
    if not row:row=ExecutionSetting(key='automation_approval_policy');db.add(row)
    row.value=json.dumps({'mode':mode,'operator':operator})
    db.add(AuditLog(stage='AUTOMATION_POLICY_CHANGE',status=mode,
                    message=json.dumps({'from':previous,'to':mode,'operator':operator,'reason':reason.strip()})))


def apply_policy(db,script: GeneratedScript,evidence: ApprovalEvidence):
    """Evaluate trusted internal evidence; never authorize a stale or changed source."""
    db.flush()
    if db.bind.dialect.name=='sqlite':
        db.execute(update(GeneratedScript).where(GeneratedScript.id==script.id).values(id=GeneratedScript.id).execution_options(synchronize_session=False))
        db.refresh(script)
    policy=current_policy(db);version=db.get(ScriptVersion,script.current_version_id) if script.current_version_id else None
    try:
        root=settings.get_playwright_dir().resolve();path=settings.resolve_relocated_path(script.file_path,root=root)
        disk_matches=bool(path and root in path.parents and path.is_file() and path.read_text(encoding='utf-8')==evidence.source)
    except (OSError,UnicodeError):disk_matches=False
    if script.approval_status=='REJECTED':
        result={'decision':'MANUAL_REVIEW','eligible':False,'reasons':['A human-rejected script requires human review.']}
    elif not version or version.script_id!=script.id or version.content!=script.script_content or evidence.source!=version.content or evidence.content_hash!=version.content_hash or not disk_matches:
        result={'decision':'MANUAL_REVIEW','eligible':False,'reasons':['Current version and reviewed source do not match.']}
    else:
        result=evaluate_approval_policy(policy['mode'],evidence)
    if result['decision']=='ELIGIBLE_FOR_POLICY_AUTHORIZATION':
        # The same version-specific validation and stale-session lock used for
        # human approval remains mandatory for policy authorization.
        approve_current_version(db,script,version.id,version.content_hash,'policy:'+policy['mode'])
        result={**result,'decision':'APPROVED_BY_POLICY'}
    db.add(AuditLog(work_item_id=script.story_id,stage='AUTOMATION_POLICY_DECISION',status=result['decision'],
        message=json.dumps({'script_id':script.id,'version_id':version.id if version else None,
            'content_hash':version.content_hash if version else None,'mode':policy['mode'],
            'policy_operator':policy['operator'],'reasons':result['reasons'],
            'evidence':{key:getattr(evidence,key) for key in ('technical_validation','application_context_verified',
                'acceptance_criteria_mapped','meaningful_assertions','approved_test_data','safe_operations',
                'execution_evidence','unresolved_failures')}})))
    return result


def collect_policy_evidence(db,script):
    """Derive evidence from version records and explicit administrator context attestations."""
    version=db.get(ScriptVersion,script.current_version_id) if script.current_version_id else None
    if not version:return ApprovalEvidence(source=script.script_content,content_hash='')
    records=(db.query(ScriptVersionValidation).filter_by(version_id=version.id).order_by(ScriptVersionValidation.id.desc()).all())
    latest=records[0] if records else None
    validation_status=latest.status if latest else version.validation_status
    evidence_text=latest.evidence if latest else version.validation_evidence
    try:details=json.loads(evidence_text or '{}')
    except (TypeError,ValueError):details={}
    if not isinstance(details,dict):details={}
    checks=(details.get('static_validation_at_generation') or {}).get('checks') or details.get('checks') or {}
    if not isinstance(checks,dict):checks={}
    technical=(validation_status=='VALIDATED' and checks.get('structural_checks')=='passed'
               and checks.get('typescript_compilation')=='passed')
    context=load_application_context();attestations=context.get('approval_attestations',{})
    attestation=attestations.get(version.content_hash,{}) if isinstance(attestations,dict) else {}
    if not isinstance(attestation,dict):attestation={}
    recorded=db.get(ExecutionSetting,f'approval_attestation:{version.id}:{version.content_hash}')
    if recorded:
        try: stored=json.loads(recorded.value or '{}')
        except (TypeError,ValueError): stored={}
        attestation=stored.get('values',{}) if isinstance(stored,dict) else {}
        if not isinstance(attestation,dict):attestation={}
    passed=db.query(TestExecutionResult).filter_by(script_version_id=version.id,status='Passed').first() is not None
    if not passed:
        for record in records:
            try:document=json.loads(record.evidence or '{}')
            except (TypeError,ValueError):continue
            proof=document.get('isolated_chromium',{}) if isinstance(document,dict) else {}
            if _verified_isolated_report(proof,script,version):passed=True;break
    failed_rows=(
        db.query(TestExecutionResult,FailureAnalysis)
        .outerjoin(FailureAnalysis,FailureAnalysis.result_id==TestExecutionResult.id)
        .filter(TestExecutionResult.script_version_id==version.id,
                TestExecutionResult.status.in_(['Failed','Timed Out']))
        .all()
    )
    failed=any(should_revoke_script_approval(fa.category if fa else None) for _,fa in failed_rows)
    return ApprovalEvidence(source=version.content,content_hash=version.content_hash,technical_validation=technical,
        application_context_verified=attestation.get('application_context_verified') is True,
        acceptance_criteria_mapped=attestation.get('acceptance_criteria_mapped') is True,
        meaningful_assertions=attestation.get('meaningful_assertions') is True,
        approved_test_data=attestation.get('approved_test_data') is True,
        safe_operations=attestation.get('safe_operations') is True,
        execution_evidence=passed,unresolved_failures=failed,
        test_base_url=settings.TEST_BASE_URL,test_environment=settings.TEST_ENVIRONMENT,trusted_test_urls=settings.TRUSTED_TEST_BASE_URLS)


def authorization_source_for_version(db, script, version) -> str | None:
    """Distinguish HUMAN vs POLICY authorization for an exact current version."""
    if not script or not version or script.approval_status != 'APPROVED' or script.current_version_id != version.id:
        return None
    latest = (
        db.query(ScriptVersionApproval)
        .filter_by(version_id=version.id)
        .order_by(ScriptVersionApproval.id.desc())
        .first()
    )
    if not latest or latest.decision != 'APPROVED' or latest.content_hash != version.content_hash:
        return None
    return 'POLICY' if (latest.actor or '').startswith('policy:') else 'HUMAN'


def _has_complete_human_attestation(db, version) -> bool:
    if not version:
        return False
    context = load_application_context()
    attestations = context.get('approval_attestations', {})
    attestation = attestations.get(version.content_hash, {}) if isinstance(attestations, dict) else {}
    if not isinstance(attestation, dict):
        attestation = {}
    recorded = db.get(ExecutionSetting, f'approval_attestation:{version.id}:{version.content_hash}')
    if recorded:
        try:
            stored = json.loads(recorded.value or '{}')
        except (TypeError, ValueError):
            stored = {}
        attestation = stored.get('values', {}) if isinstance(stored, dict) else {}
        if not isinstance(attestation, dict):
            attestation = {}
    return all(attestation.get(field) is True for field in ATTESTATION_FIELDS)


def apply_configured_policy(db, script, *, use_llm: bool = True, persist_evaluation: bool = True):
    db.flush()
    if db.bind.dialect.name == 'sqlite':
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script.id).values(id=GeneratedScript.id).execution_options(synchronize_session=False))
        db.refresh(script)
    policy = current_policy(db)
    version = db.get(ScriptVersion, script.current_version_id) if script.current_version_id else None

    # 1. Preserve compatibility with explicit human-attested or injected policy evidence.
    legacy_evidence = collect_policy_evidence(db, script)
    if version and all(getattr(legacy_evidence, field) is True for field in ATTESTATION_FIELDS):
        return apply_policy(db, script, legacy_evidence)

    # 2. Automated evidence-based quality evaluation engine (no 255 manual checkboxes required).
    from agent.services.quality_evaluation import POLICY_VERSION, evaluate_script_version_quality

    evaluation = evaluate_script_version_quality(db, script, use_llm=use_llm, persist=persist_evaluation)
    if policy['mode'] == 'MANUAL':
        return {
            'decision': 'MANUAL_REVIEW',
            'eligible': evaluation['eligible'],
            'outcome': evaluation['outcome'],
            'evaluation': evaluation,
            'reasons': ['Manual policy requires explicit human approval.', *evaluation['human_intervention_reasons']],
        }

    if script.approval_status == 'REJECTED':
        result = {
            'decision': 'MANUAL_REVIEW',
            'eligible': False,
            'outcome': 'HUMAN_REVIEW_REQUIRED',
            'evaluation': evaluation,
            'reasons': ['A human-rejected script requires human review.'],
        }
    elif evaluation['outcome'] == 'ELIGIBLE_FOR_POLICY_APPROVAL' and version:
        approve_current_version(db, script, version.id, version.content_hash, 'policy:' + policy['mode'])
        evidence_refs = [ref for gate in evaluation['gates'] for ref in gate.get('evidence_references', [])]
        result = {
            'decision': 'APPROVED_BY_POLICY',
            'eligible': True,
            'outcome': evaluation['outcome'],
            'authorization_source': 'POLICY',
            'policy_version': POLICY_VERSION,
            'evaluation': evaluation,
            'reasons': [evaluation['summary_explanation']],
        }
    else:
        evidence_refs = [ref for gate in evaluation['gates'] for ref in gate.get('evidence_references', [])]
        result = {
            'decision': 'MANUAL_REVIEW',
            'eligible': False,
            'outcome': evaluation['outcome'],
            'evaluation': evaluation,
            'reasons': evaluation['human_intervention_reasons'] or [evaluation['summary_explanation']],
        }

    evidence_refs = [ref for gate in evaluation['gates'] for ref in gate.get('evidence_references', [])]
    db.add(AuditLog(
        work_item_id=script.story_id,
        stage='AUTOMATION_POLICY_DECISION',
        status=result['decision'],
        message=json.dumps({
            'authorization_source': 'POLICY' if result['decision'] == 'APPROVED_BY_POLICY' else None,
            'policy_version': POLICY_VERSION,
            'script_id': script.id,
            'version_id': version.id if version else None,
            'content_hash': version.content_hash if version else None,
            'mode': policy['mode'],
            'policy_operator': policy['operator'],
            'outcome': evaluation['outcome'],
            'evidence_references': evidence_refs[:30],
            'rationale': evaluation['summary_explanation'],
        }),
    ))
    return result


def reconcile_policy_approvals(db, mode: str, *, use_llm: bool = False):
    """Apply newly authorized policy mode across configured scope, or revoke policy approvals on MANUAL."""
    mode = (mode or '').upper()
    scope = load_application_context().get('regression_story_ids', [])
    if not isinstance(scope, list) or not scope or any(type(v) is not int for v in scope):
        return {'authorized': 0, 'human_review_required': 0, 'blocked': 0, 'revoked': 0}
    scripts = db.query(GeneratedScript).filter(GeneratedScript.story_id.in_(scope)).order_by(GeneratedScript.story_id, GeneratedScript.id).all()
    if mode == 'MANUAL':
        revoked = 0
        for script in scripts:
            if script.current_version_id and revoke_policy_approval_on_failure(db, script.current_version_id, reason='Automation policy returned to Manual mode.'):
                revoked += 1
        return {'authorized': 0, 'human_review_required': 0, 'blocked': 0, 'revoked': revoked}

    authorized = human_review = blocked = 0
    for script in scripts:
        res = apply_configured_policy(db, script, use_llm=use_llm, persist_evaluation=True)
        if res['decision'] == 'APPROVED_BY_POLICY':
            authorized += 1
        elif res.get('outcome') == 'BLOCKED':
            blocked += 1
        else:
            human_review += 1
    return {'authorized': authorized, 'human_review_required': human_review, 'blocked': blocked, 'revoked': 0}


def evaluate_scope_read_only(db, scope_story_ids: list[int], *, use_llm: bool = False, force_llm: bool = False, persist: bool = False):
    """Evaluate all current versions in the configured story scope without granting approvals."""
    from agent.services.quality_evaluation import evaluate_script_version_quality

    scripts = (
        db.query(GeneratedScript)
        .filter(GeneratedScript.story_id.in_(scope_story_ids))
        .order_by(GeneratedScript.story_id, GeneratedScript.id)
        .all()
    )
    outcomes = []
    counts = {
        'current_versions': 0,
        'validated': 0,
        'pending_validation': 0,
        'approved': 0,
        'pending_review': 0,
        'blocked': 0,
        'intelligent_eligible': 0,
    }
    quality_summary = {
        'eligible_for_policy_approval': 0,
        'human_review_required': 0,
        'blocked': 0,
        'human_approved': 0,
        'policy_approved': 0,
    }
    reasons = {}
    for script in scripts:
        counts['current_versions'] += 1
        version = db.get(ScriptVersion, script.current_version_id) if script.current_version_id else None
        evaluation = evaluate_script_version_quality(db, script, use_llm=use_llm, force_llm=force_llm, persist=persist)
        from agent.services.script_versions import _version_validated
        valid = bool(version and version.script_id == script.id and _version_validated(db, version) and script.validation_status == 'VALIDATED')
        counts['validated' if valid else 'pending_validation'] += 1

        auth_source = authorization_source_for_version(db, script, version)
        if evaluation['outcome'] == 'BLOCKED' or script.approval_status == 'REJECTED':
            counts['blocked'] += 1
        elif auth_source == 'HUMAN':
            counts['approved'] += 1
            quality_summary['human_approved'] += 1
        elif auth_source == 'POLICY':
            counts['approved'] += 1
            quality_summary['policy_approved'] += 1
        else:
            counts['pending_review'] += 1

        if evaluation['outcome'] == 'ELIGIBLE_FOR_POLICY_APPROVAL':
            quality_summary['eligible_for_policy_approval'] += 1
            if evaluation['outcome'] != 'BLOCKED':
                counts['intelligent_eligible'] += 1
        elif evaluation['outcome'] == 'HUMAN_REVIEW_REQUIRED':
            quality_summary['human_review_required'] += 1
            for reason in evaluation['human_intervention_reasons']:
                reasons[reason] = reasons.get(reason, 0) + 1
        else:
            quality_summary['blocked'] += 1
            for reason in evaluation['human_intervention_reasons']:
                reasons[reason] = reasons.get(reason, 0) + 1

        outcomes.append({
            'script_id': script.id,
            'story_id': script.story_id,
            'test_case_id': script.test_case_id,
            'version_id': evaluation['version_id'],
            'version_number': evaluation['version_number'],
            'outcome': evaluation['outcome'],
            'authorization_source': auth_source,
            'evaluated_at': evaluation['evaluated_at'],
            'duration_ms': evaluation.get('duration_ms'),
            'token_usage': evaluation.get('token_usage'),
            'cache_reused': evaluation.get('cache_reused'),
            'reevaluation_reason': evaluation.get('reevaluation_reason'),
            'llm_used': evaluation['llm_used'],
            'counts': evaluation['counts'],
        })
    return {'counts': counts, 'quality_summary': quality_summary, 'ineligibility_reasons': reasons, 'outcomes': outcomes}


def revoke_policy_approval_on_failure(db,version_id,reason='An execution failed; human review is required.',*,failure_category=None):
    """Withdraw policy authorization after a script-quality failure or withdrawn attestation."""
    if not version_id:return False
    if failure_category is not None and not should_revoke_script_approval(failure_category):
        return False
    version=db.get(ScriptVersion,version_id)
    script=db.get(GeneratedScript,version.script_id) if version else None
    if not script or script.current_version_id!=version_id or script.approval_status!='APPROVED':return False
    latest=(db.query(ScriptVersionApproval).filter_by(version_id=version_id).order_by(ScriptVersionApproval.id.desc()).first())
    if not latest or latest.decision!='APPROVED' or not latest.actor.startswith('policy:'):return False
    script.approval_status='MANUAL_REVIEW'
    db.add(ScriptVersionApproval(version_id=version.id,content_hash=version.content_hash,decision='POLICY_REVOKED',actor=latest.actor))
    db.add(AuditLog(work_item_id=script.story_id,stage='AUTOMATION_POLICY_DECISION',status='POLICY_REVOKED',
        message=json.dumps({'script_id':script.id,'version_id':version.id,'reason':reason})))
    db.flush();return True


def _verified_isolated_report(proof,script,version):
    """Accept only a hash-mapped report stored in the local evidence directory."""
    if not isinstance(proof,dict) or proof.get('result')!='passed':return False
    try:
        root=(BASE_DIR/'demo_evidence').resolve();path=settings.resolve_relocated_path(proof['report'],root=root,marker_dir='demo_evidence')
        if not path or root not in path.parents or not path.is_file():return False
        raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
        if digest!=proof.get('report_sha256'):return False
        metadata=json.loads(path.with_name('version-evidence.json').read_text(encoding='utf-8'))
        if metadata.get('report_sha256')!=digest:return False
        target=metadata.get('target','')
        if target!=proof.get('target') or not isinstance(target,str) or not target.endswith(' (isolated demo)'):
            return False
        if validate_execution_target(target.removesuffix(' (isolated demo)'),'local-demo','') is not None:return False
        matching=[item for item in metadata.get('scripts',[]) if item.get('script_id')==script.id
            and item.get('version_number')==version.version_number and item.get('content_sha256')==version.content_hash
            and item.get('file')==Path(script.file_path).name and item.get('result')=='passed']
        if len(matching)!=1:return False
        report=json.loads(raw); suites=[]
        def visit(items):
            for suite in items:
                suites.append(suite);visit(suite.get('suites',[]))
        visit(report.get('suites',[]))
        relevant=[suite for suite in suites if Path(str(suite.get('file',''))).name==matching[0]['file']]
        return len(relevant)==1 and bool(relevant[0].get('specs')) and all(
            spec.get('ok') is True and bool(spec.get('tests')) and all(test.get('results') and all(result.get('status')=='passed' for result in test['results']) for test in spec['tests'])
            for spec in relevant[0]['specs'])
    except (KeyError,OSError,ValueError,TypeError):return False
