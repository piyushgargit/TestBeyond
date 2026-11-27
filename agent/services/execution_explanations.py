"""Persist evidence-based execution explanations with safe provider fallback."""
import json
import logging

from cryptography.fernet import Fernet

from agent.config import settings
from agent.database import ExecutionExplanation, ExecutionRun, LLMConfiguration
from agent.services.execution_reporting import summarize_execution
from agent.services.llm_provider import LLMProvider

logger=logging.getLogger(__name__)


def build_explanation(summary,provider=None):
    if not summary.get('available'):
        return {'text':summary.get('reason','Execution evidence is unavailable.'),
                'recommendation':'Review the execution before sign-off.','source':'deterministic'}
    facts={'counts':summary['explanation']}
    for field,label in (('failure_summary','failures'),('comparison_summary','comparison'),('risks_summary','risks')):
        if summary.get(field):
            facts[label]=summary[field]
    facts['recommendation']=summary['recommendation']
    order=list(facts)
    source='deterministic'
    if provider:
        try:
            # The model may choose ordering, but all displayed factual sentences
            # are generated from recorded data, not unverified model prose.
            answer=provider.generate_json('Order these evidence-based sections for a QA reader. '
                f'Return JSON {{"order": {json.dumps(list(facts))}}}; use each ID once. '
                'Recorded facts: '+json.dumps(facts),temperature=0,max_tokens=150)
            proposed=answer.get('order') if isinstance(answer,dict) else None
            if isinstance(proposed,list) and len(proposed)==len(facts) and set(proposed)==set(facts):
                order=proposed;source='llm-assisted ordering of recorded facts'
        except Exception:
            logger.warning('Configured explanation provider failed; deterministic explanation retained.')
    return {'text':'\n'.join(facts[key] for key in order),'recommendation':summary['recommendation'],'source':source}


def persist_execution_explanation(db,run_id):
    run=db.get(ExecutionRun,run_id)
    if not run:return None
    existing=db.query(ExecutionExplanation).filter_by(execution_run_id=run_id).first()
    if existing:return existing
    summary=summarize_execution(db,run);provider=None
    config=db.query(LLMConfiguration).filter_by(is_default=1).first()
    if config:
        try:
            key=''
            if config.encrypted_api_key:
                key=Fernet(settings.QA_AGENT_ENCRYPTION_KEY.encode()).decrypt(config.encrypted_api_key.encode()).decode()
            if config.provider=='ollama' or key:
                provider=LLMProvider(config.provider,config.model,key,config.base_url,min(30,max(1,config.timeout_seconds or 15)),config.deployment,config.api_version)
        except Exception:
            logger.warning('Configured explanation provider is unavailable; deterministic explanation retained.')
    result=build_explanation(summary,provider)
    record=ExecutionExplanation(execution_run_id=run_id,facts_json=json.dumps(summary),explanation=result['text'],
                                recommendation=result['recommendation'],source=result['source'])
    db.add(record);db.commit();return record
