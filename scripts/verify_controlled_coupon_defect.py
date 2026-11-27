"""Run a reversible SAVE10 defect demonstration using only isolated local state.

The temporary approval in the fixture database authorizes only its synthetic
script; it is not a user approval and never touches the live QA database or ADO.
"""
import hashlib
import importlib.util
import json
import os
import sys
import threading
import uuid
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.serving import make_server

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))

from agent.config import settings
from agent.database import Base, BugMapping, ExecutionExplanation, ExecutionRun, FailureAnalysis, GeneratedScript, Notification, TestCase, TestExecutionResult, UserStory
from agent.services import execution
from agent.services.script_versions import approve_current_version, snapshot_script

def _load_standalone_shopease():
    app_dir=Path(os.getenv('SHOPEASE_PROJECT_PATH', str(ROOT.parent/'ShopEase'))).resolve()
    app_file=app_dir/'app.py'
    if not app_file.is_file():
        raise FileNotFoundError(f'Standalone ShopEase app not found at {app_file}')
    spec=importlib.util.spec_from_file_location('standalone_shopease_app', str(app_file))
    module=importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module

shop=_load_standalone_shopease()


def main():
    folder=ROOT/'demo_evidence'/f'controlled-save10-{uuid.uuid4().hex[:12]}'
    folder.mkdir(parents=True,exist_ok=False)
    shop.DB=folder/'isolated-shopease.db';shop.init()
    original=shop.coupon_discount
    server=make_server('127.0.0.1',0,shop.app);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    engine=create_engine('sqlite:///'+(folder/'isolated-qa.db').as_posix(),connect_args={'check_same_thread':False})
    Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    source_path=ROOT/'automation'/'tests'/'generated'/'qa-agent-run-coupon-case-83.spec.ts'
    source=source_path.read_text(encoding='utf-8')
    candidate=json.loads((ROOT/'demo_evidence'/'story43-candidates-20261125'/'candidate-evidence.json').read_text(encoding='utf-8'))
    expected_hash=next(item['sha256'] for item in candidate['cases'] if item['case_id']==83)
    if hashlib.sha256(source.encode('utf-8')).hexdigest()!=expected_hash:raise RuntimeError('Candidate source does not match verified baseline evidence')
    try:
        with sessions.begin() as db:
            db.add(UserStory(work_item_id=43,title='Isolated SAVE10 fixture'))
            case=TestCase(story_id=43,ado_test_case_id=83,title='Apply valid SAVE10 discount coupon successfully',steps_json='[]')
            db.add(case);db.flush()
            script=GeneratedScript(story_id=43,test_case_id=case.id,file_path=str(source_path),script_content=source,
                                   validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
            db.add(script);version,_=snapshot_script(db,script,source,'isolated demonstration fixture')
            approve_current_version(db,script,version.id,version.content_hash,'isolated-fixture-only')
        execution.SessionLocal=sessions
        settings.TEST_BASE_URL=f'http://127.0.0.1:{server.server_port}'
        settings.TEST_ENVIRONMENT='local-demo'
        settings.PLAYWRIGHT_RETRIES=0
        service=execution.PlaywrightExecutionService()
        def run(label):
            with sessions.begin() as db:
                row=ExecutionRun(run_key=f'isolated-save10-{label}-{uuid.uuid4().hex}',story_id=43,execution_type='STORY',status='Queued')
                db.add(row);db.flush();run_id=row.id
            service._run(run_id,[])
            with sessions() as db:
                row=db.get(ExecutionRun,run_id);result=db.query(TestExecutionResult).filter_by(execution_run_id=run_id).first()
                return {'id':run_id,'status':row.status,'report_path':row.report_path,
                        'expected':result.expected_result if result else None,'actual':result.actual_result if result else None,
                        'screenshot':result.screenshot_path if result else None,'trace':result.trace_path if result else None}
        baseline=run('baseline')
        if baseline['status']!='Passed':raise RuntimeError(f'Baseline did not pass: {baseline}')
        def controlled_defect(total):
            return min(total//20,50000) if shop.session.get('coupon')=='SAVE10' and total>=100000 else 0
        shop.coupon_discount=controlled_defect
        failure=run('defect');duplicate=run('duplicate')
        shop.coupon_discount=original
        restored=run('restored')
        with sessions() as db:
            proposals=db.query(BugMapping).all();analyses=db.query(FailureAnalysis).all()
            defect_notices=db.query(Notification).filter_by(event_type='DEFECT_PROPOSED').all()
            completion_notices=db.query(Notification).filter_by(event_type='EXECUTION_COMPLETED').all()
            explanations=db.query(ExecutionExplanation).all()
            if (failure['status']!='Failed' or duplicate['status']!='Failed' or restored['status']!='Passed'
                    or len(proposals)!=1 or proposals[0].status!='PENDING_APPROVAL'
                    or len(analyses)!=2 or any(a.category!='Application defect' for a in analyses)
                    or len(defect_notices)!=1 or defect_notices[0].read_at is not None or len(completion_notices)!=4 or len(explanations)!=4
                    or not failure['expected'] or not failure['actual'] or not failure['screenshot'] or not failure['trace']):
                raise RuntimeError(f'Controlled demonstration did not satisfy its evidence checks: {failure}, {duplicate}, {restored}, proposals={len(proposals)}')
            details={'scope':'isolated fixture databases and in-memory demo defect; no live approval or ADO bug',
                     'baseline':baseline,'defect':failure,'duplicate_defect':duplicate,'restored':restored,
                     'proposal_count':len(proposals),'proposal_status':proposals[0].status,'classification':analyses[0].category,
                     'unread_defect_notifications':len(defect_notices),'execution_completion_notifications':len(completion_notices),
                     'explanations':len(explanations),'explanation_sources':sorted(set(x.source for x in explanations))}
        (folder/'summary.json').write_text(json.dumps(details,indent=2),encoding='utf-8')
        print(json.dumps({'evidence_directory':str(folder),'baseline':baseline['status'],'defect':failure['status'],
                          'duplicate':duplicate['status'],'restored':restored['status'],'proposals':1,'proposal_status':'PENDING_APPROVAL'}))
    finally:
        shop.coupon_discount=original
        server.shutdown();thread.join(timeout=10);server.server_close();engine.dispose()


if __name__=='__main__':main()
