# -*- coding: utf-8 -*-
"""
Main Web Application Factory for QA Agent.
Combines Azure DevOps Webhook receiver and Lifecycle Dashboard.
"""

import logging
from pathlib import Path
from flask import Flask

from agent.config import settings
from agent.database import init_db, mark_interrupted_runs
from agent.web.webhook import webhook_bp
from agent.web.dashboard import dashboard_bp

logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """Create and configure the Flask web application."""
    base_web_dir = Path(__file__).resolve().parent.parent
    templates_dir = base_web_dir / "templates"
    static_dir = base_web_dir / "static"

    app = Flask(
        __name__,
        template_folder=str(templates_dir),
        static_folder=str(static_dir),
    )

    # Initialize SQLite database schema
    init_db()
    mark_interrupted_runs()

    # Register Blueprints
    app.register_blueprint(webhook_bp)
    app.register_blueprint(dashboard_bp)

    logger.info("TestBeyond Web Application initialized successfully.")
    return app

