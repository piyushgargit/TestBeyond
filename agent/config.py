# -*- coding: utf-8 -*-
"""
QA Agent Configuration Module.
Loads environment variables from .env with fallback parsing.
"""

import os
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

def load_dotenv_fallback(dotenv_path=None):
    """Fallback .env parser using standard library."""
    if dotenv_path is None:
        dotenv_path = BASE_DIR / ".env"
    
    path = Path(dotenv_path)
    if not path.is_file():
        return
    
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip().strip("'\"")
                if key and key not in os.environ:
                    os.environ[key] = val

# Try importing dotenv, else fallback
try:
    from dotenv import load_dotenv
    # The project-local .env is the explicit runtime configuration source.
    # Override inherited values so credential rotations take effect after restart.
    load_dotenv(BASE_DIR / ".env", override=True)
except ImportError:
    load_dotenv_fallback(BASE_DIR / ".env")


class Settings:
    # Azure DevOps
    AZURE_DEVOPS_ORG: str = os.getenv("AZURE_DEVOPS_ORG", "")
    AZURE_DEVOPS_PROJECT: str = os.getenv("AZURE_DEVOPS_PROJECT", "")
    AZURE_DEVOPS_PAT: str = os.getenv("AZURE_DEVOPS_PAT", "")
    ADO_COLUMN_CODE_REVIEW: str = os.getenv("ADO_COLUMN_CODE_REVIEW", "Code Review")
    ADO_COLUMN_QA: str = os.getenv("ADO_COLUMN_QA", "QA")
    ADO_COLUMN_QA_DONE: str = os.getenv("ADO_COLUMN_QA_DONE", "QA Done")

    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Security
    WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "")
    DASHBOARD_ACCESS_TOKEN: str = os.getenv("DASHBOARD_ACCESS_TOKEN", "")
    SCRIPT_APPROVER_ID: str = os.getenv("SCRIPT_APPROVER_ID", "")
    SCRIPT_APPROVER_TOKEN: str = os.getenv("SCRIPT_APPROVER_TOKEN", "")

    # Playwright Framework Integration
    PLAYWRIGHT_FRAMEWORK_PATH: str = os.getenv("PLAYWRIGHT_FRAMEWORK_PATH", "./automation")
    TEST_BASE_URL: str = os.getenv("TEST_BASE_URL", "https://localhost:3000")
    TEST_ENVIRONMENT: str = os.getenv("TEST_ENVIRONMENT", "unapproved")
    TRUSTED_TEST_BASE_URLS: str = os.getenv("TRUSTED_TEST_BASE_URLS", "")
    PLAYWRIGHT_BROWSER: str = os.getenv("PLAYWRIGHT_BROWSER", "chromium")
    PLAYWRIGHT_HEADLESS: bool = os.getenv("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
    PLAYWRIGHT_TIMEOUT_MS: int = int(os.getenv("PLAYWRIGHT_TIMEOUT_MS", "30000"))
    PLAYWRIGHT_RETRIES: int = int(os.getenv("PLAYWRIGHT_RETRIES", "0"))
    PLAYWRIGHT_WORKERS: int = int(os.getenv("PLAYWRIGHT_WORKERS", "1"))
    PLAYWRIGHT_BROWSERS_PATH: str = os.getenv("PLAYWRIGHT_BROWSERS_PATH", "")
    APPLICATION_CONTEXT_PATH: str = os.getenv("APPLICATION_CONTEXT_PATH", "./config/application_context.json")
    REGRESSION_SUITE_DIR: str = os.getenv("REGRESSION_SUITE_DIR", "")
    AUTO_EXECUTE_QA: bool = os.getenv("AUTO_EXECUTE_QA", "true").lower() == "true"
    AUTO_EXECUTE_REGRESSION: bool = os.getenv("AUTO_EXECUTE_REGRESSION", "true").lower() == "true"
    BUG_CREATION_MODE: str = os.getenv("BUG_CREATION_MODE", "manual_approval")
    DEFECT_APPROVER_ID: str = os.getenv("DEFECT_APPROVER_ID", "")
    DEFECT_APPROVER_TOKEN: str = os.getenv("DEFECT_APPROVER_TOKEN", "")
    PUBLISH_ADO_RESULTS: bool = os.getenv("PUBLISH_ADO_RESULTS", "false").lower() == "true"
    QA_AGENT_ENCRYPTION_KEY: str = os.getenv("QA_AGENT_ENCRYPTION_KEY", "")

    # Database & Web Server
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'qa_agent.db'}")
    SERVER_HOST: str = os.getenv("SERVER_HOST", "0.0.0.0")
    SERVER_PORT: int = int(os.getenv("SERVER_PORT", "8000"))

    @classmethod
    def get_playwright_dir(cls) -> Path:
        raw_path = cls.PLAYWRIGHT_FRAMEWORK_PATH
        p = Path(raw_path)
        if not p.is_absolute():
            p = BASE_DIR / p
        return p

    @classmethod
    def get_playwright_browsers_path(cls) -> Path:
        configured = cls.PLAYWRIGHT_BROWSERS_PATH.strip()
        if configured:
            return Path(configured).resolve()
        return cls.get_playwright_dir() / ".playwright-browsers"

    @classmethod
    def get_application_context_path(cls) -> Path:
        path = Path(cls.APPLICATION_CONTEXT_PATH)
        return path if path.is_absolute() else BASE_DIR / path

    @classmethod
    def resolve_relocated_path(
        cls,
        raw_path,
        root: Path | None = None,
        marker_dir: str = "automation",
    ) -> Path | None:
        """Resolve a stored path, safely mapping relocated workspace paths under root."""
        if not raw_path:
            return None
        base = (root or cls.get_playwright_dir()).resolve()
        candidate = Path(raw_path)
        try:
            resolved = candidate.resolve()
        except OSError:
            return None
        if (base in resolved.parents or resolved == base) and resolved.exists():
            return resolved
        if candidate.is_absolute() and not resolved.exists():
            norm = str(raw_path).replace("\\", "/")
            marker = f"/{marker_dir}/"
            if marker in norm:
                rel = norm.split(marker, 1)[1].lstrip("/")
                if rel:
                    try:
                        relocated = (base / rel).resolve()
                    except OSError:
                        return None
                    if (base in relocated.parents or relocated == base) and relocated.exists():
                        return relocated
        return resolved


settings = Settings()

