import requests
import pytest

from agent.azure_devops.client import AzureDevOpsClient


def test_ambiguous_write_is_never_retried(monkeypatch):
    calls=[]
    def timeout(**kwargs):
        calls.append(kwargs['method']);raise requests.exceptions.Timeout('fixture timeout')
    monkeypatch.setattr(requests,'request',timeout)
    client=AzureDevOpsClient(org='fixture',project='fixture',pat='fixture-token')
    with pytest.raises(requests.exceptions.Timeout):
        client.request('POST','wit/workitems/$Bug',json_data=[],max_retries=3)
    assert calls==['POST']
