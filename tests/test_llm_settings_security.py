from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from cryptography.fernet import Fernet

from agent.database import Base, LLMConfiguration
from agent.services.llm_provider import LLMProvider, LLMProviderError, validate_endpoint
from agent.web import dashboard
import pytest


def test_endpoint_rejects_embedded_credentials_and_query_parameters():
    for endpoint in ('https://user:secret@example.com/v1', 'https://example.com/v1?key=secret', 'https://example.com/v1#secret'):
        with pytest.raises(LLMProviderError):validate_endpoint(endpoint)


def test_provider_endpoints_block_private_resolution_and_redirects(monkeypatch):
    import socket
    import requests
    monkeypatch.setattr(socket,'getaddrinfo',lambda *args,**kwargs:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('127.0.0.1',443))])
    with pytest.raises(LLMProviderError):validate_endpoint('https://private.example/v1')
    assert validate_endpoint('http://127.0.0.1:11434',allow_local=True)=='http://127.0.0.1:11434'
    monkeypatch.setattr(socket,'getaddrinfo',lambda *args,**kwargs:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('8.8.8.8',443))])
    class Redirect:
        status_code=302
    calls=[]
    monkeypatch.setattr(requests,'post',lambda *args,**kwargs:calls.append(kwargs) or Redirect())
    with pytest.raises(LLMProviderError):LLMProvider('custom_openai','fixture','fixture-key','https://public.example/v1').generate('fixture')
    assert calls[0]['allow_redirects'] is False


def test_remote_provider_rejects_cleartext_before_sending_credentials(monkeypatch):
    import socket
    import requests
    monkeypatch.setattr(socket,'getaddrinfo',lambda *args,**kwargs:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('8.8.8.8',80))])
    calls=[]
    monkeypatch.setattr(requests,'post',lambda *args,**kwargs:calls.append(args))
    with pytest.raises(LLMProviderError,match='HTTPS'):
        LLMProvider('custom_openai','fixture','fixture-key','http://public.example/v1').generate('fixture')
    with pytest.raises(LLMProviderError,match='HTTPS'):
        LLMProvider('ollama','fixture','','http://public.example').generate('fixture')
    assert calls == []
    assert validate_endpoint('http://127.0.0.1:11434',allow_local=True)=='http://127.0.0.1:11434'


@pytest.mark.parametrize('provider,url,response',[
    ('openai','https://api.example/v1',{'choices':[{'message':{'content':'fixture response'}}]}),
    ('custom_openai','https://api.example/v1',{'choices':[{'message':{'content':'fixture response'}}]}),
    ('ollama','http://127.0.0.1:11434',{'response':'fixture response'}),
])
def test_provider_adapters_use_the_requested_provider_without_fallback(monkeypatch,provider,url,response):
    import socket
    import requests
    monkeypatch.setattr(socket,'getaddrinfo',lambda *args,**kwargs:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('8.8.8.8',443))])
    class Response:
        status_code=200
        def raise_for_status(self):pass
        def json(self):return response
    calls=[];monkeypatch.setattr(requests,'post',lambda endpoint,**kwargs:calls.append((endpoint,kwargs)) or Response())
    assert LLMProvider(provider,'fixture-model','fixture-key',url).generate('fixture')=='fixture response'
    assert len(calls)==1 and calls[0][0].startswith(url)


def test_provider_key_is_encrypted_and_never_returned(tmp_path, monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'llm.db').as_posix()); Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    monkeypatch.setattr(dashboard.settings,'QA_AGENT_ENCRYPTION_KEY',Fernet.generate_key().decode())
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    response=client.post('/api/dashboard/settings/llm',json={'provider':'openai','model':'fixture-model','api_key':'fixture-private-key','is_default':True})
    assert response.status_code==201
    data=client.get('/api/dashboard/settings/llm').get_data(as_text=True)
    assert 'fixture-private-key' not in data and 'api_key_configured' in data
    with sessions() as db:
        stored=db.query(LLMConfiguration).one()
        assert stored.encrypted_api_key != 'fixture-private-key'
        assert Fernet(dashboard.settings.QA_AGENT_ENCRYPTION_KEY.encode()).decrypt(stored.encrypted_api_key.encode()).decode() == 'fixture-private-key'


def test_custom_provider_never_silently_falls_back_or_exposes_legacy_url_secrets(tmp_path,monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'llm2.db').as_posix());Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:db.add(LLMConfiguration(provider='custom_openai',model='fixture',base_url='https://user:secret@example.com/v1?key=secret'))
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    assert client.post('/api/dashboard/settings/llm',json={'provider':'custom_openai','model':'fixture'}).status_code==400
    assert 'secret' not in client.get('/api/dashboard/settings/llm').get_data(as_text=True)
    with pytest.raises(LLMProviderError):LLMProvider('custom_openai','fixture','fixture-key').generate('fixture')


def test_story_generation_uses_configured_default_provider_without_silent_openai_fallback(tmp_path, monkeypatch):
    import json, socket, requests
    from agent import agent as qa_agent
    engine=create_engine('sqlite:///'+(tmp_path/'byollm.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(LLMConfiguration(provider='ollama',model='llama3.1',base_url='http://127.0.0.1:11434',temperature='0.1',max_tokens=1500,timeout_seconds=15,is_default=1))
    import agent.database as database
    monkeypatch.setattr(database,'SessionLocal',sessions)
    monkeypatch.setattr(qa_agent.settings,'OPENAI_API_KEY','should-not-be-used')
    class Response:
        status_code=200
        def raise_for_status(self):pass
        def json(self):
            return {'response':json.dumps({'analysis_summary':'ollama summary','test_cases':[{'id':'TC-1','title':'Ollama generated test case','description':'desc','type':'Positive','priority':'1','source':'Explicit Acceptance Criteria','assumptions':[],'preconditions':['User logged in'],'test_data':[{'name':'q','value':'x','type':'Required'}],'steps':[{'step_number':1,'action':'Open catalog page','expected_result':'Catalog is visible'}],'expected_results':['Catalog loads']}]})}
    calls=[]
    monkeypatch.setattr(requests,'post',lambda url,**kwargs:calls.append((url,kwargs)) or Response())
    story={'id':901,'title':'Ollama story','description':'desc','acceptance_criteria':'ac'}
    result=qa_agent.generate_story_test_cases(story)
    assert result['provider_used']=='ollama:llama3.1'
    assert calls[0][0]=='http://127.0.0.1:11434/api/generate'
    assert calls[0][1]['json']['format']=='json'

    # Failure in configured provider must fall back to deterministic cases, NOT switch to OpenAI.
    monkeypatch.setattr(requests,'post',lambda *args,**kwargs:(_ for _ in ()).throw(RuntimeError('ollama offline')))
    fallback=qa_agent.generate_story_test_cases(story)
    assert 'ollama/llama3.1' in fallback['analysis_summary']


def test_llm_settings_validates_numeric_bounds(tmp_path, monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'llm_bounds.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    assert client.post('/api/dashboard/settings/llm',json={'provider':'ollama','model':'llama3','temperature':'5.0'}).status_code==400
    assert client.post('/api/dashboard/settings/llm',json={'provider':'ollama','model':'llama3','max_tokens':0}).status_code==400
    assert client.post('/api/dashboard/settings/llm',json={'provider':'ollama','model':'llama3','timeout_seconds':999}).status_code==400
