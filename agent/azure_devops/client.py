# -*- coding: utf-8 -*-
"""
Core Azure DevOps REST API Client.
Implements PAT Basic Authentication, socket IPv4 patch, and retry logic.
"""

import base64
import os
import socket
import logging
from typing import Dict, Any, Optional
import requests

from agent.config import settings

logger = logging.getLogger(__name__)

# Force IPv4 address resolution for this process (solves Windows IPv6 DNS timeouts)
_original_getaddrinfo = socket.getaddrinfo

def ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _original_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)

socket.getaddrinfo = ipv4_getaddrinfo


class AzureDevOpsClient:
    def __init__(
        self,
        org: Optional[str] = None,
        project: Optional[str] = None,
        pat: Optional[str] = None,
    ):
        self.org = org if org is not None else settings.AZURE_DEVOPS_ORG
        self.project = project if project is not None else settings.AZURE_DEVOPS_PROJECT
        self.pat = pat if pat is not None else settings.AZURE_DEVOPS_PAT
        logger.info("ADO client initialized | PID=%s | ORG=%s | PROJECT=%s", os.getpid(), self.org, self.project)
        if not self.org:
            raise ValueError("AZURE_DEVOPS_ORG is not configured.")
        if not self.project:
            raise ValueError("AZURE_DEVOPS_PROJECT is not configured.")
        if not self.pat:
            raise ValueError("AZURE_DEVOPS_PAT is not configured.")

        # Azure DevOps PAT Basic Auth: empty username + :PAT
        token_bytes = f":{self.pat}".encode("utf-8")
        self._auth_header = f"Basic {base64.b64encode(token_bytes).decode('utf-8')}"
        self.base_url = f"https://dev.azure.com/{self.org}/{self.project}/_apis"

    def _get_headers(self, content_type: str = "application/json") -> Dict[str, str]:
        return {
            "Authorization": self._auth_header,
            "Accept": "application/json",
            "Content-Type": content_type,
        }

    def request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Any] = None,
        data: Optional[bytes] = None,
        content_type: str = "application/json",
        timeout: int = 30,
        max_retries: int = 3,
    ) -> requests.Response:
        """Execute HTTP request against Azure DevOps with retry support."""
        # A timeout or 5xx after a write may mean the server committed it. Do
        # not repeat non-idempotent requests and risk duplicate work items.
        if method.upper() not in ('GET','HEAD','OPTIONS'):
            max_retries=1
        if endpoint.startswith("http"):
            url = endpoint
        else:
            clean_endpoint = endpoint.lstrip("/")
            url = f"{self.base_url}/{clean_endpoint}"

        headers = self._get_headers(content_type=content_type)

        last_exc = None
        for attempt in range(1, max_retries + 1):
            try:
                response = requests.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=json_data,
                    data=data,
                    timeout=timeout,
                )
                # Retry on rate limiting (429) or transient server errors (502, 503, 504)
                if response.status_code in (429, 502, 503, 504) and attempt < max_retries:
                    retry_after = int(response.headers.get("Retry-After", 2 * attempt))
                    logger.warning(
                        f"Azure DevOps API returned {response.status_code}. Retrying in {retry_after}s (attempt {attempt}/{max_retries})..."
                    )
                    import time
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as e:
                last_exc = e
                if attempt < max_retries:
                    import time
                    time.sleep(1.5 * attempt)
                else:
                    logger.error(f"Azure DevOps API error [{method} {url}]: {e}")
                    raise last_exc

        raise RuntimeError(f"Request failed after {max_retries} attempts: {last_exc}")
