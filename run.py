# -*- coding: utf-8 -*-
"""
QA Agent Entry Point.
Runs the event-driven Azure DevOps Webhook receiver and Lifecycle Dashboard.
"""

import sys
import logging
from agent.config import settings
from agent.web.app import create_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

app = create_app()

if __name__ == "__main__":
    print("=" * 80)
    print("STARTING TESTBEYOND - AZURE DEVOPS LIFECYCLE AUTOMATION")
    print("=" * 80)
    print(f"Server Host:        {settings.SERVER_HOST}:{settings.SERVER_PORT}")
    print(f"Dashboard URL:      http://localhost:{settings.SERVER_PORT}/")
    print(f"Webhook Endpoint:   http://localhost:{settings.SERVER_PORT}/api/webhooks/azure-devops")
    print(f"Target Org/Project: {settings.AZURE_DEVOPS_ORG} / {settings.AZURE_DEVOPS_PROJECT}")
    print(f"Trigger 1:          Column '{settings.ADO_COLUMN_CODE_REVIEW}' -> AI Test Generation & ADO Linking")
    print(f"Trigger 2:          Column '{settings.ADO_COLUMN_QA_DONE}' -> Playwright TypeScript Code Gen ONLY")
    print(f"Playwright Path:    {settings.get_playwright_dir().resolve()}")
    print("=" * 80)

    app.run(
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        debug=False,
    )

