"""Record exact-version isolated Chromium evidence without granting approval.

Run only against the separately provisioned loopback demo on port 5002.
The report and its hash mapping are retained even if database recording fails.
"""
import hashlib
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import update
from agent.database import SessionLocal, GeneratedScript, ScriptVersion, ScriptVersionValidation


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def prepare(db, start=36, end=41, expected=33, script_id=None):
    query=db.query(GeneratedScript).filter(GeneratedScript.story_id.between(start, end))
    if script_id is not None:query=query.filter(GeneratedScript.id==script_id)
    scripts = query.order_by(GeneratedScript.id).all()
    if len(scripts) != expected:
        raise ValueError(f'Expected exactly {expected} existing scripts for stories {start}–{end}.')
    records = []
    allowed = (ROOT / 'automation' / 'tests' / 'generated').resolve()
    for script in scripts:
        version = db.get(ScriptVersion, script.current_version_id)
        path = Path(script.file_path).resolve()
        if (allowed not in path.parents or not version or version.script_id != script.id
                or version.content != script.script_content or digest(version.content) != version.content_hash
                or path.read_text(encoding='utf-8') != version.content):
            raise ValueError(f'Source or version mismatch for script {script.id}.')
        records.append({'script_id':script.id, 'version_id':version.id, 'version_number':version.version_number,
                        'content_sha256':version.content_hash, 'file':path.name, 'path':str(path)})
    if len({item['file'] for item in records}) != len(records):
        raise ValueError('Script filenames must be unique for report mapping.')
    return records


def verify_report(report, records):
    if report.get('stats', {}).get('unexpected') != 0 or report.get('stats', {}).get('skipped') != 0:
        raise ValueError('Chromium reported failures or skips.')
    suites = []
    def visit(items):
        for item in items:
            if item.get('specs'): suites.append(item)
            visit(item.get('suites', []))
    visit(report.get('suites', []))
    for item in records:
        found = [suite for suite in suites if Path(suite.get('file', '')).name == item['file']]
        if len(found) != 1 or not all(spec.get('ok') is True and spec.get('tests') and all(
                test.get('results') and all(result.get('status') == 'passed' for result in test['results'])
                for test in spec['tests']) for spec in found[0]['specs']):
            raise ValueError(f"Report does not prove a clean pass for script {item['script_id']}.")


def main(scope='36-41'):
    start,end,expected,script_id = {'36-41':(36,41,33,None),'37-38':(37,38,11,None),'42-43':(42,43,10,None),'checkout-79':(42,42,1,64)}[scope]
    db = SessionLocal()
    try:
        records = prepare(db,start,end,expected,script_id)
        db.rollback()
        folder = ROOT / 'demo_evidence' / f"stories{scope}-version-review-{uuid.uuid4().hex[:12]}"
        folder.mkdir(parents=True, exist_ok=False)
        report_path = folder / 'results.json'
        env = {key:os.environ[key] for key in ('PATH','SystemRoot','SYSTEMROOT','COMSPEC','PATHEXT',
               'TEMP','TMP','USERPROFILE','APPDATA','LOCALAPPDATA') if key in os.environ}
        env.update(TEST_BASE_URL='http://127.0.0.1:5002', QA_AGENT_STAGED_RUN='1',
                   PLAYWRIGHT_BROWSERS_PATH=str(ROOT/'automation'/'.playwright-browsers'),
                   PLAYWRIGHT_JSON_OUTPUT_FILE=str(report_path))
        cli = ROOT/'automation'/'node_modules'/'@playwright'/'test'/'cli.js'
        # Playwright treats these arguments as regular expressions; Windows
        # backslashes in absolute paths do not match its normalized file names.
        selections = [Path(item['path']).relative_to(ROOT/'automation').as_posix() for item in records]
        command = ['node', str(cli), 'test', *selections, '--project=chromium',
                   '--workers=1', '--trace=retain-on-failure', '--output', str(folder/'test-output'), '--reporter=json']
        completed = subprocess.run(command, cwd=ROOT/'automation', env=env, check=False)
        if completed.returncode != 0 or not report_path.is_file():
            raise ValueError(f'Chromium run did not complete cleanly; evidence directory: {folder}')
        report_bytes = report_path.read_bytes()
        verify_report(json.loads(report_bytes), records)
        for item in records:
            if digest(Path(item['path']).read_text(encoding='utf-8')) != item['content_sha256']:
                raise ValueError(f"Source changed during execution for script {item['script_id']}.")
        report_hash = hashlib.sha256(report_bytes).hexdigest()
        target = 'http://127.0.0.1:5002 (isolated demo)'
        metadata = {'report_sha256':report_hash, 'target':target,
                    'scripts':[{k:v for k,v in item.items() if k != 'path'} | {'result':'passed'} for item in records]}
        (folder/'version-evidence.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
        for item in records:
            db.execute(update(GeneratedScript).where(GeneratedScript.id == item['script_id']).values(id=GeneratedScript.id))
            script = db.get(GeneratedScript, item['script_id'], populate_existing=True)
            version = db.get(ScriptVersion, item['version_id'])
            if (not script or not version or script.current_version_id != item['version_id'] or script.script_content != version.content
                    or version.content_hash != item['content_sha256'] or digest(version.content) != item['content_sha256']
                    or Path(script.file_path).resolve() != Path(item['path'])
                    or Path(item['path']).read_text(encoding='utf-8') != version.content):
                raise ValueError(f"Script changed before evidence recording: {item['script_id']}.")
            latest = db.query(ScriptVersionValidation).filter_by(version_id=version.id).order_by(ScriptVersionValidation.id.desc()).first()
            if latest and latest.content_hash != version.content_hash:
                raise ValueError(f"Previous validation hash mismatch for script {item['script_id']}.")
            status = latest.status if latest else version.validation_status
            previous = latest.evidence if latest else version.validation_evidence
            try: evidence = json.loads(previous or '{}')
            except (TypeError, ValueError): evidence = {'previous_evidence':previous}
            if not isinstance(evidence, dict): evidence = {'previous_evidence':previous}
            evidence['isolated_chromium'] = {'result':'passed','target':target,'report':str(report_path),'report_sha256':report_hash}
            db.add(ScriptVersionValidation(version_id=version.id,content_hash=version.content_hash,status=status,evidence=json.dumps(evidence)))
        db.commit()
        print(f'Recorded isolated Chromium evidence for {len(records)} unchanged versions: {folder}')
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--scope', choices=('36-41','37-38','42-43','checkout-79'), default='36-41')
    main(parser.parse_args().scope)
