"""Evidence-first deterministic failure classification; LLM enrichment can be layered on this safely."""
from typing import Dict, Optional
import re

NON_SCRIPT_FAILURE_CATEGORIES = frozenset({
    "Application defect",
    "Environment failure",
    "Network or infrastructure issue",
})


def should_revoke_script_approval(category: Optional[str]) -> bool:
    """Revoke script approval only on automation/locator/data/unknown/unclassified failures."""
    if category is None:
        return True
    return str(category).strip() not in NON_SCRIPT_FAILURE_CATEGORIES


def assertion_values(error: str):
    """Extract only explicitly reported Playwright expected/received lines."""
    clean=re.sub(r'\x1b\[[0-9;]*m','',error or '')
    expected=re.search(r'^Expected(?:\s+(?:string|pattern|value))?:\s*(.+)$',clean,re.MULTILINE|re.IGNORECASE)
    actual=re.search(r'^Received(?:\s+(?:string|pattern|value))?:\s*(.+)$',clean,re.MULTILINE|re.IGNORECASE)
    return (expected.group(1).strip() if expected else None,actual.group(1).strip() if actual else None)

def analyze_failure(error: str, stack: str = "", *, retry_count: int = 0) -> Dict[str, object]:
    """Classify Playwright failures conservatively; propose bugs only on confirmed assertion mismatches."""
    evidence = f"{error or ''} {stack or ''}".lower()
    expected,actual=assertion_values(error)
    if any(x in evidence for x in ("net::", "econnrefused", "dns")):
        category = "Network or infrastructure issue"
    elif any(x in evidence for x in ("strict mode violation", "element(s) not found", "locator resolved to 0")):
        category = "Locator issue"
    elif any(x in evidence for x in ("unauthorized", "login", "authentication")):
        category = "Authentication issue"
    elif expected and actual:
        category = "Application defect"
    elif any(x in evidence for x in ("fixture stock unavailable", "opt-in local order fixture", "test data", "seed data", "insufficient stock")):
        category = "Test-data issue"
    elif any(x in evidence for x in ("502 bad gateway", "503 service unavailable", "504 gateway timeout", "internal server error", "browser has been closed", "target page, context or browser has been closed")):
        category = "Environment failure"
    elif any(x in evidence for x in ("typeerror:", "referenceerror:", "syntaxerror:", "rangeerror:", "cannot read properties of", "is not a function", "invalid regular expression")):
        category = "Automation defect"
    elif retry_count > 0 and not (expected and actual):
        category = "Flaky test"
    elif "timeout" in evidence:
        category = "Network or infrastructure issue"
    elif "locator" in evidence:
        category = "Locator issue"
    else:
        category = "Unknown failure"
    supported = category == "Application defect" and bool(error)
    return {"category":category, "summary": error or "No deterministic failure evidence was captured.", "probable_root_cause":None,
            "supporting_evidence": error or "Insufficient evidence", "severity":"3", "priority":"2",
            "recommended_action":"Review the captured trace and screenshot and confirm whether the application or test is responsible.",
            "bug_recommended":supported, "requires_manual_review":True}
