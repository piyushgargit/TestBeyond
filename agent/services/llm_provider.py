"""Central provider adapters with no silent provider fallback."""
import ipaddress
import json
import socket
from urllib.parse import urlparse
import requests

class LLMProviderError(RuntimeError): pass

def validate_endpoint(url: str, allow_local: bool = False) -> str:
    parsed=urlparse(url)
    if parsed.scheme not in {"http","https"} or not parsed.hostname: raise LLMProviderError("A valid http(s) endpoint is required.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise LLMProviderError("Endpoint URLs must not contain credentials, query parameters, or fragments.")
    try:
        port=parsed.port
        try:addresses=[ipaddress.ip_address(parsed.hostname)]
        except ValueError:
            if parsed.hostname.lower()=='localhost':addresses=[ipaddress.ip_address('127.0.0.1')]
            else:
                records=socket.getaddrinfo(parsed.hostname,port or (443 if parsed.scheme=='https' else 80),type=socket.SOCK_STREAM)
                addresses=[ipaddress.ip_address(record[4][0].split('%')[0]) for record in records]
        if not addresses:raise LLMProviderError('Endpoint hostname did not resolve.')
        for address in addresses:
            if not address.is_global and not (allow_local and address.is_loopback):
                raise LLMProviderError('Endpoint resolves to a non-public address that is not an allowed loopback.')
        if parsed.scheme == 'http' and not (allow_local and all(address.is_loopback for address in addresses)):
            raise LLMProviderError('Remote provider endpoints must use HTTPS.')
    except (OSError,ValueError) as exc:
        raise LLMProviderError('Endpoint hostname or port could not be validated.') from exc
    return url.rstrip("/")

class LLMProvider:
    def __init__(self, provider, model, api_key, base_url=None, timeout=60, deployment=None, api_version=None):
        self.provider,self.model,self.api_key,self.base_url,self.timeout,self.deployment,self.api_version=provider,model,api_key,base_url,timeout,deployment,api_version
        self.last_usage = None
    def generate(self, prompt: str, temperature: float=.2, max_tokens: int=2000, *, system_prompt: str=None, response_format: dict=None, json_mode: bool=False) -> str:
        self.last_usage = None
        if self.provider in {"openai","custom_openai"}:
            if self.provider=='custom_openai' and not self.base_url:
                raise LLMProviderError('A base URL is required for a custom OpenAI-compatible provider.')
            url=validate_endpoint(self.base_url or "https://api.openai.com/v1")+"/chat/completions"
            messages=[]
            if system_prompt:
                messages.append({"role":"system","content":system_prompt})
            messages.append({"role":"user","content":prompt})
            payload={"model":self.model,"messages":messages,"temperature":temperature,"max_tokens":max_tokens}
            if response_format:
                payload["response_format"]=response_format
            elif json_mode:
                payload["response_format"]={"type":"json_object"}
            response=requests.post(url,headers={"Authorization":f"Bearer {self.api_key}"},json=payload,timeout=self.timeout,allow_redirects=False)
            if 300<=response.status_code<400:raise LLMProviderError('Provider redirects are not allowed.')
            response.raise_for_status()
            body = response.json()
            if isinstance(body.get("usage"), dict):
                self.last_usage = {
                    k: body["usage"].get(k)
                    for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                    if body["usage"].get(k) is not None
                }
            return body["choices"][0]["message"]["content"]
        if self.provider == "ollama":
            url=validate_endpoint(self.base_url or "http://127.0.0.1:11434",allow_local=True)+"/api/generate"
            full_prompt=f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
            payload={"model":self.model,"prompt":full_prompt,"stream":False}
            if json_mode or response_format:
                payload["format"]="json"
            response=requests.post(url,json=payload,timeout=self.timeout,allow_redirects=False)
            if 300<=response.status_code<400:raise LLMProviderError('Provider redirects are not allowed.')
            response.raise_for_status()
            body = response.json()
            prompt_eval = body.get("prompt_eval_count")
            eval_count = body.get("eval_count")
            if prompt_eval is not None or eval_count is not None:
                self.last_usage = {
                    "prompt_tokens": prompt_eval,
                    "completion_tokens": eval_count,
                    "total_tokens": (prompt_eval or 0) + (eval_count or 0),
                }
            return body["response"]
        raise LLMProviderError(f"Provider '{self.provider}' adapter is not configured in this installation.")
    def generate_json(self,prompt,**kwargs): return json.loads(self.generate(prompt,**kwargs))
    def test_connection(self): self.generate("Reply with OK.",max_tokens=5); return True
