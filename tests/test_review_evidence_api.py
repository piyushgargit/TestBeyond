import hashlib
import json
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, UserStory, TestCase as CaseRecord, GeneratedScript, ScriptVersion, ScriptVersionValidation
from agent.services import approval_policy
from agent.web import dashboard


def test_review_download_requires_exact_version_and_unmodified_report(tmp_path,monkeypatch):
    root=tmp_path/'demo_evidence'/'fixture';root.mkdir(parents=True)
    report=root/'results.json'
    report.write_text(json.dumps({'suites':[{'file':'generated/example.spec.ts','specs':[{'ok':True,'tests':[{'results':[{'status':'passed'}]}]}]}]}),encoding='utf-8')
    report_hash=hashlib.sha256(report.read_bytes()).hexdigest()
    content='fixture source';content_hash=hashlib.sha256(content.encode()).hexdigest()
    target='http://127.0.0.1:5002 (isolated demo)'
    (root/'version-evidence.json').write_text(json.dumps({'report_sha256':report_hash,'target':target,'scripts':[{'script_id':7,'version_number':1,'content_sha256':content_hash,'file':'example.spec.ts','result':'passed'}]}),encoding='utf-8')
    proof={'result':'passed','report':str(report),'report_sha256':report_hash,'target':target}
    engine=create_engine('sqlite:///'+(tmp_path/'db.sqlite').as_posix());Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=1,title='fixture'));db.add(CaseRecord(id=2,story_id=1,title='fixture',steps_json='[]'))
        db.add(GeneratedScript(id=7,story_id=1,test_case_id=2,file_path=str(tmp_path/'example.spec.ts'),script_content=content,current_version_id=8))
        db.add(ScriptVersion(id=8,script_id=7,version_number=1,content=content,content_hash=content_hash,generation_reason='fixture',validation_status='PENDING'))
        db.add(ScriptVersionValidation(version_id=8,content_hash=content_hash,status='PENDING',evidence=json.dumps({'isolated_chromium':proof})))
    monkeypatch.setattr(approval_policy,'BASE_DIR',tmp_path);monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    response=client.get('/api/dashboard/scripts/7/review-evidence')
    assert response.status_code==200 and response.json['suites']
    assert client.get('/api/dashboard/scripts/999/review-evidence').status_code==404
    report.write_text('{}',encoding='utf-8')
    assert client.get('/api/dashboard/scripts/7/review-evidence').status_code==404
