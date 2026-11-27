"""Configurable, application-specific automation knowledge.

Context is deliberately data-driven so the generator stays reusable across AUTs.
"""
import json
from pathlib import Path
from typing import Any, Dict

from agent.config import settings


def load_application_context() -> Dict[str, Any]:
    path = settings.get_application_context_path()
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
