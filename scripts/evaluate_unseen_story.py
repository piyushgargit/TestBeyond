"""Evaluate initial generation on a synthetic local story; never contact ADO.

The script saves unmodified generated sources and runs only statically valid,
restricted fixture scripts against the explicitly named loopback test instance.
All approvals and execution records are confined to a new fixture database.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import uuid
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))

import agent.agent as generation
from agent.config import settings
from agent.database import Base, ExecutionRun, GeneratedScript, TestCase, TestExecutionResult, UserStory
from agent.services import execution
from agent.services.code_validator import TypeScriptValidator
from agent.services.playwright_generator import PlaywrightCodeGenerator
from agent.services.script_versions import approve_current_version, snapshot_script


def safe_fixture_source(source):
    """Conservative local-evaluation filter, not a general script sandbox."""
    banned=('http://','https://','/reset-demo','child_process','process.','fetch(','.request.',
            'eval(','import(', 'require(', 'writeFile', 'readFile', 'exec(')
    if any(item.lower() in source.lower() for item in banned):return False
    imports=re.findall(r"^import\s+.*?from\s+['\"]([^'\"]+)['\"]",source,re.MULTILINE)
    return all(item in ('@playwright/test','../../pages/base.page') for item in imports)


def main(previous=None):
    folder=ROOT/'demo_evidence'/f'unseen-story-{uuid.uuid4().hex[:12]}'
    folder.mkdir(parents=True,exist_ok=False)
    story={'id':990001,'title':'Catalog keyword and cart continuity',
        'description':'A shopper can search the local catalog without changing an existing shopping cart.',
        'acceptance_criteria':'Searching for UltraWidget shows the matching product. A term with no match shows No Results Found. Clearing the search restores the catalog. Searching must not modify cart contents.'}
    if previous:
        prior=json.loads(Path(previous).read_text(encoding='utf-8'))
        story=prior['story'];cases=prior['test_cases'];provider_path='reused recorded cases from '+prior['provider_path']
    else:
        fallback={'used':False};original=generation._generate_fallback_test_cases
        def observed_fallback(*args,**kwargs):
            fallback['used']=True;return original(*args,**kwargs)
        generation._generate_fallback_test_cases=observed_fallback
        try:generated=generation.generate_story_test_cases(story)
        finally:generation._generate_fallback_test_cases=original
        cases=generated.get('test_cases',[]);provider_path='deterministic fallback' if fallback['used'] else 'configured OpenAI generation'
    (folder/'generated-cases.json').write_text(json.dumps({'story':story,'provider_path':provider_path,'test_cases':cases},indent=2,ensure_ascii=False),encoding='utf-8')
    engine=create_engine('sqlite:///'+(folder/'isolated-qa.db').as_posix(),connect_args={'check_same_thread':False})
    Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:db.add(UserStory(work_item_id=story['id'],title=story['title']))
    execution.SessionLocal=sessions;settings.TEST_BASE_URL='http://127.0.0.1:5002';settings.TEST_ENVIRONMENT='local-demo';settings.PLAYWRIGHT_RETRIES=0
    generator=PlaywrightCodeGenerator();results=[]
    for index,case in enumerate(cases,1):
        source=generator._build_context_workflow_script(story,case) or generator._build_typescript_code(story,case,case.get('steps',[]))
        digest=hashlib.sha256(source.encode('utf-8')).hexdigest()
        (folder/f'initial-case-{index}.ts').write_text(source,encoding='utf-8',newline='')
        staged=ROOT/'automation'/'tests'/'generated'/f'qa-agent-run-unseen-{uuid.uuid4().hex}.spec.ts'
        staged.write_text(source,encoding='utf-8',newline='')
        try:
            validation=TypeScriptValidator.validate_script(str(staged))
            safe=safe_fixture_source(source)
            item={'case_index':index,'title':case.get('title'),'sha256':digest,'static_valid':bool(validation['valid']),
                  'validation_error':validation.get('errors'),'safe_for_isolated_run':safe,
                  'contains_assertion':'expect(' in source,'context_specific':source.startswith('/** Context-verified'),
                  'execution':'NOT_RUN'}
            if validation['valid'] and safe:
                with sessions.begin() as db:
                    record=TestCase(story_id=story['id'],title=case.get('title') or 'Synthetic case',steps_json=json.dumps(case.get('steps',[])))
                    db.add(record);db.flush()
                    script=GeneratedScript(story_id=story['id'],test_case_id=record.id,file_path=str(staged),script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
                    db.add(script);version,_=snapshot_script(db,script,source,'isolated unseen-story evaluation')
                    approve_current_version(db,script,version.id,version.content_hash,'isolated-fixture-only');script_id=script.id
                    run=ExecutionRun(run_key='unseen-'+uuid.uuid4().hex,story_id=story['id'],execution_type='STORY',status='Queued');db.add(run);db.flush();run_id=run.id
                execution.PlaywrightExecutionService()._run(run_id,[script_id])
                with sessions() as db:
                    run=db.get(ExecutionRun,run_id);rows=db.query(TestExecutionResult).filter_by(execution_run_id=run_id).all()
                    item.update({'execution':run.status,'report_path':run.report_path,'results':[{'status':row.status,'error':row.error_message,'expected':row.expected_result,'actual':row.actual_result} for row in rows]})
            results.append(item)
        finally:staged.unlink(missing_ok=True)
    summary={'scope':'synthetic story, isolated fixture approval and local test app; no ADO writes',
             'provider_path':provider_path,
             'case_count':len(cases),'results':results}
    (folder/'initial-evaluation.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'evidence_directory':str(folder),'provider_path':summary['provider_path'],'case_count':len(cases),
                      'executions':[item['execution'] for item in results]}))
    engine.dispose()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--from-evidence',help='Reuse previously recorded synthetic cases without another LLM call')
    args=parser.parse_args();main(args.from_evidence)
