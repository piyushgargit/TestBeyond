# -*- coding: utf-8 -*-
"""
Static Code Validation Service for Playwright TypeScript scripts.
Performs TypeScript type checking and syntax validation.
STRICTLY STATIC VALIDATION ONLY - DOES NOT EXECUTE TESTS.
"""

import logging
import os
import re
from pathlib import Path
import subprocess
from typing import Dict, Any, Optional

from agent.config import settings

logger = logging.getLogger(__name__)


class TypeScriptValidator:
    @classmethod
    def validate_script(cls, file_path: str) -> Dict[str, Any]:
        """
        Validate a TypeScript test file via static syntax checks and tsc --noEmit.
        Does NOT launch browsers or run tests.
        """
        path = Path(file_path)
        if not path.is_file():
            return {
                "valid": False,
                "status": "Automation Validation Failed",
                "errors": f"File does not exist: {file_path}",
            }

        # 1. Structural Syntax & Playwright Pattern Check
        content = path.read_text(encoding="utf-8")
        if re.search(r'\btest\.(?:skip|fixme)\s*\(', content):
            return {"valid": False, "status": "Automation Validation Failed",
                    "errors": "Skipped or fixme tests are not executable automation evidence."}
        if "test(" not in content and "test.describe" not in content:
            return {
                "valid": False,
                "status": "Automation Validation Failed",
                "errors": "Missing required Playwright test definitions (test or test.describe).",
            }

        if "@playwright/test" not in content:
            return {
                "valid": False,
                "status": "Automation Validation Failed",
                "errors": "Missing '@playwright/test' import in generated script.",
            }

        # Check for unclosed braces or syntax defects (ignoring comments and strings)
        code_without_comments = re.sub(r"//.*", "", content)
        code_without_comments = re.sub(r"/\*.*?\*/", "", code_without_comments, flags=re.DOTALL)
        # Strip string literals so quotes or parens inside strings do not alter bracket balance
        code_clean = re.sub(r'"(?:\\.|[^"\\])*"', '""', code_without_comments)
        code_clean = re.sub(r"'(?:\\.|[^'\\])*'", "''", code_clean)

        if code_clean.count("{") != code_clean.count("}"):
            return {
                "valid": False,
                "status": "Automation Validation Failed",
                "errors": "Mismatched curly braces detected in generated TypeScript code.",
            }

        if code_clean.count("(") != code_clean.count(")"):
            return {
                "valid": False,
                "status": "Automation Validation Failed",
                "errors": "Mismatched parentheses detected in generated TypeScript code.",
            }

        # Compiler availability is a required validation gate, not a success
        # when skipped. Resolve the project-local binary only.
        framework_dir = path.parent.parent.parent  # tests/generated -> tests -> framework_root
        local_tsc = framework_dir / "node_modules" / ".bin" / ("tsc.cmd" if os.name == "nt" else "tsc")

        if not local_tsc.is_file():
            return {"valid": False, "status": "Automation Validation Failed",
                    "errors": f"Project-local TypeScript compiler not found: {local_tsc}"}
        tsc_result = cls._run_local_tsc_check(framework_dir, local_tsc)
        if not tsc_result["success"]:
            return {"valid": False, "status": "Automation Validation Failed", "errors": tsc_result["output"]}

        # All static checks passed
        return {
            "valid": True,
            "status": "Automation Validation Successful",
            "errors": None,
            "evidence": {"structural_checks": "passed", "typescript_compilation": "passed",
                         "compiler": str(local_tsc), "command": "tsc --noEmit"},
        }

    @staticmethod
    def _run_local_tsc_check(cwd: Path, tsc_path: Path) -> Dict[str, Any]:
        """Run local tsc --noEmit without risking interactive stdin hang."""
        try:
            cmd = [str(tsc_path), "--noEmit"]
            proc = subprocess.run(
                cmd,
                cwd=str(cwd),
                capture_output=True,
                text=True,
                timeout=10,
                stdin=subprocess.DEVNULL,
            )
            if proc.returncode == 0:
                return {"success": True, "output": proc.stdout}
            else:
                return {"success": False, "output": proc.stdout + proc.stderr}
        except (OSError, subprocess.SubprocessError) as e:
            logger.warning("Local TypeScript compilation could not complete: %s", e)
            return {"success": False, "output": f"TypeScript compilation could not complete: {e}"}
